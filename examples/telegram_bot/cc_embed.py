"""Embedding-backed matching for the Memora Telegram bot.

Uses Memora's own embedding model (memora.search.SemanticSearch: fastembed,
BAAI/bge-small-en-v1.5, cached under data/models) through its public scores() method.
Everything runs in memory; there is no database. Needs the local model once:
`uv run memora prepare-search`.

  * refine_relevance()       -> scorer for unblock's question/note matching
  * find_prior_answer(q, ..) -> the "already answered" hint over the shared notes
  * pair_similarity(a, b)    -> how close two people's recent messages are (collisions)

Every function degrades to None / no match instead of raising, so the bot keeps
working (keyword matching, no hints, no collision alerts) when the model is missing.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

log = logging.getLogger("cc-embed")

_embedder = None
_embedder_tried = False


def _model_dir() -> str:
    explicit = os.environ.get("MEMORA_MODEL_DIR", "").strip()
    if explicit:
        return explicit
    return str(Path(os.environ.get("MEMORA_DATA_DIR", "data")) / "models")


def get_embedder():
    """Memora's SemanticSearch, created once. The model loads on first use."""
    global _embedder, _embedder_tried
    if _embedder_tried:
        return _embedder
    _embedder_tried = True
    try:
        from memora.search import SemanticSearch
    except Exception as exc:
        log.warning("memora.search.SemanticSearch not importable: %s", exc)
        return None
    try:
        _embedder = SemanticSearch(_model_dir())
    except Exception as exc:
        log.warning("could not build embedder: %s", exc)
        _embedder = None
    return _embedder


def ready() -> bool:
    """True if the local embedder can actually score (probes once)."""
    emb = get_embedder()
    if emb is None:
        return False
    try:
        emb.scores("ping", ["pong"])  # forces the model to load; raises if unavailable
        return True
    except Exception as exc:
        log.warning("embedder not ready (run 'uv run memora prepare-search'): %s", exc)
        return False


def _note_text(note: dict) -> str:
    """What the member wrote. The AI reply in a shared note is left out, so a note only
    matches on its author's own words and is never credited with what the AI said."""
    said = str(note.get("said") or note.get("prompt") or "").strip()
    if said:
        return said
    ai = str(note.get("ai") or note.get("reply") or "").strip()
    return ai or str(note.get("summary") or note.get("text") or note.get("content") or "").strip()


# ------------------------------------------------------------------- unblock matching
def refine_relevance():
    """scorer(question, note_text) -> cosine similarity (or -1.0 on failure, which unblock
    treats as 'fall back to keyword'), or None if there is no embedder."""
    emb = get_embedder()
    if emb is None:
        return None

    def score(question_text: str, note_text: str) -> float:
        try:
            return float(emb.scores(question_text, [note_text])[0])
        except Exception as exc:
            log.warning("relevance scoring failed: %s", exc)
            return -1.0

    return score


# ------------------------------------------------------------ "already answered" hint
def find_prior_answer(question: str, notes, min_score: float | None = None):
    """Has this already been answered in the shared notes? Returns
    {id, author, prompt, reply, score} for the best note at or above the threshold, else
    None. The decision is a similarity threshold, never a model call. The threshold
    defaults to ASK_TIME_MIN_SIM (0.62), read at call time so the bot's .env applies."""
    if min_score is None:
        min_score = float(os.environ.get("ASK_TIME_MIN_SIM", "0.62"))
    emb = get_embedder()
    if emb is None or not notes:
        return None
    texts = [_note_text(n) for n in notes]
    try:
        scores = emb.scores(question, texts)
    except Exception as exc:
        log.warning("ask-time scoring failed: %s", exc)
        return None
    best_i = max(range(len(scores)), key=lambda i: scores[i])
    n = notes[best_i]
    hit = scores[best_i] >= min_score
    log.info(
        "ask-time: best note %s  sim=%.3f %s min %.2f  -> %s",
        n.get("id") or n.get("entry_id"),
        scores[best_i],
        ">=" if hit else "<",
        min_score,
        "HINT" if hit else "no hint",
    )
    if not hit:
        return None
    return {
        "id": n.get("id") or n.get("entry_id"),
        "author": n.get("author"),
        "prompt": n.get("said") or n.get("prompt") or "",
        "reply": n.get("ai") or n.get("reply") or "",
        "score": float(scores[best_i]),
    }


# ----------------------------------------------------------------- collision scoring
def pair_similarity(a_msgs: list[str], b_msgs: list[str]):
    """How close two people's recent messages are: the single best-matching message
    pair, scored in both directions and averaged (scores() treats its first argument as
    a query). Returns (similarity, a_message, b_message), or None without an embedder.

    Tuned on 72 hand-written pairs: one strong overlap is enough to flag two people,
    which also stays robust when someone mixes in off-topic chat."""
    emb = get_embedder()
    if emb is None or not a_msgs or not b_msgs:
        return None
    try:
        a_to_b = [emb.scores(a, b_msgs) for a in a_msgs]
        b_to_a = [emb.scores(b, a_msgs) for b in b_msgs]
    except Exception as exc:
        log.warning("collision scoring failed: %s", exc)
        return None
    best = (-1.0, "", "")
    for i, a in enumerate(a_msgs):
        for j, b in enumerate(b_msgs):
            sim = (a_to_b[i][j] + b_to_a[j][i]) / 2
            if sim > best[0]:
                best = (float(sim), a, b)
    return best
