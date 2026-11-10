const $ = (selector) => document.querySelector(selector);
const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
let state = {
  participants: [],
  names: {},
  owned_participants: [],
  memory: {},
  share: {},
  shared: [],
  graph: { nodes: [], edges: [] },
  viewer_id: null,
};
let teamUrl = window.location.origin + "/",
  selectedNode = null,
  pollTimer,
  loading = false;
const pending = new Map();
const shareChanges = new Set();
const drafts = new Map();
let syncFailed = false;
const nodeNumbers = new Map();
let nextNodeNumber = 1,
  chartRevision = 0;
function numberFor(id) {
  if (!nodeNumbers.has(id)) nodeNumbers.set(id, nextNodeNumber++);
  return nodeNumbers.get(id);
}
const graphNames = {
  member: "Team member",
  conversation: "Conversation",
  private: "Private turn",
  contributed: "Shared from a chat",
  contains: "In shared context",
};

function status(message = "", error = false) {
  $("#workspace-status").textContent = message;
  $("#workspace-status").classList.toggle("is-error", error);
}
async function api(path, body) {
  const response = await fetch(`/shared-context/api${path}`, {
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    ...(body === undefined
      ? {}
      : { method: "POST", body: JSON.stringify(body) }),
  });
  const data = await response.json();
  if (!response.ok) {
    const error = Error(data.detail || "Could not connect to the workspace");
    error.status = response.status;
    throw error;
  }
  return data;
}
function accept(data) {
  if (data.team_url) teamUrl = data.team_url;
  const next = data.state;
  if (
    next.revision < (state.revision ?? -1) &&
    next.viewer_id === state.viewer_id
  )
    return;
  const oldId = state.viewer_id;
  if (oldId) drafts.set(oldId, $("#message-input").value);
  state = next;
  if (oldId !== state.viewer_id)
    $("#message-input").value = drafts.get(state.viewer_id) || "";
  render();
}
function modelBadge() {
  const badge = $("#model-status"),
    dot = $(".local-dot");
  dot.className = "local-dot";
  if (state.model_status === "loading") {
    badge.textContent = "Preparing local model…";
    dot.classList.add("is-loading");
  } else if (state.model_status === "unavailable") {
    badge.textContent = "Start Ollama to chat";
    dot.classList.add("is-unavailable");
  } else if (state.mode === "live") badge.textContent = "Local assistant ready";
  else {
    badge.textContent = "Preview assistant";
    dot.classList.add("is-loading");
  }
}
function render() {
  const id = state.viewer_id;
  $("#chat-tabs").innerHTML = state.owned_participants
    .map(
      (key) =>
        `<button class="chat-tab ${key === id ? "is-current" : ""}" role="tab" aria-selected="${key === id}" aria-controls="chat-content" data-participant="${esc(key)}">${esc(state.names[key] || "Chat")}${pending.has(key) ? " · replying" : ""}</button>`,
    )
    .join("");
  $("#participant-name").disabled = !id;
  if (document.activeElement !== $("#participant-name"))
    $("#participant-name").value = state.names[id] || "";
  $("#chat-avatar").textContent = (state.names[id] || "?")
    .slice(0, 1)
    .toUpperCase();
  const shareOn = !!state.share[id],
    savingShare = shareChanges.has(id);
  $("#share-toggle").setAttribute("aria-checked", String(shareOn));
  $("#share-toggle").setAttribute("aria-busy", String(savingShare));
  $("#share-toggle").disabled = !id || savingShare || pending.has(id);
  $("#share-state").textContent = savingShare
    ? "Saving…"
    : shareOn
      ? "On"
      : "Off";
  $("#share-help").textContent = savingShare
    ? "Saving your sharing setting before you can send…"
    : pending.has(id)
      ? `This reply is ${pending.get(id).sharing ? "shared" : "private"}. You can change sharing when it finishes.`
      : `${shareOn ? "On — new messages contribute notes to the team graph. KTP conversations also create wiki drafts for review." : "Off — new messages stay private."} Previously shared notes remain in the graph.`;
  $("#message-input").disabled = !id;
  $("#send").disabled = !id || pending.has(id) || savingShare;
  $("#hard-reset").disabled = pending.size > 0 || shareChanges.size > 0;
  renderMessages();
  $("#team-count").textContent =
    `${state.participants.length} chat${state.participants.length === 1 ? "" : "s"} in this workspace · Syncs automatically`;
  $("#team-members").innerHTML = state.participants
    .map(
      (member) =>
        `<button class="member-chip ${member.id === id ? "is-you" : ""}" data-member="${esc(member.id)}">${esc(member.name)}${member.id === id ? " · you" : ""}</button>`,
    )
    .join("");
  const filter = $("#graph-filter"),
    value = filter.value;
  filter.innerHTML =
    '<option value="">Everyone</option>' +
    state.participants
      .map(
        (member) =>
          `<option value="${esc(member.id)}">${esc(member.name)}</option>`,
      )
      .join("");
  filter.value = state.participants.some((member) => member.id === value)
    ? value
    : "";
  $("#shared-notes-count").textContent =
    `Shared notes · ${state.shared.length}`;
  $("#shared-list").innerHTML = state.shared.length
    ? [...state.shared]
        .reverse()
        .map(
          (note) =>
            `<div class="shared-entry"><b>${esc(state.names[note.author] || note.author)}</b>${esc(note.summary)}</div>`,
        )
        .join("")
    : '<div class="empty-context">Turn on Share notes in a chat to contribute to the team.</div>';
  drawGraph();
  renderMemoryChart();
  modelBadge();
}
function renderMessages() {
  const id = state.viewer_id,
    container = $("#messages");
  const atBottom =
    container.scrollHeight - container.scrollTop - container.clientHeight < 80;
  const turns = [
    ...(state.memory[id] || []),
    ...(pending.has(id) ? [pending.get(id)] : []),
  ];
  container.innerHTML = turns.length
    ? turns
        .map(
          (turn) =>
            `<div class="message user"><div><small>${esc(state.names[id] || "You")}</small><div class="bubble">${esc(turn.prompt)}</div></div></div><div class="message assistant"><div><small>Your assistant</small><div class="bubble">${turn.response ? esc(turn.response) : '<span class="typing">Thinking<span>.</span><span>.</span><span>.</span></span>'}<small>${turn === pending.get(id) ? (turn.sharing ? "Sharing on · note added when complete" : "Private · not shared") : turn.visibility === "shared" ? "Contributed a shared note" : "Private · not shared"}</small></div></div></div>`,
        )
        .join("")
    : `<div class="empty-chat">${id ? "Start your conversation. Turn on Share notes when you want to contribute." : "Join the workspace to start your conversation."}</div>`;
  if (atBottom || pending.has(id)) container.scrollTop = container.scrollHeight;
}

