import asyncio
import os
import socket
import subprocess
import sys

import httpx
import pytest
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


@pytest.mark.anyio
async def test_authenticated_remote_mcp_and_revocation(tmp_path, identities):
    config = tmp_path / "config.json"
    config.write_text(identities.config.model_dump_json())
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    environment = {key: value for key, value in os.environ.items() if key != "MEMORA_DATABASE_URL"}
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "memora",
            "serve",
            "--config",
            str(config),
            "--data-dir",
            str(tmp_path / "remote"),
            "--port",
            str(port),
            "--public-url",
            base,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=environment,
    )
    try:
        async with httpx.AsyncClient() as http:
            for _ in range(100):
                try:
                    if (await http.get(base + "/health")).status_code == 200:
                        break
                except httpx.TransportError:
                    pass
                await asyncio.sleep(0.1)
            else:
                pytest.fail("Remote server did not start")
            assert (await http.post(base + "/mcp", json={})).status_code == 401
            alice = {"Authorization": f"Bearer {identities.users['alice'].token}"}
            bob = {"Authorization": f"Bearer {identities.users['bob'].token}"}
            invalid_origin = await http.post(
                base + "/mcp",
                headers={
                    **alice,
                    "Origin": "https://evil.example",
                    "Accept": "application/json, text/event-stream",
                },
                json={},
            )
            assert invalid_origin.status_code == 403
            async with (
                streamablehttp_client(base + "/mcp", headers=bob) as (read, write, _),
                ClientSession(read, write) as session,
            ):
                await session.initialize()
                tools = {tool.name for tool in (await session.list_tools()).tools}
                assert {
                    "memory.query",
                    "memory.propose",
                    "memory.diff",
                    "memory.commit",
                    "memory.forget",
                    "memory.branch",
                    "memory.merge",
                    "memory.revert",
                    "memory.publish",
                } <= tools
                stored = await session.call_tool("store", {"content": "Remote private memory"})
                assert not stored.isError
                event_id = stored.structuredContent["id"]
                # HTTP token identity is propagated to the actual SDK handler.
                listing = await session.call_tool("list", {})
                assert listing.structuredContent["result"][0]["created_by"] == "bob"
                assert (await http.get(base + "/memory/list", headers=alice)).json() == []
                traces = (await http.get(base + "/console/activity", headers=bob)).json()["items"]
                assert any(
                    entry["transport"] == "http-mcp" and event_id in entry["event_ids"]
                    for entry in traces
                )
                rotated = await http.post(base + "/console/agents/bob/rotate", headers=alice)
                assert rotated.status_code == 200
                assert (await http.post(base + "/mcp", headers=bob, json={})).status_code == 401
    finally:
        process.terminate()
        process.wait(timeout=10)
