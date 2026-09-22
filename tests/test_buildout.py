from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from memora.api import create_app
from memora.auth import IdentityRegistry, MemoryError
from memora.models import (
    AccessRules,
    AgentCreate,
    AgentUpdate,
    ClaimOperation,
    MemoryQueryInput,
    PerspectiveInput,
    SourceReference,
    StoreInput,
    utcnow,
)


def shared(service):
    return service.store(
        service.identities.users["alice"],
        StoreInput(
            content="Shared launch report",
            context_tag="shared",
            access_rules=AccessRules(owner=["alice"], editors=["bob"]),
        ),
    )["id"]


def test_idempotency_is_atomic_scoped_and_rejects_changed_payload(service):
    alice, bob = (service.identities.users[name] for name in ("alice", "bob"))
    request = StoreInput(content="One event", idempotency_key="retry-1")
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: service.store(alice, request), range(8)))
    assert len({result["id"] for result in results}) == 1
    assert service.store(bob, request)["id"] != results[0]["id"]
    with pytest.raises(MemoryError, match="different request"):
        service.store(alice, StoreInput(content="Changed", idempotency_key="retry-1"))
    assert not any(key.startswith("_") for key in service.retrieve(alice)[0])


def test_expiry_supersession_and_historical_acl(service):
    alice, bob = (service.identities.users[name] for name in ("alice", "bob"))
    event_id = shared(service)
    before = utcnow().isoformat()
    service.lifecycle(alice, event_id, 1, (utcnow() - timedelta(seconds=1)).isoformat())
    assert service.retrieve(bob) == []
    assert service.retrieve(bob, as_of=before)[0]["id"] == event_id
    assert service.retrieve(bob, include_inactive=True)[0]["version"] == 2
    replacement = service.store(alice, StoreInput(content="Replacement"))["id"]
    service.lifecycle(alice, event_id, 2, superseded_by=replacement)
    with pytest.raises(MemoryError, match="cycle"):
        service.lifecycle(alice, replacement, 1, superseded_by=event_id)
    assert len(service.history(bob, event_id)["versions"]) == 3
    visible = service.retrieve(bob, include_inactive=True)[0]
    assert visible["superseded_by"] is None and visible["superseded"] is True
    service.update_access(alice, event_id, AccessRules(owner=["alice"]), 3)
    assert service.retrieve(bob, as_of=before) == []
    with pytest.raises(MemoryError):
        service.history(bob, event_id)


def test_sources_and_evidence_do_not_leak_linked_private_memories(service):
    alice, bob = (service.identities.users[name] for name in ("alice", "bob"))
    private = service.store(alice, StoreInput(content="Private evidence"))["id"]
    event_id = shared(service)
    source = SourceReference(kind="memory", reference=private, label="Private source")
    service.add_sources(alice, event_id, [source], 1)
    service.add_perspective(
        alice, event_id, PerspectiveInput(interpretation="Based on evidence", evidence=[source]), 2
    )
    assert service.retrieve(bob)[0]["sources"] == []
    assert service.conflicts(bob, event_id)["perspectives"][0]["evidence"] == []
    with pytest.raises(MemoryError):
        service.add_sources(bob, event_id, [source], 3)
    with pytest.raises(ValueError):
        SourceReference(kind="url", reference="javascript:alert(1)")


def test_semantic_candidates_are_acl_filtered_before_embedding(service):
    class FakeSearch:
        seen = []

        def scores(self, query, texts):
            self.seen.extend(texts)
            return [0.9] * len(texts)

    fake = FakeSearch()
    service.search = fake
    alice, bob = (service.identities.users[name] for name in ("alice", "bob"))
    service.store(alice, StoreInput(content="Confidential finances"))
    public = shared(service)
    results = service.retrieve(bob, "release announcement", mode="hybrid")
    assert [r["id"] for r in results] == [public]
    assert all("Confidential" not in text for text in fake.seen)


def test_agent_management_persists_and_revokes_existing_identity(tmp_path, identities):
    path = tmp_path / "identities.json"
    path.write_text(identities.config.model_dump_json())
    one, two = IdentityRegistry.from_file(path), IdentityRegistry.from_file(path)
    admin = one.users["alice"]
    created = one.manage(
        admin, "create", "new_agent", AgentCreate(id="new_agent", teams=["research"])
    )
    old = two.authenticate(created["token"])
    rotated = one.manage(admin, "rotate", "new_agent")
    with pytest.raises(MemoryError):
        two.current(old)
    fresh = two.authenticate(rotated["token"])
    one.manage(admin, "update", "new_agent", AgentUpdate(role="viewer", teams=[], disabled=True))
    with pytest.raises(MemoryError):
        two.current(fresh)
    assert all("token" not in value for value in one.list_agents(admin))
    with pytest.raises(MemoryError):
        one.manage(one.users["bob"], "create", "bad", AgentCreate(id="bad", is_admin=True))
    with pytest.raises(MemoryError, match="administrator"):
        one.manage(admin, "update", "alice", AgentUpdate(role="owner", teams=[], disabled=True))


def test_activity_shared_results_are_redacted_after_access_revocation(service):
    alice, bob = (service.identities.users[name] for name in ("alice", "bob"))
    event_id = shared(service)
    with TestClient(create_app(service)) as client:
        response = client.post(
            "/console/call",
            headers={"Authorization": f"Bearer {alice.token}"},
            json={"name": "retrieve", "arguments": {"query": "Shared"}},
        )
        assert response.status_code == 200
    assert service.activity(bob)["items"]
    assert service.activity(bob)["items"][0]["arguments"] == {
        "note": "Another agent's input is private"
    }
    service.update_access(alice, event_id, AccessRules(owner=["alice"]), 1)
    assert service.activity(bob)["items"] == []


