const $ = (selector) => document.querySelector(selector);
const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
let token = "",
  filter = "pending",
  state = { suggestions: [], pages: [] },
  busy = false,
  asking = false,
  loading = false;
const embedded = location.pathname === "/ktp/assistant";
if (embedded) document.body.classList.add("embedded");
function notice(message = "") {
  $("#notice").textContent = message;
}
async function request(path, body, raw = false, useToken = true) {
  const response = await fetch(path, {
    method: body === undefined ? "GET" : "POST",
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json",
      ...(token && useToken ? { Authorization: `Bearer ${token}` } : {}),
    },
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const result = await response.json();
      if (typeof result.detail === "string") message = result.detail;
    } catch {}
    throw new Error(message);
  }
  return raw ? response.text() : response.json();
}
async function load(force = false) {
  if (busy || loading) return;
  loading = true;
  try {
    const editing = !force && !!$("#suggestions details[open]");
    const displayed = state.suggestions;
    state = await request("/ktp/api/state");
    // Keep the displayed version so a concurrent reviewer cannot be overwritten.
    if (editing) state.suggestions = displayed;
    renderStatus();
    if (!editing) renderSuggestions();
  } catch (error) {
    notice(error.message);
  } finally {
    loading = false;
  }
}
function renderStatus() {
  $("#pending-count").textContent = (state.suggestions || []).filter(
    (s) => s.status === "pending",
  ).length;
  $("#join-box").hidden = state.joined || embedded;
  $("#sync").disabled = !state.can_review || busy;
  $("#reviewer-open").textContent = state.can_review
    ? "Disconnect reviewer"
    : "Reviewer access";
  $("#sync-status").textContent = state.synced_at
    ? `${state.page_count} pages · Synced ${new Date(state.synced_at * 1000).toLocaleString()} · ${state.source_connected ? "Wiki source connected" : "Markdown export available"}`
    : "The wiki has not been synced yet. Connect a reviewer to import the published pages.";
  $("#corpus-status").textContent = state.synced_at
    ? `${state.page_count} published pages · ${state.section_count} searchable sections`
    : "A reviewer needs to sync the wiki before you can ask questions.";
}
function renderSuggestions() {
  const suggestions = (state.suggestions || [])
    .filter((s) => s.status === filter)
    .reverse();
  $("#suggestions").innerHTML = suggestions.length
    ? suggestions
        .map((s) => {
          const canEdit = state.can_review && s.status === "pending";
          return `<article class="suggestion" data-id="${esc(s.id)}"><span class="pill">${esc(s.status === "pending" ? "Needs review" : s.status)}</span><h3>${esc(s.title)}</h3><div class="meta">${esc(s.author)} · Turn ${esc(s.source_turn)} · ${esc(new Date(s.created_at * 1000).toLocaleDateString())}</div><details><summary>Read source & review changes</summary><label>Shared source message</label><div class="source">${esc(s.source_prompt)}</div><label>Target wiki page</label><select class="target" aria-label="Target wiki page" ${canEdit ? "" : "disabled"}>${state.pages.map((p) => `<option value="${esc(p.url)}" ${p.url === s.target ? "selected" : ""}>${esc(p.title)}</option>`).join("")}</select><label>Published page · comparison snapshot</label><div class="existing">${esc(s.before || "Sync the wiki and refresh this comparison before approval.")}</div><label>Proposed addition · verify facts before approving</label><textarea class="proposed" maxlength="12000" aria-label="Proposed wiki addition" ${canEdit ? "" : "readonly"}>${esc(s.content)}</textarea><div class="actions">${canEdit ? '<button class="button subtle" data-action="edit">Save & refresh comparison</button><button class="button primary" data-action="approve">Approve</button><button class="button danger" data-action="reject">Reject</button>' : ""}${state.can_review && ["approved", "staged", "published"].includes(s.status) ? '<button class="button subtle" data-action="export">Export Markdown ↓</button>' : ""}${state.can_review && s.status === "approved" && state.source_connected ? '<button class="button primary" data-action="stage">Stage in wiki source</button>' : ""}</div><p class="muted">${esc(s.status === "approved" ? "Approved. Export or stage this addition, deploy the wiki, then sync to confirm publication." : s.status === "staged" ? "Written to the connected source. Deploy the wiki, then sync to confirm publication." : s.status === "pending" ? "Approval is restricted to workspace administrators. Suggestions stay out of assistant answers." : s.status === "published" ? "Confirmed in the deployed wiki. Available to the assistant." : "Rejected. This suggestion will not enter the wiki.")} </p><div class="meta">${s.history.map((h) => esc(`${h.action}${h.actor ? ` by ${h.actor}` : ""}`)).join(" → ")}</div></details></article>`;
        })
        .join("")
    : `<div class="empty"><h3>${filter === "pending" ? "Room for the next good idea" : `No ${esc(filter)} suggestions yet`}</h3><p>${filter === "pending" ? "Turn on Share notes in a conversation and discuss KTP. A draft will appear here for review." : "Suggestions appear here as they move through review and publication."}</p></div>`;
}
async function mutate(action) {
  if (busy) return;
  busy = true;
  try {
    await action();
    notice();
    state = await request("/ktp/api/state");
    renderStatus();
    renderSuggestions();
  } catch (error) {
    notice(error.message);
  } finally {
    busy = false;
    $("#sync").disabled = !state.can_review;
  }
}
$("#suggestions").addEventListener("click", (event) => {
  const button = event.target.closest("[data-action]");
  if (!button || busy) return;
  const card = button.closest("[data-id]"),
    suggestion = state.suggestions.find((s) => s.id === card.dataset.id);
  const action = button.dataset.action;
  mutate(async () => {
    if (action === "export") {
      const markdown = await request(
        `/ktp/api/suggestions/${suggestion.id}/export`,
        undefined,
        true,
      );
      const url = URL.createObjectURL(
        new Blob([markdown], { type: "text/markdown" }),
      );
      const link = document.createElement("a");
      link.href = url;
      link.download = "ktp-wiki-update.md";
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      return;
    }
    if (action === "stage")
      return request(`/ktp/api/suggestions/${suggestion.id}/stage`, {
        version: suggestion.version,
      });
    const content = card.querySelector(".proposed").value,
      target = card.querySelector(".target").value;
    if (
      action === "approve" &&
      (content !== suggestion.content || target !== suggestion.target)
    ) {
      throw new Error(
        "Save your changes and review the refreshed comparison before approving.",
      );
    }
    await request(`/ktp/api/suggestions/${suggestion.id}/review`, {
      action,
      version: suggestion.version,
      ...(action === "edit" ? { content, target } : {}),
    });
  });
});
$(".filters").addEventListener("click", (event) => {
  const button = event.target.closest("[data-filter]");
  if (!button || busy) return;
  filter = button.dataset.filter;
  document
    .querySelectorAll("[data-filter]")
    .forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
  renderSuggestions();
});
$("#sync").addEventListener("click", () =>
  mutate(async () => {
    $("#sync").disabled = true;
    $("#sync-status").textContent = "Syncing published wiki…";
    await request("/ktp/api/sync", {});
  }),
);
$("#join-form").addEventListener("submit", (event) => {
  event.preventDefault();
  mutate(() =>
    request("/shared-context/api/join", { name: $("#join-name").value.trim() }),
  );
});
$("#reviewer-open").addEventListener("click", () => {
  if (token) {
    token = "";
    notice();
    load(true);
  } else $("#reviewer-dialog").showModal();
});
$("#reviewer-cancel").addEventListener("click", () => {
  $("#reviewer-token").value = "";
  $("#reviewer-dialog").close();
});
$("#reviewer-dialog").addEventListener("close", () => {
  $("#reviewer-token").value = "";
});
$("#reviewer-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (busy) return;
  busy = true;
  token = $("#reviewer-token").value.trim();
  try {
    const next = await request("/ktp/api/state");
    if (!next.can_review)
      throw new Error(
        "This account does not have workspace administrator access.",
      );
    state = next;
    $("#reviewer-token").value = "";
    $("#reviewer-error").textContent = "";
    $("#reviewer-dialog").close();
    notice();
    renderStatus();
    renderSuggestions();
  } catch (error) {
    token = "";
    $("#reviewer-error").textContent = error.message;
  } finally {
    busy = false;
    $("#sync").disabled = !state.can_review;
  }
});
function addMessage(text, role = "assistant") {
  const message = document.createElement("div");
  message.className = `message ${role}`;
  message.textContent = text;
  $("#assistant-messages").append(message);
  message.scrollIntoView({ block: "nearest" });
  return message;
}
async function ask(question) {
  if (asking || !question.trim()) return;
  asking = true;
  $("#ask-submit").disabled = true;
  $(".welcome")?.remove();
  addMessage(question, "user");
  $("#question").value = "";
  const answer = addMessage("Searching the published wiki…");
  try {
    const result = await request("/ktp/api/ask", { question }, false, false);
    answer.textContent = result.answer;
    for (const source of result.sources) {
      const link = document.createElement("a");
      link.className = "source-link";
      link.href = source.url;
      link.target = "_blank";
      link.rel = "noopener";
      link.textContent = `[${source.number}] ${source.title} ↗`;
      const excerpt = document.createElement("small");
      excerpt.textContent = source.excerpt;
      link.append(excerpt);
      answer.append(link);
    }
  } catch (error) {
    answer.textContent = error.message;
    $("#question").value = question;
  } finally {
    asking = false;
    $("#ask-submit").disabled = false;
  }
}
$("#ask-form").addEventListener("submit", (event) => {
  event.preventDefault();
  ask($("#question").value.trim());
});
$("#assistant-messages").addEventListener("click", (event) => {
  const starter = event.target.closest("[data-question]");
  if (starter) ask(starter.dataset.question);
});
await load();
if (!embedded)
  setInterval(() => {
    if (!document.hidden) load();
  }, 5000);
