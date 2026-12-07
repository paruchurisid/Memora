const products = {
  folderization: {
    number: "01",
    category: "KNOWLEDGE ORGANIZATION",
    name: "Folderization",
    origin: "Brian’s Google Drive product",
    description:
      "Organize conversations and notes in a folder-first library. Keep each folder’s description and decisions nearby, track source history, and move or restore items while respecting privacy.",
    highlights: [
      "Browse folders and unfiled items; move one or many items directly, or drag them onto a folder.",
      "Pin useful sources and maintain folder overviews with decisions, open questions, and recent context.",
      "Review source and comment history; recover trashed items and folder trees with private defaults.",
      "Search full transcripts and keep folders private or team-shared.",
    ],
    useCase:
      "For teams that need to find past decisions and keep related work together.",
    launchHref: "/?view=library",
    launchLabel: "Open Folderization",
  },
  incidents: {
    number: "02",
    category: "INCIDENT RESPONSE",
    name: "Ticket Response",
    origin: "Incident command and ticket AI",
    description:
      "Give every software incident a shared home for impact, evidence, hypotheses, and recovery. Memora’s ticket AI helps teammates catch up and compare current evidence with earlier investigations.",
    highlights: [
      "Keep incident updates, evidence, and fix attempts in one attributed timeline.",
      "Use a shared AI conversation grounded in the current ticket’s details and history.",
      "Review similar tickets, catch up on changes, and track whether a fix worked.",
    ],
    useCase:
      "For engineering teams coordinating investigation and recovery across shifts.",
    launchHref: "/incidents",
    launchLabel: "Open incident workspace",
  },
  slack: {
    number: "03",
    category: "SLACK ASSISTANT",
    name: "Slack Bot",
    origin: "Memora’s Slack product",
    description:
      "Bring Memora’s shared context into Slack. Ask a question for a concise answer, or explicitly share a question and its generated answer with the workspace.",
    highlights: [
      "Mention @Memora with a question to get an answer informed by relevant shared notes.",
      "Use @Memora share when the question and answer should become a shared note.",
      "Keep ordinary questions private; answers cite the notes and authors they use.",
    ],
    useCase:
      "For teams that want useful answers alongside their everyday Slack conversations.",
    setupLabel: "Start the Slack worker",
    setupCommand: "uv run --extra slack python -m memora.slack_bot",
  },
  telegram: {
    number: "04",
    category: "TEAM COMPANION",
    name: "Telegram Bot",
    origin: "Shared-context notifications and local AI chat",
    description:
      "Receive a short update when teammates add shared ideas, a nudge when someone’s note answers a question you were stuck on, and a heads-up when two teammates are working on related things at once. Ask for a digest whenever you need one, or use a private Telegram chat with Memora’s local model.",
    highlights: [
      "Get notifications for new shared notes and ask for an on-demand /summary.",
      "Get a message when a teammate’s shared note answers one of your open questions.",
      "See a hint when your question is already answered in shared context.",
      "Get a heads-up when two teammates are working on related things at the same time.",
      "Chat privately with the local model without publishing messages as shared notes.",
      "Use outbound polling, so the bot does not need an internet-facing webhook.",
    ],
    useCase:
      "For teams that want a lightweight mobile companion for shared context.",
    setupLabel: "Start the Telegram bot",
    setupCommand: "uv run python examples/telegram_bot/bot.py",
  },
};

const dialog = document.querySelector("#product-dialog");
const detail = document.querySelector("#product-detail");
const launchLink = document.querySelector("#product-launch");
const searchInput = document.querySelector("#product-search");
const productCards = [...document.querySelectorAll(".product-card")];
const filters = [...document.querySelectorAll("[data-filter]")];
const count = document.querySelector("#product-count");
const emptyState = document.querySelector("#product-empty");
let activeFilter = "all";

function addText(parent, tag, className, value) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.textContent = value;
  parent.append(element);
  return element;
}

function showProduct(productId) {
  const product = products[productId];
  if (!product) return;

  detail.replaceChildren();
  addText(detail, "span", "detail-number", product.number);
  addText(detail, "span", "product-category", product.category);
  addText(detail, "h2", "", product.name).id = "detail-title";
  addText(detail, "p", "detail-origin", product.origin);
  addText(detail, "p", "detail-description", product.description);

  const heading = addText(
    detail,
    "h3",
    "detail-subheading",
    "What it helps you do",
  );
  heading.id = "detail-highlights";
  const list = document.createElement("ul");
  list.setAttribute("aria-labelledby", heading.id);
  for (const highlight of product.highlights) {
    addText(list, "li", "", highlight);
  }
  detail.append(list);
  addText(detail, "p", "detail-use-case", product.useCase);

  if (product.setupCommand) {
    addText(detail, "span", "product-category detail-setup-label", product.setupLabel);
    addText(detail, "code", "detail-command", product.setupCommand);
  }

  if (product.launchHref) {
    launchLink.href = product.launchHref;
    launchLink.textContent = product.launchLabel;
    launchLink.hidden = false;
  } else {
    launchLink.removeAttribute("href");
    launchLink.textContent = "";
    launchLink.hidden = true;
  }
  dialog.showModal();
}

function filterProducts() {
  const query = searchInput.value.trim().toLocaleLowerCase();
  let visible = 0;
  for (const card of productCards) {
    const categoryMatches =
      activeFilter === "all" || card.dataset.category === activeFilter;
    const searchableText = card.dataset.search + " " + card.textContent;
    const queryMatches =
      !query || searchableText.toLocaleLowerCase().includes(query);
    card.hidden = !(categoryMatches && queryMatches);
    if (!card.hidden) visible += 1;
  }
  count.textContent =
    "Showing " + visible + " " + (visible === 1 ? "product" : "products");
  emptyState.hidden = visible !== 0;
}

for (const filter of filters) {
  filter.addEventListener("click", () => {
    activeFilter = filter.dataset.filter;
    for (const button of filters) {
      button.setAttribute("aria-pressed", String(button === filter));
    }
    filterProducts();
  });
}

searchInput.addEventListener("input", filterProducts);
document.querySelector("#product-grid").addEventListener("click", (event) => {
  const button = event.target.closest("[data-product]");
  if (button) showProduct(button.dataset.product);
});
document.querySelector("#detail-close").addEventListener("click", () => {
  dialog.close();
});
document.querySelector("#detail-done").addEventListener("click", () => {
  dialog.close();
});
dialog.addEventListener("click", (event) => {
  if (event.target === dialog) dialog.close();
});
document.addEventListener("keydown", (event) => {
  const typing =
    document.activeElement instanceof HTMLElement &&
    document.activeElement.matches("input, textarea, select");
  if (event.key === "/" && !typing && !dialog.open) {
    event.preventDefault();
    searchInput.focus();
  }
});

filterProducts();
