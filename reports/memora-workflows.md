# Memora product and workflows

Memora is a team workspace for AI-assisted conversations, shared notes, and incident response. Teammates can work in independent chats, opt in to sharing useful context, and organize saved work in the Conversation library. The marketplace provides entry points for focused workflows, and developers can connect agents through the memory API.

## Product overview

### Marketplace and workspace

Folderization and Ticket Response open directly in Memora. The Slack and Telegram listings provide setup instructions for their respective bots. The workspace also links to the Codebase wiki, which describes how Memora is built and maintained.

```mermaid
flowchart TD
    accTitle: Memora workspace and marketplace
    accDescr: The browser workspace provides AI chat, a shared context graph, and a link to the Codebase wiki. The marketplace lists Folderization, Ticket Response, Slack Bot, and Telegram Bot.
    workspace["Memora workspace"] --> chat["AI chats and shared context graph"]
    workspace --> wiki["Codebase wiki"]
    workspace --> market["Marketplace"]
    market --> library["Folderization · Conversation library"]
    market --> incidents["Ticket Response · Incident workspace"]
    market --> slack["Slack Bot · Setup"]
    market --> telegram["Telegram Bot · Setup"]
```

### Browser workspace and memory API

The main workspace uses a browser session created when a participant joins by name. The authenticated memory API uses permissioned records and serves developer integrations over HTTP and the Model Context Protocol (MCP).

```mermaid
flowchart TD
    accTitle: How browsers and agents connect to Memora
    accDescr: Browser participants join the workspace by name. Developer integrations use authenticated HTTP or MCP to access the memory service and its permissioned records.
    person["Browser participant"] --> session["Join by name"]
    session --> workspace["Workspace and library"]
    workspace --> saved["Chat history, shared notes, and saved items"]

    client["Agent or developer tool"] --> transport["Authenticated HTTP or MCP"]
    transport --> service["Memory service"]
    service --> records["Permissioned memory records"]
```

## Team conversations and saved work

### Chat and share notes

Each browser can open independent chats. Both chat modes can draw on recent team notes. When **Share notes** is on, Memora uses earlier shared turns from that chat and creates a short note from the completed exchange. Teammates can see the note in the shared context graph.

```mermaid
flowchart TD
    accTitle: How a chat contributes a shared note
    accDescr: A participant sends a prompt. Both modes can use team notes. Share notes also restricts earlier chat history to shared turns and adds a short note to the team graph after the reply completes.
    start["Join by name and open a chat"] --> prompt["Send a prompt"]
    prompt --> choice{"Share notes on?"}
    choice -->|Off| personal["Use recent turns from this chat and team notes"]
    choice -->|On| shared["Use recent shared turns from this chat and team notes"]
    personal --> reply["Show the assistant reply in this chat"]
    shared --> sharedReply["Show the assistant reply in this chat"]
    sharedReply --> note["Add a short note to the team graph"]
    note --> future["Make the note available to later chats"]
```

### Save a conversation or write a note

A saved conversation is a snapshot of the chat at the time it was saved. Memora pairs its original transcript with a generated overview, or uses excerpts when the model is unavailable. A standalone note keeps the text you write. All three entry points create private library items.

```mermaid
flowchart TD
    accTitle: Ways to add an item to the Conversation library
    accDescr: Save a current chat or import a transcript to create an archive. Write a standalone note to save original text. New items start private and can be explicitly shared.
    save["Save current chat"] --> archive["Original transcript and overview"]
    importChat["Import transcript"] --> archive
    write["New note"] --> note["Original note text"]
    archive --> item["Private library item"]
    note --> item
    item --> organize["Find it in search or organize it in folders"]
    item -->|Optional| share["Share the full item with the team"]
```

### File, share, and recover library items

Use **Move to…** or drag and drop to organize an item. Sharing a saved chat gives the team access to its overview and full transcript. When an owner makes an item private, Memora removes its team-folder placements. Restored chats and standalone notes return as private items.

```mermaid
flowchart TD
    accTitle: Folder placement, sharing, and recovery
    accDescr: A private item can go in a private folder. Team folders require explicit sharing. A shared item can be made private, and a trashed chat or note can be restored as private.
    item["Private chat archive or note"] --> privateFolder["Move to a private folder"]
    item --> share["Explicitly share with the team"]
    share --> teamFolder["Move to a team folder"]
    teamFolder --> makePrivate["Make private and remove team placement"]
    item --> trash["Move to Trash"]
    share --> trash
    trash --> restore["Restore as private"]
```

## Incidents and published knowledge

### Coordinate an incident

The incident timeline gives teammates a shared record of impact, evidence, hypotheses, and actions. Browser participants review hypotheses, record tested fixes, and resolve incidents with a root cause and a resolution. Reopening an incident preserves its history.

```mermaid
flowchart TD
    accTitle: Incident response from opening to resolution
    accDescr: The team opens a ticket, records evidence and fix attempts, and reviews the results. A teammate records the root cause and resolution. If symptoms return, the team can reopen the ticket with its prior history.
    open["Open a ticket with impact, severity, and owner"] --> investigate["Add evidence, hypotheses, and actions"]
    investigate --> test["Test a possible fix"]
    test --> outcome["Record the outcome in Fix attempts"]
    outcome -->|Keep investigating| investigate
    outcome -->|Ready to resolve| resolve["Record the root cause and resolution"]
    resolve --> closed["Mark the incident resolved"]
    closed -->|Symptoms return| reopen["Reopen as investigating"]
    reopen --> investigate
```

