import copy
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest
from fastapi.testclient import TestClient

from memora.api import create_app


@pytest.fixture
def insights_app(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    return create_app(service)


@pytest.fixture
def responder(insights_app):
    with TestClient(insights_app) as browser:
        assert (
            browser.post(
                "/shared-context/api/join", json={"name": "Incident responder"}
            ).status_code
            == 201
        )
        yield browser


def route(incident):
    return f"/incidents/api/incidents/{incident['id']}"


def current(browser, incident):
    result = browser.get(route(incident))
    assert result.status_code == 200, result.text
    return result.json()["incident"]


def create(browser, title="Checkout connection pool timeouts", summary=None, **extra):
    result = browser.post(
        "/incidents/api/incidents",
        json={
            "title": title,
            "summary": summary
            or "Checkout connection pool saturation causes timeout errors after deployment.",
            "affected_service": "checkout-api",
            "severity": "SEV2",
            **extra,
        },
    )
    assert result.status_code == 201, result.text
    # TestClient waits for the automatic related-check background task.
    return current(browser, result.json()["incident"])


def add(browser, incident, kind, content, **extra):
    result = browser.post(
        route(incident) + "/updates", json={"kind": kind, "content": content, **extra}
    )
    assert result.status_code == 201, result.text
    return result.json()["incident"]


def resolve(browser, incident):
    result = browser.patch(
        route(incident),
        json={
            "expected_version": incident["version"],
            "status": "resolved",
            "root_cause": "The deployment lowered the checkout connection pool limit.",
            "resolution": "Restore the previous pool limit and verify checkout latency and timeout metrics.",
        },
    )
    assert result.status_code == 200, result.text
    return result.json()["incident"]


def historical_fix(browser):
    incident = create(browser, "Earlier checkout pool timeout outage")
    incident = add(
        browser, incident, "evidence", "Checkout pool utilization reached 100% after deployment."
    )
    return resolve(browser, incident)


def auth(service, name="bob"):
    return {"Authorization": f"Bearer {service.identities.users[name].token}"}


def configure(app, monkeypatch, answer, response_formats=None):
    provider = app.state.shared_context
    provider.provider = "test"
    provider.model = "incident-insights-test-model"
    provider.api_key = "test-only-key"
    calls = []

    def complete(messages, num_predict=512, response_format=None):
        calls.append(copy.deepcopy(messages))
        if response_formats is not None:
            response_formats.append(copy.deepcopy(response_format))
        value = answer(messages) if callable(answer) else answer
        yield json.dumps(value) if isinstance(value, dict) else value

    monkeypatch.setattr(provider, "completion_stream", complete)
    assert provider.live
    return calls


def match(incident, assessment="reusable_fix", **extra):
    return {
        "incident_id": incident["id"],
        "reason": "Both incidents show checkout connection pool saturation after a deployment.",
        "assessment": assessment,
        "recommended_checks": [
            "Compare the pool limit and verify timeout metrics before reusing the old fix."
        ],
        "source_update_ids": [incident["updates"][-1]["id"]],
        **extra,
    }


def refresh(browser, incident, headers=None):
    result = browser.post(route(incident) + "/related", json={}, headers=headers or {})
    assert result.status_code == 202, result.text
    return current(browser, incident)


def sse(response):
    assert response.status_code == 200, response.text
    return [
        json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")
    ]


def catch_up(browser, incident, key="recap-one", **extra):
    return sse(
        browser.post(
            route(incident) + "/chat/stream",
            json={
                "purpose": "catch_up",
                "prompt": "Catch me up on this incident.",
                "idempotency_key": key,
                **extra,
            },
        )
    )


def test_first_incident_completes_empty_related_check_without_calling_ai(
    insights_app, responder, monkeypatch
):
    def unexpected(*args, **kwargs):
        pytest.fail("An empty history must not call the AI")

    configure(insights_app, monkeypatch, unexpected)
    first = create(responder)
    assert first["related"]["status"] == "complete"
    assert first["related"]["matches"] == []
    assert first["version"] == 1
    assert len(first["updates"]) == 1
    assert first["chat"] == []


def test_new_incident_automatically_finds_resolved_fix_and_open_investigation(
    insights_app, responder, monkeypatch
):
    fixed = historical_fix(responder)
    open_incident = create(responder, "Checkout pool saturation investigation")
    unrelated = create(
        responder,
        "Report dates are one day late",
        "Revenue digest date labels are shifted by a timezone conversion.",
    )
    response_formats = []
    calls = configure(
        insights_app,
        monkeypatch,
        {"matches": [match(fixed), match(open_incident, "related_investigation")]},
        response_formats=response_formats,
    )
    fresh = create(responder, "New checkout pool timeouts after deployment")
    related = fresh["related"]
    assert related["status"] == "complete"
    assert related["source_version"] == fresh["version"]
    assert related["model"] == "incident-insights-test-model"
    assert related["error"] is None
    by_id = {item["incident_id"]: item for item in related["matches"]}
    assert set(by_id) == {fixed["id"], open_incident["id"]}
    assert fresh["id"] not in by_id
    assert unrelated["id"] not in by_id
    assert by_id[fixed["id"]]["resolution"] == fixed["resolution"]
    assert by_id[fixed["id"]]["root_cause"] == fixed["root_cause"]
    assert by_id[fixed["id"]]["title"] == fixed["title"]
    assert by_id[fixed["id"]]["source_version"] == fixed["version"]
    assert by_id[fixed["id"]]["status"] == "resolved"
    assert by_id[open_incident["id"]]["status"] == "investigating"
    assert by_id[fixed["id"]]["recommended_checks"]
    assert by_id[fixed["id"]]["source_update_ids"] == [fixed["updates"][-1]["id"]]
    assert calls
    assert fixed["resolution"] in json.dumps(calls[-1])
    schema = response_formats[-1]
    assert schema["properties"]["matches"]["maxItems"] == 3
    assert schema["additionalProperties"] is False
    fields = schema["$defs"]["_Assessment"]["properties"]
    assert set(fields["incident_id"]["enum"]) == {fixed["id"], open_incident["id"], unrelated["id"]}
    assert fresh["id"] not in fields["incident_id"]["enum"]
    source_ids = fields["source_update_ids"]["items"]["enum"]
    assert fixed["updates"][-1]["id"] in source_ids
    assert open_incident["updates"][0]["id"] in source_ids
    assert fixed["updates"][0]["id"] not in source_ids
    assert set(fields["assessment"]["enum"]) == {
        "reusable_fix",
        "possible_regression",
        "related_investigation",
        "uncertain",
    }
    assert fresh["version"] == 1
    assert len(fresh["updates"]) == 1
    assert fresh["chat"] == []


def test_model_offline_still_creates_incident_with_explicit_unreviewed_candidates(responder):
    fixed = historical_fix(responder)
    fresh = create(responder, "Recurring checkout pool timeouts")
    related = fresh["related"]
    assert related["status"] == "failed"
    assert related["error"]
    assert related["matches"]
    assert fixed["id"] in {candidate["incident_id"] for candidate in related["matches"]}
    assert all(candidate["assessment"] == "unreviewed" for candidate in related["matches"])
    assert fresh["status"] == "investigating"
    assert fresh["version"] == 1


@pytest.mark.parametrize(
    "invalid",
    [
        "invalid-json",
        "invented-ticket",
        "invented-update",
        "unsent-update",
        "unsupported-assessment",
        "extra-resolution",
    ],
)
def test_invalid_ai_matches_fail_safely_instead_of_persisting_fabricated_results(
    insights_app, responder, monkeypatch, invalid
):
    fixed = historical_fix(responder)
    proposed = match(fixed)
    if invalid == "invented-ticket":
        proposed["incident_id"] = "inc_invented_by_model"
    elif invalid == "invented-update":
        proposed["source_update_ids"] = ["upd_invented_by_model"]
    elif invalid == "unsent-update":
        proposed["source_update_ids"] = [fixed["updates"][0]["id"]]
    elif invalid == "unsupported-assessment":
        proposed["assessment"] = "confirmed_root_cause"
    elif invalid == "extra-resolution":
        proposed["resolution"] = "MODEL-FABRICATED-FIX"
    answer = "This is not JSON" if invalid == "invalid-json" else {"matches": [proposed]}
    configure(insights_app, monkeypatch, answer)
    fresh = create(responder, "Recurring checkout connection pool timeout")
    related = fresh["related"]
    assert related["status"] == "failed"
    assert related["error"]
    assert all(item["assessment"] == "unreviewed" for item in related["matches"])
    saved = json.dumps(fresh)
    assert "inc_invented_by_model" not in saved
    assert "upd_invented_by_model" not in saved
    assert "MODEL-FABRICATED-FIX" not in saved
    assert fresh["root_cause"] is None
    assert fresh["resolution"] is None


def test_ai_can_reject_lexical_candidates_instead_of_claiming_a_reusable_fix(
    insights_app, responder, monkeypatch
):
    historical_fix(responder)
    calls = configure(insights_app, monkeypatch, {"matches": []})
    fresh = create(responder, "Checkout connection pool errors with different symptoms")
    assert calls
    assert fresh["related"]["status"] == "complete"
    assert fresh["related"]["matches"] == []


def test_related_analysis_never_reads_global_chats_or_other_ticket_raw_conversations(
    insights_app, responder, monkeypatch
):
    assert (
        responder.post(
            "/shared-context/api/chat", json={"prompt": "GLOBAL-PRIVATE-SECRET"}
        ).status_code
        == 200
    )
    responder.post("/shared-context/api/toggle", json={"share": True})
    responder.post("/shared-context/api/chat", json={"prompt": "GLOBAL-SHARED-SECRET"})
    fixed = historical_fix(responder)
    configure(insights_app, monkeypatch, "OTHER-TICKET-RAW-AI-SECRET")
    raw = sse(
        responder.post(
            route(fixed) + "/chat/stream", json={"prompt": "OTHER-TICKET-RAW-PROMPT-SECRET"}
        )
    )
    assert raw[-1]["type"] == "done"
    calls = configure(insights_app, monkeypatch, {"matches": [match(fixed)]})
    fresh = create(responder, "Repeated checkout pool timeout incident")
    context = json.dumps(calls[-1])
    assert fixed["resolution"] in context
    assert "GLOBAL-PRIVATE-SECRET" not in context
    assert "GLOBAL-SHARED-SECRET" not in context
    assert "OTHER-TICKET-RAW" not in context
    assert fresh["related"]["status"] == "complete"
    assert fresh["chat"] == []
    recap_calls = configure(insights_app, monkeypatch, "Handoff based on the linked prior fix")
    recap = catch_up(responder, fresh)[-1]
    assert recap["type"] == "done"
    recap_context = json.dumps(recap_calls[-1])
    assert fixed["resolution"] in recap_context
    assert "GLOBAL-PRIVATE-SECRET" not in recap_context
    assert "GLOBAL-SHARED-SECRET" not in recap_context
    assert "OTHER-TICKET-RAW" not in recap_context


def test_related_refresh_requires_write_identity_and_preserves_human_decisions(
    insights_app, responder, service, monkeypatch
):
    fixed = historical_fix(responder)
    fresh = create(responder, "Recurring checkout timeout")
    configure(insights_app, monkeypatch, {"matches": [match(fixed)]})
    endpoint = route(fresh) + "/related"
    with closing(TestClient(insights_app)) as anonymous:
        assert anonymous.post(endpoint, json={}).status_code == 401
    assert responder.post(endpoint, json={}, headers=auth(service, "viewer")).status_code == 403
    assert (
        responder.post(endpoint, json={}, headers={"Authorization": "Bearer invalid"}).status_code
        == 401
    )
    assert (
        responder.post(
            endpoint, json={}, headers={"Origin": "https://untrusted.example"}
        ).status_code
        == 403
    )
    after = refresh(responder, fresh, auth(service))
    assert after["related"]["status"] == "complete"
    for field in (
        "status",
        "version",
        "severity",
        "owner",
        "root_cause",
        "resolution",
        "updates",
        "chat",
    ):
        assert after[field] == fresh[field]


def test_catch_up_includes_reviewed_hypotheses_next_steps_and_reviewed_related_fix(
    insights_app, responder, monkeypatch
):
    fixed = historical_fix(responder)
    configure(insights_app, monkeypatch, {"matches": [match(fixed)]})
    fresh = create(responder, "Recurring checkout pool timeout")
    fresh = add(responder, fresh, "hypothesis", "The database network is dropping packets.")
    hypothesis_id = fresh["updates"][-1]["id"]
    reviewed = responder.post(
        route(fresh) + f"/updates/{hypothesis_id}/review",
        json={
            "expected_version": fresh["version"],
            "verdict": "ruled_out",
            "rationale": "Packet capture shows no loss; pool saturation explains the errors.",
        },
    )
    assert reviewed.status_code == 200
    fresh = add(
        responder,
        reviewed.json()["incident"],
        "action",
        "Compare deployment pool limits with the previous working configuration.",
    )
    # Recheck using this updated incident version before consuming the related fix.
    refresh(responder, fresh)
    before = current(responder, fresh)
    calls = configure(
        insights_app,
        monkeypatch,
        "Impact: checkout timeouts. Networking is ruled out. Next: compare pool settings; verify any old fix before reuse.",
    )
    recap = catch_up(responder, fresh, prompt="CLIENT-PROMPT-MUST-NOT-OVERRIDE-CATCHUP")
    assert recap[-1]["type"] == "done"
    turn = recap[-1]["turn"]
    assert turn["purpose"] == "catch_up"
    assert turn["author"]["name"] == "Incident responder"
    assert turn["prompt"] != "CLIENT-PROMPT-MUST-NOT-OVERRIDE-CATCHUP"
    context = json.dumps(calls[-1])
    assert "CLIENT-PROMPT-MUST-NOT-OVERRIDE-CATCHUP" not in context
    assert "ruled_out" in context
    assert "Packet capture shows no loss" in context
    assert "Compare deployment pool limits" in context
    assert fixed["resolution"] in context
    assert fixed["id"] in turn["context_related_ids"]
    assert hypothesis_id in turn["context_update_ids"]
    after = current(responder, fresh)
    assert after["chat"][-1] == turn
    for field in ("status", "version", "severity", "owner", "root_cause", "resolution", "updates"):
        assert after[field] == before[field]
    replay = catch_up(responder, fresh)
    assert replay[-1]["turn"] == turn
    assert len(calls) == 1
    assert len(current(responder, fresh)["chat"]) == 1


def test_catch_up_permissions_and_purpose_cannot_spoof_human_decisions(
    insights_app, responder, service, monkeypatch
):
    fresh = create(responder)
    configure(insights_app, monkeypatch, "Catch-up for the incident")
    endpoint = route(fresh) + "/chat/stream"
    body = {"prompt": "Catch me up", "purpose": "catch_up"}
    with closing(TestClient(insights_app)) as anonymous:
        assert anonymous.post(endpoint, json=body).status_code == 401
    assert responder.post(endpoint, headers=auth(service, "viewer"), json=body).status_code == 403
    assert responder.post(endpoint, json={**body, "purpose": "resolve"}).status_code == 422
    assert responder.post(endpoint, json={**body, "author": "another-human"}).status_code == 422
    agent = sse(responder.post(endpoint, headers=auth(service), json=body))[-1]
    assert agent["type"] == "done"
    assert agent["turn"]["purpose"] == "catch_up"
    assert agent["turn"]["author"]["kind"] == "agent"
    assert agent["turn"]["author"]["id"] == "bob"
    assert current(responder, fresh)["status"] == "investigating"


def test_reopened_historical_fix_is_explicitly_marked_changed(insights_app, responder, monkeypatch):
    fixed = historical_fix(responder)
    configure(insights_app, monkeypatch, {"matches": [match(fixed)]})
    fresh = create(responder, "Repeated checkout pool timeout")
    initial = fresh["related"]["matches"][0]
    assert initial["source_changed"] is False
    assert initial["current_status"] == "resolved"
    reopened = responder.patch(
        route(fixed), json={"expected_version": fixed["version"], "status": "investigating"}
    )
    assert reopened.status_code == 200
    changed = current(responder, fresh)["related"]["matches"][0]
    assert changed["source_changed"] is True
    assert changed["current_status"] == "investigating"
    assert changed["source_version"] == fixed["version"]
    assert changed["resolution"] == fixed["resolution"]
    board = responder.get("/incidents/api/state").json()["incidents"]
    listed = next(item for item in board if item["id"] == fresh["id"])
    assert listed["related"]["matches"][0]["source_changed"] is True


def test_concurrent_related_checks_preserve_original_input_version_and_human_updates(
    insights_app, responder, monkeypatch
):
    fixed = historical_fix(responder)
    fresh = create(responder, "Recurring checkout connection pool timeouts")
    configure(insights_app, monkeypatch, {"matches": []})
    entered = threading.Event()
    release = threading.Event()

    def waiting_model(messages, num_predict=512, response_format=None):
        entered.set()
        assert release.wait(timeout=10), "Test did not release related-ticket model"
        yield json.dumps({"matches": [match(fixed)]})

    monkeypatch.setattr(insights_app.state.shared_context, "completion_stream", waiting_model)
    with closing(TestClient(insights_app)) as teammate, ThreadPoolExecutor(max_workers=1) as pool:
        teammate.post("/shared-context/api/join", json={"name": "Second responder"})
        running = pool.submit(refresh, responder, fresh)
        try:
            assert entered.wait(timeout=5)
            pending = current(teammate, fresh)
            assert pending["related"]["status"] == "pending"
            original_version = pending["related"]["source_version"]
            duplicate = teammate.post(route(fresh) + "/related", json={})
            assert duplicate.status_code == 409
            updated = add(
                teammate, fresh, "evidence", "New pool metrics arrived during the AI check."
            )
            assert updated["version"] > original_version
        finally:
            release.set()
        finished = running.result(timeout=5)
    assert finished["related"]["status"] in {"complete", "failed"}
    assert finished["related"]["source_version"] == original_version
    assert finished["version"] == updated["version"]
    assert finished["updates"] == updated["updates"]
    assert finished["status"] == "investigating"


def test_catch_up_keeps_older_reviewed_hypothesis_when_recent_updates_fill_context(
    insights_app, responder, monkeypatch
):
    fresh = create(responder)
    fresh = add(
        responder, fresh, "hypothesis", "OLD-HYPOTHESIS: DNS propagation caused the outage."
    )
    hypothesis_id = fresh["updates"][-1]["id"]
    response = responder.post(
        route(fresh) + f"/updates/{hypothesis_id}/review",
        json={
            "expected_version": fresh["version"],
            "verdict": "ruled_out",
            "rationale": "OLD-REVIEW: DNS answers are stable; pool exhaustion is the remaining lead.",
        },
    )
    assert response.status_code == 200
    fresh = response.json()["incident"]
    for index in range(20):
        fresh = add(responder, fresh, "update", f"Recent metrics {index}: " + "x" * 3000)
    calls = configure(
        insights_app, monkeypatch, "DNS has been ruled out; investigate the connection pool."
    )
    result = catch_up(responder, fresh)[-1]
    assert result["type"] == "done"
    context = json.dumps(calls[-1])
    assert "OLD-HYPOTHESIS" in context
    assert "OLD-REVIEW" in context
    assert "ruled_out" in context
    assert hypothesis_id in result["turn"]["context_update_ids"]
    assert sum(len(message["content"]) for message in calls[-1]) < 24000


def test_same_service_alone_does_not_create_an_unreviewed_similarity_match(responder):
    create(
        responder,
        "DNS resolver NXDOMAIN failures",
        "Resolver cache poisoning triggers NXDOMAIN responses for external domains.",
    )
    unrelated = create(
        responder,
        "Invoice rounding arithmetic mismatch",
        "Decimal monetary rounding produces incorrect VAT tax totals.",
    )
    assert unrelated["related"]["matches"] == []
    assert unrelated["status"] == "investigating"


@pytest.mark.parametrize("purpose", ["conversation", "catch_up"])
def test_unreviewed_fallback_matches_remain_visible_but_are_excluded_from_ai_context(
    insights_app, responder, monkeypatch, purpose
):
    fixed = historical_fix(responder)
    fresh = create(responder, "Recurring checkout connection pool timeout")
    assert fresh["related"]["status"] == "failed"
    assert fixed["id"] in {item["incident_id"] for item in fresh["related"]["matches"]}
    assert all(item["assessment"] == "unreviewed" for item in fresh["related"]["matches"])
    calls = configure(
        insights_app, monkeypatch, "Investigate the supplied current-ticket evidence."
    )
    result = sse(
        responder.post(
            route(fresh) + "/chat/stream",
            json={"purpose": purpose, "prompt": "What should the team know?"},
        )
    )[-1]
    assert result["type"] == "done"
    assert result["turn"]["context_related_ids"] == []
    context = json.dumps(calls[-1])
    assert fixed["id"] not in context
    assert fixed["resolution"] not in context
    assert fixed["id"] in {
        item["incident_id"] for item in current(responder, fresh)["related"]["matches"]
    }


def test_mcp_related_review_and_catch_up_share_rest_state_and_agent_permissions(
    insights_app, responder, service, monkeypatch
):
    from memora.shared_context import SharedContext

    fixed = historical_fix(responder)
    fresh = create(responder, "Recurring checkout connection pool timeout")
    monkeypatch.setenv("LLM_PROVIDER", "test")
    monkeypatch.setenv("LLM_MODEL", "incident-insights-test-model")
    monkeypatch.setenv("LLM_API_KEY", "test-only-key")
    calls = []
    answers = iter(
        [
            json.dumps({"matches": [match(fixed)]}),
            "Agent handoff: checkout pool timeouts; verify the old pool fix before reuse.",
        ]
    )

    def completion(provider, messages, num_predict=512, response_format=None):
        calls.append(copy.deepcopy(messages))
        yield next(answers)

    monkeypatch.setattr(SharedContext, "completion_stream", completion)
    tools = responder.get("/console/tools", headers=auth(service)).json()
    assert {"incident.related", "incident.catch_up"} <= {tool["name"] for tool in tools}

    def call(name, arguments, user="bob"):
        response = responder.post(
            "/console/call",
            headers=auth(service, user),
            json={"name": name, "arguments": arguments},
        )
        assert response.status_code == 200
        return response.json()

    checked = call("incident.related", {"incident_id": fresh["id"]})
    assert checked["isError"] is False, checked
    related = checked["structuredContent"]["incident"]["related"]
    assert related["status"] == "complete"
    assert related["matches"][0]["incident_id"] == fixed["id"]
    assert current(responder, fresh)["related"] == related
    args = {"incident_id": fresh["id"], "idempotency_key": "mcp-catchup"}
    recap = call("incident.catch_up", args)
    assert recap["isError"] is False, recap
    turn = recap["structuredContent"]["turn"]
    assert turn["purpose"] == "catch_up"
    assert turn["author"]["id"] == "bob"
    assert turn["author"]["kind"] == "agent"
    assert fixed["id"] in turn["context_related_ids"]
    assert current(responder, fresh)["chat"][-1] == turn
    assert fixed["resolution"] in json.dumps(calls[-1])
    repeated = call("incident.catch_up", args)
    assert repeated["structuredContent"]["turn"] == turn
    assert len(calls) == 2
    assert call("incident.related", {"incident_id": fresh["id"]}, "viewer")["isError"] is True
    assert call("incident.catch_up", args, "viewer")["isError"] is True
    after = current(responder, fresh)
    assert len(after["chat"]) == 1
    for field in ("status", "version", "severity", "owner", "root_cause", "resolution", "updates"):
        assert after[field] == fresh[field]
