const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { JSDOM } = require("jsdom");
const html = fs.readFileSync("src/memora/static/ktp.html", "utf8");
const script = fs.readFileSync("src/memora/static/ktp.js", "utf8");
const copy = (value) => JSON.parse(JSON.stringify(value));
const fixture = () => ({
  joined: true,
  can_review: false,
  synced_at: 1,
  page_count: 1,
  section_count: 1,
  pages: [
    {
      url: "https://ktp-internal-docs.vercel.app/compliance.html",
      title: "Compliance",
    },
  ],
  suggestions: [
    {
      id: "draft-1",
      version: 1,
      status: "pending",
      author: "Sam",
      source_turn: 1,
      source_prompt: "KTP <img src=x onerror=alert(1)> chapter update",
      content: "Proposed update",
      title: "KTP <img src=x onerror=alert(1)> chapter update",
      target: "https://ktp-internal-docs.vercel.app/compliance.html",
      before: "Existing chapter guide",
      created_at: 1,
      history: [{ action: "suggested" }],
    },
  ],
});
async function until(predicate) {
  for (let i = 0; i < 100; i++) {
    if (predicate()) return;
    await new Promise((r) => setTimeout(r, 5));
  }
  assert.fail("UI did not settle");
}
function workspace(t, handler) {
  const dom = new JSDOM(html, {
    url: "http://localhost/ktp",
    runScripts: "outside-only",
    pretendToBeVisual: true,
  });
  const w = dom.window;
  t.after(() => w.close());
  w.HTMLElement.prototype.scrollIntoView = function () {};
  w.HTMLDialogElement.prototype.showModal = function () {
    this.open = true;
  };
  w.HTMLDialogElement.prototype.close = function () {
    this.open = false;
    this.dispatchEvent(new w.Event("close"));
  };
  let poll;
  w.setInterval = (callback) => {
    poll = callback;
    return 1;
  };
  w.fetch = async (path, options) => {
    const result = await handler(path, options);
    return { ok: true, json: async () => copy(result) };
  };
  w.eval(`(async()=>{${script}})()`);
  return { w, document: w.document, poll: () => poll() };
}
function click(w, selector) {
  w.document.querySelector(selector).click();
}

test("draft rendering escapes source text and polls without overwriting edits or versions", async (t) => {
  const current = fixture();
  const requests = [];
  const { w, document, poll } = workspace(t, async (path, options) => {
    requests.push({ path, options });
    return current;
  });
  await until(() => document.querySelector(".suggestion"));
  assert.equal(document.querySelectorAll(".suggestion img").length, 0);
  assert.match(document.querySelector(".source").textContent, /<img/);
  document.querySelector("details").open = true;
  document.querySelector(".proposed").value = "Unsaved reviewer edit";
  current.suggestions[0].content = "Another reviewer changed this";
  current.suggestions[0].version = 2;
  poll();
  await new Promise((r) => setTimeout(r, 15));
  assert.equal(
    document.querySelector(".proposed").value,
    "Unsaved reviewer edit",
  );
  document.querySelector("details").open = false;
  poll();
  await until(
    () =>
      document.querySelector(".proposed").value ===
      "Another reviewer changed this",
  );
});

test("review access requires admin and unsaved text cannot be approved", async (t) => {
  const current = fixture();
  const actions = [];
  const { w, document } = workspace(t, async (path, options) => {
    if (path.endsWith("/review")) {
      actions.push(JSON.parse(options.body));
      return {};
    }
    return {
      ...current,
      can_review: options.headers.Authorization === "Bearer reviewer-token",
    };
  });
  await until(() => document.querySelector(".suggestion"));
  assert.equal(document.querySelector("[data-action=approve]"), null);
  click(w, "#reviewer-open");
  document.querySelector("#reviewer-token").value = "reviewer-token";
  document
    .querySelector("#reviewer-form")
    .dispatchEvent(new w.Event("submit", { bubbles: true, cancelable: true }));
  await until(() => document.querySelector("[data-action=approve]"));
  assert.equal(document.querySelector("#reviewer-token").value, "");
  document.querySelector(".proposed").value = "Changed text";
  click(w, "[data-action=approve]");
  await until(() =>
    document.querySelector("#notice").textContent.includes("Save your changes"),
  );
  assert.equal(actions.length, 0);
  click(w, "[data-action=edit]");
  await until(() => actions.length === 1);
  assert.equal(actions[0].content, "Changed text");
  assert.equal(actions[0].version, 1);
  await until(
    () => document.querySelector(".proposed").value === "Proposed update",
  );
});

test("assistant shows source passages as text and recovers after a request fails", async (t) => {
  let calls = 0;
  const { w, document } = workspace(t, async (path) => {
    if (path.endsWith("/ask")) {
      calls++;
      if (calls === 1) throw new Error("Sync the wiki first");
      return {
        answer: "Use the member audit [1]. <script>alert(1)</script>",
        sources: [
          {
            number: 1,
            title: "Compliance",
            url: "https://ktp-internal-docs.vercel.app/compliance.html",
            excerpt: "<img src=x onerror=alert(1)>",
          },
        ],
      };
    }
    return fixture();
  });
  await until(() => document.querySelector(".suggestion"));
  document.querySelector("#question").value = "How does compliance work?";
  document
    .querySelector("#ask-form")
    .dispatchEvent(new w.Event("submit", { cancelable: true }));
  await until(
    () =>
      document.querySelector("#question").value === "How does compliance work?",
  );
  document
    .querySelector("#ask-form")
    .dispatchEvent(new w.Event("submit", { cancelable: true }));
  await until(() => document.querySelector(".source-link"));
  assert.equal(
    document.querySelectorAll(
      "#assistant-messages script, #assistant-messages img",
    ).length,
    0,
  );
  assert.equal(document.querySelector(".source-link").target, "_blank");
  assert.equal(
    document.querySelector(".source-link small").textContent,
    "<img src=x onerror=alert(1)>",
  );
  assert.equal(document.querySelector("#ask-submit").disabled, false);
});
