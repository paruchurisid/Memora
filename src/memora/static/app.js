import { setupBuildout } from "./buildout.js";
let buildout = null;
const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const state = {
  token: "",
  user: null,
  epoch: 0,
  view: "memories",
  events: [],
  selected: null,
  tools: [],
  response: null,
  offset: 0,
  hasNext: false,
  busy: false,
  loadId: 0,
  storeAttempt: null,
  sharedContext: null,
};
const PAGE_SIZE = 20;
const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (char) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        char
      ],
  );
const split = (value) =>
  value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
const pretty = (value) => JSON.stringify(value, null, 2);
const date = (value) =>
  value
    ? new Date(value).toLocaleString(undefined, {
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      })
    : "Not yet";
const ago = (value) => {
  const minutes = Math.max(0, (Date.now() - new Date(value).getTime()) / 60000);
  return minutes < 1
    ? "Just now"
    : minutes < 60
      ? `${Math.floor(minutes)}m ago`
      : minutes < 1440
        ? `${Math.floor(minutes / 60)}h ago`
        : `${Math.floor(minutes / 1440)}d ago`;
};
const contextClass = (tag) =>
  tag === "private" ? "private" : tag?.startsWith("team:") ? "team" : "shared";
function notice(message, error = false) {
  $("#notice").textContent = message;
  $("#notice").className =
    `notice${message ? "" : " hidden"}${error ? " error" : ""}`;
}
function report(error) {
  if (error.name !== "AbortError")
    notice(error.message || "The request could not be completed.", true);
}
function stale() {
  return new DOMException("The agent connection changed.", "AbortError");
}
async function request(path, options = {}, token = state.token) {
  const auth = token ? { Authorization: `Bearer ${token}` } : {};
  const response = await fetch(path, {
    ...options,
    headers: {
      ...auth,
      "X-Memora-Participant": state.user?.id || "You",
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });
  const body = await response.json();
  if (!response.ok) {
    const detail =
      typeof body.detail === "string"
        ? body.detail
        : pretty(body.detail ?? body);
    throw new Error(detail || `Request failed (${response.status}).`);
  }
  return body;
}
function recordResponse(name, args, result, elapsed) {
  state.response = result;
  $("#response-json").textContent = pretty(result);
  $("#tool-result-json").textContent = pretty(result);
  $("#response-status").textContent = result.isError ? "TOOL ERROR" : "SUCCESS";
  $("#response-status").className = result.isError
    ? "response-error"
    : "response-success";
  $("#response-meta").textContent =
    `${name} · ${elapsed} ms · ${new Date().toLocaleTimeString()}`;
  $("#tool-result-state").textContent = result.isError
    ? "ERROR"
    : `${elapsed} ms`;
  $("#copy-response").disabled = false;
  $("#response-dot").textContent = " ";
}
async function callTool(name, args = {}, { record = true } = {}) {
  if (!state.token) throw new Error("Connect an agent first.");
  const epoch = state.epoch;
  const start = performance.now();
  let result;
  try {
    result = await request("/console/call", {
      method: "POST",
      body: pretty({ name, arguments: args }),
    });
  } catch (error) {
    if (epoch !== state.epoch) throw stale();
    throw error;
  }
  if (epoch !== state.epoch) throw stale();
  if (record)
    recordResponse(name, args, result, Math.round(performance.now() - start));
  if (result.isError)
    throw new Error(
      result.content
        ?.filter((c) => c.type === "text")
        .map((c) => c.text)
        .join("\n") || "The tool returned an error.",
    );
  const structured = result.structuredContent;
  if (structured != null)
    return Object.hasOwn(structured, "result") ? structured.result : structured;
  return result.content;
}
function setBusy(busy) {
  state.busy = busy;
  document.body.classList.toggle("busy", busy);
  for (const id of ["refresh-button", "search-button", "run-tool"])
    $(`#${id}`).disabled = busy || !state.user;
  $("#new-memory").disabled =
    busy || !state.user || state.user.role === "viewer";
  $("#previous-page").disabled = busy || !state.user || state.offset === 0;
  $("#next-page").disabled = busy || !state.hasNext;
}
function reset() {
  state.storeAttempt = null;
  state.epoch++;
  state.loadId++;
  state.token = "";
  state.user = null;
  state.events = [];
  state.selected = null;
  state.tools = [];
  state.response = null;
  state.sharedContext = null;
  if ($("#shared-context-send")) $("#shared-context-send").disabled = true;
  if ($("#shared-context-mode")) $("#shared-context-mode").textContent = "DISCONNECTED";
  if ($("#shared-context-status")) $("#shared-context-status").textContent = "Ready for your first message.";
  state.offset = 0;
  state.hasNext = false;
  $("#identity-name").textContent = "No workspace identity";
  $("#identity-role").textContent = "Choose an identity to view memory";
  $("#avatar").textContent = "?";
  $("#connect-button").textContent = "Workspace identity";
  $("#disconnect-button").classList.add("hidden");
  $("#response-json").textContent =
    "// Connect an agent to inspect MCP responses.";
  $("#tool-result-json").textContent =
    "// Your tool response will appear here.";
  $("#tool-result-state").textContent = "READY";
  $("#response-status").textContent = "AWAITING A TOOL CALL";
  $("#response-status").className = "";
  $("#response-meta").textContent = "Tool results will appear here.";
  $("#response-dot").textContent = "";
  $("#copy-response").disabled = true;
  $("#tool-select").innerHTML = "<option>Connect to load tools</option>";
  $("#tool-select").disabled = true;
  $("#reset-arguments").disabled = true;
  $("#tool-arguments").value = "{}";
  $("#tool-description").textContent = "Tools run as the connected agent.";
  $("#tool-schema").textContent = "Connect to load the schema.";
  for (const id of [
    "metric-events",
    "metric-conflicts",
    "metric-privacy",
    "metric-freshness",
    "nav-count",
    "conflict-count",
  ])
    $(`#${id}`).textContent = "—";
  $("#metric-conflict-rate").textContent = "Multiple points of view";
  $("#context-filter").innerHTML =
    '<option value="">All contexts</option><option value="private">Private</option><option value="shared">Shared</option>';
  $("#store-context").innerHTML =
    '<option value="private">Private</option><option value="shared">Shared</option>';
  $("#store-form").reset();
  $("#store-sharing").classList.add("hidden");
  $("#store-error").textContent = "";
  $("#store-dialog").close();
  $("#agent-token").value = "";
  $("#search").value = "";
  $("#tag-filter").value = "";
  $("#include-archived").checked = false;
  $("#list-caption").textContent = "Your workspace, in context";
  notice("");
  renderList();
  renderDetail();
  setBusy(false);
  buildout?.clear();
}
function connectDialog() {
  $("#connect-error").textContent = "";
  $("#connect-dialog").showModal();
  $("#agent-token").focus();
}
for (const id of ["connect-button", "identity-button"])
  $(`#${id}`).addEventListener("click", connectDialog);
$$(".close-dialog").forEach((button) =>
  button.addEventListener("click", () => button.closest("dialog").close()),
);
$("#connect-dialog").addEventListener("close", () => {
  $("#agent-token").value = "";
});
$("#disconnect-button").addEventListener("click", () => {
  reset();
  notice(
    "Disconnected. Memories and responses have been cleared from this page.",
  );
});
$("#connect-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const token = $("#agent-token").value.trim();
  $("#submit-connect").disabled = true;
  $("#submit-connect").textContent = "Connecting…";
  $("#connect-error").textContent = "";
  try {
    const user = await request("/console/identity", {}, token);
    reset();
    state.token = token;
    state.user = user;
    $("#identity-name").textContent = user.id;
    $("#identity-role").textContent =
      `${user.role} · ${user.teams.length ? user.teams.join(", ") : "No team"}`;
    $("#avatar").textContent = user.id.slice(0, 2).toUpperCase();
    $("#connect-button").textContent = "Switch identity";
    $("#disconnect-button").classList.remove("hidden");
    $("#connect-dialog").close();
    for (const team of user.teams) {
      $("#context-filter").add(new Option(`Team: ${team}`, `team:${team}`));
      $("#store-context").add(new Option(`Team: ${team}`, `team:${team}`));
    }
    const epoch = state.epoch;
    const tools = await request("/console/tools");
    if (epoch !== state.epoch) throw stale();
    state.tools = tools;
    $("#tool-select").innerHTML = tools
      .map(
        (tool) =>
          `<option value="${esc(tool.name)}">${esc(tool.name)}</option>`,
      )
      .join("");
    $("#tool-select").disabled = false;
    $("#reset-arguments").disabled = false;
    $("#tool-select").value = "retrieve";
    updateTool();
    await loadMemories();
    if (epoch !== state.epoch) throw stale();
  buildout?.connected();
    await loadSharedContext();
  } catch (error) {
    if ($("#connect-dialog").open)
      $("#connect-error").textContent = error.message;
    else report(error);
  } finally {
    $("#submit-connect").disabled = false;
    $("#submit-connect").textContent = "Use local workspace →";
  }
});
function renderStats(stats) {
  $("#metric-events").textContent = stats.accessible_events.toLocaleString();
  $("#nav-count").textContent = stats.accessible_events;
  $("#metric-conflicts").textContent = stats.unresolved_conflicts;
  $("#conflict-count").textContent = stats.unresolved_conflicts;
  $("#metric-conflict-rate").textContent =
    `${Math.round(stats.conflict_rate * 100)}% of memories have variants`;
  $("#metric-privacy").textContent =
    stats.privacy_leakage_pct == null
      ? "—"
      : `${stats.privacy_leakage_pct.toFixed(1)}%`;
  const hours = stats.avg_event_freshness_hours;
  $("#metric-freshness").textContent =
    hours == null
      ? "—"
      : hours < 1
        ? `${Math.round(hours * 60)}m`
        : `${hours.toFixed(1)}h`;
}
async function loadMemories({ record = true } = {}) {
  if (!state.user) return;
  const epoch = state.epoch;
  const loadId = ++state.loadId;
  setBusy(true);
  notice("");
  const args = {
    limit: PAGE_SIZE,
    offset: state.offset,
    include_archived: $("#include-archived").checked,
    mode: $("#search-mode").value,
    include_inactive: $("#include-inactive").checked,
    conflicts_only: state.view === "conflicts",
  };
  if ($("#as-of").value) args.as_of = new Date($("#as-of").value).toISOString();
  if ($("#search").value.trim()) args.query = $("#search").value.trim();
  if ($("#tag-filter").value.trim()) args.tag = $("#tag-filter").value.trim();
  if ($("#context-filter").value) args.context_tag = $("#context-filter").value;
  try {
    const events = await callTool("retrieve", args, { record });
    if (epoch !== state.epoch || loadId !== state.loadId) return;
    state.events = events;
    state.hasNext = events.length === PAGE_SIZE;
    const candidates =
      state.view === "conflicts"
        ? events.filter((event) => event.perspectives.length > 1)
        : events;
    state.selected =
      candidates.find((e) => e.id === state.selected?.id) ??
      candidates[0] ??
      null;
    renderList();
    renderDetail();
    const stats = await callTool("stats", {}, { record: false });
    if (epoch !== state.epoch || loadId !== state.loadId) return;
    renderStats(stats);
  } catch (error) {
    if (epoch === state.epoch) report(error);
  } finally {
    if (epoch === state.epoch && loadId === state.loadId) setBusy(false);
  }
}
function renderList() {
  const list = $("#memory-list");
  if (!state.user) {
    list.innerHTML =
      '<div class="empty-state"><div class="empty-symbol">▤</div><h3>Your workspace memory starts here</h3><p>Choose a workspace identity to explore the memories it can access.</p><button class="button button-dark" id="empty-connect">Choose identity <span>↗</span></button></div>';
    $("#empty-connect").addEventListener("click", connectDialog);
    $("#result-count").textContent = "No connection";
    return;
  }
  const events =
    state.view === "conflicts"
      ? state.events.filter((e) => e.perspectives.length > 1)
      : state.events;
  $("#list-caption").textContent = `Visible to ${state.user.id}`;
  $("#result-count").textContent =
    `${events.length} ${state.view === "conflicts" ? "conflicts" : "memories"} · page ${Math.floor(state.offset / PAGE_SIZE) + 1}`;
  if (!events.length) {
    list.innerHTML = `<div class="empty-state"><div class="empty-symbol">${state.view === "conflicts" ? "⑂" : "▤"}</div><h3>${state.view === "conflicts" ? "No conflicts on this page" : "No memories found"}</h3><p>${state.view === "conflicts" ? "These memories have a single perspective. Check another page or add an interpretation." : "Try a different search or context, or create your first memory."}</p></div>`;
    return;
  }
  list.innerHTML = events
    .map(
      (event) =>
        `<button class="memory-row${state.selected?.id === event.id ? " selected" : ""}" data-event="${esc(event.id)}" aria-pressed="${state.selected?.id === event.id}"><div class="row-top"><span class="row-title">${esc(event.content)}</span><span class="perspective-count" title="Perspectives">⑂ ${event.perspectives.length}</span></div><div class="row-meta"><span class="context-tag ${contextClass(event.context_tag)}">${esc(event.context_tag)}</span><span>${esc(event.created_by)}</span><span>·</span><span>${esc(ago(event.created_at))}</span>${event.archived ? "<span>Archived</span>" : ""}${event.perspectives.length > 1 ? `<span class="conflict-label">${event.resolved_perspective ? "✓ Resolved" : "● Unresolved"}</span>` : ""}</div></button>`,
    )
    .join("");
  $$(".memory-row").forEach((row) =>
    row.addEventListener("click", () => {
      state.selected = state.events.find((e) => e.id === row.dataset.event);
      renderList();
      renderDetail();
      showTab("detail");
    }),
  );
}
function renderDetail() {
  const event = state.selected;
  if (!event) {
    $("#detail-panel").innerHTML =
      '<div class="empty-state inspector-empty"><div class="inspect-symbol">⌁</div><h3>Every memory has a story</h3><p>Select a memory to see its perspectives, access rules, and timeline.</p></div>';
    return;
  }
  const editable =
    state.user.role !== "viewer" &&
    !event.archived &&
    (event.access_rules.owner.includes(state.user.id) ||
      event.access_rules.editors.some(
        (p) =>
          p === state.user.id ||
          state.user.teams.some((t) => p === `team:${t}`),
      ));
  const owner =
    state.user.role !== "viewer" &&
    event.access_rules.owner.includes(state.user.id) &&
    !event.archived;
  $("#detail-panel").innerHTML =
    `<div class="detail-content"><div class="detail-topline"><span class="context-tag ${contextClass(event.context_tag)}">${esc(event.context_tag)}</span><span class="event-version">v${event.version}${event.archived ? " · ARCHIVED" : ""}</span></div><h3>${esc(event.content)}</h3><p class="event-id">${esc(event.id)}</p>${event.tags.length ? `<div class="detail-tags">${event.tags.map((t) => `<span>#${esc(t)}</span>`).join("")}</div>` : ""}<div class="detail-section"><div class="section-label">PERSPECTIVES <span>${event.perspectives.length} VIEWS</span></div>${event.perspectives.length ? event.perspectives.map((p) => `<article class="perspective-card${event.resolved_perspective === p.id ? " winner" : ""}"><div class="perspective-author"><strong>${esc(p.author)}</strong><span>${Math.round(p.confidence * 100)}% confidence</span></div><p>${esc(p.interpretation)}</p><small>${esc(date(p.timestamp))}</small>${event.resolved_perspective === p.id ? '<div class="winner-badge">✓ Selected perspective</div>' : ""}${owner && event.perspectives.length > 1 && event.resolved_perspective !== p.id ? `<div class="detail-actions"><button class="button resolve-perspective" data-perspective="${esc(p.id)}">Review & resolve ↗</button></div>` : ""}</article>`).join("") : '<p class="section-empty">No interpretations yet. Add a perspective to capture your view.</p>'}<div class="detail-actions">${editable ? '<button id="add-perspective" class="button">＋ Add perspective</button>' : ""}<button id="view-conflict" class="button">View conflict response ↗</button></div></div><div class="detail-section"><div class="section-label">ACCESS RULES</div><dl class="detail-kv"><dt>Owners</dt><dd>${esc(event.access_rules.owner.join(", "))}</dd><dt>Editors</dt><dd>${esc(event.access_rules.editors.join(", ") || "None")}</dd><dt>Viewers</dt><dd>${esc(event.access_rules.viewers.join(", ") || "None")}${event.context_tag.startsWith("team:") ? ` · ${esc(event.context_tag)} can read` : ""}</dd></dl></div><div class="detail-section"><div class="section-label">TIMELINE</div><dl class="detail-kv"><dt>Occurred</dt><dd>${esc(date(event.timestamp))}</dd><dt>Created</dt><dd>${esc(date(event.created_at))}</dd><dt>Updated</dt><dd>${esc(date(event.updated_at))}</dd><dt>Accessed</dt><dd>${esc(date(event.accessed_at))}</dd>${event.archived_at ? `<dt>Archived</dt><dd>${esc(date(event.archived_at))}</dd>` : ""}</dl></div></div>`;
  buildout?.detail(event, editable, owner);
  $("#add-perspective")?.addEventListener("click", () =>
    buildout.openPerspective(event),
  );
  $$(".resolve-perspective").forEach((button) =>
    button.addEventListener("click", () =>
      buildout.openReview(event, button.dataset.perspective),
    ),
  );
  $("#view-conflict").addEventListener("click", async () => {
    showTab("response");
    try {
      await callTool("conflicts", { event_id: event.id });
    } catch (error) {
      report(error);
    }
  });
}
function showTab(tab) {
  for (const name of ["detail", "response"]) {
    $(`#${name}-tab`).setAttribute("aria-selected", String(name === tab));
    $(`#${name}-panel`).classList.toggle("hidden", name !== tab);
  }
}
$$("[data-tab]").forEach((button) =>
  button.addEventListener("click", () => showTab(button.dataset.tab)),
);
function renderSharedContext() {
  const data = state.sharedContext;
  if (!data) return;
  const memory = Object.values(data.memory || {})[0] || [];
  const shared = data.shared || [];
  $("#shared-context-messages").innerHTML = memory.length ? memory.map((turn) => `<div class="chat-message chat-user"><div class="chat-avatar">${esc(state.user?.id?.slice(0, 2).toUpperCase() || "ME")}</div><div><span class="chat-label">${esc(state.user?.id || "You")}</span><p>${esc(turn.prompt)}</p></div></div><div class="chat-message chat-assistant"><div class="chat-avatar">AI</div><div><span class="chat-label">Local model</span><p>${esc(turn.response)}</p>${turn.visibility === "shared" ? '<small class="chat-shared-label">✓ Added to shared context</small>' : ""}</div></div>`).join("") : '<div class="chat-empty">Your conversation will appear here.</div>';
  const userNode = `<div class="context-node context-node-user"><span class="context-node-dot">${esc(state.user?.id?.slice(0, 2).toUpperCase() || "ME")}</span><strong>${esc(state.user?.id || "Your chat")}</strong><small>Private conversation</small></div>`;
  const sharedNode = `<div class="context-node context-node-shared"><span class="context-node-dot">◎</span><strong>Shared context</strong><small>${shared.length} shared notes</small></div>`;
  const branches = memory.slice(-6).map((turn) => `<div class="context-branch private-branch"><span><b>Private chat</b><small>${esc(turn.prompt)}</small></span></div>`).join("");
  const sharedBranches = shared.slice(-6).map((entry) => `<div class="context-branch shared-branch"><span><b>${esc(entry.author)}</b><small>${esc(entry.summary)}</small></span></div>`).join("");
  $("#shared-context-graph").innerHTML = `<div class="context-graph-canvas"><div class="context-column">${userNode}<div class="context-branches">${branches || '<p class="section-empty">No private chats yet.</p>'}</div></div><div class="context-bridge" aria-hidden="true">⇢</div><div class="context-column">${sharedNode}<div class="context-branches">${sharedBranches || '<p class="section-empty">No notes shared yet.</p>'}</div></div></div>`;
}
async function loadSharedContext() {
  try {
    const result = await request("/shared-context/api/state");
    state.sharedContext = result.state;
    $("#shared-context-share").checked = Boolean(state.sharedContext.share?.[state.user.id]);
    $("#shared-context-mode").textContent = state.sharedContext.mode.toUpperCase();
    $("#shared-context-status").textContent = state.user ? `Chatting as ${state.user.id}` : "Chatting locally";
    $("#shared-context-send").disabled = false;
    renderSharedContext();
  } catch (error) {
    if (error.message.includes("Bearer token")) {
      notice("Choose a workspace identity first to use Shared context.", true);
      if (state.user) connectDialog();
    } else report(error);
  }
}
async function sendSharedContext() {
  const prompt = $("#shared-context-prompt").value.trim();
  if (!prompt) return;
  $("#shared-context-send").disabled = true;
  try {
    const result = await request("/shared-context/api/chat", { method: "POST", body: JSON.stringify({ prompt }) });
    state.sharedContext = result.state;
    $("#shared-context-prompt").value = "";
    renderSharedContext();
  } catch (error) { report(error); }
  finally { $("#shared-context-send").disabled = false; }
}
$("#shared-context-refresh").addEventListener("click", loadSharedContext);
$("#shared-context-send").addEventListener("click", sendSharedContext);
$("#shared-context-prompt").addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); sendSharedContext(); }
});
$("#shared-context-share").addEventListener("change", async (event) => {
  try { state.sharedContext = (await request("/shared-context/api/toggle", { method: "POST", body: JSON.stringify({ share: event.target.checked }) })).state; renderSharedContext(); }
  catch (error) { report(error); }
});
function showView(view) {
  const previous = state.view;
  state.view = view;
  const titles = {
    activity: [
      "Your agents, in motion.",
      "Follow tool calls across the workspace in real time.",
    ],
    agents: [
      "A team with context.",
      "Manage agent identities, permissions, and connections.",
    ],
    evaluations: [
      "Measure the memory.",
      "Compare retrieval quality, privacy, and response times.",
    ],
    memories: [
      "A shared memory.",
      "Explore what your agents know, and how they see it.",
    ],
    conflicts: [
      "Different perspectives.",
      "Inspect competing interpretations and the decisions behind them.",
    ],
    tools: [
      "See the response.",
      "Run MCP tools and inspect exactly what comes back.",
    ],
    "shared-context": [
      "Shared context graph.",
      "See how private conversations contribute to workspace context.",
    ],
  };
  $("#page-title").textContent = titles[view][0];
  $("#page-description").textContent = titles[view][1];
  $("#breadcrumb-view").textContent =
    view === "tools"
      ? "Tool explorer"
      : view === "conflicts"
        ? "Conflicts"
        : view === "memories"
          ? "Memories"
          : view[0].toUpperCase() + view.slice(1);
  $("#list-title").textContent =
    view === "conflicts" ? "Perspective conflicts" : "Memory stream";
  $$(".nav-item").forEach((button) =>
    button.classList.toggle("active", button.dataset.view === view),
  );
  $("#memory-view").classList.toggle(
    "hidden",
    !["memories", "conflicts"].includes(view),
  );
  $("#tool-view").classList.toggle("hidden", view !== "tools");
  $("#shared-context-view").classList.toggle("hidden", view !== "shared-context");
  if (view === "conflicts" && !state.selected?.perspectives?.slice(1).length)
    state.selected =
      state.events.find((e) => e.perspectives.length > 1) ?? null;
  renderList();
  renderDetail();
  if (view === "shared-context") loadSharedContext();
  buildout?.view(view);
  if (
    state.user &&
    previous !== view &&
    ["memories", "conflicts"].includes(view)
  ) {
    state.offset = 0;
    loadMemories();
  }
}
$$("[data-view]").forEach((button) =>
  button.addEventListener("click", () => showView(button.dataset.view)),
);
function template(name) {
  const event = state.selected;
  const id = event?.id ?? "SELECT_AN_EVENT_ID";
  const version = event?.version ?? 1;
  const templates = {
    store: { content: "", context_tag: "private", tags: [] },
    retrieve: { query: "", limit: 20, offset: 0 },
    list: { limit: 20, offset: 0 },
    add_perspective: {
      event_id: id,
      interpretation: "",
      confidence: 0.9,
      expected_version: version,
    },
    conflicts: { event_id: id },
    resolve_conflict: {
      event_id: id,
      perspective_id: event?.perspectives[0]?.id ?? "SELECT_A_PERSPECTIVE_ID",
      reason: "",
      expected_version: version,
    },
    archive: { event_id: id, expected_version: version },
    update_access: {
      event_id: id,
      access_rules: event?.access_rules ?? {
        owner: [state.user?.id ?? "OWNER_ID"],
        editors: [],
        viewers: [],
      },
      expected_version: version,
    },
    stats: {},
    history: { event_id: id },
    activity: { limit: 100 },
    add_sources: {
      event_id: id,
      sources: [
        { kind: "url", reference: "https://example.com", label: "Source" },
      ],
      expected_version: version,
    },
    lifecycle: {
      event_id: id,
      expires_at: null,
      superseded_by: null,
      expected_version: version,
    },
  };
  return templates[name] ?? {};
}
function updateTool() {
  const name = $("#tool-select").value;
  const tool = state.tools.find((t) => t.name === name);
  $("#tool-description").textContent = tool?.description ?? "";
  $("#tool-arguments").value = pretty(template(name));
  $("#tool-schema").textContent = pretty(tool?.inputSchema ?? {});
}
function openTool(name, args) {
  showView("tools");
  $("#tool-select").value = name;
  updateTool();
  if (args) $("#tool-arguments").value = pretty(args);
  $("#tool-arguments").focus();
}
$("#tool-select").addEventListener("change", updateTool);
$("#reset-arguments").addEventListener("click", updateTool);
$("#run-tool").addEventListener("click", async () => {
  if (state.busy) return;
  const epoch = state.epoch;
  try {
    const args = JSON.parse($("#tool-arguments").value);
    if (!args || typeof args !== "object" || Array.isArray(args))
      throw new Error("Arguments must be a JSON object.");
    const name = $("#tool-select").value;
    if (
      ["archive", "update_access"].includes(name) &&
      !window.confirm(
        name === "archive"
          ? "Archive this memory? It will become read-only."
          : "Replace this memory’s access rules?",
      )
    )
      return;
    setBusy(true);
    $("#run-tool").textContent = "Running…";
    notice("");
    await callTool(name, args);
    if (
      [
        "store",
        "add_perspective",
        "resolve_conflict",
        "archive",
        "update_access",
      ].includes(name)
    ) {
      await loadMemories({ record: false });
    } else if (name === "stats") renderStats(state.response.structuredContent);
  } catch (error) {
    if (epoch === state.epoch) report(error);
  } finally {
    if (epoch === state.epoch) {
      setBusy(false);
      $("#run-tool").textContent = "Run tool ↗";
    }
  }
});
$("#search-form").addEventListener("submit", (event) => {
  event.preventDefault();
  state.offset = 0;
  loadMemories();
});
$("#refresh-button").addEventListener("click", () => loadMemories());
$("#previous-page").addEventListener("click", () => {
  state.offset = Math.max(0, state.offset - PAGE_SIZE);
  loadMemories();
});
$("#next-page").addEventListener("click", () => {
  state.offset += PAGE_SIZE;
  loadMemories();
});
$("#copy-response").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(pretty(state.response));
    notice("Response JSON copied.");
  } catch {
    notice(
      "Clipboard access is unavailable. Select the response text to copy it.",
      true,
    );
  }
});
$("#new-memory").addEventListener("click", () => {
  $("#store-error").textContent = "";
  $("#store-dialog").showModal();
  $("#store-content").focus();
});
$("#store-context").addEventListener("change", () =>
  $("#store-sharing").classList.toggle(
    "hidden",
    $("#store-context").value === "private",
  ),
);
$("#store-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const epoch = state.epoch;
  $("#submit-store").disabled = true;
  $("#submit-store").textContent = "Storing…";
  $("#store-error").textContent = "";
  try {
    const context = $("#store-context").value;
    const args = {
      content: $("#store-content").value.trim(),
      context_tag: context,
      tags: split($("#store-tags").value),
      access_rules: {
        owner: [state.user.id],
        editors: context === "private" ? [] : split($("#store-editors").value),
        viewers: context === "private" ? [] : split($("#store-viewers").value),
      },
    };
    if ($("#store-perspective").value.trim())
      args.perspective = {
        interpretation: $("#store-perspective").value.trim(),
        confidence: 1,
      };
    if ($("#store-source").value)
      args.sources = [
        { kind: "url", reference: $("#store-source").value, label: "Source" },
      ];
    const fingerprint = pretty(args);
    if (state.storeAttempt?.fingerprint !== fingerprint)
      state.storeAttempt = { fingerprint, key: crypto.randomUUID() };
    args.idempotency_key = state.storeAttempt.key;
    const result = await callTool("store", args);
    state.storeAttempt = null;
    $("#store-dialog").close();
    $("#store-form").reset();
    $("#store-sharing").classList.add("hidden");
    state.offset = 0;
    state.selected = null;
    $("#search").value = "";
    $("#tag-filter").value = "";
    $("#context-filter").value = "";
    showView("memories");
    await loadMemories({ record: false });
    if (epoch !== state.epoch) throw stale();
    state.selected =
      state.events.find((memory) => memory.id === result.id) ?? state.selected;
    renderList();
    renderDetail();
    notice("Memory stored. Its MCP response is available in the inspector.");
  } catch (error) {
    if (epoch === state.epoch) $("#store-error").textContent = error.message;
  } finally {
    $("#submit-store").disabled = false;
    $("#submit-store").textContent = "Store memory ＋";
  }
});
async function health() {
  try {
    const response = await fetch("/health");
    const body = await response.json();
    if (!response.ok || body.status !== "ok") throw new Error();
    $("#server-state").textContent = "Server connected";
  } catch {
    $("#server-state").textContent = "Server unavailable";
    $("#server-dot").classList.add("offline");
  }
}
buildout = setupBuildout({
  $,
  esc,
  state,
  request,
  callTool,
  loadMemories,
  notice,
  report,
  pretty,
  date,
  setBusy,
});
reset();
health();
