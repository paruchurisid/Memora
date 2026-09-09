"""Inspect or migrate the active Memora store to a supplied Neon database.

The connection file is private JSON containing database_url. Stop Memora and
its agent writers before --apply. Existing destination memories are never replaced.
"""

import argparse
import copy
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import psycopg

from memora.postgres import PostgresStorage, export_backup, import_backup
from memora.runtime import create_storage
from memora.storage import JsonStorage, StorageError


def connection_urls(path):
    pooled = json.loads(path.read_text(encoding="utf-8"))["database_url"]
    parsed = urlsplit(pooled)
    if parsed.scheme not in ("postgres", "postgresql") or not parsed.hostname:
        raise ValueError("Expected a PostgreSQL connection URL")
    if not parsed.hostname.endswith(".neon.tech"):
        raise ValueError("Expected a Neon database hostname")
    # Neon documents these as two entry points to the same database.
    direct_host = parsed.hostname.replace("-pooler.", ".", 1)
    direct = urlunsplit(
        parsed._replace(netloc=parsed.netloc.replace(parsed.hostname, direct_host, 1))
    )
    return pooled, direct


def inspect(dsn):
    with psycopg.connect(dsn, connect_timeout=15) as connection:
        connection.execute("SET TRANSACTION READ ONLY")
        tables = connection.execute(
            "SELECT table_schema, table_name FROM information_schema.tables "
            "WHERE table_schema NOT IN ('pg_catalog', 'information_schema') ORDER BY 1, 2"
        ).fetchall()
        return {
            "connected": True,
            "tls": connection.info.pgconn.ssl_in_use,
            "database": connection.info.dbname,
            "tables": [f"{schema}.{table}" for schema, table in tables],
        }


def migrate(directory, pooled, direct):
    runtime = directory / "runtime.json"
    if runtime.exists():
        prior = json.loads(runtime.read_text(encoding="utf-8"))
        if prior.get("database_url") == pooled:
            raise ValueError("This workspace already selects the supplied database")
    source = create_storage(directory)
    backups = directory / "backups"
    backups.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    backup = backups / f"pre-neon-{stamp}.json"
    export_backup(source, backup)
    expected = json.loads(backup.read_text(encoding="utf-8"))["state"]
    if runtime.exists():
        previous = backups / f"runtime-pre-neon-{stamp}.json"
        with previous.open("xb") as stream:
            stream.write(runtime.read_bytes())
    # DDL and migration use the direct endpoint. Never overwrite target data.
    target = PostgresStorage(direct, directory)
    count = import_backup(target, backup)
    with target.transaction() as state:
        if state != expected:
            raise StorageError("Destination verification failed; active backend was not changed")
        verified = copy.deepcopy(state)
    # Verify that the application's pooled route sees exactly the same state.
    pooled_target = PostgresStorage(pooled, directory)
    with pooled_target.transaction() as state:
        if state != verified:
            raise StorageError("Pooled verification failed; active backend was not changed")
    source_config = {"backend": "postgres", "provider": "neon", "database_url": pooled}
    JsonStorage._atomic_write(source, runtime, source_config)
    return {
        "migrated_events": count,
        "conflict_records": len(verified["conflicts"]),
        "audit_records": len(verified["access_log"]),
        "backup": str(backup.resolve()),
        "provider": "neon",
        "verified": True,
        "restart_required": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--connection-file", type=Path, default=Path("data/neon-target.json"))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    try:
        pooled, direct = connection_urls(args.connection_file)
        report = {"pooled": inspect(pooled), "direct": inspect(direct)}
        if args.apply:
            report["migration"] = migrate(args.data_dir, pooled, direct)
        print(json.dumps(report, indent=2))
    except psycopg.Error:
        print(
            "Neon connection failed; check the private connection file and network.",
            file=sys.stderr,
        )
        raise SystemExit(2) from None
    except (ValueError, OSError, KeyError, StorageError):
        print(
            "Neon setup failed; check configuration, storage, and destination emptiness. "
            "The active backend was not changed.",
            file=sys.stderr,
        )
        raise SystemExit(2) from None


if __name__ == "__main__":
    main()
