const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { spawnSync } = require("node:child_process");
const { JSDOM } = require("jsdom");
const html = fs.readFileSync("src/memora/static/incidents.html", "utf8");
const script = fs.readFileSync("src/memora/static/incidents.js", "utf8");

// Exercise the real incident serializer so fixtures track the server's record shape.
const python =
  process.platform === "win32"
    ? ".venv/Scripts/python.exe"
    : ".venv/bin/python";
const runner = fs.existsSync(python) ? python : "uv";
const pythonArgs = runner === "uv" ? ["run", "python"] : [];
const generated = spawnSync(
  runner,
  [
    ...pythonArgs,
    "-c",
    `
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from memora.incidents import IncidentStore, IncidentCreate, IncidentUpdate
actor = {'id': 'sam', 'name': 'Sam', 'kind': 'human', 'can_write': True}
agent = {'id': 'agent', 'name': 'Investigator', 'kind': 'agent', 'can_write': True}
with TemporaryDirectory() as temporary:
    store = IncidentStore(Path(temporary) / 'incidents.json')
    incident = store.create(actor, IncidentCreate(title='Checkout errors', summary='Checkout requests are failing.', affected_service='checkout-api', severity='SEV2', owner='Sam'))
    incident = store.add_update(actor, incident['id'], IncidentUpdate(kind='hypothesis', content='Connection pool exhaustion after deploy.'))
    incident = store.add_update(agent, incident['id'], IncidentUpdate(kind='evidence', content='Pool utilization is 100%.', source_url='https://metrics.example.com/pool'))
    incident = store.add_update(agent, incident['id'], IncidentUpdate(kind='summary', content='Pool saturation is the current lead.', source_update_ids=[incident['updates'][-1]['id']]))
    print(json.dumps({'incidents': store.list(), 'actor': actor}))
`,
  ],
  { encoding: "utf8" },
);
assert.equal(generated.status, 0, generated.stderr);
const fixture = JSON.parse(generated.stdout);
const copy = (value) => JSON.parse(JSON.stringify(value));
const response = (body, status = 200) => ({
  ok: status >= 200 && status < 300,
  status,
  json: async () => copy(body),
});
const stateResponse = (state = fixture) => response(state);
const current = () => copy(fixture.incidents[0]);

async function until(predicate) {
  for (let i = 0; i < 100; i += 1) {
    if (predicate()) return;
    await new Promise((resolve) => setTimeout(resolve, 5));
  }
  assert.fail("Expected incident UI update did not occur");
}
function workspace(t, fetch, path = "/incidents") {
  const dom = new JSDOM(html, {
    url: "http://127.0.0.1:8000" + path,
    runScripts: "outside-only",
    pretendToBeVisual: true,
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
  dom.window.clearTimeout = () => {
    poll = null;
  };
  dom.window.fetch = fetch;
  dom.window.TextDecoder = TextDecoder;
  dom.window.eval(script);
  return {
    window: dom.window,
    document: dom.window.document,
    poll: () => poll?.(),
    hasPoll: () => !!poll,
  };
}
function setValue(ui, selector, value) {
  const input = ui.document.querySelector(selector);
  input.value = value;
  input.dispatchEvent(new ui.window.Event("input", { bubbles: true }));
  input.dispatchEvent(new ui.window.Event("change", { bubbles: true }));
}
function submit(ui, selector, submitter) {
  const form = ui.document.querySelector(selector);
  form.dispatchEvent(
    new ui.window.SubmitEvent("submit", {
      bubbles: true,
      cancelable: true,
      ...(submitter ? { submitter } : {}),
    }),
  );
}
async function ready(ui) {
  await until(
    () =>
      ui.document.querySelector("#detail-title").textContent ===
      "Checkout errors",
  );
}
function addEntry(incident, content, kind = "update", extra = {}) {
  const next = copy(incident);
  next.version += 1;
  next.updates.push({
    id: `upd-test-${next.version}`,
    kind,
    content,
    source_url: null,
    source_update_ids: [],
    author: fixture.actor,
    created_at: "2026-10-08T12:00:00+00:00",
    review: null,
    ...extra,
  });
  return next;
}

test("real records render with provenance and safe text and URL handling", async (t) => {
  const state = copy(fixture);
  state.incidents[0].title = "Checkout <img src=x onerror=alert(1)>";
  state.incidents[0].updates[1].content =
    "Possible <script>alert(1)</script> injection";
  state.incidents[0].updates[1].source_url = "javascript:alert(1)";
  const calls = [];
  const ui = workspace(t, async (path) => {
    calls.push(path);
    return stateResponse(state);
  });
  await until(
    () =>
      ui.document.querySelectorAll(".timeline-entry").length ===
      state.incidents[0].updates.length,
  );
  assert.match(ui.document.querySelector("#detail-title").textContent, /<img/);
  assert.equal(ui.document.querySelector("main img, main script"), null);
  assert.equal(ui.document.querySelector('a[href^="javascript:"]'), null);
  assert.ok(
    ui.document.querySelector('a[href="https://metrics.example.com/pool"]'),
  );
  assert.ok(
    ui.document.querySelector(
      `a[href="#update-${state.incidents[0].updates[2].id}"]`,
    ),
  );
  assert.match(ui.document.querySelector("#timeline").textContent, /AI agent/);
  assert.match(
    ui.document.querySelector("#brief-recent").textContent,
    /Pool saturation.*View update/s,
  );
  assert.equal(ui.document.querySelector("#join-dialog").open, false);
  assert.deepEqual(calls, ["/incidents/api/state"]);
  assert.equal(
    ui.document
      .querySelector('nav a[aria-current="page"]')
      .getAttribute("href"),
    "/incidents",
  );
});

test("join only creates identity after a 401 and reuses its cookie for state", async (t) => {
  let joined = false;
  const calls = [];
  const ui = workspace(t, async (path, options) => {
    calls.push([path, options]);
    if (path === "/shared-context/api/join") {
      joined = true;
      return response({ state: {} });
    }
    return joined ? stateResponse() : response({ detail: "Join first" }, 401);
  });
  await until(() => ui.document.querySelector("#join-dialog").open);
  setValue(ui, "#join-name", "Sam");
  submit(ui, "#join-form");
  await ready(ui);
  assert.equal(ui.document.querySelector("#join-dialog").open, false);
  assert.equal(calls.filter(([path]) => path.endsWith("/join")).length, 1);
  assert.deepEqual(JSON.parse(calls[1][1].body), { name: "Sam" });
  assert.equal(calls[2][1].credentials, "same-origin");
});

test("create selects the new incident and optional empty owner is sent as null", async (t) => {
  let payload;
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST") {
      payload = JSON.parse(options.body);
      return response(
        {
          incident: {
            ...current(),
            id: "inc-new",
            title: payload.title,
            summary: payload.summary,
            affected_service: payload.affected_service,
            owner: payload.owner,
            updates: [],
          },
        },
        201,
      );
    }
    return stateResponse();
  });
  await ready(ui);
  ui.document.querySelector("#new-incident").click();
  setValue(ui, "#create-name", "Search latency");
  setValue(ui, "#create-summary", "Search requests exceed five seconds.");
  setValue(ui, "#create-service", "search-api");
  submit(ui, "#create-form");
  await until(
    () =>
      ui.document.querySelector("#detail-title").textContent ===
      "Search latency",
  );
  assert.deepEqual(payload, {
    title: "Search latency",
    summary: "Search requests exceed five seconds.",
    affected_service: "search-api",
    severity: "SEV2",
    owner: null,
  });
  assert.equal(ui.document.querySelector("#create-dialog").open, false);
  assert.equal(
    ui.document
      .querySelector('[data-incident-id="inc-new"]')
      .getAttribute("aria-pressed"),
    "true",
  );
  assert.equal(ui.document.querySelector("#create-name").value, "");
});

test("direct evidence update is attributed and clears only its submitted draft", async (t) => {
  let payload;
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST") {
      payload = JSON.parse(options.body);
      return response(
        {
          incident: addEntry(current(), payload.content, payload.kind, {
            source_url: payload.source_url,
          }),
        },
        201,
      );
    }
    return stateResponse();
  });
  await ready(ui);
  setValue(ui, "#incident-owner", "Casey");
  setValue(ui, "#update-kind", "evidence");
  setValue(ui, "#update-content", "Pool size dropped to 10 at deploy.");
  setValue(ui, "#update-source", "https://logs.example.com/deploy");
  submit(ui, "#update-form");
  await until(() =>
    ui.document
      .querySelector("#timeline")
      .textContent.includes("Pool size dropped"),
  );
  assert.deepEqual(payload, {
    kind: "evidence",
    content: "Pool size dropped to 10 at deploy.",
    source_url: "https://logs.example.com/deploy",
    source_update_ids: [],
  });
  assert.equal(ui.document.querySelector("#update-content").value, "");
  assert.equal(ui.document.querySelector("#incident-owner").value, "Casey");
});

