const libraryElement = (id) => document.getElementById(id);
const escapeLibrary = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
let libraryRecords = [],
  libraryOrganization = {
    projects: ["Unsorted"],
    categories: [
      "General",
      "Debugging",
      "Architecture",
      "Testing",
      "Deployment",
      "Research",
    ],
  },
  libraryCollections = [],
  selectedCollection = "",
  librarySelection = null,
  libraryImport = false,
  libraryRequest = 0;
function organizationPicker(prefix, field, value = "") {
  const names = [
    ...new Set([
      ...(libraryOrganization[
        field === "project" ? "projects" : "categories"
      ] || []),
      ...libraryRecords.map((record) => record[field]),
      ...(value ? [value] : []),
    ]),
  ].sort((a, b) => a.localeCompare(b));
  const label = field === "project" ? "Project" : "Category";
  return `<label for="${prefix}-${field}">${label}</label><select id="${prefix}-${field}" name="${field}"><option value="">${field === "project" ? "Unsorted" : "Suggest automatically"}</option>${names.map((name) => `<option value="${escapeLibrary(name)}" ${name === value ? "selected" : ""}>${escapeLibrary(name)}</option>`).join("")}<option value="__new__">+ Create new ${field}…</option></select><input id="${prefix}-${field}-new" maxlength="80" aria-label="New ${field} name" placeholder="New ${field} name" hidden disabled />`;
}
function bindOrganizationPicker(prefix, field) {
  libraryElement(`${prefix}-${field}`).addEventListener("change", (event) => {
    const input = libraryElement(`${prefix}-${field}-new`),
      creating = event.target.value === "__new__";
    input.hidden = input.disabled = !creating;
    input.required = creating;
    if (creating) input.focus();
  });
}
function organizationValue(prefix, field) {
  const select = libraryElement(`${prefix}-${field}`);
  const value =
    select.value === "__new__"
      ? libraryElement(`${prefix}-${field}-new`).value.trim()
      : select.value;
  if (select.value === "__new__" && !value)
    throw Error(`Enter a new ${field} name`);
  return value;
}
function applyNoteColors(enabled) {
  libraryElement("conversation-library").classList.toggle(
    "note-colors",
    enabled,
  );
  libraryElement("note-colors-toggle").checked = enabled;
}
try {
  applyNoteColors(localStorage.getItem("memora-note-colors") !== "off");
} catch {
  applyNoteColors(true);
}
libraryElement("note-colors-toggle").addEventListener("change", (event) => {
  applyNoteColors(event.target.checked);
  try {
    localStorage.setItem(
      "memora-note-colors",
      event.target.checked ? "on" : "off",
    );
  } catch {
    /* Preference remains usable without browser storage. */
  }
});
async function libraryApi(path = "", body) {
  const response = await fetch(`/shared-context/api/library${path}`, {
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    ...(body === undefined
      ? {}
      : { method: "POST", body: JSON.stringify(body) }),
  });
  const data = await response.json();
  if (!response.ok) throw Error(data.detail || "Could not load the library");
  return data;
}
function libraryStatus(message) {
  libraryElement("library-status").textContent = message;
}
function libraryFilters() {
  for (const field of ["project", "category"]) {
    const select = libraryElement(`library-${field}`),
      previous = select.value;
    select.innerHTML =
      `<option value="">All ${field === "category" ? "categories" : "projects"}</option>` +
      [...new Set(libraryRecords.map((record) => record[field]))]
        .sort()
        .map(
          (value) =>
            `<option value="${escapeLibrary(value)}">${escapeLibrary(value)}</option>`,
        )
        .join("");
    if ([...select.options].some((option) => option.value === previous))
      select.value = previous;
  }
  renderCollections();
}
function renderCollections() {
  if (
    !libraryCollections.some(
      (collection) => collection.id === selectedCollection,
    )
  )
    selectedCollection = "";
  libraryElement("library-collections").innerHTML =
    `<button class="collection-card" data-collection="" aria-pressed="${!selectedCollection}"><strong>All conversations</strong><span>Shared chats and your private archives</span></button>` +
    libraryCollections
      .map(
        (collection) =>
          `<button class="collection-card" data-collection="${escapeLibrary(collection.id)}" aria-pressed="${selectedCollection === collection.id}"><strong>${escapeLibrary(collection.name)}</strong><span>${collection.conversation_count} shared chat${collection.conversation_count === 1 ? "" : "s"} · Created by ${escapeLibrary(collection.author)}</span></button>`,
      )
      .join("");
  const active = libraryCollections.find(
    (collection) => collection.id === selectedCollection,
  );
  libraryElement("collection-context").textContent = active
    ? `${active.name} · Each conversation keeps its own author and original transcript. Only explicitly shared chats appear here.`
    : "All accessible conversations, including your private archives.";
}
function renderLibrary() {
  const project = libraryElement("library-project").value,
    category = libraryElement("library-category").value,
    scope = libraryElement("library-scope").value;
  const records = libraryRecords.filter(
    (record) =>
      (!selectedCollection ||
        (record.collection_ids || []).includes(selectedCollection)) &&
      (!project || record.project === project) &&
      (!category || record.category === category) &&
      (!scope ||
        (scope === "mine" ? record.can_edit : record.visibility === scope)),
  );
  if (libraryElement("library-sort").value === "title")
    records.sort((a, b) => a.title.localeCompare(b.title));
  libraryElement("library-records").innerHTML =
    records
      .map(
        (record) =>
          `<button class="library-card ${librarySelection === record.id ? "is-selected" : ""}" data-archive="${escapeLibrary(record.id)}"><span class="library-card-meta">${escapeLibrary(record.project)} · ${escapeLibrary(record.category)}</span><strong>${escapeLibrary(record.title)}</strong><span class="library-preview">${escapeLibrary(record.summary)}</span><span>${escapeLibrary(record.author)} · ${escapeLibrary(record.source)} · ${record.exchange_count} exchange${record.exchange_count === 1 ? "" : "s"}</span><span>${record.visibility === "private" ? "Private · only you" : "Shared with team"} · ${escapeLibrary(new Date(record.updated_at * 1000).toLocaleDateString())}</span>${record.tags.length ? `<span>${record.tags.map((tag) => `#${escapeLibrary(tag)}`).join(" ")}</span>` : ""}</button>`,
      )
      .join("") ||
    (selectedCollection
      ? '<div class="library-empty"><h2>No matching chats in this collection</h2><p>Open All conversations, select a shared chat, and use Add to collection. Clear search or filters to see any chats already added.</p></div>'
      : '<div class="library-empty"><h2>No conversations here yet</h2><p>Save a chat from the workspace or import a transcript. Try clearing filters if you have already saved conversations.</p></div>');
  libraryStatus(
    `${records.length} accessible conversation${records.length === 1 ? "" : "s"}`,
  );
}
async function refreshLibrary() {
  const request = ++libraryRequest;
  libraryStatus("Loading conversations…");
  try {
    const data = await libraryApi(
      `?query=${encodeURIComponent(libraryElement("library-search").value.trim())}`,
    );
    if (request !== libraryRequest) return;
    libraryRecords = data.records;
    libraryCollections = data.collections || [];
    if (data.organization) libraryOrganization = data.organization;
    libraryFilters();
    renderLibrary();
    // Revalidate the selected record on every refresh, including access revocation.
    if (librarySelection) await openLibraryRecord(librarySelection);
  } catch (error) {
    if (request !== libraryRequest) return;
    libraryRecords = [];
    libraryCollections = [];
    libraryOrganization = { projects: ["Unsorted"], categories: ["General"] };
    selectedCollection = "";
    renderCollections();
    librarySelection = null;
    libraryElement("library-records").textContent = "";
    libraryElement("library-detail").textContent =
      "Join the workspace to use the library.";
    libraryStatus(error.message);
  }
}
async function openLibraryRecord(id) {
  librarySelection = id;
  libraryElement("library-detail").textContent = "Loading conversation…";
  try {
    const { record } = await libraryApi(`/${encodeURIComponent(id)}`);
    if (librarySelection !== id) return;
    const editable = record.can_edit;
    libraryElement("library-detail").innerHTML =
      `<span class="eyebrow">${escapeLibrary(record.source)} · ${record.visibility === "private" ? "PRIVATE" : "SHARED WITH TEAM"}</span><h2>${escapeLibrary(record.title)}</h2><p>${escapeLibrary(record.author)} · Saved ${escapeLibrary(new Date(record.created_at * 1000).toLocaleString())}</p><h3>Conversation overview</h3><p class="library-summary">${escapeLibrary(record.summary)}</p><small>${escapeLibrary(record.summary_method)}. Read the transcript for answers, caveats, and decisions.</small>${editable ? `<form id="library-edit"><label>Title<input name="title" value="${escapeLibrary(record.title)}" maxlength="120" required /></label><label>Project<input name="project" value="${escapeLibrary(record.project)}" maxlength="80" required /></label><label>Category<input name="category" value="${escapeLibrary(record.category)}" maxlength="80" required /></label><label>Tags<input name="tags" value="${escapeLibrary(record.tags.join(", "))}" /></label><button class="quiet-button">Save organization</button></form><button id="library-share" class="quiet-button">${record.visibility === "private" ? "Share overview and transcript with team" : "Make private"}</button>` : ""}<details class="library-transcript" open><summary>Full transcript · ${record.turns.length} exchange${record.turns.length === 1 ? "" : "s"}</summary>${record.turns.map((turn, index) => `<section><h4>Exchange ${index + 1}</h4><strong>${record.source === "Memora" ? "Developer" : "Imported transcript"}</strong><pre>${escapeLibrary(turn.prompt)}</pre>${turn.response ? `<strong>Assistant</strong><pre>${escapeLibrary(turn.response)}</pre>` : ""}</section>`).join("")}</details>`;
    const heading = libraryElement("library-detail").querySelector("h3");
    const generated = String(record.summary_method).startsWith("AI-generated");
    heading.textContent = generated ? "AI summary" : "Transcript excerpts";
    const overview = document.createElement("section");
    overview.className = generated
      ? "note-block note-ai"
      : "note-block note-excerpts";
    heading.before(overview);
    overview.append(
      heading,
      libraryElement("library-detail").querySelector(".library-summary"),
      libraryElement("library-detail").querySelector("small"),
    );
    if (editable) {
      for (const field of ["project", "category"]) {
        const input = libraryElement("library-edit").querySelector(
          `[name="${field}"]`,
        );
        input.closest("label").outerHTML =
          `<div class="organization-picker">${organizationPicker("edit", field, record[field])}</div>`;
        bindOrganizationPicker("edit", field);
      }
    }
    renderCollectionMembership(record);
    renderUserNotes(record);
    renderLibrary();
    if (editable) {
      libraryElement("library-edit").addEventListener(
        "submit",
        async (event) => {
          event.preventDefault();
          try {
            const values = Object.fromEntries(new FormData(event.target));
            values.project = organizationValue("edit", "project") || "Unsorted";
            values.category =
              organizationValue("edit", "category") || record.category;
            values.tags = values.tags
              .split(",")
              .map((tag) => tag.trim())
              .filter(Boolean);
            await libraryApi(`/${id}`, values);
            await refreshLibrary();
          } catch (error) {
            libraryStatus(error.message);
          }
        },
      );
      libraryElement("library-share").addEventListener("click", async () => {
        if (
          record.visibility === "private" &&
          !window.confirm(
            "Share this entire saved conversation, including its overview, user notes, and raw transcript, with everyone in this demo workspace?",
          )
        )
          return;
        try {
          await libraryApi(`/${id}`, {
            visibility: record.visibility === "private" ? "team" : "private",
          });
          await refreshLibrary();
        } catch (error) {
          libraryStatus(error.message);
        }
      });
    }
  } catch (error) {
    if (librarySelection !== id) return;
    librarySelection = null;
    libraryElement("library-detail").textContent =
      "This conversation is no longer accessible.";
    libraryStatus(error.message);
  }
}
function renderUserNotes(record) {
  const notes = record.notes || [];
  const markup = `<section class="user-notes"><h3>User notes</h3><p>Written by people. Notes follow this conversation’s sharing setting${record.visibility === "team" ? " and are visible to the team" : " and stay private"}.</p><div>${notes.map((note) => `<article class="note-block note-user"><strong>User note · ${escapeLibrary(note.author)}</strong><small>${escapeLibrary(new Date(note.updated_at * 1000).toLocaleString())}</small><p class="user-note-content">${escapeLibrary(note.content)}</p>${note.can_edit ? `<button type="button" class="quiet-button" data-edit-note="${escapeLibrary(note.id)}">Edit note</button><button type="button" class="quiet-button" data-delete-note="${escapeLibrary(note.id)}">Delete note</button><form data-note-edit-form="${escapeLibrary(note.id)}" hidden><label>Edit your note<textarea name="content" rows="4" maxlength="8000" required>${escapeLibrary(note.content)}</textarea></label><button class="quiet-button">Save note</button><button type="button" class="quiet-button" data-cancel-note="${escapeLibrary(note.id)}">Cancel</button></form>` : ""}</article>`).join("") || "<p>No user notes yet. Add your own observations, corrections, or next steps below.</p>"}</div><form id="note-add-form"><label for="user-note-content">Your note</label><textarea id="user-note-content" rows="4" maxlength="8000" required placeholder="What would you like teammates or your future self to know?"></textarea><button class="quiet-button">Add note</button><p id="note-error" role="alert"></p></form></section>`;
  libraryElement("library-detail")
    .querySelector(".note-ai, .note-excerpts")
    .insertAdjacentHTML("afterend", markup);
  const panel = libraryElement("library-detail").querySelector(".user-notes");
  const change = async (body, form) => {
    const submit = form?.querySelector("button");
    if (submit) submit.disabled = true;
    try {
      await libraryApi(`/${encodeURIComponent(record.id)}/notes`, body);
      await refreshLibrary();
    } catch (error) {
      libraryElement("note-error").textContent = error.message;
    } finally {
      if (submit) submit.disabled = false;
    }
  };
  libraryElement("note-add-form").addEventListener("submit", (event) => {
    event.preventDefault();
    change(
      {
        action: "add",
        content: libraryElement("user-note-content").value.trim(),
      },
      event.target,
    );
  });
  for (const button of panel.querySelectorAll("[data-edit-note]"))
    button.addEventListener("click", () => {
      panel.querySelector(
        `[data-note-edit-form="${button.dataset.editNote}"]`,
      ).hidden = false;
    });
  for (const button of panel.querySelectorAll("[data-cancel-note]"))
    button.addEventListener("click", () => {
      const form = panel.querySelector(
        `[data-note-edit-form="${button.dataset.cancelNote}"]`,
      );
      form.reset();
      form.hidden = true;
    });
  for (const form of panel.querySelectorAll("[data-note-edit-form]"))
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      change(
        {
          action: "edit",
          note_id: form.dataset.noteEditForm,
          content: form.querySelector("textarea").value.trim(),
        },
        form,
      );
    });
  for (const button of panel.querySelectorAll("[data-delete-note]"))
    button.addEventListener("click", () => {
      if (window.confirm("Delete your note?"))
        change({ action: "delete", note_id: button.dataset.deleteNote });
    });
}
function renderCollectionMembership(record) {
  const ids = record.collection_ids || [];
  const memberships = libraryCollections.filter((collection) =>
    ids.includes(collection.id),
  );
  const available = libraryCollections.filter(
    (collection) => !ids.includes(collection.id),
  );
  const markup =
    record.visibility === "team"
      ? `<section class="collection-membership"><h3>Shared collections</h3><p>Add this shared chat to a teammate’s collection or one you created.</p><div class="collection-memberships">${memberships.map((collection) => `<span>${escapeLibrary(collection.name)} <button class="quiet-button" data-remove-collection="${escapeLibrary(collection.id)}" aria-label="Remove from ${escapeLibrary(collection.name)}">Remove</button></span>`).join("") || "Not in a collection yet."}</div>${available.length ? `<form id="collection-add-form"><label for="collection-destination">Add to collection</label><select id="collection-destination">${available.map((collection) => `<option value="${escapeLibrary(collection.id)}">${escapeLibrary(collection.name)}</option>`).join("")}</select><button class="quiet-button">Add chat</button></form>` : `<p>${libraryCollections.length ? "This chat is in every available collection." : "Use New collection above to create a shared folder."}</p>`}</section>`
      : `<section class="collection-membership"><h3>Shared collections</h3><p>This chat is private. Share its overview and transcript with the team before adding it to a shared collection.</p></section>`;
  libraryElement("library-detail")
    .querySelector(".library-transcript")
    .insertAdjacentHTML("beforebegin", markup);
  const change = async (collectionId, action) => {
    try {
      await libraryApi(`/collections/${encodeURIComponent(collectionId)}`, {
        record_id: record.id,
        action,
      });
      await refreshLibrary();
    } catch (error) {
      libraryStatus(error.message);
    }
  };
  libraryElement("collection-add-form")?.addEventListener("submit", (event) => {
    event.preventDefault();
    change(libraryElement("collection-destination").value, "add");
  });
  for (const button of libraryElement("library-detail").querySelectorAll(
    "[data-remove-collection]",
  ))
    button.addEventListener("click", () =>
      change(button.dataset.removeCollection, "remove"),
    );
}
function showLibrary(show) {
  libraryElement("conversation-library").hidden = !show;
  document.querySelector("main.workspace").hidden = show;
  libraryElement("view-workspace").setAttribute("aria-pressed", String(!show));
  libraryElement("view-library").setAttribute("aria-pressed", String(show));
  if (show) refreshLibrary();
  else window.dispatchEvent(new Event("resize"));
}
libraryElement("view-library").addEventListener("click", () =>
  showLibrary(true),
);
libraryElement("view-workspace").addEventListener("click", () =>
  showLibrary(false),
);
libraryElement("new-collection").addEventListener("click", () => {
  libraryElement("collection-create-form").hidden = false;
  libraryElement("collection-create-error").textContent = "";
  libraryElement("collection-name").focus();
});
libraryElement("collection-create-cancel").addEventListener("click", () => {
  libraryElement("collection-create-form").hidden = true;
});
libraryElement("collection-create-form").addEventListener(
  "submit",
  async (event) => {
    event.preventDefault();
    libraryElement("collection-create-submit").disabled = true;
    try {
      const data = await libraryApi("/collections", {
        name: libraryElement("collection-name").value.trim(),
      });
      selectedCollection = data.collection_id;
      libraryElement("collection-create-form").reset();
      libraryElement("collection-create-form").hidden = true;
      librarySelection = null;
      libraryElement("library-detail").textContent =
        "Select a shared conversation to read it. To contribute, open All conversations, choose a shared chat, and use Add to collection.";
      await refreshLibrary();
    } catch (error) {
      libraryElement("collection-create-error").textContent = error.message;
    } finally {
      libraryElement("collection-create-submit").disabled = false;
    }
  },
);
libraryElement("library-collections").addEventListener("click", (event) => {
  const button = event.target.closest("[data-collection]");
  if (!button) return;
  selectedCollection = button.dataset.collection;
  librarySelection = null;
  libraryElement("library-detail").textContent =
    "Select a conversation to read its overview and transcript.";
  renderCollections();
  renderLibrary();
});
async function openArchiveDialog(importing) {
  libraryImport = importing;
  libraryElement("archive-form").reset();
  libraryElement("archive-title").textContent = importing
    ? "Import conversation"
    : "Save current chat";
  libraryElement("archive-import-fields").hidden = !importing;
  libraryElement("archive-transcript").required = importing;
  libraryElement("archive-error").textContent = "";
  libraryElement("archive-organization").innerHTML =
    '<p role="status">Loading projects and categories…</p>';
  libraryElement("archive-submit").disabled = true;
  libraryElement("archive-dialog").showModal();
  try {
    const data = await libraryApi();
    if (data.organization) libraryOrganization = data.organization;
    libraryRecords = data.records || [];
    libraryElement("archive-organization").innerHTML =
      organizationPicker("archive", "project") +
      organizationPicker("archive", "category");
    for (const field of ["project", "category"])
      bindOrganizationPicker("archive", field);
    libraryElement("archive-submit").disabled = false;
  } catch (error) {
    libraryElement("archive-error").textContent = error.message;
  }
}
libraryElement("archive-chat").addEventListener("click", () =>
  openArchiveDialog(false),
);
libraryElement("import-chat").addEventListener("click", () =>
  openArchiveDialog(true),
);
libraryElement("archive-cancel").addEventListener("click", () =>
  libraryElement("archive-dialog").close(),
);
libraryElement("archive-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  libraryElement("archive-submit").disabled = true;
  libraryElement("archive-submit").textContent = "Summarizing and saving…";
  try {
    const stateResponse = await fetch("/shared-context/api/state", {
      credentials: "same-origin",
    });
    const current = await stateResponse.json();
    const body = {
      participant: current.state.viewer_id,
      title: libraryElement("archive-name").value,
      project: organizationValue("archive", "project"),
      category: organizationValue("archive", "category"),
      tags: libraryElement("archive-tags")
        .value.split(",")
        .map((tag) => tag.trim())
        .filter(Boolean),
    };
    if (libraryImport) {
      body.transcript = libraryElement("archive-transcript").value.trim();
      body.source = libraryElement("archive-source").value.trim() || "Imported";
      if (!body.transcript) throw Error("Paste a transcript to import");
    }
    const { record } = await libraryApi("", body);
    libraryElement("archive-dialog").close();
    selectedCollection = "";
    librarySelection = record.id;
    showLibrary(true);
  } catch (error) {
    libraryElement("archive-error").textContent = error.message;
  } finally {
    libraryElement("archive-submit").disabled = false;
    libraryElement("archive-submit").textContent = "Save privately";
  }
});
libraryElement("library-records").addEventListener("click", (event) => {
  const card = event.target.closest("[data-archive]");
  if (card) openLibraryRecord(card.dataset.archive);
});
for (const field of ["project", "category", "scope", "sort"])
  libraryElement(`library-${field}`).addEventListener("change", renderLibrary);
let librarySearchTimer;
libraryElement("library-search").addEventListener("input", () => {
  clearTimeout(librarySearchTimer);
  librarySearchTimer = setTimeout(refreshLibrary, 250);
});
const libraryPoll = setInterval(() => {
  if (
    !document.hidden &&
    !libraryElement("conversation-library").hidden &&
    libraryElement("collection-create-form").hidden &&
    !libraryElement("collection-add-form")?.contains(document.activeElement) &&
    !libraryElement("library-edit")?.contains(document.activeElement) &&
    !libraryElement("library-detail")
      .querySelector(".user-notes")
      ?.contains(document.activeElement) &&
    !libraryElement("user-note-content")?.value.trim() &&
    ![
      ...libraryElement("library-detail").querySelectorAll(
        "[data-note-edit-form]",
      ),
    ].some((form) => !form.hidden)
  )
    refreshLibrary();
}, 5000);
window.addEventListener("pagehide", () => {
  clearInterval(libraryPoll);
  clearTimeout(librarySearchTimer);
});
