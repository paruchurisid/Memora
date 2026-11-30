import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest
from pydantic import ValidationError

from memora.auth import MemoryError
from memora.incidents import (
    FixAttemptChange,
    FixAttemptInput,
    HypothesisReview,
    IncidentChange,
    IncidentChatInput,
    IncidentCreate,
    IncidentStore,
    IncidentUpdate,
)
from memora.storage import StorageError

HUMAN = {"id": "alice", "name": "Alice", "kind": "human", "can_write": True}
AGENT = {"id": "investigator", "name": "Investigator", "kind": "agent", "can_write": True}
VIEWER = {"id": "observer", "name": "Observer", "kind": "agent", "can_write": False}


@pytest.fixture
def store(tmp_path):
    return IncidentStore(tmp_path / "data" / "incidents.json")


def create_incident(store, actor=HUMAN):
    return store.create(
        actor,
        IncidentCreate(
            title=" Checkout errors ",
            summary=" Payment requests return 503. ",
            affected_service=" Payments ",
            owner=" Alice ",
        ),
    )


def assert_error(status, operation):
    with pytest.raises(MemoryError) as error:
        operation()
    assert error.value.status == status


def test_persistence_and_returned_snapshots_are_independent(store):
    assert store.list() == []
    assert not store.path.exists()
    incident = create_incident(store)
    assert incident["title"] == "Checkout errors"
    assert incident["owner"] == "Alice"
    assert incident["version"] == 1
    assert incident["updates"][0]["kind"] == "created"
    assert incident["updates"][0]["author"] == {key: HUMAN[key] for key in ("id", "name", "kind")}
    reloaded = IncidentStore(store.path).get(incident["id"])
    assert reloaded == incident
    reloaded["updates"].clear()
    incident["title"] = "Forged title"
    assert store.get(incident["id"])["title"] == "Checkout errors"
    assert len(store.get(incident["id"])["updates"]) == 1
    assert store.list()[0]["id"] == incident["id"]
    assert not (store.path.parent / "events.json").exists()


def test_fix_attempt_lifecycle_preserves_results_and_attribution(store):
    incident = create_incident(store)
    incident = store.add_attempt(
        AGENT, incident["id"], FixAttemptInput(action=" Check the connection cleanup path. ")
    )
    attempt = incident["attempts"][0]
    initial_entry = incident["updates"][-1]
    assert attempt["action"] == "Check the connection cleanup path."
    assert attempt["outcome"] == "not_tested"
    assert attempt["result"] is None
    assert attempt["author"]["id"] == AGENT["id"]
    assert attempt["source_update_ids"] == [initial_entry["id"]]
    assert attempt["created_at"] == attempt["updated_at"] == initial_entry["created_at"]
    assert initial_entry["kind"] == "action"
    assert initial_entry["details"]["attempt_id"] == attempt["id"]
    incident = store.change_attempt(
        HUMAN,
        incident["id"],
        attempt["id"],
        FixAttemptChange(expected_version=2, outcome="temporary", result="Recovery lasted 15 min"),
    )
    temporary_entry = incident["updates"][-1]
    incident = store.change_attempt(
        HUMAN,
        incident["id"],
        attempt["id"],
        FixAttemptChange(
            expected_version=3, outcome="failed", result="Errors returned at full load"
        ),
    )
    attempt = incident["attempts"][0]
    assert incident["version"] == 4
    assert attempt["outcome"] == "failed"
    assert attempt["result"] == "Errors returned at full load"
    assert attempt["author"]["id"] == AGENT["id"]
    assert attempt["source_update_ids"] == [entry["id"] for entry in incident["updates"][1:]]
    assert incident["updates"][1] == initial_entry
    assert incident["updates"][2] == temporary_entry
    assert temporary_entry["details"]["outcome"] == "temporary"
    assert temporary_entry["author"]["id"] == HUMAN["id"]
    assert incident["updates"][-1]["source_update_ids"] == [temporary_entry["id"]]
    assert IncidentStore(store.path).get(incident["id"]) == incident
    attempt["source_update_ids"].clear()
    assert len(store.get(incident["id"])["attempts"][0]["source_update_ids"]) == 3


@pytest.mark.parametrize(
    "model,payload",
    [
        (FixAttemptInput, {"action": " "}),
        (FixAttemptInput, {"action": "x" * 2001}),
        (FixAttemptInput, {"action": "Restart", "outcome": "worked"}),
        (FixAttemptInput, {"action": "Restart", "outcome": "failed", "result": " "}),
        (FixAttemptInput, {"action": "Restart", "outcome": "temporary", "result": "x" * 4001}),
        (FixAttemptInput, {"action": "Restart", "author": HUMAN}),
        (FixAttemptInput, {"action": "Restart", "source_update_ids": ["fake"]}),
        (FixAttemptChange, {"expected_version": True, "outcome": "not_tested"}),
        (FixAttemptChange, {"expected_version": "2", "outcome": "not_tested"}),
        (FixAttemptChange, {"expected_version": 0, "outcome": "not_tested"}),
        (FixAttemptChange, {"expected_version": 1, "outcome": "worked", "result": " "}),
        (FixAttemptChange, {"expected_version": 1, "outcome": "not_tested", "action": "New"}),
    ],
)
def test_fix_attempt_inputs_reject_invalid_results_and_managed_fields(model, payload):
    with pytest.raises(ValidationError):
        model.model_validate(payload)


