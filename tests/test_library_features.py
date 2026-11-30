import json

import pytest
from fastapi.testclient import TestClient

from memora.api import create_app
from memora.shared_context import SharedContext

ROOT = "/shared-context/api/library"


@pytest.fixture
def team(service, monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "")
    app = create_app(service)
    alice, bob, anonymous = (TestClient(app) for _ in range(3))
    aid = alice.post("/shared-context/api/join", json={"name": "Alice"}).json()["user"]
    bob.post("/shared-context/api/join", json={"name": "Bob"})
    return app, alice, bob, anonymous, aid


def save(client, **values):
    response = client.post(ROOT, json={"transcript": "Original evidence", **values})
    assert response.status_code == 201
    return response.json()["record"]


def folder(client, name, **values):
    response = client.post(ROOT + "/collections", json={"name": name, **values})
    assert response.status_code == 201
    return response.json()["collection_id"]


def test_bookmarks_are_personal_persistent_and_access_filtered(team):
    app, a, b, anon, aid = team
    item = save(a)
    path = f"{ROOT}/{item['id']}"
    route = path + "/bookmarks"
    assert anon.post(route, json={"turn_index": 0}).status_code == 401
    assert b.post(route, json={"turn_index": 0}).status_code == 404
    for index in (-1, True, "0"):
        assert a.post(route, json={"turn_index": index}).status_code == 422
    assert a.post(route, json={"turn_index": 99}).status_code == 404
    a.post(route, json={"turn_index": 0, "label": "Personal marker"})
    a.post(path, json={"visibility": "team"})
    assert b.get(ROOT).json()["bookmarks"] == []
    assert "Personal marker" not in json.dumps(b.get(path).json())
    b.post(route, json={"turn_index": 0})
    assert b.get(ROOT).json()["bookmarks"]
    restored = SharedContext(app.state.shared_context.path)
    assert restored.library_bookmarks([aid])[0]["label"] == "Personal marker"
    a.post(path, json={"visibility": "private"})
    assert b.get(ROOT).json()["bookmarks"] == []
    a.post(route, json={"turn_index": 0})
    assert a.get(ROOT).json()["bookmarks"] == []


def test_history_is_author_only_and_restore_keeps_current_permissions(team):
    _, a, b, _, _ = team
    item = save(a, kind="note", title="Draft", content="Private historical sentinel")
    path = f"{ROOT}/{item['id']}"
    a.post(path, json={"content": "Public final", "visibility": "team"})
    versions = a.get(path + "/history").json()["versions"]
    assert len(versions) == 2
    assert b.get(path + "/history").status_code == 404
    assert "Private historical sentinel" not in json.dumps(b.get(ROOT).json())
    assert "history" not in b.get(path).json()["record"]
    body = {"revision_id": versions[-1]["id"]}
    assert b.post(path + "/history", json=body).status_code == 404
    a.post(path, json={"visibility": "private"})
    assert a.post(path + "/history", json=body).status_code == 200
    result = a.get(path).json()["record"]
    assert result["content"] == "Private historical sentinel"
    assert result["visibility"] == "private"
    assert len(a.get(path + "/history").json()["versions"]) == 3


def test_comment_versions_and_trash_are_author_only(team):
    _, a, b, _, _ = team
    item = save(a)
    path = f"{ROOT}/{item['id']}"
    a.post(path, json={"visibility": "team"})
    b.post(path + "/notes", json={"content": "Old comment"})
    nid = b.get(path).json()["record"]["notes"][0]["id"]
    b.post(path + "/notes", json={"action": "edit", "note_id": nid, "content": "New comment"})
    versions = b.get(path + "/history", params={"note_id": nid}).json()["versions"]
    assert len(versions) == 2
    assert a.get(path + "/history", params={"note_id": nid}).status_code == 404
    assert "Old comment" not in json.dumps(a.get(path).json())
    b.post(path + "/history", json={"note_id": nid, "revision_id": versions[-1]["id"]})
    b.post(path + "/notes", json={"action": "delete", "note_id": nid})
    assert a.get(ROOT + "/trash").json()["entries"] == []
    entry = b.get(ROOT + "/trash").json()["entries"][0]
    assert a.post(ROOT + "/trash", json=entry | {"action": "restore"}).status_code == 404
    assert b.post(ROOT + "/trash", json=entry | {"action": "restore"}).status_code == 200
    assert b.get(path).json()["record"]["notes"][0]["content"] == "Old comment"


