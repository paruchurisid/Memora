const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { JSDOM } = require("jsdom");
const html = fs.readFileSync("src/memora/static/index.html", "utf8");
const script = fs.readFileSync("src/memora/static/library.js", "utf8");
const record = {
  id: "archive1",
  title: "<img src=x onerror=alert(1)>",
  project: "Demo",
  category: "Debugging",
  author: "Sam",
  source: "Memora",
  summary: "Investigated error",
  summary_method: "Extractive overview",
  visibility: "private",
  created_at: 1,
  updated_at: 1,
  tags: ["fix"],
  exchange_count: 1,
  can_edit: true,
  turns: [
    { prompt: "<script>bad()</script>", response: "Evidence with a caveat" },
  ],
};
async function tick() {
  await new Promise((resolve) => setTimeout(resolve, 20));
}
function setup(t, handler, preferences = {}) {
  const dom = new JSDOM(html, {
    url: "http://localhost:8000",
    runScripts: "outside-only",
  });
  t.after(() => dom.window.close());
  dom.window.fetch = async (path, options) => handler(path, options);
  dom.window.HTMLDialogElement.prototype.showModal = function () {
    this.open = true;
  };
  dom.window.HTMLDialogElement.prototype.close = function () {
    this.open = false;
  };
  for (const [key, value] of Object.entries(preferences))
    dom.window.localStorage.setItem(key, value);
  dom.window.eval(script);
  return dom.window;
}
const response = (data, ok = true) => ({ ok, json: async () => data });

test("standalone notes appear in the list and edit their full original text", async (t) => {
  const items = [],
    writes = [];
  const win = setup(t, (path, options) => {
    if (options.method === "POST") {
      const body = JSON.parse(options.body);
      writes.push(body);
      if (!items.length)
        items.push({
          ...record,
          id: "standalone1",
          kind: "note",
          title: body.title,
          content: body.content,
          summary: body.content,
          turns: [],
          source: "User note",
          summary_method: "User-authored note",
          notes: [],
        });
      else Object.assign(items[0], body, { summary: body.content });
      return response({ record: items[0] });
    }
    return response(
      path.endsWith("/standalone1")
        ? { record: items[0] }
        : { records: items, collections: [] },
    );
  });
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  doc.getElementById("new-standalone-note").click();
  await tick();
  doc.getElementById("standalone-title").value = "My own plan";
  doc.getElementById("standalone-content").value =
    "<script>literal note</script>";
  doc
    .getElementById("standalone-note-form")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.equal(writes[0].kind, "note");
  assert.match(
    doc.querySelector("[data-archive]").textContent,
    /Standalone note/,
  );
  assert.match(
    doc.querySelector(".note-standalone").textContent,
    /literal note/,
  );
  assert.equal(doc.querySelector(".note-standalone script"), null);
  assert.equal(doc.querySelector(".library-transcript").hidden, true);
  doc.querySelector('#library-edit textarea[name="content"]').value =
    "Revised plan";
  doc
    .getElementById("library-edit")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.equal(writes[1].content, "Revised plan");
  assert.equal(
    doc.querySelector(".note-standalone .library-summary").textContent,
    "Revised plan",
  );
});

test("nested folders browse with breadcrumbs and support rename and subfolder creation", async (t) => {
  const folders = [
    {
      id: "root",
      name: "Platform",
      parent_id: "",
      visibility: "private",
      author: "Sam",
      conversation_count: 0,
    },
    {
      id: "child",
      name: "Research",
      parent_id: "root",
      visibility: "private",
      author: "Sam",
      conversation_count: 0,
    },
  ];
  const writes = [];
  const win = setup(t, (path, options) => {
    if (options.method === "POST") {
      const body = JSON.parse(options.body);
      writes.push(body);
      if (body.action === "rename") {
        Object.assign(folders[1], body);
        return response({ ok: true });
      }
      folders.push({
        id: "new-subfolder",
        ...body,
        author: "Sam",
        conversation_count: 0,
      });
      return response({ collection_id: "new-subfolder" });
    }
    return response({ records: [], collections: folders });
  });
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  assert.ok(
    doc
      .querySelector('[data-collection="root"]')
      .parentElement.querySelector('[data-collection="child"]'),
  );
  doc.querySelector('[data-collection="child"]').click();
  assert.match(
    doc.getElementById("folder-breadcrumbs").textContent,
    /Platform.*Research/,
  );
  doc.getElementById("folder-edit").click();
  assert.equal(doc.querySelector('#folder-parent option[value="child"]'), null);
  doc.getElementById("collection-name").value = "Findings";
  doc
    .getElementById("collection-create-form")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.equal(writes[0].action, "rename");
  assert.match(
    doc.getElementById("folder-breadcrumbs").textContent,
    /Findings/,
  );
  doc.getElementById("new-collection").click();
  assert.equal(doc.getElementById("folder-parent").value, "child");
  assert.equal(doc.getElementById("folder-visibility").disabled, true);
  doc.getElementById("collection-name").value = "Evidence";
  doc
    .getElementById("collection-create-form")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.equal(writes[1].parent_id, "child");
  assert.match(
    doc.getElementById("folder-breadcrumbs").textContent,
    /Platform.*Findings.*Evidence/,
  );
});