def test_fix_attempt_permissions_conflicts_and_errors_preserve_workspace(store):
    incident = create_incident(store)
    for actor in (AGENT, VIEWER):
        assert_error(
            403,
            lambda actor=actor: store.add_attempt(
                actor,
                incident["id"],
                FixAttemptInput(action="Restart", outcome="worked", result="Errors stopped"),
            ),
        )
    assert_error(
        403,
        lambda: store.add_attempt(VIEWER, incident["id"], FixAttemptInput(action="Restart")),
    )
    incident = store.add_attempt(HUMAN, incident["id"], FixAttemptInput(action="Restart"))
    attempt_id = incident["attempts"][0]["id"]
    before = store.path.read_bytes()
    for actor in (AGENT, VIEWER):
        assert_error(
            403,
            lambda actor=actor: store.change_attempt(
                actor,
                incident["id"],
                attempt_id,
                FixAttemptChange(expected_version=2, outcome="not_tested"),
            ),
        )
    assert_error(
        409,
        lambda: store.change_attempt(
            HUMAN,
            incident["id"],
            attempt_id,
            FixAttemptChange(expected_version=1, outcome="worked", result="Errors stopped"),
        ),
    )
    assert_error(
        404,
        lambda: store.change_attempt(
            HUMAN,
            incident["id"],
            "missing",
            FixAttemptChange(expected_version=2, outcome="worked", result="Errors stopped"),
        ),
    )
    assert_error(
        400,
        lambda: store.change_attempt(
            HUMAN,
            incident["id"],
            attempt_id,
            FixAttemptChange(expected_version=2, outcome="not_tested"),
        ),
    )
    assert store.path.read_bytes() == before
    assert store.get(incident["id"]) == incident
    incident = store.change(
        HUMAN,
        incident["id"],
        IncidentChange(expected_version=2, status="resolved", root_cause="Bug", resolution="Fixed"),
    )
    before = store.path.read_bytes()
    assert_error(
        409,
        lambda: store.add_attempt(HUMAN, incident["id"], FixAttemptInput(action="Restart")),
    )
    assert_error(
        409,
        lambda: store.change_attempt(
            HUMAN,
            incident["id"],
            attempt_id,
            FixAttemptChange(expected_version=3, outcome="worked", result="Errors stopped"),
        ),
    )
    assert store.path.read_bytes() == before


def test_old_incidents_without_attempts_load_as_empty(store):
    incident = create_incident(store)
    document = json.loads(store.path.read_text(encoding="utf-8"))
    del document["incidents"][incident["id"]]["attempts"]
    store.path.write_text(json.dumps(document), encoding="utf-8")
    assert store.get(incident["id"])["attempts"] == []
    incident = store.add_attempt(
        HUMAN,
        incident["id"],
        FixAttemptInput(action="Restart", outcome="worked", result="Recovery verified for 30 min"),
    )
    assert incident["attempts"][0]["outcome"] == "worked"


@pytest.mark.parametrize(
    "corruption",
    ["unknown_source", "missing_history", "different_outcome", "agent_result", "different_author"],
)
def test_corrupt_fix_attempt_provenance_fails_closed(store, corruption):
    incident = create_incident(store)
    incident = store.add_attempt(
        HUMAN,
        incident["id"],
        FixAttemptInput(action="Restart", outcome="worked", result="Errors stopped"),
    )
    document = json.loads(store.path.read_text(encoding="utf-8"))
    record = document["incidents"][incident["id"]]
    attempt = record["attempts"][0]
    if corruption == "unknown_source":
        attempt["source_update_ids"] = [record["updates"][0]["id"]]
    elif corruption == "missing_history":
        record["attempts"] = []
    elif corruption == "different_outcome":
        attempt["outcome"] = "failed"
    elif corruption == "agent_result":
        attempt["author"]["kind"] = "agent"
        record["updates"][-1]["author"]["kind"] = "agent"
    else:
        attempt["author"]["id"] = "forged"
    store.path.write_text(json.dumps(document), encoding="utf-8")
    before = store.path.read_bytes()
    with pytest.raises(StorageError):
        store.get(incident["id"])
    assert store.path.read_bytes() == before


def test_concurrent_independent_stores_keep_every_update(store):
    incident = create_incident(store)

    def append(number):
        return IncidentStore(store.path).add_update(
            AGENT, incident["id"], IncidentUpdate(kind="evidence", content=f"Probe {number}")
        )

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(append, range(24)))
    final = store.get(incident["id"])
    assert final["version"] == 25
    assert len(final["updates"]) == 25
    assert {update["content"] for update in final["updates"][1:]} == {
        f"Probe {number}" for number in range(24)
    }
    assert {result["version"] for result in results} == set(range(2, 26))


@pytest.mark.parametrize(
    "model,payload",
    [
        (
            IncidentCreate,
            {"title": "Outage", "summary": "Impact", "affected_service": "API", "author": HUMAN},
        ),
        (
            IncidentCreate,
            {
                "title": "Outage",
                "summary": "Impact",
                "affected_service": "API",
                "status": "resolved",
            },
        ),
        (IncidentUpdate, {"content": "Probe result", "author": HUMAN}),
        (IncidentUpdate, {"content": "Probe result", "review": {"verdict": "supported"}}),
        (IncidentChange, {"expected_version": 1, "status": "identified", "reviewed_by": HUMAN}),
        (
            HypothesisReview,
            {
                "expected_version": 1,
                "verdict": "supported",
                "rationale": "Logs",
                "reviewed_by": HUMAN,
            },
        ),
    ],
)
def test_request_models_reject_spoofed_attribution_and_managed_fields(model, payload):
    with pytest.raises(ValidationError):
        model.model_validate(payload)


@pytest.mark.parametrize(
    "payload",
    [
        {"title": " ", "summary": "Impact", "affected_service": "API"},
        {"title": "x" * 161, "summary": "Impact", "affected_service": "API"},
        {"title": "Outage", "summary": "x" * 4001, "affected_service": "API"},
        {"title": "Outage", "summary": "Impact", "affected_service": "x" * 121},
        {"title": "Outage", "summary": "Impact", "affected_service": "API", "severity": "critical"},
        {"title": "Outage", "summary": "Impact", "affected_service": "API", "owner": " "},
    ],
)
def test_invalid_incident_input_is_rejected(payload):
    with pytest.raises(ValidationError):
        IncidentCreate.model_validate(payload)


