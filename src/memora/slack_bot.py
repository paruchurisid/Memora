"""Socket Mode worker for explicitly shared, workspace-scoped Slack notes.

Answers quote stored notes rather than generating facts. Ordinary messages and
DM history are never stored. Run with ``python -m memora.slack_bot``.
"""

import argparse
import json
import logging
import os
import re
import signal
import sqlite3
import threading
import uuid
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
    ]
)


def clean_text(text):
    return re.sub(r"\s*[*_]?Sent using[*_]?\s*<@[A-Z0-9]+>\s*$", "", text, flags=re.I).strip()


def terms(text):
    text = clean_text(text)
    text = re.sub(r"<[^>]+>", " ", text)
    return {t for t in re.findall(r"[\w-]+", text.casefold()) if len(t) > 2} - STOPWORDS


def source_link(team, channel, ts):
    return f"https://app.slack.com/archives/{channel}/p{ts.replace('.', '')}?team={team}"


class SlackNotes:
    def __init__(self, path):
        self.path = Path(path)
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
                    "I answer from explicitly shared notes and cite their authors. "
                    "This restored worker has a separate note store; older demo notes are not imported."
                )
            else:
                query = terms(text)
                rows = db.execute(
                    "SELECT channel, ts, author, text FROM notes WHERE team=? ORDER BY ts DESC",
                    (team,),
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
                                    "text": {"type": "plain_text", "text": content},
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
            result = {"channel": channel, "thread_ts": event.get("thread_ts", ts), "reply": reply}
            db.execute(
                "INSERT INTO processed (team, event_id, reply) VALUES (?, ?, ?)",
                (team, event_id, json.dumps(result)),
            )
        return result

    def pending(self, team):
        with self.connect() as db:
            return [
                (event_id, json.loads(reply))
                for event_id, reply in db.execute(
                    "SELECT event_id, reply FROM processed WHERE team=? AND delivered=0 ORDER BY rowid",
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
    from slack_sdk.socket_mode import SocketModeClient
    from slack_sdk.socket_mode.response import SocketModeResponse

    bot_token = os.environ.get("SLACK_BOT_TOKEN", "")
    app_token = os.environ.get("SLACK_APP_TOKEN", "")
    if not bot_token.startswith("xoxb-") or not app_token.startswith("xapp-"):
        raise ValueError("Set SLACK_BOT_TOKEN and SLACK_APP_TOKEN to existing Slack credentials")
    web = WebClient(token=bot_token, timeout=15)
    identity = web.auth_test()
    bot_user, team = identity["user_id"], identity["team_id"]
    notes = SlackNotes(path)
    client = SocketModeClient(app_token=app_token, web_client=web)
    delivery_lock = threading.Lock()

    def flush():
        with delivery_lock:
            for event_id, result in notes.pending(team):
                reply = result.pop("reply")
                result["client_msg_id"] = str(uuid.uuid5(uuid.NAMESPACE_URL, team + event_id))
                if isinstance(reply, list):
                    title, *sections = reply
                    blocks = [{"type": "section", "text": {"type": "mrkdwn", "text": title}}]
                    web.chat_postMessage(
                        **result,
                        text=title,
                        blocks=blocks + sections,
                        unfurl_links=False,
                        unfurl_media=False,
                    )
                else:
                    web.chat_postMessage(
                        **result, text=reply, unfurl_links=False, unfurl_media=False
                    )
                notes.delivered(team, event_id)
                LOG.info("Handled Slack event %s", event_id)

    def receive(socket, request):
        if request.type != "events_api":
            return
        socket.send_socket_mode_response(SocketModeResponse(envelope_id=request.envelope_id))
        if request.payload.get("team_id") != team:
            return
        try:
            notes.handle(request.payload, bot_user)
            flush()
        except Exception as exc:
            # Do not log SDK exceptions with tokens, request text, or note content.
            LOG.error("Slack event failed (%s)", type(exc).__name__)

    client.socket_mode_request_listeners.append(receive)
    stopped = threading.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stopped.set())
    try:
        client.connect()
        LOG.info("Memora Slack worker connected: team=%s user=%s store=%s", team, bot_user, path)
        while not stopped.wait(5):
            try:
                flush()
            except Exception as exc:
                LOG.error("Slack delivery will retry (%s)", type(exc).__name__)
    finally:
        client.close()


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