function nodeCard(node, point) {
  const label =
    node.type === "note"
      ? node.label
      : node.type === "exchange"
        ? `${node.visibility === "private" ? "Private" : "Shared"} turn ${node.turn_id}`
        : state.names[node.id] || node.label;
  return `<g class="graph-node graph-node-${esc(node.type)}" data-node-id="${esc(node.id)}" tabindex="0" role="button" aria-pressed="false" aria-controls="graph-inspector" aria-label="Node ${numberFor(node.id)}: ${esc(label)}"><title>${esc(label)}</title><circle class="node-card" cx="${point.x}" cy="${point.y}" r="22"/><text class="node-label" x="${point.x}" y="${point.y + 6}" text-anchor="middle">${numberFor(node.id)}</text></g>`;
}
async function renderMemoryChart() {
  const version = ++chartRevision;
  const nodes = state.graph?.nodes || [];
  const chart = $("#memory-chart");
  chart.innerHTML = nodes.length
    ? `<table><caption>Memory index <small>Numbers link the graph to each memory · SHA-256</small></caption><thead><tr><th>Node</th><th>Memory / hash</th></tr></thead><tbody>${nodes.map((node) => `<tr data-chart-node="${esc(node.id)}"><td><button class="chart-number" data-select-node="${esc(node.id)}" aria-label="Select node ${numberFor(node.id)}">${numberFor(node.id)}</button></td><td><small>${esc(node.type === "note" ? `Shared summary · ${state.names[node.author] || node.author}` : node.type === "exchange" ? `${node.visibility === "private" ? "Private" : "Shared"} turn · ${state.names[node.participant] || node.participant}` : node.type === "conversation" ? "Conversation" : "Shared context")}</small><div>${esc(node.label)}</div>${node.type === "note" || node.visibility === "private" ? `<code data-hash-node="${esc(node.id)}">Computing hash…</code>` : ""}</td></tr>`).join("")}</tbody></table>`
    : '<p class="empty-context">Numbered memories will appear here as chats are shared.</p>';
  await Promise.all(
    nodes
      .filter((node) => node.type === "note" || node.visibility === "private")
      .map(async (node) => {
        let hash = "Hash unavailable — use HTTPS or localhost";
        try {
          const bytes = new TextEncoder().encode(node.content || node.label);
          const digest = await crypto.subtle.digest("SHA-256", bytes);
          hash = Array.from(new Uint8Array(digest), (byte) =>
            byte.toString(16).padStart(2, "0"),
          ).join("");
        } catch {}
        if (version !== chartRevision) return;
        const target = [...chart.querySelectorAll("[data-hash-node]")].find(
          (el) => el.dataset.hashNode === node.id,
        );
        if (target) target.textContent = hash;
      }),
  );
  if (selectedNode)
    chart
      .querySelectorAll("[data-chart-node]")
      .forEach((row) =>
        row.classList.toggle(
          "is-selected",
          row.dataset.chartNode === selectedNode,
        ),
      );
}
function preview(text, limit) {
  const value = String(text).replace(/\s+/g, " ").trim();
  return value.length > limit
    ? value.slice(0, limit - 1).trimEnd() + "…"
    : value;
}
function drawGraph() {
  const svg = $("#graph"),
    { nodes = [], edges = [] } = state.graph;
  const filter = $("#graph-filter").value;
  const compact =
    window.matchMedia?.("(max-width: 650px)").matches ??
    window.innerWidth <= 650;
  const width = compact
    ? Math.max(280, svg.parentElement.clientWidth || window.innerWidth)
    : 780;
  const members = nodes.filter(
    (node) => node.type === "conversation" && (!filter || node.id === filter),
  );
  const visibleNotes = members.flatMap((member) =>
    nodes.filter((node) => node.type === "note" && node.author === member.id),
  );
  const visiblePrivate = members.flatMap((member) =>
    nodes.filter(
      (node) =>
        node.type === "exchange" &&
        node.visibility === "private" &&
        node.participant === member.id,
    ),
  );
  const noteIds = new Set(visibleNotes.map((note) => note.id));
  const sources = new Set(
    edges
      .filter((edge) => edge.type === "contributed" && noteIds.has(edge.target))
      .map((edge) => edge.source),
  );
  visiblePrivate.forEach((node) => sources.add(node.id));
  const positions = new Map([
    ["shared-context", { x: compact ? width / 2 : 80, y: 65, width: 44 }],
  ]);
  let top = 135;
  for (const member of members) {
    const notes = visibleNotes.filter((note) => note.author === member.id);
    const privateTurns = visiblePrivate.filter(
      (node) => node.participant === member.id,
    );
    const entries = [...notes, ...privateTurns];
    const height = entries.length
      ? Math.max(80, entries.length * 82 + (compact ? 100 : 0))
      : 80;
    positions.set(member.id, {
      x: compact ? width / 2 : 250,
      y: compact ? top + 27 : top + height / 2 - 14,
      width: 44,
    });
    entries.forEach((note, index) => {
      const y = top + index * 82 + 27 + (compact ? 100 : 0);
      if (note.visibility === "private") {
        positions.set(note.id, {
          x: compact ? 58 : 425,
          y,
          width: 44,
        });
        return;
      }
      positions.set(note.id, {
        x: compact ? (width + 114) / 2 : 645,
        y,
        width: 44,
      });
      const source = edges.find(
        (edge) => edge.type === "contributed" && edge.target === note.id,
      )?.source;
      if (source && !positions.has(source))
        positions.set(source, {
          x: compact ? 58 : 425,
          y,
          width: 44,
        });
    });
    top += height + 24;
  }
  const height = Math.max(260, top + 10);
  svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
  svg.style.aspectRatio = `${width} / ${height}`;
  svg.style.minWidth = compact ? "0" : "780px";
  const visible = nodes.filter(
    (node) =>
      positions.has(node.id) &&
      (node.type !== "exchange" || sources.has(node.id)),
  );
  let out =
    '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="context-stroke"/></marker></defs>';
  for (const edge of edges) {
    const a = positions.get(edge.source),
      b = positions.get(edge.target);
    if (!a || !b) continue;
    const dx = b.x - a.x,
      dy = b.y - a.y;
    const startScale = Math.min(
      a.width / 2 / (Math.abs(dx) || 1),
      27 / (Math.abs(dy) || 1),
    );
    const endScale = Math.min(
      b.width / 2 / (Math.abs(dx) || 1),
      27 / (Math.abs(dy) || 1),
    );
    const startX = a.x + dx * startScale,
      startY = a.y + dy * startScale;
    const endX = b.x - dx * endScale,
      endY = b.y - dy * endScale;
    let d;
    if (edge.type === "contains")
      d = compact
        ? `M ${a.x + a.width / 2} ${a.y} C ${width - 4} ${a.y} ${width - 4} ${b.y} ${b.x + b.width / 2} ${b.y}`
        : `M ${a.x} ${a.y + 27} C ${a.x} ${b.y} ${endX - 40} ${b.y + 34} ${endX} ${b.y + 14}`;
    else if (compact && Math.abs(dy) > Math.abs(dx))
      d = `M ${startX} ${startY} C ${startX} ${(startY + endY) / 2} ${endX} ${(startY + endY) / 2} ${endX} ${endY}`;
    else
      d = `M ${startX} ${startY} C ${(startX + endX) / 2} ${startY} ${(startX + endX) / 2} ${endY} ${endX} ${endY}`;
    out += `<path class="graph-edge ${esc(edge.type)}" data-source="${esc(edge.source)}" data-target="${esc(edge.target)}" d="${d}" marker-end="url(#arrow)"><title>${esc(graphNames[edge.type] || edge.type)}</title></path>`;
  }
  for (const node of visible) {
    const point = positions.get(node.id);
    let lines;
    if (node.type === "conversation")
      lines = [preview(state.names[node.id] || node.label, 15)];
    else if (node.type === "exchange")
      lines = [`Turn ${String(node.turn_id).split("-").at(-1)}`];
    else if (node.type === "context") lines = ["Shared", "context"];
    else {
      const text = String(node.label).replace(/\s+/g, " ").trim();
      const limit = Math.min(29, Math.floor(point.width / 7));
      const breakAt = text.slice(0, limit + 1).lastIndexOf(" ");
      const cut =
        text.length <= limit ? text.length : breakAt > 8 ? breakAt : limit - 1;
      lines = [
        text.slice(0, cut),
        ...(cut < text.length ? [preview(text.slice(cut).trim(), limit)] : []),
      ];
    }
    out += nodeCard(node, point);
  }
  if (!members.length)
    out += `<text class="graph-empty" x="${compact ? width / 2 : 250}" y="170">Join to add your first branch.</text>`;
  else if (!visibleNotes.length && !visiblePrivate.length)
    out += `<text class="graph-empty" x="${compact ? width / 2 : 490}" y="${compact ? top + 5 : 165}">Shared notes will grow here.</text>`;
  svg.innerHTML = out;
  $("#graph-caption").textContent = filter
    ? "Shared notes connect to context. Private turns connect only to their chat."
    : "All shared notes and your private turns. Select a member to focus.";
  if (selectedNode && visible.some((node) => node.id === selectedNode))
    inspectNode(selectedNode);
  else clearSelection();
}
function clearSelection() {
  selectedNode = null;
  $("#memory-chart")
    .querySelectorAll("[data-chart-node]")
    .forEach((row) => row.classList.remove("is-selected"));
  $("#graph-inspector").textContent = "Select a node to see its connections.";
  $("#graph")
    .querySelectorAll(".graph-node, .graph-edge")
    .forEach((element) => {
      element.classList.remove("is-active", "is-related", "is-dimmed");
      if (element.classList.contains("graph-node"))
        element.setAttribute("aria-pressed", "false");
    });
}
function inspectNode(id) {
  const node = state.graph.nodes.find((item) => item.id === id);
  if (!node) return;
  selectedNode = id;
  const linked = new Set(
    node.visibility === "private" ? [id] : [id, "shared-context"],
  );
  if (node.type === "context")
    state.graph.nodes.forEach((item) => linked.add(item.id));
  else if (node.type === "conversation")
    state.graph.nodes
      .filter((item) => item.participant === id || item.author === id)
      .forEach((item) => linked.add(item.id));
  else {
    state.graph.edges
      .filter((edge) => edge.target === id || edge.source === id)
      .forEach((edge) => {
        linked.add(edge.source);
        linked.add(edge.target);
      });
    state.graph.edges
      .filter((edge) => edge.type === "conversation" && linked.has(edge.target))
      .forEach((edge) => linked.add(edge.source));
  }
  $("#graph")
    .querySelectorAll(".graph-node")
    .forEach((element) => {
      const active = element.dataset.nodeId === id;
      element.classList.toggle("is-active", active);
      element.setAttribute("aria-pressed", String(active));
    });
  $("#graph")
    .querySelectorAll(".graph-edge")
    .forEach((element) => {
      const related =
        linked.has(element.dataset.source) &&
        linked.has(element.dataset.target);
      element.classList.toggle("is-related", related);
      element.classList.toggle("is-dimmed", !related);
    });
  $("#memory-chart")
    .querySelectorAll("[data-chart-node]")
    .forEach((row) =>
      row.classList.toggle("is-selected", row.dataset.chartNode === id),
    );
  const inspector = $("#graph-inspector");
  inspector.replaceChildren();
  const title = document.createElement("strong"),
    detail = document.createElement("span");
  title.textContent =
    node.type === "note"
      ? "Shared note"
      : node.type === "exchange"
        ? node.visibility === "private"
          ? "Private turn"
          : "Shared turn"
        : state.names[id] || node.label;
  if (node.type === "note") {
    detail.textContent = node.label;
    const sourceId = state.graph.edges.find(
      (edge) => edge.type === "contributed" && edge.target === id,
    )?.source;
    const source = state.graph.nodes.find((item) => item.id === sourceId);
    const provenance = document.createElement("small");
    provenance.textContent = `From ${state.names[node.author] || node.author}${source ? ` · Turn ${String(source.turn_id).split("-").at(-1)}` : ""} · In shared context`;
    inspector.append(title, detail, provenance);
  } else {
    detail.textContent =
      node.type === "context"
        ? `${state.participants.length} chats · ${state.shared.length} shared notes`
        : node.type === "conversation"
          ? `${state.shared.filter((note) => note.author === id).length} shared notes`
          : `Turn ${String(node.turn_id).split("-").at(-1)} · ${state.names[node.participant] || node.participant}`;
    inspector.append(title, detail);
  }
}