def test_agents_contribute_but_cannot_change_or_review(store):
    incident = create_incident(store, AGENT)
    incident = store.add_update(
        AGENT,
        incident["id"],
        IncidentUpdate(kind="hypothesis", content="The deployment exhausted connection pools."),
    )
    hypothesis = incident["updates"][-1]
    assert hypothesis["author"]["kind"] == "agent"
    assert_error(
        403,
        lambda: store.change(
            AGENT,
            incident["id"],
            IncidentChange(expected_version=incident["version"], status="identified"),
        ),
    )
    assert_error(
        403,
        lambda: store.review(
            AGENT,
            incident["id"],
            hypothesis["id"],
            HypothesisReview(
                expected_version=incident["version"],
                verdict="supported",
                rationale="Pool metrics agree.",
            ),
        ),
    )
    assert store.get(incident["id"]) == incident


def test_viewer_cannot_write_any_incident_data(store):
    incident = create_incident(store)
    assert_error(403, lambda: create_incident(store, VIEWER))
    assert_error(
        403,
        lambda: store.add_update(VIEWER, incident["id"], IncidentUpdate(content="An observation")),
    )
    assert_error(
        403,
        lambda: store.change(
            VIEWER, incident["id"], IncidentChange(expected_version=1, owner="Observer")
        ),
    )
    assert store.get(incident["id"]) == incident


def test_human_reviews_are_attributed_and_previous_reviews_remain_in_history(store):
    incident = create_incident(store)
    incident = store.add_update(
        AGENT,
        incident["id"],
        IncidentUpdate(kind="hypothesis", content="A deployment caused the error spike."),
    )
    hypothesis_id = incident["updates"][-1]["id"]
    incident = store.review(
        HUMAN,
        incident["id"],
        hypothesis_id,
        HypothesisReview(
            expected_version=2, verdict="supported", rationale="The spike began at deployment."
        ),
    )
    reviewed = incident["updates"][1]["review"]
    assert reviewed["reviewed_by"]["id"] == HUMAN["id"]
    assert reviewed["reviewed_by"]["kind"] == "human"
    assert reviewed["verdict"] == "supported"
    incident = store.review(
        HUMAN,
        incident["id"],
        hypothesis_id,
        HypothesisReview(
            expected_version=3, verdict="ruled_out", rationale="Rollback did not stop the spike."
        ),
    )
    assert incident["updates"][1]["review"]["verdict"] == "ruled_out"
    assert incident["updates"][2]["details"]["verdict"] == "supported"
    assert incident["updates"][3]["source_update_ids"] == [hypothesis_id]
    assert incident["version"] == 4
    assert_error(
        400,
        lambda: store.review(
            HUMAN,
            incident["id"],
            incident["updates"][0]["id"],
            HypothesisReview(expected_version=4, verdict="supported", rationale="Not a hypothesis"),
        ),
    )


def test_resolution_requires_human_evidence_and_reopen_preserves_audit(store):
    incident = create_incident(store)
    assert_error(
        400,
        lambda: store.change(
            HUMAN,
            incident["id"],
            IncidentChange(
                expected_version=1, status="resolved", resolution="Rolled back deployment"
            ),
        ),
    )
    incident = store.change(
        HUMAN,
        incident["id"],
        IncidentChange(
            expected_version=1,
            status="resolved",
            root_cause="Pool limit was too low.",
            resolution="Increased the pool limit and confirmed recovery.",
        ),
    )
    assert incident["resolved_at"]
    assert incident["updates"][-1]["kind"] == "resolution"
    assert incident["updates"][-1]["author"]["kind"] == "human"
    assert_error(
        409, lambda: store.add_update(AGENT, incident["id"], IncidentUpdate(content="Late update"))
    )
    assert_error(
        409,
        lambda: store.change(
            HUMAN, incident["id"], IncidentChange(expected_version=2, status="monitoring")
        ),
    )
    assert_error(
        409,
        lambda: store.change(
            HUMAN, incident["id"], IncidentChange(expected_version=2, owner="Bob")
        ),
    )
    reopened = store.change(
        HUMAN, incident["id"], IncidentChange(expected_version=2, status="investigating")
    )
    assert reopened["resolved_at"] is None
    assert reopened["resolution"] is None
    assert reopened["root_cause"] is None
    assert reopened["updates"][-1]["details"]["changes"]["resolution"]["before"] == (
        "Increased the pool limit and confirmed recovery."
    )
    assert "Pool limit was too low." in reopened["updates"][-2]["content"]
    assert (
        store.add_update(
            AGENT,
            incident["id"],
            IncidentUpdate(content="Recovery failed; investigating new symptoms."),
        )["version"]
        == 4
    )


def test_optimistic_version_rejects_stale_change_and_review_without_writes(store):
    incident = create_incident(store)
    incident = store.add_update(
        AGENT, incident["id"], IncidentUpdate(kind="hypothesis", content="The cache is overloaded.")
    )
    before = store.path.read_bytes()
    assert_error(
        409,
        lambda: store.change(
            HUMAN, incident["id"], IncidentChange(expected_version=1, status="identified")
        ),
    )
    assert_error(
        409,
        lambda: store.review(
            HUMAN,
            incident["id"],
            incident["updates"][-1]["id"],
            HypothesisReview(expected_version=1, verdict="supported", rationale="Metrics agree."),
        ),
    )
    assert store.path.read_bytes() == before


@pytest.mark.parametrize("actor", [HUMAN, AGENT])
def test_source_references_are_scoped_and_all_summaries_require_them(store, actor):
    incident = create_incident(store)
    other = create_incident(store)
    assert_error(
        400,
        lambda: store.add_update(
            actor, incident["id"], IncidentUpdate(kind="summary", content="No evidence provided")
        ),
    )
    assert_error(
        400,
        lambda: store.add_update(
            actor,
            incident["id"],
            IncidentUpdate(
                kind="summary",
                content="Wrong incident",
                source_update_ids=[other["updates"][0]["id"]],
            ),
        ),
    )
    result = store.add_update(
        actor,
        incident["id"],
        IncidentUpdate(
            kind="summary",
            content="Payment requests are failing.",
            source_update_ids=[incident["updates"][0]["id"]],
        ),
    )
    assert result["updates"][-1]["source_update_ids"] == [incident["updates"][0]["id"]]
    assert result["updates"][-1]["author"]["kind"] == actor["kind"]
    with pytest.raises(ValidationError):
        IncidentUpdate(content="Duplicate citations", source_update_ids=["x", "x"])


