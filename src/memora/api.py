import asyncio
import json
import logging
import mimetypes
import os
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from types import SimpleNamespace
from typing import Annotated
from zipfile import ZipFile

from fastapi import BackgroundTasks, Depends, FastAPI, Query, Request, Response
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, StreamingResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from filelock import Timeout

from . import __version__
from .auth import MemoryError
from .benchmarks import Benchmarks
from .console import ConsoleBridge, ToolCall
from .incident_assistant import IncidentAssistant
from .incident_insights import IncidentInsights
from .incidents import (
    FixAttemptChange,
    FixAttemptInput,
    HypothesisReview,
    IncidentChange,
    IncidentChatInput,
    IncidentCreate,
    IncidentStore,
    IncidentUpdate,
)
from .ktp_wiki import KtpWiki
from .models import (
    AccessInput,
    AgentCreate,
    AgentUpdate,
    ArchiveInput,
    BranchCreateInput,
    CommitGraphInput,
    LifecycleInput,
    MemoryCommitInput,
    MemoryDiffInput,
    MemoryForgetInput,
    MemoryProposalInput,
    MemoryQueryInput,
    MergeInput,
    PerspectiveInput,
    PerspectiveRequest,
    ProposalCreateInput,
    ProvenanceInput,
    PublishInput,
    ResolveInput,
    RevertInput,
    StoreInput,
)
from .remote import remote_app
from .shared_context import SharedContext
from .storage import StorageError