def test_overview_deduplicates_descendants_and_filters_revoked_sources(team):
    _, a, b, _, _ = team
    parent = folder(a, "Project")
    child = folder(a, "Research", parent_id=parent)
    private = folder(a, "Secret", visibility="private")
    chat, note = save(a, title="Evidence"), save(a, kind="note", content="Plan")
    for item in (chat, note):
        a.post(f"{ROOT}/{item['id']}", json={"visibility": "team"})
        a.post(f"{ROOT}/collections/{child}", json={"action": "add", "record_id": item["id"]})
    a.post(f"{ROOT}/collections/{parent}", json={"action": "add", "record_id": chat["id"]})
    route = f"{ROOT}/collections/{parent}/overview"
    assert b.get(f"{ROOT}/collections/{private}/overview").status_code == 404
    overview = b.get(route).json()["overview"]
    assert (overview["item_count"], overview["chat_count"], overview["note_count"]) == (2, 1, 1)
    b.post(route, json={"action": "pin", "record_id": chat["id"]})
    assert b.get(route).json()["overview"]["pinned"][0]["id"] == chat["id"]
    b.post(route, json={"decisions": "Compare alternatives", "questions": "Which scales?"})
    assert a.get(route).json()["overview"]["editorial"]["author"] == "Bob"
    a.post(f"{ROOT}/{chat['id']}", json={"visibility": "private"})
    result = b.get(route).json()["overview"]
    assert result["item_count"] == 1 and result["pinned"] == []
    assert "Evidence" not in json.dumps(result)


def test_trash_hides_records_and_restores_them_privately(team):
    app, a, b, _, aid = team
    fid = folder(a, "Shared")
    item = save(a, title="Deleted sentinel")
    path = f"{ROOT}/{item['id']}"
    a.post(path, json={"visibility": "team"})
    a.post(f"{ROOT}/collections/{fid}", json={"action": "add", "record_id": item["id"]})
    body = {"type": "record", "id": item["id"], "action": "trash"}
    assert b.post(ROOT + "/trash", json=body).status_code == 404
    assert a.post(ROOT + "/trash", json=body).status_code == 200
    for client in (a, b):
        assert client.get(path).status_code == 404
        assert client.get(path + "/history").status_code == 404
        assert client.post(path + "/bookmarks", json={"turn_index": 0}).status_code == 404
        assert "Deleted sentinel" not in json.dumps(client.get(ROOT).json())
    assert b.get(ROOT + "/trash").json()["entries"] == []
    assert SharedContext(app.state.shared_context.path).library_trash([aid])[0]["id"] == item["id"]
    assert a.post(ROOT + "/trash", json=body | {"action": "restore"}).status_code == 200
    restored = a.get(path).json()["record"]
    assert restored["visibility"] == "private" and restored["collection_ids"] == []
    assert b.get(path).status_code == 404


def test_folder_trash_preserves_sources_and_restores_nested_and_legacy_folders(team):
    app, a, b, _, _ = team
    parent = folder(a, "Project")
    child = folder(a, "Research", parent_id=parent)
    item = save(a)
    a.post(f"{ROOT}/{item['id']}", json={"visibility": "team"})
    a.post(f"{ROOT}/collections/{child}", json={"action": "add", "record_id": item["id"]})
    body = {"type": "folder", "id": parent, "action": "trash"}
    assert b.post(ROOT + "/trash", json=body).status_code == 404
    assert a.post(ROOT + "/trash", json=body).status_code == 200
    assert b.get(ROOT).json()["collections"] == []
    assert b.get(f"{ROOT}/{item['id']}").status_code == 200
    assert b.get(f"{ROOT}/collections/{parent}/overview").status_code == 404
    assert a.post(ROOT + "/trash", json=body | {"action": "restore"}).status_code == 200
    assert len(a.get(ROOT).json()["collections"]) == 2
    app.state.shared_context.state["collections"][parent].pop("owner")
    assert a.post(ROOT + "/trash", json=body).status_code == 200
    assert a.post(ROOT + "/trash", json=body | {"action": "restore"}).status_code == 200