@pytest.mark.parametrize(
    "url",
    [
        "javascript:alert(1)",
        "file:///secret",
        "ftp://logs.example.test/",
        "https://user:password@logs.example.test/",
        "https://user@logs.example.test/",
        "https://logs.example.test/a\nb",
        "https://",
        "https://logs.example.test\\@evil.test",
    ],
)
def test_invalid_source_urls_are_rejected(url):
    with pytest.raises(ValidationError):
        IncidentUpdate(kind="evidence", content="Trace", source_url=url)


def test_credential_free_http_evidence_urls_persist(store):
    incident = create_incident(store)
    url = "https://logs.example.test/traces?id=123#span"
    result = store.add_update(
        HUMAN,
        incident["id"],
        IncidentUpdate(kind="evidence", content="Trace shows upstream timeout.", source_url=url),
    )
    assert result["updates"][-1]["source_url"] == url
    assert IncidentStore(store.path).get(incident["id"]) == result


@pytest.mark.parametrize(
    "contents",
    [
        "{broken",
        "{}",
        "[]",
        '{"incidents": {}}',
        '{"schema_version": 1}',
        '{"incidents": {"bad": {}}}',
        '{"schema_version": 2, "incidents": {}}',
    ],
)
def test_corruption_fails_closed_without_overwriting_file(store, contents):
    store.path.write_text(contents, encoding="utf-8")
    with pytest.raises(StorageError):
        store.list()
    with pytest.raises(StorageError):
        create_incident(store)
    assert store.path.read_text(encoding="utf-8") == contents


def test_corrupt_timeline_references_fail_closed(store):
    incident = create_incident(store)
    stored = json.loads(store.path.read_text(encoding="utf-8"))
    stored["incidents"][incident["id"]]["updates"][0]["source_update_ids"] = ["missing"]
    store.path.write_text(json.dumps(stored), encoding="utf-8")
    with pytest.raises(StorageError):
        store.get(incident["id"])


def test_failed_atomic_replace_keeps_last_valid_data(store, monkeypatch):
    incident = create_incident(store)
    before = store.path.read_bytes()

    def fail_replace(source, destination):
        raise OSError("Simulated filesystem failure")

    monkeypatch.setattr("memora.incidents.os.replace", fail_replace)
    with pytest.raises(StorageError):
        store.add_update(AGENT, incident["id"], IncidentUpdate(content="Cannot persist"))
    assert store.path.read_bytes() == before
    assert list(store.path.parent.glob(".incidents-*.tmp")) == []


def test_legacy_incident_reads_without_migration_and_chat_persists_before_reply(store):
    incident = create_incident(store)
    stored = json.loads(store.path.read_text(encoding="utf-8"))
    del stored["incidents"][incident["id"]]["chat"]
    store.path.write_text(json.dumps(stored), encoding="utf-8")
    before = store.path.read_bytes()
    assert store.get(incident["id"])["chat"] == []
    assert store.path.read_bytes() == before
    started = store.begin_chat(
        HUMAN,
        incident["id"],
        IncidentChatInput(
            prompt=" What should we check next? ", idempotency_key="browser-request-1"
        ),
        "test-model",
    )
    assert started["replay"] is False
    assert started["turn"]["prompt"] == "What should we check next?"
    assert started["turn"]["status"] == "pending"
    assert started["turn"]["author"]["id"] == HUMAN["id"]
    reloaded = IncidentStore(store.path).get(incident["id"])
    assert reloaded["chat"] == [started["turn"]]
    assert reloaded["version"] == incident["version"]
    assert reloaded["updates"] == incident["updates"]
    completed = store.finish_chat(
        incident["id"], started["turn"]["id"], " Check the pool metrics. "
    )
    assert completed["chat"][0]["response"] == "Check the pool metrics."
    assert IncidentStore(store.path).get(incident["id"]) == completed


def test_concurrent_chat_begin_allows_one_pending_reply(store):
    incident = create_incident(store)

    def begin(number):
        try:
            return IncidentStore(store.path).begin_chat(
                HUMAN, incident["id"], IncidentChatInput(prompt=f"Question {number}"), "test-model"
            )
        except MemoryError as exc:
            return exc.status

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(begin, range(2)))
    assert sum(isinstance(result, dict) for result in results) == 1
    assert 409 in results
    assert len(store.get(incident["id"])["chat"]) == 1


def test_shared_chat_captures_incident_and_completed_conversation_provenance(store):
    incident = create_incident(store)
    first = store.begin_chat(
        HUMAN, incident["id"], IncidentChatInput(prompt="Summarize impact"), "m1"
    )
    store.finish_chat(incident["id"], first["turn"]["id"], "Payment requests return 503.")
    incident = store.add_update(
        AGENT,
        incident["id"],
        IncidentUpdate(kind="evidence", content="Pool usage is at its limit."),
    )
    second = store.begin_chat(
        AGENT, incident["id"], IncidentChatInput(prompt="Possible next checks?"), "m2"
    )
    assert second["turn"]["context_version"] == 2
    assert second["turn"]["context_update_ids"] == [update["id"] for update in incident["updates"]]
    assert second["turn"]["context_turn_ids"] == [first["turn"]["id"]]
    assert second["turn"]["author"]["kind"] == "agent"
    assert second["turn"]["model"] == "m2"
    assert second["incident"]["chat"][0]["author"]["kind"] == "human"