test("a summary requires a source update and sends selected provenance", async (t) => {
  const submitted = [];
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST") {
      const body = JSON.parse(options.body);
      submitted.push(body);
      return response({
        incident: addEntry(current(), body.content, "summary", {
          source_update_ids: body.source_update_ids,
        }),
      });
    }
    return stateResponse();
  });
  await ready(ui);
  setValue(ui, "#update-kind", "summary");
  setValue(ui, "#update-content", "The deploy reduced the pool capacity.");
  submit(ui, "#update-form");
  assert.equal(submitted.length, 0);
  assert.equal(ui.document.querySelector("#update-sources").required, true);
  const sourceId = fixture.incidents[0].updates[2].id;
  [...ui.document.querySelector("#update-sources").options].find(
    (option) => option.value === sourceId,
  ).selected = true;
  submit(ui, "#update-form");
  await until(() =>
    ui.document
      .querySelector("#timeline")
      .textContent.includes("The deploy reduced the pool capacity."),
  );
  assert.deepEqual(submitted[0].source_update_ids, [sourceId]);
});

test("hypothesis review sends explicit human verdict and rationale", async (t) => {
  const hypothesis = fixture.incidents[0].updates[1];
  let saved;
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST") {
      saved = { path, body: JSON.parse(options.body) };
      const incident = current();
      incident.version += 1;
      incident.updates[1].review = {
        verdict: saved.body.verdict,
        rationale: saved.body.rationale,
        reviewed_by: fixture.actor,
        reviewed_at: incident.updated_at,
      };
      return response({ incident });
    }
    return stateResponse();
  });
  await ready(ui);
  const form = ui.document.querySelector(".review-form");
  form.querySelector("textarea").value =
    "Metrics match the reduced connection limit.";
  submit(ui, ".review-form", form.querySelector('[data-verdict="supported"]'));
  await until(() => ui.document.querySelector(".hypothesis-review"));
  assert.equal(
    saved.path,
    `/incidents/api/incidents/${fixture.incidents[0].id}/updates/${hypothesis.id}/review`,
  );
  assert.deepEqual(saved.body, {
    expected_version: fixture.incidents[0].version,
    verdict: "supported",
    rationale: "Metrics match the reduced connection limit.",
  });
  assert.match(
    ui.document.querySelector(".hypothesis-card").textContent,
    /Supported.*Reviewed by Sam/s,
  );
});

test("resolution needs confirmation, records root cause and recovery, and can reopen", async (t) => {
  const submitted = [];
  let incident = current();
  const ui = workspace(t, async (path, options) => {
    if (options.method === "PATCH") {
      const body = JSON.parse(options.body);
      submitted.push(body);
      incident = { ...incident, ...body, version: incident.version + 1 };
      return response({ incident });
    }
    return stateResponse();
  });
  await ready(ui);
  setValue(ui, "#root-cause", "Deploy changed the pool limit.");
  setValue(ui, "#resolution", "Restored pool size; error rate is normal.");
  submit(ui, "#resolve-form");
  assert.equal(submitted.length, 0);
  ui.document.querySelector("#confirm-resolution").checked = true;
  submit(ui, "#resolve-form");
  await until(
    () =>
      ui.document.querySelector("#detail-status").textContent === "Resolved",
  );
  assert.deepEqual(submitted[0], {
    expected_version: fixture.incidents[0].version,
    status: "resolved",
    root_cause: "Deploy changed the pool limit.",
    resolution: "Restored pool size; error rate is normal.",
  });
  assert.equal(ui.document.querySelector("#post-update").disabled, true);
  ui.document.querySelector('[data-filter="resolved"]').click();
  assert.equal(ui.document.querySelectorAll(".incident-card").length, 1);
  ui.document.querySelector("#reopen-incident").click();
  await until(
    () =>
      ui.document.querySelector("#detail-status").textContent ===
      "Investigating",
  );
  assert.deepEqual(submitted[1], {
    expected_version: fixture.incidents[0].version + 1,
    status: "investigating",
  });
  assert.equal(ui.document.querySelector("#post-update").disabled, false);
});

test("409 refresh keeps resolution draft and retries with the latest incident version", async (t) => {
  const latest = addEntry(current(), "Another teammate verified recovery.");
  const attempts = [];
  let conflicted = false;
  const ui = workspace(t, async (path, options) => {
    if (options.method === "PATCH") {
      const body = JSON.parse(options.body);
      attempts.push(body);
      if (!conflicted) {
        conflicted = true;
        return response({ detail: "Version conflict" }, 409);
      }
      return response({
        incident: {
          ...latest,
          ...body,
          status: "resolved",
          version: latest.version + 1,
        },
      });
    }
    return stateResponse({
      ...fixture,
      incidents: [conflicted ? latest : current()],
    });
  });
  await ready(ui);
  setValue(ui, "#root-cause", "Pool limit regression.");
  setValue(ui, "#resolution", "Reverted and checked metrics.");
  ui.document.querySelector("#confirm-resolution").checked = true;
  submit(ui, "#resolve-form");
  await until(() =>
    ui.document
      .querySelector("#workspace-status")
      .textContent.includes("draft is kept"),
  );
  assert.equal(
    ui.document.querySelector("#root-cause").value,
    "Pool limit regression.",
  );
  assert.equal(
    ui.document.querySelector("#resolution").value,
    "Reverted and checked metrics.",
  );
  assert.equal(ui.document.querySelector("#confirm-resolution").checked, true);
  assert.match(
    ui.document.querySelector("#timeline").textContent,
    /Another teammate/,
  );
  submit(ui, "#resolve-form");
  await until(
    () =>
      ui.document.querySelector("#detail-status").textContent === "Resolved",
  );
  assert.equal(attempts[0].expected_version, current().version);
  assert.equal(attempts[1].expected_version, latest.version);
});

test("live poll retains composer, metadata, resolution, review drafts, focus, and selection", async (t) => {
  let refresh = false;
  const next = addEntry(current(), "Fresh observation.");
  const ui = workspace(t, async () =>
    stateResponse({
      ...fixture,
      incidents: [
        refresh ? next : current(),
        { ...current(), id: "inc-other", title: "Other incident" },
      ],
    }),
  );
  await ready(ui);
  setValue(ui, "#update-content", "Unsent update.");
  setValue(ui, "#incident-owner", "Casey");
  setValue(ui, "#root-cause", "Unconfirmed draft cause.");
  const review = ui.document.querySelector(".review-form textarea");
  review.value = "Review draft.";
  review.focus();
  review.setSelectionRange(3, 7);
  refresh = true;
  await ui.poll();
  assert.match(
    ui.document.querySelector("#timeline").textContent,
    /Fresh observation/,
  );
  assert.equal(
    ui.document.querySelector("#update-content").value,
    "Unsent update.",
  );
  assert.equal(ui.document.querySelector("#incident-owner").value, "Casey");
  assert.equal(
    ui.document.querySelector("#root-cause").value,
    "Unconfirmed draft cause.",
  );
  assert.equal(
    ui.document.querySelector(".review-form textarea").value,
    "Review draft.",
  );
  assert.equal(
    ui.document.activeElement,
    ui.document.querySelector(".review-form textarea"),
  );
  assert.equal(ui.document.activeElement.selectionStart, 3);
  assert.equal(
    ui.document.querySelector("#detail-title").textContent,
    "Checkout errors",
  );
  ui.document.querySelector('[data-incident-id="inc-other"]').click();
  assert.equal(ui.document.querySelector("#update-content").value, "");
  assert.equal(ui.document.querySelector(".review-form textarea").value, "");
  ui.document.querySelector(`[data-incident-id="${current().id}"]`).click();
  assert.equal(
    ui.document.querySelector("#update-content").value,
    "Unsent update.",
  );
  assert.equal(
    ui.document.querySelector(".review-form textarea").value,
    "Review draft.",
  );
});

test("an older poll cannot overwrite a successful mutation and polls never overlap", async (t) => {
  let stateCalls = 0;
  let release;
  const pending = new Promise((resolve) => {
    release = resolve;
  });
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST")
      return response({
        incident: addEntry(current(), "Newly posted update."),
      });
    stateCalls += 1;
    return stateCalls === 1 ? stateResponse() : pending;
  });
  await ready(ui);
  const polling = ui.poll();
  ui.document.querySelector("#refresh").click();
  assert.equal(stateCalls, 2);
  setValue(ui, "#update-content", "Newly posted update.");
  submit(ui, "#update-form");
  await until(() =>
    ui.document
      .querySelector("#timeline")
      .textContent.includes("Newly posted update"),
  );
  release(stateResponse());
  await polling;
  assert.match(
    ui.document.querySelector("#timeline").textContent,
    /Newly posted update/,
  );
  assert.equal(ui.document.querySelector("#update-content").value, "");
});

