"""Streamable HTTP MCP with per-request static bearer authentication."""

from urllib.parse import urlsplit

from mcp.server.auth.middleware.auth_context import AuthContextMiddleware
from mcp.server.auth.middleware.bearer_auth import BearerAuthBackend, RequireAuthMiddleware
from mcp.server.auth.provider import AccessToken
from mcp.server.transport_security import TransportSecuritySettings
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.responses import JSONResponse

from .auth import MemoryError
from .mcp_server import create_mcp


class RegistryVerifier:
    def __init__(self, identities):
        self.identities = identities

    async def verify_token(self, token):
        try:
            user = self.identities.authenticate(token)
            return AccessToken(token=token, client_id=user.id, scopes=["memora"], subject=user.id)
        except MemoryError:
            return None


class MCPPathOnly:
    """Keep the root mount from challenging unrelated, nonexistent routes."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"] != "/mcp":
            await JSONResponse({"detail": "Not Found"}, status_code=404)(scope, receive, send)
            return
        if scope["type"] == "http" and not any(
            key.lower() == b"authorization" for key, _ in scope.get("headers", [])
        ):
            await JSONResponse(
                {
                    "detail": "MCP authentication required",
                    "hint": "Use an MCP client configured with Authorization: Bearer <agent token>; opening /mcp in a browser is not an MCP handshake.",
                },
                status_code=401,
                headers={"WWW-Authenticate": "Bearer"},
            )(scope, receive, send)
            return
        await self.app(scope, receive, send)


def remote_app(service, public_url):
    parsed = urlsplit(public_url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("public_url must be an HTTP(S) origin")
    server = create_mcp(
        service,
        source="http-mcp",
        stateless_http=True,
        json_response=True,
        streamable_http_path="/mcp",
        transport_security=TransportSecuritySettings(
            allowed_hosts=["127.0.0.1:*", "localhost:*", "[::1]:*", parsed.netloc],
            allowed_origins=["http://127.0.0.1:*", "http://localhost:*", public_url.rstrip("/")],
        ),
    )
    app = server.streamable_http_app()
    protected = AuthenticationMiddleware(
        AuthContextMiddleware(RequireAuthMiddleware(app, ["memora"])),
        backend=BearerAuthBackend(RegistryVerifier(service.identities)),
    )
    return server, MCPPathOnly(protected)
