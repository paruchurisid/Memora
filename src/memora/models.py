from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class User(StrictModel):
    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_.@-]+$")
    token: str = Field(min_length=16)
    role: Literal["owner", "editor", "viewer"] = "editor"
    teams: list[str] = Field(default_factory=list)


class Config(StrictModel):
    users: list[User] = Field(min_length=1)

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


class PerspectiveInput(StrictModel):
    interpretation: str = Field(min_length=1, max_length=20000)
    confidence: float = Field(default=1.0, ge=0, le=1, allow_inf_nan=False)


class StoreInput(StrictModel):
    user_id: str | None = None
    content: str = Field(min_length=1, max_length=100000)
    context_tag: str = Field(default="private", pattern=r"^(private|shared|team:[a-zA-Z0-9_-]+)$")
    tags: list[str] = Field(default_factory=list, max_length=100)
    access_rules: AccessRules | None = None
    perspective: PerspectiveInput | None = None
    timestamp: datetime | None = None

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


class ArchiveInput(StrictModel):
    user_id: str | None = None
    event_id: str
    expected_version: int = Field(ge=1)


class AccessInput(ArchiveInput):
    access_rules: AccessRules