test("agent identity can post updates but cannot confirm state or review hypotheses", async (t) => {
  const ui = workspace(t, async () =>
    stateResponse({
      ...fixture,
      actor: { ...fixture.actor, kind: "agent", name: "Investigator" },
    }),
  );
  await ready(ui);
  assert.equal(ui.document.querySelector("#post-update").disabled, false);
  assert.equal(ui.document.querySelector("#new-incident").disabled, true);
  assert.equal(ui.document.querySelector("#manage-fields").disabled, true);
  assert.equal(ui.document.querySelector("#resolve-details").hidden, true);
  assert.equal(ui.document.querySelector(".review-form"), null);
});

test("incident selection is held while a mutation is pending so another draft stays intact", async (t) => {
  let release;
  const saved = new Promise((resolve) => {
    release = resolve;
  });
  const ui = workspace(t, async (path, options) =>
    options.method === "POST"
      ? saved
      : stateResponse({
          ...fixture,
          incidents: [
            current(),
            { ...current(), id: "inc-other", title: "Other incident" },
          ],
        }),
  );
  await ready(ui);
  ui.document.querySelector('[data-incident-id="inc-other"]').click();
  setValue(ui, "#update-content", "Another incident draft.");
  ui.document.querySelector(`[data-incident-id="${current().id}"]`).click();
  setValue(ui, "#update-content", "Posting to checkout.");
  submit(ui, "#update-form");
  assert.equal(
    ui.document.querySelector('[data-incident-id="inc-other"]').disabled,
    true,
  );
  ui.document.querySelector('[data-incident-id="inc-other"]').click();
  assert.equal(
    ui.document.querySelector("#detail-title").textContent,
    "Checkout errors",
  );
  release(response({ incident: addEntry(current(), "Posting to checkout.") }));
  await until(
    () => !ui.document.querySelector('[data-incident-id="inc-other"]').disabled,
  );
  ui.document.querySelector('[data-incident-id="inc-other"]').click();
  assert.equal(
    ui.document.querySelector("#update-content").value,
    "Another incident draft.",
  );
});

test("polling pauses while hidden and resumes when the workspace becomes visible", async (t) => {
  let calls = 0;
  const ui = workspace(t, async () => {
    calls += 1;
    return stateResponse();
  });
  await ready(ui);
  assert.equal(ui.hasPoll(), true);
  Object.defineProperty(ui.document, "hidden", {
    configurable: true,
    value: true,
  });
  ui.document.dispatchEvent(new ui.window.Event("visibilitychange"));
  assert.equal(ui.hasPoll(), false);
  Object.defineProperty(ui.document, "hidden", {
    configurable: true,
    value: false,
  });
  ui.document.dispatchEvent(new ui.window.Event("visibilitychange"));
  await until(() => ui.hasPoll());
  assert.equal(calls, 2);
});

test("a stale failed poll cannot replace the successful update message or prompt another join", async (t) => {
  let calls = 0;
  let reject;
  const waiting = new Promise((resolve, rejectPromise) => {
    reject = rejectPromise;
  });
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST")
      return response({
        incident: addEntry(current(), "A successful direct update."),
      });
    calls += 1;
    return calls === 1 ? stateResponse() : waiting;
  });
  await ready(ui);
  const polling = ui.poll();
  setValue(ui, "#update-content", "A successful direct update.");
  submit(ui, "#update-form");
  await until(
    () =>
      ui.document.querySelector("#workspace-status").textContent ===
      "Update posted to the live timeline.",
  );
  reject(new Error("Old network request failed"));
  await polling;
  assert.equal(
    ui.document.querySelector("#workspace-status").textContent,
    "Update posted to the live timeline.",
  );
  assert.equal(ui.document.querySelector("#join-dialog").open, false);
  assert.equal(
    ui.document.querySelector("#sync-dot").classList.contains("is-error"),
    false,
  );
});

function chatTurn(values = {}) {
  return {
    id: "chat-first",
    author: fixture.actor,
    prompt: "What should we check next?",
    response: "Compare pool metrics with the deploy.",
    status: "complete",
    created_at: "2026-10-08T12:00:00+00:00",
    completed_at: "2026-10-08T12:00:05+00:00",
    expires_at: "2099-10-08T12:05:00+00:00",
    context_version: current().version,
    context_update_ids: [current().updates[2].id],
    context_turn_ids: [],
    model: "local-model",
    ...values,
  };
}
const chatRecord = (chat, values = {}) => ({ ...current(), chat, ...values });
const sse = (event) => `data: ${JSON.stringify(event)}\r\n\r\n`;
function streamResponse(text, chunkSize = 11) {
  const bytes = Buffer.from(text, "utf8");
  let position = 0;
  return {
    ok: true,
    status: 200,
    body: {
      getReader: () => ({
        read: async () => {
          if (position >= bytes.length) return { done: true };
          const value = bytes.subarray(position, position + chunkSize);
          position += chunkSize;
          return { done: false, value };
        },
        cancel: async () => {},
      }),
    },
  };
}
function controlledStream() {
  const queue = [];
  let waiter;
  return {
    push(event) {
      const result = { done: false, value: Buffer.from(sse(event)) };
      if (waiter) {
        const resolve = waiter;
        waiter = null;
        resolve(result);
      } else queue.push(result);
    },
    response: {
      ok: true,
      status: 200,
      body: {
        getReader: () => ({
          read: () =>
            queue.length
              ? Promise.resolve(queue.shift())
              : new Promise((resolve) => {
                  waiter = resolve;
                }),
          cancel: async () => {},
        }),
      },
    },
  };
}

test("shared ticket transcript renders teammate attribution and only sources in that ticket", async (t) => {
  const first = chatTurn({
    author: { ...fixture.actor, name: "Casey" },
    prompt: "Explain <img src=x> pool pressure.",
  });
  const second = chatTurn({
    id: "chat-second",
    author: { ...fixture.actor, name: "Jordan" },
    prompt: "Continue Casey's investigation.",
    response: "Check the capacity setting.",
    context_turn_ids: [first.id, "private-chat-id"],
    context_update_ids: [current().updates[1].id, "other-ticket-update"],
  });
  const ui = workspace(t, async () =>
    stateResponse({ ...fixture, incidents: [chatRecord([first, second])] }),
  );
  await ready(ui);
  assert.equal(ui.document.querySelectorAll(".chat-turn").length, 2);
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Casey.*Jordan/s,
  );
  assert.match(
    ui.document
      .querySelector(".chat-sharing-note")
      .textContent.replace(/\s+/g, " "),
    /Everyone on this ticket can see this conversation and continue it/,
  );
  assert.equal(ui.document.querySelector("#ticket-chat img"), null);
  assert.ok(ui.document.querySelector('a[href="#chat-chat-first"]'));
  assert.equal(
    ui.document.querySelector('a[href="#chat-private-chat-id"]'),
    null,
  );
  assert.equal(
    ui.document.querySelector('a[href="#update-other-ticket-update"]'),
    null,
  );
  assert.ok(ui.document.querySelector(".chat-attribution time"));
});

test("old tickets without chat are usable and ticket chat drafts survive polling and switching", async (t) => {
  const old = current();
  delete old.chat;
  const other = chatRecord([], { id: "inc-other", title: "Other incident" });
  const ui = workspace(t, async () =>
    stateResponse({ ...fixture, incidents: [old, other] }),
  );
  await ready(ui);
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Ask the first question/,
  );
  setValue(ui, "#chat-prompt", "Draft for checkout.");
  await ui.poll();
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "Draft for checkout.",
  );
  ui.document.querySelector('[data-incident-id="inc-other"]').click();
  assert.equal(ui.document.querySelector("#chat-prompt").value, "");
  setValue(ui, "#chat-prompt", "Other ticket question.");
  ui.document.querySelector(`[data-incident-id="${old.id}"]`).click();
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "Draft for checkout.",
  );
});

