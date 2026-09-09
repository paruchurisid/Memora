import pytest
from fastapi.testclient import TestClient

from memora.api import create_app


@pytest.fixture
def client(service):
    with TestClient(create_app(service)) as client:
        yield client


def auth(service, name="alice"):
    return {"Authorization": f"Bearer {service.identities.users[name].token}"}


@pytest.mark.parametrize(
    "path",
    ["/memory/list", "/memory/retrieve", "/memory/stats", "/memory/conflicts?event_id=unknown"],
)
def test_reads_require_auth(client, path):
    assert client.get(path).status_code == 401
    assert client.get(path, headers={"Authorization": "Bearer invalid"}).status_code == 401


def test_http_lifecycle_and_identity_binding(client, service):
    alice, bob, viewer = (auth(service, name) for name in ("alice", "bob", "viewer"))
    response = client.post(
        "/memory/store",
        headers=alice,
        json={
            "content": "Release report",
            "user_id": "alice",
            "context_tag": "shared",
            "tags": ["release"],
            "access_rules": {"owner": ["alice"], "editors": ["bob"], "viewers": ["viewer"]},
            "perspective": {"interpretation": "routine", "confidence": 0.9},
        },
    )
    assert response.status_code == 201
    event_id = response.json()["id"]
    assert client.get("/memory/list?user_id=alice", headers=bob).status_code == 403
    assert (
        client.post(
            "/memory/store", headers=bob, json={"content": "spoof", "user_id": "alice"}
        ).status_code
        == 403
    )
    assert client.get("/memory/retrieve?tag=release", headers=viewer).json()[0]["id"] == event_id
    assert client.get("/memory/list?limit=0", headers=bob).status_code == 422
    variant = client.post(
        "/memory/perspectives",
        headers=bob,
        json={
            "event_id": event_id,
            "interpretation": "urgent",
            "confidence": 0.8,
            "expected_version": 1,
        },
    )
    assert variant.status_code == 200
    winner = variant.json()["perspective_id"]
    resolution = {
        "event_id": event_id,
        "perspective_id": winner,
        "reason": "Confirmed",
        "expected_version": 2,
    }
    assert client.post("/memory/resolve", headers=viewer, json=resolution).status_code == 403
    assert client.post("/memory/resolve", headers=alice, json=resolution).status_code == 200
    assert client.post("/memory/resolve", headers=alice, json=resolution).status_code == 409
    conflict = client.get(f"/memory/conflicts?event_id={event_id}", headers=bob).json()
    assert conflict["resolution"]["winner"] == winner
    assert client.get("/memory/stats", headers=viewer).json()["conflict_rate"] == 1
    assert (
        client.post(
            "/memory/archive", headers=alice, json={"event_id": event_id, "expected_version": 3}
        ).status_code
        == 200
    )
    assert client.get("/memory/list", headers=bob).json() == []
    assert len(client.get("/memory/list?include_archived=true", headers=bob).json()) == 1


def test_private_metadata_is_not_exposed(client, service):
    event_id = client.post(
        "/memory/store", headers=auth(service), json={"content": "secret"}
    ).json()["id"]
    headers = auth(service, "outsider")
    assert client.get("/memory/stats", headers=headers).json()["total_events"] == 0
    assert client.get(f"/memory/conflicts?event_id={event_id}", headers=headers).status_code == 404
    assert (
        client.post(
            "/memory/perspectives",
            headers=headers,
            json={"event_id": event_id, "interpretation": "attack"},
        ).status_code
        == 404
    )
