const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { JSDOM } = require("jsdom");

const html = fs.readFileSync("src/memora/static/index.html", "utf8");
const script = fs.readFileSync("src/memora/static/app.js", "utf8");
const timestamp = "2026-09-09T14:30:00Z";
function memory(id, owner, content = "Release report") {
  return {
    id,
    content,
    created_by: owner,
    context_tag: "private",
    tags: ["release"],
    access_rules: { owner: [owner], editors: [], viewers: [] },
    perspectives: [],
    created_at: timestamp,
    updated_at: timestamp,
    timestamp,
    accessed_at: timestamp,
    archived_at: null,
    archived: false,
    resolved_perspective: null,
    version: 1,
  };
}
const toolNames = [
  "store",
  "retrieve",
  "list",
  "add_perspective",
  "conflicts",
  "resolve_conflict",
  "archive",
  "update_access",
  "stats",
];
const ok = (structured) => ({
  isError: false,
  content: [{ type: "text", text: JSON.stringify(structured) }],
  structuredContent: structured,
});
async function waitFor(predicate) {
  for (let i = 0; i < 200; i++) {
    if (predicate()) return;
    await new Promise((resolve) => setTimeout(resolve, 5));
  }
  assert.fail("UI did not reach the expected state");
}
function setup(t) {
  const dom = new JSDOM(html, {
    url: "http://127.0.0.1:8000/",
    runScripts: "outside-only",
  });
  t.after(() => dom.window.close());
  const { window } = dom;
  window.HTMLDialogElement.prototype.showModal = function () {
    this.open = true;
  };
  window.HTMLDialogElement.prototype.close = function () {
    this.open = false;
    this.dispatchEvent(new window.Event("close"));
  };
  window.confirm = () => true;
  const backend = {
    events: [
      memory(
        "evt_alice",
        "alice",
        "<img src=x onerror=alert(1)> Release report",
      ),
      memory("evt_bob", "bob", "Bob private memory"),
    ],
    calls: [],
    hold: false,
    pending: null,
    agents: [
      {
        id: "alice",
        role: "owner",
        teams: ["research"],
        is_admin: true,
        disabled: false,
      },
    ],
    activity: [],
    runs: [],
  };
  window.fetch = async (url, options = {}) => {
    const user = options.headers?.Authorization?.replace("Bearer ", "");
    const reply = (body, status = 200) => ({
      ok: status === 200,
      status,
      json: async () => JSON.parse(JSON.stringify(body)),
    });
    if (url === "/health") return reply({ status: "ok" });
    if (!["alice", "bob", "viewer"].includes(user))
      return reply({ detail: "Invalid credentials" }, 401);
    if (url === "/console/identity")
      return reply({
        id: user,
        role: user === "viewer" ? "viewer" : "owner",
        teams: ["research"],
        is_admin: user === "alice",
      });
    if (url.startsWith("/console/activity"))
      return reply({ items: backend.activity, cursor: null });
    if (url === "/console/storage")
      return reply({
        backend: "PostgresStorage",
        mcp_endpoint: "http://127.0.0.1:8000/mcp",
      });
    if (url === "/console/agents" && options.method === "POST") {
      const agent = { ...JSON.parse(options.body), disabled: false };
      backend.agents.push(agent);
      return reply({ ...agent, token: "new-agent-token-shown-once" });
    }
    if (url === "/console/agents") return reply(backend.agents);
    if (url.startsWith("/console/evaluations") && options.method === "POST") {
      const run = {
        id: "run1",
        timestamp,
        benchmark: "baseline",
        report: {
          passed: true,
          recall_accuracy: 1,
          privacy_leakage_pct: 0,
          latency_p95_ms: 5,
        },
      };
      backend.runs.unshift(run);
      return reply(run);
    }
    if (url === "/console/evaluations") return reply(backend.runs);
    if (url === "/console/tools")
      return reply(
        toolNames.map((name) => ({
          name,
          description: `Run ${name}`,
          inputSchema: { type: "object" },
        })),
      );
    const { name, arguments: args } = JSON.parse(options.body);
    backend.calls.push({ user, name, args });
    const visible = () =>
      backend.events.filter((event) => event.created_by === user);
    if (name === "history")
      return reply(
        ok({
          event_id: args.event_id,
          versions: visible().filter((event) => event.id === args.event_id),
        }),
      );
    if (name === "resolve_conflict") {
      const event = backend.events.find((value) => value.id === args.event_id);
      event.resolved_perspective = args.perspective_id;
      event.version++;
      return reply(ok({ event_id: event.id, version: event.version }));
    }
    if (name === "retrieve" || name === "list") {
      const result = reply(
        ok({
          result: visible().filter(
            (event) => !args.query || event.content.includes(args.query),
          ),
        }),
      );
      if (backend.hold) {
        backend.hold = false;
        return new Promise((resolve) => {
          backend.pending = () => resolve(result);
        });
      }
      return result;
    }
    if (name === "stats")
      return reply(
        ok({
          accessible_events: visible().length,
          unresolved_conflicts: 0,
          conflict_rate: 0,
          privacy_leakage_pct: 0,
          avg_event_freshness_hours: 2,
        }),
      );
    if (name === "store") {
      const event = {
        ...memory(`evt_${backend.events.length}`, user, args.content),
        context_tag: args.context_tag,
        tags: args.tags,
        access_rules: args.access_rules ?? {
          owner: [user],
          editors: [],
          viewers: [],
        },
      };
      backend.events.unshift(event);
      return reply(ok({ id: event.id, status: "stored", version: 1 }));
    }
    if (name === "conflicts") {
      if (!visible().some((event) => event.id === args.event_id))
        return reply({
          isError: true,
          content: [{ type: "text", text: "Event not found" }],
        });
      return reply(
        ok({ event_id: args.event_id, perspectives: [], resolution: null }),
      );
    }
    return reply(ok({ status: "ok" }));
  };
  window.eval(
    fs
      .readFileSync("src/memora/static/buildout.js", "utf8")
      .replace("export function", "function") +
      "\nwindow.setupBuildout = setupBuildout;",
  );
  window.eval(script.replace(/^import .*;$/m, ""));
  const $ = (selector) => window.document.querySelector(selector);
  const click = (selector) => $(selector).click();
  const submit = (selector) =>
    $(selector).dispatchEvent(
      new window.Event("submit", { bubbles: true, cancelable: true }),
    );
  async function connect(user = "alice") {
    click("#connect-button");
    $("#agent-token").value = user;
    submit("#connect-form");
    await waitFor(
      () =>
        $("#identity-name").textContent === user &&
        !$("#refresh-button").disabled,
    );
  }
  return { window, $, click, submit, backend, connect };
}

