import argparse
import json
import os
import secrets
import sys
from pathlib import Path

from .auth import IdentityRegistry, MemoryError
from .evaluation import evaluate
from .postgres import PostgresStorage, export_backup, import_backup
from .runtime import create_storage
from .service import MemoryService
from .storage import JsonStorage, StorageError


def main():
    parser = argparse.ArgumentParser(description="Memora shared memory server and evaluator")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Create a local identity configuration with random tokens")
    init.add_argument("--config", default="memora.local.json")
    for name in (
        "serve",
        "mcp",
        "stats",
        "backup",
        "restore",
        "migrate",
        "prepare-search",
        "ktp-sync",
    ):
        command = sub.add_parser(name)
        command.add_argument("--config", default=os.getenv("MEMORA_CONFIG", "memora.local.json"))
        command.add_argument("--data-dir", default=os.getenv("MEMORA_DATA_DIR", "data"))
        command.add_argument("--database-url", default=os.getenv("MEMORA_DATABASE_URL"))
        if name == "backup":
            command.add_argument("--output", required=True)
        if name == "restore":
            command.add_argument("--input", required=True)
        if name == "migrate":
            command.add_argument("--backup", required=True)
        if name == "serve":
            command.add_argument("--host", default="127.0.0.1")
            command.add_argument("--port", default=8000, type=int)
            command.add_argument(
                "--public-url", default=os.getenv("MEMORA_PUBLIC_URL", "http://127.0.0.1:8000")
            )
    evaluation = sub.add_parser("evaluate", help="Run labeled evaluation in a disposable workspace")
    evaluation.add_argument("--fixture")
    evaluation.add_argument(
        "--predictions", help="Optional JSON mapping query IDs to fixture event keys"
    )
    evaluation.add_argument("--output")
    evaluation.add_argument("--mode", choices=["lexical", "semantic", "hybrid"], default="lexical")
    evaluation.add_argument(
        "--model-dir", default="data/models", help="Local embedding model cache"
    )
    args = parser.parse_args()
    try:
        if args.command == "init":
            path = Path(args.config)
            config = {
                "users": [
                    {
                        "id": "agent_1",
                        "role": "owner",
                        "teams": ["research"],
                        "token": secrets.token_urlsafe(32),
                    },
                    {
                        "id": "agent_2",
                        "role": "editor",
                        "teams": ["research"],
                        "token": secrets.token_urlsafe(32),
                    },
                    {
                        "id": "viewer",
                        "role": "viewer",
                        "teams": ["research"],
                        "token": secrets.token_urlsafe(32),
                    },
                ]
            }
            with path.open("x", encoding="utf-8") as stream:
                json.dump(config, stream, indent=2)
            print(f"Created {path.resolve()}. Tokens are stored in this file.")
            return
        if args.command == "evaluate":
            from .search import SemanticSearch

            report = evaluate(
                args.fixture,
                args.predictions,
                search_mode=args.mode,
                semantic_search=SemanticSearch(Path(args.model_dir)),
            )
            output = json.dumps(report, indent=2)
            if args.output:
                Path(args.output).write_text(output + "\n", encoding="utf-8")
            print(output)
            if not report["passed"]:
                raise SystemExit(1)
            return
        if args.command == "migrate":
            if not args.database_url:
                raise ValueError("Set MEMORA_DATABASE_URL or --database-url for migration")
            source = JsonStorage(args.data_dir)
            export_backup(source, args.backup)
            target = PostgresStorage(args.database_url, args.data_dir)
            count = import_backup(target, args.backup)
            source._atomic_write(
                Path(args.data_dir) / "runtime.json",
                {"backend": "postgres", "database_url": args.database_url},
            )
            print(f"Migrated {count} events. Local processes will use PostgreSQL after restart.")
            return
        storage = create_storage(args.data_dir, args.database_url)
        if args.command == "backup":
            print(export_backup(storage, args.output))
            return
        if args.command == "restore":
            print(f"Restored {import_backup(storage, args.input)} events")
            return
        identities = IdentityRegistry.from_file(args.config)
        service = MemoryService(storage, identities)
        if args.command == "ktp-sync":
            from .ktp_wiki import KtpWiki
            from .shared_context import SharedContext

            wiki = KtpWiki(
                storage.directory / "ktp_wiki",
                SharedContext(storage.directory / "shared_context.json"),
            )
            state = wiki.sync()
            wiki.capture()
            wiki.search.scores("KTP", ["Kappa Theta Pi chapter playbook"])
            print(
                f"KTP wiki synced: {state['page_count']} pages, {state['section_count']} sections; semantic model ready"
            )
            return
        if args.command == "prepare-search":
            service.search.scores("memory", ["A shared memory"])
            print(f"Local semantic model ready: {service.search.model_name}")
            return
        if args.command == "serve":
            import uvicorn

            from .api import create_app

            uvicorn.run(create_app(service, args.public_url), host=args.host, port=args.port)
            return
        user = identities.authenticate(os.getenv("MEMORA_TOKEN", ""))
        if args.command == "stats":
            print(json.dumps(service.stats(user), indent=2))
        else:
            from .mcp_server import create_mcp

            create_mcp(service, user).run(transport="stdio")
    except (MemoryError, StorageError, OSError, ValueError) as exc:
        print(f"memora: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