test("SSE decodes split UTF8 and frames safely and clears the prompt only after saved completion", async (t) => {
  const pending = chatTurn({
    status: "pending",
    response: "",
    completed_at: null,
  });
  const complete = chatTurn({ response: "Pool 🔎 <img src=x> checked." });
  let sent;
  const ui = workspace(t, async (path, options) => {
    if (path.endsWith("/chat/stream")) {
      sent = { path, body: JSON.parse(options.body) };
      return streamResponse(
        `: heartbeat\r\n\r\n${sse({ type: "start", turn: pending, incident: chatRecord([pending], { version: current().version + 1 }) })}${sse({ type: "token", text: complete.response })}${sse({ type: "done", turn: complete, incident: chatRecord([complete], { version: current().version + 2 }) })}`,
        1,
      );
    }
    return stateResponse();
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", pending.prompt);
  submit(ui, "#chat-form");
  await until(() => ui.document.querySelector("#chat-prompt").value === "");
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Pool 🔎 <img src=x> checked/,
  );
  assert.equal(ui.document.querySelector("#ticket-chat img"), null);
  assert.equal(
    sent.path,
    `/incidents/api/incidents/${current().id}/chat/stream`,
  );
  assert.equal(sent.body.prompt, pending.prompt);
  assert.ok(sent.body.idempotency_key.length >= 32);
  assert.equal(ui.document.querySelectorAll(".chat-turn").length, 1);
  assert.equal(ui.document.querySelector("#chat-send").disabled, false);
});

test("streaming keeps partial text through teammate polls and prevents incident switching", async (t) => {
  const stream = controlledStream();
  const pending = chatTurn({
    status: "pending",
    response: "",
    completed_at: null,
  });
  const currentPending = chatRecord([pending], {
    version: current().version + 1,
  });
  let started = false;
  const ui = workspace(t, async (path) => {
    if (path.endsWith("/chat/stream")) {
      started = true;
      return stream.response;
    }
    return stateResponse({
      ...fixture,
      incidents: [
        started ? currentPending : current(),
        chatRecord([], { id: "inc-other", title: "Other incident" }),
      ],
    });
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", pending.prompt);
  submit(ui, "#chat-form");
  stream.push({ type: "start", turn: pending, incident: currentPending });
  stream.push({ type: "token", text: "Comparing live pool metrics…" });
  await until(() =>
    ui.document
      .querySelector("#ticket-chat")
      .textContent.includes("Comparing live pool"),
  );
  await ui.poll();
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Comparing live pool/,
  );
  assert.equal(ui.document.querySelectorAll(".chat-turn").length, 1);
  assert.equal(
    ui.document.querySelector('[data-incident-id="inc-other"]').disabled,
    true,
  );
  assert.equal(ui.document.querySelector("#post-update").disabled, true);
  assert.equal(ui.document.querySelector("#next-steps").disabled, true);
  assert.equal(ui.document.querySelector("#add-attempt").disabled, true);
  ui.document.querySelector('[data-incident-id="inc-other"]').click();
  assert.equal(
    ui.document.querySelector("#detail-title").textContent,
    "Checkout errors",
  );
  const complete = chatTurn({ response: "Metrics confirm saturation." });
  stream.push({
    type: "done",
    turn: complete,
    incident: chatRecord([complete], { version: current().version + 2 }),
  });
  await until(() => ui.document.querySelector("#chat-prompt").value === "");
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Metrics confirm saturation/,
  );
});

test("disconnected stream keeps the prompt and retries the same idempotency key", async (t) => {
  const pending = chatTurn({
    status: "pending",
    response: "",
    completed_at: null,
  });
  const complete = chatTurn();
  const attempts = [];
  const ui = workspace(t, async (path, options) => {
    if (path.endsWith("/chat/stream")) {
      attempts.push(JSON.parse(options.body));
      return attempts.length === 1
        ? streamResponse(
            sse({
              type: "start",
              turn: pending,
              incident: chatRecord([pending], {
                version: current().version + 1,
              }),
            }) + sse({ type: "token", text: "Partial reply" }),
          )
        : streamResponse(
            sse({
              type: "done",
              turn: complete,
              incident: chatRecord([complete], {
                version: current().version + 2,
              }),
            }),
          );
    }
    return stateResponse({
      ...fixture,
      incidents: [
        attempts.length
          ? chatRecord([complete], { version: current().version + 2 })
          : current(),
      ],
    });
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", pending.prompt);
  submit(ui, "#chat-form");
  await until(
    () =>
      ui.document
        .querySelector("#chat-error")
        .textContent.includes("stopped before completion") &&
      !ui.document.querySelector("#chat-send").disabled,
  );
  assert.equal(ui.document.querySelector("#chat-prompt").value, pending.prompt);
  submit(ui, "#chat-form");
  await until(() => ui.document.querySelector("#chat-prompt").value === "");
  assert.equal(attempts.length, 2);
  assert.equal(attempts[0].idempotency_key, attempts[1].idempotency_key);
  assert.equal(ui.document.querySelectorAll(".chat-turn").length, 1);
});

test("known model failures keep drafts and use a fresh key for the next request", async (t) => {
  const attempts = [];
  const ui = workspace(t, async (path, options) => {
    if (path.endsWith("/chat/stream")) {
      attempts.push(JSON.parse(options.body));
      return response({ detail: "Local model unavailable" }, 503);
    }
    return stateResponse();
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", "Compare hypotheses.");
  submit(ui, "#chat-form");
  await until(
    () =>
      ui.document
        .querySelector("#chat-error")
        .textContent.includes("Local model unavailable") &&
      !ui.document.querySelector("#chat-send").disabled,
  );
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "Compare hypotheses.",
  );
  submit(ui, "#chat-form");
  await until(
    () =>
      attempts.length === 2 &&
      !ui.document.querySelector("#chat-send").disabled,
  );
  assert.notEqual(attempts[0].idempotency_key, attempts[1].idempotency_key);
});

test("read-only viewers cannot ask, pending teammate replies pause sending, and resolved tickets allow follow-up", async (t) => {
  const pending = chatTurn({
    status: "pending",
    response: "",
    completed_at: null,
  });
  let state = {
    ...fixture,
    actor: { ...fixture.actor, can_write: false },
    incidents: [chatRecord([chatTurn()])],
  };
  const ui = workspace(t, async () => stateResponse(state));
  await ready(ui);
  assert.equal(ui.document.querySelector("#chat-send").disabled, true);
  assert.equal(ui.document.querySelector("#chat-prompt").disabled, true);
  state = { ...fixture, incidents: [chatRecord([pending])] };
  await ui.poll();
  assert.equal(ui.document.querySelector("#chat-send").disabled, true);
  assert.equal(ui.document.querySelector("#chat-prompt").disabled, false);
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Reply in progress/,
  );
  state = {
    ...fixture,
    incidents: [
      chatRecord([chatTurn()], {
        status: "resolved",
        root_cause: "Confirmed cause",
        resolution: "Verified recovery",
      }),
    ],
  };
  await ui.poll();
  assert.equal(ui.document.querySelector("#chat-send").disabled, false);
  assert.equal(ui.document.querySelector("#post-update").disabled, true);
});

test("failed SSE replies retain partial output with a failure label and use a fresh retry key", async (t) => {
  const pending = chatTurn({
    status: "pending",
    response: "",
    completed_at: null,
  });
  const failed = chatTurn({
    status: "failed",
    response: "Initial partial finding.",
    error: "Model connection lost",
  });
  const attempts = [];
  const ui = workspace(t, async (path, options) => {
    if (path.endsWith("/chat/stream")) {
      attempts.push(JSON.parse(options.body));
      return streamResponse(
        sse({
          type: "start",
          turn: pending,
          incident: chatRecord([pending], { version: current().version + 1 }),
        }) +
          sse({ type: "token", text: failed.response }) +
          sse({
            type: "error",
            message: failed.error,
            turn: failed,
            incident: chatRecord([failed], { version: current().version + 2 }),
          }),
      );
    }
    return stateResponse();
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", pending.prompt);
  submit(ui, "#chat-form");
  await until(
    () =>
      ui.document
        .querySelector("#chat-error")
        .textContent.includes("Your prompt is kept") &&
      !ui.document.querySelector("#chat-send").disabled,
  );
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Initial partial finding.*Reply failed: Model connection lost/s,
  );
  assert.equal(ui.document.querySelector("#chat-prompt").value, pending.prompt);
  submit(ui, "#chat-form");
  await until(
    () =>
      attempts.length === 2 &&
      !ui.document.querySelector("#chat-send").disabled,
  );
  assert.notEqual(attempts[0].idempotency_key, attempts[1].idempotency_key);
});

test("a concurrent reply 409 retains the draft and shows the pending teammate conversation", async (t) => {
  const pending = chatTurn({
    status: "pending",
    response: "",
    completed_at: null,
    author: { ...fixture.actor, name: "Casey" },
  });
  let attempted = false;
  const ui = workspace(t, async (path) => {
    if (path.endsWith("/chat/stream")) {
      attempted = true;
      return response({ detail: "An incident reply is already pending" }, 409);
    }
    return stateResponse({
      ...fixture,
      incidents: [attempted ? chatRecord([pending]) : current()],
    });
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", "My next question.");
  submit(ui, "#chat-form");
  await until(() =>
    ui.document.querySelector("#ticket-chat").textContent.includes("Casey"),
  );
  assert.match(
    ui.document.querySelector("#chat-error").textContent,
    /already pending/,
  );
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "My next question.",
  );
  assert.equal(ui.document.querySelector("#chat-send").disabled, true);
  assert.equal(ui.document.querySelector("#chat-prompt").disabled, false);
});

test("an expired pending reply allows a new question instead of locking the conversation", async (t) => {
  const expired = chatTurn({
    status: "pending",
    response: "",
    expires_at: "2020-01-01T00:00:00+00:00",
    completed_at: null,
  });
  const ui = workspace(t, async () =>
    stateResponse({ ...fixture, incidents: [chatRecord([expired])] }),
  );
  await ready(ui);
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /timed out/,
  );
  assert.equal(ui.document.querySelector("#chat-send").disabled, false);
});

test("delayed done at the same decision version preserves a newer polled teammate turn", async (t) => {
  const stream = controlledStream();
  const pending = chatTurn({
    status: "pending",
    response: "",
    completed_at: null,
  });
  const complete = chatTurn();
  const nextTurn = chatTurn({
    id: "chat-next-teammate",
    status: "pending",
    prompt: "Continue with the new finding.",
    response: "",
    completed_at: null,
    author: { ...fixture.actor, name: "Casey" },
  });
  const original = chatRecord([], {
    updated_at: "2090-10-08T12:00:00.123450+00:00",
  });
  const startRecord = chatRecord([pending], {
    updated_at: "2090-10-08T12:00:00.123451+00:00",
  });
  const doneRecord = chatRecord([complete], {
    updated_at: "2090-10-08T12:00:00.123452+00:00",
  });
  const newest = chatRecord([complete, nextTurn], {
    updated_at: "2090-10-08T12:00:00.123453+00:00",
  });
  let includeNext = false;
  const ui = workspace(t, async (path) =>
    path.endsWith("/chat/stream")
      ? stream.response
      : stateResponse({
          ...fixture,
          incidents: [includeNext ? newest : original],
        }),
  );
  await ready(ui);
  setValue(ui, "#chat-prompt", pending.prompt);
  submit(ui, "#chat-form");
  stream.push({ type: "start", turn: pending, incident: startRecord });
  await until(() => ui.document.querySelector(`#chat-${pending.id}`));
  includeNext = true;
  await ui.poll();
  assert.equal(ui.document.querySelectorAll(".chat-turn").length, 2);
  stream.push({ type: "done", turn: complete, incident: doneRecord });
  await until(() => ui.document.querySelector("#chat-prompt").value === "");
  assert.equal(ui.document.querySelectorAll(".chat-turn").length, 2);
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Casey.*Continue with the new finding/s,
  );
  assert.equal(ui.document.querySelector("#chat-send").disabled, true);
});

test("Catch me up shares the canonical recap and preserves an unsent custom question", async (t) => {
  const prompt = "Catch me up on this incident.";
  const complete = chatTurn({
    prompt,
    purpose: "catch_up",
    response: "Impact: checkout failures. Next: compare pool configuration.",
  });
  const calls = [];
  const ui = workspace(t, async (path, options) => {
    if (path.endsWith("/chat/stream")) {
      calls.push(JSON.parse(options.body));
      return streamResponse(
        sse({
          type: "done",
          turn: complete,
          incident: chatRecord([complete], {
            updated_at: "2099-01-01T00:00:00+00:00",
          }),
        }),
      );
    }
    return stateResponse();
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", "Could the rollout affect only one zone?");
  ui.document.querySelector("#catch-up").click();
  await until(
    () =>
      ui.document
        .querySelector("#ticket-chat")
        .textContent.includes("Impact: checkout failures") &&
      !ui.document.querySelector("#catch-up").disabled,
  );
  assert.equal(calls[0].purpose, "catch_up");
  assert.equal(calls[0].prompt, prompt);
  assert.ok(calls[0].idempotency_key.length >= 32);
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "Could the rollout affect only one zone?",
  );
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Catch-up/,
  );
  assert.ok(
    ui.document.querySelector(
      '#ticket-chat a[href="#update-' + current().updates[2].id + '"]',
    ),
  );
  submit(ui, "#chat-form");
  await until(() => ui.document.querySelector("#chat-prompt").value === "");
  assert.equal(calls[1].prompt, "Could the rollout affect only one zone?");
  assert.equal(calls[1].purpose, undefined);
  assert.notEqual(calls[0].idempotency_key, calls[1].idempotency_key);
});

test("Catch me up errors preserve the custom draft and obey read-only and pending restrictions", async (t) => {
  let calls = 0;
  let snapshot = fixture;
  const ui = workspace(t, async (path) => {
    if (path.endsWith("/chat/stream")) {
      calls += 1;
      return response({ detail: "Model unavailable" }, 503);
    }
    return stateResponse(snapshot);
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", "My unsent question.");
  ui.document.querySelector("#catch-up").click();
  await until(
    () =>
      ui.document
        .querySelector("#chat-error")
        .textContent.includes("Model unavailable") &&
      !ui.document.querySelector("#catch-up").disabled,
  );
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "My unsent question.",
  );
  snapshot = { ...fixture, actor: { ...fixture.actor, can_write: false } };
  await ui.poll();
  assert.equal(ui.document.querySelector("#catch-up").disabled, true);
  ui.document.querySelector("#catch-up").click();
  assert.equal(calls, 1);
  snapshot = {
    ...fixture,
    incidents: [
      chatRecord([
        chatTurn({ status: "pending", response: "", completed_at: null }),
      ]),
    ],
  };
  await ui.poll();
  assert.equal(ui.document.querySelector("#catch-up").disabled, true);
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "My unsent question.",
  );
});

function relatedMatch(values = {}) {
  return {
    incident_id: "inc-previous",
    title: "Previous checkout outage",
    status: "resolved",
    affected_service: "checkout-api",
    root_cause: "Pool configuration reduced capacity.",
    resolution: "Restored capacity and verified recovery.",
    source_version: current().version,
    source_updated_at: current().updated_at,
    reason: "Same service and connection pool symptoms.",
    assessment: "possible_regression",
    recommended_checks: [
      "Compare the current pool configuration with the earlier fix.",
    ],
    source_update_ids: [current().updates[2].id],
    ...values,
  };
}
function previousIncident(values = {}) {
  return {
    ...current(),
    id: "inc-previous",
    title: "Previous checkout outage",
    status: "resolved",
    root_cause: "Pool configuration reduced capacity.",
    resolution: "Restored capacity and verified recovery.",
    ...values,
  };
}

test("new incident shows its automatic related-ticket check and polls shared results", async (t) => {
  const match = relatedMatch();
  const created = {
    ...current(),
    id: "inc-created",
    title: "New checkout outage",
    related: {
      status: "pending",
      source_version: current().version,
      matches: [],
    },
  };
  let saved = false;
  let completed = false;
  const posts = [];
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST") {
      posts.push(path);
      saved = true;
      return response({ incident: created }, 201);
    }
    return stateResponse({
      ...fixture,
      incidents: saved
        ? [
            {
              ...created,
              related: completed
                ? {
                    status: "complete",
                    source_version: created.version,
                    matches: [match],
                  }
                : created.related,
            },
            previousIncident(),
          ]
        : [current(), previousIncident()],
    });
  });
  await ready(ui);
  ui.document.querySelector("#new-incident").click();
  setValue(ui, "#create-name", created.title);
  setValue(ui, "#create-summary", "Checkout is failing again.");
  setValue(ui, "#create-service", "checkout-api");
  submit(ui, "#create-form");
  await until(
    () =>
      ui.document.querySelector("#detail-title").textContent === created.title,
  );
  assert.equal(
    ui.document.querySelector("#related-status").textContent,
    "Checking…",
  );
  assert.equal(ui.document.querySelector("#check-related").disabled, true);
  assert.match(
    ui.document.querySelector("#related-notice").textContent,
    /update automatically/,
  );
  completed = true;
  await ui.poll();
  assert.equal(
    ui.document.querySelector("#related-status").textContent,
    "Checked",
  );
  assert.match(
    ui.document.querySelector("#related-list").textContent,
    /Previous checkout outage.*Possible recurrence|Possible recurrence.*Previous checkout outage/s,
  );
  assert.equal(ui.document.querySelector("#check-related").disabled, false);
  assert.deepEqual(posts, ["/incidents/api/incidents"]);
});

