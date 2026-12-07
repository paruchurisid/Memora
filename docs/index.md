---
hide:
  - navigation
  - toc
---

# Memora documentation

<label class="docs-search" for="__search">Search the Memora wiki <span aria-hidden="true">⌕</span></label>

[Quick start](getting-started.md) · [HTTP API](generated/http.md) · [MCP tools](generated/mcp.md) · [Code map](generated/code-map.md)

## Browse by topic

<div class="docs-topics" markdown>

- **[Use Memora](workspace.md)**  
  Start a conversation, organize shared notes in folders, or investigate a ticket.
- **[Integrate with Memora](agents.md)**  
  Connect an agent using MCP, call the HTTP API, or run the Slack worker.
- **[Administer Memora](operations.md)**  
  Configure storage, back up a workspace, and diagnose service errors.
- **[Develop Memora](architecture.md)**  
  Trace a request through the service, find its implementation, and test a change.

</div>

## Get started

1. [Start a local workspace](getting-started.md) and join it in your browser.
2. [Explore the workspace and marketplace](workspace.md) to find the tools your team uses.
3. [Review access and identity](security.md) before sharing data with other users or agents.

## Implementation reference

Memora {{ version }} exposes {{ mcp_tools }} MCP tools. Use the [data schemas](generated/schemas.md) to inspect their inputs and the [memory model](memory-model.md) to understand how stored events change over time. For planned changes and release history, see the [build tally](generated/backlog.md) and [changelog](changelog.md).
