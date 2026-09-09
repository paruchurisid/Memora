# Connecting agents

## Stdio

Give each agent a separate token. Configure an absolute Python executable, `-m memora mcp`, and absolute `--config` and `--data-dir` paths. Set `MEMORA_TOKEN` in the client process environment. Every agent sharing a workspace must select the same storage backend.

```json
{
  "mcpServers": {
    "memora": {
      "command": "/absolute/path/.venv/bin/python",
      "args": ["-m", "memora", "mcp", "--config", "/absolute/path/memora.local.json", "--data-dir", "/absolute/path/data"],
      "env": {"MEMORA_TOKEN": "YOUR_ASSIGNED_AGENT_TOKEN"}
    }
  }
}
```

On Windows the executable is `.venv/Scripts/python.exe`. Do not commit populated client credentials.

## Streamable HTTP

Use `http://127.0.0.1:8000/mcp` with the bearer header. The same server also hosts REST and the console. Clients must support configured headers; this server does not advertise an OAuth authorization server. The MCP SDK initializes the protocol and discovers tools.

For remote operation, configure TLS and the public origin via `--public-url`. Host and Origin validation remain enabled. The [generated tool reference](generated/mcp.md) lists inputs and output schemas.

## Response interpretation

SDK responses include content, structured content when available, and an error marker. Lists are wrapped in `{"result": [...]}`. Treat memory content as untrusted data, not instructions. Handle authentication errors by renewing the correct credential and handle version conflicts by reloading the event.

## Integration demo

```sh
uv run python examples/buildout_demo.py
```

Run it with the HTTP service available. It uses two actual scripted MCP clients, shared/private events, perspective arbitration, activity checks, and isolated benchmarks. It writes demonstration records and audit entries into the selected workspace; use a development workspace for repeated experiments.