test("related cards distinguish past fixes and active investigations without applying a resolution", async (t) => {
  const match = relatedMatch();
  const openMatch = relatedMatch({
    incident_id: "inc-open",
    title: "Active pool investigation",
    status: "investigating",
    assessment: "related_investigation",
    root_cause: null,
    resolution: null,
  });
  const incident = {
    ...current(),
    related: {
      status: "complete",
      source_version: current().version,
      matches: [match, openMatch],
    },
  };
  const ui = workspace(t, async () =>
    stateResponse({
      ...fixture,
      incidents: [
        incident,
        previousIncident(),
        previousIncident({
          id: "inc-open",
          title: openMatch.title,
          status: "investigating",
        }),
      ],
    }),
  );
  await ready(ui);
  const cards = ui.document.querySelectorAll(".related-card");
  assert.equal(cards.length, 2);
  assert.match(
    cards[0].textContent,
    /Recorded cause.*Recorded resolution.*fix that did not hold/s,
  );
  assert.match(
    cards[1].textContent,
    /active investigation, not a confirmed fix/,
  );
  assert.equal(cards[1].querySelector(".related-finding"), null);
  assert.match(
    cards[0].querySelector(".related-checks").textContent,
    /Compare the current pool configuration/,
  );
  assert.equal(
    ui.document.querySelector("#detail-status").textContent,
    "Investigating",
  );
  assert.equal(ui.document.querySelector("#root-cause").value, "");
  assert.equal(ui.document.querySelector("#resolution").value, "");
});

