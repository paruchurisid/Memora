# Slack shared-note worker

The Slack demo uses Socket Mode. The Slack app alone cannot answer messages: a
worker must stay connected using its existing app-level and bot tokens. The
replacement worker is in `src/memora/slack_bot.py`.

Install and start it from the repository root:

```sh
uv sync --frozen --extra slack
uv run --extra slack python -m memora.slack_bot
```

Set `SLACK_APP_TOKEN` and `SLACK_BOT_TOKEN` in the worker environment. Alternatively,
pass `--credentials .env.slack` pointing to an owner-only JSON object containing
those two keys. That local file is ignored by Git. Never commit credentials.
The existing Slack app needs Socket Mode enabled, `app_mention` and `message.im`
subscriptions, and its existing `app_mentions:read`, `chat:write`, `im:history`,
and `im:write` scopes. The worker does not request new permissions.

Use `@Memora share <note>` to explicitly publish a note to the whole Slack
workspace, including when issued from a DM. Ordinary questions and private chat
history are not saved as shared notes. Ask about a shared topic from another
channel where the bot is already a member. Replies quote matching notes and link
to the source and author; they do not generate company facts or complete a chat
conversation. Matching is lexical, so use distinctive words from the note.
`@Memora status` reports that the worker is connected.

Notes and pending replies persist in `data/slack/notes.sqlite3`, independently
of the web demo. They are scoped to the authenticated workspace. Repeated Slack
events do not duplicate notes; failed deliveries remain queued for retry and
survive restarts. Back up this file with the worker stopped. The original demo's
storage has not been found or imported; reshare any older notes that are needed.

For the repaired local demo, a per-user LaunchAgent named
`com.memora.slack-bot` starts the worker on login and restarts it if it exits.
Inspect it using `launchctl print gui/$(id -u)/com.memora.slack-bot`. Logs are
`data/slack/worker.log` and `data/slack/worker-error.log`. Credentials stay in
`.env.slack`; the LaunchAgent contains only its path. The Mac must be awake,
online, and logged in. This is not an always-on hosted deployment.

Validate with a clearly labeled synthetic note, retrieve it in a different
channel, and ask about an unrelated nonexistent topic. The last request must
report no match. Run regression tests with:

```sh
uv run --extra dev pytest -q tests/test_slack_bot.py
```
