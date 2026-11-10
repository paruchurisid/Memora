from fastapi.testclient import TestClient

from memora import vercel_app
from memora.api import create_app


def test_entrypoint_build_import_needs_no_credentials(monkeypatch):
    monkeypatch.delenv("MEMORA_DATABASE_URL", raising=False)
    monkeypatch.delenv("MEMORA_IDENTITY_CONFIG", raising=False)
    app = vercel_app.create_vercel_app()
    assert app is not None


def test_runtime_requires_durable_storage_and_identities(monkeypatch):
    import pytest

    monkeypatch.delenv("MEMORA_DATABASE_URL", raising=False)
    with pytest.raises(ValueError, match="MEMORA_DATABASE_URL"):
        vercel_app.create_runtime_app()


def test_wrapper_serves_existing_app_and_assets(service, monkeypatch):
    monkeypatch.setenv("KTP_WIKI_SYNC_SECONDS", "0")
    monkeypatch.setattr(vercel_app, "create_runtime_app", lambda: create_app(service))
    with TestClient(vercel_app.create_vercel_app()) as client:
        assert client.get("/health").json() == {"status": "ok", "service": "memora"}
        assert client.get("/").status_code == 200
        assert client.get("/assets/shared-app.js").status_code == 200
        assert client.get("/memory/retrieve").status_code == 401
