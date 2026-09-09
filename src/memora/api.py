from typing import Annotated

from fastapi import Depends, FastAPI, Query, Request
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from filelock import Timeout

from .auth import MemoryError
from .models import (
    AccessInput,
    ArchiveInput,
    PerspectiveInput,
    PerspectiveRequest,
    ResolveInput,
    StoreInput,
)
from .storage import StorageError


def create_app(service):
    app = FastAPI(title="Memora", version="0.1.0", docs_url=None, redoc_url=None, openapi_url=None)
    bearer = HTTPBearer(auto_error=False)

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
        user=Depends(reader),
    ):
        return service.retrieve(user, query, tag, context_tag, include_archived, limit, offset)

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
            PerspectiveInput(interpretation=request.interpretation, confidence=request.confidence),
            request.expected_version,
        )

    @app.get("/memory/conflicts")
    def conflicts(event_id: str, user=Depends(reader)):
        return service.conflicts(user, event_id)

    @app.post("/memory/resolve")
    def resolve(request: ResolveInput, user=Depends(identity)):
        service.identities.bind(user, request.user_id)
        return service.resolve_conflict(
            user, request.event_id, request.perspective_id, request.reason, request.expected_version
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

    return app
