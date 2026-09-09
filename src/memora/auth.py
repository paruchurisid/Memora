import hmac
import os
import secrets
import threading
from pathlib import Path
from tempfile import NamedTemporaryFile

from filelock import FileLock

from .models import Config, User, utcnow


class MemoryError(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


class IdentityRegistry:
    def __init__(self, config: Config, path=None):
        self.config = config
        self.path = Path(path).resolve() if path else None
        self.lock = FileLock(str(self.path) + ".lock") if self.path else threading.RLock()

    def _refresh(self):
        if self.path:
            try:
                self.config = Config.model_validate_json(self.path.read_text(encoding="utf-8"))
            except (ValueError, OSError) as exc:
                raise MemoryError("Identity configuration unavailable", 503) from exc

    @property
    def users(self):
        self._refresh()
        return {user.id: user for user in self.config.users}

    @property
    def teams(self):
        return {team for user in self.users.values() if not user.disabled for team in user.teams}

    @classmethod
    def from_file(cls, path: str | Path):
        return cls(Config.model_validate_json(Path(path).read_text(encoding="utf-8")), path)

    def authenticate(self, token: str) -> User:
        for user in self.users.values():
            if not user.disabled and hmac.compare_digest(token.encode(), user.token.encode()):
                return user
        raise MemoryError("Invalid or revoked credentials", 401)

    def current(self, user):
        return self.authenticate(user.token)

    def is_admin(self, user):
        current = self.current(user)
        return current.id in self.config.admin_ids

    def require_admin(self, user):
        if not self.is_admin(user):
            raise MemoryError("Workspace administrator access required", 403)

    def public(self, user):
        return {
            "id": user.id,
            "role": user.role,
            "teams": user.teams,
            "disabled": user.disabled,
            "is_admin": user.id in self.config.admin_ids,
        }

    def list_agents(self, actor):
        self.require_admin(actor)
        return [self.public(user) for user in self.users.values()]

    def _save(self):
        if not self.path:
            return
        temporary = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent, prefix=".identity-", delete=False
            ) as stream:
                temporary = Path(stream.name)
                stream.write(self.config.model_dump_json(indent=2))
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        finally:
            if temporary:
                temporary.unlink(missing_ok=True)

    def manage(self, actor, operation, target, payload=None):
        with self.lock:
            self.require_admin(actor)
            users = self.users
            token = None
            if operation == "create":
                if target in users:
                    raise MemoryError("Agent ID already exists", 409)
                token = secrets.token_urlsafe(32)
                user = User(id=target, token=token, role=payload.role, teams=payload.teams)
                self.config.users.append(user)
                if payload.is_admin:
                    self.config.admin_ids.append(target)
            else:
                if target not in users:
                    raise MemoryError("Agent not found", 404)
                user = users[target]
                if operation == "update":
                    candidate = User(
                        id=target,
                        token=user.token,
                        role=payload.role,
                        teams=payload.teams,
                        disabled=payload.disabled,
                    )
                    admins = [uid for uid in self.config.admin_ids if uid != target]
                    if payload.is_admin:
                        admins.append(target)
                    active_ids = {
                        u.id for u in self.config.users if not u.disabled and u.id != target
                    }
                    if not candidate.disabled:
                        active_ids.add(target)
                    if not set(admins) & active_ids:
                        raise MemoryError("Keep at least one active workspace administrator", 409)
                    self.config.users = [
                        candidate if u.id == target else u for u in self.config.users
                    ]
                    self.config.admin_ids = admins
                    user = candidate
                elif operation == "rotate":
                    token = secrets.token_urlsafe(32)
                    user.token = token
                else:
                    raise MemoryError("Unknown agent operation")
            self.config.audit.append(
                {
                    "actor": actor.id,
                    "operation": operation,
                    "target": target,
                    "timestamp": utcnow().isoformat(),
                }
            )
            self._save()
            result = self.public(user)
            if token:
                result["token"] = token
            return result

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
