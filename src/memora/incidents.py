"""A local incident workspace with attributed, append-only investigation updates."""

import json
import os
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated, Literal
from urllib.parse import urlsplit
from uuid import uuid4

from filelock import FileLock, Timeout
from pydantic import AnyHttpUrl, Field, TypeAdapter, field_validator, model_validator

from .auth import MemoryError
from .models import StrictModel, utcnow
from .storage import StorageError

Severity = Literal["SEV1", "SEV2", "SEV3", "SEV4"]
Status = Literal["investigating", "identified", "monitoring", "resolved"]
Name = Annotated[str, Field(min_length=1, max_length=80)]
UpdateId = Annotated[str, Field(min_length=1, max_length=80)]
_http_url = TypeAdapter(AnyHttpUrl)


class IncidentCreate(StrictModel):
    title: str = Field(min_length=1, max_length=160)
    summary: str = Field(min_length=1, max_length=4000)
    affected_service: str = Field(min_length=1, max_length=120)
    severity: Severity = "SEV3"
    owner: Name | None = None


class IncidentUpdate(StrictModel):
    kind: Literal["update", "hypothesis", "evidence", "action", "summary"] = "update"
    content: str = Field(min_length=1, max_length=6000)
    source_url: str | None = Field(default=None, max_length=2048)
    source_update_ids: list[UpdateId] = Field(default_factory=list, max_length=200)

    @field_validator("source_url")
    @classmethod
    def safe_source_url(cls, value):
        if value is None:
            return None
        # Validate the original spelling too: URL parsers can silently discard controls.
        if any(
            character.isspace() or ord(character) < 32 or ord(character) == 127
            for character in value
        ):
            raise ValueError("Source URL must not contain whitespace or control characters")
        parsed = urlsplit(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("Source URL must use HTTP or HTTPS")
        if parsed.username is not None or parsed.password is not None or "\\" in value:
            raise ValueError("Source URL must not contain credentials or backslashes")
        _http_url.validate_python(value)
        return value

    @field_validator("source_update_ids")
    @classmethod
    def unique_sources(cls, value):
        if len(value) != len(set(value)):
            raise ValueError("Source update IDs must be unique")
        return value


class IncidentChange(StrictModel):
    expected_version: int = Field(ge=1, strict=True)
    status: Status | None = None
    owner: Name | None = None
    severity: Severity | None = None
    root_cause: str | None = Field(default=None, max_length=4000)
    resolution: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def meaningful_change(self):
        if not self.model_fields_set - {"expected_version"}:
            raise ValueError("Provide at least one incident field to change")
        for key in ("status", "severity"):
            if key in self.model_fields_set and getattr(self, key) is None:
                raise ValueError(f"{key} must not be null")
        return self


class HypothesisReview(StrictModel):
    expected_version: int = Field(ge=1, strict=True)
    verdict: Literal["supported", "ruled_out"]
    rationale: str = Field(min_length=1, max_length=4000)


AttemptOutcome = Literal["not_tested", "worked", "failed", "temporary"]


class FixAttemptInput(StrictModel):
    action: str = Field(min_length=1, max_length=2000)
    outcome: AttemptOutcome = "not_tested"
    result: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def tested_result(self):
        if self.outcome != "not_tested" and not self.result:
            raise ValueError("Record what happened when an action was tested")
        return self


class FixAttemptChange(StrictModel):
    expected_version: int = Field(ge=1, strict=True)
    outcome: AttemptOutcome
    result: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def tested_result(self):
        if self.outcome != "not_tested" and not self.result:
            raise ValueError("Record what happened when an action was tested")
        return self


class IncidentChatInput(StrictModel):
    prompt: str = Field(min_length=1, max_length=4000)
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=80)
    purpose: Literal["conversation", "catch_up", "next_steps", "compare_fix"] = "conversation"
    related_incident_id: UpdateId | None = None

    @model_validator(mode="after")
    def comparison_target(self):
        if (self.purpose == "compare_fix") != (self.related_incident_id is not None):
            raise ValueError("Provide a related incident ID only for a fix comparison")
        return self


class _Author(StrictModel):
    id: str = Field(min_length=1, max_length=160)
    name: str = Field(min_length=1, max_length=160)
    kind: Literal["human", "agent"]


class _Actor(_Author):
    can_write: bool = Field(strict=True)


