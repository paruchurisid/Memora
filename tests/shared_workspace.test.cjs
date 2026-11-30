const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { spawnSync } = require("node:child_process");
const { JSDOM } = require("jsdom");
const html = fs.readFileSync("src/memora/static/index.html", "utf8");
const script = fs.readFileSync("src/memora/static/shared-app.js", "utf8");

// Use the actual server serializer: the old string-only fixtures hid the numeric-ID crash.
const generated = spawnSync(
  "uv",
  [
    "run",
    "python",
    "-c",
    `
import os, json
os.environ['LLM_MODEL'] = ''
from memora.shared_context import SharedContext
context = SharedContext()
ids = []
for index in range(8):
    _, participant = context.join(f'Member {index + 1}')
    ids.append(participant)
    context.toggle(participant, True)
    for turn in range(3):
        context.chat(participant, 'Plan snacks <img src=x onerror=alert(1)>' if index == 0 else f'Plan a team picnic {index} {turn}')
print(json.dumps(context.snapshot(ids[0], [ids[0]])))
`,
  ],
  { encoding: "utf8" },
);
assert.equal(generated.status, 0, generated.stderr);
const fixture = JSON.parse(generated.stdout);
const copy = (value) => JSON.parse(JSON.stringify(value));
const response = (state) => ({
  ok: true,
  json: async () => ({
    state: copy(state),
    team_url: "http://192.168.1.10:8000/",
  }),
});

test("private turns appear beside their owner without a shared-context edge", async (t) => {
  const current = copy(fixture);
  const owner = current.viewer_id;
  const privateId = `turn-${owner}-999`;
  current.memory[owner].push({
    id: 999,
    prompt: "Private plan",
    response: "Only for this chat",
    visibility: "private",
  });
  current.graph.nodes.push({
    id: privateId,
    type: "exchange",
    visibility: "private",
    participant: owner,
    turn_id: 999,
    label: "Private plan",
    content: '["Private plan","Only for this chat"]',
  });
  current.graph.edges.push({
    id: `private-${privateId}`,
    source: owner,
    target: privateId,
    type: "private",
  });
  const { document, window } = workspace(t, async () => response(current));
  await until(() => document.querySelector(`[data-node-id="${privateId}"]`));
  assert.equal(
    document.querySelectorAll(`.graph-edge[data-target="${privateId}"]`).length,
    1,
  );
  assert.equal(
    document.querySelector(`.graph-edge[data-target="${privateId}"]`).dataset
      .source,
    owner,
  );
  assert.equal(
    document
      .querySelector(`.graph-edge[data-target="${privateId}"]`)
      .classList.contains("private"),
    true,
  );
  assert.match(
    document.querySelector(`[data-chart-node="${privateId}"]`).textContent,
    /Private turn/,
  );
  document
    .querySelector(`[data-node-id="${privateId}"]`)
    .dispatchEvent(new window.MouseEvent("click", { bubbles: true }));
  assert.match(
    document.querySelector("#graph-inspector").textContent,
    /Private turn/,
  );
  assert.equal(document.querySelectorAll(".graph-edge.is-related").length, 1);
});

test("local reset clears the workspace and returns to join", async (t) => {
  const empty = {
    ...fixture,
    revision: 0,
    viewer_id: null,
    participants: [],
    names: {},
    owned_participants: [],
    memory: {},
    shared: [],
    graph: { nodes: [], edges: [] },
  };
  const paths = [];
  const { document, window } = workspace(t, async (path) => {
    paths.push(path);
    return response(path.endsWith("/reset") ? empty : fixture);
  });
  window.confirm = () => true;
  await until(
    () => document.querySelectorAll(".graph-node-conversation").length === 8,
  );
  assert.equal(document.querySelector("#hard-reset").hidden, false);
  document.querySelector("#hard-reset").click();
  await until(() => document.querySelector("#join-dialog").open);
  assert.ok(paths.some((path) => path.endsWith("/reset")));
  assert.equal(document.querySelectorAll(".graph-node-conversation").length, 0);
  assert.equal(
    document.querySelector("#team-count").textContent,
    "0 chats in this workspace · Syncs automatically",
  );
});
async function until(predicate) {
  for (let i = 0; i < 100; i++) {
    if (predicate()) return;
    await new Promise((resolve) => setTimeout(resolve, 5));
  }
  assert.fail("The expected UI update did not occur");
}
function workspace(t, fetch) {
  const dom = new JSDOM(html, {
    url: "http://127.0.0.1:8000/",
    runScripts: "outside-only",
  });
  t.after(() => dom.window.close());
  dom.window.HTMLDialogElement.prototype.showModal = function () {
    this.setAttribute("open", "");
  };
  dom.window.HTMLDialogElement.prototype.close = function () {
    this.removeAttribute("open");
  };
  let poll;
  dom.window.setTimeout = (callback) => {
    poll = callback;
    return 1;
  };
  dom.window.clearTimeout = () => {};
  dom.window.fetch = fetch;
  dom.window.TextDecoder = TextDecoder;
  dom.window.eval(script);
  return {
    window: dom.window,
    document: dom.window.document,
    poll: () => poll(),
  };
}