test("related check failures keep fallback candidates labelled for AI review and safely render text", async (t) => {
  const maliciousId = "inc-<svg onload=alert(1)>";
  const match = relatedMatch({
    incident_id: maliciousId,
    title: "<img src=x onerror=alert(1)>",
    reason: "<script>alert(1)</script>",
    resolution: "<b>untrusted fix</b>",
    assessment: "unreviewed",
    recommended_checks: ["<img src=x>"],
  });
  const incident = {
    ...current(),
    related: {
      status: "failed",
      error: "Assistant unavailable",
      source_version: current().version,
      matches: [match],
    },
  };
  const ui = workspace(t, async () =>
    stateResponse({
      ...fixture,
      incidents: [incident, previousIncident({ id: maliciousId })],
    }),
  );
  await ready(ui);
  assert.match(
    ui.document.querySelector("#related-notice").textContent,
    /AI review could not finish.*Assistant unavailable/s,
  );
  assert.match(
    ui.document.querySelector("#related-list").textContent,
    /Needs AI review/,
  );
  assert.match(
    ui.document.querySelector("#related-list").textContent,
    /<script>alert/,
  );
  assert.equal(
    ui.document.querySelector(
      "#related-list img, #related-list script, #related-list svg, #related-list b",
    ),
    null,
  );
  assert.equal(
    new URL(
      ui.document.querySelector(".related-ticket-title").href,
    ).searchParams.get("incident"),
    maliciousId,
  );
  assert.equal(
    ui.document.querySelector("#check-related").textContent,
    "Check again",
  );
});

test("related cards warn when this ticket or a source ticket changed and show current source status", async (t) => {
  const match = relatedMatch({
    source_changed: true,
    current_status: "investigating",
  });
  const incident = {
    ...current(),
    related: {
      status: "complete",
      source_version: current().version - 1,
      matches: [match],
    },
  };
  const source = previousIncident({
    status: "investigating",
    version: match.source_version + 1,
  });
  const ui = workspace(t, async () =>
    stateResponse({ ...fixture, incidents: [incident, source] }),
  );
  await ready(ui);
  assert.match(
    ui.document.querySelector("#related-notice").textContent,
    /This ticket changed since the check/,
  );
  assert.match(
    ui.document.querySelector(".related-card").textContent,
    /was Resolved; now Investigating/,
  );
  assert.match(
    ui.document.querySelector(".related-card").textContent,
    /Earlier recorded resolution/,
  );
  assert.equal(
    ui.document.querySelector(".related-card .badge").textContent,
    "Investigating",
  );
});

test("related ticket links select the requested ticket and retain drafts during same-page navigation", async (t) => {
  const match = relatedMatch();
  const incident = {
    ...current(),
    related: {
      status: "complete",
      source_version: current().version,
      matches: [match],
    },
  };
  const ui = workspace(t, async () =>
    stateResponse({ ...fixture, incidents: [incident, previousIncident()] }),
  );
  await ready(ui);
  setValue(
    ui,
    "#chat-prompt",
    "Keep this question while I inspect the prior fix.",
  );
  setValue(ui, "#update-content", "Keep this timeline draft too.");
  const link = ui.document.querySelector(".related-ticket-title");
  assert.equal(link.getAttribute("href"), "/incidents?incident=inc-previous");
  link.click();
  assert.equal(
    ui.document.querySelector("#detail-title").textContent,
    "Previous checkout outage",
  );
  assert.equal(
    new URL(ui.window.location.href).searchParams.get("incident"),
    "inc-previous",
  );
  assert.equal(ui.document.querySelector("#chat-prompt").value, "");
  ui.document
    .querySelector('[data-incident-id="' + current().id + '"]')
    .click();
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "Keep this question while I inspect the prior fix.",
  );
  assert.equal(
    ui.document.querySelector("#update-content").value,
    "Keep this timeline draft too.",
  );
  const deep = workspace(
    t,
    async () =>
      stateResponse({ ...fixture, incidents: [incident, previousIncident()] }),
    "/incidents?incident=inc-previous",
  );
  await until(
    () =>
      deep.document.querySelector("#detail-title").textContent ===
      "Previous checkout outage",
  );
  assert.equal(
    deep.document
      .querySelector('[data-incident-id="inc-previous"]')
      .getAttribute("aria-pressed"),
    "true",
  );
});

test("manual related check uses the shared endpoint and empty completed checks are honest", async (t) => {
  let snapshot = {
    ...fixture,
    incidents: [
      {
        ...current(),
        related: {
          status: "complete",
          source_version: current().version,
          matches: [],
        },
      },
    ],
  };
  let call;
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST") {
      call = { path, body: JSON.parse(options.body) };
      snapshot.incidents[0].related.status = "pending";
      return response({ incident: snapshot.incidents[0] }, 202);
    }
    return stateResponse(snapshot);
  });
  await ready(ui);
  assert.match(
    ui.document.querySelector("#related-list").textContent,
    /No similar tickets found in this check/,
  );
  ui.document.querySelector("#check-related").click();
  await until(
    () =>
      ui.document.querySelector("#related-status").textContent === "Checking…",
  );
  assert.deepEqual(call, {
    path: "/incidents/api/incidents/" + current().id + "/related",
    body: {},
  });
  assert.equal(ui.document.querySelector("#check-related").disabled, true);
  snapshot = {
    ...snapshot,
    actor: { ...fixture.actor, can_write: false },
    incidents: [
      { ...current(), related: { status: "not_checked", matches: [] } },
    ],
  };
  await ui.poll();
  assert.equal(ui.document.querySelector("#check-related").disabled, true);
});

test("related checks unlock at expiry and a manual retry starts a fresh shared run", async (t) => {
  const deadline = "2099-01-01T00:00:00+00:00";
  let incident = {
    ...current(),
    related: {
      status: "pending",
      source_version: current().version,
      expires_at: deadline,
      matches: [],
    },
  };
  let actor = fixture.actor;
  const posts = [];
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST") {
      posts.push(path);
      incident = {
        ...incident,
        related: {
          ...incident.related,
          expires_at: "2100-01-01T00:00:00+00:00",
        },
      };
      return response({ incident }, 202);
    }
    return stateResponse({ incidents: [incident], actor });
  });
  await ready(ui);
  assert.equal(ui.document.querySelector("#check-related").disabled, true);
  assert.equal(
    ui.document.querySelector("#related-status").textContent,
    "Checking…",
  );
  ui.window.Date.now = () => new Date(deadline).getTime() + 1;
  await ui.poll();
  assert.equal(ui.document.querySelector("#check-related").disabled, false);
  assert.equal(
    ui.document.querySelector("#check-related").textContent,
    "Check again",
  );
  assert.equal(
    ui.document.querySelector("#related-status").textContent,
    "Timed out",
  );
  assert.match(
    ui.document.querySelector("#related-notice").textContent,
    /did not finish before its deadline.*Check again/s,
  );
  actor = { ...fixture.actor, can_write: false };
  await ui.poll();
  assert.equal(ui.document.querySelector("#check-related").disabled, true);
  actor = fixture.actor;
  await ui.poll();
  ui.document.querySelector("#check-related").click();
  await until(
    () =>
      ui.document.querySelector("#related-status").textContent === "Checking…",
  );
  assert.deepEqual(posts, [
    "/incidents/api/incidents/" + current().id + "/related",
  ]);
  assert.equal(ui.document.querySelector("#check-related").disabled, true);
  assert.doesNotMatch(
    ui.document.querySelector("#related-notice").textContent,
    /deadline/,
  );
});

test("legacy pending related checks without an expiry remain pending", async (t) => {
  const incident = {
    ...current(),
    related: {
      status: "pending",
      source_version: current().version,
      matches: [],
    },
  };
  const ui = workspace(t, async () =>
    stateResponse({ ...fixture, incidents: [incident] }),
  );
  await ready(ui);
  ui.window.Date.now = () => new Date("2200-01-01T00:00:00+00:00").getTime();
  await ui.poll();
  assert.equal(ui.document.querySelector("#check-related").disabled, true);
  assert.equal(
    ui.document.querySelector("#related-status").textContent,
    "Checking…",
  );
  assert.doesNotMatch(
    ui.document.querySelector("#related-notice").textContent,
    /deadline/,
  );
});

function fixAttempt(values = {}) {
  return {
    id: "attempt-worker",
    action: "Restart one worker and watch the connection count.",
    outcome: "not_tested",
    result: null,
    author: fixture.actor,
    created_at: current().created_at,
    updated_at: current().updated_at,
    source_update_ids: [current().updates[2].id],
    ...values,
  };
}
function investigationRecord(values = {}) {
  return {
    ...current(),
    attempts: [fixAttempt()],
    related: {
      status: "complete",
      source_version: current().version,
      matches: [relatedMatch()],
    },
    ...values,
  };
}

