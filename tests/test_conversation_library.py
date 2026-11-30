import json

from fastapi.testclient import TestClient

from memora.api import create_app
from memora.shared_context import SharedContext


def test_bulk_moves_are_atomic_private_and_support_unfiled_home(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    app = create_app(service)
    a, b, anonymous = (TestClient(app) for _ in range(3))
    root = "/shared-context/api/library"
    aid = a.post("/shared-context/api/join", json={"name": "Alice"}).json()["user"]
    b.post("/shared-context/api/join", json={"name": "Bob"})
    first = a.post(root, json={"transcript": "Source A"}).json()["record"]
    second = a.post(root, json={"kind": "note", "content": "Source B"}).json()["record"]
    hidden = b.post(root, json={"transcript": "Bob's private source"}).json()["record"]
    private = a.post(
        root + "/collections", json={"name": "Destination", "visibility": "private"}
    ).json()["collection_id"]
    team = a.post(root + "/collections", json={"name": "Team"}).json()["collection_id"]
    body = {"record_ids": [first["id"], second["id"]], "destination_id": private}
    assert anonymous.post(root + "/move", json=body).status_code == 401
    assert a.post(root + "/move", json=body | {"destination_id": team}).status_code == 422
    assert (
        a.post(root + "/move", json=body | {"record_ids": [first["id"], hidden["id"]]}).status_code
        == 404
    )
    assert all(not item["collection_ids"] for item in a.get(root).json()["records"])
    assert a.post(root + "/move", json=body).status_code == 200
    for item in a.get(root).json()["records"]:
        assert item["collection_ids"] == [private]
        assert item["visibility"] == "private"
    assert all(item["id"] != private for item in b.get(root).json()["collections"])
    restored = SharedContext(app.state.shared_context.path)
    assert restored.library_read(first["id"], [aid])["collection_ids"] == [private]
    assert a.post(root + "/move", json={"record_ids": [], "destination_id": ""}).status_code == 422
    assert a.post(root + "/move", json=body | {"destination_id": "unknown"}).status_code == 404
    assert a.get(f"{root}/{first['id']}").json()["record"]["collection_ids"] == [private]
    assert a.post(root + "/move", json=body | {"destination_id": ""}).status_code == 200
    assert all(not item["collection_ids"] for item in a.get(root).json()["records"])
    assert a.get(f"{root}/{first['id']}").json()["record"]["turns"] == first["turns"]


def test_standalone_notes_are_private_editable_searchable_and_never_summarized(
    service, monkeypatch
):
    monkeypatch.setenv("LLM_MODEL", "")
    app = create_app(service)
    alice, bob = TestClient(app), TestClient(app)
    root = "/shared-context/api/library"
    alice_id = alice.post("/shared-context/api/join", json={"name": "Alice"}).json()["user"]
    bob.post("/shared-context/api/join", json={"name": "Bob"})

    def forbidden(*_):
        raise AssertionError("Standalone notes must not call the model")

    monkeypatch.setattr(app.state.shared_context, "_llm", forbidden)
    app.state.shared_context.model = "enabled-for-test"
    saved = alice.post(
        root,
        json={
            "kind": "note",
            "title": "My plan",
            "content": "Private sentinel <script>example</script>",
        },
    )
    assert saved.status_code == 201
    record = saved.json()["record"]
    path = f"{root}/{record['id']}"
    assert record["kind"] == "note" and record["turns"] == []
    assert record["visibility"] == "private" and record["source"] == "User note"
    assert bob.get(root, params={"query": "sentinel"}).json()["records"] == []
    assert bob.post(path, json={"content": "spoof"}).status_code == 404
    assert alice.post(path, json={"content": "Updated note", "tags": ["plan"]}).status_code == 200
    assert alice.get(path).json()["record"]["summary"] == "Updated note"
    assert alice.post(path, json={"content": " "}).status_code == 422
    assert alice.post(root, json={"kind": "note", "content": " "}).status_code == 422
    assert alice.post(root, json={"kind": "note", "content": "a" * 20001}).status_code == 422
    alice.post(path, json={"visibility": "team"})
    assert bob.get(path).json()["record"]["content"] == "Updated note"
    restored = SharedContext(app.state.shared_context.path)
    assert restored.library_read(record["id"], [alice_id])["content"] == "Updated note"


def test_nested_folders_rename_move_privacy_and_cycle_prevention(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    app = create_app(service)
    alice, bob = TestClient(app), TestClient(app)
    root = "/shared-context/api/library"
    alice_id = alice.post("/shared-context/api/join", json={"name": "Alice"}).json()["user"]
    bob.post("/shared-context/api/join", json={"name": "Bob"})

    def folder(name, parent="", visibility="private"):
        response = alice.post(
            f"{root}/collections",
            json={"name": name, "parent_id": parent, "visibility": visibility},
        )
        assert response.status_code == 201
        return response.json()["collection_id"]

    project = folder("Secret project")
    child = folder("Research", project)
    grandchild = folder("Evidence", child)
    team = folder("Team project", visibility="team")
    assert [item["name"] for item in bob.get(root).json()["collections"]] == ["Team project"]
    assert (
        alice.post(
            f"{root}/collections", json={"name": "Research", "parent_id": project}
        ).status_code
        == 422
    )
    sibling = folder("Research")  # Duplicate names are valid in different parents.
    path = f"{root}/collections/{child}"
    assert bob.post(path, json={"action": "rename", "name": "Spoof"}).status_code == 404
    assert (
        bob.post(f"{root}/collections", json={"name": "Spoof", "parent_id": project}).status_code
        == 422
    )
    assert alice.post(path, json={"action": "rename", "name": "Investigations"}).status_code == 200
    assert (
        alice.post(
            f"{root}/collections/{project}", json={"action": "reparent", "parent_id": grandchild}
        ).status_code
        == 422
    )
    assert alice.post(path, json={"action": "reparent", "parent_id": team}).status_code == 422
    note = alice.post(
        root, json={"kind": "note", "title": "Evidence", "content": "Private folder content"}
    ).json()["record"]
    body = {"action": "add", "record_id": note["id"]}
    assert alice.post(path, json=body).status_code == 200
    assert alice.post(f"{root}/collections/{team}", json=body).status_code == 404
    assert alice.post(f"{root}/{note['id']}", json={"title": "Changed title"}).status_code == 200
    assert child in alice.get(f"{root}/{note['id']}").json()["record"]["collection_ids"]
    assert (
        alice.post(f"{root}/collections/{sibling}", json=body | {"action": "move"}).status_code
        == 200
    )
    assert alice.get(f"{root}/{note['id']}").json()["record"]["collection_ids"] == [sibling]
    alice.post(f"{root}/{note['id']}", json={"visibility": "team"})
    assert bob.get(f"{root}/{note['id']}").json()["record"]["collection_ids"] == []
    assert "Secret project" not in json.dumps(bob.get(root).json())
    assert alice.post(path, json={"action": "reparent", "parent_id": sibling}).status_code == 200
    restored = SharedContext(app.state.shared_context.path)
    folders = {item["id"]: item for item in restored.library_collections([alice_id])}
    assert folders[child]["parent_id"] == sibling
    assert folders[child]["name"] == "Investigations"
    assert folders[grandchild]["parent_id"] == child


def test_user_notes_attribution_editing_search_privacy_and_persistence(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    app = create_app(service)
    alice, bob, anonymous = (TestClient(app) for _ in range(3))
    root = "/shared-context/api/library"
    alice_id = alice.post("/shared-context/api/join", json={"name": "Alice"}).json()["user"]
    bob.post("/shared-context/api/join", json={"name": "Bob"})
    saved = alice.post(root, json={"transcript": "Original evidence"}).json()["record"]
    path = f"{root}/{saved['id']}"
    notes = path + "/notes"
    assert anonymous.post(notes, json={"content": "spoof"}).status_code == 401
    assert bob.post(notes, json={"content": "spoof"}).status_code == 404
    assert (
        alice.post(
            notes, json={"content": "Human-only-sentinel <script>example</script>"}
        ).status_code
        == 200
    )
    record = alice.get(path).json()["record"]
    first = record["notes"][0]
    assert first["author"] == "Alice" and first["can_edit"]
    assert record["summary"] == saved["summary"]
    assert record["turns"] == saved["turns"]
    assert "Human-only-sentinel" not in json.dumps(bob.get(root).json())
    assert alice.get(root, params={"query": "Human-only-sentinel"}).json()["records"]
    alice.post(path, json={"visibility": "team"})
    assert (
        bob.post(notes, json={"content": "Bob's observations", "author": "Alice"}).status_code
        == 200
    )
    record = bob.get(path).json()["record"]
    assert [note["author"] for note in record["notes"]] == ["Alice", "Bob"]
    assert record["notes"][0]["can_edit"] is False
    second = record["notes"][1]
    assert (
        bob.post(
            notes, json={"action": "edit", "note_id": first["id"], "content": "overwrite"}
        ).status_code
        == 404
    )
    assert alice.post(notes, json={"action": "delete", "note_id": second["id"]}).status_code == 404
    assert (
        bob.post(
            notes,
            json={"action": "edit", "note_id": second["id"], "content": "Updated observation"},
        ).status_code
        == 200
    )
    for content in (" ", "a" * 8001, 42):
        assert alice.post(notes, json={"content": content}).status_code == 422
    restored = SharedContext(app.state.shared_context.path)
    assert (
        restored.library_read(saved["id"], [alice_id])["notes"][1]["content"]
        == "Updated observation"
    )
    assert alice.post(notes, json={"action": "delete", "note_id": first["id"]}).status_code == 200
    assert alice.get(root, params={"query": "Human-only-sentinel"}).json()["records"] == []
    alice.post(path, json={"visibility": "private"})
    assert bob.get(path).status_code == 404
    assert bob.post(notes, json={"content": "After revocation"}).status_code == 404
    assert "Updated observation" not in json.dumps(bob.get(root).json())


def test_organization_choices_are_permission_filtered_canonical_and_search_independent(
    service, monkeypatch
):
    monkeypatch.setenv("LLM_MODEL", "")
    app = create_app(service)
    alice, bob = TestClient(app), TestClient(app)
    root = "/shared-context/api/library"
    alice.post("/shared-context/api/join", json={"name": "Alice"})
    bob.post("/shared-context/api/join", json={"name": "Bob"})
    private = alice.post(
        root,
        json={"transcript": "private", "project": "Secret Project", "category": "Secret Category"},
    ).json()["record"]
    visible = bob.get(root).json()["organization"]
    assert "Secret Project" not in visible["projects"]
    assert "Secret Category" not in visible["categories"]
    shared = alice.post(
        root, json={"transcript": "shared", "project": "Platform Team", "category": "Team Findings"}
    ).json()["record"]
    alice.post(f"{root}/{shared['id']}", json={"visibility": "team"})
    choices = bob.get(root, params={"query": "no matching transcript"}).json()["organization"]
    assert "Platform Team" in choices["projects"]
    assert "Team Findings" in choices["categories"]
    new = bob.post(
        root,
        json={"transcript": "another", "project": " platform   TEAM ", "category": "team FINDINGS"},
    ).json()["record"]
    assert new["project"] == "Platform Team"
    assert new["category"] == "Team Findings"
    edited = bob.post(
        f"{root}/{new['id']}", json={"project": "PLATFORM TEAM", "category": " debugging "}
    ).json()["record"]
    assert edited["project"] == "Platform Team" and edited["category"] == "Debugging"
    alice.post(f"{root}/{shared['id']}", json={"visibility": "private"})
    assert "Secret Project" not in bob.get(root).json()["organization"]["projects"]
    assert alice.get(f"{root}/{private['id']}").json()["record"]["project"] == "Secret Project"


def test_shared_collection_contributions_privacy_revocation_and_persistence(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    app = create_app(service)
    alice, bob, anonymous = (TestClient(app) for _ in range(3))
    root = "/shared-context/api/library"
    alice_id = alice.post("/shared-context/api/join", json={"name": "Alice"}).json()["user"]
    bob.post("/shared-context/api/join", json={"name": "Bob"})
    created = alice.post(f"{root}/collections", json={"name": "Login bugs"})
    assert created.status_code == 201
    collection_id = created.json()["collection_id"]
    path = f"{root}/collections/{collection_id}"
    assert alice.post(f"{root}/collections", json={"name": " LOGIN BUGS "}).status_code == 422
    assert alice.post(f"{root}/collections", json={"name": " "}).status_code == 422
    assert anonymous.post(f"{root}/collections", json={"name": "Bad"}).status_code == 401
    assert anonymous.post(path, json={"action": "add", "record_id": "bad"}).status_code == 401

    a = alice.post(
        root, json={"title": "Alice debugging", "transcript": "Alice private sentinel"}
    ).json()["record"]
    b = bob.post(
        root, json={"title": "Bob testing", "transcript": "Bob's original test results"}
    ).json()["record"]
    assert alice.post(path, json={"action": "add", "record_id": a["id"]}).status_code == 404
    assert bob.post(path, json={"action": "add", "record_id": a["id"]}).status_code == 404
    assert "sentinel" not in json.dumps(bob.get(root).json())
    assert bob.get(root).json()["collections"][0]["conversation_count"] == 0
    for browser, record in ((alice, a), (bob, b)):
        browser.post(f"{root}/{record['id']}", json={"visibility": "team"})
        assert (
            browser.post(path, json={"action": "add", "record_id": record["id"]}).status_code == 200
        )
    # A teammate can contribute to a collection created by someone else, without editing the source.
    assert bob.post(path, json={"action": "add", "record_id": b["id"]}).status_code == 200
    listing = alice.get(root).json()
    assert listing["collections"][0]["conversation_count"] == 2
    assert {
        row["author"] for row in listing["records"] if collection_id in row["collection_ids"]
    } == {"Alice", "Bob"}
    assert bob.get(f"{root}/{a['id']}").json()["record"]["can_edit"] is False
    assert bob.post(f"{root}/{a['id']}", json={"title": "Overwritten"}).status_code == 404
    restored = SharedContext(app.state.shared_context.path)
    assert restored.library_collections()[0]["conversation_count"] == 2
    assert restored.library_read(a["id"], [alice_id])["turns"] == a["turns"]
    assert collection_id in restored.library_read(a["id"], [alice_id])["collection_ids"]
    # Removing a collection entry does not delete or alter its transcript.
    assert alice.post(path, json={"action": "remove", "record_id": b["id"]}).status_code == 200
    assert bob.get(f"{root}/{b['id']}").json()["record"]["turns"] == b["turns"]
    alice.post(f"{root}/{a['id']}", json={"visibility": "private"})
    assert bob.get(f"{root}/{a['id']}").status_code == 404
    assert "sentinel" not in json.dumps(bob.get(root).json())
    assert bob.get(root).json()["collections"][0]["conversation_count"] == 0
    assert alice.get(f"{root}/{a['id']}").json()["record"]["collection_ids"] == []
    # Re-sharing must not silently re-add the chat to its former collections.
    alice.post(f"{root}/{a['id']}", json={"visibility": "team"})
    assert bob.get(root).json()["collections"][0]["conversation_count"] == 0
    assert alice.post(path, json={"action": "delete", "record_id": a["id"]}).status_code == 422


def test_ai_summary_uses_only_archive_and_falls_back(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    context = SharedContext()
    _, owner = context.join("Owner")
    _, other = context.join("Other")
    context.chat(other, "Another developer's private secret")
    context.chat(owner, "Compare two designs")
    context.model = "test-model"
    requests = []

    def summarize(messages, model):
        requests.append(messages)
        return json.dumps(
            {
                "summary": "Two alternatives remain; no decision was reached.",
                "title": "Design alternatives",
                "category": "Architecture",
            }
        )

    monkeypatch.setattr(context, "_llm", summarize)
    record = context.library_save({}, owner)
    assert record["title"] == "Design alternatives"
    assert record["summary"].endswith("no decision was reached.")
    assert record["summary_method"].startswith("AI-generated")
    assert "private secret" not in json.dumps(requests)
    assert record["visibility"] == "private"
    monkeypatch.setattr(context, "_llm", lambda *_: "invalid JSON")
    fallback = context.library_save({}, owner)
    assert fallback["summary_method"].startswith("Extractive")
    assert "Compare two designs" in fallback["summary"]


def test_private_archives_search_sharing_and_revocation(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    app = create_app(service)
    alice, bob, anonymous = (TestClient(app) for _ in range(3))
    root = "/shared-context/api/library"
    alice_id = alice.post("/shared-context/api/join", json={"name": "Alice"}).json()["user"]
    bob.post("/shared-context/api/join", json={"name": "Bob"})
    assert anonymous.get(root).status_code == 401
    alice.post("/shared-context/api/chat", json={"prompt": "Debug secret-orchid error"})
    saved = alice.post(root, json={"title": "Build issue", "project": "Compiler", "tags": ["bug"]})
    assert saved.status_code == 201
    record = saved.json()["record"]
    record_id = record["id"]
    assert record["visibility"] == "private"
    assert record["category"] == "Debugging"
    assert "secret-orchid" in record["summary"]
    assert alice.get(root, params={"query": "secret-orchid"}).json()["records"]
    assert bob.get(root).json()["records"] == []
    assert bob.get(root, params={"query": "secret-orchid"}).json()["records"] == []
    assert bob.get(f"{root}/{record_id}").status_code == 404
    assert bob.post(f"{root}/{record_id}", json={"visibility": "team"}).status_code == 404
    assert bob.post(root, json={"participant": alice_id}).status_code == 403
    assert "secret-orchid" not in json.dumps(bob.get("/shared-context/api/state").json())
    assert alice.post(f"{root}/{record_id}", json={"visibility": "team"}).status_code == 200
    assert "secret-orchid" in bob.get(f"{root}/{record_id}").text
    assert bob.get(root).json()["records"][0]["can_edit"] is False
    # Library sharing is explicit and does not inject archives into assistant context.
    assert "secret-orchid" not in json.dumps(
        app.state.shared_context._messages(
            bob.get("/shared-context/api/state").json()["user"], "hello"
        )
    )
    alice.post(f"{root}/{record_id}", json={"visibility": "private"})
    assert bob.get(f"{root}/{record_id}").status_code == 404
    assert bob.get(root).json()["records"] == []
    assert anonymous.get(f"{root}/{record_id}").status_code == 401


def test_import_validation_snapshot_persistence_and_metadata(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    app = create_app(service)
    client = TestClient(app)
    participant = client.post("/shared-context/api/join", json={"name": "Sam"}).json()["user"]
    root = "/shared-context/api/library"
    assert client.post(root, json={}).status_code == 422
    imported = client.post(
        root,
        json={
            "transcript": "User: compare approaches\nAssistant: caveat <script>bad</script>",
            "source": "Claude",
            "project": "Research",
        },
    )
    assert imported.status_code == 201
    record = imported.json()["record"]
    assert record["source"] == "Claude"
    assert record["turns"][0]["prompt"].endswith("<script>bad</script>")
    assert client.get(root, params={"query": "caveat"}).json()["records"]
    assert "turns" not in client.get(root).json()["records"][0]
    for body in (
        {"tags": "bad"},
        {"tags": [""]},
        {"title": "a" * 121},
        {"transcript": "a" * 100001},
    ):
        assert client.post(root, json=body).status_code == 422
    path = f"{root}/{record['id']}"
    assert client.post(path, json={"visibility": "public"}).status_code == 422
    assert client.post(path, json={"title": ""}).status_code == 422
    edited = client.post(
        path, json={"project": "New project", "category": "Decisions", "tags": ["choice", "choice"]}
    ).json()["record"]
    assert edited["tags"] == ["choice"]
    restored = SharedContext(app.state.shared_context.path)
    assert restored.library_read(record["id"], [participant])["project"] == "New project"
    # Saving later chat turns cannot mutate an earlier archive.
    client.post("/shared-context/api/chat", json={"prompt": "Original"})
    snapshot = client.post(root, json={}).json()["record"]
    client.post("/shared-context/api/chat", json={"prompt": "Later private detail"})
    assert len(client.get(f"{root}/{snapshot['id']}").json()["record"]["turns"]) == 1