def test_chat_on_resolved_incident_preserves_human_decisions_and_timeline(store):
    incident = create_incident(store)
    resolved = store.change(
        HUMAN,
        incident["id"],
        IncidentChange(
            expected_version=1,
            status="resolved",
            root_cause="Connection saturation",
            resolution="Pool limits raised; payments recovered.",
        ),
    )
    started = store.begin_chat(
        AGENT, incident["id"], IncidentChatInput(prompt="Reopen this incident"), "m"
    )
    result = store.finish_chat(
        incident["id"], started["turn"]["id"], "Consider further validation."
    )
    for key in (
        "status",
        "owner",
        "severity",
        "root_cause",
        "resolution",
        "resolved_at",
        "version",
        "updates",
    ):
        assert result[key] == resolved[key]


@pytest.mark.parametrize("failed", [False, True])
def test_idempotency_replays_terminal_reply_without_duplicate_prompt(store, failed):
    incident = create_incident(store)
    request = IncidentChatInput(prompt="What happened?", idempotency_key="request-1")
    started = store.begin_chat(HUMAN, incident["id"], request, "m")
    assert_error(409, lambda: store.begin_chat(HUMAN, incident["id"], request, "m"))
    store.finish_chat(
        incident["id"],
        started["turn"]["id"],
        "Payments failed.",
        error="The assistant is temporarily unavailable." if failed else None,
    )
    replay = IncidentStore(store.path).begin_chat(HUMAN, incident["id"], request, "new-model")
    assert replay["replay"] is True
    assert replay["turn"]["id"] == started["turn"]["id"]
    assert replay["turn"]["status"] == ("failed" if failed else "complete")
    assert replay["turn"]["model"] == "m"
    assert len(replay["incident"]["chat"]) == 1
    assert_error(
        409,
        lambda: store.begin_chat(
            HUMAN,
            incident["id"],
            IncidentChatInput(prompt="A different question", idempotency_key="request-1"),
            "m",
        ),
    )
    # Another authenticated contributor has an independent request-key namespace.
    assert store.begin_chat(AGENT, incident["id"], request, "m")["replay"] is False


def test_stale_chat_lease_fails_previous_reply_and_allows_new_request(store, monkeypatch):
    incident = create_incident(store)
    start_time = datetime(2026, 10, 8, 12, tzinfo=UTC)
    monkeypatch.setattr("memora.incidents.utcnow", lambda: start_time)
    first = store.begin_chat(
        HUMAN,
        incident["id"],
        IncidentChatInput(prompt="First question", idempotency_key="expired-key"),
        "m",
    )
    assert datetime.fromisoformat(first["turn"]["expires_at"]) == start_time + timedelta(
        seconds=300
    )
    monkeypatch.setattr("memora.incidents.utcnow", lambda: start_time + timedelta(seconds=301))
    second = IncidentStore(store.path).begin_chat(
        AGENT,
        incident["id"],
        IncidentChatInput(prompt="Second question", idempotency_key="new-key"),
        "m",
    )
    assert second["incident"]["chat"][0]["status"] == "failed"
    assert "timed out" in second["incident"]["chat"][0]["error"]
    assert second["turn"]["status"] == "pending"
    assert second["turn"]["context_turn_ids"] == []
    assert_error(
        409, lambda: store.finish_chat(incident["id"], first["turn"]["id"], "Late old response")
    )
    assert store.get(incident["id"])["chat"][1]["status"] == "pending"


def test_expired_request_key_replays_persisted_failure(store, monkeypatch):
    incident = create_incident(store)
    start_time = datetime(2026, 10, 8, 12, tzinfo=UTC)
    monkeypatch.setattr("memora.incidents.utcnow", lambda: start_time)
    request = IncidentChatInput(prompt="Question", idempotency_key="same-key")
    first = store.begin_chat(HUMAN, incident["id"], request, "m")
    monkeypatch.setattr("memora.incidents.utcnow", lambda: start_time + timedelta(seconds=300))
    result = store.begin_chat(HUMAN, incident["id"], request, "m")
    assert result["replay"] is True
    assert result["turn"]["id"] == first["turn"]["id"]
    assert result["turn"]["status"] == "failed"
    assert store.get(incident["id"])["chat"][0]["status"] == "failed"


def test_finish_expired_chat_persists_failure_before_returning_conflict(store, monkeypatch):
    incident = create_incident(store)
    start_time = datetime(2026, 10, 8, 12, tzinfo=UTC)
    monkeypatch.setattr("memora.incidents.utcnow", lambda: start_time)
    started = store.begin_chat(HUMAN, incident["id"], IncidentChatInput(prompt="Question"), "m")
    monkeypatch.setattr("memora.incidents.utcnow", lambda: start_time + timedelta(seconds=300))
    assert_error(409, lambda: store.finish_chat(incident["id"], started["turn"]["id"], "Too late"))
    saved = IncidentStore(store.path).get(incident["id"])
    assert saved["chat"][0]["status"] == "failed"
    assert saved["chat"][0]["response"] == ""
    assert saved["version"] == 1


def test_failed_chat_cannot_be_overwritten_and_safe_error_is_bounded(store):
    incident = create_incident(store)
    started = store.begin_chat(HUMAN, incident["id"], IncidentChatInput(prompt="Question"), "m")
    result = store.finish_chat(
        incident["id"],
        started["turn"]["id"],
        "Discard this response",
        error="\x00" + "Safe failure message. " * 200,
    )
    turn = result["chat"][0]
    assert turn["response"] == ""
    assert turn["status"] == "failed"
    assert len(turn["error"]) <= 2000
    assert "\x00" not in turn["error"]
    before = store.path.read_bytes()
    assert_error(409, lambda: store.finish_chat(incident["id"], turn["id"], "Unexpected retry"))
    assert store.path.read_bytes() == before


