# Start the shared workspace

Run Memora locally to chat with a model and share selected exchanges with your team.

## Prerequisites

Install uv and Ollama on the host that will run Memora. Start Ollama before downloading a model.

## Start Memora

1. Download the default model:

    ```sh
    ollama pull llama3.2:3b
    ```

2. From the project directory, install dependencies and start the server:

    ```sh
    uv sync --frozen
    uv run memora serve
    ```

3. Open `http://127.0.0.1:8000/` and choose a name to join.

## Share a conversation

Each browser owns its chats, and **Add chat** creates another named conversation. Turn on **Share notes** before sending a message to contribute to the team graph. The graph updates automatically, includes every participant, and supports member filtering and full note/source inspection. Notes are created from the exchange without a second model call. Ollama replies stream into the chat while generating.

Chat history, member names, and browser sessions are saved locally in `data/shared_context.json`. Each browser receives a session automatically when joining; no manual token configuration or online model API key is required. Other browsers can read shared notes and the team graph, but cannot read or write your private chats. Global reset is an authenticated administrator operation.

The **Share notes** switch defaults to **Off** for each new chat. **On** publishes a note from each new message and reply; **Off** keeps new exchanges private. The setting must finish saving before sending, and stays fixed during a reply. Previously shared notes remain visible when you switch off. Shared replies exclude earlier private exchanges from their model context, while private replies can still use your own chat history. Turning sharing on does not publish earlier private messages.

## Join from eight browsers or devices

Keep one Memora server running on the team's trusted local network:

```sh
uv run memora serve --host 0.0.0.0 --public-url http://YOUR-LAN-IP:8000
```

Replace `YOUR-LAN-IP` with the server computer's network address. **Invite team** copies that address, and every teammate opens it and chooses a name. Different browsers have separate identities; tabs in the same browser can switch between its owned chats. A localhost address only reaches the computer on which that browser runs. All participants feed one shared graph and use the same Ollama instance. This demo has one team workspace per server; use one server process for its JSON persistence.

## Developer interfaces

To use the authenticated memory API or MCP tools, initialize identities before starting:

```sh
uv sync --frozen --extra dev --extra docs
uv run memora init
uv run memora serve
```

The token configuration is for the developer/API tools, not for the team workspace.

## Existing configured workspace

Skip `init`. `memora serve` reads the existing identity file and active backend selection. Database selection is explicit `--database-url`, then `MEMORA_DATABASE_URL`, then `data/runtime.json`, otherwise JSON. The currently configured workspace uses Neon, so it needs network access but does not need the old local PostgreSQL process.

Do not use production credentials for automated tests. The test suite constructs isolated workspaces; PostgreSQL integration uses disposable databases.

## Prepare semantic retrieval

```sh
uv run memora prepare-search
```

First use downloads the local embedding model. Memories are not sent to a model service. Warm lexical requests do not require model initialization.

## Run the documentation platform

```sh
uv run --extra docs mkdocs serve --dev-addr 127.0.0.1:8001
```

The docs server is separate from port 8000 and remains usable when the Memora API is stopped. The development server is for local use. [Use the protected container for deployment](deployment.md).
