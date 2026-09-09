import copy
import hashlib
import json
import re
from datetime import datetime
from uuid import uuid4

from .auth import IdentityRegistry, MemoryError
from .models import AccessRules, PerspectiveInput, StoreInput, User, utcnow
from .search import SemanticSearch
from .storage import JsonStorage


def new_id(prefix):
    return f"{prefix}_{uuid4().hex}"


class MemoryService:
    def __init__(self, storage: JsonStorage, identities: IdentityRegistry):
        self.storage = storage
        self.identities = identities
        self.search = SemanticSearch(storage.directory / "models")

    def _parse_time(self, value):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                raise ValueError()
            return parsed
        except (ValueError, AttributeError) as exc:
            raise MemoryError("Time must be an ISO timestamp with timezone") from exc

    def _snapshot(self, event):
        return copy.deepcopy({key: value for key, value in event.items() if key != "_history"})

    def _at_time(self, event, moment):
        versions = [*event.get("_history", []), event]
        eligible = [value for value in versions if self._parse_time(value["updated_at"]) <= moment]
        return max(eligible, key=lambda value: value["version"]) if eligible else None

    def _check_sources(self, user, sources):
        from .models import SourceReference

        with self.storage.transaction() as state:
            for value in sources:
                source = (
                    value
                    if isinstance(value, SourceReference)
                    else SourceReference.model_validate(value)
                )
                if source.kind == "memory":
                    event = state["events"].get(source.reference)
                    if event is None or not self.identities.can(user, event):
                        raise MemoryError("Referenced memory not found", 404)

    def _filter_references(self, state, user, value):
        if isinstance(value, list):
            result = []
            for item in value:
                if isinstance(item, dict) and item.get("kind") == "memory":
                    linked = state["events"].get(item.get("reference"))
                    if not linked or not self.identities.can(user, linked):
                        continue
                result.append(self._filter_references(state, user, item))
            return result
        if isinstance(value, dict):
            return {key: self._filter_references(state, user, item) for key, item in value.items()}
        return value

    def _visible(self, state, user, event):
        result = copy.deepcopy(
            {key: value for key, value in event.items() if not key.startswith("_")}
        )
        successor = result.get("superseded_by")
        if successor and (
            successor not in state["events"]
            or not self.identities.can(user, state["events"][successor])
        ):
            result["superseded_by"] = None
            result["superseded"] = True
        return self._filter_references(state, user, result)

    def add_sources(self, user, event_id, sources, expected_version):
        self._check_sources(user, sources)

        def mutate(state, event):
            self._version(event, expected_version)
            current = event.setdefault("sources", [])
            for source in sources:
                value = source.model_dump() if hasattr(source, "model_dump") else source
                if value not in current:
                    current.append(value)
            self._updated(event)
            return {
                "event_id": event_id,
                "version": event["version"],
                "sources": self._visible(state, user, event)["sources"],
            }

        return self._operate(user, event_id, "edit", mutate, "add_sources")

    def history(self, user, event_id):
        def read(state, event):
            return {
                "event_id": event_id,
                "versions": [
                    self._visible(state, user, version)
                    for version in [*event.get("_history", []), event]
                ],
            }

        return self._operate(user, event_id, "read", read, "history")

    def lifecycle(self, user, event_id, expected_version, expires_at=None, superseded_by=None):
        def mutate(state, event):
            self._version(event, expected_version)
            if superseded_by:
                successor = state["events"].get(superseded_by)
                if not successor or not self.identities.can(user, successor):
                    raise MemoryError("Replacement memory not found", 404)
                visited = {event_id}
                node = successor
                while node:
                    if node["id"] in visited:
                        raise MemoryError("Supersession would create a cycle", 409)
                    visited.add(node["id"])
                    node = state["events"].get(node.get("superseded_by"))
            parsed = self._parse_time(expires_at) if expires_at else None
            event["expires_at"] = parsed.isoformat() if parsed else None
            event["superseded_by"] = superseded_by
            self._updated(event)
            return {
                "event_id": event_id,
                "version": event["version"],
                "expires_at": event["expires_at"],
                "superseded_by": superseded_by,
            }

        return self._operate(user, event_id, "owner", mutate, "lifecycle")

    def record_tool(self, user, tool, arguments, result, duration_ms, transport):
        def redact(value):
            if isinstance(value, dict):
                return {
                    key: (
                        "[redacted]"
                        if any(
                            word in key.lower()
                            for word in ("token", "password", "authorization", "secret")
                        )
                        else redact(item)
                    )
                    for key, item in value.items()
                }
            if isinstance(value, list):
                return [redact(item) for item in value]
            return value

        arguments = redact(arguments)
        result = redact(result)
        references = sorted(set(re.findall(r"evt_[a-zA-Z0-9]+", json.dumps([arguments, result]))))
        with self.storage.transaction() as state:
            self._audit(state, user, "tool_call")
            state["access_log"][-1].update(
                tool=tool,
                arguments=arguments,
                result=result,
                duration_ms=round(duration_ms, 2),
                transport=transport,
                event_ids=references,
                status="error" if result.get("isError") else "success",
            )

    def activity(self, user, after=None, limit=100, agent_id=None, tool=None):
        user = self.identities.current(user)
        if not 1 <= limit <= 200:
            raise MemoryError("Activity limit must be 1-200")
        with self.storage.transaction() as state:
            entries = [entry for entry in state["access_log"] if entry["action"] == "tool_call"]
            if after:
                index = next((i for i, entry in enumerate(entries) if entry["id"] == after), None)
                if index is not None:
                    entries = entries[index + 1 :]
            visible = []
            for entry in entries:
                if agent_id and entry["user_id"] != agent_id or tool and entry["tool"] != tool:
                    continue
                refs = entry.get("event_ids", [])
                allowed = bool(refs) and all(
                    ref in state["events"] and self.identities.can(user, state["events"][ref])
                    for ref in refs
                )
                own = entry["user_id"] == user.id
                if not own and (not allowed or entry["status"] == "error"):
                    continue
                clean = copy.deepcopy(entry)
                if not own:
                    clean["arguments"] = {"note": "Another agent's input is private"}
                if refs and not allowed:
                    clean["arguments"] = {}
                    clean["result"] = {
                        "redacted": True,
                        "reason": "Current permissions do not allow this result",
                    }
                    clean["event_ids"] = []
                clean.pop("unauthorized_ids", None)
                clean.pop("denied_event_id", None)
                visible.append(clean)
            return {
                "items": list(reversed(visible[-limit:])),
                "cursor": entries[-1]["id"] if entries else after,
            }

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
        user = self.identities.current(user)
        self.identities.bind(user, request.user_id)
        if user.role == "viewer":
            raise MemoryError("Viewers cannot create events", 403)
        rules = request.access_rules or AccessRules(owner=[user.id])
        self._rules(user, request.context_tag, rules, user.id)
        self._check_sources(user, request.sources)
        if request.perspective:
            self._check_sources(user, request.perspective.evidence)
        fingerprint = hashlib.sha256(
            request.model_dump_json(exclude={"idempotency_key", "user_id"}).encode()
        ).hexdigest()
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
            "sources": [source.model_dump() for source in request.sources],
            "expires_at": request.expires_at.isoformat() if request.expires_at else None,
            "superseded_by": None,
            "_idempotency_key": request.idempotency_key,
            "_request_fingerprint": fingerprint,
            "_history": [],
        }
        with self.storage.transaction() as state:
            if request.idempotency_key:
                existing = next(
                    (
                        e
                        for e in state["events"].values()
                        if e["created_by"] == user.id
                        and e.get("_idempotency_key") == request.idempotency_key
                    ),
                    None,
                )
                if existing:
                    if existing.get("_request_fingerprint") != fingerprint:
                        raise MemoryError("Idempotency key was used with a different request", 409)
                    return {
                        "id": existing["id"],
                        "status": "stored",
                        "version": existing["version"],
                        "replayed": True,
                    }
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
        mode: str = "lexical",
        as_of: str | None = None,
        include_inactive: bool = False,
        conflicts_only: bool = False,
    ):
        if not 1 <= limit <= 1000 or offset < 0:
            raise MemoryError("limit must be 1-1000 and offset must be nonnegative")
        user = self.identities.current(user)
        if mode not in ("lexical", "semantic", "hybrid"):
            raise MemoryError("Search mode must be lexical, semantic, or hybrid")
        moment = self._parse_time(as_of) if as_of else utcnow()
        terms = re.findall(r"\w+", query.casefold())
        with self.storage.transaction() as state:
            matches = []
            for current_event in state["events"].values():
                if not self.identities.can(user, current_event):
                    continue
                event = self._at_time(current_event, moment) if as_of else current_event
                if event is None:
                    continue
                if not include_inactive and (
                    event.get("superseded_by")
                    or (event.get("expires_at") and self._parse_time(event["expires_at"]) <= moment)
                ):
                    continue
                if conflicts_only and len(event["perspectives"]) < 2:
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
                if mode != "lexical" or all(term in text for term in terms):
                    matches.append(event)
            matches.sort(key=lambda event: (event["created_at"], event["id"]), reverse=True)
            scores = {}
            if mode != "lexical" and query.strip():
                texts = [
                    " ".join(
                        [
                            event["content"],
                            *event["tags"],
                            *[p["interpretation"] for p in event["perspectives"]],
                        ]
                    )
                    for event in matches
                ]
                semantic = self.search.scores(query, texts)
                for event, value, text in zip(matches, semantic, texts, strict=True):
                    lexical = sum(term in text.casefold() for term in terms) / max(1, len(terms))
                    scores[event["id"]] = (
                        value if mode == "semantic" else 0.8 * value + 0.2 * lexical
                    )
                matches.sort(key=lambda event: scores[event["id"]], reverse=True)
                matches = [event for event in matches if scores[event["id"]] >= 0.35]
            results = matches[offset : offset + limit]
            for event in results:
                self._touch(state["events"][event["id"]], user)
            self._audit(state, user, "retrieve", results)
            clean = [self._visible(state, user, event) for event in results]
            for event in clean:
                if event["id"] in scores:
                    event["relevance_score"] = round(scores[event["id"]], 4)
            return clean

    def _operate(self, user, event_id, action, callback, operation):
        user = self.identities.current(user)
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
                if action != "read":
                    event.setdefault("_history", []).append(self._snapshot(event))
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
        self._check_sources(user, perspective.evidence)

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
            result = copy.deepcopy(
                state["conflicts"].get(
                    event_id,
                    {
                        "event_id": event_id,
                        "perspectives": event["perspectives"],
                        "resolution": None,
                        "resolutions": [],
                    },
                )
            )
            return self._filter_references(state, user, result)

        return self._operate(user, event_id, "read", read, "conflicts")

    def resolve_conflict(
        self, user, event_id, perspective_id, reason, expected_version, evidence=None
    ):
        self._check_sources(user, evidence or [])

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
                "evidence": [
                    source.model_dump() if hasattr(source, "model_dump") else source
                    for source in (evidence or [])
                ],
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