test("connect, render memory safely, inspect SDK result, and disconnect", async (t) => {
  const { $, click, connect, window } = setup(t);
  assert.equal($("#new-memory").disabled, true);
  await connect();
  assert.equal($("#metric-events").textContent, "1");
  assert.match($(".row-title").textContent, /<img src=x/);
  assert.equal($("#memory-list img"), null);
  assert.equal($("#detail-panel img"), null);
  assert.match($("#response-json").textContent, /structuredContent/);
  click("#response-tab");
  assert.equal($("#response-panel").classList.contains("hidden"), false);
  click("#disconnect-button");
  assert.equal($("#identity-name").textContent, "No agent connected");
  assert.equal($(".memory-row"), null);
  assert.doesNotMatch($("#response-json").textContent, /evt_alice/);
  assert.equal(window.localStorage.length, 0);
  assert.equal(window.sessionStorage.length, 0);
});

test("activity view clears a result when the server redacts access", async (t) => {
  const { $, click, connect, backend } = setup(t);
  await connect();
  backend.activity = [
    {
      id: "call1",
      tool: "store",
      user_id: "alice",
      transport: "stdio",
      timestamp,
      duration_ms: 12,
      status: "success",
      result: { content: "Shared response" },
      arguments: {},
    },
  ];
  click('[data-view="activity"]');
  await waitFor(() => $(".activity-row"));
  click(".activity-row");
  assert.match($("#activity-response").textContent, /Shared response/);
  backend.activity = [];
  click("#activity-refresh");
  await waitFor(() => !$(".activity-row"));
  assert.doesNotMatch($("#activity-response").textContent, /Shared response/);
});

