"""Guidance consumes shared evidence without treating suggestions as performed work."""

import copy
import json

import pytest
from pydantic import ValidationError

from memora.auth import MemoryError
from memora.incident_assistant import IncidentAssistant
from memora.incident_insights import IncidentInsights
from memora.incidents import IncidentChatInput, IncidentStore

HUMAN = {"id": "responder", "name": "Responder", "kind": "human", "can_write": True}


class Provider:
    live = True
    model = "guidance-test"
    num_ctx = 4096

    def __init__(self):
        self.calls = []

    def completion_stream(self, messages, num_predict=512):
        self.calls.append(copy.deepcopy(messages))
        yield "Inspect the exception cleanup path before repeating the restart."


@pytest.fixture
def workspace(tmp_path):
    store = IncidentStore(tmp_path / "incidents.json")
    provider = Provider()
    return store, provider, IncidentAssistant(store, provider)


def create(store, title="Checkout timeout", summary="The pool is already limited to 50."):
    return store.create(HUMAN, {"title": title, "summary": summary, "affected_service": "checkout"})


def fixed(store, title="Earlier checkout outage"):
    incident = create(store, title, "The old deployment had a pool limit of 5.")
    return store.change(
        HUMAN,
        incident["id"],
        {
            "expected_version": incident["version"],
            "status": "resolved",
            "root_cause": "Pool limit was 5 instead of 50.",
            "resolution": "Raised the limit to 50 and verified recovery.",
        },
    )


def relate(store, incident, candidates, assessment="possible_regression"):
    run = store.begin_related(HUMAN, incident["id"], [item["id"] for item in candidates], "m")
    matches = [
        IncidentInsights._match(
            item,
            "Compare the configured limit with current connection usage.",
            assessment,
            ["Verify that connections are released."],
            [item["updates"][-1]["id"]],
        )
        for item in candidates
    ]
    return store.finish_related(incident["id"], run["run_id"], matches)


def test_next_steps_retains_attempt_results_and_citations_despite_recent_chatter(workspace):
    store, provider, assistant = workspace
    incident = create(store)
    incident = store.add_attempt(
        HUMAN,
        incident["id"],
        {
            "action": "Restart workers",
            "outcome": "temporary",
            "result": "Recovered for 15 minutes.",
        },
    )
    attempt = incident["attempts"][0]
    for index in range(15):
        incident = store.add_update(
            HUMAN,
            incident["id"],
            {"content": f"Recent observation {index}: " + "x" * 2500},
        )
    before = copy.deepcopy(incident)
    result = assistant.chat(
        HUMAN,
        incident["id"],
        {"prompt": "CLIENT OVERRIDE", "purpose": "next_steps", "idempotency_key": "next"},
    )
    turn = result["turn"]
    messages = provider.calls[-1]
    context = json.dumps(messages)
    assert "CLIENT OVERRIDE" not in context
    assert "at most three specific checks" in turn["prompt"]
    assert "Recovered for 15 minutes" in context
    assert '"outcome": "temporary"' in messages[1]["content"]
    assert "Not tested means a proposal" in messages[0]["content"]
    assert "Earlier AI replies are suggestions" in messages[0]["content"]
    assert set(attempt["source_update_ids"]) <= set(turn["context_update_ids"])
    assert all(identifier in context for identifier in turn["context_update_ids"])
    assert sum(len(message["content"]) for message in messages) < 16000
    for key in ("updates", "version", "status", "attempts", "resolution"):
        assert result["incident"][key] == before[key]
    assert IncidentStore(store.path).get(incident["id"])["chat"][-1] == turn
    provider.live = False
    assert (
        assistant.chat(
            HUMAN,
            incident["id"],
            {
                "prompt": "A different client label",
                "purpose": "next_steps",
                "idempotency_key": "next",
            },
        )["turn"]
        == turn
    )
    assert len(provider.calls) == 1


