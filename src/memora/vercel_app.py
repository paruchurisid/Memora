"""Vercel runtime factory; importing the build entrypoint never contacts a DB."""

import os
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI


def create_runtime_app():
    from .api import create_app
    from .cloud_state import PostgresIdentities, PostgresSharedContext, PostgresWiki
    from .models import Config
    from .postgres import PostgresStorage
    from .service import MemoryService

    dsn = os.environ.get("MEMORA_DATABASE_URL", "")
    seed = os.environ.get("MEMORA_IDENTITY_CONFIG", "")
    if not dsn or not seed:
        raise ValueError("Set MEMORA_DATABASE_URL and MEMORA_IDENTITY_CONFIG in Vercel")
    config = Config.model_validate_json(seed)
    if not config.users:
        raise ValueError("MEMORA_IDENTITY_CONFIG must contain at least one identity")
    hostname = os.environ.get("VERCEL_URL", "")
    if os.environ.get("VERCEL_ENV") == "production":
        hostname = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or hostname
    public_url = os.environ.get("MEMORA_PUBLIC_URL") or (f"https://{hostname}" if hostname else "")
    parsed = urlsplit(public_url)
    if parsed.scheme != "https" or not parsed.netloc or parsed.path not in ("", "/"):
        raise ValueError("Set MEMORA_PUBLIC_URL to the application's HTTPS origin")
    # Only caches live in /tmp; all authoritative state uses PostgreSQL.
    directory = Path("/tmp/memora")
    storage = PostgresStorage(dsn, directory)
    identities = PostgresIdentities(dsn, config)
    os.environ.setdefault("LLM_PROVIDER", "openai")
    context = PostgresSharedContext(dsn)
    wiki = PostgresWiki(dsn, directory / "ktp_wiki", context)
    # Repeating background loops cannot survive serverless instance suspension.
    # The existing review desk /ktp/api/sync endpoint refreshes the wiki on demand.
    os.environ["KTP_WIKI_SYNC_SECONDS"] = "0"
    return create_app(
        MemoryService(storage, identities), public_url.rstrip("/"), context=context, wiki=wiki
    )


def create_vercel_app():
    runtime = None

    @asynccontextmanager
    async def lifespan(app):
        nonlocal runtime
        # Keep blocking PostgreSQL initialization off the event loop.
        import asyncio

        runtime = await asyncio.to_thread(create_runtime_app)
        async with runtime.router.lifespan_context(runtime):
            yield
        runtime = None

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

    async def dispatch(scope, receive, send):
        if runtime is None:
            raise RuntimeError("Memora runtime has not started")
        await runtime(scope, receive, send)

    app.mount("/", dispatch)
    return app
