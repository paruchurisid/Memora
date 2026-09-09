import json
import os
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from memora.models import PerspectiveInput, StoreInput
from memora.postgres import PostgresStorage, export_backup, import_backup
from memora.service import MemoryService
from memora.storage import JsonStorage, StorageError


@pytest.fixture
def postgres(tmp_path, identities):
    admin = os.getenv("MEMORA_TEST_ADMIN_URL")
    if not admin:
        pytest.skip("Set MEMORA_TEST_ADMIN_URL to run real PostgreSQL integration tests")
    name = "memora_test_" + uuid4().hex
    with psycopg.connect(admin, autocommit=True) as conn:
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
    settings = conninfo_to_dict(admin)
    settings["dbname"] = name
    storage = PostgresStorage(make_conninfo(**settings), tmp_path / "pg")
    try:
        yield MemoryService(storage, identities)
    finally:
        assert name.startswith("memora_test_")
        with psycopg.connect(admin, autocommit=True) as conn:
            conn.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))


def test_postgres_concurrency_and_idempotency(postgres):
    alice = postgres.identities.users["alice"]
    request = StoreInput(content="One durable memory", idempotency_key="postgres-retry")
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: postgres.store(alice, request), range(10)))
    assert len({value["id"] for value in results}) == 1
    event_id = results[0]["id"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(
            pool.map(
                lambda index: postgres.add_perspective(
                    alice, event_id, PerspectiveInput(interpretation=f"View {index}")
                ),
                range(12),
            )
        )
    restarted = MemoryService(
        PostgresStorage(postgres.storage.dsn, postgres.storage.directory), postgres.identities
    )
    assert len(restarted.conflicts(alice, event_id)["perspectives"]) == 12
    assert restarted.retrieve(alice)[0]["version"] == 13


def test_backup_restore_and_migration(postgres, tmp_path, identities):
    source = MemoryService(JsonStorage(tmp_path / "source"), identities)
    alice = identities.users["alice"]
    source.store(alice, StoreInput(content="Migrate me"))
    source.retrieve(alice)
    backup = tmp_path / "before.json"
    export_backup(source.storage, backup)
    assert import_backup(postgres.storage, backup) == 1
    assert postgres.retrieve(alice)[0]["content"] == "Migrate me"
    with pytest.raises(StorageError, match="empty"):
        import_backup(postgres.storage, backup)
    second = tmp_path / "postgres-backup.json"
    export_backup(postgres.storage, second)
    restored = JsonStorage(tmp_path / "restored")
    assert import_backup(restored, second) == 1
    assert MemoryService(restored, identities).retrieve(alice)[0]["content"] == "Migrate me"


def test_neon_cutover_preserves_other_tables_and_refuses_nonempty_target(
    postgres, tmp_path, identities
):
    import importlib.util
    from pathlib import Path

    spec = importlib.util.spec_from_file_location(
        "connect_neon", Path(__file__).parents[1] / "scripts" / "connect_neon.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    directory = tmp_path / "cutover"
    source = MemoryService(JsonStorage(directory), identities)
    alice = identities.users["alice"]
    stored = source.store(alice, StoreInput(content="Preserve on cutover"))
    with psycopg.connect(postgres.storage.dsn) as conn:
        conn.execute("CREATE TABLE external_auth_sentinel (value text)")
        conn.execute("INSERT INTO external_auth_sentinel VALUES ('untouched')")
    result = module.migrate(directory, postgres.storage.dsn, postgres.storage.dsn)
    assert result["migrated_events"] == 1
    assert result["verified"]
    assert json.loads((directory / "runtime.json").read_text())["provider"] == "neon"
    assert postgres.retrieve(alice)[0]["id"] == stored["id"]
    with psycopg.connect(postgres.storage.dsn) as conn:
        assert conn.execute("SELECT value FROM external_auth_sentinel").fetchone() == ("untouched",)
    # An unrelated workspace must not replace data already in the target.
    other_directory = tmp_path / "other-source"
    other_source = MemoryService(JsonStorage(other_directory), identities)
    other_source.store(alice, StoreInput(content="Do not replace destination"))
    with pytest.raises(StorageError, match="empty"):
        module.migrate(other_directory, postgres.storage.dsn, postgres.storage.dsn)
    assert not (other_directory / "runtime.json").exists()
    assert postgres.retrieve(alice)[0]["id"] == stored["id"]