async function load(force = false) {
  if (loading) return;
  loading = true;
  try {
    const id = state.viewer_id;
    const data = await api(
      `/state${id ? `?participant=${encodeURIComponent(id)}` : ""}`,
    );
    if (state.viewer_id !== id) return;
    if (
      force ||
      data.state.revision !== state.revision ||
      data.state.model_status !== state.model_status
    )
      accept(data);
    if (syncFailed) {
      status();
      syncFailed = false;
    }
    if (!state.viewer_id && !$("#join-dialog").open) openJoin(false);
  } catch (error) {
    if (error.status === 401 || error.status === 403) {
      state.viewer_id = null;
      state.revision = -1;
      loading = false;
      await load(true);
      return;
    }
    syncFailed = true;
    status(`${error.message}. Retrying automatically…`, true);
  } finally {
    loading = false;
  }
}
async function poll() {
  clearTimeout(pollTimer);
  await load();
  clearTimeout(pollTimer);
  pollTimer = setTimeout(poll, document.hidden ? 5000 : 2000);
}
function openJoin(adding) {
  $("#join-title").textContent = adding
    ? "Add a conversation"
    : "Join the workspace";
  $("#join-description").textContent = adding
    ? "Give this chat a name. It gets its own conversation and branch in the team graph."
    : "Choose your name. Your conversation is private; shared notes connect everyone.";
  $("#join-submit").textContent = adding ? "Add chat" : "Join workspace";
  $("#join-cancel").hidden = !adding;
  $("#join-name").value = "";
  $("#join-error").textContent = "";
  $("#join-dialog").showModal();
  $("#join-name").focus();
}
async function send() {
  const id = state.viewer_id,
    prompt = $("#message-input").value.trim();
  if (!id || !prompt || pending.has(id) || shareChanges.has(id)) return;
  status();
  const turn = {
    prompt,
    response: "",
    visibility: "private",
    sharing: !!state.share[id],
  };
  pending.set(id, turn);
  $("#message-input").value = "";
  drafts.set(id, "");
  render();
  let completed = false;
  try {
    const response = await fetch("/shared-context/api/chat/stream", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ participant: id, prompt }),
    });
    if (!response.ok)
      throw Error(
        (await response.json()).detail || "Could not reach your assistant",
      );
    if (!response.body)
      throw Error("The response could not be streamed. Please try again.");
    const reader = response.body.getReader(),
      decoder = new TextDecoder();
    let buffer = "";
    const handleEvent = (event) => {
      const text = event
        .split("\n")
        .filter((line) => line.startsWith("data:"))
        .map((line) => line.slice(5).trimStart())
        .join("\n");
      if (!text) return;
      const data = JSON.parse(text);
      if (data.type === "token") {
        turn.response += data.text;
        if (state.viewer_id === id) renderMessages();
      } else if (data.type === "done") {
        completed = true;
        pending.delete(id);
        if (state.viewer_id === id) accept(data);
        else load(true);
      } else if (data.type === "error") throw Error(data.message);
    };
    while (true) {
      const { value, done } = await reader.read();
      buffer += done
        ? decoder.decode()
        : decoder.decode(value, { stream: true });
      buffer = buffer.replace(/\r\n/g, "\n");
      const events = buffer.split("\n\n");
      buffer = events.pop() || "";
      events.forEach(handleEvent);
      if (done) {
        if (buffer.trim()) handleEvent(buffer);
        break;
      }
    }
    if (!completed)
      throw Error(
        "The connection ended before the reply finished. Your message is ready to retry.",
      );
  } catch (error) {
    drafts.set(id, prompt);
    if (state.viewer_id === id && !$("#message-input").value)
      $("#message-input").value = prompt;
    status(error.message, true);
  } finally {
    pending.delete(id);
    render();
  }
}
$("#composer").addEventListener("submit", (event) => {
  event.preventDefault();
  send();
});
$("#message-input").addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    send();
  }
});
$("#chat-tabs").addEventListener("click", async (event) => {
  const tab = event.target.closest("[data-participant]");
  if (!tab || tab.dataset.participant === state.viewer_id) return;
  try {
    accept(await api("/select", { participant: tab.dataset.participant }));
  } catch (error) {
    status(error.message, true);
  }
});
$("#share-toggle").addEventListener("click", async () => {
  const id = state.viewer_id;
  if (!id || shareChanges.has(id) || pending.has(id)) return;
  const share = !state.share[id];
  shareChanges.add(id);
  render();
  try {
    const data = await api("/toggle", { participant: id, share });
    if (state.viewer_id === id) accept(data);
    else await load(true);
    status();
  } catch (error) {
    status(`Sharing setting could not be saved: ${error.message}`, true);
  } finally {
    shareChanges.delete(id);
    render();
  }
});
$("#participant-name").addEventListener("change", async (event) => {
  try {
    accept(
      await api("/profile", {
        participant: state.viewer_id,
        name: event.target.value,
      }),
    );
  } catch (error) {
    status(error.message, true);
  }
});
$("#join-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("#join-submit").disabled = true;
  try {
    accept(await api("/join", { name: $("#join-name").value.trim() }));
    $("#join-dialog").close();
    status();
  } catch (error) {
    $("#join-error").textContent = error.message;
  } finally {
    $("#join-submit").disabled = false;
  }
});
$("#join-cancel").addEventListener("click", () => $("#join-dialog").close());
$("#add-chat").addEventListener("click", () => openJoin(!!state.viewer_id));
$("#refresh").addEventListener("click", () => load(true));
$("#graph-filter").addEventListener("change", () => {
  selectedNode = null;
  drawGraph();
});
$("#team-members").addEventListener("click", (event) => {
  const member = event.target.closest("[data-member]");
  if (member) {
    $("#graph-filter").value = member.dataset.member;
    selectedNode = null;
    drawGraph();
  }
});
$("#memory-chart").addEventListener("click", (event) => {
  const button = event.target.closest("[data-select-node]");
  if (button) {
    inspectNode(button.dataset.selectNode);
    $("#graph")
      .querySelector(`[data-node-id="${button.dataset.selectNode}"]`)
      ?.scrollIntoView({ block: "nearest" });
  }
});
$("#graph").addEventListener("click", (event) => {
  const node = event.target.closest("[data-node-id]");
  if (!node || selectedNode === node.dataset.nodeId) clearSelection();
  else inspectNode(node.dataset.nodeId);
});
$("#graph").addEventListener("keydown", (event) => {
  if (event.key === "Escape") clearSelection();
  else if (event.key === "Enter" || event.key === " ") {
    const node = event.target.closest("[data-node-id]");
    if (node) {
      event.preventDefault();
      inspectNode(node.dataset.nodeId);
    }
  }
});
$("#invite").addEventListener("click", () => {
  $("#invite-link").value = teamUrl;
  $("#invite-copy").textContent = "Copy link";
  $("#invite-dialog").showModal();
});
$("#hard-reset").hidden = !["localhost", "127.0.0.1", "::1"].includes(
  window.location.hostname,
);
$("#hard-reset").addEventListener("click", async () => {
  if (
    !window.confirm(
      "Permanently delete every demo chat, participant, shared note, and browser session? This cannot be undone.",
    )
  )
    return;
  const button = $("#hard-reset");
  button.disabled = true;
  try {
    const data = await api("/reset", {});
    drafts.clear();
    pending.clear();
    nodeNumbers.clear();
    nextNodeNumber = 1;
    selectedNode = null;
    state.revision = -1;
    accept(data);
    openJoin(false);
    status("Demo reset. Add a chat to start again.");
  } catch (error) {
    status(error.message, true);
  } finally {
    button.disabled = false;
  }
});
$("#invite-close").addEventListener("click", () => $("#invite-dialog").close());
$("#invite-copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(teamUrl);
    $("#invite-copy").textContent = "Copied";
  } catch {
    $("#invite-link").select();
    $("#invite-hint").textContent =
      "Copy the selected link to invite your team.";
  }
});
document.addEventListener("visibilitychange", () => {
  if (!document.hidden) {
    clearTimeout(pollTimer);
    poll();
  }
});
window.addEventListener("pagehide", () => clearTimeout(pollTimer));
window.addEventListener("resize", drawGraph);
poll();
