import json
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from memora.api import create_app
from memora.shared_context import SharedContext


@pytest.fixture
def team_app(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    return create_app(service)


def test_eight_browsers_share_one_graph_with_isolated_private_chats(team_app):
    browsers = [TestClient(team_app) for _ in range(8)]
    try:
        ids = []
        for index, browser in enumerate(browsers):
            joined = browser.post("/shared-context/api/join", json={"name": f"Member {index + 1}"})
            assert joined.status_code == 201
            assert "HttpOnly" in joined.headers["set-cookie"]
            ids.append(joined.json()["user"])
        assert len(set(ids)) == 8
        assert len({browser.cookies.get("memora_participant") for browser in browsers}) == 8
        for browser in browsers:
            assert (
                browser.post("/shared-context/api/toggle", json={"share": True}).status_code == 200
            )

        def contribute(index):
            result = browsers[index].post(
                "/shared-context/api/chat",
                json={"prompt": f"Plan a team picnic, contribution {index}"},
            )
            assert result.status_code == 200
            return result.json()

        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(contribute, range(8)))
        for index, browser in enumerate(browsers):
            snapshot = browser.get("/shared-context/api/state").json()["state"]
            assert len(snapshot["participants"]) == 8
            assert len(snapshot["shared"]) == 8
            assert set(snapshot["memory"]) == {ids[index]}
            assert "sessions" not in snapshot
            assert all(
                isinstance(node["turn_id"], int)
                for node in snapshot["graph"]["nodes"]
                if node["type"] == "exchange"
            )
            node_ids = {node["id"] for node in snapshot["graph"]["nodes"]}
            assert all(
                edge["source"] in node_ids and edge["target"] in node_ids
                for edge in snapshot["graph"]["edges"]
            )

        first, second = browsers[:2]
        first.post("/shared-context/api/toggle", json={"share": False})
        first.post(
            "/shared-context/api/chat", json={"prompt": "My private appointment code is blue-owl"}
        )
        assert "blue-owl" not in json.dumps(second.get("/shared-context/api/state").json())
        assert second.get(f"/shared-context/api/state?participant={ids[0]}").status_code == 403
        for route, body in [
            ("chat", {"prompt": "spoof"}),
            ("chat/stream", {"prompt": "spoof"}),
            ("toggle", {"share": True}),
            ("profile", {"name": "spoof"}),
            ("select", {}),
        ]:
            assert (
                second.post(
                    f"/shared-context/api/{route}", json={**body, "participant": ids[0]}
                ).status_code
                == 403
            )
        anonymous = TestClient(team_app)
        assert anonymous.get("/shared-context/api/state").json()["state"]["memory"] == {}
        assert (
            anonymous.post(
                "/shared-context/api/chat",
                headers={"X-Memora-Participant": ids[0]},
                json={"prompt": "spoof"},
            ).status_code
            == 401
        )
        assert first.post("/shared-context/api/reset", json={}).status_code == 401
        anonymous.close()
    finally:
        for browser in browsers:
            browser.close()


def test_local_hard_reset_clears_all_chats_notes_and_sessions(team_app, service):
    with TestClient(team_app, client=("127.0.0.1", 50000)) as browser:
        first = browser.post("/shared-context/api/join", json={"name": "Alex"}).json()["user"]
        browser.post("/shared-context/api/toggle", json={"share": True})
        assert browser.post("/shared-context/api/chat", json={"prompt": "Demo note"}).status_code == 200
        browser.post("/shared-context/api/join", json={"name": "Jordan"})
        old_cookie = browser.cookies.get("memora_participant")
        assert len(browser.get("/shared-context/api/state").json()["state"]["participants"]) == 2
        reset = browser.post("/shared-context/api/reset", json={})
        assert reset.status_code == 200
        assert reset.json()["state"]["participants"] == []
        assert reset.json()["state"]["shared"] == []
        assert browser.cookies.get("memora_participant") is None
        assert not (service.storage.directory / "shared_context.json").exists()
        browser.cookies.set("memora_participant", old_cookie)
        state = browser.get("/shared-context/api/state").json()["state"]
        assert state["viewer_id"] is None
        assert state["owned_participants"] == []
        assert state["memory"] == {}
        assert first not in state["names"]


def test_added_chats_and_sessions_survive_restart(team_app, service):
    browser = TestClient(team_app)
    first = browser.post("/shared-context/api/join", json={"name": "Sam"}).json()["user"]
    browser.post("/shared-context/api/chat", json={"prompt": "Plan a weekend"})
    second = browser.post("/shared-context/api/join", json={"name": "Travel planning"}).json()[
        "user"
    ]
    assert first != second
    assert browser.get("/shared-context/api/state").json()["state"]["owned_participants"] == [
        first,
        second,
    ]
    browser.post("/shared-context/api/select", json={"participant": first})
    browser.post("/shared-context/api/profile", json={"name": "Sam's plans"})
    cookie = browser.cookies.get("memora_participant")
    browser.close()
    restarted = TestClient(create_app(service))
    restarted.cookies.set("memora_participant", cookie)
    data = restarted.get("/shared-context/api/state").json()["state"]
    assert data["viewer_id"] == first
    assert data["names"][first] == "Sam's plans"
    assert len(data["memory"][first]) == 1
    assert set(data["owned_participants"]) == {first, second}
    assert (
        restarted.get(f"/shared-context/api/state?participant={second}").json()["state"]["memory"][
            second
        ]
        == []
    )
    restarted.close()


