# Telegram bot for Memora

Messages you on Telegram when teammates add new ideas to the shared context, gives on-demand digests, and lets you chat with the local model.

```
Telegram  <── polls ──  bot.py  ── localhost ──>  Memora (:8000)  +  Ollama (:11434)
```

The bot only makes outbound connections. Nothing listens on a port, so there's no tunnel and no webhook.

## Setup

1. Put this folder at `examples/telegram_bot/` in the Memora repo.
2. Add these lines to the repo's `.env`:

   ```
   TELEGRAM_BOT_TOKEN=token-from-BotFather
   MEMORA_TOKEN=token-of-a-user-in-memora.local.json
   TELEGRAM_ALLOWED_IDS=
   NOTIFY_SKIP_NAMES=
   ```

   For `MEMORA_TOKEN`, open `memora.local.json`, find a user with role `owner` or `editor` (e.g. `agent_1`), and copy its `token`.

3. Start Memora in one terminal: `uv run memora serve`
4. Start the bot in a second terminal: `uv run python examples/telegram_bot/bot.py`
5. Message your bot on Telegram. It ignores you at first and logs your numeric Telegram ID. Add that number to `TELEGRAM_ALLOWED_IDS` (comma-separate several people), then restart the bot.

## What it does

- **Notifications.** Every minute it reads the shared-context workspace (read-only, without joining it). When new shared notes appear, the local model condenses them into a short "what's new, and who said it" message, sent to everyone in `TELEGRAM_ALLOWED_IDS`. The first run marks existing notes as seen, and progress is saved in `data/telegram_bot_state.json`, so restarts don't resend.
- **`/summary`** gives a digest of the current shared context.
- **Anything else** is a chat with the local model. Chat history is stored as `private` events in Memora's memory API, tagged `telegram` and `tg-chat-<id>`.

## Options (`.env`)

| Variable | Default | Purpose |
|---|---|---|
| `NOTIFY_SKIP_NAMES` | empty | Workspace names whose notes don't trigger notifications, e.g. `Darren`. Empty means every note notifies (useful when testing alone). |
| `NOTIFY_INTERVAL_SECONDS` | `60` | How often to check for new notes (minimum 15) |
| `OLLAMA_MODEL` | `llama3.2:3b` | Model used for summaries and replies |
| `MEMORA_URL` | `http://127.0.0.1:8000` | Memora server |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Ollama server |

## Limits

- Only notes created with **Share notes** turned on in the workspace count as shared context.
- Text only; photos and voice notes get a "text only" reply.
- Messages are processed one at a time, so replies queue while the model is busy.