test("actual backend numeric IDs render all eight member branches with note provenance", async (t) => {
  const { document, window } = workspace(t, async () => response(fixture));
  await until(
    () => document.querySelectorAll(".graph-node-conversation").length === 8,
  );
  assert.equal(
    document.querySelectorAll(".graph-node-note").length,
    fixture.shared.length,
  );
  assert.equal(
    document.querySelectorAll(".graph-node-exchange").length,
    fixture.shared.length,
  );
  assert.equal(document.querySelectorAll(".graph-edge.member").length, 8);
  const sharedTurn = fixture.graph.nodes.find(
    (node) => node.type === "exchange",
  );
  assert.ok(
    [...document.querySelectorAll(".graph-edge.conversation")].some(
      (edge) =>
        edge.dataset.source === sharedTurn.participant &&
        edge.dataset.target === sharedTurn.id,
    ),
  );
  assert.equal(document.querySelector("#graph img"), null);
  assert.equal(document.querySelectorAll("#chat-tabs button").length, 1);
  assert.match(document.querySelector("#team-count").textContent, /8 chats/);
  const note = [...document.querySelectorAll(".graph-node-note")].find(
    (element) => element.getAttribute("aria-label").includes("<img"),
  );
  assert.ok(note);
  note.dispatchEvent(
    new window.KeyboardEvent("keydown", { key: "Enter", bubbles: true }),
  );
  assert.equal(note.getAttribute("aria-pressed"), "true");
  assert.match(
    document.querySelector("#graph-inspector").textContent,
    /Member 1.*Turn [0-9]+/s,
  );
  assert.ok(document.querySelectorAll(".graph-edge.is-related").length >= 3);
  note.dispatchEvent(
    new window.KeyboardEvent("keydown", { key: "Escape", bubbles: true }),
  );
  assert.equal(document.querySelectorAll(".graph-edge.is-dimmed").length, 0);
  const filter = document.querySelector("#graph-filter");
  filter.value = fixture.viewer_id;
  filter.dispatchEvent(new window.Event("change"));
  assert.equal(document.querySelectorAll(".graph-node-conversation").length, 1);
  assert.equal(document.querySelectorAll(".graph-node-note").length, 3);
  assert.equal(document.querySelectorAll(".graph-node-exchange").length, 3);
  for (const rect of document.querySelectorAll(".node-card")) {
    assert.ok(Number.isFinite(Number(rect.getAttribute("cy"))));
  }
  window.innerWidth = 390;
  window.dispatchEvent(new window.Event("resize"));
  assert.match(
    document.querySelector("#graph").getAttribute("viewBox"),
    /^0 0 390 /,
  );
  for (const rect of document.querySelectorAll(".node-card")) {
    assert.ok(Number(rect.getAttribute("cx")) >= 0);
    assert.ok(
      Number(rect.getAttribute("cx")) + Number(rect.getAttribute("r")) <= 390,
    );
  }
});

test("add chat, switch chat, and live team updates preserve the current draft", async (t) => {
  let current = copy(fixture);
  const original = current.viewer_id;
  const histories = { [original]: copy(current.memory[original]) };
  const { document, window, poll } = workspace(t, async (url, options) => {
    const body = options?.body ? JSON.parse(options.body) : {};
    if (url.endsWith("/join")) {
      current.participants.push({ id: "new-chat", name: body.name });
      current.names["new-chat"] = body.name;
      current.owned_participants.push("new-chat");
      current.viewer_id = "new-chat";
      current.graph.nodes.push({
        id: "new-chat",
        type: "conversation",
        label: body.name,
      });
      current.graph.edges.push({
        source: "shared-context",
        target: "new-chat",
        type: "member",
      });
      histories["new-chat"] = [];
      current.revision++;
    } else if (url.endsWith("/select")) current.viewer_id = body.participant;
    current.memory = { [current.viewer_id]: histories[current.viewer_id] };
    return response(current);
  });
  await until(
    () => document.querySelectorAll(".graph-node-conversation").length === 8,
  );
  document.querySelector("#message-input").value = "Keep my draft";
  document.querySelector("#add-chat").click();
  document.querySelector("#join-name").value = "Travel planning";
  document
    .querySelector("#join-form")
    .dispatchEvent(
      new window.Event("submit", { cancelable: true, bubbles: true }),
    );
  await until(
    () => document.querySelectorAll("#chat-tabs button").length === 2,
  );
  assert.equal(document.querySelector("#message-input").value, "");
  assert.match(
    document.querySelector("#messages").textContent,
    /Start your conversation/,
  );
  document.querySelector(`[data-participant="${original}"]`).click();
  await until(
    () => document.querySelector("#message-input").value === "Keep my draft",
  );
  current.participants.push({ id: "teammate-nine", name: "New teammate" });
  current.names["teammate-nine"] = "New teammate";
  current.graph.nodes.push({
    id: "teammate-nine",
    type: "conversation",
    label: "New teammate",
  });
  current.graph.edges.push({
    source: "shared-context",
    target: "teammate-nine",
    type: "member",
  });
  current.revision++;
  await poll();
  assert.equal(
    document.querySelectorAll(".graph-node-conversation").length,
    10,
  );
  assert.equal(document.querySelector("#message-input").value, "Keep my draft");
  assert.equal(document.querySelectorAll("#chat-tabs button").length, 2);
});

