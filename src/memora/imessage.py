"""Blooio v4 inbound iMessage bridge with a durable, single-worker outbox."""

import hashlib
import hmac
import json
import logging
import os
import sqlite3
import threading
import time
import urllib.error
import urllib.request
from contextlib import closing
from pathlib import Path
from urllib.parse import quote

from filelock import FileLock, Timeout

from .shared_context import SharedContext

logger = logging.getLogger(__name__)


def verify_signature(body, header, secret, now=None):
    try:
        parts = dict(part.strip().split("=", 1) for part in header.split(","))
        timestamp = parts["t"]
        if abs((time.time() if now is None else now) - int(timestamp)) >= 300:
            return False
        expected = hmac.new(
            secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256
        ).hexdigest()
        return bool(secret) and hmac.compare_digest(expected, parts["v1"])
    except (ValueError, KeyError, TypeError):
        return False


class IMessageBridge:
    def __init__(self, directory):
        self.api_key = os.getenv("BLOOIO_API_KEY", "")
        self.secret = os.getenv("BLOOIO_WEBHOOK_SECRET", "")
        self.allowed = {
            s.strip() for s in os.getenv("IMESSAGE_ALLOWED_SENDERS", "").split(",") if s.strip()
        }
        self.enabled = bool(self.api_key and self.secret and self.allowed)
        self.path = Path(directory) / "imessage.sqlite3"
        self.stop = threading.Event()
        self.thread = None
        self.context = None
        if self.enabled:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with closing(self.connect()) as db, db:
                db.execute("""CREATE TABLE IF NOT EXISTS messages (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT UNIQUE NOT NULL,
                    message_id TEXT NOT NULL, chat_id TEXT NOT NULL, sender TEXT NOT NULL,
                    prompt TEXT NOT NULL, reply TEXT, status TEXT NOT NULL DEFAULT 'pending',
                    attempts INTEGER NOT NULL DEFAULT 0, next_attempt REAL NOT NULL DEFAULT 0,
                    created REAL NOT NULL, error TEXT, UNIQUE(chat_id, message_id))""")
            self.path.chmod(0o600)

    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        return db

    def accept(self, event):
        if not isinstance(event, dict):
            raise ValueError("Expected an event object")
        if event.get("type") != "message.received":
            return "ignored"
        data = event.get("data")
        if not isinstance(data, dict):
            raise ValueError("Expected message data")
        if (
            data.get("direction") != "inbound"
            or data.get("protocol") != "imessage"
            or data.get("group") is not None
        ):
            return "ignored"
        sender = data.get("sender")
        if not isinstance(sender, str) or sender not in self.allowed:
            return "ignored"
        values = [event.get("id"), data.get("message_id"), data.get("chat_id")]
        if any(not isinstance(v, str) or not 1 <= len(v) <= 256 for v in values):
            raise ValueError("Missing or invalid event, message, or chat identifier")
        prompt = data.get("text") or ""
        if not isinstance(prompt, str) or len(prompt) > 8000:
            raise ValueError("Message text must be at most 8000 characters")
        prompt = prompt.strip()
        if not prompt:
            return "ignored"
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute(
                "SELECT 1 FROM messages WHERE event_id=? OR (chat_id=? AND message_id=?)",
                (values[0], values[2], values[1]),
            ).fetchone():
                return "duplicate"
            if (
                db.execute("SELECT count(*) FROM messages WHERE status='pending'").fetchone()[0]
                >= 1000
            ):
                raise RuntimeError("Message queue is full")
            db.execute(
                """INSERT INTO messages
                (event_id, message_id, chat_id, sender, prompt, created) VALUES (?,?,?,?,?,?)""",
                (*values, sender, prompt, time.time()),
            )
        return "queued"

    def start(self):
        if not self.enabled or self.thread:
            return
        self.stop.clear()
        self.thread = threading.Thread(target=self.run, name="memora-imessage", daemon=True)
        self.thread.start()

    def close(self):
        self.stop.set()
        if self.thread:
            self.thread.join()
            self.thread = None

    def run(self):
        # A file lock covers inference and sending, including across server processes.
        while not self.stop.is_set():
            try:
                with FileLock(str(self.path) + ".worker.lock", timeout=0):
                    self.process_one()
            except Timeout:
                pass
            except Exception:
                # Do not log payloads, phone numbers, or provider exception bodies.
                logger.warning("iMessage worker unavailable; retrying")
            self.stop.wait(1)

    def generate(self, row):
        if self.context is None:
            self.context = SharedContext()
        if not self.context.live:
            raise RuntimeError("Configure a live model before using iMessage")
        with closing(self.connect()) as db:
            history = db.execute(
                """SELECT seq, created, prompt, reply FROM messages WHERE chat_id=?
                AND sender=? AND seq<? AND status='accepted' ORDER BY seq DESC LIMIT 4""",
                (row["chat_id"], row["sender"], row["seq"]),
            ).fetchall()
        # This context is separate from the browser workspace: no phone numbers or
        # private messages enter its public participants list or shared notes.
        self.context.reset()
        self.context.state["memory"]["imessage"] = [
            {
                "id": h["seq"],
                "ts": h["created"],
                "prompt": h["prompt"],
                "response": h["reply"],
                "visibility": "private",
            }
            for h in reversed(history)
        ]
        self.context.state["next_turn"] = row["seq"]
        answer = self.context.chat("imessage", row["prompt"])
        if not answer.strip():
            raise RuntimeError("Model returned an empty reply")
        return answer[:8000]

    def send(self, row, reply):
        request = urllib.request.Request(
            f"https://api.blooio.com/v4/chats/{quote(row['chat_id'], safe='')}/messages",
            data=json.dumps({"text": reply}).encode(),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "Idempotency-Key": "memora-"
                + hashlib.sha256((row["chat_id"] + ":" + row["message_id"]).encode()).hexdigest(),
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=20) as response:
            response.read()

    def process_one(self):
        with closing(self.connect()) as db:
            row = db.execute(
                """SELECT * FROM messages m WHERE status='pending'
                AND next_attempt<=? AND NOT EXISTS (SELECT 1 FROM messages earlier
                    WHERE earlier.chat_id=m.chat_id AND earlier.seq<m.seq
                    AND earlier.status='pending') ORDER BY seq LIMIT 1""",
                (time.time(),),
            ).fetchone()
        if row is None:
            return False
        try:
            # Stop retrying before the provider's 24-hour idempotency window expires.
            if time.time() - row["created"] >= 23 * 3600 or row["sender"] not in self.allowed:
                self.finish(row, "failed", "expired_or_sender_removed")
                return True
            reply = row["reply"]
            if reply is None:
                reply = self.generate(row)
                with closing(self.connect()) as db, db:
                    db.execute("UPDATE messages SET reply=? WHERE seq=?", (reply, row["seq"]))
            self.send(row, reply)
            self.finish(row, "accepted", None)
        except Exception as exc:
            retry = True
            delay = min(300, 2 ** (row["attempts"] + 1))
            error = "model_or_transport_error"
            if isinstance(exc, urllib.error.HTTPError):
                error = f"provider_http_{exc.code}"
                retry = exc.code >= 500
                if exc.code == 429 and exc.headers.get("Retry-After"):
                    try:
                        delay = max(delay, int(exc.headers["Retry-After"]))
                        retry = True
                    except ValueError:
                        pass
            status = "pending" if retry and row["attempts"] < 5 else "failed"
            with closing(self.connect()) as db, db:
                db.execute(
                    """UPDATE messages SET status=?, attempts=attempts+1,
                    next_attempt=?, error=? WHERE seq=?""",
                    (status, time.time() + delay, error, row["seq"]),
                )
            logger.warning("iMessage reply %s (%s)", status, error)
        return True

    def finish(self, row, status, error):
        with closing(self.connect()) as db, db:
            db.execute(
                "UPDATE messages SET status=?, error=? WHERE seq=?", (status, error, row["seq"])
            )
