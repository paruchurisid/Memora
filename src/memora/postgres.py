"""PostgreSQL transaction adapter; normalized collections with JSONB event documents."""

import copy
import json
from contextlib import contextmanager

import psycopg
from psycopg.conninfo import conninfo_to_dict
from psycopg.types.json import Jsonb

from .storage import StorageError


class PostgresStorage:
    files = ("events", "conflicts", "access_log", "graph")

    def __init__(self, dsn, directory="data"):
        from pathlib import Path

        self.dsn = dsn
        hostname = conninfo_to_dict(dsn).get("host", "")
        self.provider = "Neon PostgreSQL" if hostname.endswith(".neon.tech") else "PostgreSQL"
        self.directory = Path(directory).resolve()
        self.directory.mkdir(parents=True, exist_ok=True)
        try:
            with psycopg.connect(dsn, connect_timeout=5) as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS memora_events (id text PRIMARY KEY, body jsonb NOT NULL)"
                )
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS memora_conflicts (id text PRIMARY KEY, body jsonb NOT NULL)"
                )
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS memora_audit (sequence bigserial PRIMARY KEY, id text UNIQUE NOT NULL, body jsonb NOT NULL)"
                )
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS memora_graph (id text PRIMARY KEY, body jsonb NOT NULL)"
                )
                conn.execute(
                    "CREATE UNIQUE INDEX IF NOT EXISTS memora_idempotency ON memora_events ((body->>'created_by'), (body->>'_idempotency_key')) WHERE body->>'_idempotency_key' IS NOT NULL"
                )
        except psycopg.Error as exc:
            raise StorageError("PostgreSQL unavailable; check the configured connection") from exc

    @contextmanager
    def transaction(self):
        try:
            with psycopg.connect(self.dsn, connect_timeout=5) as conn:
                conn.execute("SET LOCAL lock_timeout = '30s'")
                # Single-workspace serialization preserves atomic multi-event transitions.
                conn.execute("SELECT pg_advisory_xact_lock(731842091)")
                state = {
                    "events": dict(conn.execute("SELECT id, body FROM memora_events").fetchall()),
                    "conflicts": dict(
                        conn.execute("SELECT id, body FROM memora_conflicts").fetchall()
                    ),
                    "access_log": [
                        row[0]
                        for row in conn.execute(
                            "SELECT body FROM memora_audit ORDER BY sequence"
                        ).fetchall()
                    ],
                    "graph": {
                        "branches": {},
                        "commits": {},
                        "proposals": {},
                        "merge_conflicts": {},
                    },
                }
                graph = conn.execute(
                    "SELECT body FROM memora_graph WHERE id='workspace'"
                ).fetchone()
                if graph:
                    state["graph"] = graph[0]
                before = copy.deepcopy(state)
                yield state
                for name, table in (("events", "memora_events"), ("conflicts", "memora_conflicts")):
                    for key, value in state[name].items():
                        if value != before[name].get(key):
                            conn.execute(
                                f"INSERT INTO {table} (id, body) VALUES (%s, %s) ON CONFLICT (id) DO UPDATE SET body=EXCLUDED.body",
                                (key, Jsonb(value)),
                            )
                    for key in before[name].keys() - state[name].keys():
                        conn.execute(f"DELETE FROM {table} WHERE id=%s", (key,))
                if state["access_log"][: len(before["access_log"])] != before["access_log"]:
                    raise StorageError("Audit records are append-only")
                for entry in state["access_log"][len(before["access_log"]) :]:
                    conn.execute(
                        "INSERT INTO memora_audit (id, body) VALUES (%s, %s)",
                        (entry["id"], Jsonb(entry)),
                    )
                if state["graph"] != before["graph"]:
                    conn.execute(
                        "INSERT INTO memora_graph (id, body) VALUES ('workspace', %s) ON CONFLICT (id) DO UPDATE SET body=EXCLUDED.body",
                        (Jsonb(state["graph"]),),
                    )
        except psycopg.Error as exc:
            raise StorageError("PostgreSQL transaction failed") from exc


def export_backup(storage, path):
    from pathlib import Path

    from .models import utcnow

    with storage.transaction() as state:
        backup = {
            "format": "memora-backup-v1",
            "created_at": utcnow().isoformat(),
            "state": copy.deepcopy(state),
        }
    target = Path(path)
    with target.open("x", encoding="utf-8") as stream:
        json.dump(backup, stream, ensure_ascii=False, indent=2)
    return str(target.resolve())


def import_backup(storage, path):
    from pathlib import Path

    from .storage import JsonStorage

    backup = json.loads(Path(path).read_text(encoding="utf-8"))
    if backup.get("format") != "memora-backup-v1":
        raise StorageError("Unsupported backup format")
    state = backup["state"]
    JsonStorage._validate(storage, state)
    with storage.transaction() as destination:
        if any(destination[name] for name in storage.files if name != "graph") or any(
            destination["graph"].values()
        ):
            raise StorageError("Restore requires an empty destination")
        destination.update(copy.deepcopy(state))
    return len(state["events"])
