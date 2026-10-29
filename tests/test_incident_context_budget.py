"""Large ticket metadata must share the same budget as evidence and conversation."""

import json

import pytest

from memora.incident_assistant import IncidentAssistant
from memora.incident_insights import IncidentInsights
from memora.incidents import IncidentStore

HUMAN = {"id": "responder", "name": "A" * 160, "kind": "human", "can_write": True}


class Provider:
    live = True
    model = "context-test"
    num_ctx = 4096


@pytest.fixture
def workspace(tmp_path):
    store = IncidentStore(tmp_path / "incidents.json")

    def create():
        return store.create(
            HUMAN,
            {
                "title": "Title " + "t" * 154,
                "summary": "Impact " + "s" * 3993,
                "affected_service": "service-" + "v" * 112,
                "owner": "o" * 80,
            },
        )

    candidates = []
    for _ in range(3):
        candidate = create()
        for index in range(9):
            candidate = store.add_update(
                HUMAN, candidate["id"], {"content": f"Evidence {index}: " + "e" * 5900}
            )
        candidate = store.change(
            HUMAN,
            candidate["id"],
            {
                "expected_version": candidate["version"],
                "status": "resolved",
                "root_cause": "Cause " + "c" * 3994,
                "resolution": "Fix " + "f" * 3996,
            },
        )
        candidates.append(candidate)
    incident = create()
    incident = store.change(
        HUMAN,
        incident["id"],
        {
            "expected_version": incident["version"],
            "root_cause": "Current cause " + "c" * 3986,
            "resolution": "Current mitigation " + "r" * 3981,
        },
    )
    incident = store.add_attempt(
        HUMAN,
        incident["id"],
        {
            "action": "Restart workers " + "a" * 1984,
            "outcome": "temporary",
            "result": "Recovered for 15 minutes ".ljust(4000, "r"),
        },
    )
    for index in range(8):
        incident = store.add_update(
            HUMAN, incident["id"], {"content": f"Later chatter {index}: " + "x" * 5900}
        )
    run = store.begin_related(
        HUMAN, incident["id"], [candidate["id"] for candidate in candidates], "context-test"
    )
    incident = store.finish_related(
        incident["id"],
        run["run_id"],
        [
            IncidentInsights._match(
                candidate,
                "Related evidence " + "e" * 1983,
                "possible_regression",
                ["Check " + "v" * 494] * 5,
                [entry["id"] for entry in candidate["updates"][-10:]],
            )
            for candidate in candidates
        ],
    )
    return store, incident, candidates


@pytest.mark.parametrize("num_ctx", [1024, 4096, 8192])
@pytest.mark.parametrize("purpose", ["conversation", "catch_up", "next_steps", "compare_fix"])
def test_metadata_evidence_and_history_respect_one_context_budget(workspace, num_ctx, purpose):
    store, incident, candidates = workspace
    provider = Provider()
    provider.num_ctx = num_ctx
    assistant = IncidentAssistant(store, provider)
    payload = {"prompt": "p" * 4000, "purpose": purpose}
    if purpose == "compare_fix":
        payload["related_incident_id"] = candidates[-1]["id"]
    run = assistant.prepare(HUMAN, incident["id"], payload)
    messages = run["messages"]
    budget = max(6000, min(24000, (num_ctx - 512) * 3))
    assert sum(len(message["content"]) + 32 for message in messages) <= budget
    assert messages[-1]["content"] == f"[{HUMAN['name']}] {run['turn']['prompt']}"
    metadata = json.loads(messages[1]["content"].split("\n", 2)[1])
    supplied_related = metadata.get("related_incidents", [])
    assert run["turn"]["context_related_ids"] == [item["incident_id"] for item in supplied_related]
    if purpose == "compare_fix":
        assert run["turn"]["context_related_ids"] == [candidates[-1]["id"]]
        snapshot = supplied_related[0]
        assert snapshot["prior_fix"].startswith("Fix ")
        assert snapshot["prior_root_cause"].startswith("Cause ")
        assert snapshot["impact"].startswith("Impact ")
        assert snapshot["source_version"] == candidates[-1]["version"]
        assert snapshot["source_changed"] is False
        assert snapshot["comparison_outdated"] is False
    context = messages[1]["content"]
    assert all(identifier in context for identifier in run["turn"]["context_update_ids"])
    if purpose != "conversation":
        attempt = metadata["fix_attempts"][0]
        assert attempt["outcome"] == "temporary"
        assert attempt["result"].startswith("Recovered for 15 minutes")
        assert set(attempt["source_update_ids"]) <= set(run["turn"]["context_update_ids"])


def test_omitted_related_snapshots_are_not_recorded_as_supplied_context(workspace):
    store, incident, _ = workspace
    provider = Provider()
    provider.num_ctx = 1024
    run = IncidentAssistant(store, provider).prepare(HUMAN, incident["id"], {"prompt": "p" * 4000})
    metadata = json.loads(run["messages"][1]["content"].split("\n", 2)[1])
    assert not metadata.get("related_incidents")
    assert run["turn"]["context_related_ids"] == []
    assert metadata["omitted_attempt_count"] == 1


def test_attempt_excerpts_leave_room_for_current_evidence_without_duplicate_sources(tmp_path):
    store = IncidentStore(tmp_path / "incidents.json")
    incident = store.create(
        HUMAN,
        {"title": "Checkout timeouts", "summary": "Requests fail", "affected_service": "checkout"},
    )
    incident = store.add_attempt(
        HUMAN,
        incident["id"],
        {
            "action": "Restart workers " + "a" * 600,
            "outcome": "temporary",
            "result": "Recovery lasted 15 minutes " + "r" * 800,
        },
    )
    attempt_sources = incident["attempts"][0]["source_update_ids"]
    incident = store.add_update(
        HUMAN,
        incident["id"],
        {"kind": "evidence", "content": "The connection pool is still 50 of 50, with zero idle."},
    )
    evidence = incident["updates"][-1]
    provider = Provider()
    provider.num_ctx = 1024
    run = IncidentAssistant(store, provider).prepare(
        HUMAN, incident["id"], {"prompt": "Next steps", "purpose": "next_steps"}
    )
    context = run["messages"][1]["content"]
    assert evidence["content"] in context
    assert evidence["id"] in run["turn"]["context_update_ids"]
    assert set(attempt_sources) <= set(run["turn"]["context_update_ids"])
    timeline = json.loads(context.split("\nUpdates: ", 1)[1].split("\n</ticket_context>", 1)[0])
    assert not set(attempt_sources) & {entry["id"] for entry in timeline}