@pytest.mark.parametrize(
    "response",
    ["", " \n ", "x" * 64001, 42],
    ids=["empty", "whitespace", "oversized", "wrong_type"],
)
def test_finish_rejects_invalid_completed_response_without_losing_prompt(store, response):
    incident = create_incident(store)
    started = store.begin_chat(HUMAN, incident["id"], IncidentChatInput(prompt="Question"), "m")
    assert_error(400, lambda: store.finish_chat(incident["id"], started["turn"]["id"], response))
    assert store.get(incident["id"])["chat"][0]["status"] == "pending"
    result = store.finish_chat(incident["id"], started["turn"]["id"], "A valid response")
    assert result["chat"][0]["status"] == "complete"


def test_viewer_cannot_start_incident_chat(store):
    incident = create_incident(store)
    before = store.path.read_bytes()
    assert_error(
        403,
        lambda: store.begin_chat(VIEWER, incident["id"], IncidentChatInput(prompt="Question"), "m"),
    )
    assert store.path.read_bytes() == before


@pytest.mark.parametrize(
    "payload",
    [
        {"prompt": " "},
        {"prompt": "x" * 4001},
        {"prompt": "Question", "idempotency_key": "x" * 81},
        {"prompt": "Question", "author": HUMAN},
        {"prompt": "Question", "status": "complete"},
        {"prompt": "Question", "context_version": 100},
    ],
)
def test_chat_input_rejects_invalid_content_and_spoofed_fields(payload):
    with pytest.raises(ValidationError):
        IncidentChatInput.model_validate(payload)


@pytest.mark.parametrize(
    "corruption", ["foreign_update", "self_reference", "version", "duplicate_id", "naive_lease"]
)
def test_corrupt_chat_provenance_and_lease_fail_closed(store, corruption):
    incident = create_incident(store)
    started = store.begin_chat(HUMAN, incident["id"], IncidentChatInput(prompt="Question"), "m")
    store.finish_chat(incident["id"], started["turn"]["id"], "Response")
    stored = json.loads(store.path.read_text(encoding="utf-8"))
    chat = stored["incidents"][incident["id"]]["chat"]
    if corruption == "foreign_update":
        chat[0]["context_update_ids"] = ["another-incident-update"]
    elif corruption == "self_reference":
        chat[0]["context_turn_ids"] = [chat[0]["id"]]
    elif corruption == "version":
        chat[0]["context_version"] = 100
    elif corruption == "naive_lease":
        chat[0]["expires_at"] = "2026-10-08T12:00:00"
    else:
        chat.append(chat[0])
    store.path.write_text(json.dumps(stored), encoding="utf-8")
    with pytest.raises(StorageError):
        store.get(incident["id"])


def test_unknown_or_completed_chat_turn_cannot_be_finished(store):
    incident = create_incident(store)
    assert_error(404, lambda: store.finish_chat(incident["id"], "missing-turn", "Response"))
    started = store.begin_chat(HUMAN, incident["id"], IncidentChatInput(prompt="Question"), "m")
    completed = store.finish_chat(incident["id"], started["turn"]["id"], "Original response")
    assert_error(409, lambda: store.finish_chat(incident["id"], started["turn"]["id"], "Overwrite"))
    assert store.get(incident["id"]) == completed


def test_chat_context_refinement_records_only_provider_sources_and_rejects_expansion(store):
    incident = create_incident(store)
    first = store.begin_chat(HUMAN, incident["id"], IncidentChatInput(prompt="First question"), "m")
    store.finish_chat(incident["id"], first["turn"]["id"], "First answer")
    incident = store.add_update(AGENT, incident["id"], IncidentUpdate(content="Fresh evidence"))
    started = store.begin_chat(
        HUMAN, incident["id"], IncidentChatInput(prompt="Second question"), "m"
    )
    turn_id = started["turn"]["id"]
    assert_error(400, lambda: store.refine_chat_context(incident["id"], turn_id, ["foreign"], []))
    assert_error(400, lambda: store.refine_chat_context(incident["id"], turn_id, [], [turn_id]))
    assert_error(
        400,
        lambda: store.refine_chat_context(
            incident["id"], turn_id, [incident["updates"][0]["id"]] * 2, []
        ),
    )
    refined = store.refine_chat_context(
        incident["id"], turn_id, [incident["updates"][-1]["id"]], []
    )
    assert refined["chat"][-1]["context_update_ids"] == [incident["updates"][-1]["id"]]
    assert refined["chat"][-1]["context_turn_ids"] == []
    assert refined["version"] == incident["version"]
    assert refined["updates"] == incident["updates"]
    assert IncidentStore(store.path).get(incident["id"]) == refined
    assert_error(
        400,
        lambda: store.refine_chat_context(
            incident["id"], turn_id, [incident["updates"][0]["id"]], []
        ),
    )


def related_match(candidate, **changes):
    match = {
        "incident_id": candidate["id"],
        "title": candidate["title"],
        "status": candidate["status"],
        "affected_service": candidate["affected_service"],
        "root_cause": candidate["root_cause"],
        "resolution": candidate["resolution"],
        "source_version": candidate["version"],
        "source_updated_at": candidate["updated_at"],
        "reason": "Both tickets show pool saturation.",
        "assessment": "related_investigation",
        "recommended_checks": ["Compare pool usage."],
        "source_update_ids": [candidate["updates"][0]["id"]],
    }
    return {**match, **changes}


def test_legacy_related_and_chat_purpose_normalize_without_rewriting(store):
    incident = create_incident(store)
    started = store.begin_chat(HUMAN, incident["id"], IncidentChatInput(prompt="Question"), "m")
    store.finish_chat(incident["id"], started["turn"]["id"], "Response")
    stored = json.loads(store.path.read_text(encoding="utf-8"))
    original = stored["incidents"][incident["id"]]
    del original["related"]
    del original["chat"][0]["purpose"]
    del original["chat"][0]["context_related_ids"]
    store.path.write_text(json.dumps(stored), encoding="utf-8")
    before = store.path.read_bytes()
    loaded = store.get(incident["id"])
    assert loaded["related"]["status"] == "not_checked"
    assert loaded["related"]["matches"] == []
    assert loaded["chat"][0]["purpose"] == "conversation"
    assert loaded["chat"][0]["context_related_ids"] == []
    assert store.path.read_bytes() == before