test("streaming handles split UTF-8 and prevents duplicate sends while a reply is pending", async (t) => {
  let release;
  const gate = new Promise((resolve) => {
    release = resolve;
  });
  let requests = 0;
  const complete = copy(fixture);
  complete.revision++;
  complete.memory[complete.viewer_id].push({
    id: 90,
    prompt: "Hello",
    response: "Hello team 🌿",
    visibility: "private",
  });
  const { document, window } = workspace(t, async (url) => {
    if (!url.endsWith("/chat/stream")) return response(fixture);
    requests++;
    await gate;
    const events =
      `data: ${JSON.stringify({ type: "token", text: "Hello team 🌿" })}\n\n` +
      `data: ${JSON.stringify({ type: "done", state: complete })}`;
    const bytes = new TextEncoder().encode(events);
    return {
      ok: true,
      body: new ReadableStream({
        start(controller) {
          for (let i = 0; i < bytes.length; i += 7)
            controller.enqueue(bytes.slice(i, i + 7));
          controller.close();
        },
      }),
    };
  });
  await until(
    () => document.querySelectorAll(".graph-node-conversation").length === 8,
  );
  const input = document.querySelector("#message-input");
  input.value = "Hello";
  input.dispatchEvent(
    new window.KeyboardEvent("keydown", { key: "Enter", bubbles: true }),
  );
  input.value = "Hello again";
  input.dispatchEvent(
    new window.KeyboardEvent("keydown", { key: "Enter", bubbles: true }),
  );
  assert.equal(requests, 1);
  assert.equal(document.querySelector("#send").disabled, true);
  assert.equal(document.querySelector("#share-toggle").disabled, true);
  release();
  await until(() => !document.querySelector("#send").disabled);
  assert.equal(
    [...document.querySelectorAll(".message.assistant .bubble")].at(-1)
      .firstChild.textContent,
    "Hello team 🌿",
  );
  assert.equal(document.querySelector("#message-input").value, "Hello again");
  assert.equal(document.querySelector("#share-toggle").disabled, false);
});

test("share switch saves On and Off, blocks sending during save, and stays confirmed after failure", async (t) => {
  const current = copy(fixture);
  current.share[current.viewer_id] = false;
  let release,
    fail = false,
    chats = 0;
  const requests = [];
  const { document, window, poll } = workspace(t, async (url, options) => {
    if (url.endsWith("/toggle")) {
      const body = JSON.parse(options.body);
      requests.push(body);
      await new Promise((resolve) => {
        release = resolve;
      });
      if (fail)
        return {
          ok: false,
          status: 503,
          json: async () => ({ detail: "Try again" }),
        };
      current.share[body.participant] = body.share;
      current.revision++;
    }
    if (url.endsWith("/chat/stream")) chats++;
    return response(current);
  });
  const toggle = document.querySelector("#share-toggle");
  await until(() => !toggle.disabled);
  assert.equal(toggle.tagName, "BUTTON");
  assert.equal(toggle.getAttribute("role"), "switch");
  assert.equal(
    document.querySelector('.chat-panel input[type="checkbox"]'),
    null,
  );
  assert.equal(toggle.getAttribute("aria-checked"), "false");
  assert.match(
    document.querySelector("#share-help").textContent,
    /Off.*stay private/,
  );
  toggle.click();
  assert.equal(toggle.disabled, true);
  assert.equal(toggle.getAttribute("aria-busy"), "true");
  assert.equal(document.querySelector("#send").disabled, true);
  document.querySelector("#message-input").value = "Do not send until saved";
  document
    .querySelector("#message-input")
    .dispatchEvent(
      new window.KeyboardEvent("keydown", { key: "Enter", bubbles: true }),
    );
  current.revision++;
  await poll();
  assert.equal(toggle.disabled, true);
  assert.equal(chats, 0);
  release();
  await until(() => !toggle.disabled);
  assert.equal(toggle.getAttribute("aria-checked"), "true");
  assert.match(
    document.querySelector("#share-help").textContent,
    /On.*team graph/,
  );
  toggle.click();
  release();
  await until(() => !toggle.disabled);
  assert.equal(toggle.getAttribute("aria-checked"), "false");
  assert.match(
    document.querySelector("#share-help").textContent,
    /Previously shared notes remain/,
  );
  assert.deepEqual(
    requests.map((request) => request.share),
    [true, false],
  );
  assert.ok(
    requests.every((request) => request.participant === current.viewer_id),
  );
  fail = true;
  toggle.click();
  release();
  await until(() => !toggle.disabled);
  assert.equal(toggle.getAttribute("aria-checked"), "false");
  assert.match(
    document.querySelector("#workspace-status").textContent,
    /could not be saved/,
  );
  assert.equal(document.querySelector("#send").disabled, false);
  assert.equal(
    document.querySelector("#message-input").value,
    "Do not send until saved",
  );
});
