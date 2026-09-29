// Numbers come from immutable turn IDs; adding a summary never renumbers a turn.
let revision = 0,
  selected = null;
const positions = new Map();
const escape = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );

export async function drawMemoryGraph(state) {
  const version = ++revision;
  const svg = document.querySelector("#graph");
  const chart = document.querySelector("#shared-list");
  const nodes = [],
    edges = [];
  for (const [author, turns] of Object.entries(state.memory)) {
    turns.forEach((turn, index) => {
      const number = turn.id * 2 - 1;
      nodes.push({
        number,
        author,
        kind: "Conversation",
        text: turn.prompt,
        content: JSON.stringify([turn.prompt, turn.response]),
      });
      if (index)
        edges.push([turns[index - 1].id * 2 - 1, number, "Conversation order"]);
    });
  }
  for (const entry of state.shared) {
    nodes.push({
      number: entry.source_turn * 2,
      author: entry.author,
      kind: "Shared summary",
      text: entry.summary,
      content: entry.summary,
    });
    edges.push([
      entry.source_turn * 2 - 1,
      entry.source_turn * 2,
      "Source to summary",
    ]);
  }
  nodes.sort((a, b) => a.number - b.number);
  const numbers = new Set(nodes.map((n) => n.number));
  for (const key of positions.keys())
    if (!numbers.has(key)) positions.delete(key);
  if (!numbers.has(selected)) selected = null;
  const height = Math.max(400, Math.ceil(nodes.length / 8) * 360 + 40);
  svg.setAttribute("viewBox", `0 0 600 ${height}`);
  svg.style.height = `${height * 0.8}px`;
  nodes.forEach((n, i) => {
    if (!positions.has(n.number))
      positions.set(n.number, {
        x: 300 + 205 * Math.cos(((i % 8) * Math.PI) / 4 - Math.PI / 2),
        y:
          200 +
          Math.floor(i / 8) * 360 +
          145 * Math.sin(((i % 8) * Math.PI) / 4 - Math.PI / 2),
      });
  });
  const connections = edges.filter(
    ([a, b]) => numbers.has(a) && numbers.has(b),
  );
  function paint() {
    svg.innerHTML =
      connections
        .map(([a, b, label]) => {
          const p = positions.get(a),
            q = positions.get(b);
          return `<line class="graph-edge" x1="${p.x}" y1="${p.y}" x2="${q.x}" y2="${q.y}"><title>${a} → ${b}: ${label}</title></line>`;
        })
        .join("") +
      nodes
        .map((n) => {
          const p = positions.get(n.number);
          return `<g class="memory-node${selected === n.number ? " selected" : ""}" data-node="${n.number}" transform="translate(${p.x} ${p.y})" role="button" tabindex="0" aria-label="Node ${n.number}: ${escape(n.kind)}" aria-pressed="${selected === n.number}"><circle r="22"/><text dy=".35em">${n.number}</text></g>`;
        })
        .join("");
    if (!nodes.length)
      svg.innerHTML =
        '<text x="300" y="190" class="graph-empty">Your memory graph starts with a conversation.</text>';
  }
  function select(number, scroll = true) {
    selected = number;
    paint();
    chart
      .querySelectorAll("[data-row]")
      .forEach((row) =>
        row.classList.toggle("selected", Number(row.dataset.row) === number),
      );
    chart
      .querySelectorAll("[data-select]")
      .forEach((button) =>
        button.setAttribute(
          "aria-pressed",
          Number(button.dataset.select) === number,
        ),
      );
    if (scroll)
      chart
        .querySelector(`[data-row="${number}"]`)
        ?.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }
  paint();
  document.querySelector("#graph-count").textContent =
    `${nodes.length} nodes · ${connections.length} edges`;
  chart.innerHTML = nodes.length
    ? `<table class="memory-chart"><caption>Memory index <span>SHA-256 · select a number to locate its memory</span></caption><thead><tr><th scope="col">Node</th><th scope="col">Memory / hash</th></tr></thead><tbody>${nodes.map((n) => `<tr data-row="${n.number}"><td><button class="node-number" data-select="${n.number}" aria-label="Select node ${n.number}">${n.number}</button></td><td><div class="memory-meta">${escape(state.names[n.author] || n.author)} · ${n.kind}</div><div class="memory-text">${escape(n.text)}</div><code data-hash="${n.number}">Computing hash…</code></td></tr>`).join("")}</tbody></table>`
    : '<div class="empty-context">Each numbered node will map to a memory and its hash here.</div>';
  chart.onclick = (e) => {
    const button = e.target.closest("[data-select]");
    if (button) select(Number(button.dataset.select), false);
  };
  svg.onclick = (e) => {
    const node = e.target.closest("[data-node]");
    if (node) select(Number(node.dataset.node));
  };
  svg.onkeydown = (e) => {
    const node = e.target.closest("[data-node]");
    if (node && ["Enter", " "].includes(e.key)) {
      e.preventDefault();
      select(Number(node.dataset.node));
      svg.querySelector(`[data-node="${selected}"]`)?.focus();
    }
  };
  let dragging = null;
  svg.onpointerdown = (e) => {
    const node = e.target.closest("[data-node]");
    if (!node) return;
    dragging = Number(node.dataset.node);
    svg.setPointerCapture(e.pointerId);
  };
  svg.onpointermove = (e) => {
    if (dragging === null) return;
    const point = new DOMPoint(e.clientX, e.clientY).matrixTransform(
      svg.getScreenCTM().inverse(),
    );
    positions.set(dragging, {
      x: Math.max(25, Math.min(575, point.x)),
      y: Math.max(25, Math.min(height - 25, point.y)),
    });
    paint();
  };
  svg.onpointerup = () => {
    if (dragging !== null) select(dragging);
    dragging = null;
  };
  svg.onpointercancel = () => {
    dragging = null;
  };
  document.querySelector("#graph-layout").onclick = () => {
    positions.clear();
    drawMemoryGraph(state);
  };
  if (selected !== null) select(selected, false);
  await Promise.all(
    nodes.map(async (n) => {
      let hash;
      try {
        const digest = await crypto.subtle.digest(
          "SHA-256",
          new TextEncoder().encode(n.content),
        );
        hash = Array.from(new Uint8Array(digest), (b) =>
          b.toString(16).padStart(2, "0"),
        ).join("");
      } catch {
        hash = "Hash unavailable — use HTTPS or localhost";
      }
      if (version !== revision) return;
      const cell = chart.querySelector(`[data-hash="${n.number}"]`);
      if (cell) cell.textContent = hash;
    }),
  );
}