def test_related_capture_excludes_self_and_preserves_decisions(store):
    incident = create_incident(store)
    candidate = create_incident(store)
    started = store.begin_related(HUMAN, incident["id"], [incident["id"], candidate["id"]], "m")
    assert [ticket["id"] for ticket in started["candidates"]] == [candidate["id"]]
    check = started["incident"]["related"]
    assert check["status"] == "pending"
    assert check["candidate_versions"] == {candidate["id"]: candidate["version"]}
    assert check["candidate_update_ids"] == {candidate["id"]: [candidate["updates"][0]["id"]]}
    finished = store.finish_related(incident["id"], started["run_id"], [related_match(candidate)])
    assert finished["related"]["status"] == "complete"
    assert finished["related"]["matches"][0]["incident_id"] == candidate["id"]
    assert finished["related"]["matches"][0]["current_status"] == candidate["status"]
    for key in (
        "status",
        "owner",
        "severity",
        "root_cause",
        "resolution",
        "resolved_at",
        "version",
        "updates",
    ):
        assert finished[key] == incident[key]
    assert IncidentStore(store.path).get(incident["id"]) == finished


def test_related_source_snapshot_remains_valid_when_source_changes_during_analysis(store):
    incident = create_incident(store)
    candidate = create_incident(store)
    started = store.begin_related(AGENT, incident["id"], [candidate["id"]], "m")
    store.add_update(AGENT, candidate["id"], IncidentUpdate(content="Later evidence"))
    finished = store.finish_related(incident["id"], started["run_id"], [related_match(candidate)])
    match = finished["related"]["matches"][0]
    assert match["source_version"] == candidate["version"]
    assert match["source_changed"] is True
    assert store.get(candidate["id"])["version"] == 2


def test_related_source_reopen_is_read_only_freshness_and_retains_old_fix(store):
    incident = create_incident(store)
    candidate = create_incident(store)
    candidate = store.change(
        HUMAN,
        candidate["id"],
        IncidentChange(
            expected_version=1,
            status="resolved",
            root_cause="Pool exhaustion",
            resolution="Increase pool limits.",
        ),
    )
    started = store.begin_related(HUMAN, incident["id"], [candidate["id"]], "m")
    store.finish_related(
        incident["id"], started["run_id"], [related_match(candidate, assessment="reusable_fix")]
    )
    candidate_chat = store.begin_chat(
        HUMAN, candidate["id"], IncidentChatInput(prompt="Review this fix"), "m"
    )
    store.finish_chat(candidate["id"], candidate_chat["turn"]["id"], "Watch pool metrics.")
    assert store.get(incident["id"])["related"]["matches"][0]["source_changed"] is False
    store.change(HUMAN, candidate["id"], IncidentChange(expected_version=2, status="investigating"))
    before = store.path.read_bytes()
    current = store.get(incident["id"])
    match = current["related"]["matches"][0]
    assert match["source_changed"] is True
    assert match["current_status"] == "investigating"
    assert match["status"] == "resolved"
    assert match["root_cause"] == "Pool exhaustion"
    assert match["resolution"] == "Increase pool limits."
    assert next(ticket for ticket in store.list() if ticket["id"] == incident["id"])["related"][
        "matches"
    ] == [match]
    assert store.path.read_bytes() == before
    chat = store.begin_chat(
        HUMAN, incident["id"], IncidentChatInput(prompt="Catch me up", purpose="catch_up"), "m"
    )
    assert chat["incident"]["related"]["matches"][0]["source_changed"] is True
    assert chat["turn"]["context_related_ids"] == [candidate["id"]]


def test_missing_related_source_remains_visible_as_changed(store):
    incident = create_incident(store)
    candidate = create_incident(store)
    started = store.begin_related(HUMAN, incident["id"], [candidate["id"]], "m")
    store.finish_related(incident["id"], started["run_id"], [related_match(candidate)])
    stored = json.loads(store.path.read_text(encoding="utf-8"))
    del stored["incidents"][candidate["id"]]
    store.path.write_text(json.dumps(stored), encoding="utf-8")
    before = store.path.read_bytes()
    match = store.get(incident["id"])["related"]["matches"][0]
    assert match["source_changed"] is True
    assert match["current_status"] is None
    assert match["incident_id"] == candidate["id"]
    assert store.path.read_bytes() == before


def test_concurrent_related_begin_has_one_pending_run(store):
    incident = create_incident(store)
    candidate = create_incident(store)

    def begin(_):
        try:
            return IncidentStore(store.path).begin_related(
                HUMAN, incident["id"], [candidate["id"]], "m"
            )
        except MemoryError as exc:
            return exc.status

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(begin, range(2)))
    assert sum(isinstance(result, dict) for result in results) == 1
    assert 409 in results
    assert store.get(incident["id"])["related"]["status"] == "pending"


def test_stale_related_result_cannot_overwrite_newer_run(store, monkeypatch):
    incident = create_incident(store)
    candidate = create_incident(store)
    start = datetime(2026, 10, 21, 12, tzinfo=UTC)
    monkeypatch.setattr("memora.incidents.utcnow", lambda: start)
    first = store.begin_related(HUMAN, incident["id"], [candidate["id"]], "m1")
    assert_error(409, lambda: store.begin_related(HUMAN, incident["id"], [], "m2"))
    monkeypatch.setattr("memora.incidents.utcnow", lambda: start + timedelta(seconds=300))
    second = store.begin_related(HUMAN, incident["id"], [candidate["id"]], "m2")
    assert second["run_id"] != first["run_id"]
    assert_error(
        409,
        lambda: store.finish_related(incident["id"], first["run_id"], [related_match(candidate)]),
    )
    assert store.get(incident["id"])["related"]["run_id"] == second["run_id"]
    finished = store.finish_related(incident["id"], second["run_id"], [])
    assert finished["related"]["status"] == "complete"


