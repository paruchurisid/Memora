import pytest
from fastapi.testclient import TestClient

from memora.api import create_app


@pytest.fixture
def console(service):
    with TestClient(create_app(service)) as client:
        yield client


def headers(service, name="alice"):
    return {"Authorization": f"Bearer {service.identities.users[name].token}"}


def call(console, service, name, arguments=None, user="alice"):
    response = console.post(
        "/console/call",
        headers=headers(service, user),
        json={"name": name, "arguments": arguments or {}},
    )
    assert response.status_code == 200
    return response.json()


def test_public_console_contains_no_credentials_or_memories(console, service):
    response = console.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "Every conversation. One shared context." in response.text
    assert 'id="graph"' in response.text
    assert "/assets/shared-app.js" in response.text
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert response.headers["cache-control"] == "no-store"
    for user in service.identities.users.values():
        assert user.token not in response.text
    for asset in ("app.js", "style.css", "favicon.svg"):
        assert console.get(f"/assets/{asset}").status_code == 200
    assert console.get("/assets/../auth.py").status_code == 404
    assert console.get("/api").json()["service"] == "Memora"


def test_console_endpoints_require_authentication(console):
    for path in ("/console/identity", "/console/tools"):
        assert console.get(path).status_code == 401
    assert console.post("/console/call", json={"name": "list"}).status_code == 401


def test_identity_does_not_disclose_token_or_other_users(console, service):
    response = console.get("/console/identity", headers=headers(service)).json()
    assert response == {"id": "alice", "role": "owner", "teams": ["research"], "is_admin": True}


def test_sdk_discovery_and_response_envelope(console, service):
    tools = console.get("/console/tools", headers=headers(service)).json()
    assert len(tools) == 27
    assert {
        "memory.query",
        "memory.propose",
        "memory.diff",
        "memory.commit",
        "memory.forget",
        "memory.branch",
        "memory.merge",
        "memory.revert",
        "memory.publish",
    } <= {tool["name"] for tool in tools}
    assert all(tool["inputSchema"]["type"] == "object" for tool in tools)
    stored = call(console, service, "store", {"content": "Browser memory", "tags": ["console"]})
    assert stored["isError"] is False
    assert stored["content"][0]["type"] == "text"
    event_id = stored["structuredContent"]["id"]
    listed = call(console, service, "retrieve", {"tag": "console"})
    assert listed["structuredContent"]["result"][0]["id"] == event_id
    assert call(console, service, "list", user="bob")["structuredContent"]["result"] == []
    denied = call(console, service, "conflicts", {"event_id": event_id}, user="bob")
    assert denied["isError"] is True
    assert "Event not found" in denied["content"][0]["text"]


def test_bridge_cannot_spoof_user_or_promote_viewer(console, service):
    stored = call(console, service, "store", {"content": "Spoof attempt", "user_id": "bob"})
    # SDK ignores unknown arguments; author still comes exclusively from the authenticated user.
    assert stored["isError"] is False
    events = call(console, service, "list")["structuredContent"]["result"]
    assert events[0]["created_by"] == "alice"
    denied = call(console, service, "store", {"content": "Cannot write"}, user="viewer")
    assert denied["isError"] is True


def test_errors_are_visible_mcp_envelopes(console, service):
    for name, arguments in [
        ("unknown_tool", {}),
        ("store", {}),
        ("store", {"content": " "}),
        ("retrieve", {"limit": 0}),
    ]:
        result = call(console, service, name, arguments)
        assert result["isError"] is True
        assert result["content"][0]["text"]


def test_conflict_roundtrip_uses_same_memory_as_rest(console, service):
    stored = call(
        console,
        service,
        "store",
        {
            "content": "Report",
            "context_tag": "shared",
            "access_rules": {"owner": ["alice"], "editors": ["bob"]},
            "perspective": {"interpretation": "Routine", "confidence": 0.9},
        },
    )
    event_id = stored["structuredContent"]["id"]
    variant = call(
        console,
        service,
        "add_perspective",
        {
            "event_id": event_id,
            "interpretation": "Escalation",
            "confidence": 0.7,
            "expected_version": 1,
        },
        user="bob",
    )
    winner = variant["structuredContent"]["perspective_id"]
    resolved = call(
        console,
        service,
        "resolve_conflict",
        {
            "event_id": event_id,
            "perspective_id": winner,
            "reason": "Confirmed by operator",
            "expected_version": 2,
        },
    )
    assert resolved["isError"] is False
    event = console.get("/memory/list", headers=headers(service, "bob")).json()[0]
    assert event["resolved_perspective"] == winner
    stale = call(
        console,
        service,
        "resolve_conflict",
        {
            "event_id": event_id,
            "perspective_id": winner,
            "reason": "Old version",
            "expected_version": 2,
        },
    )
    assert stale["isError"] is True
    assert "Version conflict" in stale["content"][0]["text"]
