import hmac
from pathlib import Path

from .models import Config, User


class MemoryError(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


class IdentityRegistry:
    def __init__(self, config: Config):
        self.users = {user.id: user for user in config.users}
        self.teams = {team for user in config.users for team in user.teams}

    @classmethod
    def from_file(cls, path: str | Path):
        return cls(Config.model_validate_json(Path(path).read_text(encoding="utf-8")))

    def authenticate(self, token: str) -> User:
        # Compare bytes so malformed/non-ASCII tokens produce a normal auth failure.
        for user in self.users.values():
            if hmac.compare_digest(token.encode(), user.token.encode()):
                return user
        raise MemoryError("Invalid credentials", 401)

    def bind(self, user: User, claimed_id: str | None):
        if claimed_id is not None and claimed_id != user.id:
            raise MemoryError("user_id must match the authenticated identity", 403)

    def matches(self, user: User, principals: list[str]) -> bool:
        return user.id in principals or any(f"team:{team}" in principals for team in user.teams)

    def role(self, user: User, event: dict) -> str | None:
        rules = event["access_rules"]
        if event["context_tag"] == "private" and user.id != event["created_by"]:
            return None
        if user.id in rules["owner"]:
            return "owner"
        if self.matches(user, rules["editors"]):
            return "editor"
        if self.matches(user, rules["viewers"]):
            return "viewer"
        if event["context_tag"].startswith("team:") and event["context_tag"][5:] in user.teams:
            return "viewer"
        return None

    def can(self, user: User, event: dict, action: str = "read") -> bool:
        role = self.role(user, event)
        if action == "read":
            return role is not None
        if user.role == "viewer":
            return False
        if action == "edit":
            return role in ("owner", "editor")
        return role == "owner"
