"""Unblock mechanic for the Memora Telegram bot.

Maintains, per Telegram chat, a list of open questions the user asked and hasn't gotten
an answer to, then watches the shared-context notes everyone can see. When a new shared
note plausibly answers one of your open questions, it messages you and marks the question
resolved.

MATCHING: two modes, picked by what the bot passes in.
  * Embedding mode (preferred): pass `relevance=cc_embed.refine_relevance()`. Each
    (question, note) pair is scored by cosine similarity of their embeddings. Below
    `UNBLOCK_MIN_SIM` it's skipped; at or above it, it's a match. The local model is not
    consulted unless UNBLOCK_EMBED_JUDGE=1, which re-enables it as a tie-breaker between
    UNBLOCK_MIN_SIM and UNBLOCK_STRONG_SIM. The embedder is consistent where a small
    local model is not, so this is the path to use.
  * Keyword mode (fallback): no `relevance` given. Candidates are gated by shared content
    words, then the 3b judge decides YES/NO. Used when the vector store is unavailable.

State is one JSON file (data/unblock_state.json), stdlib only. No Postgres here; the
embedding scorer is injected, so this module stays dependency-free on its own.
"""

from __future__ import annotations

import json
import logging
import os
import re
import time
from pathlib import Path

log = logging.getLogger("unblock")

# --- config ------------------------------------------------------------------
_default_state = Path(__file__).resolve().parents[2] / "data" / "unblock_state.json"
STATE_PATH = Path(os.environ.get("UNBLOCK_STATE", _default_state))

SKIP_AUTHORS = {
    n.strip().lower() for n in os.environ.get("NOTIFY_SKIP_NAMES", "").split(",") if n.strip()
}

REFRESH_EVERY = int(os.environ.get("UNBLOCK_REFRESH_EVERY", "3"))
MAX_BUFFER = 40
MAX_OPEN_QUESTIONS = 25

# embedding-mode thresholds (cosine on unit vectors). Override via env while tuning.
MIN_SIM = float(os.environ.get("UNBLOCK_MIN_SIM", "0.55"))  # at/above: it's a match
STRONG_SIM = float(os.environ.get("UNBLOCK_STRONG_SIM", "0.72"))  # (only used if judge is on)
# The 3b judge is OFF by default on the embedding path: the embedder is the reliable
# component, the 3b is not, so an embedding match >= MIN_SIM fires on its own. Set
# UNBLOCK_EMBED_JUDGE=1 to re-enable the 3b as a tie-breaker in the MIN..STRONG band.
# Questions this similar to one already tracked are treated as reworded duplicates.
DUP_SIM = float(os.environ.get("UNBLOCK_DUP_SIM", "0.90"))
_USE_JUDGE = os.environ.get("UNBLOCK_EMBED_JUDGE", "0").strip().lower() not in (
    "",
    "0",
    "false",
    "no",
)

_STOPWORDS = {
    "what",
    "when",
    "where",
    "which",
    "whom",
    "whose",
    "that",
    "this",
    "with",
    "have",
    "does",
    "doing",
    "about",
    "there",
    "their",
    "would",
    "could",
    "should",
    "from",
    "into",
    "your",
    "you",
    "the",
    "and",
    "for",
    "are",
    "was",
    "but",
    "not",
    "how",
    "why",
    "who",
    "can",
    "will",
    "its",
    "it's",
    "get",
    "got",
    "use",
    "using",
    "need",
    "want",
    "like",
    "just",
    "any",
    "some",
}