### Use the AI on an incident ticket

The shared ticket conversation uses the current ticket’s details, recent evidence, and completed exchanges. The team can also compare a reviewed historical fix with the current situation. AI responses stay in the shared ticket conversation, where teammates can use them to plan and verify their next steps.

```mermaid
flowchart TD
    accTitle: What the incident assistant uses and produces
    accDescr: The incident assistant uses the current ticket, its evidence, and completed ticket chat exchanges. Selected summaries from AI-reviewed matches can provide historical context. Teammates verify findings and record outcomes.
    ticket["Current ticket and recent evidence"] --> assistant["Shared ticket AI"]
    chat["Earlier completed exchanges on this ticket"] --> assistant
    similar["Selected AI-reviewed summaries of similar tickets"] -->|When available| assistant
    assistant --> actions["Catch me up · Suggest next steps · Compare this fix"]
    actions --> team["Teammates verify findings and record outcomes"]
```

### Turn a shared discussion into a wiki update

In the KTP playbook integration, eligible shared messages can create draft suggestions. After administrator approval, a reviewer can export the Markdown and apply it to the playbook source. The assistant uses the published playbook index, so a change becomes available there after deployment and sync.

```mermaid
flowchart TD
    accTitle: How a KTP suggestion becomes searchable wiki content
    accDescr: An eligible shared message becomes a draft. An administrator reviews it. Approved text goes through the wiki's regular publication process and becomes available to the assistant after it appears in the synced published index.
    message["Shared KTP message"] --> draft["Draft suggestion"]
    draft --> review{"Administrator review"}
    review -->|Reject| rejected["Rejected suggestion"]
    review -->|Approve| export["Export approved Markdown"]
    export --> apply["Apply the change and deploy the wiki"]
    apply --> sync["Sync the published wiki index"]
    sync --> ask["Ask the wiki assistant and open cited pages"]
```

## Messaging and developer integrations

### Ask or share in Slack

With the Slack worker connected, a mention asks Memora a question. The worker can use relevant notes previously shared through the bot in that Slack workspace. Use **@Memora share** to save the question and generated answer as a shared note.

```mermaid
flowchart TD
    accTitle: Slack questions and explicit sharing
    accDescr: A Slack mention asks the bot a question. The worker can use notes from its Slack workspace. Using the share command saves the question and answer as a note for future questions.
    ask["Ask with @Memora or @Memora share"] --> worker["Slack worker prepares an answer"]
    previous["Relevant notes from this Slack workspace"] --> worker
    worker --> reply["Reply in Slack with source links when used"]
    reply -->|Share command only| saved["Save the question and answer as a shared note"]
    saved --> previous
```

### Get updates or chat on Telegram

For allowed Telegram users, the bot can send updates when new notes appear in the Memora workspace or respond to **/summary** on demand. In a direct chat, it can use earlier messages and recent team notes to answer. Telegram chat history is stored as private memory under the bot’s Memora identity.

```mermaid
flowchart TD
    accTitle: Telegram notifications, digests, and direct chat
    accDescr: The Telegram bot reads notes shared in the browser workspace and sends updates or requested digests. Direct chat uses a local model and stores history as private memory.
    notes["Shared notes from the Memora workspace"] --> notify["New notes trigger an update"]
    notes --> digest["Use /summary to request a digest"]
    notes -->|Recent notes| chat["Direct chat with the local model"]
    message["Send a direct message"] --> chat
    chat --> reply["Get a reply in Telegram"]
    chat --> history["Save private chat history in the memory API"]
    history -->|Earlier turns| chat
```

### Find memory records as an authenticated caller

The memory service checks current access before matching records. Callers can search for wording, search for related meaning, or combine the two. Archived, expired, and superseded records are excluded from default retrieval.

```mermaid
flowchart TD
    accTitle: Permission checks and search in the memory API
    accDescr: Memora authenticates the caller, limits candidates by access and applicable filters, then matches by text, meaning, or both and returns a page of results.
    request["Send an authenticated search"] --> access["Keep records the caller can access"]
    access --> filters["Apply lifecycle and request filters"]
    filters --> mode{"Search mode"}
    mode -->|Lexical| words["Match query terms"]
    mode -->|Semantic| meaning["Rank by meaning"]
    mode -->|Hybrid| combined["Combine meaning and term coverage"]
    words --> results["Return a page of matching records"]
    meaning --> results
    combined --> results
```

### Record different interpretations of a memory

A memory can carry more than one interpretation. Each perspective retains its author. An owner can select a perspective and record a reason, and a later perspective reopens the question while preserving earlier resolutions in the record.

```mermaid
flowchart TD
    accTitle: Perspective and resolution history in the memory API
    accDescr: A permitted contributor adds an attributed perspective. An owner can choose a perspective and record a reason. A later perspective clears the current choice while preserving prior resolutions.
    event["Store a memory record"] --> perspective["Add an attributed perspective"]
    perspective --> compare["Review multiple interpretations"]
    compare --> resolve["Owner selects a perspective and records a reason"]
    resolve --> current["Show the current resolution"]
    current -->|New perspective added| reopen["Clear the current choice and keep resolution history"]
    reopen --> compare
```