test("user notes stay distinct from AI summaries, support editing, and retain source labels without colors", async (t) => {
  const current = {
    ...record,
    summary_method: "AI-generated summary",
    notes: [],
  };
  const writes = [];
  const win = setup(
    t,
    (path, options) => {
      if (path.endsWith("/notes") && options.method === "POST") {
        const body = JSON.parse(options.body);
        writes.push(body);
        if (body.action === "add")
          current.notes.push({
            id: "note1",
            author: "Sam",
            content: body.content,
            updated_at: 1,
            can_edit: true,
          });
        if (body.action === "edit") current.notes[0].content = body.content;
        if (body.action === "delete") current.notes = [];
        return response({ ok: true });
      }
      return response(
        path.endsWith("/archive1")
          ? { record: current }
          : { records: [current] },
      );
    },
    { "memora-note-colors": "off" },
  );
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  doc.querySelector("[data-archive]").click();
  await tick();
  assert.equal(doc.getElementById("note-colors-toggle").checked, false);
  assert.equal(doc.querySelector(".note-ai h3").textContent, "AI summary");
  doc.getElementById("user-note-content").value =
    "<img src=x onerror=alert(1)> User correction";
  doc
    .getElementById("note-add-form")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.match(doc.querySelector(".note-user").textContent, /User note · Sam/);
  assert.equal(doc.querySelector(".note-user img"), null);
  assert.equal(
    doc.querySelector(".library-summary").textContent,
    record.summary,
  );
  doc.getElementById("note-colors-toggle").click();
  assert.equal(
    doc
      .getElementById("conversation-library")
      .classList.contains("note-colors"),
    true,
  );
  assert.equal(win.localStorage.getItem("memora-note-colors"), "on");
  doc.querySelector("[data-edit-note]").click();
  const form = doc.querySelector("[data-note-edit-form]");
  form.querySelector("textarea").value = "Updated human conclusion";
  form.dispatchEvent(
    new win.Event("submit", { bubbles: true, cancelable: true }),
  );
  await tick();
  assert.equal(
    doc.querySelector(".user-note-content").textContent,
    "Updated human conclusion",
  );
  win.confirm = () => true;
  doc.querySelector("[data-delete-note]").click();
  await tick();
  assert.equal(doc.querySelector(".note-user"), null);
  assert.deepEqual(
    writes.map((write) => write.action),
    ["add", "edit", "delete"],
  );
});

test("existing projects and categories are selectable on import and new names require explicit creation", async (t) => {
  const writes = [];
  const win = setup(t, (path, options) => {
    if (path.endsWith("/state"))
      return response({ state: { viewer_id: "person" } });
    if (options.method === "POST") {
      writes.push(JSON.parse(options.body));
      return response({ record });
    }
    return response(
      path.endsWith("/archive1")
        ? { record }
        : {
            records: [record],
            organization: {
              projects: ["Unsorted", "Platform"],
              categories: ["Debugging", "Review"],
            },
          },
    );
  });
  const doc = win.document;
  doc.getElementById("import-chat").click();
  await tick();
  assert.equal(doc.getElementById("archive-project").tagName, "SELECT");
  assert.equal(doc.getElementById("archive-category").tagName, "SELECT");
  doc.getElementById("archive-project").value = "Platform";
  doc.getElementById("archive-category").value = "Review";
  doc.getElementById("archive-transcript").value = "Original conversation";
  doc
    .getElementById("archive-form")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.equal(writes[0].project, "Platform");
  assert.equal(writes[0].category, "Review");
  assert.equal(doc.getElementById("edit-project").tagName, "SELECT");
  const selector = doc.getElementById("edit-project");
  selector.value = "__new__";
  selector.dispatchEvent(new win.Event("change"));
  assert.equal(doc.getElementById("edit-project-new").hidden, false);
  doc.getElementById("edit-project-new").value = "New platform";
  doc
    .getElementById("library-edit")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.equal(writes[1].project, "New platform");
});

