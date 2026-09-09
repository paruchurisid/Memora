<p class="eyebrow">MEMORA / ENGINEERING HANDBOOK</p>

# Shared memory. Documented decisions.

Use this handbook to understand the code, connect agents, operate the service, and decide what to build next.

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

Memora {{ version }} provides event ACLs, perspective arbitration, revision history, provenance, lexical/semantic/hybrid retrieval, activity, agent administration, and labeled evaluations. The current workspace uses Neon PostgreSQL. Local JSON remains available for isolated work and compatibility.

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
