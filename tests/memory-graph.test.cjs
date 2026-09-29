const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { webcrypto, createHash } = require("node:crypto");
const { JSDOM } = require("jsdom");

test("numbered memories keep their identity, hashes, source edges and selection", async () => {
  const dom = new JSDOM(
    fs.readFileSync("src/memora/static/index.html", "utf8"),
    { runScripts: "outside-only" },
  );
  const w = dom.window;
  Object.defineProperty(w, "crypto", { value: webcrypto });
  w.TextEncoder = TextEncoder;
  w.HTMLElement.prototype.scrollIntoView = () => {};
  w.eval(
    fs
      .readFileSync("src/memora/static/memory-graph.js", "utf8")
      .replace("export async function", "async function"),
  );
  const state = {
    names: { a: "Alex" },
    memory: {
      a: [
        { id: 1, prompt: "<img src=x>", response: "Reply" },
        { id: 2, prompt: "Next", response: "OK" },
      ],
    },
    shared: [{ id: 1, source_turn: 1, author: "a", summary: "Summary" }],
  };
  await w.drawMemoryGraph(state);
  assert.deepEqual(
    [...w.document.querySelectorAll(".memory-node text")].map(
      (n) => n.textContent,
    ),
    ["1", "2", "3"],
  );
  assert.equal(w.document.querySelectorAll(".graph-edge").length, 2);
  assert.equal(
    w.document.querySelector('[data-hash="1"]').textContent,
    createHash("sha256")
      .update(JSON.stringify(["<img src=x>", "Reply"]))
      .digest("hex"),
  );
  assert.equal(w.document.querySelectorAll(".memory-chart img").length, 0);
  w.document.querySelector('[data-select="2"]').click();
  assert.equal(
    w.document.querySelector(".memory-node.selected").dataset.node,
    "2",
  );
  state.memory.a.push({ id: 3, prompt: "Third", response: "OK" });
  await w.drawMemoryGraph(state);
  assert.equal(
    w.document.querySelector('[data-row="3"] .memory-text').textContent,
    "Next",
  );
  assert.equal(
    w.document.querySelector(".memory-node.selected").dataset.node,
    "2",
  );
  state.memory = {};
  state.shared = [];
  await w.drawMemoryGraph(state);
  assert.equal(w.document.querySelectorAll(".memory-node").length, 0);
  assert.match(
    w.document.querySelector("#shared-list").textContent,
    /Each numbered node/,
  );
  dom.window.close();
});
