<p class="eyebrow">MEMORA / ENGINEERING HANDBOOK</p>

# Shared chats. Connected context.

Memora brings two independent conversations together through notes people choose to share. The workspace runs with a local Ollama model and shows those relationships in a live graph. Use this handbook for setup, integrations, operations, and implementation details.

<div class="overview-grid" markdown>

<div markdown>
### Build next
The proposed backlog has **{{ open_items }} open items**: {{ p0 }} P0, {{ p1 }} P1, and {{ p2 }} P2. Each has a completion criterion and dependencies.

[Open the build tally →](generated/backlog.md)
</div>

<div markdown>
### Integrate an agent
Memora exposes **{{ mcp_tools }} MCP tools**, plus HTTP routes, with identity-bound access and persistent activity.

[Read the MCP reference →](generated/mcp.md)
</div>

<div markdown>
### Understand the code
Follow a request from transport authentication through memory policy to JSON or PostgreSQL storage.

[Explore the architecture →](architecture.md)
</div>

<div markdown>
### Ship these docs separately
Build a static artifact from this repository and serve it behind an access gate, independently of Memora.

[Deployment instructions →](deployment.md)
</div>

## Current implementation

Memora {{ version }} provides the two-chat shared workspace, directed context graph, Ollama streaming, local chat persistence, plus the authenticated memory API, MCP tools, event ACLs, retrieval, and evaluations. The shared workspace data is local; the integration backend can use the configured JSON or PostgreSQL storage.

The service remains a single-workspace implementation. Human sign-in, scoped/hashed credentials, large-scale database queries, and automated recovery are proposed work—not existing capabilities. [See the security boundary](security.md).

## Find your starting point

| Task | Read |
| --- | --- |
| Run a fresh development environment | [Quick start](getting-started.md) |
| Find the implementation of a method | [Generated code map](generated/code-map.md) |
| Understand conflicting memories | [Memory model](memory-model.md) |
| Diagnose an operational problem | [Runbook](operations.md) |
| Learn what changed | [Changelog](changelog.md) |
| Update this handbook with a code change | [Contribution workflow](contributing.md) |

This site contains engineering documentation and illustrative examples. It does not load live memories, credentials, or user records. Generated pages identify the source version and fingerprint used to build them.
