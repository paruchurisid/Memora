# Telegram bot for Memora

Messages you on Telegram when teammates add new ideas to the shared context, tells you when a teammate's note answers a question you were stuck on, points out when two teammates are working on related things at the same time, and lets you chat with the local model.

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

3. Download the local embedding model once: `uv run memora prepare-search`. Without it the bot still runs, but question matching falls back to keywords and the "already answered" hint is off.
4. Start Memora in one terminal: `uv run memora serve`
5. Start the bot in a second terminal: `uv run python examples/telegram_bot/bot.py`
   The startup log says `Embedding features ON` or `OFF`.
6. Message your bot on Telegram. It ignores you at first and logs your numeric Telegram ID. Add that number to `TELEGRAM_ALLOWED_IDS` (comma-separate several people), then restart the bot.

## What it does

- **Notifications.** Every minute it reads the shared-context workspace (read-only, without joining it). New shared notes are sent verbatim to everyone in `TELEGRAM_ALLOWED_IDS`, so nothing is invented. The first run marks existing notes as seen, and progress is saved in `data/telegram_bot_state.json`, so restarts don't resend.
- **Unblock.** The bot keeps a list of questions you asked that look unresolved. When a teammate later shares a note that answers one, you get a 💡 message quoting it, and the question is marked resolved. `/questions` lists what it's tracking; `/resolved <id>` closes one by hand.
- **"Already answered" hint.** When you ask something, the bot first compares it with the existing shared notes. If one already covers it, you get a 🔎 hint quoting that note before the normal reply.
- **Collision alerts.** Every minute the bot also looks at what each workspace member typed in the last 30 minutes with **Share notes** on. Private messages are never read, so the alert follows the same toggle as the rest of Memora. When two people's messages are close in meaning, everyone in `TELEGRAM_ALLOWED_IDS` gets a 👥 message naming both people and quoting the two messages that matched. Each pair is announced once, then again only after a two-hour cooldown (state in `data/collision_state.json`). This reads the server's `data/shared_context.json` directly, so the bot must run on the same machine as `memora serve`. Chats with the Telegram bot itself are not compared.
- **`/summary`** gives a digest of the current shared context.
- **Anything else** is a chat with the local model. Chat history is stored as `private` events in Memora's memory API, tagged `telegram` and `tg-chat-<id>`.

## How matching works

Unblock and the hint compare meaning, not keywords. Each question and note is turned into a vector by Memora's local embedding model (`BAAI/bge-small-en-v1.5` via `memora.search.SemanticSearch`), and pairs are compared by cosine similarity. A score at or above the threshold counts as a match. The local chat model is not asked to judge matches unless you turn that on, because a 3B model is less reliable than the embedder at this.

Open questions are extracted from your recent messages by the local model; that step is the least reliable part with a 3B model. Small models often list the same question twice in different words, so a new question that is nearly identical to one already tracked is dropped. When one note answers several of your questions, you get a single message listing them. The unblock state lives in `data/unblock_state.json`. Embeddings are computed in memory; no database is required.

Each match decision is logged with its score, for example:

```
unblock: q1 vs note 15  sim=0.611 >= min 0.55  -> MATCH
ask-time: best note 4  sim=0.842 >= min 0.62  -> HINT
```

For collision alerts, each pair of people is scored by its single closest pair of messages, compared in both directions and averaged. That way one strong overlap is enough, even if someone also chatted about other things.

```
collision: Omar vs Priya  sim=0.865 >= min 0.63  -> ALERT
collision: Nick vs Sam  sim=0.428 < min 0.63  -> no alert
```

The collision threshold was tuned on 72 hand-written pairs of people (24 doing the same task, 24 working in the same area on different tasks, 24 doing unrelated things), written in three different styles. At 0.63 it flagged 23 of 24 same-task pairs, 11 of 24 same-area pairs, and 0 of 24 unrelated pairs; the highest unrelated pair scored 0.585. The embedder sees topic rather than task, so the alert says "related things", not "duplicate work".

Use these lines to tune the thresholds for your team's notes.

## Options (`.env`)

| Variable | Default | Purpose |
|---|---|---|
| `NOTIFY_SKIP_NAMES` | empty | Workspace names whose notes don't trigger notifications or unblock matches, e.g. `Darren`. Empty means every note counts (useful when testing alone). |
| `NOTIFY_INTERVAL_SECONDS` | `60` | How often to check for new notes (minimum 15) |
| `OLLAMA_MODEL` | `llama3.2:3b` | Model used for chat, summaries, and question extraction |
| `MEMORA_URL` | `http://127.0.0.1:8000` | Memora server |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Ollama server |
| `UNBLOCK_REFRESH_EVERY` | `3` | Messages buffered before open questions are re-extracted (`1` is handy for testing) |
| `UNBLOCK_MIN_SIM` | `0.55` | Similarity at or above which a note counts as answering a question |
| `UNBLOCK_EMBED_JUDGE` | `0` | `1` also asks the local model to confirm matches scoring between `UNBLOCK_MIN_SIM` and `UNBLOCK_STRONG_SIM` |
| `UNBLOCK_STRONG_SIM` | `0.72` | Upper bound of the band the local model judges (only with `UNBLOCK_EMBED_JUDGE=1`) |
| `UNBLOCK_DUP_SIM` | `0.90` | A new question at least this similar to one already tracked is treated as a duplicate |
| `ASK_TIME_MIN_SIM` | `0.62` | Similarity at or above which the "already answered" hint is shown |
| `COLLISION_ALERTS` | `1` | `0` turns collision alerts off |
| `COLLISION_MIN_SIM` | `0.63` | Similarity at or above which two people count as working on related things |
| `COLLISION_WINDOW_MINUTES` | `30` | Only messages from this recent window are compared |
| `COLLISION_MAX_MESSAGES` | `5` | Latest messages per person that are compared |
| `COLLISION_COOLDOWN_MINUTES` | `120` | Minimum time before the same pair is announced again |
| `COLLISION_SOURCE` | `<MEMORA_DATA_DIR>/shared_context.json` | Workspace file to read, if the server stores it elsewhere |
| `MEMORA_DATA_DIR` / `MEMORA_MODEL_DIR` | `data` / `data/models` | Where the embedding model is cached |

## Limits

- Only notes created with **Share notes** turned on in the workspace count as shared context.
- Similarity matches topic, not intent: a note on the same subject that doesn't actually answer the question can still score as a match. Raising the threshold trades fewer false pings for more missed answers.
- Questions that differ only by an opposite word, such as "enable" and "disable", look alike to the embedder and can be merged into one tracked question.
- Unblock only checks notes shared after a question is tracked; older notes are covered by the hint.
- Text only; photos and voice notes get a "text only" reply.
- Messages are processed one at a time, so replies queue while the model is busy.
- Collision alerts can fire for two people in the same area who are doing different tasks (about half the time in testing). Raise `COLLISION_MIN_SIM` for fewer alerts.
- Collision alerts only see messages sent with Share notes on, so two people chatting privately about the same thing won't be flagged.