def test_compare_uses_selected_third_match_and_only_its_saved_summary(workspace):
    store, provider, assistant = workspace
    candidates = [fixed(store, f"Earlier outage {index}") for index in range(3)]
    private = store.begin_chat(
        HUMAN, candidates[-1]["id"], {"prompt": "OTHER TICKET PRIVATE CHAT"}, "m"
    )
    store.finish_chat(candidates[-1]["id"], private["turn"]["id"], "OTHER TICKET PRIVATE REPLY")
    incident = relate(store, create(store), candidates)
    target = candidates[-1]
    response = assistant.chat(
        HUMAN,
        incident["id"],
        {
            "prompt": "CLIENT COMPARISON OVERRIDE",
            "purpose": "compare_fix",
            "related_incident_id": target["id"],
            "idempotency_key": "compare",
        },
    )
    turn = response["turn"]
    context = json.dumps(provider.calls[-1])
    assert turn["related_incident_id"] == target["id"]
    assert turn["context_related_ids"] == [target["id"]]
    assert "Important differences" in turn["prompt"]
    assert "CLIENT COMPARISON OVERRIDE" not in context
    assert target["root_cause"] in context
    assert target["resolution"] in context
    assert target["summary"] in context
    assert incident["summary"] in context
    assert "OTHER TICKET PRIVATE" not in context
    assert candidates[0]["id"] not in context
    assert candidates[1]["id"] not in context
    assert response["incident"]["version"] == incident["version"]
    with pytest.raises(MemoryError) as conflict:
        assistant.prepare(
            HUMAN,
            incident["id"],
            {
                "prompt": "Compare",
                "purpose": "compare_fix",
                "related_incident_id": candidates[0]["id"],
                "idempotency_key": "compare",
            },
        )
    assert conflict.value.status == 409


def test_comparison_reports_reopened_source_and_changed_current_evidence(workspace):
    store, provider, assistant = workspace
    candidate = fixed(store)
    incident = relate(store, create(store), [candidate])
    store.change(
        HUMAN,
        candidate["id"],
        {"expected_version": candidate["version"], "status": "investigating"},
    )
    store.add_update(HUMAN, incident["id"], {"content": "A newer symptom appeared."})
    assistant.chat(
        HUMAN,
        incident["id"],
        {"prompt": "Compare", "purpose": "compare_fix", "related_incident_id": candidate["id"]},
    )
    context = provider.calls[-1][1]["content"]
    assert '"source_changed": true' in context
    assert '"comparison_outdated": true' in context
    assert '"current_status": "investigating"' in context
    assert candidate["resolution"] in context


@pytest.mark.parametrize("reviewed", [False, True])
def test_comparison_rejects_unreviewed_or_unlinked_target_without_saving_chat(workspace, reviewed):
    store, provider, assistant = workspace
    candidate = fixed(store)
    incident = create(store)
    if not reviewed:
        incident = relate(store, incident, [candidate], "unreviewed")
    before = store.path.read_bytes()
    with pytest.raises(MemoryError) as error:
        assistant.prepare(
            HUMAN,
            incident["id"],
            {"prompt": "Compare", "purpose": "compare_fix", "related_incident_id": candidate["id"]},
        )
    assert error.value.status == 409
    assert provider.calls == []
    assert store.path.read_bytes() == before


@pytest.mark.parametrize(
    "payload",
    [
        {"purpose": "compare_fix"},
        {"purpose": "next_steps", "related_incident_id": "inc_other"},
        {"related_incident_id": "inc_other"},
    ],
)
def test_contextual_action_validates_target_pairing(payload):
    with pytest.raises(ValidationError):
        IncidentChatInput(prompt="Question", **payload)


def test_attempt_context_records_latest_result_and_omission_count(workspace):
    store, provider, assistant = workspace
    incident = create(store)
    incident = store.add_attempt(HUMAN, incident["id"], {"action": "Increase connection pool"})
    attempt = incident["attempts"][0]
    incident = store.change_attempt(
        HUMAN,
        incident["id"],
        attempt["id"],
        {
            "expected_version": incident["version"],
            "outcome": "failed",
            "result": "Still times out.",
        },
    )
    failed = copy.deepcopy(incident["attempts"][0])
    for index in range(8):
        incident = store.add_attempt(
            HUMAN, incident["id"], {"action": f"Untested suggestion {index}: " + "x" * 1000}
        )
    response = assistant.chat(HUMAN, incident["id"], {"prompt": "Should we increase the pool?"})
    context = provider.calls[-1][1]["content"]
    metadata = json.loads(context.split("\n", 2)[1])
    assert metadata["omitted_attempt_count"] > 0
    recorded = next(item for item in metadata["fix_attempts"] if item["id"] == failed["id"])
    assert recorded["outcome"] == "failed"
    assert recorded["result"] == "Still times out."
    assert set(failed["source_update_ids"]) <= set(response["turn"]["context_update_ids"])