def test_evaluation_runs_are_persisted_and_scoped(service):
    from memora.benchmarks import Benchmarks

    benchmarks = Benchmarks(service)
    report = benchmarks.run(service.identities.users["alice"])
    assert report["report"]["passed"]
    assert report["report"]["latency_avg_ms"] >= 0
    assert len(Benchmarks(service).list(service.identities.users["alice"])) == 1
    assert benchmarks.list(service.identities.users["bob"]) == []


def test_rotated_console_token_rebinds_cached_sdk_server(service):
    alice = service.identities.users["alice"]
    old_token = alice.token
    with TestClient(create_app(service)) as client:
        old_headers = {"Authorization": f"Bearer {old_token}"}
        assert (
            client.post("/console/call", headers=old_headers, json={"name": "stats"}).status_code
            == 200
        )
        rotated = client.post("/console/agents/alice/rotate", headers=old_headers).json()
        assert (
            client.post("/console/call", headers=old_headers, json={"name": "stats"}).status_code
            == 401
        )
        result = client.post(
            "/console/call",
            headers={"Authorization": f"Bearer {rotated['token']}"},
            json={"name": "stats"},
        )
        assert result.status_code == 200 and not result.json()["isError"]


def test_product_contract_query_diff_commit_and_forget(service):
    alice, bob = (service.identities.users[name] for name in ("alice", "bob"))
    event_id = shared(service)
    service.add_perspective(
        alice, event_id, PerspectiveInput(interpretation="Ship on Thursday", confidence=0.9)
    )
    proposed = service.add_perspective(
        bob, event_id, PerspectiveInput(interpretation="Ship on Friday", confidence=0.8)
    )
    committed = service.resolve_conflict(
        alice,
        event_id,
        proposed["perspective_id"],
        "Release owner reviewed the proposal",
        proposed["version"],
    )
    queried = service.query(
        bob,
        MemoryQueryInput(query="launch", limit=10, response_audience="team"),
    )
    assert queried["snapshot_id"].startswith("snap_")
    assert queried["freshness"] == "current"
    assert queried["results"][0]["resolved_perspective"] == proposed["perspective_id"]
    diff = service.diff(bob, event_id, 1, committed["version"])
    assert "perspectives" in diff["changes"]
    forgotten = service.forget(alice, event_id)
    assert forgotten["status"] == "logical_denial_and_payload_purged"
    assert service.retrieve(bob, include_archived=True) == []
    assert service.history(alice, event_id)["versions"][-1]["content"] == ""


def test_release_graph_isolated_branches_conservative_merge_and_revert(service):
    alice = service.identities.users["alice"]
    main = service.branches(alice)["branches"][0]
    first = service.commit_graph(
        alice,
        "main",
        main["head"],
        [
            ClaimOperation(
                op="assert_claim",
                subject="release-1",
                predicate="release_date",
                value="2026-10-01",
            )
        ],
        "Set initial release date",
    )
    feature = service.create_branch(alice, "alice-date", first["commit"]["id"])
    service.commit_graph(
        alice,
        feature["id"],
        first["commit"]["id"],
        [
            ClaimOperation(
                op="assert_claim",
                subject="release-1",
                predicate="release_date",
                value="2026-10-02",
            )
        ],
        "Alice proposal",
    )
    main_change = service.commit_graph(
        alice,
        "main",
        first["commit"]["id"],
        [
            ClaimOperation(
                op="assert_claim",
                subject="release-1",
                predicate="release_date",
                value="2026-10-03",
            )
        ],
        "Mainline update",
    )
    merge = service.merge_branches(
        alice,
        feature["id"],
        "main",
        service.branches(alice)["branches"][1]["head"],
        main_change["branch"]["head"],
        "Merge date proposal",
    )
    assert merge["status"] == "conflict"
    assert merge["conflict"]["conflicts"][0]["field"] == "release-1\x00release_date"

    proposal = service.propose_graph(
        alice,
        "main",
        main_change["branch"]["head"],
        [
            ClaimOperation(
                op="assert_claim",
                subject="release-1",
                predicate="owner",
                value="alice",
            )
        ],
        "Assign release owner",
    )
    committed = service.commit_graph(
        alice,
        "main",
        main_change["branch"]["head"],
        [],
        "Commit owner proposal",
        proposal["id"],
    )
    reverted = service.revert_graph(
        alice,
        "main",
        committed["commit"]["id"],
        committed["branch"]["head"],
        "Undo owner assignment",
    )
    assert reverted["status"] == "reverted"
    published = service.publish_graph(
        alice,
        "main",
        reverted["branch"]["head"],
        "Release 1 is approved for the team",
        AccessRules(owner=["alice"], viewers=["bob"]),
    )
    assert published["lineage_visibility"] == "restricted"
    assert (
        service.retrieve(service.identities.users["bob"], query="approved")[0]["id"]
        == published["event_id"]
    )
    with pytest.raises(MemoryError, match="workspace owner"):
        service.publish_graph(
            service.identities.users["bob"],
            "main",
            reverted["branch"]["head"],
            "Unauthorized publication",
            AccessRules(owner=["bob"], viewers=["alice"]),
        )
    with pytest.raises(MemoryError, match="Stale branch head"):
        service.commit_graph(alice, "main", main_change["branch"]["head"], [], "stale")
