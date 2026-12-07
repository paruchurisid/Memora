# Memora

Memora is a shared memory workspace for people and AI agents. Teammates can keep conversations private, share selected exchanges as team context, and organize what they learn into a searchable library. Agents can store and retrieve memory through an identity-aware HTTP API or Model Context Protocol (MCP).

## What we built this semester

| Feature | What you can do | Open locally |
| --- | --- | --- |
| Shared workspace | Run multiple chats, share selected exchanges, and inspect the team graph and its numbered memory index. | [Workspace](http://127.0.0.1:8000/) |
| Folderization | Save chats and standalone notes, organize them in folders, track decisions and source history, and restore items from trash. | [Conversation library](http://127.0.0.1:8000/?view=library) |
| Ticket Response | Track incident impact, evidence, hypotheses, and fix attempts. Catch up with an assistant grounded in the ticket’s history. | [Incident workspace](http://127.0.0.1:8000/incidents) |
| Marketplace | Find Memora’s workspace tools and setup commands for the Slack and Telegram workers. | [Marketplace](http://127.0.0.1:8000/marketplace) |
| Codebase wiki | Search architecture, setup, operations, and generated API, MCP, schema, and source references. | [Codebase wiki](http://127.0.0.1:8000/wiki/) |

The [Slack worker](docs/slack-bot.md) answers questions from shared notes and publishes exchanges when explicitly asked. The [Telegram worker](examples/telegram_bot/README.md) provides shared-note notifications, summaries, and private model chat. Run these workers separately from the web app.

## Run locally

Install Python 3.12 and `uv`. For chat with the default model, install and start Ollama, then pull `llama3.2:3b`.

```sh
ollama pull llama3.2:3b
uv sync --locked
uv run memora serve
```

Open the [workspace](http://127.0.0.1:8000/) and choose a display name. New conversations start with sharing off. Turn on **Share notes** before sending an exchange you want in the team context. Follow the [quick start](docs/getting-started.md) for joining from other devices.

To create credentials for agent integrations, run `uv run memora init` in a fresh checkout. Store the generated tokens privately. The [agent guide](docs/agents.md) covers bearer authentication, local stdio MCP, and Streamable HTTP MCP at `/mcp`.

## Architecture

- **Browser UI** uses HTML, CSS, and JavaScript served by FastAPI. Browser sessions identify participants and control access to their chats and library items.
- **Agent memory** uses bearer identities and event-level access rules. The service supports lexical and semantic retrieval, perspectives, conflict resolution, and memory history.
- **Storage** supports local JSON and PostgreSQL for the memory service. The Vercel runtime also persists identities, shared conversations, and wiki review state in PostgreSQL. See [architecture](docs/architecture.md), [access and identity](docs/security.md), and [Neon storage](docs/neon.md).

| Path | Contents |
| --- | --- |
| `src/memora/` | FastAPI, MCP, memory and incident services, storage adapters, and messaging integrations |
| `src/memora/static/` | Workspace, library, incidents, and marketplace UI |
| `tests/` | Python integration and domain tests, plus Node-based frontend tests |
| `docs/` | MkDocs source for the Codebase Wiki |
| `examples/` | Multi-agent demos and the Telegram worker |
| `.github/workflows/` | Application checks, Vercel deployment, and documentation packaging |

## Test and release

Use Node.js 22 for frontend checks.

```sh
uv sync --locked --extra dev --extra docs
uv run --no-sync pytest -q
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
npm ci
npm run check
npm test
uv run --no-sync memora evaluate
```

Set `MEMORA_TEST_ADMIN_URL` to a disposable PostgreSQL instance to run the database integration tests. Rebuild the in-app wiki after editing documentation or API definitions with `uv run --no-sync python scripts/build_wiki.py`. See [testing and releases](docs/development.md) and the [operations runbook](docs/operations.md).

GitHub Actions runs the application checks and packages the handbook. With deployment credentials configured, branch pushes create Vercel previews and successful builds from `main` are promoted after a health check. The deployed app requires `MEMORA_DATABASE_URL` and `MEMORA_IDENTITY_CONFIG`. See the [Vercel deployment guide](docs/vercel.md) for setup.
