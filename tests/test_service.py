import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import pytest
from pydantic import ValidationError

from memora.auth import MemoryError
from memora.models import AccessRules, PerspectiveInput, StoreInput
from memora.service import MemoryService
from memora.storage import JsonStorage, StorageError


def shared(service):
    alice = service.identities.users["alice"]
    return service.store(
        alice,
        StoreInput(
            content="Release report",
            context_tag="shared",
            tags=["Release"],
            access_rules=AccessRules(owner=["alice"], editors=["bob"], viewers=["viewer"]),
            perspective=PerspectiveInput(interpretation="Routine request"),
        ),
    )["id"]


def test_private_isolation_and_no_global_owner_bypass(service):
    alice, bob = (service.identities.users[name] for name in ("alice", "bob"))
    event_id = service.store(bob, StoreInput(content="Secret report"))["id"]
    assert service.retrieve(alice, "secret") == []
    assert service.stats(alice)["total_events"] == 0
    for key in (event_id, "evt_missing"):
        with pytest.raises(MemoryError, match="Event not found") as error:
            service.conflicts(alice, key)
        assert error.value.status == 404
    with service.storage.transaction() as state:
        assert len([a for a in state["access_log"] if a["denied_event_id"]]) == 2


def test_private_cannot_be_shared_accidentally(service):
    with pytest.raises(MemoryError, match="Private events"):
        service.store(
            service.identities.users["alice"],
            StoreInput(
                content="secret", access_rules=AccessRules(owner=["alice"], viewers=["bob"])
            ),
        )


def test_claimed_identity_cannot_spoof_creator(service):
    with pytest.raises(MemoryError, match="authenticated identity"):
        service.store(service.identities.users["bob"], StoreInput(content="x", user_id="alice"))


def test_viewer_cannot_create_or_edit_even_if_granted_editor(service):
    viewer = service.identities.users["viewer"]
    with pytest.raises(MemoryError):
        service.store(viewer, StoreInput(content="x"))
    event_id = service.store(
        service.identities.users["alice"],
        StoreInput(
            content="x",
            context_tag="shared",
            access_rules=AccessRules(owner=["alice"], editors=["viewer"]),
        ),
    )["id"]
    assert len(service.retrieve(viewer)) == 1
    with pytest.raises(MemoryError) as error:
        service.add_perspective(viewer, event_id, PerspectiveInput(interpretation="x"))
    assert error.value.status == 403


def test_team_membership_and_explicit_team_grants(service):
    alice, bob, outsider = (service.identities.users[name] for name in ("alice", "bob", "outsider"))
    event_id = service.store(alice, StoreInput(content="team", context_tag="team:research"))["id"]
    assert len(service.retrieve(bob)) == 1
    assert service.retrieve(outsider) == []
    with pytest.raises(MemoryError):
        service.add_perspective(bob, event_id, PerspectiveInput(interpretation="x"))
    with pytest.raises(MemoryError):
        service.store(outsider, StoreInput(content="x", context_tag="team:research"))
    service.store(
        alice,
        StoreInput(
            content="explicit team",
            context_tag="shared",
            access_rules=AccessRules(owner=["alice"], viewers=["team:research"]),
        ),
    )
    assert len(service.retrieve(bob)) == 2


@pytest.mark.parametrize(
    "rules",
    [
        {"owner": ["bob"]},
        {"owner": ["alice"], "editors": ["unknown"]},
        {"owner": ["alice"], "viewers": ["team:unknown"]},
        {"owner": ["alice", "team:research"]},
    ],
)
def test_rejects_invalid_acl(service, rules):
    with pytest.raises(MemoryError):
        service.store(
            service.identities.users["alice"],
            StoreInput(
                content="x", context_tag="shared", access_rules=AccessRules.model_validate(rules)
            ),
        )


def test_conflict_resolution_versioning_history_and_reopening(service):
    alice, bob = (service.identities.users[name] for name in ("alice", "bob"))
    event_id = shared(service)
    second = service.add_perspective(
        bob, event_id, PerspectiveInput(interpretation="Escalation"), 1
    )
    assert second["version"] == 2
    with pytest.raises(MemoryError) as error:
        service.resolve_conflict(bob, event_id, second["perspective_id"], "my choice", 2)
    assert error.value.status == 403
    with pytest.raises(MemoryError, match="Version conflict"):
        service.resolve_conflict(alice, event_id, second["perspective_id"], "stale", 1)
    resolved = service.resolve_conflict(alice, event_id, second["perspective_id"], "Confirmed", 2)
    assert resolved["resolution"]["arbitrated_by"] == "alice"
    assert service.retrieve(alice)[0]["resolved_perspective"] == second["perspective_id"]
    service.add_perspective(bob, event_id, PerspectiveInput(interpretation="New evidence"), 3)
    conflict = service.conflicts(alice, event_id)
    assert conflict["resolution"] is None
    assert len(conflict["resolutions"]) == 1
    assert len(conflict["perspectives"]) == 3
    assert service.retrieve(alice)[0]["resolved_perspective"] is None
    assert service.stats(alice)["conflict_rate"] == 1