# --- state -------------------------------------------------------------------
def _load() -> dict:
    try:
        with open(STATE_PATH, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        data = {}
    data.setdefault("chats", {})
    data.setdefault("notified", [])  # list of [chat_id, question_id, note_id]
    return data


def _save(data: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_PATH.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    tmp.replace(STATE_PATH)


def _chat(data: dict, chat_id) -> dict:
    return data["chats"].setdefault(
        str(chat_id),
        {"buffer": [], "questions": [], "next_id": 1, "last_refresh": 0},
    )


# --- fallback model + telegram I/O (overridden by the bot's own callables) ---
def _noop_ask(prompt: str, num_predict: int = 160) -> str:
    return ""


def _noop_send(chat_id, text: str) -> None:
    return None


# --- prompts -----------------------------------------------------------------
_EXTRACT = (
    "Below are recent messages from one person in a chat. List only the questions "
    "they asked that look UNRESOLVED — things they wanted to know or were stuck on. "
    "Output each on its own line, starting with 'Q: '. Rewrite each as a short, "
    "self-contained question. If there are none, output exactly 'NONE'. Do not add "
    "anything else.\n\nMESSAGES:\n{body}\n\nUNRESOLVED QUESTIONS:"
)

_MATCH = (
    "QUESTION: {q}\n\n"
    "NOTE (something a teammate shared):\n{note}\n\n"
    "Does the NOTE contain information that answers the QUESTION? "
    "Reply with exactly one word: YES or NO."
)


def _keywords(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]{4,}", text.lower())
    return {w for w in words if w not in _STOPWORDS}


def _overlap(question: str, note_text: str) -> bool:
    qk = _keywords(question)
    return bool(qk) and bool(qk & _keywords(note_text))


def _note_text(note: dict) -> tuple[str, str, str]:
    """Pull displayable text out of a note whatever its shape: the bot's {said, ai},
    Memora's {prompt, reply}, a raw {summary} string, or 'text'/'content'.

    Returns (said, ai, match_text). match_text is only what the member wrote, so a note
    is never matched, or credited, on the strength of the AI's reply."""
    said = str(note.get("said") or note.get("prompt") or "").strip()
    ai = str(note.get("ai") or note.get("reply") or "").strip()
    if not said and not ai:
        said = str(note.get("summary") or note.get("text") or note.get("content") or "").strip()
    return said, ai, (said or ai)


# --- public API --------------------------------------------------------------
def note_user_message(chat_id, text: str, ask=_noop_ask, similar=None) -> None:
    """Call on every inbound USER chat message. Cheap: no model call until the buffer
    fills, then it re-extracts open questions. `similar` (the embedding scorer) is used
    to drop reworded duplicates of questions already being tracked."""
    text = (text or "").strip()
    if not text or text.startswith("/"):
        return
    data = _load()
    c = _chat(data, chat_id)
    c["buffer"].append(text)
    c["buffer"] = c["buffer"][-MAX_BUFFER:]
    _save(data)
    if len(c["buffer"]) >= REFRESH_EVERY:
        refresh_questions(chat_id, ask=ask, similar=similar)


def _is_duplicate(question: str, others: list[str], similar) -> bool:
    """True if `question` is a reworded copy of one in `others`. Small models often
    emit the same question twice, once paraphrased; embeddings catch that (reworded
    pairs score ~0.93-0.99, distinct questions mostly <=0.83). Falls back to exact text."""
    lowered = question.lower()
    if any(lowered == o.lower() for o in others):
        return True
    if similar is None:
        return False
    for other in others:
        try:
            score = similar(question, other)
        except Exception:
            continue
        if score >= DUP_SIM:
            log.info("unblock: dropped duplicate question (sim=%.3f): %r", score, question)
            return True
    return False


def refresh_questions(chat_id, ask=_noop_ask, similar=None) -> list[str]:
    """Re-extract open questions from buffered messages. Returns questions newly added."""
    data = _load()
    c = _chat(data, chat_id)
    if not c["buffer"]:
        return []
    body = "\n".join(f"- {m}" for m in c["buffer"][-20:])
    raw = ask(_EXTRACT.format(body=body)) or ""
    c["buffer"] = []
    c["last_refresh"] = int(time.time())

    tracked = [q["text"] for q in c["questions"] if not q["resolved"]]
    added = []
    for line in raw.splitlines():
        line = line.strip()
        if not line.upper().startswith("Q:"):
            continue
        q = line[2:].strip(" :-")
        if len(q) < 8 or _is_duplicate(q, tracked, similar):
            continue
        c["questions"].append(
            {"id": c["next_id"], "text": q, "created": int(time.time()), "resolved": False}
        )
        tracked.append(q)
        added.append(q)
        c["next_id"] += 1
    open_q = [q for q in c["questions"] if not q["resolved"]]
    c["questions"] = ([q for q in c["questions"] if q["resolved"]] + open_q)[-MAX_OPEN_QUESTIONS:]
    _save(data)
    return added


def match_and_notify(
    new_notes,
    ask=_noop_ask,
    send=_noop_send,
    relevance=None,
    min_sim: float = MIN_SIM,
    strong_sim: float = STRONG_SIM,
) -> int:
    """For every chat's open questions, decide whether any NEW shared note answers it,
    and on a hit notify that chat and resolve the question. Returns notifications sent.

    `relevance`, if given, is a scorer(question_text, note_text) -> float in [0,1]
    (cc_embed.refine_relevance()). It replaces the keyword gate. A negative score means
    the scorer failed for this pair, so we fall back to the keyword gate for it."""
    data = _load()
    notified = {tuple(x) for x in data["notified"]}
    sent = 0

    for chat_id, c in data["chats"].items():
        open_q = [q for q in c["questions"] if not q["resolved"]]
        if not open_q:
            continue
        for note in new_notes:
            author = str(note.get("author", "")).strip()
            if author.lower() in SKIP_AUTHORS:
                continue
            said, ai, note_text = _note_text(note)
            if not note_text:
                continue
            nid = note.get("id")
            answered = []  # one note can answer several open questions
            for q in open_q:
                key = (chat_id, q["id"], nid)
                if key in notified or q["resolved"]:
                    continue

                matched = _judge(
                    q["text"], note_text, ask, relevance, min_sim, strong_sim, key, notified
                )
                if matched is None:  # gate said "not a candidate" — don't burn the pair
                    continue
                notified.add(key)
                if matched:
                    answered.append(q)
            if answered:
                excerpt = (said or ai)[:500]
                if len(answered) == 1:
                    asked = f'Your question:\n"{answered[0]["text"]}"'
                else:
                    asked = "Your questions:\n" + "\n".join(f'- "{q["text"]}"' for q in answered)
                send(
                    int(chat_id) if str(chat_id).lstrip("-").isdigit() else chat_id,
                    "💡 Someone may have answered what you were stuck on.\n\n"
                    f"{asked}\n\n"
                    f"From {author or 'a teammate'}'s shared note:\n{excerpt}",
                )
                for q in answered:
                    q["resolved"] = True
                sent += 1

    data["notified"] = [list(k) for k in notified][-2000:]
    _save(data)
    return sent


def _judge(question, note_text, ask, relevance, min_sim, strong_sim, key, notified):
    """Returns True (answers it), False (doesn't), or None (not even a candidate — skip
    without recording the pair). Embedding gate when `relevance` is usable, else keyword."""
    qid, nid = key[1], key[2]
    if relevance is not None:
        try:
            sim = relevance(question, note_text)
        except Exception:
            sim = -1.0
        if sim >= 0.0:  # scorer worked
            if sim < min_sim:
                log.info(
                    "unblock: q%s vs note %s  sim=%.3f < min %.2f  -> skip", qid, nid, sim, min_sim
                )
                return None  # below the bar, not a candidate
            decision = True
            # Embedding decides on its own. Only consult the 3b if explicitly re-enabled.
            if _USE_JUDGE and sim < strong_sim and ask is not None and ask is not _noop_ask:
                decision = (
                    ask(_MATCH.format(q=question, note=note_text[:600]), 4)
                    .strip()
                    .upper()
                    .startswith("YES")
                )
            log.info(
                "unblock: q%s vs note %s  sim=%.3f >= min %.2f  -> %s",
                qid,
                nid,
                sim,
                min_sim,
                "MATCH" if decision else "judge said NO",
            )
            return decision
        # sim < 0: scorer failed, fall through to keyword gate

    if not _overlap(question, note_text):
        return None
    if ask is _noop_ask or ask is None:
        return False  # keyword overlap alone isn't enough to fire; need the judge
    verdict = (
        ask(_MATCH.format(q=question, note=note_text[:600]), 4).strip().upper().startswith("YES")
    )
    log.info("unblock(keyword): q%s vs note %s  -> %s", qid, nid, "MATCH" if verdict else "NO")
    return verdict


# --- commands ----------------------------------------------------------------
def handle_command(chat_id, text: str) -> str | None:
    """/questions lists open questions; /resolved <id> marks one resolved by hand."""
    text = (text or "").strip()
    if text == "/questions":
        data = _load()
        open_q = [q for q in _chat(data, chat_id)["questions"] if not q["resolved"]]
        if not open_q:
            return "No open questions tracked yet."
        return "Open questions:\n" + "\n".join(f"  {q['id']}. {q['text']}" for q in open_q)
    if text.startswith("/resolved"):
        parts = text.split()
        if len(parts) != 2 or not parts[1].isdigit():
            return "Usage: /resolved <id>"
        data = _load()
        c = _chat(data, chat_id)
        for q in c["questions"]:
            if q["id"] == int(parts[1]):
                q["resolved"] = True
                _save(data)
                return f"Marked question {q['id']} resolved."
        return "No open question with that id."
    return None
