import copy
import re
from datetime import datetime
from uuid import uuid4

from .auth import IdentityRegistry, MemoryError
from .models import AccessRules, PerspectiveInput, StoreInput, User, utcnow
from .storage import JsonStorage


def new_id(prefix):
    return f"{prefix}_{uuid4().hex}"


class MemoryService:
    def __init__(self, storage: JsonStorage, identities: IdentityRegistry):
        self.storage = storage
        self.identities = identities

    def _rules(self, user: User, context: str, rules: AccessRules, creator: str):
        if creator not in rules.owner:
            raise MemoryError("The creator must remain an owner")
        for principal in rules.owner:
            if principal not in self.identities.users:
                raise MemoryError("Owners must be registered users")
        for principal in rules.editors + rules.viewers:
            if principal not in self.identities.users and (
                not principal.startswith("team:") or principal[5:] not in self.identities.teams
            ):
                raise MemoryError("ACL contains an unknown principal")
        if context == "private" and (rules.owner != [creator] or rules.editors or rules.viewers):
            raise MemoryError("Private events can only grant access to their creator")
        if context.startswith("team:") and context[5:] not in user.teams:
            raise MemoryError("You must belong to the event's team", 403)

    def _audit(self, state, user, action, events=(), denied_id=None):
        # The ACL decision is captured at access time, surviving later revocations.
        state["access_log"].append(
            {
                "id": new_id("acc"),
                "user_id": user.id,
                "action": action,
                "timestamp": utcnow().isoformat(),
                "returned_ids": [event["id"] for event in events],
                "unauthorized_ids": [
                    event["id"] for event in events if not self.identities.can(user, event)
                ],
                "denied_event_id": denied_id,
            }
        )

    def _touch(self, event, user):
        now = utcnow().isoformat()
        event["accessed_at"] = max(now, event["accessed_at"] or now)
        event["last_accessed"] = event["accessed_at"]
        event["accessed_by"] = sorted(set(event["accessed_by"]) | {user.id})

    def _perspective(self, user, value):
        return {
            "id": new_id("per"),
            "author": user.id,
            **value.model_dump(),
            "timestamp": utcnow().isoformat(),
        }

    def store(self, user: User, request: StoreInput):
        self.identities.bind(user, request.user_id)
        if user.role == "viewer":
            raise MemoryError("Viewers cannot create events", 403)
        rules = request.access_rules or AccessRules(owner=[user.id])
        self._rules(user, request.context_tag, rules, user.id)
        now = utcnow().isoformat()
        event = {
            "id": new_id("evt"),
            "timestamp": request.timestamp.isoformat() if request.timestamp else now,
            "created_at": now,
            "updated_at": now,
            "accessed_at": None,
            "archived_at": None,
            "created_by": user.id,
            "content": request.content,
            "context_tag": request.context_tag,
            "tags": request.tags,
            "access_rules": rules.model_dump(),
            "perspectives": [self._perspective(user, request.perspective)]
            if request.perspective
            else [],
            "resolved_perspective": None,
            "archived": False,
            "accessed_by": [],
            "last_accessed": None,
            "version": 1,
        }
        with self.storage.transaction() as state:
            state["events"][event["id"]] = event
            self._audit(state, user, "store", [event])
        return {"id": event["id"], "status": "stored", "version": 1}

    def retrieve(
        self,
        user: User,
        query: str = "",
        tag: str | None = None,
        context_tag: str | None = None,
        include_archived: bool = False,
        limit: int = 100,
        offset: int = 0,
    ):
        if not 1 <= limit <= 1000 or offset < 0:
            raise MemoryError("limit must be 1-1000 and offset must be nonnegative")
        terms = re.findall(r"\w+", query.casefold())
        with self.storage.transaction() as state:
            matches = []
            for event in state["events"].values():
                if not self.identities.can(user, event):
                    continue
                if event["archived"] and not include_archived:
                    continue
                if context_tag is not None and event["context_tag"] != context_tag:
                    continue
                if tag is not None and tag.strip().casefold() not in event["tags"]:
                    continue
                text = " ".join(
                    [
                        event["content"],
                        event["context_tag"],
                        *event["tags"],
                        *[p["interpretation"] for p in event["perspectives"]],
                    ]
                ).casefold()
                if all(term in text for term in terms):
                    matches.append(event)
            matches.sort(key=lambda event: (event["created_at"], event["id"]), reverse=True)
            results = matches[offset : offset + limit]
            for event in results:
                self._touch(event, user)
            self._audit(state, user, "retrieve", results)
            return copy.deepcopy(results)

    def _operate(self, user, event_id, action, callback, operation):
        error = None
        result = None
        with self.storage.transaction() as state:
            event = state["events"].get(event_id)
            if event is None or not self.identities.can(user, event):
                self._audit(state, user, operation, denied_id=event_id)
                error = MemoryError("Event not found", 404)
            elif not self.identities.can(user, event, action):
                self._audit(state, user, operation, denied_id=event_id)
                error = MemoryError("Insufficient event permissions", 403)
            else:
                result = callback(state, event)
                self._touch(event, user)
                self._audit(state, user, operation, [event])
                result = copy.deepcopy(result)
        if error:
            raise error
        return result

    def _version(self, event, expected_version):
        if event["archived"]:
            raise MemoryError("Archived events are read-only", 409)
        if expected_version is not None and event["version"] != expected_version:
            raise MemoryError("Version conflict; retrieve the event and retry", 409)

    def _updated(self, event):
        event["version"] += 1
        event["updated_at"] = max(utcnow().isoformat(), event["updated_at"])

    def add_perspective(self, user, event_id, perspective: PerspectiveInput, expected_version=None):
        def mutate(state, event):
            self._version(event, expected_version)
            variant = self._perspective(user, perspective)
            event["perspectives"].append(variant)
            # New evidence reopens a resolved conflict; prior arbitrations remain immutable.
            event["resolved_perspective"] = None
            self._updated(event)
            if len(event["perspectives"]) > 1:
                conflict = state["conflicts"].setdefault(
                    event_id,
                    {"event_id": event_id, "created_at": variant["timestamp"], "resolutions": []},
                )
                conflict.update(
                    perspectives=copy.deepcopy(event["perspectives"]),
                    resolution=None,
                    updated_at=event["updated_at"],
                )
            return {
                "event_id": event_id,
                "perspective_id": variant["id"],
                "version": event["version"],
            }

        return self._operate(user, event_id, "edit", mutate, "add_perspective")

    def conflicts(self, user, event_id):
        def read(state, event):
            return state["conflicts"].get(
                event_id,
                {
                    "event_id": event_id,
                    "perspectives": event["perspectives"],
                    "resolution": None,
                    "resolutions": [],
                },
            )

        return self._operate(user, event_id, "read", read, "conflicts")

    def resolve_conflict(self, user, event_id, perspective_id, reason, expected_version):
        def mutate(state, event):
            self._version(event, expected_version)
            if len(event["perspectives"]) < 2:
                raise MemoryError("At least two perspectives are required to resolve a conflict")
            winner = next((p for p in event["perspectives"] if p["id"] == perspective_id), None)
            if winner is None:
                raise MemoryError("Perspective does not belong to this event")
            resolution = {
                "winner": perspective_id,
                "winner_author": winner["author"],
                "arbitrated_by": user.id,
                "reason": reason,
                "resolved_at": utcnow().isoformat(),
                "event_version": event["version"],
            }
            conflict = state["conflicts"][event_id]
            conflict["resolution"] = resolution
            conflict["resolutions"].append(copy.deepcopy(resolution))
            event["resolved_perspective"] = perspective_id
            self._updated(event)
            conflict["updated_at"] = event["updated_at"]
            return {"event_id": event_id, "resolution": resolution, "version": event["version"]}

        return self._operate(user, event_id, "owner", mutate, "resolve_conflict")

    def archive(self, user, event_id, expected_version):
        def mutate(state, event):
            self._version(event, expected_version)
            event["archived"] = True
            event["archived_at"] = utcnow().isoformat()
            self._updated(event)
            return {"event_id": event_id, "archived": True, "version": event["version"]}

        return self._operate(user, event_id, "owner", mutate, "archive")

    def update_access(self, user, event_id, access_rules, expected_version):
        def mutate(state, event):
            self._version(event, expected_version)
            self._rules(user, event["context_tag"], access_rules, event["created_by"])
            event["access_rules"] = access_rules.model_dump()
            self._updated(event)
            return {"event_id": event_id, "version": event["version"]}

        return self._operate(user, event_id, "owner", mutate, "update_access")

    def stats(self, user):
        with self.storage.transaction() as state:
            events = [e for e in state["events"].values() if self.identities.can(user, e)]
            logs = [
                a
                for a in state["access_log"]
                if a["user_id"] == user.id and a["action"] == "retrieve"
            ]
            samples = []
            for entry in logs:
                for event_id in entry["returned_ids"]:
                    event = state["events"].get(event_id)
                    if event and self.identities.can(user, event):
                        samples.append(
                            max(
                                0,
                                (
                                    datetime.fromisoformat(entry["timestamp"])
                                    - datetime.fromisoformat(event["timestamp"])
                                ).total_seconds()
                                / 3600,
                            )
                        )
            exposures = sum(len(a["returned_ids"]) for a in logs)
            leaks = sum(len(a["unauthorized_ids"]) for a in logs)
            conflicts = sum(len(e["perspectives"]) > 1 for e in events)
            return {
                "recall_accuracy": None,
                "recall_note": "Run memora evaluate with labeled fixtures to measure recall",
                "privacy_leakage_pct": 100 * leaks / exposures if exposures else None,
                "privacy_observations": exposures,
                "avg_event_freshness_hours": sum(samples) / len(samples) if samples else None,
                "conflict_rate": conflicts / len(events) if events else 0.0,
                "unresolved_conflicts": sum(
                    len(e["perspectives"]) > 1 and e["resolved_perspective"] is None for e in events
                ),
                "total_events": len(events),
                "accessible_events": len(events),
                "scope": "authenticated_user; counts include archived events",
            }
