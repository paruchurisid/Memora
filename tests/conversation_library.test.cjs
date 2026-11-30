const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { JSDOM } = require("jsdom");
const html = fs.readFileSync("src/memora/static/index.html", "utf8");
const script = fs.readFileSync("src/memora/static/library.js", "utf8");
const extras = fs.readFileSync("src/memora/static/library-extras.js", "utf8");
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
  dom.window.eval(extras);
  dom.window.eval(script);
  return dom.window;
}
const response = (data, ok = true) => ({ ok, json: async () => data });

test("Home shows unfiled items and row Move to relocates items between folders and Home", async (t) => {
  const current = { ...record, collection_ids: [] };
  const folders = ["A", "B"].map((id) => ({
    id,
    name: `Folder ${id}`,
    visibility: "private",
    author: "Sam",
    parent_id: "",
    conversation_count: 0,
  }));
  const writes = [];
  const win = setup(t, (path, options) => {
    if (path.endsWith("/move")) {
      const body = JSON.parse(options.body);
      writes.push(body);
      current.collection_ids = body.destination_id ? [body.destination_id] : [];
      return response({ ok: true });
    }
    return response(
      path.endsWith("/archive1")
        ? { record: current }
        : { records: [current], collections: folders },
    );
  });
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  assert.ok(doc.querySelector('[data-move-record="archive1"]'));
  assert.equal(doc.getElementById("library-detail").hidden, true);
  for (const destination of ["A", "B", ""]) {
    doc.querySelector("[data-move-record]").click();
    doc.getElementById("move-items-destination").value = destination;
    doc
      .getElementById("move-items-form")
      .dispatchEvent(
        new win.Event("submit", { bubbles: true, cancelable: true }),
      );
    await tick();
    assert.equal(doc.querySelector("[data-archive]"), null);
    doc.querySelector(`[data-collection="${destination}"]`).click();
    assert.ok(doc.querySelector("[data-archive]"));
  }
  assert.deepEqual(
    writes.map((body) => body.destination_id),
    ["A", "B", ""],
  );
});

test("bulk selection and drag-and-drop move items without offering team folders for private items", async (t) => {
  const items = [
    { ...record, collection_ids: [] },
    { ...record, id: "second", title: "Second", collection_ids: [] },
  ];
  const folders = [
    {
      id: "private",
      name: "Private folder",
      visibility: "private",
      author: "Sam",
      parent_id: "",
      conversation_count: 0,
    },
    {
      id: "team",
      name: "Team folder",
      visibility: "team",
      author: "Sam",
      parent_id: "",
      conversation_count: 0,
    },
  ];
  const writes = [];
  const win = setup(t, (path, options) => {
    if (path.endsWith("/move")) {
      const body = JSON.parse(options.body);
      writes.push(body);
      for (const item of items)
        if (body.record_ids.includes(item.id))
          item.collection_ids = body.destination_id
            ? [body.destination_id]
            : [];
      return response({ ok: true });
    }
    return response({ records: items, collections: folders });
  });
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  doc.getElementById("select-visible-items").click();
  assert.equal(
    doc.getElementById("library-selected-count").textContent,
    "2 selected",
  );
  doc.getElementById("move-selected-items").click();
  assert.equal(
    doc.querySelector('#move-items-destination option[value="team"]').disabled,
    true,
  );
  doc.getElementById("move-items-destination").value = "private";
  doc
    .getElementById("move-items-form")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.deepEqual(writes[0].record_ids, ["archive1", "second"]);
  assert.equal(doc.querySelector("[data-archive]"), null);
  doc.querySelector('[data-collection="private"]').click();
  assert.equal(doc.querySelectorAll("[data-archive]").length, 2);
  let payload;
  const transfer = {
    setData: (_type, value) => {
      payload = value;
    },
    getData: () => payload,
  };
  const start = new win.Event("dragstart", { bubbles: true });
  Object.defineProperty(start, "dataTransfer", { value: transfer });
  doc.querySelector('[data-drag-record="archive1"]').dispatchEvent(start);
  const drop = new win.Event("drop", { bubbles: true, cancelable: true });
  Object.defineProperty(drop, "dataTransfer", { value: transfer });
  doc.querySelector('[data-drop-folder=""]').dispatchEvent(drop);
  await tick();
  assert.deepEqual(writes[1], { record_ids: ["archive1"], destination_id: "" });
  assert.equal(doc.querySelectorAll("[data-archive]").length, 1);
  doc.querySelector("[data-browse-all]").click();
  assert.equal(doc.querySelectorAll("[data-archive]").length, 2);
});