class ChatTurn(StrictModel):
    id: UpdateId
    author: _Author
    prompt: str = Field(min_length=1, max_length=4000)
    response: str = Field(default="", max_length=64000)
    status: Literal["pending", "complete", "failed"]
    error: str | None = Field(default=None, max_length=2000)
    created_at: str
    completed_at: str | None = None
    expires_at: str
    context_version: int = Field(ge=1, strict=True)
    context_update_ids: list[UpdateId]
    context_turn_ids: list[UpdateId] = Field(default_factory=list)
    context_related_ids: list[UpdateId] = Field(default_factory=list)
    purpose: Literal["conversation", "catch_up", "next_steps", "compare_fix"] = "conversation"
    related_incident_id: UpdateId | None = None
    model: str = Field(min_length=1, max_length=160)
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=80)

    @field_validator("created_at", "completed_at", "expires_at")
    @classmethod
    def utc_timestamp(cls, value):
        if value is not None:
            parsed = datetime.fromisoformat(value)
            if parsed.tzinfo is None or parsed.utcoffset() != timedelta(0):
                raise ValueError("Chat timestamps must use UTC")
        return value

    @model_validator(mode="after")
    def consistent_reply(self):
        if (self.purpose == "compare_fix") != (self.related_incident_id is not None):
            raise ValueError("Invalid saved fix comparison target")
        if self.related_incident_id is not None and self.related_incident_id not in (
            self.context_related_ids
        ):
            raise ValueError("Missing saved fix comparison context")
        if datetime.fromisoformat(self.expires_at) <= datetime.fromisoformat(self.created_at):
            raise ValueError("Invalid chat lease")
        if self.completed_at is not None and datetime.fromisoformat(self.completed_at) < (
            datetime.fromisoformat(self.created_at)
        ):
            raise ValueError("Chat reply completed before its prompt")
        if self.status == "pending":
            if self.response or self.error is not None or self.completed_at is not None:
                raise ValueError("Invalid pending reply")
        elif self.status == "complete":
            if not self.response or self.error is not None or self.completed_at is None:
                raise ValueError("Incomplete assistant reply")
        elif self.response or not self.error or self.completed_at is None:
            raise ValueError("Invalid failed reply")
        return self


class RelatedMatch(StrictModel):
    incident_id: UpdateId
    title: str = Field(min_length=1, max_length=160)
    status: Status
    affected_service: str = Field(min_length=1, max_length=120)
    summary: str | None = Field(default=None, max_length=4000)
    root_cause: str | None = Field(default=None, max_length=4000)
    resolution: str | None = Field(default=None, max_length=4000)
    source_version: int = Field(ge=1, strict=True)
    source_updated_at: str
    reason: str = Field(min_length=1, max_length=2000)
    assessment: Literal[
        "reusable_fix", "possible_regression", "related_investigation", "uncertain", "unreviewed"
    ]
    recommended_checks: list[Annotated[str, Field(min_length=1, max_length=500)]] = Field(
        default_factory=list, max_length=5
    )
    source_update_ids: list[UpdateId] = Field(default_factory=list)
    source_changed: bool = False
    current_status: Status | None = None

    @field_validator("source_updated_at")
    @classmethod
    def utc_timestamp(cls, value):
        return ChatTurn.utc_timestamp(value)

    @field_validator("source_update_ids")
    @classmethod
    def unique_sources(cls, value):
        return IncidentUpdate.unique_sources(value)


class RelatedCheck(StrictModel):
    status: Literal["not_checked", "pending", "complete", "failed"] = "not_checked"
    run_id: UpdateId | None = None
    source_version: int | None = Field(default=None, ge=1, strict=True)
    requested_at: str | None = None
    completed_at: str | None = None
    expires_at: str | None = None
    model: str | None = Field(default=None, min_length=1, max_length=160)
    error: str | None = Field(default=None, min_length=1, max_length=2000)
    candidate_versions: dict[UpdateId, Annotated[int, Field(ge=1, strict=True)]] = Field(
        default_factory=dict
    )
    candidate_update_ids: dict[UpdateId, list[UpdateId]] = Field(default_factory=dict)
    matches: list[RelatedMatch] = Field(default_factory=list, max_length=5)

    @field_validator("requested_at", "completed_at", "expires_at")
    @classmethod
    def utc_timestamp(cls, value):
        return ChatTurn.utc_timestamp(value)

    @model_validator(mode="after")
    def consistent_check(self):
        if self.status == "not_checked":
            if (
                any(
                    getattr(self, key) is not None
                    for key in (
                        "run_id",
                        "source_version",
                        "requested_at",
                        "completed_at",
                        "expires_at",
                        "model",
                        "error",
                    )
                )
                or self.candidate_versions
                or self.candidate_update_ids
                or self.matches
            ):
                raise ValueError("Invalid unchecked related-ticket state")
            return self
        if any(
            getattr(self, key) is None
            for key in ("run_id", "source_version", "requested_at", "expires_at", "model")
        ):
            raise ValueError("Incomplete related-ticket check")
        if datetime.fromisoformat(self.expires_at) <= datetime.fromisoformat(self.requested_at):
            raise ValueError("Invalid related-ticket lease")
        if set(self.candidate_versions) != set(self.candidate_update_ids):
            raise ValueError("Invalid captured related-ticket sources")
        for ids in self.candidate_update_ids.values():
            if len(ids) != len(set(ids)):
                raise ValueError("Duplicate captured related-ticket sources")
        match_ids = set()
        for match in self.matches:
            if (
                match.incident_id in match_ids
                or match.source_version != self.candidate_versions.get(match.incident_id)
            ):
                raise ValueError("Invalid related-ticket match")
            if not set(match.source_update_ids).issubset(
                self.candidate_update_ids[match.incident_id]
            ):
                raise ValueError("Invalid related-ticket citations")
            if self.status == "failed" and match.assessment != "unreviewed":
                raise ValueError("Failed related checks must label fallback matches unreviewed")
            match_ids.add(match.incident_id)
        if self.status == "pending":
            if self.completed_at is not None or self.error is not None or self.matches:
                raise ValueError("Invalid pending related-ticket check")
        elif self.completed_at is None or (self.status == "failed") != bool(self.error):
            raise ValueError("Invalid finished related-ticket check")
        if self.completed_at is not None and datetime.fromisoformat(
            self.completed_at
        ) < datetime.fromisoformat(self.requested_at):
            raise ValueError("Related-ticket check completed before requested")
        return self


