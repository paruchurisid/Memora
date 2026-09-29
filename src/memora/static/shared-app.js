import { drawMemoryGraph } from "./memory-graph.js";
const ids = ["participant-a", "participant-b"],
  state = {
    share: {},
    memory: {},
    shared: [],
    names: { "participant-a": "Alex", "participant-b": "Jordan" },
  };
const $ = (s, r = document) => r.querySelector(s),
  esc = (v) =>
    String(v ?? "").replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
async function api(path, options = {}) {
  const r = await fetch(`/shared-context/api${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-Memora-Participant": "workspace",
      ...(options.headers || {}),
    },
  });
  const d = await r.json();
  if (!r.ok) throw Error(d.detail || "Request failed");
  return d;
}
function render() {
  for (const id of ids) {
    const panel = document.querySelector(`[data-participant="${id}"]`),
      turns = state.memory[id] || [];
    $(".share-checkbox", panel).checked = !!state.share[id];
    $(".participant-name", panel).value = state.names[id] || id;
    $(".messages", panel).innerHTML = turns.length
      ? turns
          .map(
            (t) =>
              `<div class="message user"><div><small>${esc(state.names[id] || id)}</small><div class="bubble">${esc(t.prompt)}</div></div></div><div class="message assistant"><div><small>Local assistant</small><div class="bubble">${esc(t.response)}${t.visibility === "shared" ? "<br><small>✓ Shared a summary</small>" : ""}</div></div></div>`,
          )
          .join("")
      : '<div class="empty-chat">Start a conversation. Shared notes will appear in the center.</div>';
    $(".messages", panel).scrollTop = $(".messages", panel).scrollHeight;
  }
  drawMemoryGraph(state);
}
async function load() {
  const d = await api("/state");
  Object.assign(state, d.state);
  render();
  $("#model-status").textContent =
    state.mode === "live"
      ? `Local model · ${state.model}`
      : "Local model · mock";
}
async function send(panel) {
  const id = panel.dataset.participant,
    prompt = $("textarea", panel).value.trim();
  if (!prompt) return;
  const button = $("button", panel);
  button.disabled = true;
  try {
    const d = await api("/chat", {
      method: "POST",
      body: JSON.stringify({ participant: id, prompt }),
    });
    Object.assign(state, d.state);
    $("textarea", panel).value = "";
    render();
  } catch (e) {
    alert(e.message);
  } finally {
    button.disabled = false;
  }
}
document.querySelectorAll(".chat-panel").forEach((panel) => {
  $(".composer", panel).addEventListener("submit", (e) => {
    e.preventDefault();
    send(panel);
  });
  $("textarea", panel).addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send(panel);
    }
  });
  $(".share-checkbox", panel).addEventListener("change", async (e) => {
    state.share[panel.dataset.participant] = e.target.checked;
    await api("/toggle", {
      method: "POST",
      body: JSON.stringify({
        participant: panel.dataset.participant,
        share: e.target.checked,
      }),
    });
    render();
  });
  $(".participant-name", panel).addEventListener("change", (e) => {
    state.names[panel.dataset.participant] =
      e.target.value.trim() || panel.dataset.participant;
    render();
  });
});
$("#refresh").addEventListener("click", load);
$("#reset").addEventListener("click", async () => {
  if (confirm("Clear both conversations and the shared context?")) {
    const d = await api("/reset", { method: "POST", body: "{}" });
    Object.assign(state, d.state);
    render();
  }
});
load().catch((e) => alert(e.message));
