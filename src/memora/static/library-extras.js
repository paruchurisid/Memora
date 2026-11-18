// Source-linked library tools. All data and mutation rights are checked by the server.
(() => {
  const el = (id) => document.getElementById(id);
  const esc = (value) =>
    String(value ?? "").replace(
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
  let state = { bookmarks: [], collections: [], selectedCollection: "" },
    overviewRequest = 0;
  const overviewDrafts = new Map();
  const date = (ts) => new Date(ts * 1000).toLocaleString();
  const refresh = (clear = false) =>
    document.dispatchEvent(
      new CustomEvent("library:refresh", { detail: { clear } }),
    );
  const open = (record_id, turn_index) => {
    el("library-feature-dialog").close();
    document.dispatchEvent(
      new CustomEvent("library:open", { detail: { record_id, turn_index } }),
    );
  };
  async function api(path, body) {
    const response = await fetch(`/shared-context/api/library${path}`, {
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      ...(body === undefined
        ? {}
        : { method: "POST", body: JSON.stringify(body) }),
    });
    const data = await response.json();
    if (!response.ok)
      throw Error(data.detail || "The library operation failed");
    return data;
  }
  function dialog(title) {
    el("library-feature-title").textContent = title;
    el("library-feature-content").textContent = "Loading…";
    el("library-feature-error").textContent = "";
    if (!el("library-feature-dialog").open)
      el("library-feature-dialog").showModal();
  }
  const failure = (error) => {
    el("library-feature-error").textContent = error.message;
  };
  el("library-feature-close").addEventListener("click", () =>
    el("library-feature-dialog").close(),
  );

  async function showTrash() {
    dialog("Trash");
    try {
      const { entries } = await api("/trash");
      el("library-feature-content").innerHTML =
        "<p>Recover your deleted chats, notes, and folders. Restored chats and standalone notes are private. Folder deletion does not delete source items.</p>" +
        (entries
          .map(
            (item, index) =>
              `<article class="feature-row"><strong>${esc(item.title)}</strong><span>${esc(item.type)} · ${esc(date(item.deleted_at))}</span><button class="quiet-button" data-restore-trash="${index}">Restore</button></article>`,
          )
          .join("") || "<p>Trash is empty.</p>");
      for (const button of el("library-feature-content").querySelectorAll(
        "[data-restore-trash]",
      ))
        button.addEventListener("click", async () => {
          button.disabled = true;
          try {
            await api("/trash", {
              ...entries[Number(button.dataset.restoreTrash)],
              action: "restore",
            });
            refresh();
            await showTrash();
          } catch (error) {
            failure(error);
            button.disabled = false;
          }
        });
    } catch (error) {
      failure(error);
      el("library-feature-content").textContent = "Could not load trash.";
    }
  }
  el("library-trash").addEventListener("click", showTrash);
  async function trashItem(type, id) {
    if (
      !window.confirm(
        type === "folder"
          ? "Move this folder and its subfolders to trash? Chats and notes remain available under All items."
          : "Move this item to trash? You can restore it later.",
      )
    )
      return;
    try {
      await api("/trash", { type, id, action: "trash" });
      refresh(true);
    } catch (error) {
      dialog("Could not move to trash");
      el("library-feature-content").textContent = error.message;
    }
  }

  async function showBookmarks() {
    dialog("My bookmarks");
    try {
      const data = await api("");
      const bookmarks = data.bookmarks || [];
      el("library-feature-content").innerHTML =
        "<p>Bookmarks are personal. Bookmark any exchange inside an accessible saved chat.</p>" +
        (bookmarks
          .map(
            (item, index) =>
              `<article class="feature-row"><button class="quiet-button" data-open-bookmark="${index}">${esc(item.label)}</button><small>${esc(date(item.ts))}</small></article>`,
          )
          .join("") || "<p>No bookmarks yet.</p>");
      for (const button of el("library-feature-content").querySelectorAll(
        "[data-open-bookmark]",
      ))
        button.addEventListener("click", () => {
          const bookmark = bookmarks[Number(button.dataset.openBookmark)];
          open(bookmark.record_id, bookmark.turn_index);
        });
    } catch (error) {
      failure(error);
      el("library-feature-content").textContent = "Could not load bookmarks.";
    }
  }
  el("library-bookmarks").addEventListener("click", showBookmarks);

  async function showHistory(recordId, noteId = "") {
    dialog("Version history");
    try {
      const { versions } = await api(
        `/${encodeURIComponent(recordId)}/history?note_id=${encodeURIComponent(noteId)}`,
      );
      el("library-feature-content").innerHTML =
        "<p>Only the author can view and restore these revisions. Restoring content creates another version; sharing and folder access remain unchanged. Existing items begin recording revisions when first edited after this update.</p>" +
        (versions
          .map(
            (version, index) =>
              `<details class="feature-version" ${index === 0 ? "open" : ""}><summary>${index === 0 ? "Latest" : `Earlier version ${versions.length - index}`} · ${esc(version.author)} · ${esc(date(version.ts))}</summary>${Object.entries(
                version.fields,
              )
                .map(
                  ([key, value]) =>
                    `<strong>${esc({ title: "Title", project: "Project", category: "Category", tags: "Tags", content: "Note content", summary: "Overview", summary_method: "Overview source" }[key] || key)}</strong><pre>${esc(Array.isArray(value) ? value.join(", ") : value)}</pre>`,
                )
                .join(
                  "",
                )}<button class="quiet-button" data-restore-version="${esc(version.id)}">Restore this version</button></details>`,
          )
          .join("") || "<p>No versions recorded yet.</p>");
      for (const button of el("library-feature-content").querySelectorAll(
        "[data-restore-version]",
      ))
        button.addEventListener("click", async () => {
          if (
            !window.confirm(
              "Restore this content? Your current content remains in version history.",
            )
          )
            return;
          button.disabled = true;
          try {
            await api(`/${encodeURIComponent(recordId)}/history`, {
              revision_id: button.dataset.restoreVersion,
              note_id: noteId,
            });
            refresh();
            await showHistory(recordId, noteId);
          } catch (error) {
            failure(error);
            button.disabled = false;
          }
        });
    } catch (error) {
      failure(error);
      el("library-feature-content").textContent =
        "History is unavailable or you no longer have access.";
    }
  }

  async function renderOverview(force = false) {
    const request = ++overviewRequest,
      folderId = state.selectedCollection;
    const panel = el("folder-overview");
    panel.hidden = !folderId;
    if (!folderId) {
      panel.textContent = "";
      return;
    }
    if (!force && panel.contains(document.activeElement)) return;
    try {
      const { overview } = await api(
        `/collections/${encodeURIComponent(folderId)}/overview`,
      );
      if (request !== overviewRequest || folderId !== state.selectedCollection)
        return;
      if (!overview) {
        panel.textContent = "";
        return;
      }
      const editorial =
        overviewDrafts.get(folderId) || overview.editorial || {};
      const sources = (items, pin) =>
        items
          .map(
            (item) =>
              `<div class="feature-row"><button class="quiet-button" data-overview-open="${esc(item.id)}">${esc(item.title)}</button><small>${esc(item.author)} · ${esc(date(item.updated_at))}</small><button class="quiet-button" data-overview-pin="${esc(item.id)}">${pin || overview.pinned.some((source) => source.id === item.id) ? "Unpin" : "Pin"}</button></div>`,
          )
          .join("");
      panel.innerHTML = `<h2>Folder overview · ${esc(overview.name)}</h2><p>Includes accessible items in this folder and its subfolders, counted once.</p><div class="overview-stats"><strong>${overview.chat_count} chats</strong><strong>${overview.note_count} notes</strong><span>Contributors: ${esc(overview.contributors.join(", ") || "None yet")}</span></div><h3>Pinned sources</h3>${sources(overview.pinned, true) || "<p>No pinned sources yet.</p>"}<h3>Recent activity</h3>${sources(overview.recent, false) || "<p>No items yet.</p>"}<details><summary>Project notes, decisions, and open questions</summary><p>Maintained by people; link supporting chats using the pinned sources above. These notes follow the folder’s sharing setting.</p><form id="overview-edit-form">${["description", "decisions", "questions"].map((field) => `<label>${field === "questions" ? "Open questions" : field === "decisions" ? "Important decisions" : "Project description"}<textarea name="${field}" rows="3" maxlength="8000">${esc(editorial[field] || "")}</textarea></label>`).join("")}<button class="quiet-button">Save overview</button><span id="overview-status" role="status"></span></form>${editorial.author ? `<small>Last updated by ${esc(editorial.author)} · ${esc(date(editorial.ts))}</small>` : ""}</details>`;
      for (const button of panel.querySelectorAll("[data-overview-open]"))
        button.addEventListener("click", () =>
          open(button.dataset.overviewOpen),
        );
      for (const button of panel.querySelectorAll("[data-overview-pin]"))
        button.addEventListener("click", async () => {
          try {
            await api(`/collections/${folderId}/overview`, {
              action: "pin",
              record_id: button.dataset.overviewPin,
            });
            await renderOverview(true);
          } catch (error) {
            el("overview-status").textContent = error.message;
          }
        });
      el("overview-edit-form").addEventListener("submit", async (event) => {
        event.preventDefault();
        const button = event.target.querySelector("button");
        button.disabled = true;
        try {
          await api(
            `/collections/${folderId}/overview`,
            Object.fromEntries(new FormData(event.target)),
          );
          overviewDrafts.delete(folderId);
          el("overview-status").textContent = "Overview saved.";
        } catch (error) {
          el("overview-status").textContent = error.message;
        } finally {
          button.disabled = false;
        }
      });
      el("overview-edit-form").addEventListener("input", (event) => {
        overviewDrafts.set(
          folderId,
          Object.fromEntries(new FormData(event.currentTarget)),
        );
      });
    } catch (error) {
      if (request === overviewRequest) panel.textContent = error.message;
    }
  }
  document.addEventListener("library:state", (event) => {
    state = event.detail;
    renderOverview();
    el("folder-trash")?.remove();
    const folder = state.collections.find(
      (item) => item.id === state.selectedCollection,
    );
    if (folder?.can_trash) {
      const button = document.createElement("button");
      button.id = "folder-trash";
      button.className = "quiet-button";
      button.textContent = "Move folder to trash";
      button.addEventListener("click", () => trashItem("folder", folder.id));
      el("folder-edit").after(button);
    }
  });
  document.addEventListener("library:record", (event) => {
    const record = event.detail,
      detail = el("library-detail");
    if (record.can_edit) {
      const actions = document.createElement("div");
      actions.className = "library-item-actions";
      actions.innerHTML =
        '<button class="quiet-button" id="item-history">View version history</button><button class="quiet-button" id="item-trash">Move to trash</button>';
      detail.prepend(actions);
      el("item-history").addEventListener("click", () =>
        showHistory(record.id),
      );
      el("item-trash").addEventListener("click", () =>
        trashItem("record", record.id),
      );
    }
    for (const edit of detail.querySelectorAll("[data-edit-note]")) {
      const history = document.createElement("button");
      history.className = "quiet-button";
      history.textContent = "Note history";
      history.addEventListener("click", () =>
        showHistory(record.id, edit.dataset.editNote),
      );
      edit.after(history);
    }
    if (record.kind === "note") return;
    for (const [index, section] of [
      ...detail.querySelectorAll(".library-transcript > section"),
    ].entries()) {
      const bookmarked = (state.bookmarks || []).some(
        (item) => item.record_id === record.id && item.turn_index === index,
      );
      const button = document.createElement("button");
      button.className = "quiet-button";
      button.textContent = bookmarked
        ? "Remove bookmark"
        : "Bookmark this exchange";
      button.setAttribute("aria-pressed", String(bookmarked));
      button.dataset.bookmarkIndex = index;
      button.addEventListener("click", async () => {
        button.disabled = true;
        try {
          await api(`/${encodeURIComponent(record.id)}/bookmarks`, {
            turn_index: index,
          });
          refresh();
        } catch (error) {
          button.textContent = error.message;
          button.disabled = false;
        }
      });
      section.prepend(button);
    }
  });
})();
