import pytest

from memora.auth import IdentityRegistry
from memora.models import Config
from memora.service import MemoryService
from memora.storage import JsonStorage


@pytest.fixture
def identities():
    return IdentityRegistry(
        Config.model_validate(
            {
                "users": [
                    {
                        "id": "alice",
                        "token": "alice-test-token-0001",
                        "role": "owner",
                        "teams": ["research"],
                    },
                    {"id": "bob", "token": "bob-test-token-000002", "teams": ["research"]},
                    {
                        "id": "viewer",
                        "token": "viewer-test-token-03",
                        "role": "viewer",
                        "teams": ["research"],
                    },
                    {"id": "outsider", "token": "outsider-test-token4", "teams": []},
                ]
            }
        )
    )


@pytest.fixture
def service(tmp_path, identities):
    return MemoryService(JsonStorage(tmp_path / "data"), identities)


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture(autouse=True)
def disable_background_wiki_network(monkeypatch):
    monkeypatch.setenv("KTP_WIKI_SYNC_SECONDS", "0")
