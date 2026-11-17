"""Socket Mode assistant with local model answers and explicit workspace sharing.

Ordinary questions are not published as notes. Explicitly shared questions and
their generated answers are workspace-scoped. Run with ``python -m memora.slack_bot``.
"""

import argparse
import json
import logging
import os
import re
import signal
import sqlite3
import threading
import time
from pathlib import Path

from filelock import FileLock

LOG = logging.getLogger(__name__)
STOPWORDS = set(
    [
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "can",
        "cite",
        "code",
        "demo",
        "did",
        "do",
        "does",
        "explicitly",
        "find",
        "for",
        "from",
        "has",
        "have",
        "how",
        "i",
        "in",
        "is",
        "it",
        "me",
        "my",
        "note",
        "notes",
        "of",
        "on",
        "or",
        "owner",
        "please",
        "shared",
        "so",
        "test",
        "that",
        "the",
        "this",
        "to",
        "validation",
        "verification",
        "was",
        "were",
        "what",
        "when",
        "where",
        "which",
        "who",
        "with",
        "workspace",
        "you",
        "your",
        "answer",
        "question",
        "questions",
        "synthetic",
        "fixture",
        "project",
        "only",
        "after",
        "its",
        "give",
        "one",
        "two",
        "short",
        "sentence",
        "sentences",
        "briefly",
        "concisely",
    ]
)


def clean_text(text):
    return re.sub(r"\s*[*_]?Sent using[*_]?\s*<@[A-Z0-9]+>\s*$", "", text, flags=re.I).strip()


def terms(text):
    text = clean_text(text)
    text = re.sub(r"<[^>]+>", " ", text)
    return {
        t for t in re.findall(r"[\w-]+", text.casefold()) if len(t) > 2 or t.isdigit()
    } - STOPWORDS


def source_link(team, channel, ts):
    return f"https://app.slack.com/archives/{channel}/p{ts.replace('.', '')}?team={team}"


