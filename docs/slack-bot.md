# Slack shared-note worker

The Slack demo uses Socket Mode. The Slack app alone cannot answer messages: a
worker must stay connected using its existing app-level and bot tokens. The
replacement worker is in `src/memora/slack_bot.py`.

Install and start it from the repository root:

```sh
uv sync --frozen --extra slack
ollama pull qwen3.5:2b
uv run --extra slack python -m memora.slack_bot
```

Set `SLACK_APP_TOKEN` and `SLACK_BOT_TOKEN` in the worker environment. Alternatively,
pass `--credentials .env.slack` pointing to an owner-only JSON object containing
those two keys. That local file is ignored by Git. Never commit credentials.
The existing Slack app needs Socket Mode enabled, `app_mention` and `message.im`
subscriptions, and its existing `app_mentions:read`, `chat:write`, `im:history`,
and `im:write` scopes. The worker does not request new permissions.

Use `@Memora <question>` for a model answer, or `@Memora share <question>` to save
the question and its AI-generated answer to the whole Slack workspace. The bot
acknowledges immediately and generates the answer in the background. Sharing
also applies when issued from a DM. Ordinary questions and private chat history
are not published as shared notes. Questions use relevant shared notes with
source and author links, plus general model knowledge when needed. Note matching
is lexical, so use distinctive words from the note. Generated answers are labeled
and are not independently verified.
`@Memora status` reports that the worker is connected.

Answers run locally through Ollama; no cloud model key is needed. The defaults
are `SLACK_LLM_MODEL=qwen3.5:2b` and
`SLACK_OLLAMA_URL=http://127.0.0.1:11434`. The model stays loaded for 24 hours,
uses a 2,048-token context, and generates concise answers without a second
summarization call. Two background workers process questions; answers are cached
by question and shared context. Model generation does not block Slack reception
or acknowledgments. Deliveries to different channels proceed concurrently.

Notes and pending replies persist in `data/slack/notes.sqlite3`, independently
of the web demo. They are scoped to the authenticated workspace. Repeated Slack
events do not duplicate notes; failed deliveries remain queued for retry and
survive restarts. Back up this file with the worker stopped. The original demo's
storage has not been found or imported; reshare any older notes that are needed.
Model jobs are also durable. Temporary question prompts are cleared when their
answer is completed; answers remain in the delivery outbox. These local files
are operator-private and should be protected along with other workspace data.

For the repaired local demo, a per-user LaunchAgent named
`com.memora.slack-bot` starts the worker on login and restarts it if it exits.
Inspect it using `launchctl print gui/$(id -u)/com.memora.slack-bot`. Logs are
`data/slack/worker.log` and `data/slack/worker-error.log`. Credentials stay in
`.env.slack`; the LaunchAgent contains only its path. The Mac must be awake,
online, and logged in. This is not an always-on hosted deployment.
`com.memora.ollama` starts the loopback-only local model server on login.

Validate with a clearly labeled synthetic note, retrieve it in a different
channel, and ask about an unrelated nonexistent topic. The last request must
report no match. Run regression tests with:

```sh
uv run --extra dev pytest -q tests/test_slack_bot.py tests/test_slack_delivery.py
```
