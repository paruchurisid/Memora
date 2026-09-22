from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def utcnow() -> datetime:
    return datetime.now(UTC)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class User(StrictModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_.@-]+$")
    token: str = Field(min_length=16)
    role: Literal["owner", "editor", "viewer"] = "editor"
    teams: list[str] = Field(default_factory=list)
    disabled: bool = False

    @field_validator("teams")
    @classmethod
    def valid_teams(cls, value):
        import re

        if any(not re.fullmatch(r"[a-zA-Z0-9_-]+", team) for team in value):
            raise ValueError("Invalid team name")
        return sorted(set(value))


class Config(StrictModel):
    users: list[User] = Field(min_length=1)
    admin_ids: list[str] | None = None
    audit: list[dict] = Field(default_factory=list)

    @model_validator(mode="after")
    def administrators(self):
        if self.admin_ids is None:
            self.admin_ids = [u.id for u in self.users if u.role == "owner"][:1]
        if any(uid not in {u.id for u in self.users} for uid in self.admin_ids):
            raise ValueError("Unknown administrator")
        return self

    @field_validator("users")
    @classmethod
    def unique_users(cls, users):
        if len({u.id for u in users}) != len(users):
            raise ValueError("User IDs must be unique")
        if len({u.token for u in users}) != len(users):
            raise ValueError("Tokens must be unique")
        return users


class AccessRules(StrictModel):
    owner: list[str] = Field(min_length=1)
    editors: list[str] = Field(default_factory=list)
    viewers: list[str] = Field(default_factory=list)


class SourceReference(StrictModel):
    kind: Literal["conversation", "document", "task", "url", "memory"]
    reference: str = Field(min_length=1, max_length=2000)
    label: str = Field(default="", max_length=200)

    @model_validator(mode="after")
    def safe_reference(self):
        from urllib.parse import urlsplit

        if self.kind == "url":
            parsed = urlsplit(self.reference)
            if parsed.scheme not in ("http", "https") or not parsed.netloc or parsed.username:
                raise ValueError("Source URLs must be HTTP(S), without embedded credentials")
        return self


class PerspectiveInput(StrictModel):
    interpretation: str = Field(min_length=1, max_length=20000)
    confidence: float = Field(default=1.0, ge=0, le=1, allow_inf_nan=False)
    evidence: list[SourceReference] = Field(default_factory=list, max_length=50)


class StoreInput(StrictModel):
    user_id: str | None = None
    content: str = Field(min_length=1, max_length=100000)
    context_tag: str = Field(default="private", pattern=r"^(private|shared|team:[a-zA-Z0-9_-]+)$")
    tags: list[str] = Field(default_factory=list, max_length=100)
    access_rules: AccessRules | None = None
    perspective: PerspectiveInput | None = None
    timestamp: datetime | None = None
    sources: list[SourceReference] = Field(default_factory=list, max_length=50)
    expires_at: datetime | None = None
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=200)

    @field_validator("expires_at")
    @classmethod
    def aware_expiry(cls, value):
        if value is not None and value.tzinfo is None:
            raise ValueError("expires_at must include a timezone")
        return value

    @field_validator("timestamp")
    @classmethod
    def aware_timestamp(cls, value):
        if value is not None:
            if value.tzinfo is None:
                raise ValueError("timestamp must include a timezone")
            if value > utcnow():
                raise ValueError("timestamp cannot be in the future")
        return value

    @field_validator("tags")
    @classmethod
    def clean_tags(cls, value):
        if any(not t.strip() or len(t) > 100 for t in value):
            raise ValueError("tags must contain 1-100 characters")
        return sorted({t.strip().casefold() for t in value})


class PerspectiveRequest(PerspectiveInput):
    user_id: str | None = None
    event_id: str
    expected_version: int | None = Field(default=None, ge=1)


class ResolveInput(StrictModel):
    user_id: str | None = None
    event_id: str
    perspective_id: str
    reason: str = Field(min_length=1, max_length=10000)
    expected_version: int = Field(ge=1)
    evidence: list[SourceReference] = Field(default_factory=list, max_length=50)


class ArchiveInput(StrictModel):
    user_id: str | None = None
    event_id: str
    expected_version: int = Field(ge=1)