class _Review(StrictModel):
    verdict: Literal["supported", "ruled_out"]
    rationale: str = Field(min_length=1, max_length=4000)
    reviewed_by: _Author
    reviewed_at: str


class _Update(StrictModel):
    id: UpdateId
    kind: Literal[
        "created",
        "update",
        "hypothesis",
        "evidence",
        "action",
        "summary",
        "status",
        "metadata",
        "resolution",
        "review",
    ]
    content: str = Field(min_length=1)
    source_url: str | None = Field(default=None, max_length=2048)
    source_update_ids: list[UpdateId] = Field(default_factory=list, max_length=200)
    author: _Author
    created_at: str
    review: _Review | None = None
    details: dict = Field(default_factory=dict)

    @field_validator("source_url")
    @classmethod
    def safe_source_url(cls, value):
        return IncidentUpdate.safe_source_url(value)

    @field_validator("source_update_ids")
    @classmethod
    def unique_sources(cls, value):
        return IncidentUpdate.unique_sources(value)


class _FixAttempt(FixAttemptInput):
    id: UpdateId
    author: _Author
    created_at: str
    updated_at: str
    source_update_ids: list[UpdateId] = Field(min_length=1)

    @field_validator("created_at", "updated_at")
    @classmethod
    def utc_timestamp(cls, value):
        return ChatTurn.utc_timestamp(value)

    @field_validator("source_update_ids")
    @classmethod
    def unique_sources(cls, value):
        return IncidentUpdate.unique_sources(value)

    @model_validator(mode="after")
    def chronological(self):
        if datetime.fromisoformat(self.updated_at) < datetime.fromisoformat(self.created_at):
            raise ValueError("Fix attempt changed before it was created")
        return self


