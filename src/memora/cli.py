import argparse
import json
import os
import secrets
import sys
from pathlib import Path

from .auth import IdentityRegistry, MemoryError
from .evaluation import evaluate
from .service import MemoryService
from .storage import JsonStorage, StorageError


def main():
    parser = argparse.ArgumentParser(description="Memora shared memory server and evaluator")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Create a local identity configuration with random tokens")
    init.add_argument("--config", default="memora.local.json")
    for name in ("serve", "mcp", "stats"):
        command = sub.add_parser(name)
        command.add_argument("--config", default=os.getenv("MEMORA_CONFIG", "memora.local.json"))
        command.add_argument("--data-dir", default=os.getenv("MEMORA_DATA_DIR", "data"))
        if name == "serve":
            command.add_argument("--host", default="127.0.0.1")
            command.add_argument("--port", default=8000, type=int)
    evaluation = sub.add_parser("evaluate", help="Run labeled evaluation in a disposable workspace")
    evaluation.add_argument("--fixture")
    evaluation.add_argument(
        "--predictions", help="Optional JSON mapping query IDs to fixture event keys"
    )
    evaluation.add_argument("--output")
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
            report = evaluate(args.fixture, args.predictions)
            output = json.dumps(report, indent=2)
            if args.output:
                Path(args.output).write_text(output + "\n", encoding="utf-8")
            print(output)
            if not report["passed"]:
                raise SystemExit(1)
            return
        identities = IdentityRegistry.from_file(args.config)
        service = MemoryService(JsonStorage(args.data_dir), identities)
        if args.command == "serve":
            import uvicorn

            from .api import create_app

            uvicorn.run(create_app(service), host=args.host, port=args.port)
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