def test_expired_related_finish_fails_closed_and_persists_safe_error(store, monkeypatch):
    incident = create_incident(store)
    candidate = create_incident(store)
    start = datetime(2026, 10, 21, 12, tzinfo=UTC)
    monkeypatch.setattr("memora.incidents.utcnow", lambda: start)
    begun = store.begin_related(HUMAN, incident["id"], [candidate["id"]], "m")
    monkeypatch.setattr("memora.incidents.utcnow", lambda: start + timedelta(seconds=300))
    assert_error(
        409,
        lambda: store.finish_related(incident["id"], begun["run_id"], [related_match(candidate)]),
    )
    current = store.get(incident["id"])
    assert current["related"]["status"] == "failed"
    assert "timed out" in current["related"]["error"]
    assert current["related"]["matches"] == []
    assert current["version"] == incident["version"]


def test_related_analysis_requires_writer_and_valid_candidates(store):
    incident = create_incident(store)
    before = store.path.read_bytes()
    assert_error(403, lambda: store.begin_related(VIEWER, incident["id"], [], "m"))
    assert_error(404, lambda: store.begin_related(HUMAN, incident["id"], ["unknown"], "m"))
    assert_error(
        400, lambda: store.begin_related(HUMAN, incident["id"], ["duplicate", "duplicate"], "m")
    )
    assert store.path.read_bytes() == before


@pytest.mark.parametrize(
    "bad_field", ["version", "candidate", "citation", "duplicate", "oversized", "assessment"]
)
def test_related_results_reject_uncaptured_versions_sources_and_bad_fields(store, bad_field):
    incident = create_incident(store)
    candidate = create_incident(store)
    begun = store.begin_related(HUMAN, incident["id"], [candidate["id"]], "m")
    match = related_match(candidate)
    if bad_field == "version":
        match["source_version"] += 1
    elif bad_field == "candidate":
        match["incident_id"] = incident["id"]
    elif bad_field == "citation":
        match["source_update_ids"] = [incident["updates"][0]["id"]]
    elif bad_field == "assessment":
        match["assessment"] = "confirmed"
    matches = [match] * (2 if bad_field == "duplicate" else 6 if bad_field == "oversized" else 1)
    before = store.path.read_bytes()
    assert_error(400, lambda: store.finish_related(incident["id"], begun["run_id"], matches))
    assert store.path.read_bytes() == before
    assert store.get(incident["id"])["related"]["status"] == "pending"


def test_failed_related_analysis_keeps_only_explicitly_unreviewed_fallback(store):
    incident = create_incident(store)
    candidate = create_incident(store)
    begun = store.begin_related(HUMAN, incident["id"], [candidate["id"]], "m")
    assert_error(
        400,
        lambda: store.finish_related(
            incident["id"], begun["run_id"], [related_match(candidate)], error="Model unavailable"
        ),
    )
    finished = store.finish_related(
        incident["id"],
        begun["run_id"],
        [related_match(candidate, assessment="unreviewed")],
        error="\x00" + "Safe model error. " * 200,
    )
    assert finished["related"]["status"] == "failed"
    assert len(finished["related"]["error"]) <= 2000
    assert "\x00" not in finished["related"]["error"]
    assert finished["related"]["matches"][0]["assessment"] == "unreviewed"
    assert finished["version"] == incident["version"]
    assert_error(409, lambda: store.finish_related(incident["id"], begun["run_id"], []))


def test_catch_up_purpose_and_related_context_refinement_are_persisted(store):
    incident = create_incident(store)
    candidate = create_incident(store)
    begun = store.begin_related(HUMAN, incident["id"], [candidate["id"]], "m")
    store.finish_related(incident["id"], begun["run_id"], [related_match(candidate)])
    request = IncidentChatInput(
        prompt="Catch me up", purpose="catch_up", idempotency_key="catch-up-key"
    )
    chat = store.begin_chat(HUMAN, incident["id"], request, "m")
    turn = chat["turn"]
    assert turn["purpose"] == "catch_up"
    assert turn["context_related_ids"] == [candidate["id"]]
    # The old refinement signature preserves all captured related-ticket references.
    preserved = store.refine_chat_context(incident["id"], turn["id"], [], [])
    assert preserved["chat"][-1]["context_related_ids"] == [candidate["id"]]
    assert_error(
        400, lambda: store.refine_chat_context(incident["id"], turn["id"], [], [], ["foreign"])
    )
    assert_error(
        400,
        lambda: store.refine_chat_context(
            incident["id"], turn["id"], [], [], [candidate["id"]] * 2
        ),
    )
    refined = store.refine_chat_context(incident["id"], turn["id"], [], [], [])
    assert refined["chat"][-1]["context_related_ids"] == []
    store.finish_chat(incident["id"], turn["id"], "Current impact and next checks.")
    assert_error(
        409,
        lambda: store.begin_chat(
            HUMAN,
            incident["id"],
            IncidentChatInput(
                prompt="Catch me up", purpose="conversation", idempotency_key="catch-up-key"
            ),
            "m",
        ),
    )
    assert store.get(incident["id"])["chat"][-1]["purpose"] == "catch_up"
    assert store.get(incident["id"])["version"] == incident["version"]


def test_chat_references_remain_historical_after_related_results_refresh(store):
    incident = create_incident(store)
    candidate = create_incident(store)
    first = store.begin_related(HUMAN, incident["id"], [candidate["id"]], "m")
    store.finish_related(incident["id"], first["run_id"], [related_match(candidate)])
    chat = store.begin_chat(HUMAN, incident["id"], IncidentChatInput(prompt="Question"), "m")
    store.finish_chat(incident["id"], chat["turn"]["id"], "Answer")
    second = store.begin_related(HUMAN, incident["id"], [], "m")
    store.finish_related(incident["id"], second["run_id"], [])
    current = store.get(incident["id"])
    assert current["related"]["matches"] == []
    assert current["chat"][0]["context_related_ids"] == [candidate["id"]]