def test_winner_must_belong_to_event(service):
    event_id = shared(service)
    alice = service.identities.users["alice"]
    service.add_perspective(alice, event_id, PerspectiveInput(interpretation="other"))
    with pytest.raises(MemoryError, match="does not belong"):
        service.resolve_conflict(alice, event_id, "per_other_event", "reason", 2)
    assert service.conflicts(alice, event_id)["resolutions"] == []


def test_revoke_access_applies_to_search_conflicts_and_stats(service):
    alice, bob = (service.identities.users[name] for name in ("alice", "bob"))
    event_id = shared(service)
    assert len(service.retrieve(bob)) == 1
    service.update_access(alice, event_id, AccessRules(owner=["alice"]), 1)
    assert service.retrieve(bob) == []
    with pytest.raises(MemoryError):
        service.conflicts(bob, event_id)
    assert service.stats(bob)["total_events"] == 0
    assert service.stats(bob)["privacy_leakage_pct"] == 0


def test_archive_timestamps_read_only_and_restart(service):
    alice = service.identities.users["alice"]
    event_id = shared(service)
    first = service.retrieve(alice)[0]
    service.archive(alice, event_id, 1)
    assert service.retrieve(alice) == []
    archived = service.retrieve(alice, include_archived=True)[0]
    assert archived["version"] == 2
    assert datetime.fromisoformat(archived["created_at"]) <= datetime.fromisoformat(
        archived["archived_at"]
    )
    assert archived["accessed_at"] >= first["accessed_at"]
    assert archived["accessed_by"] == ["alice"]
    with pytest.raises(MemoryError, match="read-only"):
        service.add_perspective(alice, event_id, PerspectiveInput(interpretation="x"))
    restarted = MemoryService(JsonStorage(service.storage.directory), service.identities)
    assert restarted.retrieve(alice, include_archived=True)[0]["id"] == event_id


def test_search_tag_pagination_and_perspective_text(service):
    alice = service.identities.users["alice"]
    shared(service)
    for i in range(4):
        service.store(alice, StoreInput(content=f"other {i}", tags=["Other"]))
    assert len(service.retrieve(alice, tag="RELEASE")) == 1
    assert len(service.retrieve(alice, "routine request")) == 1
    assert service.retrieve(alice, "routine absent") == []
    first = service.retrieve(alice, limit=2)
    second = service.retrieve(alice, limit=2, offset=2)
    assert not {e["id"] for e in first} & {e["id"] for e in second}
    with pytest.raises(MemoryError):
        service.retrieve(alice, limit=0)


@pytest.mark.parametrize(
    "payload",
    [
        {"content": " "},
        {"content": "x", "timestamp": "2020-01-01T00:00:00"},
        {"content": "x", "timestamp": "2099-01-01T00:00:00Z"},
        {"content": "x", "context_tag": "public"},
        {"content": "x", "created_by": "bob"},
        {"content": "x", "tags": [""]},
        {"content": "x", "perspective": {"interpretation": "x", "confidence": float("nan")}},
    ],
)
def test_invalid_event_inputs(payload):
    with pytest.raises(ValidationError):
        StoreInput.model_validate(payload)


def test_empty_stats_dont_invent_measurements(service):
    stats = service.stats(service.identities.users["alice"])
    assert stats["recall_accuracy"] is None
    assert stats["privacy_leakage_pct"] is None
    assert stats["avg_event_freshness_hours"] is None


def test_threaded_writers_do_not_lose_updates(service):
    event_id = shared(service)

    def append(i):
        user = service.identities.users["alice" if i % 2 else "bob"]
        return service.add_perspective(user, event_id, PerspectiveInput(interpretation=f"view {i}"))

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(append, range(20)))
    assert len({r["perspective_id"] for r in results}) == 20
    assert len(service.conflicts(service.identities.users["alice"], event_id)["perspectives"]) == 21
    assert service.retrieve(service.identities.users["alice"])[0]["version"] == 21


def test_storage_rolls_back_failed_transaction(service):
    with pytest.raises(RuntimeError), service.storage.transaction() as state:
        state["events"]["oops"] = {"content": "partial"}
        raise RuntimeError("abort")
    with service.storage.transaction() as state:
        assert state["events"] == {}


def test_recovers_interrupted_multifile_commit(service, monkeypatch):
    shared(service)
    original = service.storage._atomic_write

    def fail(path, value):
        if path.name == "conflicts.json":
            raise OSError("simulated interruption")
        original(path, value)

    monkeypatch.setattr(service.storage, "_atomic_write", fail)
    with pytest.raises(OSError):
        service.store(service.identities.users["alice"], StoreInput(content="committed in journal"))
    reopened = MemoryService(JsonStorage(service.storage.directory), service.identities)
    assert len(reopened.retrieve(service.identities.users["alice"])) == 2
    assert not service.storage.journal.exists()
    for name in service.storage.files:
        json.loads((service.storage.directory / f"{name}.json").read_text())


def test_corrupt_json_fails_closed_without_overwrite(service):
    shared(service)
    path = service.storage.directory / "events.json"
    path.write_text("broken", encoding="utf-8")
    with pytest.raises(StorageError):
        service.retrieve(service.identities.users["alice"])
    assert path.read_text() == "broken"


def test_missing_file_fails_closed(service):
    shared(service)
    (service.storage.directory / "conflicts.json").unlink()
    with pytest.raises(StorageError, match="Incomplete"):
        service.retrieve(service.identities.users["alice"])