class AccessInput(ArchiveInput):
    access_rules: AccessRules


class ProvenanceInput(ArchiveInput):
    sources: list[SourceReference] = Field(min_length=1, max_length=50)


class LifecycleInput(ArchiveInput):
    expires_at: datetime | None = None
    superseded_by: str | None = None

    @field_validator("expires_at")
    @classmethod
    def aware_expiry(cls, value):
        return StoreInput.aware_expiry(value)


class MemoryQueryInput(StrictModel):
    query: str = Field(default="", max_length=10000)
    tag: str | None = None
    context_tag: str | None = None
    limit: int = Field(default=100, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)
    mode: Literal["lexical", "semantic", "hybrid"] = "lexical"
    as_of: str | None = None
    knowledge_cutoff: str | None = None
    include_inactive: bool = False
    conflicts_only: bool = False
    response_audience: Literal["private", "team"] = "private"


class MemoryProposalInput(StrictModel):
    event_id: str
    interpretation: str = Field(min_length=1, max_length=20000)
    confidence: float = Field(default=1.0, ge=0, le=1, allow_inf_nan=False)
    expected_version: int | None = Field(default=None, ge=1)
    evidence: list[SourceReference] = Field(default_factory=list, max_length=50)


class MemoryCommitInput(StrictModel):
    event_id: str
    perspective_id: str
    reason: str = Field(min_length=1, max_length=10000)
    expected_version: int = Field(ge=1)
    evidence: list[SourceReference] = Field(default_factory=list, max_length=50)


class MemoryDiffInput(StrictModel):
    event_id: str
    from_version: int = Field(ge=1)
    to_version: int = Field(ge=1)


class MemoryForgetInput(StrictModel):
    event_id: str


class ClaimOperation(StrictModel):
    op: Literal["assert_claim", "supersede_claim", "retract_claim", "accept_decision"]
    subject: str = Field(min_length=1, max_length=200)
    predicate: str = Field(min_length=1, max_length=200)
    value: str | int | float | bool | None = None
    claim_id: str | None = None
    evidence: list[SourceReference] = Field(default_factory=list, max_length=50)


class BranchCreateInput(StrictModel):
    name: str = Field(min_length=1, max_length=100, pattern=r"^[a-zA-Z0-9._/-]+$")
    from_commit: str | None = None


class ProposalCreateInput(StrictModel):
    branch_id: str | None = None
    base_head: str | None = None
    operations: list[ClaimOperation] = Field(default_factory=list, max_length=100)
    message: str = Field(default="", max_length=1000)
    event_id: str | None = None
    interpretation: str | None = None
    confidence: float = Field(default=1.0, ge=0, le=1, allow_inf_nan=False)
    expected_version: int | None = Field(default=None, ge=1)
    evidence: list[SourceReference] = Field(default_factory=list, max_length=50)

    @model_validator(mode="after")
    def valid_target(self):
        if self.branch_id:
            if not self.base_head or not self.operations or not self.message:
                raise ValueError("Branch proposals require base_head, operations, and message")
        elif not self.event_id or not self.interpretation:
            raise ValueError("Memory proposals require event_id and interpretation")
        return self


class CommitGraphInput(StrictModel):
    branch_id: str
    expected_head: str
    operations: list[ClaimOperation] = Field(default_factory=list, max_length=100)
    message: str = Field(min_length=1, max_length=1000)
    proposal_id: str | None = None


class MergeInput(StrictModel):
    source_branch: str
    target_branch: str
    expected_source_head: str
    expected_target_head: str
    message: str = Field(min_length=1, max_length=1000)


class RevertInput(StrictModel):
    branch_id: str
    commit_id: str
    expected_head: str
    message: str = Field(min_length=1, max_length=1000)


class PublishInput(StrictModel):
    branch_id: str
    expected_head: str
    content: str = Field(min_length=1, max_length=100000)
    access_rules: AccessRules
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=200)


class AgentCreate(StrictModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_.@-]+$")
    role: Literal["owner", "editor", "viewer"] = "editor"
    teams: list[str] = Field(default_factory=list)
    is_admin: bool = False


class AgentUpdate(StrictModel):
    role: Literal["owner", "editor", "viewer"]
    teams: list[str]
    disabled: bool = False
    is_admin: bool = False