test("fix attempts render outcomes, authors, audit sources, and safe text", async (t) => {
  const incident = investigationRecord({
    attempts: [
      fixAttempt({
        action: "Restart <img src=x>",
        outcome: "temporary",
        result: "Recovered for 15 minutes, then failed again. <script>",
      }),
      fixAttempt({
        id: "attempt-leak",
        action: "Check the exception path.",
        outcome: "failed",
        result: "No change.",
      }),
    ],
  });
  const ui = workspace(t, async () =>
    stateResponse({ ...fixture, incidents: [incident] }),
  );
  await ready(ui);
  assert.equal(ui.document.querySelectorAll(".attempt-card").length, 2);
  assert.match(
    ui.document.querySelector("#attempt-list").textContent,
    /Helped temporarily/,
  );
  assert.match(
    ui.document.querySelector("#attempt-list").textContent,
    /Failed/,
  );
  assert.match(
    ui.document.querySelector("#attempt-list").textContent,
    /Added by Sam/,
  );
  assert.match(
    ui.document.querySelector("#attempt-list").textContent,
    /Recovered for 15 minutes/,
  );
  assert.ok(
    ui.document.querySelector(
      `#attempt-list a[href="#update-${incident.updates[2].id}"]`,
    ),
  );
  assert.equal(
    ui.document.querySelector("#attempt-list img, #attempt-list script"),
    null,
  );
});

test("saving an attempt requires a tested result and preserves other composers", async (t) => {
  let saved;
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST") {
      saved = { path, body: JSON.parse(options.body) };
      return response(
        {
          incident: investigationRecord({ attempts: [fixAttempt(saved.body)] }),
        },
        201,
      );
    }
    return stateResponse();
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", "Keep this question.");
  setValue(ui, "#update-content", "Keep this observation.");
  setValue(ui, "#attempt-action", "Restart one worker.");
  setValue(ui, "#attempt-outcome", "temporary");
  submit(ui, "#attempt-form");
  assert.equal(saved, undefined);
  assert.equal(ui.document.querySelector("#attempt-result").required, true);
  setValue(
    ui,
    "#attempt-result",
    "Errors stopped for 15 minutes and then returned.",
  );
  submit(ui, "#attempt-form");
  await until(() => ui.document.querySelector("#attempt-action").value === "");
  assert.deepEqual(saved, {
    path: `/incidents/api/incidents/${current().id}/attempts`,
    body: {
      action: "Restart one worker.",
      outcome: "temporary",
      result: "Errors stopped for 15 minutes and then returned.",
    },
  });
  assert.equal(
    ui.document.querySelector("#attempt-outcome").value,
    "not_tested",
  );
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "Keep this question.",
  );
  assert.equal(
    ui.document.querySelector("#update-content").value,
    "Keep this observation.",
  );
});

test("human outcome changes require evidence and post the captured decision version", async (t) => {
  let saved;
  const incident = investigationRecord();
  const ui = workspace(t, async (path, options) => {
    if (options.method === "PATCH") {
      saved = { path, body: JSON.parse(options.body) };
      const next = addEntry(incident, "Restart helped temporarily.", "action", {
        author: { ...fixture.actor, name: "Casey" },
      });
      next.attempts[0] = {
        ...next.attempts[0],
        ...saved.body,
        source_update_ids: [incident.updates[2].id, next.updates.at(-1).id],
      };
      return response({ incident: next });
    }
    return stateResponse({ ...fixture, incidents: [incident] });
  });
  await ready(ui);
  setValue(ui, ".attempt-outcome-form select", "temporary");
  submit(ui, ".attempt-outcome-form");
  assert.equal(saved, undefined);
  setValue(
    ui,
    ".attempt-outcome-form textarea",
    "Recovered for 15 minutes; failures returned.",
  );
  submit(ui, ".attempt-outcome-form");
  await until(() => ui.document.querySelector(".attempt-temporary"));
  assert.deepEqual(saved, {
    path: `/incidents/api/incidents/${incident.id}/attempts/attempt-worker`,
    body: {
      expected_version: incident.version,
      outcome: "temporary",
      result: "Recovered for 15 minutes; failures returned.",
    },
  });
  assert.match(
    ui.document.querySelector("#attempt-list").textContent,
    /Latest outcome recorded by Casey/,
  );
});

test("attempt drafts retain focus, selection, and decision version through polls and switching", async (t) => {
  let incident = investigationRecord();
  const other = previousIncident({ status: "investigating" });
  let saved;
  const ui = workspace(t, async (path, options) => {
    if (options.method === "PATCH") {
      saved = JSON.parse(options.body);
      return response({ incident });
    }
    return stateResponse({ ...fixture, incidents: [incident, other] });
  });
  await ready(ui);
  setValue(ui, "#attempt-action", "Inspect release paths.");
  setValue(ui, "#attempt-outcome", "failed");
  setValue(ui, "#attempt-result", "Still failing.");
  setValue(ui, ".attempt-outcome-form select", "temporary");
  setValue(
    ui,
    ".attempt-outcome-form textarea",
    "Worked briefly; checking metrics.",
  );
  const input = ui.document.querySelector(".attempt-outcome-form textarea");
  input.focus();
  input.setSelectionRange(3, 9);
  incident = addEntry(incident, "Teammate supplied more evidence.");
  await ui.poll();
  assert.equal(
    ui.document.activeElement,
    ui.document.querySelector(".attempt-outcome-form textarea"),
  );
  assert.equal(ui.document.activeElement.selectionStart, 3);
  assert.equal(ui.document.activeElement.selectionEnd, 9);
  assert.equal(
    ui.document.querySelector(".attempt-outcome-form textarea").value,
    "Worked briefly; checking metrics.",
  );
  assert.equal(
    Number(ui.document.querySelector(".attempt-outcome-form").dataset.version),
    current().version,
  );
  ui.document.querySelector('[data-incident-id="inc-previous"]').click();
  ui.document.querySelector(`[data-incident-id="${incident.id}"]`).click();
  assert.equal(
    ui.document.querySelector("#attempt-action").value,
    "Inspect release paths.",
  );
  assert.equal(ui.document.querySelector("#attempt-outcome").value, "failed");
  assert.equal(
    ui.document.querySelector("#attempt-result").value,
    "Still failing.",
  );
  assert.equal(
    ui.document.querySelector(".attempt-outcome-form textarea").value,
    "Worked briefly; checking metrics.",
  );
  submit(ui, ".attempt-outcome-form");
  await until(
    () =>
      saved &&
      !ui.document.querySelector(".attempt-outcome-form button").disabled,
  );
  assert.equal(saved.expected_version, current().version);
});

test("conflicting attempt outcomes refresh the version and keep the proposed outcome for review", async (t) => {
  let incident = investigationRecord();
  const calls = [];
  const ui = workspace(t, async (path, options) => {
    if (options.method === "PATCH") {
      calls.push(JSON.parse(options.body));
      if (calls.length === 1) {
        incident = addEntry(incident, "Another teammate investigated.");
        return response({ detail: "Stale version" }, 409);
      }
      return response({ incident });
    }
    return stateResponse({ ...fixture, incidents: [incident] });
  });
  await ready(ui);
  setValue(ui, ".attempt-outcome-form select", "failed");
  setValue(
    ui,
    ".attempt-outcome-form textarea",
    "No improvement after the restart.",
  );
  submit(ui, ".attempt-outcome-form");
  await until(() =>
    ui.document
      .querySelector("#workspace-status")
      .textContent.includes("Another teammate"),
  );
  assert.equal(
    ui.document.querySelector(".attempt-outcome-form select").value,
    "failed",
  );
  assert.equal(
    ui.document.querySelector(".attempt-outcome-form textarea").value,
    "No improvement after the restart.",
  );
  submit(ui, ".attempt-outcome-form");
  await until(
    () =>
      calls.length === 2 &&
      !ui.document.querySelector(".attempt-outcome-form button").disabled,
  );
  assert.equal(calls[0].expected_version, current().version);
  assert.equal(calls[1].expected_version, incident.version);
});