class _Incident(StrictModel):
    id: str = Field(min_length=1, max_length=80)
    title: str = Field(min_length=1, max_length=160)
    summary: str = Field(min_length=1, max_length=4000)
    affected_service: str = Field(min_length=1, max_length=120)
    severity: Severity
    owner: Name | None
    status: Status
    root_cause: str | None
    resolution: str | None
    created_at: str
    updated_at: str
    resolved_at: str | None
    version: int = Field(ge=1, strict=True)
    updates: list[_Update] = Field(min_length=1)
    attempts: list[_FixAttempt] = Field(default_factory=list)
    chat: list[ChatTurn] = Field(default_factory=list)
    related: RelatedCheck = Field(default_factory=RelatedCheck)

    @model_validator(mode="after")
    def consistent_history(self):
        ids = [update.id for update in self.updates]
        if (
            len(ids) != len(set(ids))
            or self.updates[0].kind != "created"
            or self.version != len(self.updates)
        ):
            raise ValueError("Invalid incident timeline")
        previous = set()
        for update in self.updates:
            if not set(update.source_update_ids).issubset(previous):
                raise ValueError("Invalid incident source references")
            if update.kind == "summary" and not update.source_update_ids:
                raise ValueError("Unattributed incident summary")
            if update.kind in {"status", "metadata", "resolution", "review"} and (
                update.author.kind != "human"
            ):
                raise ValueError("Invalid incident change attribution")
            if update.review is not None and (
                update.kind != "hypothesis" or update.review.reviewed_by.kind != "human"
            ):
                raise ValueError("Invalid hypothesis review")
            previous.add(update.id)
        attempt_ids = {attempt.id for attempt in self.attempts}
        if len(attempt_ids) != len(self.attempts):
            raise ValueError("Duplicate fix attempt")
        attempt_updates = {attempt_id: [] for attempt_id in attempt_ids}
        for update in self.updates:
            attempt_id = update.details.get("attempt_id")
            if attempt_id is None:
                continue
            if not isinstance(attempt_id, str) or attempt_id not in attempt_updates:
                raise ValueError("Unknown fix attempt timeline reference")
            if update.kind != "action":
                raise ValueError("Invalid fix attempt timeline entry")
            attempt_updates[attempt_id].append(update)
        for attempt in self.attempts:
            history = attempt_updates[attempt.id]
            if [update.id for update in history] != attempt.source_update_ids:
                raise ValueError("Invalid fix attempt provenance")
            first, latest = history[0], history[-1]
            if (
                attempt.author != first.author
                or attempt.created_at != first.created_at
                or attempt.updated_at != latest.created_at
                or attempt.outcome != latest.details.get("outcome")
                or attempt.result != latest.details.get("result")
            ):
                raise ValueError("Fix attempt does not match its timeline")
            for index, update in enumerate(history):
                recorded = FixAttemptInput.model_validate(
                    {key: update.details.get(key) for key in ("action", "outcome", "result")}
                )
                if recorded.action != attempt.action:
                    raise ValueError("Fix attempt action changed")
                if (index > 0 or recorded.outcome != "not_tested") and (
                    update.author.kind != "human"
                ):
                    raise ValueError("A human must record fix attempt results")
                expected_sources = [] if index == 0 else [history[index - 1].id]
                if update.source_update_ids != expected_sources:
                    raise ValueError("Invalid fix attempt history chain")
        if self.status == "resolved":
            if not self.root_cause or not self.resolution or not self.resolved_at:
                raise ValueError("Incomplete incident resolution")
        elif self.resolved_at is not None:
            raise ValueError("Unresolved incident has a resolution timestamp")
        chat_ids = set()
        completed_ids = set()
        request_keys = set()
        pending = 0
        for turn in self.chat:
            if turn.id in chat_ids:
                raise ValueError("Duplicate incident chat turn")
            if (
                turn.context_version > self.version
                or len(turn.context_update_ids) != len(set(turn.context_update_ids))
                or not set(turn.context_update_ids).issubset(ids[: turn.context_version])
            ):
                raise ValueError("Invalid chat timeline references")
            if len(turn.context_turn_ids) != len(set(turn.context_turn_ids)) or not (
                set(turn.context_turn_ids).issubset(completed_ids)
            ):
                raise ValueError("Invalid chat conversation references")
            if len(turn.context_related_ids) != len(set(turn.context_related_ids)):
                raise ValueError("Duplicate chat related-ticket references")
            if turn.idempotency_key is not None:
                request_key = (turn.author.kind, turn.author.id, turn.idempotency_key)
                if request_key in request_keys:
                    raise ValueError("Duplicate chat idempotency key")
                request_keys.add(request_key)
            chat_ids.add(turn.id)
            if turn.status == "complete":
                completed_ids.add(turn.id)
            elif turn.status == "pending":
                pending += 1
        if pending > 1:
            raise ValueError("Multiple pending assistant replies")
        if self.related.source_version is not None and self.related.source_version > self.version:
            raise ValueError("Invalid related-ticket incident version")
        if self.id in self.related.candidate_versions:
            raise ValueError("An incident cannot match itself")
        return self


class _Document(StrictModel):
    schema_version: Literal[1]
    incidents: dict[str, _Incident]

    @model_validator(mode="after")
    def matching_ids(self):
        if any(key != incident.id for key, incident in self.incidents.items()):
            raise ValueError("Invalid incident identifiers")
        for incident in self.incidents.values():
            for candidate_id, version in incident.related.candidate_versions.items():
                candidate = self.incidents.get(candidate_id)
                if candidate is None:
                    continue  # Keep historical snapshots if their source was removed.
                if version > candidate.version:
                    raise ValueError("Invalid related-ticket candidate reference")
                captured_ids = incident.related.candidate_update_ids[candidate_id]
                if captured_ids != [update.id for update in candidate.updates[:version]]:
                    raise ValueError("Invalid related-ticket candidate timeline")
            for turn in incident.chat:
                valid_related = set(self.incidents) | set(incident.related.candidate_versions)
                if incident.id in turn.context_related_ids or not set(
                    turn.context_related_ids
                ).issubset(valid_related):
                    raise ValueError("Invalid chat related-ticket references")
        return self


