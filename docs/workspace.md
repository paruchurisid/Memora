# Workspace and marketplace

Open the workspace at `/` to chat, the library at `/?view=library` to browse saved work, and `/marketplace` to find the integrations.

| Surface | How it works | Start reading the code |
| --- | --- | --- |
| Live workspace | A browser session owns its conversations. Sharing a turn adds it to the team context. Select a numbered graph node to inspect its corresponding memory and hash. | `shared_context.py`, `static/index.html`, `static/shared-app.js` |
| Folderization | Archive a chat or create a note, then organize it in folders. Folder overviews hold decisions and open questions. Library visibility controls who can retrieve an item. | `conversation_library.py`, `library_features.py`, `static/library.js`, `static/library-extras.js` |
| Ticket Response | Track impact, hypotheses, evidence, and fix attempts. The ticket assistant uses incident history to answer questions and suggest investigative steps. | `incidents.py`, `incident_assistant.py`, `incident_insights.py`, `static/incidents.js` |
| Marketplace | Product cards link to the workspace surfaces and show startup commands for messaging workers. | `static/marketplace.html`, `static/marketplace.js` |
| Slack | A Socket Mode worker answers mentions using shared notes. Explicit sharing publishes a question and answer back to the workspace. | `slack_bot.py`, `slack_answers.py`, `slack_delivery.py` |
| Telegram | The polling worker provides shared-note notifications, summaries, and private model conversations. | `examples/telegram_bot/` |

Python and static paths above are relative to `src/memora/`, except the Telegram example. The [code map](generated/code-map.md) lists Python classes and methods. The [HTTP reference](generated/http.md) lists request handlers and schemas. See the [incident workflow](incidents.md) and [Slack setup guide](slack-bot.md) for step-by-step use.

## From a browser action to storage

The browser sends workspace actions to FastAPI routes in `api.py`. Shared chat and library handlers resolve the browser participant before accessing conversation state. Agent memory endpoints authenticate a bearer identity and delegate to `MemoryService`, which applies access checks and calls the selected storage adapter. See [access and identity](security.md) before adding a route that reads either kind of data.

## Where changes belong

Add browser behavior under `static/` and cover it with the relevant Node tests in `tests/`. Put domain rules in the Python module that owns the data and exercise them with pytest. Update [the runbook](operations.md) when a change affects recovery, and the [deployment guide](vercel.md) when it changes runtime configuration.