test("agents can suggest untested actions while viewers and resolved tickets cannot record attempts", async (t) => {
  let snapshot = {
    ...fixture,
    actor: { ...fixture.actor, kind: "agent" },
    incidents: [investigationRecord()],
  };
  let saved;
  const ui = workspace(t, async (path, options) => {
    if (options.method === "POST") {
      saved = JSON.parse(options.body);
      return response({ incident: snapshot.incidents[0] });
    }
    return stateResponse(snapshot);
  });
  await ready(ui);
  assert.equal(ui.document.querySelector(".attempt-outcome-form"), null);
  assert.equal(ui.document.querySelector("#attempt-outcome").disabled, true);
  setValue(ui, "#attempt-action", "Inspect the cleanup path.");
  submit(ui, "#attempt-form");
  await until(
    () => saved && !ui.document.querySelector("#add-attempt").disabled,
  );
  assert.equal(saved.outcome, "not_tested");
  snapshot = { ...snapshot, actor: { ...fixture.actor, can_write: false } };
  await ui.poll();
  assert.equal(ui.document.querySelector("#add-attempt").disabled, true);
  assert.equal(ui.document.querySelector(".attempt-outcome-form"), null);
  snapshot = {
    ...fixture,
    incidents: [investigationRecord({ status: "resolved" })],
  };
  await ui.poll();
  assert.equal(ui.document.querySelector("#add-attempt").disabled, true);
  assert.equal(ui.document.querySelector(".attempt-outcome-form"), null);
  assert.match(
    ui.document.querySelector("#attempt-help").textContent,
    /Reopen/,
  );
});

test("next-step guidance is shared, labelled, and preserves the custom question and human decisions", async (t) => {
  let call;
  const complete = chatTurn({
    purpose: "next_steps",
    prompt: "INTERNAL GUIDANCE INSTRUCTIONS",
    response: "Check connection cleanup on the exception path.",
  });
  const ui = workspace(t, async (path, options) => {
    if (path.endsWith("/chat/stream")) {
      call = JSON.parse(options.body);
      return streamResponse(
        sse({
          type: "done",
          turn: complete,
          incident: investigationRecord({
            chat: [complete],
            updated_at: "2099-01-01T00:00:00+00:00",
          }),
        }),
      );
    }
    return stateResponse({ ...fixture, incidents: [investigationRecord()] });
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", "My own question.");
  ui.document.querySelector("#next-steps").click();
  await until(() =>
    ui.document
      .querySelector("#ticket-chat")
      .textContent.includes(complete.response),
  );
  assert.equal(call.purpose, "next_steps");
  assert.equal(call.related_incident_id, undefined);
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "My own question.",
  );
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Next steps.*What should we try next\?/s,
  );
  assert.doesNotMatch(
    ui.document.querySelector("#ticket-chat").textContent,
    /INTERNAL GUIDANCE/,
  );
  assert.equal(
    ui.document.querySelector("#detail-status").textContent,
    "Investigating",
  );
  assert.match(
    ui.document.querySelector("#attempt-list").textContent,
    /Not tested/,
  );
});

test("fix comparison sends the reviewed target and shows a friendly shared prompt", async (t) => {
  let call;
  const complete = chatTurn({
    purpose: "compare_fix",
    related_incident_id: "inc-previous",
    prompt: "INTERNAL COMPARISON INSTRUCTIONS",
    response:
      "The earlier pool limit was lower. Verify the cleanup path before reusing that fix.",
  });
  const ui = workspace(t, async (path, options) => {
    if (path.endsWith("/chat/stream")) {
      call = JSON.parse(options.body);
      return streamResponse(
        sse({
          type: "done",
          turn: complete,
          incident: investigationRecord({
            chat: [complete],
            updated_at: "2099-01-01T00:00:00+00:00",
          }),
        }),
      );
    }
    return stateResponse({
      ...fixture,
      incidents: [investigationRecord(), previousIncident()],
    });
  });
  await ready(ui);
  setValue(ui, "#chat-prompt", "Keep my draft.");
  ui.document.querySelector(".compare-fix").click();
  await until(() =>
    ui.document
      .querySelector("#ticket-chat")
      .textContent.includes(complete.response),
  );
  assert.equal(call.purpose, "compare_fix");
  assert.equal(call.related_incident_id, "inc-previous");
  assert.equal(
    ui.document.querySelector("#chat-prompt").value,
    "Keep my draft.",
  );
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /Fix comparison.*Compare this incident with Previous checkout outage/s,
  );
  assert.doesNotMatch(
    ui.document.querySelector("#ticket-chat").textContent,
    /INTERNAL COMPARISON/,
  );
});

test("contextual guidance obeys viewer, teammate pending, and unreviewed comparison restrictions", async (t) => {
  let incident = investigationRecord();
  let actor = { ...fixture.actor, can_write: false };
  let calls = 0;
  const ui = workspace(t, async (path) => {
    if (path.endsWith("/chat/stream")) calls += 1;
    return stateResponse({
      ...fixture,
      actor,
      incidents: [incident, previousIncident()],
    });
  });
  await ready(ui);
  assert.equal(ui.document.querySelector("#next-steps").disabled, true);
  assert.equal(ui.document.querySelector(".compare-fix").disabled, true);
  actor = fixture.actor;
  incident = investigationRecord({
    chat: [chatTurn({ status: "pending", completed_at: null, response: "" })],
  });
  await ui.poll();
  assert.equal(ui.document.querySelector("#next-steps").disabled, true);
  assert.equal(ui.document.querySelector(".compare-fix").disabled, true);
  incident = investigationRecord({
    related: {
      status: "complete",
      matches: [relatedMatch({ assessment: "unreviewed" })],
    },
  });
  await ui.poll();
  assert.equal(ui.document.querySelector("#next-steps").disabled, false);
  assert.equal(ui.document.querySelector(".compare-fix"), null);
  incident = investigationRecord({
    related: { status: "failed", matches: [relatedMatch()] },
  });
  await ui.poll();
  assert.equal(ui.document.querySelector(".compare-fix"), null);
  assert.equal(calls, 0);
});

test("contextual retries keep separate idempotency keys by purpose and comparison target", async (t) => {
  const calls = [];
  const incident = investigationRecord({
    related: {
      status: "complete",
      matches: [
        relatedMatch(),
        relatedMatch({ incident_id: "inc-other", title: "Other incident" }),
      ],
    },
  });
  const ui = workspace(t, async (path, options) => {
    if (path.endsWith("/chat/stream")) {
      calls.push(JSON.parse(options.body));
      return streamResponse(sse({ type: "token", text: "Partial suggestion" }));
    }
    return stateResponse({
      ...fixture,
      incidents: [
        incident,
        previousIncident(),
        previousIncident({ id: "inc-other" }),
      ],
    });
  });
  await ready(ui);
  const waitAfter = async (count) =>
    until(
      () =>
        calls.length === count &&
        !ui.document.querySelector("#next-steps").disabled,
    );
  ui.document.querySelector('[data-related-id="inc-previous"]').click();
  await waitAfter(1);
  ui.document.querySelector('[data-related-id="inc-other"]').click();
  await waitAfter(2);
  ui.document.querySelector("#next-steps").click();
  await waitAfter(3);
  ui.document.querySelector('[data-related-id="inc-previous"]').click();
  await waitAfter(4);
  assert.equal(calls[0].idempotency_key, calls[3].idempotency_key);
  assert.notEqual(calls[0].idempotency_key, calls[1].idempotency_key);
  assert.notEqual(calls[0].idempotency_key, calls[2].idempotency_key);
});

test("a polled failed comparison uses a fresh retry key after another contextual action", async (t) => {
  const calls = [];
  let incident = investigationRecord();
  const ui = workspace(t, async (path, options) => {
    if (path.endsWith("/chat/stream")) {
      const body = JSON.parse(options.body);
      calls.push(body);
      if (calls.length === 1)
        return streamResponse(
          sse({ type: "token", text: "Interrupted comparison" }),
        );
      if (body.purpose === "next_steps") {
        const complete = chatTurn({ id: "chat-next", purpose: "next_steps" });
        incident = {
          ...incident,
          chat: [complete],
          updated_at: "2099-01-01T00:00:00+00:00",
        };
        return streamResponse(sse({ type: "done", turn: complete, incident }));
      }
      return response({ detail: "Model unavailable" }, 503);
    }
    return stateResponse({
      ...fixture,
      incidents: [incident, previousIncident()],
    });
  });
  await ready(ui);
  ui.document.querySelector(".compare-fix").click();
  await until(
    () =>
      calls.length === 1 && !ui.document.querySelector("#next-steps").disabled,
  );
  ui.document.querySelector("#next-steps").click();
  await until(
    () =>
      calls.length === 2 && !ui.document.querySelector("#next-steps").disabled,
  );
  const failed = chatTurn({
    id: "chat-failed-comparison",
    purpose: "compare_fix",
    related_incident_id: "inc-previous",
    idempotency_key: calls[0].idempotency_key,
    status: "failed",
    response: "",
    error: "The comparison failed after the live connection stopped.",
  });
  incident = { ...incident, chat: [failed, ...incident.chat] };
  await ui.poll();
  assert.match(
    ui.document.querySelector("#ticket-chat").textContent,
    /comparison failed/,
  );
  ui.document.querySelector(".compare-fix").click();
  await until(
    () =>
      calls.length === 3 && !ui.document.querySelector("#next-steps").disabled,
  );
  assert.notEqual(calls[0].idempotency_key, calls[2].idempotency_key);
});