test("creating a shared collection selects it without moving a private chat", async (t) => {
  const collections = [],
    writes = [];
  const win = setup(t, (path, options) => {
    if (path.endsWith("/collections") && options.method === "POST") {
      const body = JSON.parse(options.body);
      writes.push(body);
      collections.push({
        id: "new-folder",
        name: body.name,
        author: "Sam",
        conversation_count: 0,
      });
      return response({ collection_id: "new-folder" });
    }
    return response({ records: [record], collections });
  });
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  doc.getElementById("new-collection").click();
  assert.equal(doc.getElementById("collection-create-form").hidden, false);
  doc.getElementById("collection-name").value = "Design notes";
  doc
    .getElementById("collection-create-form")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.deepEqual(writes, [
    { name: "Design notes", parent_id: "", visibility: "private" },
  ]);
  assert.equal(
    doc
      .querySelector('[data-collection="new-folder"]')
      .getAttribute("aria-pressed"),
    "true",
  );
  assert.equal(doc.querySelector("[data-archive]"), null);
  doc.querySelector('[data-collection=""]').click();
  assert.ok(doc.querySelector("[data-archive]"));
});

test("shared collections filter teammates' chats and allow contributions without source edits", async (t) => {
  const shared = {
    ...record,
    visibility: "team",
    can_edit: false,
    collection_ids: [],
  };
  const collection = {
    id: "folder1",
    name: "Login bugs <img>",
    author: "Alice",
    conversation_count: 0,
  };
  const writes = [];
  const win = setup(t, (path, options) => {
    if (options.method === "POST") {
      const body = JSON.parse(options.body);
      writes.push(body);
      shared.collection_ids = body.action === "add" ? [collection.id] : [];
      collection.conversation_count = shared.collection_ids.length;
      return response({ ok: true });
    }
    return response(
      path.endsWith("/archive1")
        ? { record: shared }
        : { records: [shared], collections: [collection] },
    );
  });
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  assert.match(
    doc.getElementById("library-collections").textContent,
    /Login bugs <img>/,
  );
  assert.equal(
    doc.getElementById("library-collections").querySelector("img"),
    null,
  );
  doc.querySelector('[data-collection="folder1"]').click();
  assert.equal(doc.querySelector("[data-archive]"), null);
  doc.querySelector('[data-collection=""]').click();
  doc.querySelector("[data-archive]").click();
  await tick();
  assert.equal(doc.getElementById("library-edit"), null);
  doc
    .getElementById("collection-add-form")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.deepEqual(writes, [{ record_id: "archive1", action: "add" }]);
  doc.querySelector('[data-collection="folder1"]').click();
  assert.ok(doc.querySelector("[data-archive]"));
  doc.querySelector("[data-archive]").click();
  await tick();
  doc.querySelector("[data-remove-collection]").click();
  await tick();
  assert.deepEqual(writes[1], { record_id: "archive1", action: "remove" });
  assert.equal(doc.querySelector("[data-archive]"), null);
});

test("private archives cannot be contributed from the reading pane", async (t) => {
  const win = setup(t, (path) =>
    response(
      path.endsWith("/archive1")
        ? { record }
        : {
            records: [record],
            collections: [
              {
                id: "folder1",
                name: "Team",
                author: "Alice",
                conversation_count: 0,
              },
            ],
          },
    ),
  );
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  doc.querySelector("[data-archive]").click();
  await tick();
  assert.equal(doc.getElementById("collection-add-form"), null);
  assert.match(
    doc.querySelector(".collection-membership").textContent,
    /This chat is private/,
  );
});

test("library escapes transcripts and requires explicit consent before sharing", async (t) => {
  const writes = [];
  const win = setup(t, (path, options) => {
    if (options.method) writes.push(JSON.parse(options.body));
    return response(
      path.includes("/archive1") ? { record } : { records: [record] },
    );
  });
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  assert.equal(doc.querySelector("main.workspace").hidden, true);
  doc.querySelector("[data-archive]").click();
  await tick();
  assert.match(
    doc.getElementById("library-detail").textContent,
    /<script>bad\(\)<\/script>/,
  );
  assert.equal(
    doc.getElementById("library-detail").querySelector("script, img"),
    null,
  );
  win.confirm = () => false;
  doc.getElementById("library-share").click();
  await tick();
  assert.deepEqual(writes, []);
  win.confirm = () => true;
  doc.getElementById("library-share").click();
  await tick();
  assert.deepEqual(writes, [{ visibility: "team" }]);
});

test("revoked archives are removed from the reading pane", async (t) => {
  let revoked = false;
  const win = setup(t, (path) =>
    path.includes("/archive1")
      ? response(
          revoked ? { detail: "Conversation not found" } : { record },
          !revoked,
        )
      : response({ records: revoked ? [] : [record] }),
  );
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  doc.querySelector("[data-archive]").click();
  await tick();
  assert.match(
    doc.getElementById("library-detail").textContent,
    /Evidence with a caveat/,
  );
  revoked = true;
  doc.getElementById("view-library").click();
  await tick();
  assert.doesNotMatch(
    doc.getElementById("library-detail").textContent,
    /Evidence with a caveat/,
  );
  assert.equal(doc.querySelector("[data-archive]"), null);
});
