import json
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest
from fastapi.testclient import TestClient

from memora.api import create_app


@pytest.fixture
def incident_app(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    return create_app(service)


@pytest.fixture
def human(incident_app):
    with TestClient(incident_app) as browser:
        joined = browser.post("/shared-context/api/join", json={"name": "On-call engineer"})
        assert joined.status_code == 201
        yield browser


def auth(service, name="bob"):
    return {"Authorization": f"Bearer {service.identities.users[name].token}"}


def incident_body(**overrides):
    return {
        "title": "Checkout failures after deployment",
        "summary": "Checkout error rate increased to 18% after deployment.",
        "affected_service": "checkout-api",
        "severity": "SEV2",
        "owner": "On-call engineer",
        **overrides,
    }


def create(browser, **overrides):
    response = browser.post("/incidents/api/incidents", json=incident_body(**overrides))
    assert response.status_code == 201, response.text
    return response.json()["incident"]


def add(browser, incident, kind="update", content="Checking the logs", **extra):
    response = browser.post(
        f"/incidents/api/incidents/{incident['id']}/updates",
        json={"kind": kind, "content": content, **extra},
    )
    assert response.status_code == 201, response.text
    return response.json()["incident"]


def test_incident_mode_has_a_separate_page_without_credentials(incident_app, service):
    with TestClient(incident_app) as browser:
        page = browser.get("/incidents")
        assert page.status_code == 200
        assert page.headers["content-type"].startswith("text/html")
        assert "incident" in page.text.lower()
        assert page.text != browser.get("/").text
        assert page.headers["cache-control"] == "no-store"
        assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
        for user in service.identities.users.values():
            assert user.token not in page.text


def test_incident_reads_and_writes_require_a_session_or_valid_bearer(incident_app):
    with TestClient(incident_app) as browser:
        for path in ("/incidents/api/state", "/incidents/api/incidents/missing"):
            assert browser.get(path).status_code == 401
            assert browser.get(path, headers={"Authorization": "Bearer invalid"}).status_code == 401
        assert browser.post("/incidents/api/incidents", json=incident_body()).status_code == 401
        assert (
            browser.post(
                "/incidents/api/incidents/missing/updates", json={"content": "Untrusted update"}
            ).status_code
            == 401
        )


def test_two_browsers_see_direct_updates_without_changing_private_chats(
    incident_app, human, monkeypatch
):
    with closing(TestClient(incident_app)) as teammate:
        assert (
            teammate.post("/shared-context/api/join", json={"name": "Second responder"}).status_code
            == 201
        )
        assert (
            human.post(
                "/shared-context/api/chat", json={"prompt": "private-first-secret"}
            ).status_code
            == 200
        )
        assert (
            teammate.post(
                "/shared-context/api/chat", json={"prompt": "private-second-secret"}
            ).status_code
            == 200
        )
        before = [
            client.get("/shared-context/api/state").json()["state"] for client in (human, teammate)
        ]

        incident = create(human)
        assert incident["status"] == "investigating"
        assert incident["version"] == 1
        state = teammate.get("/incidents/api/state").json()
        assert state["incidents"][0]["id"] == incident["id"]
        assert state["actor"]["name"] == "Second responder"
        assert state["actor"]["kind"] == "human"
        assert state["actor"]["can_write"] is True

        incident = add(teammate, incident, "hypothesis", "The connection pool is exhausted.")
        hypothesis = incident["updates"][-1]
        assert hypothesis["review"] is None
        assert hypothesis["author"]["name"] == "Second responder"
        assert hypothesis["author"]["kind"] == "human"

        def fail_fetch(*args, **kwargs):
            pytest.fail("Incident evidence URLs must not be fetched")

        monkeypatch.setattr(urllib.request, "urlopen", fail_fetch)
        incident = add(
            human,
            incident,
            "evidence",
            "The connection pool was full before checkout errors began.",
            source_url="http://127.0.0.1:1/never-fetch-this",
        )
        evidence = incident["updates"][-1]
        incident = add(
            teammate,
            incident,
            "summary",
            "Pool saturation preceded the checkout errors; deployment cause is unconfirmed.",
            source_update_ids=[hypothesis["id"], evidence["id"]],
        )
        observed = human.get(f"/incidents/api/incidents/{incident['id']}").json()["incident"]
        assert observed == incident
        assert observed["updates"][-1]["source_update_ids"] == [hypothesis["id"], evidence["id"]]
        for index, client in enumerate((human, teammate)):
            assert client.get("/shared-context/api/state").json()["state"] == before[index]
        assert "private-first-secret" not in json.dumps(observed)
        assert "private-second-secret" not in json.dumps(observed)


def test_incidents_survive_restart_without_writing_memory_files(human, service):
    directory = service.storage.directory
    before = {
        name: (directory / f"{name}.json").read_bytes()
        if (directory / f"{name}.json").exists()
        else None
        for name in service.storage.files
    }
    incident = add(human, create(human), "action", "Roll back the deployment.")
    cookie = human.cookies.get("memora_participant")
    assert (directory / "incidents.json").exists()
    with TestClient(create_app(service)) as restarted:
        restarted.cookies.set("memora_participant", cookie)
        assert (
            restarted.get(f"/incidents/api/incidents/{incident['id']}").json()["incident"]
            == incident
        )
        assert restarted.get("/incidents/api/state").json()["incidents"] == [incident]
    after = {
        name: (directory / f"{name}.json").read_bytes()
        if (directory / f"{name}.json").exists()
        else None
        for name in service.storage.files
    }
    assert after == before


@pytest.mark.parametrize("authorization", ["", "Bearer", "Basic example"])
def test_malformed_agent_credentials_cannot_fall_back_to_human_cookie(human, authorization):
    incident = create(human)
    path = f"/incidents/api/incidents/{incident['id']}"
    headers = {"Authorization": authorization}
    assert human.get("/incidents/api/state", headers=headers).status_code == 401
    assert (
        human.patch(
            path,
            headers=headers,
            json={"expected_version": incident["version"], "status": "monitoring"},
        ).status_code
        == 401
    )
    assert human.get(path).json()["incident"] == incident


def test_management_requires_fresh_version_and_human_resolution(human):
    incident = create(human)
    path = f"/incidents/api/incidents/{incident['id']}"
    changed = human.patch(
        path,
        json={"expected_version": 1, "status": "monitoring", "owner": "Database on-call"},
    )
    assert changed.status_code == 200
    incident = changed.json()["incident"]
    assert incident["owner"] == "Database on-call"
    assert incident["status"] == "monitoring"
    assert incident["version"] > 1
    assert human.patch(path, json={"expected_version": 1, "severity": "SEV1"}).status_code == 409

    for missing in ({}, {"root_cause": "Pool exhaustion"}, {"resolution": "Rollback"}):
        assert (
            human.patch(
                path,
                json={"expected_version": incident["version"], "status": "resolved", **missing},
            ).status_code
            == 400
        )
        assert human.get(path).json()["incident"] == incident

    resolved = human.patch(
        path,
        json={
            "expected_version": incident["version"],
            "status": "resolved",
            "root_cause": "The deployment reduced the connection pool size.",
            "resolution": "Rolled back and confirmed checkout errors returned to baseline.",
        },
    )
    assert resolved.status_code == 200
    incident = resolved.json()["incident"]
    assert incident["status"] == "resolved"
    assert incident["resolved_at"]
    resolution_entry = incident["updates"][-1]
    assert resolution_entry["kind"] == "resolution"
    assert resolution_entry["author"]["kind"] == "human"
    assert human.post(path + "/updates", json={"content": "More errors"}).status_code == 409
    assert (
        human.patch(
            path, json={"expected_version": incident["version"], "status": "monitoring"}
        ).status_code
        == 409
    )

    reopened = human.patch(
        path, json={"expected_version": incident["version"], "status": "investigating"}
    )
    assert reopened.status_code == 200
    incident = reopened.json()["incident"]
    assert incident["status"] == "investigating"
    assert incident["root_cause"] is None
    assert incident["resolution"] is None
    assert incident["resolved_at"] is None
    assert resolution_entry in incident["updates"]
    assert add(human, incident, content="Investigating the recurring errors.")


def test_hypothesis_reviews_preserve_original_and_previous_reviews(human):
    incident = add(human, create(human), "hypothesis", "The network is dropping connections.")
    hypothesis = incident["updates"][-1]
    path = f"/incidents/api/incidents/{incident['id']}/updates/{hypothesis['id']}/review"
    body = {
        "expected_version": incident["version"],
        "verdict": "supported",
        "rationale": "Packet-loss metrics initially increased.",
    }
    reviewed = human.post(path, json=body)
    assert reviewed.status_code == 200
    incident = reviewed.json()["incident"]
    first_review = incident["updates"][-1]
    assert first_review["kind"] == "review"
    assert first_review["source_update_ids"] == [hypothesis["id"]]
    assert human.post(path, json=body).status_code == 409

    revised = human.post(
        path,
        json={
            "expected_version": incident["version"],
            "verdict": "ruled_out",
            "rationale": "The metrics were from a different host; checkout networking is healthy.",
        },
    )
    assert revised.status_code == 200
    incident = revised.json()["incident"]
    reviewed_hypothesis = next(u for u in incident["updates"] if u["id"] == hypothesis["id"])
    assert reviewed_hypothesis["content"] == hypothesis["content"]
    assert reviewed_hypothesis["author"] == hypothesis["author"]
    assert reviewed_hypothesis["review"]["verdict"] == "ruled_out"
    assert reviewed_hypothesis["review"]["reviewed_by"]["kind"] == "human"
    assert first_review in incident["updates"]
    created_id = incident["updates"][0]["id"]
    assert (
        human.post(
            f"/incidents/api/incidents/{incident['id']}/updates/{created_id}/review",
            json={
                "expected_version": incident["version"],
                "verdict": "supported",
                "rationale": "X",
            },
        ).status_code
        == 400
    )


def test_bearer_agents_cannot_inherit_human_management_from_a_cookie(human, service):
    headers = auth(service)
    created = human.post("/incidents/api/incidents", headers=headers, json=incident_body())
    assert created.status_code == 201
    incident = created.json()["incident"]
    author = incident["updates"][0]["author"]
    assert author["id"] == "bob"
    assert author["kind"] == "agent"
    actor = human.get("/incidents/api/state", headers=headers).json()["actor"]
    assert actor["id"] == "bob"
    assert actor["kind"] == "agent"
    assert actor["can_write"] is True
    path = f"/incidents/api/incidents/{incident['id']}"
    added = human.post(
        path + "/updates",
        headers=headers,
        json={"kind": "hypothesis", "content": "Agent suspects pool saturation."},
    )
    assert added.status_code == 201
    incident = added.json()["incident"]
    hypothesis = incident["updates"][-1]
    assert hypothesis["author"]["id"] == "bob"
    assert (
        human.patch(
            path, headers=headers, json={"expected_version": incident["version"], "owner": "Agent"}
        ).status_code
        == 403
    )
    assert (
        human.patch(
            path,
            headers=headers,
            json={
                "expected_version": incident["version"],
                "status": "resolved",
                "root_cause": "Unreviewed conclusion",
                "resolution": "Claimed recovery",
            },
        ).status_code
        == 403
    )
    assert (
        human.post(
            path + f"/updates/{hypothesis['id']}/review",
            headers=headers,
            json={
                "expected_version": incident["version"],
                "verdict": "supported",
                "rationale": "X",
            },
        ).status_code
        == 403
    )
    assert (
        human.get("/incidents/api/state", headers={"Authorization": "Bearer invalid"}).status_code
        == 401
    )
    assert human.get(path).json()["incident"] == incident


def test_viewer_bearer_is_read_only_even_with_a_human_cookie(human, service):
    incident = add(human, create(human), "hypothesis", "A release regression caused this.")
    path = f"/incidents/api/incidents/{incident['id']}"
    headers = auth(service, "viewer")
    state = human.get("/incidents/api/state", headers=headers)
    assert state.status_code == 200
    assert state.json()["actor"]["can_write"] is False
    assert human.get(path, headers=headers).json()["incident"] == incident
    assert (
        human.post("/incidents/api/incidents", headers=headers, json=incident_body()).status_code
        == 403
    )
    assert (
        human.post(
            path + "/updates", headers=headers, json={"content": "Viewer mutation"}
        ).status_code
        == 403
    )
    assert (
        human.patch(
            path,
            headers=headers,
            json={"expected_version": incident["version"], "severity": "SEV1"},
        ).status_code
        == 403
    )
    assert (
        human.post(
            path + f"/updates/{incident['updates'][-1]['id']}/review",
            headers=headers,
            json={
                "expected_version": incident["version"],
                "verdict": "supported",
                "rationale": "X",
            },
        ).status_code
        == 403
    )


@pytest.mark.parametrize("identity", ["human", "agent"])
def test_summaries_require_existing_same_incident_sources(human, service, identity):
    incident = create(human)
    other = create(human, title="Another incident")
    headers = auth(service) if identity == "agent" else {}
    path = f"/incidents/api/incidents/{incident['id']}/updates"
    body = {"kind": "summary", "content": "A conclusion with its evidence."}
    for sources in (None, [], ["missing"], [other["updates"][0]["id"]]):
        request = body if sources is None else {**body, "source_update_ids": sources}
        assert human.post(path, headers=headers, json=request).status_code == 400
    cited = human.post(
        path,
        headers=headers,
        json={**body, "source_update_ids": [incident["updates"][0]["id"]]},
    )
    assert cited.status_code == 201
    assert cited.json()["incident"]["updates"][-1]["author"]["kind"] == identity


@pytest.mark.parametrize("field", ["author", "actor", "created_by", "author_kind"])
def test_clients_cannot_spoof_update_attribution(human, field):
    incident = create(human)
    path = f"/incidents/api/incidents/{incident['id']}/updates"
    assert human.post(path, json={"content": "Spoof", field: "another-person"}).status_code == 422
    assert human.get(f"/incidents/api/incidents/{incident['id']}").json()["incident"] == incident


@pytest.mark.parametrize(
    "overrides",
    [{"title": " "}, {"severity": "critical"}, {"status": "resolved"}, {"actor": "human"}],
)
def test_invalid_create_payloads_are_rejected(human, overrides):
    assert (
        human.post("/incidents/api/incidents", json=incident_body(**overrides)).status_code == 422
    )
    assert human.get("/incidents/api/state").json()["incidents"] == []


@pytest.mark.parametrize(
    "url",
    ["javascript:alert(1)", "file:///etc/passwd", "https://user:secret@example.com/logs"],
)
def test_unsafe_source_urls_are_rejected(human, url):
    incident = create(human)
    assert (
        human.post(
            f"/incidents/api/incidents/{incident['id']}/updates",
            json={"kind": "evidence", "content": "Logs", "source_url": url},
        ).status_code
        == 422
    )


def test_browser_mutations_reject_cross_origin_requests(human):
    assert (
        human.post(
            "/incidents/api/incidents",
            headers={"Origin": "https://untrusted.example"},
            json=incident_body(),
        ).status_code
        == 403
    )
    assert human.get("/incidents/api/state").json()["incidents"] == []
    assert (
        human.post(
            "/incidents/api/incidents",
            headers={"Origin": "http://testserver"},
            json=incident_body(),
        ).status_code
        == 201
    )


@pytest.mark.parametrize(
    "corrupt", ["{broken json", "[]", '{"schema_version":1,"incidents":{"bad":{}}}']
)
def test_corrupt_storage_returns_503_without_overwriting_data(human, service, corrupt):
    path = service.storage.directory / "incidents.json"
    path.write_text(corrupt, encoding="utf-8")
    assert human.get("/incidents/api/state").status_code == 503
    assert human.get("/incidents/api/incidents/missing").status_code == 503
    assert human.post("/incidents/api/incidents", json=incident_body()).status_code == 503
    assert path.read_text(encoding="utf-8") == corrupt


def test_concurrent_direct_updates_do_not_lose_timeline_entries(human):
    incident = create(human)
    path = f"/incidents/api/incidents/{incident['id']}/updates"

    def contribute(index):
        response = human.post(path, json={"content": f"Responder finding {index}"})
        assert response.status_code == 201, response.text
        return response.json()["incident"]["version"]

    with ThreadPoolExecutor(max_workers=4) as pool:
        versions = list(pool.map(contribute, range(8)))
    latest = human.get(f"/incidents/api/incidents/{incident['id']}").json()["incident"]
    assert len(set(versions)) == 8
    assert {u["content"] for u in latest["updates"] if u["kind"] == "update"} == {
        f"Responder finding {index}" for index in range(8)
    }


def test_mcp_incident_tools_share_rest_state_and_keep_agent_permissions(human, service):
    headers = auth(service)
    tools = human.get("/console/tools", headers=headers).json()
    names = {tool["name"] for tool in tools}
    assert {"incident.list", "incident.get", "incident.create", "incident.update"} <= names
    assert "incident.resolve" not in names
    assert "incident.review" not in names

    def call(name, arguments=None, as_viewer=False):
        result = human.post(
            "/console/call",
            headers=auth(service, "viewer") if as_viewer else headers,
            json={"name": name, "arguments": arguments or {}},
        )
        assert result.status_code == 200
        return result.json()

    created = call("incident.create", incident_body())
    assert created["isError"] is False
    incident = created["structuredContent"]["incident"]
    assert incident["updates"][0]["author"]["id"] == "bob"
    assert incident["updates"][0]["author"]["kind"] == "agent"
    added = call(
        "incident.update",
        {"incident_id": incident["id"], "kind": "evidence", "content": "Pool utilization is 100%."},
    )
    assert added["isError"] is False
    incident = added["structuredContent"]["incident"]
    summary = call(
        "incident.update",
        {
            "incident_id": incident["id"],
            "kind": "summary",
            "content": "The pool is saturated.",
            "source_update_ids": [incident["updates"][-1]["id"]],
        },
    )
    assert summary["isError"] is False
    incident = summary["structuredContent"]["incident"]
    fetched = call("incident.get", {"incident_id": incident["id"]})
    assert fetched["structuredContent"]["incident"] == incident
    assert call("incident.list")["structuredContent"]["incidents"] == [incident]
    assert human.get(f"/incidents/api/incidents/{incident['id']}").json()["incident"] == incident
    assert (
        call(
            "incident.update",
            {"incident_id": incident["id"], "content": "Viewer write"},
            as_viewer=True,
        )["isError"]
        is True
    )
    assert call("incident.create", incident_body(), as_viewer=True)["isError"] is True
    assert call("incident.list", as_viewer=True)["structuredContent"]["incidents"] == [incident]
    with service.storage.transaction() as state:
        assert state["events"] == {}


def test_fix_attempt_outcomes_are_shared_versioned_and_persisted(human, incident_app, service):
    incident = create(human)
    path = f"/incidents/api/incidents/{incident['id']}"
    response = human.post(path + "/attempts", json={"action": "Restart the checkout worker"})
    assert response.status_code == 201, response.text
    incident = response.json()["incident"]
    attempt = incident["attempts"][0]
    assert attempt["outcome"] == "not_tested"
    assert attempt["author"]["kind"] == "human"
    assert attempt["author"]["name"] == "On-call engineer"
    original_action = incident["updates"][-1]
    assert attempt["source_update_ids"] == [original_action["id"]]
    result_path = path + f"/attempts/{attempt['id']}"
    outcome = {
        "expected_version": incident["version"],
        "outcome": "temporary",
        "result": "Errors stopped for 15 minutes, then returned while the pool filled.",
    }
    # Another responder's evidence makes the earlier version stale.
    incident = add(human, incident, "evidence", "The connection count is increasing again.")
    assert human.patch(result_path, json=outcome).status_code == 409
    outcome["expected_version"] = incident["version"]
    changed = human.patch(result_path, json=outcome)
    assert changed.status_code == 200, changed.text
    incident = changed.json()["incident"]
    assert incident["attempts"][0]["outcome"] == "temporary"
    assert incident["attempts"][0]["result"] == outcome["result"]
    assert original_action in incident["updates"]
    assert incident["updates"][-1]["source_update_ids"] == [original_action["id"]]
    assert incident["status"] == "investigating"

    with closing(TestClient(incident_app)) as teammate:
        assert (
            teammate.post("/shared-context/api/join", json={"name": "Relief engineer"}).status_code
            == 201
        )
        assert teammate.get(path).json()["incident"] == incident
    with TestClient(create_app(service)) as restarted:
        assert restarted.get(path, headers=auth(service)).json()["incident"] == incident


def test_attempts_keep_human_outcomes_separate_from_agent_suggestions(human, service):
    incident = create(human)
    path = f"/incidents/api/incidents/{incident['id']}"
    action = {"action": "Check connection cleanup in the exception handler"}
    agent = human.post(path + "/attempts", headers=auth(service), json=action)
    assert agent.status_code == 201, agent.text
    incident = agent.json()["incident"]
    attempt = incident["attempts"][0]
    assert attempt["author"]["id"] == "bob"
    assert attempt["author"]["kind"] == "agent"
    assert attempt["outcome"] == "not_tested"
    outcome = {"outcome": "worked", "result": "Claims recovery"}
    assert (
        human.post(
            path + "/attempts", headers=auth(service), json={**action, **outcome}
        ).status_code
        == 403
    )
    assert (
        human.patch(
            path + f"/attempts/{attempt['id']}",
            headers=auth(service),
            json={"expected_version": incident["version"], **outcome},
        ).status_code
        == 403
    )
    for method, endpoint, body in (
        (human.post, path + "/attempts", action),
        (
            human.patch,
            path + f"/attempts/{attempt['id']}",
            {"expected_version": incident["version"], **outcome},
        ),
    ):
        assert method(endpoint, headers=auth(service, "viewer"), json=body).status_code == 403
        assert (
            method(endpoint, headers={"Origin": "https://untrusted.example"}, json=body).status_code
            == 403
        )
        assert (
            method(endpoint, headers={"Authorization": "Basic malformed"}, json=body).status_code
            == 401
        )
    assert human.get(path).json()["incident"] == incident


@pytest.mark.parametrize(
    "body",
    [
        {"action": ""},
        {"action": " "},
        {"action": "x" * 2001},
        {"action": "Restart", "outcome": "success"},
        {"action": "Restart", "outcome": "worked"},
        {"action": "Restart", "outcome": "failed", "result": " "},
        {"action": "Restart", "result": "x" * 4001},
        {"action": "Restart", "author": {"id": "spoofed"}},
    ],
)
def test_invalid_attempt_creation_cannot_mutate_ticket(human, body):
    incident = create(human)
    path = f"/incidents/api/incidents/{incident['id']}"
    assert human.post(path + "/attempts", json=body).status_code == 422
    assert human.get(path).json()["incident"] == incident


def test_attempt_results_require_valid_version_and_an_open_ticket(human):
    incident = create(human)
    path = f"/incidents/api/incidents/{incident['id']}"
    added = human.post(path + "/attempts", json={"action": "Restore the old connection limit"})
    assert added.status_code == 201
    incident = added.json()["incident"]
    result_path = path + f"/attempts/{incident['attempts'][0]['id']}"
    body = {
        "expected_version": incident["version"],
        "outcome": "failed",
        "result": "No improvement",
    }
    for invalid in (
        {"expected_version": True},
        {"expected_version": "2"},
        {"result": ""},
        {"outcome": "unknown"},
        {"action": "Replace the original"},
    ):
        assert human.patch(result_path, json={**body, **invalid}).status_code == 422
    assert human.patch(path + "/attempts/missing", json=body).status_code == 404
    resolved = human.patch(
        path,
        json={
            "expected_version": incident["version"],
            "status": "resolved",
            "root_cause": "Connection cleanup was missing",
            "resolution": "Add cleanup and verify sustained load",
        },
    )
    assert resolved.status_code == 200
    incident = resolved.json()["incident"]
    assert human.post(path + "/attempts", json={"action": "Another action"}).status_code == 409
    assert (
        human.patch(result_path, json={**body, "expected_version": incident["version"]}).status_code
        == 409
    )
    assert human.get(path).json()["incident"] == incident


def test_mcp_attempt_records_proposal_without_confirming_a_result(human, service):
    incident = create(human)
    path = f"/incidents/api/incidents/{incident['id']}"
    arguments = {"incident_id": incident["id"], "action": "Inspect connection cleanup"}
    response = human.post(
        "/console/call",
        headers=auth(service),
        json={"name": "incident.attempt", "arguments": arguments},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["isError"] is False, payload
    incident = payload["structuredContent"]["incident"]
    attempt = incident["attempts"][0]
    assert attempt["outcome"] == "not_tested"
    assert attempt["author"]["id"] == "bob"
    assert attempt["author"]["kind"] == "agent"
    assert human.get(path).json()["incident"] == incident
    denied = human.post(
        "/console/call",
        headers=auth(service, "viewer"),
        json={"name": "incident.attempt", "arguments": arguments},
    ).json()
    assert denied["isError"] is True
    names = {tool["name"] for tool in human.get("/console/tools", headers=auth(service)).json()}
    assert {"incident.next_steps", "incident.compare_fix", "incident.attempt"} <= names
    assert "incident.attempt_result" not in names
    assert human.get(path).json()["incident"] == incident


def test_mcp_next_steps_and_fix_comparison_are_shared_and_keep_agent_identity(
    human, service, monkeypatch
):
    from memora.shared_context import SharedContext

    earlier = create(human, title="Earlier checkout pool outage")
    earlier = human.patch(
        f"/incidents/api/incidents/{earlier['id']}",
        json={
            "expected_version": earlier["version"],
            "status": "resolved",
            "root_cause": "Connection pool limit was reduced to 5",
            "resolution": "Restore the limit to 50 and check timeout metrics",
        },
    ).json()["incident"]
    incident = create(human, title="Checkout failures return despite a pool limit of 50")
    path = f"/incidents/api/incidents/{incident['id']}"
    monkeypatch.setenv("LLM_PROVIDER", "test")
    monkeypatch.setenv("LLM_MODEL", "investigation-test-model")
    monkeypatch.setenv("LLM_API_KEY", "test-only-key")
    answers = iter(
        [
            json.dumps(
                {
                    "matches": [
                        {
                            "incident_id": earlier["id"],
                            "assessment": "possible_regression",
                            "reason": "Checkout pool timeouts returned after an earlier capacity fix",
                            "recommended_checks": ["Verify whether connections are released"],
                            "source_update_ids": [earlier["updates"][-1]["id"]],
                        }
                    ]
                }
            ),
            "Check whether the exception path releases connections; the old capacity fix may only delay failures.",
            "The earlier limit was 5, while this incident reports 50. Verify connection cleanup before increasing capacity again.",
        ]
    )
    calls = []

    def complete(provider, messages, num_predict=512, response_format=None):
        calls.append(json.dumps(messages))
        yield next(answers)

    monkeypatch.setattr(SharedContext, "completion_stream", complete)

    def call(name, arguments, user="bob"):
        response = human.post(
            "/console/call",
            headers=auth(service, user),
            json={"name": name, "arguments": arguments},
        )
        assert response.status_code == 200
        return response.json()

    checked = call("incident.related", {"incident_id": incident["id"]})
    assert checked["isError"] is False, checked
    incident = human.get(path).json()["incident"]
    for name, purpose, extra in (
        ("incident.next_steps", "next_steps", {}),
        ("incident.compare_fix", "compare_fix", {"related_incident_id": earlier["id"]}),
    ):
        arguments = {"incident_id": incident["id"], "idempotency_key": purpose, **extra}
        result = call(name, arguments)
        assert result["isError"] is False, result
        turn = result["structuredContent"]["turn"]
        assert turn["purpose"] == purpose
        assert turn["status"] == "complete"
        assert turn["author"]["id"] == "bob"
        assert turn["author"]["kind"] == "agent"
        assert call(name, arguments)["structuredContent"]["turn"] == turn
        assert call(name, arguments, "viewer")["isError"] is True
    after = human.get(path).json()["incident"]
    assert len(after["chat"]) == 2
    assert after["chat"][-1]["related_incident_id"] == earlier["id"]
    assert earlier["id"] in after["chat"][-1]["context_related_ids"]
    assert earlier["resolution"] in calls[-1]
    assert len(calls) == 3
    for field in ("status", "version", "updates", "attempts", "root_cause", "resolution"):
        assert after[field] == incident[field]
