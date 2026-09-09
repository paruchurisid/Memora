"""Exercise two real stdio clients, then arbitrate through the console HTTP bridge."""

import argparse
import asyncio
import json
import os
import sys
from contextlib import AsyncExitStack
from pathlib import Path

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def data(result):
    if result.isError:
        raise RuntimeError(str(result.content))
    value = result.structuredContent
    return value.get("result", value)


async def demo(config_path, data_dir, url):
    users = [
        u
        for u in json.loads(config_path.read_text())["users"]
        if u.get("role", "editor") != "viewer" and not u.get("disabled")
    ][:2]
    if len(users) < 2:
        raise ValueError("Two active agents with write capability are required")
    async with AsyncExitStack() as stack:
        sessions = []
        for user in users:
            streams = await stack.enter_async_context(
                stdio_client(
                    StdioServerParameters(
                        command=sys.executable,
                        args=[
                            "-m",
                            "memora",
                            "mcp",
                            "--config",
                            str(config_path.resolve()),
                            "--data-dir",
                            str(data_dir.resolve()),
                        ],
                        env={**os.environ, "MEMORA_TOKEN": user["token"]},
                    )
                )
            )
            session = await stack.enter_async_context(ClientSession(*streams))
            await session.initialize()
            sessions.append(session)
        first, second = sessions
        private = data(
            await second.call_tool(
                "store",
                {
                    "content": "Private validation notes for the release",
                    "tags": ["buildout-private"],
                    "idempotency_key": "buildout-private-v1",
                },
            )
        )
        stored = data(
            await first.call_tool(
                "store",
                {
                    "content": "Release report requested for the shared workspace",
                    "context_tag": "shared",
                    "tags": ["buildout-demo", "release"],
                    "access_rules": {"owner": [users[0]["id"]], "editors": [users[1]["id"]]},
                    "sources": [
                        {
                            "kind": "task",
                            "reference": "buildout-demo",
                            "label": "Two-agent acceptance demonstration",
                        }
                    ],
                    "idempotency_key": "buildout-shared-v1",
                },
            )
        )
        event_id = stored["id"]
        variants = await asyncio.gather(
            first.call_tool(
                "add_perspective",
                {
                    "event_id": event_id,
                    "interpretation": "Routine scheduled report",
                    "confidence": 0.9,
                },
            ),
            second.call_tool(
                "add_perspective",
                {
                    "event_id": event_id,
                    "interpretation": "Urgent escalation before release",
                    "confidence": 0.7,
                },
            ),
        )
        winner = data(variants[0])["perspective_id"]
        data(variants[1])
        memories = data(await first.call_tool("retrieve", {"tag": "buildout-demo"}))
        current = next(event for event in memories if event["id"] == event_id)
        async with httpx.AsyncClient(
            base_url=url, timeout=120, headers={"Authorization": f"Bearer {users[0]['token']}"}
        ) as client:
            response = await client.post(
                "/console/call",
                json={
                    "name": "resolve_conflict",
                    "arguments": {
                        "event_id": event_id,
                        "perspective_id": winner,
                        "expected_version": current["version"],
                        "reason": "The task record confirms this is the scheduled release report",
                        "evidence": [
                            {
                                "kind": "task",
                                "reference": "buildout-demo",
                                "label": "Acceptance task",
                            }
                        ],
                    },
                },
            )
            response.raise_for_status()
            assert not response.json()["isError"]
            feed = (await client.get("/console/activity")).json()
            assert private["id"] not in json.dumps(feed)
            assert {users[0]["id"], users[1]["id"]}.issubset(
                {entry["user_id"] for entry in feed["items"]}
            )
            assert any(
                entry["transport"] == "console" and entry["tool"] == "resolve_conflict"
                for entry in feed["items"]
            )
            benchmarks = []
            for name in ("baseline", "semantic"):
                run = await client.post("/console/evaluations", params={"benchmark": name})
                run.raise_for_status()
                report = run.json()["report"]
                benchmarks.append(
                    {
                        "benchmark": name,
                        "recall": report["recall_accuracy"],
                        "privacy_leakage_pct": report["privacy_leakage_pct"],
                        "passed": report["passed"],
                    }
                )
            print(
                json.dumps(
                    {
                        "event_id": event_id,
                        "agents": [user["id"] for user in users],
                        "activity_calls": len(feed["items"]),
                        "private_result_hidden": True,
                        "resolved_via_console": True,
                        "benchmarks": benchmarks,
                    },
                    indent=2,
                )
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("memora.local.json"))
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    args = parser.parse_args()
    asyncio.run(demo(args.config, args.data_dir, args.url))