def create_app(service, public_url="http://127.0.0.1:8000", *, context=None, wiki=None):
    remote, mcp_app = remote_app(service, public_url)

    @asynccontextmanager
    async def lifespan(app):
        async def refresh_wiki():
            interval = max(30, float(os.getenv("KTP_WIKI_SYNC_SECONDS", "300")))
            while True:
                try:
                    await asyncio.to_thread(ktp_wiki.sync)
                except MemoryError as exc:
                    logging.getLogger(__name__).warning("KTP wiki sync: %s", exc)
                await asyncio.sleep(interval)

        async with remote.session_manager.run():
            task = None
            if os.getenv("KTP_WIKI_SYNC_SECONDS", "0") != "0":
                task = asyncio.create_task(refresh_wiki())
            try:
                yield
            finally:
                if task:
                    task.cancel()
                    with suppress(asyncio.CancelledError):
                        await task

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
    shared_context = (
        context
        if context is not None
        else SharedContext(service.storage.directory / "shared_context.json")
    )
    app.state.shared_context = shared_context
    ktp_wiki = (
        wiki
        if wiki is not None
        else KtpWiki(service.storage.directory / "ktp_wiki", shared_context)
    )
    app.state.ktp_wiki = ktp_wiki
    shared_context.on_shared_turn = ktp_wiki.capture
    incidents = IncidentStore(service.storage.directory / "incidents.json")
    app.state.incidents = incidents
    incident_assistant = IncidentAssistant(incidents, shared_context)
    app.state.incident_assistant = incident_assistant
    incident_insights = IncidentInsights(incidents, shared_context)
    app.state.incident_insights = incident_insights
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
        if request.url.path == "/ktp/assistant":
            # This read-only assistant may be embedded only by the KTP wiki.
            del response.headers["X-Frame-Options"]
            response.headers["Content-Security-Policy"] = response.headers[
                "Content-Security-Policy"
            ].replace(
                "frame-ancestors 'none'",
                "frame-ancestors 'self' https://ktp-internal-docs.vercel.app",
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

    def shared_context_identity(
        request: Request,
        credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    ):
        """Bind a browser to its own chats, or use an authenticated integration identity."""
        if credentials is not None:
            user = service.identities.authenticate(credentials.credentials)
            shared_context._ensure_user(user.id)
            return SimpleNamespace(id=user.id, owned=[user.id])
        session = shared_context.session(request.cookies.get("memora_participant"))
        if session:
            return SimpleNamespace(id=session["active"], owned=session["participants"])
        return None

    def shared_context_member(user=Depends(shared_context_identity)):
        if user is None:
            raise MemoryError("Join the workspace to start a chat", 401)
        return user

    def workspace_result(user, participant=None):
        return {
            "state": shared_context.snapshot(
                participant or (user.id if user else None), user.owned if user else []
            ),
            "user": participant or (user.id if user else None),
            "team_url": public_url.rstrip("/") + "/",
        }

    def owned_participant(body, user):
        participant = body.get("participant", user.id)
        if participant not in user.owned:
            raise MemoryError("This chat belongs to another browser", 403)
        return participant

    def participant_name(body):
        name = body.get("name")
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 40:
            raise MemoryError("Enter a name between 1 and 40 characters", 422)
        return name.strip()

    def reader(user_id: str | None = None, user=Depends(identity)):
        service.identities.bind(user, user_id)
        return user

    def incident_actor(
        request: Request,
        credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    ):
        # Bearer clients are always agents, even when a browser cookie is present.
        # They can contribute evidence but cannot confirm a human decision.
        if request.headers.get("authorization") is not None and credentials is None:
            raise MemoryError("A valid bearer token is required", 401)
        if credentials is not None:
            user = service.identities.authenticate(credentials.credentials)
            return {
                "id": user.id,
                "name": user.id,
                "kind": "agent",
                "can_write": user.role in {"owner", "editor"},
            }
        session = shared_context.session(request.cookies.get("memora_participant"))
        if session is None:
            raise MemoryError("Join the workspace to view incidents", 401)
        participant = session["active"]
        with shared_context.lock:
            name = shared_context.state["participants"].get(participant, {}).get("name")
        if name is None:
            raise MemoryError("Join the workspace to view incidents", 401)
        return {"id": participant, "name": name, "kind": "human", "can_write": True}

    def incident_writer(request: Request, actor=Depends(incident_actor)):
        # Local browser participation follows the chat workspace's session model.
        # Reject cross-origin browser writes; authenticated agent clients use bearer tokens.
        if actor["kind"] == "human":
            origin = request.headers.get("origin")
            allowed = {str(request.base_url).rstrip("/"), public_url.rstrip("/")}
            if origin is not None and origin not in allowed:
                raise MemoryError("Incident updates must come from this workspace", 403)
        if not actor["can_write"]:
            raise MemoryError("Viewer identities cannot contribute incident updates", 403)
        return actor

    @app.get("/")
    def dashboard():
        return FileResponse(static / "index.html")

    @app.get("/marketplace")
    def marketplace_page():
        return FileResponse(static / "marketplace.html")

    @app.get("/incidents")
    def incident_page():
        return FileResponse(static / "incidents.html")

    @app.get("/incidents/api/state")
    def incident_state(actor=Depends(incident_actor)):
        return {"incidents": incidents.list(), "actor": actor}

    @app.post("/incidents/api/incidents", status_code=201)
    def incident_create(
        body: IncidentCreate, background_tasks: BackgroundTasks, actor=Depends(incident_writer)
    ):
        incident = incidents.create(actor, body)
        run = incident_insights.prepare_related(actor, incident["id"])
        if run["candidates"] and shared_context.live:
            background_tasks.add_task(incident_insights.run_related, run)
            return {"incident": run["incident"]}
        return {"incident": incident_insights.run_related(run)}

    @app.post("/incidents/api/incidents/{incident_id}/related", status_code=202)
    def incident_related(
        incident_id: str, background_tasks: BackgroundTasks, actor=Depends(incident_writer)
    ):
        run = incident_insights.prepare_related(actor, incident_id)
        if run["candidates"] and shared_context.live:
            background_tasks.add_task(incident_insights.run_related, run)
            return {"incident": run["incident"]}
        return {"incident": incident_insights.run_related(run)}

    @app.get("/incidents/api/incidents/{incident_id}")
    def incident_get(incident_id: str, actor=Depends(incident_actor)):
        return {"incident": incidents.get(incident_id)}

    @app.post("/incidents/api/incidents/{incident_id}/updates", status_code=201)
    def incident_update(incident_id: str, body: IncidentUpdate, actor=Depends(incident_writer)):
        return {"incident": incidents.add_update(actor, incident_id, body)}

    @app.post("/incidents/api/incidents/{incident_id}/attempts", status_code=201)
    def incident_attempt(incident_id: str, body: FixAttemptInput, actor=Depends(incident_writer)):
        return {"incident": incidents.add_attempt(actor, incident_id, body)}

    @app.patch("/incidents/api/incidents/{incident_id}/attempts/{attempt_id}")
    def incident_attempt_result(
        incident_id: str,
        attempt_id: str,
        body: FixAttemptChange,
        actor=Depends(incident_writer),
    ):
        return {"incident": incidents.change_attempt(actor, incident_id, attempt_id, body)}

    @app.patch("/incidents/api/incidents/{incident_id}")
    def incident_change(incident_id: str, body: IncidentChange, actor=Depends(incident_writer)):
        return {"incident": incidents.change(actor, incident_id, body)}

    @app.post("/incidents/api/incidents/{incident_id}/updates/{update_id}/review")
    def incident_review(
        incident_id: str,
        update_id: str,
        body: HypothesisReview,
        actor=Depends(incident_writer),
    ):
        return {"incident": incidents.review(actor, incident_id, update_id, body)}

    @app.post("/incidents/api/incidents/{incident_id}/chat/stream")
    def incident_chat_stream(
        incident_id: str, body: IncidentChatInput, actor=Depends(incident_writer)
    ):
        run = incident_assistant.prepare(actor, incident_id, body)

        def events():
            for item in incident_assistant.events(run):
                yield f"data: {json.dumps(item, ensure_ascii=False)}\n\n"

        return StreamingResponse(
            events(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @app.get("/api")
    def index():
        return {
            "service": "Memora",
            "version": __version__,
            "status": "ok",
            "description": "Team chat workspace with a central shared-context graph, plus a memory API for integrations.",
            "health": "/health",
            "authentication": "Memory routes require an Authorization: Bearer <token> header.",
            "getting_started": {
                "incidents": "Open /incidents for the live software incident workspace.",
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

    @app.get("/shared-context")
    def shared_context_page():
        # Shared Context is now an authenticated tab in the main console.
        # Keep this URL as a friendly compatibility redirect instead of
        # exposing a second page with a separate token prompt.
        return RedirectResponse("/", status_code=307)

    @app.get("/shared-context/api/state")
    def shared_context_state(participant: str | None = None, user=Depends(shared_context_identity)):
        if participant and (user is None or participant not in user.owned):
            raise MemoryError("This chat belongs to another browser", 403)
        return workspace_result(user, participant)

    @app.post("/shared-context/api/join", status_code=201)
    def shared_context_join(body: dict, request: Request, response: Response):
        token, participant = shared_context.join(
            participant_name(body), request.cookies.get("memora_participant")
        )
        response.set_cookie(
            "memora_participant",
            token,
            httponly=True,
            samesite="lax",
            secure=request.url.scheme == "https",
            max_age=30 * 86400,
        )
        session = shared_context.session(token)
        return workspace_result(SimpleNamespace(id=participant, owned=session["participants"]))

    @app.post("/shared-context/api/select")
    def shared_context_select(body: dict, request: Request, user=Depends(shared_context_member)):
        participant = owned_participant(body, user)
        token = request.cookies.get("memora_participant")
        if token:
            shared_context.select(token, participant)
        return workspace_result(user, participant)

    @app.post("/shared-context/api/profile")
    def shared_context_profile(body: dict, user=Depends(shared_context_member)):
        participant = owned_participant(body, user)
        shared_context.rename(participant, participant_name(body))
        return workspace_result(user, participant)

    @app.post("/shared-context/api/toggle")
    def shared_context_toggle(request: dict, user=Depends(shared_context_member)):
        share = request.get("share")
        if not isinstance(share, bool):
            raise MemoryError("Expected a boolean share value", 422)
        participant = owned_participant(request, user)
        shared_context.toggle(participant, share)
        return workspace_result(user, participant)

    @app.post("/shared-context/api/chat/stream")
    def shared_context_chat_stream(request: dict, user=Depends(shared_context_member)):
        participant = owned_participant(request, user)
        prompt = request.get("prompt") if isinstance(request.get("prompt"), str) else ""
        prompt = prompt.strip()
        if not prompt:
            raise MemoryError("Message must not be empty", 422)
        if len(prompt) > 4000:
            raise MemoryError("Message is too long", 422)

        def events():
            try:
                for item in shared_context.chat_stream(participant, prompt):
                    if item["type"] == "done":
                        item["state"] = shared_context.snapshot(participant, user.owned)
                    yield f"data: {json.dumps(item, ensure_ascii=False)}\n\n"
            except (RuntimeError, TimeoutError) as exc:
                yield f"data: {json.dumps({'type': 'error', 'message': str(exc)})}\n\n"

        return StreamingResponse(
            events(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @app.post("/shared-context/api/chat")
    def shared_context_chat(request: dict, user=Depends(shared_context_member)):
        participant = owned_participant(request, user)
        prompt = request.get("prompt") if isinstance(request.get("prompt"), str) else ""
        prompt = prompt.strip()
        if not prompt:
            raise MemoryError("Prompt must not be empty", 422)
        if len(prompt) > 4000:
            raise MemoryError("Prompt is too long", 422)
        try:
            reply = shared_context.chat(participant, prompt)
        except RuntimeError as exc:
            raise MemoryError(str(exc), 502) from exc
        return {**workspace_result(user, participant), "reply": reply}

    @app.post("/shared-context/api/reset")
    def shared_context_reset(
        request: Request,
        response: Response,
        credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    ):
        local_demo = request.client is not None and request.client.host in {"127.0.0.1", "::1"}
        if not local_demo:
            if credentials is None:
                raise MemoryError("Workspace administrator access required", 401)
            user = service.identities.authenticate(credentials.credentials)
            if not service.identities.is_admin(user):
                raise MemoryError("Workspace administrator access required", 403)
        try:
            shared_context.reset()
        except RuntimeError as exc:
            raise MemoryError(str(exc), 409) from exc
        response.delete_cookie("memora_participant")
        return workspace_result(None)

    def wiki_reviewer(user=Depends(identity)):
        service.identities.require_admin(user)
        return user

    @app.get("/ktp", include_in_schema=False)
    def former_wiki():
        return RedirectResponse("/wiki/")

    @app.get("/wiki/{page:path}", include_in_schema=False)
    def codebase_wiki(page: str):
        name = page + "index.html" if not page or page.endswith("/") else page
        with ZipFile(Path(__file__).with_name("codebase_wiki.zip")) as archive:
            try:
                content = archive.read(name)
            except KeyError:
                if name + "/index.html" in archive.namelist():
                    return RedirectResponse("/wiki/" + name + "/")
                return Response(status_code=404)
        return Response(content, media_type=mimetypes.guess_type(name)[0])

    @app.get("/ktp/assistant")
    def ktp_page():
        return FileResponse(static / "ktp.html")

    @app.get("/ktp/api/state")
    def ktp_state(
        user=Depends(shared_context_identity),
        credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)] = None,
    ):
        reviewer = False
        if credentials:
            reviewer = service.identities.is_admin(
                service.identities.authenticate(credentials.credentials)
            )
        if user:
            ktp_wiki.capture()
        return {
            **ktp_wiki.snapshot(include_suggestions=user is not None),
            "joined": user is not None,
            "can_review": reviewer,
        }

    @app.post("/ktp/api/sync")
    def ktp_sync(user=Depends(wiki_reviewer)):
        ktp_wiki.sync()
        ktp_wiki.capture()
        return ktp_wiki.snapshot(include_suggestions=True)

    @app.post("/ktp/api/suggestions/{suggestion_id}/review")
    def ktp_review(suggestion_id: str, body: dict, user=Depends(wiki_reviewer)):
        if not isinstance(body.get("version"), int) or isinstance(body.get("version"), bool):
            raise MemoryError("A suggestion version is required", 422)
        return ktp_wiki.review(
            suggestion_id,
            body.get("action"),
            user.id,
            body["version"],
            body.get("content"),
            body.get("target"),
        )

    @app.post("/ktp/api/suggestions/{suggestion_id}/stage")
    def ktp_stage(suggestion_id: str, body: dict, user=Depends(wiki_reviewer)):
        if not isinstance(body.get("version"), int) or isinstance(body.get("version"), bool):
            raise MemoryError("A suggestion version is required", 422)
        return ktp_wiki.stage(suggestion_id, user.id, body["version"])

    @app.get("/ktp/api/suggestions/{suggestion_id}/export")
    def ktp_export(suggestion_id: str, user=Depends(wiki_reviewer)):
        return Response(
            ktp_wiki.export(suggestion_id),
            media_type="text/markdown",
            headers={"Content-Disposition": 'attachment; filename="ktp-wiki-update.md"'},
        )

    @app.post("/ktp/api/ask")
    def ktp_ask(body: dict):
        question = body.get("question")
        if not isinstance(question, str) or not 1 <= len(question.strip()) <= 2000:
            raise MemoryError("Enter a question between 1 and 2000 characters", 422)
        return ktp_wiki.answer(question.strip())

    @app.get("/shared-context/api/library")
    def conversation_library(query: str = "", user=Depends(shared_context_member)):
        return {
            "records": shared_context.library_list(user.owned, query),
            "collections": shared_context.library_collections(user.owned),
            "organization": shared_context.library_organization(user.owned),
            "bookmarks": shared_context.library_bookmarks(user.owned),
        }

    @app.get("/shared-context/api/library/trash")
    def conversation_trash(user=Depends(shared_context_member)):
        return {"entries": shared_context.library_trash(user.owned)}

    @app.post("/shared-context/api/library/move")
    def conversation_move(body: dict, user=Depends(shared_context_member)):
        feature_result(shared_context.library_move, body, user.owned)
        return {"ok": True}

    def feature_result(operation, *args):
        try:
            result = operation(*args)
        except ValueError as exc:
            raise MemoryError(str(exc), 422) from exc
        if result is None or result is False:
            raise MemoryError("Item not found or access denied", 404)
        return result

    @app.post("/shared-context/api/library/trash")
    def conversation_trash_change(body: dict, user=Depends(shared_context_member)):
        feature_result(shared_context.library_trash_change, body, user.id, user.owned)
        return {"ok": True}

    @app.get("/shared-context/api/library/collections/{folder_id}/overview")
    def folder_overview(folder_id: str, user=Depends(shared_context_member)):
        return {"overview": feature_result(shared_context.library_overview, folder_id, user.owned)}

    @app.post("/shared-context/api/library/collections/{folder_id}/overview")
    def folder_overview_edit(folder_id: str, body: dict, user=Depends(shared_context_member)):
        feature_result(shared_context.library_overview_edit, folder_id, body, user.id, user.owned)
        return {"ok": True}

    @app.get("/shared-context/api/library/{record_id}/history")
    def conversation_history(
        record_id: str, note_id: str = "", user=Depends(shared_context_member)
    ):
        return {
            "versions": feature_result(
                shared_context.library_history, record_id, user.owned, note_id
            )
        }

    @app.post("/shared-context/api/library/{record_id}/history")
    def conversation_history_restore(
        record_id: str, body: dict, user=Depends(shared_context_member)
    ):
        feature_result(shared_context.library_history_restore, record_id, body, user.id, user.owned)
        return {"ok": True}

    @app.post("/shared-context/api/library/{record_id}/bookmarks")
    def conversation_bookmark(record_id: str, body: dict, user=Depends(shared_context_member)):
        feature_result(shared_context.library_bookmark, record_id, body, user.id, user.owned)
        return {"ok": True}

    @app.post("/shared-context/api/library/collections", status_code=201)
    def conversation_collection_create(body: dict, user=Depends(shared_context_member)):
        try:
            collection_id = shared_context.library_collection_create(body, user.id, user.owned)
        except ValueError as exc:
            raise MemoryError(str(exc), 422) from exc
        return {"collection_id": collection_id}

    @app.post("/shared-context/api/library/collections/{collection_id}")
    def conversation_collection_change(
        collection_id: str, body: dict, user=Depends(shared_context_member)
    ):
        try:
            changed = shared_context.library_collection_change(collection_id, body, user.owned)
        except ValueError as exc:
            raise MemoryError(str(exc), 422) from exc
        if not changed:
            raise MemoryError("Collection or shared conversation not found", 404)
        return {"ok": True}

    @app.get("/shared-context/api/library/{record_id}")
    def conversation_library_read(record_id: str, user=Depends(shared_context_member)):
        record = shared_context.library_read(record_id, user.owned)
        if record is None:
            raise MemoryError("Conversation not found", 404)
        return {"record": record}

    @app.post("/shared-context/api/library", status_code=201)
    def conversation_library_save(body: dict, user=Depends(shared_context_member)):
        participant = owned_participant(body, user)
        try:
            record = shared_context.library_save(body, participant, user.owned)
        except ValueError as exc:
            raise MemoryError(str(exc), 422) from exc
        return {"record": record}

    @app.post("/shared-context/api/library/{record_id}")
    def conversation_library_edit(record_id: str, body: dict, user=Depends(shared_context_member)):
        try:
            record = shared_context.library_edit(record_id, body, user.owned)
        except ValueError as exc:
            raise MemoryError(str(exc), 422) from exc
        if record is None:
            raise MemoryError("Conversation not found", 404)
        return {"record": record}

    @app.post("/shared-context/api/library/{record_id}/notes")
    def conversation_note(record_id: str, body: dict, user=Depends(shared_context_member)):
        try:
            changed = shared_context.library_note(record_id, body, user.id, user.owned)
        except ValueError as exc:
            raise MemoryError(str(exc), 422) from exc
        if not changed:
            raise MemoryError("Conversation or editable note not found", 404)
        return {"ok": True}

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

    @app.post("/memory/query")
    def memory_query(request: MemoryQueryInput, user=Depends(identity)):
        return service.query(user, request)

    @app.post("/memory/propose", status_code=201)
    def memory_propose(request: MemoryProposalInput, user=Depends(identity)):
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

    @app.post("/memory/commit")
    def memory_commit(request: MemoryCommitInput, user=Depends(identity)):
        return service.resolve_conflict(
            user,
            request.event_id,
            request.perspective_id,
            request.reason,
            request.expected_version,
            request.evidence,
        )

    @app.post("/memory/diff")
    def memory_diff(request: MemoryDiffInput, user=Depends(identity)):
        return service.diff(user, request.event_id, request.from_version, request.to_version)

    @app.post("/memory/forget")
    def memory_forget(request: MemoryForgetInput, user=Depends(identity)):
        return service.forget(user, request.event_id)

    @app.get("/memory/branches")
    def memory_branches(user=Depends(identity)):
        return service.branches(user)

    @app.post("/memory/branch", status_code=201)
    def memory_branch(request: BranchCreateInput, user=Depends(identity)):
        return service.create_branch(user, request.name, request.from_commit)

    @app.post("/memory/graph/propose", status_code=201)
    def memory_graph_propose(request: ProposalCreateInput, user=Depends(identity)):
        if not request.branch_id:
            raise MemoryError("A branch_id is required for graph proposals", 422)
        return service.propose_graph(
            user, request.branch_id, request.base_head, request.operations, request.message
        )

    @app.post("/memory/graph/commit")
    def memory_graph_commit(request: CommitGraphInput, user=Depends(identity)):
        return service.commit_graph(
            user,
            request.branch_id,
            request.expected_head,
            request.operations,
            request.message,
            request.proposal_id,
        )

    @app.post("/memory/merge")
    def memory_merge(request: MergeInput, user=Depends(identity)):
        return service.merge_branches(
            user,
            request.source_branch,
            request.target_branch,
            request.expected_source_head,
            request.expected_target_head,
            request.message,
        )

    @app.post("/memory/revert")
    def memory_revert(request: RevertInput, user=Depends(identity)):
        return service.revert_graph(
            user, request.branch_id, request.commit_id, request.expected_head, request.message
        )

    @app.post("/memory/publish", status_code=201)
    def memory_publish(request: PublishInput, user=Depends(identity)):
        return service.publish_graph(
            user,
            request.branch_id,
            request.expected_head,
            request.content,
            request.access_rules,
            request.idempotency_key,
        )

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
