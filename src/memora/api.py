from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from filelock import Timeout

from . import __version__
from .auth import MemoryError
from .benchmarks import Benchmarks
from .console import ConsoleBridge, ToolCall
from .models import (
    AccessInput,
    AgentCreate,
    AgentUpdate,
    ArchiveInput,
    LifecycleInput,
    PerspectiveInput,
    PerspectiveRequest,
    ProvenanceInput,
    ResolveInput,
    StoreInput,
)
from .remote import remote_app
from .storage import StorageError


def create_app(service, public_url="http://127.0.0.1:8000"):
    remote, mcp_app = remote_app(service, public_url)

    @asynccontextmanager
    async def lifespan(app):
        async with remote.session_manager.run():
            yield

    app = FastAPI(
        title="Memora",
        version=__version__,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        lifespan=lifespan,
    )
    bearer = HTTPBearer(auto_error=False)
    console = ConsoleBridge(service)
    benchmarks = Benchmarks(service)
    static = Path(__file__).parent / "static"
    app.mount("/assets", StaticFiles(directory=static), name="assets")

    @app.middleware("http")
    async def browser_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; "
            "base-uri 'none'; form-action 'self'"
        )
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(MemoryError)
    async def memory_error(request: Request, exc: MemoryError):
        return JSONResponse({"detail": str(exc)}, status_code=exc.status)

    @app.exception_handler(StorageError)
    async def storage_error(request: Request, exc: StorageError):
        return JSONResponse(
            {"detail": "Storage unavailable; inspect server data and restore a valid backup"},
            status_code=503,
        )

    @app.exception_handler(Timeout)
    async def lock_error(request: Request, exc: Timeout):
        return JSONResponse({"detail": "Storage is busy; retry shortly"}, status_code=503)

    def identity(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
        if credentials is None:
            raise MemoryError("Bearer token required", 401)
        return service.identities.authenticate(credentials.credentials)

    def reader(user_id: str | None = None, user=Depends(identity)):
        service.identities.bind(user, user_id)
        return user

    @app.get("/")
    def dashboard():
        return FileResponse(static / "index.html")

    @app.get("/api")
    def index():
        return {
            "service": "Memora",
            "version": __version__,
            "status": "ok",
            "description": "Shared memory API for agents. Open / for the memory console.",
            "health": "/health",
            "authentication": "Memory routes require an Authorization: Bearer <token> header.",
            "getting_started": {
                "http": "Use a token from memora.local.json with an HTTP client.",
                "mcp": "Set MEMORA_TOKEN and run: uv run memora mcp (stdio transport).",
                "mcp_http": "Connect an MCP client to /mcp with its bearer token.",
                "demo": "uv run python examples/multi_agent_demo.py",
                "evaluation": "uv run memora evaluate",
            },
            "routes": [
                {"method": sorted(route.methods)[0], "path": route.path}
                for route in app.routes
                if route.path.startswith("/memory/")
            ],
        }

    @app.get("/console/identity")
    def console_identity(user=Depends(identity)):
        return {
            "id": user.id,
            "role": user.role,
            "teams": user.teams,
            "is_admin": service.identities.is_admin(user),
        }

    @app.get("/console/activity")
    def activity(
        after: str | None = None,
        limit: int = Query(default=100, ge=1, le=200),
        agent_id: str | None = None,
        tool: str | None = None,
        user=Depends(identity),
    ):
        return service.activity(user, after, limit, agent_id, tool)

    @app.get("/console/agents")
    def agents(user=Depends(identity)):
        return service.identities.list_agents(user)

    @app.post("/console/agents", status_code=201)
    def create_agent(request: AgentCreate, user=Depends(identity)):
        return service.identities.manage(user, "create", request.id, request)

    @app.put("/console/agents/{agent_id}")
    def update_agent(agent_id: str, request: AgentUpdate, user=Depends(identity)):
        return service.identities.manage(user, "update", agent_id, request)

    @app.post("/console/agents/{agent_id}/rotate")
    def rotate_agent(agent_id: str, user=Depends(identity)):
        return service.identities.manage(user, "rotate", agent_id)

    @app.get("/console/evaluations")
    def evaluations(user=Depends(identity)):
        return benchmarks.list(user)

    @app.post("/console/evaluations")
    def run_evaluation(benchmark: str = "baseline", user=Depends(identity)):
        return benchmarks.run(user, benchmark)

    @app.get("/console/storage")
    def storage_info(user=Depends(identity)):
        service.identities.require_admin(user)
        return {
            "backend": type(service.storage).__name__,
            "provider": getattr(service.storage, "provider", "JSON"),
            "backup_command": "memora backup --output PATH",
            "model": service.search.model_name,
            "mcp_endpoint": public_url.rstrip("/") + "/mcp",
        }

    @app.get("/console/tools")
    async def console_tools(user=Depends(identity)):
        return await console.tools(user)

    @app.post("/console/call")
    async def console_call(request: ToolCall, user=Depends(identity)):
        return await console.call(user, request)

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "memora"}

    @app.post("/memory/store", status_code=201)
    def store(request: StoreInput, user=Depends(identity)):
        return service.store(user, request)

    @app.get("/memory/retrieve")
    def retrieve(
        query: str = Query(default="", max_length=10000),
        tag: str | None = None,
        context_tag: str | None = None,
        include_archived: bool = False,
        limit: int = Query(default=100, ge=1, le=1000),
        offset: int = Query(default=0, ge=0),
        mode: str = "lexical",
        as_of: str | None = None,
        include_inactive: bool = False,
        conflicts_only: bool = False,
        user=Depends(reader),
    ):
        return service.retrieve(
            user,
            query,
            tag,
            context_tag,
            include_archived,
            limit,
            offset,
            mode,
            as_of,
            include_inactive,
            conflicts_only,
        )

    @app.get("/memory/list")
    def list_events(
        tag: str | None = None,
        context_tag: str | None = None,
        include_archived: bool = False,
        limit: int = Query(default=100, ge=1, le=1000),
        offset: int = Query(default=0, ge=0),
        user=Depends(reader),
    ):
        return service.retrieve(
            user,
            tag=tag,
            context_tag=context_tag,
            include_archived=include_archived,
            limit=limit,
            offset=offset,
        )

    @app.post("/memory/perspectives")
    def perspective(request: PerspectiveRequest, user=Depends(identity)):
        service.identities.bind(user, request.user_id)
        return service.add_perspective(
            user,
            request.event_id,
            PerspectiveInput(
                interpretation=request.interpretation,
                confidence=request.confidence,
                evidence=request.evidence,
            ),
            request.expected_version,
        )

    @app.get("/memory/conflicts")
    def conflicts(event_id: str, user=Depends(reader)):
        return service.conflicts(user, event_id)

    @app.post("/memory/resolve")
    def resolve(request: ResolveInput, user=Depends(identity)):
        service.identities.bind(user, request.user_id)
        return service.resolve_conflict(
            user,
            request.event_id,
            request.perspective_id,
            request.reason,
            request.expected_version,
            request.evidence,
        )

    @app.post("/memory/archive")
    def archive(request: ArchiveInput, user=Depends(identity)):
        service.identities.bind(user, request.user_id)
        return service.archive(user, request.event_id, request.expected_version)

    @app.post("/memory/access")
    def access(request: AccessInput, user=Depends(identity)):
        service.identities.bind(user, request.user_id)
        return service.update_access(
            user, request.event_id, request.access_rules, request.expected_version
        )

    @app.get("/memory/stats")
    def stats(user=Depends(reader)):
        return service.stats(user)

    @app.get("/memory/history")
    def history(event_id: str, user=Depends(reader)):
        return service.history(user, event_id)

    @app.post("/memory/sources")
    def sources(request: ProvenanceInput, user=Depends(identity)):
        service.identities.bind(user, request.user_id)
        return service.add_sources(
            user, request.event_id, request.sources, request.expected_version
        )

    @app.post("/memory/lifecycle")
    def lifecycle(request: LifecycleInput, user=Depends(identity)):
        service.identities.bind(user, request.user_id)
        return service.lifecycle(
            user,
            request.event_id,
            request.expected_version,
            request.expires_at.isoformat() if request.expires_at else None,
            request.superseded_by,
        )

    app.mount("/", mcp_app)

    return app
