"""Run two actual MCP server processes against one local workspace."""

import argparse
import asyncio
import json
import os
import sys
from contextlib import AsyncExitStack
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def data(result):
    if result.isError:
        raise RuntimeError(str(result.content))
    return result.structuredContent.get("result", result.structuredContent)


async def demo(config_path: Path, data_path: Path):
    config = json.loads(config_path.read_text(encoding="utf-8"))
    users = [u for u in config["users"] if u.get("role", "editor") != "viewer"][:2]
    if len(users) != 2:
        raise ValueError("The demo requires two users who can write")
    async with AsyncExitStack() as stack:
        sessions = []
        for user in users:
            params = StdioServerParameters(
                command=sys.executable,
                args=[
                    "-m",
                    "memora",
                    "mcp",
                    "--config",
                    str(config_path.resolve()),
                    "--data-dir",
                    str(data_path.resolve()),
                ],
                env={**os.environ, "MEMORA_TOKEN": user["token"]},
            )
            read, write = await stack.enter_async_context(stdio_client(params))
            session = await stack.enter_async_context(ClientSession(read, write))
            await session.initialize()
            sessions.append(session)
        owner, editor = sessions
        private = data(
            await editor.call_tool(
                "store", {"content": "Private agent notes", "tags": ["demo-private"]}
            )
        )
        private_probe = await owner.call_tool("conflicts", {"event_id": private["id"]})
        event = data(
            await owner.call_tool(
                "store",
                {
                    "content": "User requested release report",
                    "context_tag": "shared",
                    "tags": ["demo", "release"],
                    "access_rules": {"owner": [users[0]["id"]], "editors": [users[1]["id"]]},
                },
            )
        )
        event_id = event["id"]
        variants = await asyncio.gather(
            owner.call_tool(
                "add_perspective",
                {"event_id": event_id, "interpretation": "Routine request", "confidence": 0.9},
            ),
            editor.call_tool(
                "add_perspective",
                {
                    "event_id": event_id,
                    "interpretation": "High-priority escalation",
                    "confidence": 0.7,
                },
            ),
        )
        first = data(variants[0])
        data(variants[1])
        result = data(
            await owner.call_tool(
                "resolve_conflict",
                {
                    "event_id": event_id,
                    "perspective_id": first["perspective_id"],
                    "reason": "Demo arbitration confirms routine request",
                    "expected_version": 3,
                },
            )
        )
        await owner.call_tool("retrieve", {"tag": "demo"})
        print(
            json.dumps(
                {
                    "agents": [u["id"] for u in users],
                    "shared_event": event_id,
                    "private_access_blocked": private_probe.isError,
                    "resolution": result,
                    "stats": data(await owner.call_tool("stats", {})),
                },
                indent=2,
            )
        )
        if not private_probe.isError:
            raise RuntimeError("Private event leaked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("memora.local.json"))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()
    asyncio.run(demo(args.config, args.data_dir))