def test_stream_returns_only_owners_history_and_shared_graph(team_app):
    browser = TestClient(team_app)
    participant = browser.post("/shared-context/api/join", json={"name": "Sam"}).json()["user"]
    browser.post("/shared-context/api/toggle", json={"share": True})
    response = browser.post(
        "/shared-context/api/chat/stream", json={"prompt": "Choose picnic snacks"}
    )
    assert response.status_code == 200
    events = [
        json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")
    ]
    assert events[0]["type"] == "token"
    assert events[-1]["type"] == "done"
    assert events[-1]["state"]["owned_participants"] == [participant]
    assert events[-1]["state"]["shared"][0]["author"] == participant
    browser.close()


def test_legacy_data_migrates_without_exposing_private_history(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    path = tmp_path / "shared_context.json"
    old = {
        "share": {"participant-a": True},
        "memory": {"participant-a": [{"id": 1, "prompt": "private", "response": "private reply"}]},
        "shared": [
            {"id": 1, "author": "participant-a", "summary": "A public note", "source_turn": 1}
        ],
        "next_turn": 2,
        "next_entry": 2,
    }
    path.write_text(json.dumps(old), encoding="utf-8")
    context = SharedContext(path)
    snapshot = context.snapshot()
    assert snapshot["names"]["participant-a"] == "Alex"
    assert snapshot["memory"] == {}
    assert "private reply" not in json.dumps(snapshot)
    context.join("New teammate")
    assert json.loads(path.read_text())["memory"]["participant-a"] == old["memory"]["participant-a"]


def test_same_chat_cannot_overlap_replies(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    context = SharedContext()
    _, participant = context.join("Sam")
    stream = context.chat_stream(participant, "Plan a picnic")
    assert next(stream)["type"] == "token"
    with pytest.raises(RuntimeError, match="already replying"):
        context.chat(participant, "Another message")
    list(stream)
    assert context.chat(participant, "Next message")


def test_share_switch_only_publishes_opted_in_turns_and_excludes_private_context(team_app):
    context = team_app.state.shared_context
    context.provider = "test"
    context.model = "test"
    context.api_key = "test"
    model_requests = []

    def reply(messages, model):
        model_requests.append(messages)
        return f"Reply to {messages[-1]['content']}"

    context._llm = reply
    with TestClient(team_app) as owner:
        teammate = TestClient(team_app)
        participant = owner.post("/shared-context/api/join", json={"name": "Sam"}).json()["user"]
        teammate.post("/shared-context/api/join", json={"name": "Morgan"})
        assert owner.get("/shared-context/api/state").json()["state"]["share"][participant] is False
        owner.post("/shared-context/api/chat", json={"prompt": "private-secret-before"})
        for share, prompt in [
            (True, "Public picnic plan"),
            (False, "private-secret-after"),
            (True, "Public snack plan"),
        ]:
            toggled = owner.post("/shared-context/api/toggle", json={"share": share})
            assert toggled.status_code == 200
            assert toggled.json()["state"]["share"][participant] is share
            owner.post("/shared-context/api/chat", json={"prompt": prompt})
        snapshot = owner.get("/shared-context/api/state").json()["state"]
        assert [turn["visibility"] for turn in snapshot["memory"][participant]] == [
            "private",
            "shared",
            "private",
            "shared",
        ]
        assert len(snapshot["shared"]) == 2
        private_ids = {
            f"turn-{participant}-{turn['id']}"
            for turn in snapshot["memory"][participant]
            if turn["visibility"] == "private"
        }
        graph = snapshot["graph"]
        assert private_ids == {
            node["id"]
            for node in graph["nodes"]
            if node.get("visibility") == "private"
        }
        for private_id in private_ids:
            touching = [
                edge
                for edge in graph["edges"]
                if private_id in (edge["source"], edge["target"])
            ]
            assert len(touching) == 1
            assert touching[0]["type"] == "private"
            assert touching[0]["source"] == participant
            assert touching[0]["target"] == private_id
        for request in (model_requests[1], model_requests[3]):
            assert "private-secret" not in json.dumps(request)
        # Private replies can still use this chat's private history.
        assert "private-secret-before" in json.dumps(model_requests[2])
        public = teammate.get("/shared-context/api/state").json()["state"]
        assert "private-secret" not in json.dumps(public)
        assert not any(node.get("visibility") == "private" for node in public["graph"]["nodes"])
        assert len(public["shared"]) == 2
        for invalid in ("false", 1, None):
            assert (
                owner.post("/shared-context/api/toggle", json={"share": invalid}).status_code == 422
            )
        other = owner.post("/shared-context/api/join", json={"name": "Private plans"}).json()[
            "user"
        ]
        assert owner.get("/shared-context/api/state").json()["state"]["share"][other] is False
        owner.post("/shared-context/api/select", json={"participant": participant})
        assert owner.get("/shared-context/api/state").json()["state"]["share"][participant] is True
        restored = SharedContext(context.path)
        assert restored.snapshot(participant)["share"][participant] is True
        teammate.close()


@pytest.mark.parametrize("initial_share", [False, True])
def test_sharing_setting_is_captured_when_reply_starts(monkeypatch, initial_share):
    monkeypatch.setenv("LLM_MODEL", "")
    context = SharedContext()
    _, participant = context.join("Sam")
    context.toggle(participant, initial_share)
    stream = context.chat_stream(participant, "Plan a picnic")
    assert next(stream)["type"] == "token"
    context.toggle(participant, not initial_share)
    list(stream)
    snapshot = context.snapshot(participant)
    assert snapshot["memory"][participant][0]["visibility"] == (
        "shared" if initial_share else "private"
    )
    assert len(snapshot["shared"]) == int(initial_share)
