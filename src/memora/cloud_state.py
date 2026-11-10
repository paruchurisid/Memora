"""Durable auxiliary state for replicas with ephemeral filesystems.

Each document is locked for one short read/modify/write operation. Model calls
and HTTP streaming happen outside these transactions, as in the file adapters.
"""

import copy
import threading
import time
from contextlib import contextmanager

import psycopg
from psycopg.types.json import Jsonb

from .auth import IdentityRegistry
from .ktp_wiki import KtpWiki
from .models import Config
from .shared_context import SharedContext
from .storage import StorageError


class PostgresDocument:
    def __init__(self, dsn, key, initial, refresh=None):
        self.dsn = dsn
        self.key = key
        self.refresh = refresh
        self.local = threading.local()
        self.mutex = threading.RLock()
        try:
            with psycopg.connect(dsn, connect_timeout=5) as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS memora_documents "
                    "(id text PRIMARY KEY, body jsonb NOT NULL)"
                )
                conn.execute(
                    "INSERT INTO memora_documents (id, body) VALUES (%s, %s) "
                    "ON CONFLICT (id) DO NOTHING",
                    (key, Jsonb(initial)),
                )
        except psycopg.Error as exc:
            raise StorageError("PostgreSQL auxiliary state unavailable") from exc

    @property
    def value(self):
        return self.local.value

    @value.setter
    def value(self, value):
        self.local.value = value

    @contextmanager
    def transaction(self):
        with self.mutex:
            if getattr(self.local, "active", False):
                yield self
                return
            try:
                with psycopg.connect(self.dsn, connect_timeout=5) as conn:
                    conn.execute("SET LOCAL lock_timeout = '15s'")
                    row = conn.execute(
                        "SELECT body FROM memora_documents WHERE id=%s FOR UPDATE", (self.key,)
                    ).fetchone()
                    if row is None:
                        raise StorageError("PostgreSQL auxiliary document missing")
                    self.value = row[0]
                    before = copy.deepcopy(self.value)
                    self.local.active = True
                    try:
                        if self.refresh:
                            self.refresh(self.value)
                        yield self
                        if self.value != before:
                            conn.execute(
                                "UPDATE memora_documents SET body=%s WHERE id=%s",
                                (Jsonb(self.value), self.key),
                            )
                    finally:
                        self.local.active = False
            except psycopg.Error as exc:
                raise StorageError("PostgreSQL auxiliary state transaction failed") from exc

    def __enter__(self):
        # The context manager must be thread-local: FastAPI uses a worker pool.
        stack = getattr(self.local, "stack", None)
        if stack is None:
            self.local.stack = stack = []
        manager = self.transaction()
        result = manager.__enter__()
        stack.append(manager)
        return result

    def __exit__(self, *args):
        return self.local.stack.pop().__exit__(*args)

    def snapshot(self):
        with self:
            return copy.deepcopy(self.value)


class PostgresIdentities(IdentityRegistry):
    def __init__(self, dsn, config):
        super().__init__(config)
        self.document = PostgresDocument(dsn, "identities", config.model_dump(mode="json"))
        self.lock = self.document

    def _refresh(self):
        self.config = Config.model_validate(self.document.snapshot())

    def _save(self):
        self.document.value = self.config.model_dump(mode="json")


class PostgresSharedContext(SharedContext):
    def __init__(self, dsn):
        super().__init__()
        self.document = PostgresDocument(dsn, "shared_context", self.state, self._refresh)
        self.lock = self.document

    def _refresh(self, state):
        self.state = state

    def _save_locked(self):
        self.document.value = self.state

    def chat_stream(self, user_id, prompt):
        # An expiring lease also rejects simultaneous replies on another replica.
        # It outlives Vercel's configured 300-second request limit.
        with self.lock:
            active = self.state.setdefault("active_replies", {})
            if active.get(user_id, 0) > time.time():
                raise RuntimeError("This chat is already replying. Wait for it to finish.")
            lease = time.time() + 330
            active[user_id] = lease
        try:
            yield from self._reply_stream(user_id, prompt)
        finally:
            with self.lock:
                active = self.state.setdefault("active_replies", {})
                if active.get(user_id) == lease:
                    active.pop(user_id)


class PostgresWiki(KtpWiki):
    def __init__(self, dsn, directory, context):
        super().__init__(directory, context)
        self.document = PostgresDocument(
            dsn, "wiki", {"pages": [], "suggestions": [], "synced_at": None, "revision": 0}
        )
        self.lock = self.document

    def _load(self):
        return copy.deepcopy(self.document.value)

    def _save(self, state):
        state["revision"] += 1
        self.document.value = state
