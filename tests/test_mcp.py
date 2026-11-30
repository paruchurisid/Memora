import asyncio
import json
import os
import sys
from contextlib import AsyncExitStack

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def structured(result):
    assert not result.isError, str(result.content)
    payload = result.structuredContent
    assert payload is not None
    return payload.get("result", payload)


@pytest.mark.anyio
async def test_two_real_mcp_agents_share_persisted_memory(tmp_path, identities):
    config = tmp_path / "identities.json"
    config.write_text(json.dumps({"users": [u.model_dump() for u in identities.users.values()]}))
    directory = tmp_path / "mcp-data"
    async with asyncio.timeout(60), AsyncExitStack() as stack:
        sessions = {}
        for name in ("alice", "bob"):
            params = StdioServerParameters(
                command=sys.executable,
                args=["-m", "memora", "mcp", "--config", str(config), "--data-dir", str(directory)],
                env={**os.environ, "MEMORA_TOKEN": identities.users[name].token},
            )
            read, write = await stack.enter_async_context(stdio_client(params))
            session = await stack.enter_async_context(ClientSession(read, write))
            await session.initialize()
            sessions[name] = session
        alice, bob = sessions["alice"], sessions["bob"]
        listed = await alice.list_tools()
        assert {
            "store",
            "retrieve",
            "list",
            "add_perspective",
            "conflicts",
            "resolve_conflict",
            "archive",
            "stats",
            "update_access",
            "add_sources",
            "history",
            "lifecycle",
            "activity",
            "memory.query",
            "memory.propose",
            "memory.diff",
            "memory.commit",
            "memory.forget",
            "memory.branch",
            "memory.merge",
            "memory.revert",
            "memory.publish",
            "incident.list",
            "incident.get",
            "incident.create",
            "incident.update",
            "incident.chat",
            "incident.catch_up",
            "incident.related",
            "incident.attempt",
            "incident.next_steps",
            "incident.compare_fix",
        } == {tool.name for tool in listed.tools}
        private = structured(await bob.call_tool("store", {"content": "Bob private secret"}))
        assert structured(await alice.call_tool("retrieve", {"query": "secret"})) == []
        denied = await alice.call_tool("conflicts", {"event_id": private["id"]})
        assert denied.isError
        event = structured(
            await alice.call_tool(
                "store",
                {
                    "content": "Release report",
                    "context_tag": "shared",
                    "tags": ["release"],
                    "access_rules": {"owner": ["alice"], "editors": ["bob"]},
                },
            )
        )
        event_id = event["id"]
        # Both independent server processes append to the same event concurrently.
        variants = await asyncio.gather(
            *[
                sessions[name].call_tool(
                    "add_perspective",
                    {"event_id": event_id, "interpretation": f"Interpretation from {name}"},
                )
                for name in ("alice", "bob")
            ]
        )
        assert {structured(v)["version"] for v in variants} == {2, 3}
        conflict = structured(await bob.call_tool("conflicts", {"event_id": event_id}))
        assert len(conflict["perspectives"]) == 2
        winner = conflict["perspectives"][0]["id"]
        resolved = structured(
            await alice.call_tool(
                "resolve_conflict",
                {
                    "event_id": event_id,
                    "perspective_id": winner,
                    "reason": "Logs confirm this interpretation",
                    "expected_version": 3,
                },
            )
        )
        assert resolved["version"] == 4
        assert (
            structured(await bob.call_tool("retrieve", {"tag": "release"}))[0][
                "resolved_perspective"
            ]
            == winner
        )
        # Concurrent creates must not overwrite one another's independent state snapshots.
        creates = await asyncio.gather(
            *[
                sessions[name].call_tool("store", {"content": f"{name} record {i}"})
                for i in range(5)
                for name in ("alice", "bob")
            ]
        )
        assert len({structured(result)["id"] for result in creates}) == 10
        assert len(structured(await alice.call_tool("list", {}))) == 6
        assert structured(await alice.call_tool("stats", {}))["privacy_leakage_pct"] == 0
    events = json.loads((directory / "events.json").read_text())
    assert len(events) == 12
    assert len(events[event_id]["perspectives"]) == 2
    assert events[event_id]["version"] == 4
    conflicts = json.loads((directory / "conflicts.json").read_text())
    assert len(conflicts[event_id]["resolutions"]) == 1