class SlackNotes:
    def __init__(self, path, *, model_answers=False):
        self.path = Path(path)
        self.model_answers = model_answers
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS notes (team TEXT, channel TEXT, ts TEXT, "
                "author TEXT, text TEXT, PRIMARY KEY(team, channel, ts))"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS processed (team TEXT, event_id TEXT, "
                "reply TEXT, delivered INTEGER DEFAULT 0, PRIMARY KEY(team, event_id))"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS answer_jobs (team TEXT, event_id TEXT, "
                "job TEXT, state TEXT DEFAULT 'pending', PRIMARY KEY(team, event_id))"
            )
        self.path.chmod(0o600)

    def connect(self):
        return sqlite3.connect(self.path, timeout=15)

    def handle(self, body, bot_user):
        event = body.get("event", {})
        if event.get("type") not in {"app_mention", "message"}:
            return None
        if event.get("type") == "message" and event.get("channel_type") != "im":
            return None
        if event.get("user") == bot_user or event.get("bot_id") or event.get("subtype"):
            return None
        team, event_id = body.get("team_id"), body.get("event_id")
        channel, ts, author = (event.get(k) for k in ("channel", "ts", "user"))
        if not all((team, event_id, channel, ts, author)):
            return None
        text = clean_text(re.sub(rf"<@{re.escape(bot_user)}>", "", event.get("text", "")))
        share = re.match(r"^share(?:\s+|$)(.*)", text, re.I | re.S)
        with self.connect() as db:
            # Serialize claim and side effect, so duplicate delivery never adds notes.
            db.execute("BEGIN IMMEDIATE")
            if db.execute(
                "SELECT 1 FROM processed WHERE team=? AND event_id=?", (team, event_id)
            ).fetchone():
                return None
            if share:
                content = share.group(1).lstrip(". :\n")
                if not content:
                    reply = (
                        "Use `@Memora share <note>` to explicitly share a note with this workspace."
                    )
                elif len(content) > 2000:
                    reply = "Please keep shared notes under 2,000 characters; nothing was saved."
                else:
                    db.execute(
                        "INSERT OR IGNORE INTO notes VALUES (?, ?, ?, ?, ?)",
                        (team, channel, ts, author, content),
                    )
                    reply = (
                        "Shared with this Slack workspace. Ask @Memora about it in another channel.\n"
                        f"Source: <{source_link(team, channel, ts)}|shared note> by <@{author}>."
                    )
            elif text.casefold() in {"help", "status", "ping", ""}:
                reply = (
                    "Memora is connected. Use `@Memora share <note>` to publish a workspace note, "
                    "then ask @Memora about it in another channel. "
                    "I answer questions with a local model and cite shared context. Use share to publish the question and answer. "
                    "This restored worker has a separate note store; older demo notes are not imported."
                )
            else:
                reply = self.references(db, team, text)
            wants_answer = self.model_answers and (
                (share and content and len(content) <= 2000)
                or (not share and text.casefold() not in {"help", "status", "ping", ""})
            )
            if wants_answer:
                reference_reply = (
                    self.references(db, team, content, (channel, ts)) if share else reply
                )
                references = reference_reply if isinstance(reference_reply, list) else []
                job = {
                    "prompt": content if share else text,
                    "channel": channel,
                    "thread_ts": event.get("thread_ts", ts),
                    "ts": ts,
                    "author": author,
                    "share": bool(share),
                    "references": references,
                }
                db.execute(
                    "INSERT INTO answer_jobs (team,event_id,job) VALUES (?,?,?)",
                    (team, event_id, json.dumps(job)),
                )
                reply = (
                    "Saved your question. I'm answering it now and will add the answer to the shared note."
                    if share
                    else "I'm answering your question…"
                )
            result = {"channel": channel, "thread_ts": event.get("thread_ts", ts), "reply": reply}
            db.execute(
                "INSERT INTO processed (team, event_id, reply) VALUES (?, ?, ?)",
                (team, event_id, json.dumps(result)),
            )
        return result

    def references(self, db, team, prompt, exclude=("", "")):
        query = terms(prompt)
        rows = db.execute(
            "SELECT channel, ts, author, text FROM notes WHERE team=? AND NOT(channel=? AND ts=?) ORDER BY ts DESC",
            (team, *exclude),
        ).fetchall()
        ranked = sorted(
            ((len(query & terms(row[3])), row) for row in rows),
            key=lambda item: item[0],
            reverse=True,
        )
        # Keep weak generic overlap from trailing a much stronger topic match.
        best_score = ranked[0][0] if ranked else 0
        required = max(min(2, len(query)), best_score * 0.75)
        matches = [row for score, row in ranked if score >= required and score > 0]
        if not matches:
            reply = (
                "No explicitly shared notes match in this worker's store. "
                "Use `@Memora share <note>` to publish one. "
                "I won't invent an answer. Older demo notes have not been imported."
            )
        else:
            sections = ["*Matching shared notes* (quoted; not independently verified)"]
            for source, stamp, user, content in matches[:3]:
                # plain_text blocks prevent stored text from injecting mentions/formatting.
                sections.extend(
                    [
                        {
                            "type": "section",
                            "text": {"type": "plain_text", "text": content[:2800]},
                        },
                        {
                            "type": "context",
                            "elements": [
                                {
                                    "type": "mrkdwn",
                                    "text": f"<{source_link(team, source, stamp)}|Shared note> by <@{user}>",
                                }
                            ],
                        },
                    ]
                )
            reply = sections
        return reply

    def next_answer(self, team):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT event_id,job FROM answer_jobs WHERE team=? AND state='pending' ORDER BY rowid LIMIT 1",
                (team,),
            ).fetchone()
            if row:
                db.execute(
                    "UPDATE answer_jobs SET state='running' WHERE team=? AND event_id=?",
                    (team, row[0]),
                )
                return row[0], json.loads(row[1])
        return None

    def finish_answer(self, team, event_id, job, answer, *, failed=False):
        sections = [{"type": "section", "text": {"type": "plain_text", "text": answer[:2800]}}]
        if job["share"]:
            sections.append(
                {
                    "type": "context",
                    "elements": [
                        {
                            "type": "mrkdwn",
                            "text": f"{'Question saved; answer unavailable' if failed else 'Shared question and AI-generated answer'} · "
                            f"<{source_link(team, job['channel'], job['ts'])}|note> by <@{job['author']}>",
                        }
                    ],
                }
            )
        else:
            sections.extend(
                s for s in job["references"][1:] if isinstance(s, dict) and s["type"] == "context"
            )
        result = {
            "channel": job["channel"],
            "thread_ts": job["thread_ts"],
            "reply": ["*Answer*", *sections],
        }
        with self.connect() as db:
            if job["share"] and not failed:
                db.execute(
                    "UPDATE notes SET text=? WHERE team=? AND channel=? AND ts=?",
                    (
                        f"Question: {job['prompt']}\n\nAI-generated answer: {answer}",
                        team,
                        job["channel"],
                        job["ts"],
                    ),
                )
            db.execute(
                "INSERT OR IGNORE INTO processed (team,event_id,reply) VALUES (?,?,?)",
                (team, event_id + ":answer", json.dumps(result)),
            )
            # Ordinary questions are not shared, and transient prompts are cleared after use.
            db.execute(
                "UPDATE answer_jobs SET state='done',job='{}' WHERE team=? AND event_id=?",
                (team, event_id),
            )

    def pending(self, team):
        with self.connect() as db:
            return [
                (event_id, json.loads(reply))
                for event_id, reply in db.execute(
                    "SELECT p.event_id, p.reply FROM processed p WHERE p.team=? AND p.delivered=0 "
                    "AND (p.event_id NOT LIKE '%:answer' OR EXISTS (SELECT 1 FROM processed original "
                    "WHERE original.team=p.team AND original.event_id=substr(p.event_id,1,length(p.event_id)-7) "
                    "AND original.delivered=1)) ORDER BY p.rowid",
                    (team,),
                )
            ]

    def delivered(self, team, event_id):
        with self.connect() as db:
            db.execute(
                "UPDATE processed SET delivered=1 WHERE team=? AND event_id=?", (team, event_id)
            )


def run(path):
    from slack_sdk import WebClient
    from slack_sdk.http_retry.builtin_handlers import RateLimitErrorRetryHandler
    from slack_sdk.socket_mode import SocketModeClient
    from slack_sdk.socket_mode.response import SocketModeResponse

    bot_token = os.environ.get("SLACK_BOT_TOKEN", "")
    app_token = os.environ.get("SLACK_APP_TOKEN", "")
    if not bot_token.startswith("xoxb-") or not app_token.startswith("xapp-"):
        raise ValueError("Set SLACK_BOT_TOKEN and SLACK_APP_TOKEN to existing Slack credentials")
    web = WebClient(token=bot_token, timeout=15)
    web.retry_handlers.append(RateLimitErrorRetryHandler(max_retry_count=2))
    identity = web.auth_test()
    bot_user, team = identity["user_id"], identity["team_id"]
    from .slack_answers import LocalAnswerer
    from .slack_delivery import Publisher

    notes = SlackNotes(path, model_answers=True)
    with notes.connect() as db:
        db.execute(
            "UPDATE answer_jobs SET state='pending' WHERE team=? AND state='running'", (team,)
        )
    client = SocketModeClient(app_token=app_token, web_client=web, ping_interval=3)
    stopped, outgoing, answers_ready = threading.Event(), threading.Event(), threading.Event()
    publisher = Publisher(notes, team, web, outgoing)

    def generate_answers():
        answerer = LocalAnswerer()
        try:
            answerer.warm()
            LOG.info("Local model warm: %s", answerer.model)
        except Exception as exc:
            LOG.error("Model warmup unavailable (%s)", type(exc).__name__)
        while not stopped.is_set():
            pending = notes.next_answer(team)
            if not pending:
                answers_ready.wait(0.2)
                answers_ready.clear()
                continue
            event_id, job = pending
            started = time.monotonic()
            try:
                answer = answerer.answer(job["prompt"], job["references"])
                failed = False
            except Exception as exc:
                LOG.error("Model answer failed (%s)", type(exc).__name__)
                answer = "The local model is temporarily unavailable. Please try again. Your shared question, if any, is saved."
                failed = True
            notes.finish_answer(team, event_id, job, answer, failed=failed)
            LOG.info(
                "Model answer %s ready in %.0fms", event_id, (time.monotonic() - started) * 1000
            )
            outgoing.set()

    def receive(socket, request):
        if request.type != "events_api":
            return
        socket.send_socket_mode_response(SocketModeResponse(envelope_id=request.envelope_id))
        if request.payload.get("team_id") != team:
            return
        try:
            notes.handle(request.payload, bot_user)
            outgoing.set()
            answers_ready.set()
        except Exception as exc:
            # Do not log SDK exceptions with tokens, request text, or note content.
            LOG.error("Slack event failed (%s)", type(exc).__name__)

    client.socket_mode_request_listeners.append(receive)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stopped.set())
    try:
        client.connect()
        LOG.info("Memora Slack worker connected: team=%s user=%s store=%s", team, bot_user, path)
        for index in range(2):
            threading.Thread(
                target=generate_answers, name=f"slack-model-{index}", daemon=True
            ).start()
        while not stopped.is_set():
            outgoing.wait(0.2)
            outgoing.clear()
            publisher.flush()
    finally:
        stopped.set()
        client.close()
        publisher.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=os.getenv("MEMORA_SLACK_DATA_DIR", "data/slack"))
    parser.add_argument(
        "--credentials", type=Path, help="Owner-only JSON file with existing Slack tokens"
    )
    args = parser.parse_args()
    if args.credentials:
        if os.name != "nt" and args.credentials.stat().st_mode & 0o077:
            parser.error("Credential file must be owner-only (chmod 600)")
        credentials = json.loads(args.credentials.read_text())
        for name in ("SLACK_BOT_TOKEN", "SLACK_APP_TOKEN"):
            if name in credentials:
                os.environ[name] = credentials[name]
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    directory = Path(args.data_dir)
    directory.mkdir(parents=True, exist_ok=True)
    with FileLock(str(directory / ".worker.lock"), timeout=0):
        run(directory / "notes.sqlite3")


if __name__ == "__main__":
    main()