test("administrator creates an agent and token is cleared on dismissal", async (t) => {
  const { $, click, submit, connect, backend } = setup(t);
  await connect();
  click('[data-view="agents"]');
  await waitFor(() => $(".agent-card"));
  click("#create-agent");
  $("#agent-id").value = "researcher";
  $("#agent-teams").value = "research";
  submit("#agent-form");
  await waitFor(() => $("#token-dialog").open);
  assert.equal($("#issued-token").value, "new-agent-token-shown-once");
  assert.equal(backend.agents.length, 2);
  $("#token-dialog").close();
  assert.equal($("#issued-token").value, "");
});

test("evaluation view runs a benchmark and displays its persisted result", async (t) => {
  const { $, click, connect } = setup(t);
  await connect();
  click('[data-view="evaluations"]');
  click("#run-benchmark");
  await waitFor(
    () => $("#benchmark-status").textContent === "Acceptance checks passed",
  );
  assert.match($("#evaluation-response").textContent, /"recall_accuracy": 1/);
  assert.equal($(".evaluation-row") !== null, true);
});

test("conflict review submits selected perspective and expected version through a form", async (t) => {
  const { $, click, submit, connect, backend } = setup(t);
  backend.events[0].perspectives = [
    {
      id: "per_a",
      author: "alice",
      interpretation: "Routine",
      confidence: 0.9,
      timestamp,
    },
    {
      id: "per_b",
      author: "bob",
      interpretation: "Urgent",
      confidence: 0.7,
      timestamp,
    },
  ];
  await connect();
  click(".resolve-perspective");
  await waitFor(() => $("#review-dialog").open);
  $("#review-reason").value = "Logs confirm the initial interpretation";
  submit("#review-form");
  await waitFor(() =>
    backend.calls.some((call) => call.name === "resolve_conflict"),
  );
  await waitFor(() => $("#notice").textContent.includes("Decision recorded"));
  const call = backend.calls.find((call) => call.name === "resolve_conflict");
  assert.equal(call.args.expected_version, 1);
  assert.equal(call.args.perspective_id, "per_a");
});

test("new memory form stores then selects the result without losing its MCP response", async (t) => {
  const { $, click, connect, submit, backend } = setup(t);
  await connect();
  click("#new-memory");
  $("#store-content").value = "A new browser memory";
  $("#store-tags").value = "browser, release";
  submit("#store-form");
  await waitFor(() => $("#notice").textContent.includes("Memory stored"));
  assert.equal(backend.events.length, 3);
  assert.match($("#detail-panel h3").textContent, /A new browser memory/);
  assert.match($("#response-json").textContent, /"status": "stored"/);
  assert.equal($("#store-dialog").open, false);
});

test("tool explorer executes valid JSON and displays tool errors", async (t) => {
  const { $, click, connect } = setup(t);
  await connect();
  click('[data-view="tools"]');
  $("#tool-select").value = "conflicts";
  $("#tool-arguments").value = '{"event_id":"evt_bob"}';
  click("#run-tool");
  await waitFor(() => $("#tool-result-state").textContent === "ERROR");
  assert.match($("#tool-result-json").textContent, /Event not found/);
  assert.match($("#notice").textContent, /Event not found/);
  await waitFor(() => !$("#run-tool").disabled);
  $("#tool-arguments").value = "[]";
  click("#run-tool");
  await waitFor(() => $("#notice").textContent.includes("JSON object"));
});

test("switching agents clears data and a late response cannot repopulate it", async (t) => {
  const { $, click, connect, backend } = setup(t);
  await connect();
  backend.hold = true;
  click("#refresh-button");
  await waitFor(() => backend.pending);
  click("#disconnect-button");
  backend.pending();
  await new Promise((resolve) => setTimeout(resolve, 20));
  assert.equal($(".memory-row"), null);
  assert.doesNotMatch($("#response-json").textContent, /evt_alice/);
  await connect("bob");
  assert.equal($(".row-title").textContent, "Bob private memory");
  assert.doesNotMatch($("#response-json").textContent, /evt_alice/);
});

test("viewer cannot open new memory flow and failed connection stays locked", async (t) => {
  const { $, click, submit, connect } = setup(t);
  click("#connect-button");
  $("#agent-token").value = "invalid";
  submit("#connect-form");
  await waitFor(
    () => $("#connect-error").textContent === "Invalid credentials",
  );
  assert.equal($("#new-memory").disabled, true);
  await connect("viewer");
  assert.equal($("#new-memory").disabled, true);
  assert.equal($("#metric-events").textContent, "0");
});