test("personal bookmarks save and jump to the original exchange", async (t) => {
  let bookmarks = [];
  const writes = [];
  const win = setup(t, (path, options) => {
    if (path.endsWith("/bookmarks") && options.method === "POST") {
      writes.push(JSON.parse(options.body));
      bookmarks = [
        {
          id: "mark1",
          record_id: record.id,
          turn_index: 0,
          label: "Saved exchange",
          ts: 1,
        },
      ];
      return response({ ok: true });
    }
    return response(
      path.endsWith("/archive1")
        ? { record }
        : { records: [record], bookmarks },
    );
  });
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  doc.querySelector("[data-archive]").click();
  await tick();
  doc.querySelector("[data-bookmark-index]").click();
  await tick();
  assert.deepEqual(writes, [{ turn_index: 0 }]);
  assert.equal(
    doc.querySelector("[data-bookmark-index]").getAttribute("aria-pressed"),
    "true",
  );
  doc.getElementById("library-bookmarks").click();
  await tick();
  doc.querySelector("[data-open-bookmark]").click();
  await tick();
  assert.ok(doc.querySelector(".bookmarked-focus"));
  assert.equal(doc.querySelector(".library-transcript").open, true);
});

test("version history and trash expose reversible restore actions", async (t) => {
  let deleted = false;
  const current = { ...record },
    writes = [];
  const win = setup(t, (path, options) => {
    if (options.method === "POST") {
      const body = JSON.parse(options.body);
      writes.push(body);
      if (path.endsWith("/history")) current.title = "Earlier title";
      if (path.endsWith("/trash")) deleted = body.action === "trash";
      return response({ ok: true });
    }
    if (path.includes("/history"))
      return response({
        versions: [
          {
            id: "v1",
            ts: 1,
            author: "Sam",
            fields: {
              title: "Earlier title",
              content: "<script>old text</script>",
            },
          },
        ],
      });
    if (path.endsWith("/trash"))
      return response({
        entries: deleted
          ? [
              {
                type: "record",
                id: record.id,
                title: record.title,
                deleted_at: 1,
              },
            ]
          : [],
      });
    return response(
      path.endsWith("/archive1")
        ? { record: current }
        : { records: deleted ? [] : [current] },
    );
  });
  win.confirm = () => true;
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  doc.querySelector("[data-archive]").click();
  await tick();
  doc.getElementById("item-history").click();
  await tick();
  assert.equal(
    doc.getElementById("library-feature-content").querySelector("script"),
    null,
  );
  doc.querySelector("[data-restore-version]").click();
  await tick();
  assert.equal(writes[0].revision_id, "v1");
  doc.getElementById("library-feature-close").click();
  doc.getElementById("item-trash").click();
  await tick();
  assert.equal(doc.querySelector("[data-archive]"), null);
  doc.getElementById("library-trash").click();
  await tick();
  doc.querySelector("[data-restore-trash]").click();
  await tick();
  assert.ok(doc.querySelector("[data-archive]"));
  assert.equal(writes.at(-1).action, "restore");
});

test("folder overview pins source links and saves team-maintained decisions", async (t) => {
  const collection = {
    id: "folder1",
    name: "Project",
    author: "Sam",
    conversation_count: 1,
    visibility: "team",
  };
  const current = {
    ...record,
    visibility: "team",
    collection_ids: ["folder1"],
  };
  const source = {
    id: record.id,
    title: record.title,
    author: "Sam",
    updated_at: 1,
  };
  let pinned = [],
    editorial = {};
  const writes = [];
  const win = setup(t, (path, options) => {
    if (path.endsWith("/overview")) {
      if (options.method === "POST") {
        const body = JSON.parse(options.body);
        writes.push(body);
        if (body.action === "pin") pinned = [source];
        else editorial = body;
        return response({ ok: true });
      }
      return response({
        overview: {
          name: "Project",
          chat_count: 1,
          note_count: 0,
          contributors: ["Sam"],
          recent: [source],
          pinned,
          editorial,
        },
      });
    }
    return response(
      path.endsWith("/archive1")
        ? { record: current }
        : { records: [current], collections: [collection] },
    );
  });
  const doc = win.document;
  doc.getElementById("view-library").click();
  await tick();
  doc.querySelector('[data-collection="folder1"]').click();
  await tick();
  assert.equal(doc.getElementById("folder-overview").hidden, false);
  assert.equal(
    doc.getElementById("folder-overview").querySelector("img"),
    null,
  );
  doc.querySelector("[data-overview-pin]").click();
  await tick();
  assert.equal(writes[0].action, "pin");
  doc.querySelector('#overview-edit-form [name="decisions"]').value =
    "Keep the current approach";
  doc
    .getElementById("overview-edit-form")
    .dispatchEvent(
      new win.Event("submit", { bubbles: true, cancelable: true }),
    );
  await tick();
  assert.equal(writes[1].decisions, "Keep the current approach");
  doc.querySelector("[data-overview-open]").click();
  await tick();
  assert.match(
    doc.getElementById("library-detail").textContent,
    /Evidence with a caveat/,
  );
});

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
    doc.querySelector("[data-archive]").closest("tr").textContent,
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
