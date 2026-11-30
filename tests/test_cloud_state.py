"""Real PostgreSQL tests: restart durability, cross-replica writes and rollback."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from test_postgres import postgres as postgres_fixture

from memora.cloud_state import (
    PostgresDocument,
    PostgresIdentities,
    PostgresSharedContext,
    PostgresWiki,
)
from memora.models import Config

postgres = postgres_fixture


def test_auxiliary_document_serializes_replicas_and_rolls_back(postgres):
    dsn = postgres.storage.dsn
    documents = [PostgresDocument(dsn, "counter", {"count": 0}) for _ in range(4)]

    def increment(index):
        with documents[index % 4] as doc:
            doc.value["count"] += 1

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(increment, range(24)))
    assert documents[0].snapshot() == {"count": 24}
    with pytest.raises(RuntimeError), documents[0] as doc:
        doc.value["count"] = 999
        raise RuntimeError("rollback")
    assert documents[1].snapshot() == {"count": 24}


def test_chat_and_sessions_survive_replica_restart(postgres, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    dsn = postgres.storage.dsn
    first = PostgresSharedContext(dsn)
    second = PostgresSharedContext(dsn)
    token, participant = first.join("Alex")
    assert second.session(token)["active"] == participant
    second.toggle(participant, True)
    stream = first.chat_stream(participant, "KTP has weekly meetings")
    assert next(stream)["type"] == "token"
    with pytest.raises(RuntimeError, match="already replying"):
        next(second.chat_stream(participant, "Concurrent reply"))
    assert list(stream)[-1]["type"] == "done"
    restarted = PostgresSharedContext(dsn)
    snapshot = restarted.snapshot(participant)
    assert snapshot["memory"][participant][0]["prompt"] == "KTP has weekly meetings"
    assert len(snapshot["shared"]) == 1
    assert list(restarted.chat_stream(participant, "Another reply"))[-1]["type"] == "done"


def test_identity_rotation_and_wiki_capture_survive_restart(postgres, tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    dsn = postgres.storage.dsn
    config = Config(
        users=[{"id": "admin", "token": "initial-token-for-test", "role": "owner", "teams": []}],
        admin_ids=["admin"],
    )
    first = PostgresIdentities(dsn, config)
    second = PostgresIdentities(dsn, config)
    admin = first.authenticate("initial-token-for-test")
    result = first.manage(admin, "rotate", "admin")
    assert second.authenticate(result["token"]).id == "admin"
    with pytest.raises(Exception, match="Invalid or revoked"):
        second.authenticate("initial-token-for-test")
    context = PostgresSharedContext(dsn)
    _, participant = context.join("Alex")
    context.toggle(participant, True)
    list(context.chat_stream(participant, "KTP has weekly meetings"))
    wiki = PostgresWiki(dsn, tmp_path / "one", context)
    wiki.capture()
    restarted = PostgresWiki(dsn, tmp_path / "two", PostgresSharedContext(dsn))
    with restarted.lock:
        assert restarted._load()["suggestions"][0]["source_prompt"] == "KTP has weekly meetings"


@pytest.mark.parametrize(
    ("target", "override", "expected_origin"),
    [
        ("preview", None, "https://memora-preview.vercel.app"),
        ("production", None, "https://memora.vercel.app"),
        ("production", "https://memora.example.com", "https://memora.example.com"),
    ],
)
def test_vercel_runtime_uses_durable_adapters(
    postgres, monkeypatch, target, override, expected_origin
):
    import json

    from fastapi.testclient import TestClient

    from memora.vercel_app import create_vercel_app

    monkeypatch.setenv("MEMORA_DATABASE_URL", postgres.storage.dsn)
    monkeypatch.setenv(
        "MEMORA_IDENTITY_CONFIG",
        json.dumps(
            {"users": [{"id": "owner", "token": "vercel-test-owner-token", "role": "owner"}]}
        ),
    )
    monkeypatch.setenv("VERCEL_URL", "memora-preview.vercel.app")
    monkeypatch.setenv("VERCEL_ENV", target)
    monkeypatch.setenv("VERCEL_PROJECT_PRODUCTION_URL", "memora.vercel.app")
    if override:
        monkeypatch.setenv("MEMORA_PUBLIC_URL", override)
    else:
        monkeypatch.delenv("MEMORA_PUBLIC_URL", raising=False)
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    with TestClient(create_vercel_app()) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/assets/shared-app.js").status_code == 200
        response = client.post("/shared-context/api/join", json={"name": "Cloud user"})
        assert response.status_code == 201
        assert response.json()["team_url"] == f"{expected_origin}/"
