"""Permission-aware overview, bookmarks, revisions, and recoverable deletion."""

import copy
import secrets
import time

from .conversation_library import text_field


class LibraryFeatures:
    @staticmethod
    def _record_visible(record, owned):
        return bool(
            record
            and not record.get("deleted_at")
            and (record["owner"] in owned or record["visibility"] == "team")
        )

    @staticmethod
    def _public_record(record):
        result = {
            key: copy.deepcopy(value)
            for key, value in record.items()
            if key not in ("history", "note_trash", "deleted_at", "deleted_by")
        }
        result["notes"] = [
            {key: copy.deepcopy(value) for key, value in note.items() if key != "history"}
            for note in record.get("notes", [])
        ]
        return result

    @staticmethod
    def _revision(item, actor, fields):
        history = item.setdefault("history", [])
        history.append(
            {
                "id": secrets.token_hex(12),
                "ts": time.time(),
                "author": actor,
                "fields": {key: copy.deepcopy(item[key]) for key in fields if key in item},
            }
        )

    def _record_revision(self, record, actor):
        self._revision(
            record,
            actor,
            ("title", "project", "category", "tags", "content", "summary", "summary_method"),
        )

    def library_history(self, record_id, owned, note_id=""):
        with self.lock:
            record = self.state["library"].get(record_id)
            if not self._record_visible(record, owned):
                return None
            target = record
            if note_id:
                target = next(
                    (note for note in record.get("notes", []) if note["id"] == note_id), None
                )
            if target is None or target["owner"] not in owned:
                return None
            return copy.deepcopy(list(reversed(target.get("history", []))))

    def library_history_restore(self, record_id, body, participant, owned):
        revision_id = text_field(body, "revision_id", 80)
        note_id = text_field(body, "note_id", 80)
        with self.lock:
            record = self.state["library"].get(record_id)
            if not self._record_visible(record, owned):
                return False
            target = (
                record
                if not note_id
                else next((note for note in record.get("notes", []) if note["id"] == note_id), None)
            )
            if target is None or target["owner"] not in owned:
                return False
            version = next(
                (version for version in target.get("history", []) if version["id"] == revision_id),
                None,
            )
            if version is None:
                return False
            # Revisions never restore sharing, ownership, folder access, or source turns.
            target.update(copy.deepcopy(version["fields"]))
            target["updated_at"] = record["updated_at"] = time.time()
            author = self.state["participants"][participant]["name"]
            if note_id:
                self._revision(target, author, ("content",))
            else:
                self._record_revision(record, author)
            self.state["revision"] += 1
            self._save_locked()
            return True

    def library_bookmarks(self, owned):
        with self.lock:
            return [
                copy.deepcopy(bookmark)
                for bookmark in self.state.get("bookmarks", [])
                if bookmark["owner"] in owned
                and self._record_visible(self.state["library"].get(bookmark["record_id"]), owned)
            ]

    def library_bookmark(self, record_id, body, participant, owned):
        index = body.get("turn_index")
        if isinstance(index, bool) or not isinstance(index, int) or index < 0:
            raise ValueError("Choose a valid exchange number")
        label = text_field(body, "label", 120)
        with self.lock:
            record = self.state["library"].get(record_id)
            if not self._record_visible(record, owned) or index >= len(record["turns"]):
                return False
            bookmarks = self.state.setdefault("bookmarks", [])
            existing = next(
                (
                    item
                    for item in bookmarks
                    if item["owner"] in owned
                    and item["record_id"] == record_id
                    and item["turn_index"] == index
                ),
                None,
            )
            if existing:
                bookmarks.remove(existing)
            else:
                bookmarks.append(
                    {
                        "id": secrets.token_hex(12),
                        "record_id": record_id,
                        "owner": participant,
                        "turn_index": index,
                        "label": label or f"{record['title']} · Exchange {index + 1}",
                        "ts": time.time(),
                    }
                )
            self.state["revision"] += 1
            self._save_locked()
            return True

    def _folder_descendants(self, folder_id):
        result, frontier = {folder_id}, [folder_id]
        while frontier:
            current = frontier.pop()
            for key, folder in self.state["collections"].items():
                if folder.get("parent_id") == current and key not in result:
                    result.add(key)
                    frontier.append(key)
        return result

    def library_overview(self, folder_id, owned):
        with self.lock:
            folder = self.state["collections"].get(folder_id)
            if folder is None or not self._folder_visible(folder, owned):
                return None
            folder_ids = self._folder_descendants(folder_id)
            record_ids = {
                record_id
                for key in folder_ids
                if self._folder_visible(self.state["collections"][key], owned)
                for record_id in self.state["collections"][key]["record_ids"]
            }
            records = [
                self.state["library"][key]
                for key in record_ids
                if self._record_visible(self.state["library"].get(key), owned)
            ]
            records.sort(key=lambda record: record["updated_at"], reverse=True)

            def source(record):
                return {
                    "id": record["id"],
                    "title": record["title"],
                    "author": record["author"],
                    "kind": record.get("kind", "chat"),
                    "updated_at": record["updated_at"],
                }

            return {
                "folder_id": folder_id,
                "name": folder["name"],
                "item_count": len(records),
                "chat_count": sum(record.get("kind") != "note" for record in records),
                "note_count": sum(record.get("kind") == "note" for record in records),
                "contributors": sorted({record["author"] for record in records}),
                "recent": [source(record) for record in records[:8]],
                "pinned": [
                    source(record) for record in records if record["id"] in folder.get("pinned", [])
                ],
                "editorial": copy.deepcopy(folder.get("overview", {})),
            }

    def library_overview_edit(self, folder_id, body, participant, owned):
        with self.lock:
            folder = self.state["collections"].get(folder_id)
            if folder is None or not self._folder_visible(folder, owned):
                return False
            if body.get("action") == "pin":
                record_id = text_field(body, "record_id", 80)
                valid = any(
                    record_id in self.state["collections"][key]["record_ids"]
                    for key in self._folder_descendants(folder_id)
                    if self._folder_visible(self.state["collections"][key], owned)
                )
                if not valid or not self._record_visible(
                    self.state["library"].get(record_id), owned
                ):
                    return False
                pinned = folder.setdefault("pinned", [])
                if record_id in pinned:
                    pinned.remove(record_id)
                else:
                    pinned.append(record_id)
            else:
                folder["overview"] = {
                    field: text_field(body, field, 8000)
                    for field in ("description", "decisions", "questions")
                }
                folder["overview"].update(
                    author=self.state["participants"][participant]["name"], ts=time.time()
                )
            self.state["revision"] += 1
            self._save_locked()
            return True

    def library_trash(self, owned):
        with self.lock:
            entries = []
            for record in self.state["library"].values():
                if record.get("deleted_at") and record["owner"] in owned:
                    entries.append(
                        {
                            "type": "record",
                            "id": record["id"],
                            "title": record["title"],
                            "deleted_at": record["deleted_at"],
                        }
                    )
                if self._record_visible(record, owned):
                    entries.extend(
                        {
                            "type": "note",
                            "id": note["id"],
                            "record_id": record["id"],
                            "title": f"Note on {record['title']}: {note['content'][:80]}",
                            "deleted_at": note["deleted_at"],
                        }
                        for note in record.get("note_trash", [])
                        if note["owner"] in owned
                    )
            entries.extend(
                {
                    "type": "folder",
                    "id": key,
                    "title": folder["name"],
                    "deleted_at": folder["deleted_at"],
                }
                for key, folder in self.state["collections"].items()
                if folder.get("deleted_at")
                and folder.get("deleted_by") in owned
                and folder.get("trash_root", key) == key
            )
            return sorted(entries, key=lambda item: item["deleted_at"], reverse=True)

    def library_trash_change(self, body, participant, owned):
        kind = body.get("type", "record")
        item_id = text_field(body, "id", 80)
        action = body.get("action")
        if action not in ("trash", "restore") or kind not in ("record", "folder", "note"):
            raise ValueError("Choose a valid trash or restore action")
        with self.lock:
            if kind == "record":
                record = self.state["library"].get(item_id)
                if record is None or record["owner"] not in owned:
                    return False
                if action == "trash":
                    record.setdefault("deleted_at", time.time())
                else:
                    if not record.get("deleted_at"):
                        return False
                    record.pop("deleted_at", None)
                    record["visibility"] = "private"
                    record["updated_at"] = time.time()
                    for folder in self.state["collections"].values():
                        if item_id in folder["record_ids"] and (
                            folder.get("visibility", "team") == "team"
                            or folder.get("owner") not in owned
                        ):
                            folder["record_ids"].remove(item_id)
            elif kind == "folder":
                folder = self.state["collections"].get(item_id)
                if folder is None or (
                    folder.get("owner") not in owned
                    and not (
                        not folder.get("owner")
                        and (
                            self._folder_visible(folder, owned) or folder.get("deleted_by") in owned
                        )
                    )
                ):
                    return False
                if action == "trash":
                    if folder.get("deleted_at"):
                        return False
                    for key in self._folder_descendants(item_id):
                        child = self.state["collections"][key]
                        if not child.get("deleted_at"):
                            child.update(
                                deleted_at=time.time(), deleted_by=participant, trash_root=item_id
                            )
                else:
                    if (
                        not folder.get("deleted_at")
                        or folder.get("deleted_by") not in owned
                        or folder.get("trash_root", item_id) != item_id
                    ):
                        return False
                    parent = self.state["collections"].get(folder.get("parent_id"))
                    if parent is None or parent.get("deleted_at"):
                        folder["parent_id"] = ""
                    names = {
                        item["name"].casefold()
                        for key, item in self.state["collections"].items()
                        if key != item_id
                        and not item.get("deleted_at")
                        and item.get("parent_id", "") == folder.get("parent_id", "")
                        and item.get("visibility", "team") == folder.get("visibility", "team")
                        and self._folder_visible(item, owned)
                    }
                    original, number = folder["name"], 2
                    while folder["name"].casefold() in names:
                        folder["name"] = f"{original[:60]} (restored {number})"
                        number += 1
                    for child in self.state["collections"].values():
                        if child.get("trash_root") == item_id:
                            for field in ("deleted_at", "deleted_by", "trash_root"):
                                child.pop(field, None)
            else:
                record_id = text_field(body, "record_id", 80)
                record = self.state["library"].get(record_id)
                if action != "restore" or not self._record_visible(record, owned):
                    return False
                note = next(
                    (
                        note
                        for note in record.get("note_trash", [])
                        if note["id"] == item_id and note["owner"] in owned
                    ),
                    None,
                )
                if note is None:
                    return False
                record["note_trash"].remove(note)
                note.pop("deleted_at", None)
                record.setdefault("notes", []).append(note)
                record["updated_at"] = note["updated_at"] = time.time()
                self._revision(note, self.state["participants"][participant]["name"], ("content",))
            self.state["revision"] += 1
            self._save_locked()
            return True