class IncidentStore:
    """Keep incidents separate from memory data; refresh under one lock per operation."""

    def __init__(self, path: str | Path):
        self.path = Path(path).resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = FileLock(str(self.path) + ".lock", timeout=30)

    def _read(self):
        if not self.path.exists():
            return {"schema_version": 1, "incidents": {}}
        try:
            return _Document.model_validate_json(self.path.read_text(encoding="utf-8")).model_dump()
        except (ValueError, OSError) as exc:
            raise StorageError("Cannot read incidents; restore a valid backup") from exc

    def _write(self, state):
        temporary = None
        try:
            # Validate all records before replacing the last valid file.
            document = _Document.model_validate(state).model_dump()
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.path.parent,
                prefix=".incidents-",
                suffix=".tmp",
                delete=False,
            ) as stream:
                temporary = Path(stream.name)
                json.dump(document, stream, ensure_ascii=False, allow_nan=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        except (ValueError, OSError) as exc:
            raise StorageError("Cannot save incidents") from exc
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    @contextmanager
    def _transaction(self, *, write=False):
        try:
            with self.lock:
                state = self._read()
                yield state
                if write:
                    self._write(state)
        except Timeout as exc:
            raise StorageError("Incident workspace is busy; try again") from exc

    @staticmethod
    def _actor(actor, *, human_only=False):
        identity = _Actor.model_validate(actor)
        if not identity.can_write:
            raise MemoryError("Incident write access required", 403)
        if human_only and identity.kind != "human":
            raise MemoryError("A human must review incident changes", 403)
        return identity.model_dump(exclude={"can_write"})

    @staticmethod
    def _find(state, incident_id):
        try:
            return state["incidents"][incident_id]
        except KeyError as exc:
            raise MemoryError("Incident not found", 404) from exc

    @staticmethod
    def _version(incident, expected):
        if incident["version"] != expected:
            raise MemoryError("Incident changed; reload before saving", 409)

    @staticmethod
    def _active(incident):
        if incident["status"] == "resolved":
            raise MemoryError("Reopen the incident before adding updates", 409)

    @staticmethod
    def _append(incident, author, kind, content, **values):
        timestamp = utcnow().isoformat()
        update = _Update(
            id="upd_" + uuid4().hex,
            kind=kind,
            content=content,
            author=author,
            created_at=timestamp,
            **values,
        ).model_dump()
        incident["updates"].append(update)
        incident["version"] += 1
        incident["updated_at"] = timestamp
        return update

    @staticmethod
    def _decorate_related(incident, state):
        result = deepcopy(incident)
        for match in result["related"]["matches"]:
            candidate = state["incidents"].get(match["incident_id"])
            match["source_changed"] = (
                candidate is None or candidate["version"] != match["source_version"]
            )
            match["current_status"] = candidate["status"] if candidate is not None else None
        return result

    def list(self):
        with self._transaction() as state:
            incidents = sorted(
                [
                    self._decorate_related(incident, state)
                    for incident in state["incidents"].values()
                ],
                key=lambda incident: incident["updated_at"],
                reverse=True,
            )
        return incidents

    def get(self, incident_id):
        with self._transaction() as state:
            incident = self._decorate_related(self._find(state, incident_id), state)
        return self._decorate_related(incident, state)

    def create(self, actor, payload: IncidentCreate):
        author = self._actor(actor)
        payload = IncidentCreate.model_validate(payload)
        timestamp = utcnow().isoformat()
        incident = {
            "id": "inc_" + uuid4().hex,
            **payload.model_dump(),
            "status": "investigating",
            "root_cause": None,
            "resolution": None,
            "created_at": timestamp,
            "updated_at": timestamp,
            "resolved_at": None,
            "version": 1,
            "attempts": [],
            "chat": [],
            "related": RelatedCheck().model_dump(),
            "updates": [
                _Update(
                    id="upd_" + uuid4().hex,
                    kind="created",
                    content=payload.summary,
                    author=author,
                    created_at=timestamp,
                ).model_dump()
            ],
        }
        with self._transaction(write=True) as state:
            state["incidents"][incident["id"]] = incident
        return self._decorate_related(incident, state)

    def add_update(self, actor, incident_id, payload: IncidentUpdate):
        author = self._actor(actor)
        payload = IncidentUpdate.model_validate(payload)
        with self._transaction(write=True) as state:
            incident = self._find(state, incident_id)
            self._active(incident)
            existing = {update["id"] for update in incident["updates"]}
            if not set(payload.source_update_ids).issubset(existing):
                raise MemoryError("Source updates must belong to this incident", 400)
            if payload.kind == "summary" and not payload.source_update_ids:
                raise MemoryError("Summaries must cite incident updates", 400)
            self._append(incident, author, **payload.model_dump())
        return self._decorate_related(incident, state)

    def add_attempt(self, actor, incident_id, payload: FixAttemptInput):
        payload = FixAttemptInput.model_validate(payload)
        author = self._actor(actor, human_only=payload.outcome != "not_tested")
        attempt_id = "attempt_" + uuid4().hex
        with self._transaction(write=True) as state:
            incident = self._find(state, incident_id)
            self._active(incident)
            details = {"attempt_id": attempt_id, **payload.model_dump()}
            update = self._append(
                incident,
                author,
                "action",
                self._attempt_content(payload.action, payload.outcome, payload.result),
                details=details,
            )
            incident["attempts"].append(
                _FixAttempt(
                    id=attempt_id,
                    **payload.model_dump(),
                    author=author,
                    created_at=update["created_at"],
                    updated_at=update["created_at"],
                    source_update_ids=[update["id"]],
                ).model_dump()
            )
        return self._decorate_related(incident, state)

    @staticmethod
    def _attempt_content(action, outcome, result):
        labels = {
            "not_tested": "Not tested",
            "worked": "Worked",
            "failed": "Failed",
            "temporary": "Helped temporarily",
        }
        content = f"Fix attempt ({labels[outcome]}): {action}"
        return content + (f"\nResult: {result}" if result else "")

    def change_attempt(self, actor, incident_id, attempt_id, payload: FixAttemptChange):
        author = self._actor(actor, human_only=True)
        payload = FixAttemptChange.model_validate(payload)
        with self._transaction(write=True) as state:
            incident = self._find(state, incident_id)
            self._version(incident, payload.expected_version)
            self._active(incident)
            attempt = next(
                (attempt for attempt in incident["attempts"] if attempt["id"] == attempt_id),
                None,
            )
            if attempt is None:
                raise MemoryError("Fix attempt not found", 404)
            if attempt["outcome"] == payload.outcome and attempt["result"] == payload.result:
                raise MemoryError("No fix attempt fields changed", 400)
            details = {
                "attempt_id": attempt_id,
                "action": attempt["action"],
                "outcome": payload.outcome,
                "result": payload.result,
            }
            update = self._append(
                incident,
                author,
                "action",
                self._attempt_content(attempt["action"], payload.outcome, payload.result),
                source_update_ids=[attempt["source_update_ids"][-1]],
                details=details,
            )
            attempt.update(
                outcome=payload.outcome, result=payload.result, updated_at=update["created_at"]
            )
            attempt["source_update_ids"].append(update["id"])
        return self._decorate_related(incident, state)

    def change(self, actor, incident_id, payload: IncidentChange):
        author = self._actor(actor, human_only=True)
        payload = IncidentChange.model_validate(payload)
        with self._transaction(write=True) as state:
            incident = self._find(state, incident_id)
            self._version(incident, payload.expected_version)
            changes = payload.model_dump(exclude_unset=True, exclude={"expected_version"})
            previous_status = incident["status"]
            target_status = changes.get("status", previous_status)
            if previous_status == "resolved":
                if target_status != "investigating":
                    raise MemoryError("Reopen a resolved incident to investigating first", 409)
                if changes.get("root_cause") or changes.get("resolution"):
                    raise MemoryError("Reopening clears the current resolution", 400)
                changes.update(root_cause=None, resolution=None, resolved_at=None)
            if target_status == "resolved":
                cause = changes.get("root_cause", incident["root_cause"])
                resolution = changes.get("resolution", incident["resolution"])
                if not cause or not resolution:
                    raise MemoryError("Resolving requires a root cause and resolution", 400)
                changes["resolved_at"] = utcnow().isoformat()
            actual = {
                key: {"before": incident[key], "after": value}
                for key, value in changes.items()
                if incident[key] != value
            }
            if not actual:
                raise MemoryError("No incident fields changed", 400)
            incident.update(changes)
            if previous_status != target_status:
                kind = "resolution" if target_status == "resolved" else "status"
                content = f"Status changed from {previous_status} to {target_status}."
                if target_status == "resolved":
                    content += (
                        f"\nRoot cause: {incident['root_cause']}"
                        f"\nResolution: {incident['resolution']}"
                    )
                elif previous_status == "resolved":
                    content += " Previous resolution retained in the timeline."
            else:
                kind = "metadata"
                content = (
                    "Changed incident " + ", ".join(key.replace("_", " ") for key in actual) + "."
                )
            self._append(incident, author, kind, content, details={"changes": actual})
        return self._decorate_related(incident, state)

    def review(self, actor, incident_id, update_id, payload: HypothesisReview):
        author = self._actor(actor, human_only=True)
        payload = HypothesisReview.model_validate(payload)
        with self._transaction(write=True) as state:
            incident = self._find(state, incident_id)
            self._version(incident, payload.expected_version)
            self._active(incident)
            hypothesis = next(
                (update for update in incident["updates"] if update["id"] == update_id), None
            )
            if hypothesis is None:
                raise MemoryError("Hypothesis not found", 404)
            if hypothesis["kind"] != "hypothesis":
                raise MemoryError("Only hypotheses can be reviewed", 400)
            review = {
                "verdict": payload.verdict,
                "rationale": payload.rationale,
                "reviewed_by": author,
                "reviewed_at": utcnow().isoformat(),
            }
            hypothesis["review"] = review
            self._append(
                incident,
                author,
                "review",
                f"Hypothesis marked {payload.verdict.replace('_', ' ')}: {payload.rationale}",
                source_update_ids=[update_id],
                details={"hypothesis_id": update_id, **review},
            )
        return self._decorate_related(incident, state)

    @staticmethod
    def _fail_chat(incident, turn, message, timestamp):
        turn.update(status="failed", response="", error=message, completed_at=timestamp)
        incident["updated_at"] = timestamp

    def begin_chat(self, actor, incident_id, payload: IncidentChatInput, model: str):
        author = self._actor(actor)
        payload = IncidentChatInput.model_validate(payload)
        now = utcnow()
        timestamp = now.isoformat()
        conflict = None
        result = None
        with self._transaction(write=True) as state:
            incident = self._find(state, incident_id)
            for turn in incident["chat"]:
                if (
                    turn["status"] == "pending"
                    and datetime.fromisoformat(turn["expires_at"]) <= now
                ):
                    self._fail_chat(
                        incident,
                        turn,
                        "The assistant reply timed out. Please try again.",
                        timestamp,
                    )
            replay = next(
                (
                    turn
                    for turn in incident["chat"]
                    if payload.idempotency_key is not None
                    and turn["author"]["id"] == author["id"]
                    and turn["author"]["kind"] == author["kind"]
                    and turn["idempotency_key"] == payload.idempotency_key
                ),
                None,
            )
            if replay is not None:
                if (
                    replay["prompt"] != payload.prompt
                    or replay["purpose"] != payload.purpose
                    or replay.get("related_incident_id") != payload.related_incident_id
                ):
                    conflict = "This request key was already used for a different prompt or purpose"
                elif replay["status"] == "pending":
                    conflict = "An assistant reply is already in progress"
                else:
                    result = {
                        "incident": self._decorate_related(incident, state),
                        "turn": replay,
                        "replay": True,
                    }
            elif any(turn["status"] == "pending" for turn in incident["chat"]):
                conflict = "An assistant reply is already in progress"
            else:
                if payload.purpose == "compare_fix" and not (
                    incident["related"]["status"] == "complete"
                    and any(
                        match["incident_id"] == payload.related_incident_id
                        and match["assessment"] != "unreviewed"
                        for match in incident["related"]["matches"]
                    )
                ):
                    raise MemoryError(
                        "Check related tickets first, then choose an AI-reviewed ticket to compare",
                        409,
                    )
                turn = ChatTurn(
                    id="turn_" + uuid4().hex,
                    author=author,
                    prompt=payload.prompt,
                    status="pending",
                    created_at=timestamp,
                    expires_at=(now + timedelta(seconds=300)).isoformat(),
                    context_version=incident["version"],
                    context_update_ids=[update["id"] for update in incident["updates"]],
                    context_turn_ids=[
                        turn["id"] for turn in incident["chat"] if turn["status"] == "complete"
                    ],
                    context_related_ids=[
                        match["incident_id"] for match in incident["related"]["matches"]
                    ],
                    purpose=payload.purpose,
                    related_incident_id=payload.related_incident_id,
                    model=model,
                    idempotency_key=payload.idempotency_key,
                ).model_dump()
                incident["chat"].append(turn)
                incident["updated_at"] = timestamp
                result = {
                    "incident": self._decorate_related(incident, state),
                    "turn": turn,
                    "replay": False,
                }
        # Expired replies are committed even when the request itself conflicts.
        if conflict is not None:
            raise MemoryError(conflict, 409)
        return result

    def finish_chat(self, incident_id, turn_id, response: str, error: str | None = None):
        if error is not None:
            if not isinstance(error, str):
                raise MemoryError("Provide a safe assistant error message", 400)
            error = (
                "".join(
                    character
                    for character in error
                    if character in "\n\t" or (ord(character) >= 32 and ord(character) != 127)
                )
                .strip()[:2000]
                .rstrip()
                or "The assistant could not complete this reply. Please try again."
            )
            response = ""
        elif not isinstance(response, str) or not response.strip() or len(response.strip()) > 64000:
            raise MemoryError("Assistant replies must contain 1 to 64000 characters", 400)
        else:
            response = response.strip()
        now = utcnow()
        timestamp = now.isoformat()
        expired = False
        with self._transaction(write=True) as state:
            incident = self._find(state, incident_id)
            turn = next((turn for turn in incident["chat"] if turn["id"] == turn_id), None)
            if turn is None:
                raise MemoryError("Incident chat turn not found", 404)
            if turn["status"] != "pending":
                raise MemoryError("This assistant reply is no longer pending", 409)
            if datetime.fromisoformat(turn["expires_at"]) <= now:
                self._fail_chat(
                    incident, turn, "The assistant reply timed out. Please try again.", timestamp
                )
                expired = True
            elif error is not None:
                self._fail_chat(incident, turn, error, timestamp)
            else:
                turn.update(
                    status="complete", response=response, error=None, completed_at=timestamp
                )
                incident["updated_at"] = timestamp
        if expired:
            raise MemoryError("The assistant reply lease expired; retry the prompt", 409)
        return self._decorate_related(incident, state)

    def refine_chat_context(
        self, incident_id, turn_id, context_update_ids, context_turn_ids, context_related_ids=None
    ):
        for values in (
            context_update_ids,
            context_turn_ids,
            *([context_related_ids] if context_related_ids is not None else []),
        ):
            if (
                not isinstance(values, list)
                or any(not isinstance(value, str) for value in values)
                or len(values) != len(set(values))
            ):
                raise MemoryError("Chat context IDs must be unique lists of strings", 400)
        expired = False
        now = utcnow()
        with self._transaction(write=True) as state:
            incident = self._find(state, incident_id)
            turn = next((turn for turn in incident["chat"] if turn["id"] == turn_id), None)
            if turn is None:
                raise MemoryError("Incident chat turn not found", 404)
            if turn["status"] != "pending":
                raise MemoryError("This assistant reply is no longer pending", 409)
            if datetime.fromisoformat(turn["expires_at"]) <= now:
                self._fail_chat(
                    incident,
                    turn,
                    "The assistant reply timed out. Please try again.",
                    now.isoformat(),
                )
                expired = True
            elif (
                not set(context_update_ids).issubset(turn["context_update_ids"])
                or not (set(context_turn_ids).issubset(turn["context_turn_ids"]))
                or (
                    context_related_ids is not None
                    and not set(context_related_ids).issubset(turn["context_related_ids"])
                )
                or (
                    turn.get("related_incident_id") is not None
                    and context_related_ids is not None
                    and turn["related_incident_id"] not in context_related_ids
                )
            ):
                raise MemoryError("Chat context must reference the captured incident snapshot", 400)
            else:
                turn["context_update_ids"] = list(context_update_ids)
                turn["context_turn_ids"] = list(context_turn_ids)
                if context_related_ids is not None:
                    turn["context_related_ids"] = list(context_related_ids)
        if expired:
            raise MemoryError("The assistant reply lease expired; retry the prompt", 409)
        return self._decorate_related(incident, state)

    @staticmethod
    def _safe_related_error(error):
        if not isinstance(error, str):
            raise MemoryError("Provide a safe related-ticket error message", 400)
        return (
            "".join(
                character
                for character in error
                if character in "\n\t" or (ord(character) >= 32 and ord(character) != 127)
            )
            .strip()[:2000]
            .rstrip()
            or "Related-ticket analysis could not complete. Please try again."
        )

    @staticmethod
    def _fail_related(incident, message, timestamp):
        incident["related"].update(
            status="failed", completed_at=timestamp, error=message, matches=[]
        )
        incident["updated_at"] = timestamp

    def begin_related(self, actor, incident_id, candidate_ids, model):
        self._actor(actor)
        if (
            not isinstance(candidate_ids, list)
            or any(not isinstance(value, str) for value in candidate_ids)
            or len(candidate_ids) != len(set(candidate_ids))
        ):
            raise MemoryError("Related candidate IDs must be a unique list of strings", 400)
        now = utcnow()
        timestamp = now.isoformat()
        with self._transaction(write=True) as state:
            incident = self._find(state, incident_id)
            related = incident["related"]
            if (
                related["status"] == "pending"
                and datetime.fromisoformat(related["expires_at"]) > now
            ):
                raise MemoryError("Related-ticket analysis is already in progress", 409)
            candidates = [
                self._find(state, candidate_id)
                for candidate_id in candidate_ids
                if candidate_id != incident_id
            ]
            related = RelatedCheck(
                status="pending",
                run_id="related_" + uuid4().hex,
                source_version=incident["version"],
                requested_at=timestamp,
                expires_at=(now + timedelta(seconds=300)).isoformat(),
                model=model,
                candidate_versions={
                    candidate["id"]: candidate["version"] for candidate in candidates
                },
                candidate_update_ids={
                    candidate["id"]: [update["id"] for update in candidate["updates"]]
                    for candidate in candidates
                },
            ).model_dump()
            incident["related"] = related
            incident["updated_at"] = timestamp
        return {
            "incident": self._decorate_related(incident, state),
            "run_id": related["run_id"],
            "candidates": candidates,
        }

    def finish_related(self, incident_id, run_id, matches, error=None):
        if not isinstance(matches, list) or len(matches) > 5:
            raise MemoryError("Provide at most five related-ticket matches", 400)
        try:
            matches = [RelatedMatch.model_validate(match).model_dump() for match in matches]
        except ValueError as exc:
            raise MemoryError("Invalid related-ticket match fields", 400) from exc
        if error is not None:
            error = self._safe_related_error(error)
        now = utcnow()
        timestamp = now.isoformat()
        expired = False
        with self._transaction(write=True) as state:
            incident = self._find(state, incident_id)
            related = incident["related"]
            if related["status"] != "pending" or related["run_id"] != run_id:
                raise MemoryError("This related-ticket analysis is no longer pending", 409)
            if datetime.fromisoformat(related["expires_at"]) <= now:
                self._fail_related(
                    incident, "Related-ticket analysis timed out. Please try again.", timestamp
                )
                expired = True
            else:
                seen = set()
                for match in matches:
                    candidate_id = match["incident_id"]
                    if candidate_id in seen or match["source_version"] != related[
                        "candidate_versions"
                    ].get(candidate_id):
                        raise MemoryError("Matches must reference captured candidate versions", 400)
                    if not set(match["source_update_ids"]).issubset(
                        related["candidate_update_ids"][candidate_id]
                    ):
                        raise MemoryError(
                            "Match citations must reference captured candidate updates", 400
                        )
                    if error is not None and match["assessment"] != "unreviewed":
                        raise MemoryError("Fallback matches must be marked unreviewed", 400)
                    seen.add(candidate_id)
                related.update(
                    status="failed" if error is not None else "complete",
                    completed_at=timestamp,
                    error=error,
                    matches=matches,
                )
                incident["updated_at"] = timestamp
        if expired:
            raise MemoryError("The related-ticket analysis lease expired; retry the check", 409)
        return self._decorate_related(incident, state)
