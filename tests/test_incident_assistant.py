import copy
import json
import threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest
from fastapi.testclient import TestClient

from memora.api import create_app


@pytest.fixture
def chat_app(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    return create_app(service)


@pytest.fixture
def responder(chat_app):
    with TestClient(chat_app) as browser:
        assert (
            browser.post("/shared-context/api/join", json={"name": "First responder"}).status_code
            == 201
        )
        yield browser


def create_incident(browser, title="Checkout incident", summary="Checkout failures increased"):
    result = browser.post(
        "/incidents/api/incidents",
        json={
            "title": title,
            "summary": summary,
            "affected_service": "checkout",
            "severity": "SEV2",
        },
    )
    assert result.status_code == 201, result.text
    return result.json()["incident"]


def path(incident):
    return f"/incidents/api/incidents/{incident['id']}"


def auth(service, name="bob"):
    return {"Authorization": f"Bearer {service.identities.users[name].token}"}


def model_stub(app, monkeypatch, tokens=None):
    provider = app.state.shared_context
    assert app.state.incident_assistant.provider is provider
    provider.provider = "test"
    provider.model = "incident-test-model"
    provider.api_key = "test-only-key"
    calls = []

    def complete(messages, num_predict=512):
        calls.append({"messages": copy.deepcopy(messages), "num_predict": num_predict})
        yield from tokens or ["Inspect the connection pool.", " Compare the deployment settings."]

    monkeypatch.setattr(provider, "completion_stream", complete)
    assert provider.live
    return calls


def events(response):
    assert response.status_code == 200, response.text
    assert response.headers["content-type"].startswith("text/event-stream")
    return [
        json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")
    ]


def chat(browser, incident, prompt, key=None, headers=None):
    body = {"prompt": prompt}
    if key is not None:
        body["idempotency_key"] = key
    return events(browser.post(path(incident) + "/chat/stream", json=body, headers=headers or {}))


def test_two_browsers_share_incident_chat_and_ai_uses_their_completed_context(
    chat_app, responder, monkeypatch
):
    calls = model_stub(chat_app, monkeypatch)
    incident = create_incident(responder)
    evidence = responder.post(
        path(incident) + "/updates",
        json={
            "kind": "evidence",
            "content": "Pool utilization is 100%, while networking is healthy.",
        },
    ).json()["incident"]
    with closing(TestClient(chat_app)) as teammate:
        teammate.post("/shared-context/api/join", json={"name": "Second responder"})
        first = chat(responder, incident, "What should we investigate first?", "first-question")
        assert first[0]["type"] == "start"
        assert first[0]["turn"]["status"] == "pending"
        assert first[-1]["type"] == "done"
        first_turn = first[-1]["turn"]
        assert first_turn["status"] == "complete"
        assert first_turn["author"]["name"] == "First responder"
        assert (
            first_turn["response"]
            == "".join(item["text"] for item in first if item["type"] == "token").strip()
        )
        assert first_turn["model"] == "incident-test-model"
        assert first_turn["context_version"] == evidence["version"]
        assert evidence["updates"][-1]["id"] in first_turn["context_update_ids"]
        observed = teammate.get(path(incident)).json()["incident"]
        assert observed["chat"] == [first_turn]

        second = chat(
            teammate, incident, "How do we check the proposed pool issue?", "second-question"
        )
        assert second[-1]["type"] == "done"
        second_turn = second[-1]["turn"]
        assert second_turn["author"]["name"] == "Second responder"
        assert first_turn["id"] in second_turn["context_turn_ids"]
        sent = json.dumps(calls[1]["messages"])
        assert first_turn["prompt"] in sent
        assert first_turn["response"] in sent
        assert "Pool utilization is 100%" in sent
        assert second_turn["prompt"] in sent
        assert any(message["role"] == "assistant" for message in calls[1]["messages"])
        assert responder.get(path(incident)).json()["incident"]["chat"] == [first_turn, second_turn]
        assert responder.get("/incidents/api/state").json()["incidents"][0]["chat"] == [
            first_turn,
            second_turn,
        ]


def test_ai_context_excludes_other_incidents_and_all_global_chats(chat_app, responder, monkeypatch):
    # Populate existing global chat while its configured model is disabled.
    assert (
        responder.post(
            "/shared-context/api/chat", json={"prompt": "GLOBAL-PRIVATE-SECRET"}
        ).status_code
        == 200
    )
    responder.post("/shared-context/api/toggle", json={"share": True})
    assert (
        responder.post(
            "/shared-context/api/chat", json={"prompt": "GLOBAL-SHARED-SECRET"}
        ).status_code
        == 200
    )
    other = create_incident(responder, "OTHER-INCIDENT-SECRET", "OTHER-INCIDENT-EVIDENCE")
    selected = create_incident(responder, "Selected outage", "Selected incident evidence")
    calls = model_stub(chat_app, monkeypatch, ["OTHER-INCIDENT-AI-SECRET"])
    before = responder.get("/shared-context/api/state").json()["state"]
    chat(responder, other, "OTHER-INCIDENT-QUESTION")

    # Keep the second call in the same recorder to inspect the selected context.
    def selected_reply(messages, num_predict=512):
        calls.append({"messages": copy.deepcopy(messages)})
        yield "Selected incident answer"

    monkeypatch.setattr(chat_app.state.shared_context, "completion_stream", selected_reply)
    selected_events = chat(responder, selected, "What do we know about the selected outage?")
    context = json.dumps(calls[-1]["messages"])
    assert "Selected incident evidence" in context
    assert "GLOBAL-PRIVATE-SECRET" not in context
    assert "GLOBAL-SHARED-SECRET" not in context
    assert "OTHER-INCIDENT" not in context
    assert "GLOBAL-PRIVATE-SECRET" not in json.dumps(selected_events)
    assert len(responder.get(path(selected)).json()["incident"]["chat"]) == 1
    assert len(responder.get(path(other)).json()["incident"]["chat"]) == 1
    assert responder.get("/shared-context/api/state").json()["state"] == before


def test_completed_shared_transcript_survives_restart_and_is_future_ai_context(
    chat_app, responder, service, monkeypatch
):
    model_stub(chat_app, monkeypatch, ["PERSISTED-AI-ANSWER"])
    incident = create_incident(responder)
    original = chat(responder, incident, "PERSISTED-USER-QUESTION")[-1]["turn"]
    with TestClient(create_app(service)) as restarted:
        restarted.cookies.set("memora_participant", responder.cookies.get("memora_participant"))
        assert restarted.get(path(incident)).json()["incident"]["chat"] == [original]
        calls = model_stub(restarted.app, monkeypatch, ["Restarted answer"])
        resumed = chat(restarted, incident, "Can you continue that investigation?")
        assert resumed[-1]["type"] == "done"
        assert original["id"] in resumed[-1]["turn"]["context_turn_ids"]
        assert "PERSISTED-AI-ANSWER" in json.dumps(calls[0]["messages"])
        assert "PERSISTED-USER-QUESTION" in json.dumps(calls[0]["messages"])


def test_missing_model_returns_503_without_creating_or_fabricating_a_turn(responder):
    incident = create_incident(responder)
    response = responder.post(path(incident) + "/chat/stream", json={"prompt": "Help investigate"})
    assert response.status_code == 503
    assert responder.get(path(incident)).json()["incident"] == incident


def test_chat_authentication_and_actor_binding(chat_app, responder, service, monkeypatch):
    model_stub(chat_app, monkeypatch)
    incident = create_incident(responder)
    route = path(incident) + "/chat/stream"
    with closing(TestClient(chat_app)) as anonymous:
        assert anonymous.post(route, json={"prompt": "Unauthorized"}).status_code == 401
    for header in ("Bearer invalid", "Bearer", "Basic abc"):
        assert (
            responder.post(
                route, headers={"Authorization": header}, json={"prompt": "Invalid identity"}
            ).status_code
            == 401
        )
    assert (
        responder.post(
            route, headers=auth(service, "viewer"), json={"prompt": "Viewer cannot write"}
        ).status_code
        == 403
    )
    for extra in ({"author": "another-user"}, {"actor": "human"}, {"status": "resolved"}):
        assert responder.post(route, json={"prompt": "Spoof", **extra}).status_code == 422
    assert (
        responder.post(
            route, headers={"Origin": "https://untrusted.example"}, json={"prompt": "Cross-origin"}
        ).status_code
        == 403
    )
    assert responder.get(path(incident)).json()["incident"]["chat"] == []
    result = chat(responder, incident, "Agent asks a question", headers=auth(service))
    assert result[-1]["type"] == "done"
    assert result[-1]["turn"]["author"]["id"] == "bob"
    assert result[-1]["turn"]["author"]["kind"] == "agent"


@pytest.mark.parametrize(
    "body", [{"prompt": " "}, {"prompt": "x" * 4001}, {"prompt": "OK", "idempotency_key": "x" * 81}]
)
def test_invalid_chat_requests_do_not_create_turns(responder, body):
    incident = create_incident(responder)
    assert responder.post(path(incident) + "/chat/stream", json=body).status_code == 422
    assert responder.get(path(incident)).json()["incident"]["chat"] == []


def test_idempotent_completed_request_replays_without_a_second_model_call(
    chat_app, responder, monkeypatch
):
    calls = model_stub(chat_app, monkeypatch)
    incident = create_incident(responder)
    first = chat(responder, incident, "Check the pool configuration", "request-one")
    again = chat(responder, incident, "Check the pool configuration", "request-one")
    assert again[-1]["type"] == "done"
    assert again[-1]["turn"] == first[-1]["turn"]
    assert len(calls) == 1
    assert len(responder.get(path(incident)).json()["incident"]["chat"]) == 1


def test_provider_failure_persists_safe_error_and_a_new_request_can_retry(
    chat_app, responder, monkeypatch
):
    model_stub(chat_app, monkeypatch)
    incident = create_incident(responder)
    calls = []

    def fail_provider(messages, num_predict=512):
        calls.append(copy.deepcopy(messages))
        yield "Partial model answer"
        raise RuntimeError("UNSAFE-PROVIDER-SECRET-DETAILS")

    monkeypatch.setattr(chat_app.state.shared_context, "completion_stream", fail_provider)
    failure = chat(responder, incident, "FAILED-QUESTION", "failed-request")
    assert failure[0]["type"] == "start"
    assert failure[-1]["type"] == "error"
    assert "UNSAFE-PROVIDER-SECRET-DETAILS" not in json.dumps(failure)
    saved = responder.get(path(incident)).json()["incident"]
    assert saved["chat"][-1]["status"] == "failed"
    assert saved["chat"][-1]["error"]
    assert saved["chat"][-1]["completed_at"]
    assert "UNSAFE-PROVIDER-SECRET-DETAILS" not in json.dumps(saved)
    replay = chat(responder, incident, "FAILED-QUESTION", "failed-request")
    assert replay[-1]["type"] == "error"
    assert len(calls) == 1
    assert len(responder.get(path(incident)).json()["incident"]["chat"]) == 1

    successful_calls = model_stub(chat_app, monkeypatch, ["Successful retry"])
    retried = chat(responder, incident, "Try again using confirmed evidence", "retry-request")
    assert retried[-1]["type"] == "done"
    assert len(retried[-1]["incident"]["chat"]) == 2
    assert "Partial model answer" not in json.dumps(successful_calls[0]["messages"])
    assert "FAILED-QUESTION" not in json.dumps(successful_calls[0]["messages"])


def test_pending_turn_is_persisted_and_simultaneous_request_gets_409(
    chat_app, responder, monkeypatch
):
    model_stub(chat_app, monkeypatch)
    incident = create_incident(responder)
    entered = threading.Event()
    release = threading.Event()

    def wait_provider(messages, num_predict=512):
        entered.set()
        assert release.wait(timeout=10), "Test did not release its stub provider"
        yield "Completed after the other browser checked"

    monkeypatch.setattr(chat_app.state.shared_context, "completion_stream", wait_provider)
    with closing(TestClient(chat_app)) as teammate, ThreadPoolExecutor(max_workers=1) as pool:
        teammate.post("/shared-context/api/join", json={"name": "Second responder"})
        running = pool.submit(chat, responder, incident, "First request", "pending-request")
        try:
            assert entered.wait(timeout=5)
            pending = teammate.get(path(incident)).json()["incident"]
            assert len(pending["chat"]) == 1
            assert pending["chat"][0]["status"] == "pending"
            assert pending["chat"][0]["prompt"] == "First request"
            response = teammate.post(
                path(incident) + "/chat/stream", json={"prompt": "Simultaneous request"}
            )
            assert response.status_code == 409
            duplicate = responder.post(
                path(incident) + "/chat/stream",
                json={"prompt": "First request", "idempotency_key": "pending-request"},
            )
            assert duplicate.status_code == 409
        finally:
            release.set()
        assert running.result(timeout=5)[-1]["type"] == "done"
    assert len(responder.get(path(incident)).json()["incident"]["chat"]) == 1


def test_abandoned_stream_marks_pending_turn_failed(chat_app, responder, monkeypatch):
    from memora.incidents import IncidentChatInput

    model_stub(chat_app, monkeypatch, ["First token", "Second token"])
    incident = create_incident(responder)
    actor = responder.get("/incidents/api/state").json()["actor"]
    assistant = chat_app.state.incident_assistant
    run = assistant.prepare(actor, incident["id"], IncidentChatInput(prompt="Abandoned request"))
    stream = assistant.events(run)
    assert next(stream)["type"] == "start"
    assert next(stream)["type"] == "token"
    stream.close()
    saved = responder.get(path(incident)).json()["incident"]
    assert saved["chat"][-1]["status"] == "failed"
    assert saved["chat"][-1]["error"]
    retried = chat(responder, incident, "Continue after the disconnect")
    assert retried[-1]["type"] == "done"


def test_ai_chat_does_not_change_human_decisions_or_fetch_raw_evidence(
    chat_app, responder, service, monkeypatch
):
    model_stub(chat_app, monkeypatch, ["I recommend monitoring before changing status."])
    incident = create_incident(responder)
    evidence = responder.post(
        path(incident) + "/updates",
        json={
            "kind": "evidence",
            "content": "Log excerpt supplied directly by the responder.",
            "source_url": "http://127.0.0.1:1/do-not-fetch",
        },
    ).json()["incident"]
    resolved = responder.patch(
        path(incident),
        json={
            "expected_version": evidence["version"],
            "status": "resolved",
            "root_cause": "Pool settings changed",
            "resolution": "Restored pool settings",
        },
    )
    assert resolved.status_code == 200
    before = resolved.json()["incident"]
    memory_files = {
        name: (service.storage.directory / f"{name}.json").read_bytes()
        if (service.storage.directory / f"{name}.json").exists()
        else None
        for name in service.storage.files
    }

    def forbid_fetch(*args, **kwargs):
        pytest.fail("Incident evidence links must not be fetched")

    monkeypatch.setattr(urllib.request, "urlopen", forbid_fetch)
    result = chat(responder, incident, "Should we reopen this incident?")
    assert result[-1]["type"] == "done"
    after = responder.get(path(incident)).json()["incident"]
    assert {key: value for key, value in after.items() if key not in {"chat", "updated_at"}} == {
        key: value for key, value in before.items() if key not in {"chat", "updated_at"}
    }
    assert after["status"] == "resolved"
    assert len(after["chat"]) == 1
    assert memory_files == {
        name: (service.storage.directory / f"{name}.json").read_bytes()
        if (service.storage.directory / f"{name}.json").exists()
        else None
        for name in service.storage.files
    }


def test_large_context_is_bounded_and_records_only_evidence_and_history_sent(
    chat_app, responder, monkeypatch
):
    incident = create_incident(responder)
    for index in range(20):
        response = responder.post(
            path(incident) + "/updates",
            json={"kind": "evidence", "content": f"EVIDENCE-{index:02d}: " + "x" * 4000},
        )
        assert response.status_code == 201
        incident = response.json()["incident"]
    model_stub(chat_app, monkeypatch, ["Earlier analysis: " + "y" * 5000])
    previous = [
        chat(responder, incident, f"PREVIOUS-QUESTION-{index}")[-1]["turn"] for index in range(3)
    ]
    calls = model_stub(chat_app, monkeypatch, ["Focused current answer"])
    latest = chat(responder, incident, "CURRENT-QUESTION")[-1]["turn"]
    messages = calls[0]["messages"]
    text = json.dumps(messages)
    assert sum(len(message["content"]) for message in messages) < 16000
    assert "CURRENT-QUESTION" in messages[-1]["content"]
    assert "EVIDENCE-19" in text
    assert "EVIDENCE-00" not in text
    assert latest["context_update_ids"]
    assert len(latest["context_update_ids"]) < len(incident["updates"])
    assert all(update_id in text for update_id in latest["context_update_ids"])
    assert previous[-1]["id"] in latest["context_turn_ids"]
    assert previous[0]["id"] not in latest["context_turn_ids"]
    for prior in previous:
        assert (prior["prompt"] in text) == (prior["id"] in latest["context_turn_ids"])


def test_mcp_shared_ai_chat_is_visible_in_rest_and_bound_to_agent_identity(
    chat_app, responder, service, monkeypatch
):
    from memora.shared_context import SharedContext

    monkeypatch.setenv("LLM_PROVIDER", "test")
    monkeypatch.setenv("LLM_MODEL", "incident-test-model")
    monkeypatch.setenv("LLM_API_KEY", "test-only-key")
    calls = []

    def completion(provider, messages, num_predict=512):
        calls.append(copy.deepcopy(messages))
        yield "Agent AI investigation answer"

    monkeypatch.setattr(SharedContext, "completion_stream", completion)
    incident = create_incident(responder)
    tools = responder.get("/console/tools", headers=auth(service)).json()
    assert "incident.chat" in {tool["name"] for tool in tools}
    request = {
        "name": "incident.chat",
        "arguments": {
            "incident_id": incident["id"],
            "prompt": "MCP-INVESTIGATION-QUESTION",
            "idempotency_key": "mcp-request",
        },
    }
    first = responder.post("/console/call", headers=auth(service), json=request)
    assert first.status_code == 200
    payload = first.json()
    assert payload["isError"] is False, payload
    turn = payload["structuredContent"]["turn"]
    assert turn["author"]["id"] == "bob"
    assert turn["author"]["kind"] == "agent"
    assert turn["response"] == "Agent AI investigation answer"
    saved = responder.get(path(incident)).json()["incident"]
    assert saved["chat"] == [turn]
    assert saved["status"] == incident["status"]
    assert saved["version"] == incident["version"]
    replay = responder.post("/console/call", headers=auth(service), json=request)
    assert replay.json()["structuredContent"]["turn"] == turn
    assert len(calls) == 1
    viewer = responder.post("/console/call", headers=auth(service, "viewer"), json=request)
    assert viewer.json()["isError"] is True
    assert responder.get(path(incident)).json()["incident"]["chat"] == [turn]

    browser_calls = model_stub(
        chat_app, monkeypatch, ["Browser continues the shared investigation"]
    )
    continued = chat(responder, incident, "Continue the agent's investigation")
    assert continued[-1]["type"] == "done"
    assert "MCP-INVESTIGATION-QUESTION" in json.dumps(browser_calls[0]["messages"])
    assert turn["id"] in continued[-1]["turn"]["context_turn_ids"]
