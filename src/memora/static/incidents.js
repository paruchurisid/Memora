(() => {
  "use strict";
  const $ = (selector) => document.querySelector(selector);
  const statuses = {
    investigating: "Investigating",
    identified: "Identified",
    monitoring: "Monitoring",
    resolved: "Resolved",
  };
  const kinds = {
    created: "Incident opened",
    update: "Update",
    hypothesis: "Hypothesis",
    evidence: "Evidence",
    action: "Action",
    summary: "Summary",
    status: "Status change",
    metadata: "Details changed",
    resolution: "Resolution",
    review: "Review",
  };
  const outcomes = {
    not_tested: "Not tested",
    worked: "Worked",
    failed: "Failed",
    temporary: "Helped temporarily",
  };
  let state = { incidents: [], actor: null };
  let selectedId = null;
  const requestedIncidentId = new URLSearchParams(window.location.search).get(
    "incident",
  );
  let initialSelectionPending = true;
  let filter = "active";
  let loaded = false;
  let loading = false;
  let pendingLoad;
  let busy = false;
  let streaming = null;
  let mutationEpoch = 0;
  let pollTimer;
  let renderedId = null;
  let detailSignature = "";
  let listSignature = "";
  let manageDirty = false;
  let resolveDirty = false;
  let manageVersion;
  let resolveVersion;
  const drafts = new Map();
  const reviews = new Map();
  const chatAttempts = new Map();
  const chatRequests = new Map();
  const attemptDrafts = new Map();
  const chatErrors = new Map();
  let chatSignature = "";
  let relatedSignature = "";
  let attemptSignature = "";
  const syncFailure =
    "Could not refresh incidents. Your drafts are kept; check your connection or use Refresh.";
  const selected = () =>
    state.incidents.find((incident) => incident.id === selectedId);
  const canWrite = () => !!state.actor?.can_write;
  const canManage = () => canWrite() && state.actor.kind !== "agent";
  const actionLocked = () => busy || !!streaming;

  function element(tag, className, text) {
    const result = document.createElement(tag);
    if (className) result.className = className;
    if (text !== undefined) result.textContent = String(text ?? "");
    return result;
  }
  function badge(text, className = "") {
    return element("span", `badge ${className}`, text);
  }
  function showStatus(message = "", error = false) {
    $("#workspace-status").textContent = message;
    $("#workspace-status").classList.toggle("is-error", error);
  }
  function showDialog(dialog) {
    if (!dialog.open) dialog.showModal();
  }
  function safeURL(value) {
    if (!value) return null;
    if (/[\s\u0000-\u001f\u007f\\]/.test(value)) return null;
    try {
      const url = new URL(value);
      return ["http:", "https:"].includes(url.protocol) &&
        !url.username &&
        !url.password
        ? url
        : null;
    } catch {
      return null;
    }
  }
  function dateText(value) {
    const date = new Date(value);
    return Number.isNaN(date.getTime())
      ? "Time unavailable"
      : date.toLocaleString([], {
          month: "short",
          day: "numeric",
          hour: "numeric",
          minute: "2-digit",
        });
  }
  function authorText(author) {
    if (typeof author === "string") return author;
    return author?.name || "Team member";
  }
  function updateAnchor(id) {
    return `update-${encodeURIComponent(String(id))}`;
  }
  function sourceLinks(update, incident) {
    const container = element("div", "entry-sources");
    const source = safeURL(update.source_url);
    if (source) {
      const link = element("a", "source-link", `Evidence · ${source.hostname}`);
      link.href = source.href;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      container.append(link);
    }
    for (const id of update.source_update_ids || []) {
      const entry = incident.updates.find((candidate) => candidate.id === id);
      if (!entry) continue;
      const link = element(
        "a",
        "source-link",
        `Source · ${kinds[entry.kind] || "update"} by ${authorText(entry.author)}`,
      );
      link.href = `#${updateAnchor(id)}`;
      container.append(link);
    }
    return container;
  }
  async function request(path, method = "GET", body) {
    const response = await fetch(path, {
      method,
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      ...(body === undefined ? {} : { body: JSON.stringify(body) }),
    });
    let data;
    try {
      data = await response.json();
    } catch {
      data = {};
    }
    if (!response.ok) {
      const detail =
        typeof data.detail === "string"
          ? data.detail
          : Array.isArray(data.detail)
            ? data.detail
                .map(
                  (issue) =>
                    `${String(issue.loc?.at(-1) || "Request").replaceAll("_", " ")}: ${issue.msg || "Invalid value"}`,
                )
                .join(". ")
            : "Could not save this change. Check your connection and try again.";
      const error = new Error(detail);
      error.status = response.status;
      throw error;
    }
    return data;
  }

  function captureDraft() {
    if (!renderedId) return;
    drafts.set(renderedId, {
      kind: $("#update-kind").value,
      content: $("#update-content").value,
      source: $("#update-source").value,
      sources: [...$("#update-sources").selectedOptions].map(
        (option) => option.value,
      ),
      owner: $("#incident-owner").value,
      severity: $("#incident-severity").value,
      status: $("#incident-status").value,
      rootCause: $("#root-cause").value,
      resolution: $("#resolution").value,
      confirmed: $("#confirm-resolution").checked,
      resolveOpen: $("#resolve-details").open,
      chatPrompt: $("#chat-prompt").value,
      attemptAction: $("#attempt-action").value,
      attemptOutcome: $("#attempt-outcome").value,
      attemptResult: $("#attempt-result").value,
      manageDirty,
      resolveDirty,
      manageVersion,
      resolveVersion,
    });
    captureReviews();
    captureAttemptDrafts();
  }
  function captureReviews() {
    for (const form of document.querySelectorAll(".review-form")) {
      reviews.set(`${renderedId}:${form.dataset.updateId}`, {
        rationale: form.querySelector("textarea").value,
        version: Number(form.dataset.version),
      });
    }
  }
  function restoreDraft(incident) {
    const draft = drafts.get(incident.id);
    $("#update-kind").value = draft?.kind || "update";
    $("#update-content").value = draft?.content || "";
    $("#update-source").value = draft?.source || "";
    $("#chat-prompt").value = draft?.chatPrompt || "";
    $("#attempt-action").value = draft?.attemptAction || "";
    $("#attempt-outcome").value = draft?.attemptOutcome || "not_tested";
    $("#attempt-result").value = draft?.attemptResult || "";
    manageDirty = !!draft?.manageDirty;
    resolveDirty = !!draft?.resolveDirty;
    manageVersion = draft?.manageVersion ?? incident.version;
    resolveVersion = draft?.resolveVersion ?? incident.version;
    $("#incident-owner").value = draft?.owner ?? incident.owner ?? "";
    $("#incident-severity").value = draft?.severity || incident.severity;
    $("#incident-status").value =
      draft?.status ||
      (incident.status === "resolved" ? "monitoring" : incident.status);
    $("#root-cause").value = draft?.rootCause ?? incident.root_cause ?? "";
    $("#resolution").value = draft?.resolution ?? incident.resolution ?? "";
    $("#confirm-resolution").checked = !!draft?.confirmed;
    $("#resolve-details").open = !!draft?.resolveOpen;
  }
  function captureAttemptDrafts() {
    for (const form of document.querySelectorAll(".attempt-outcome-form")) {
      const key = `${renderedId}:${form.dataset.attemptId}`;
      if (form.dataset.dirty !== "true") {
        attemptDrafts.delete(key);
        continue;
      }
      attemptDrafts.set(key, {
        outcome: form.querySelector("select").value,
        result: form.querySelector("textarea").value,
        version: Number(form.dataset.version),
      });
    }
  }
  function attemptMode() {
    const tested = $("#attempt-outcome").value !== "not_tested";
    $("#attempt-result").required = tested;
    $("#attempt-result-requirement").textContent = tested
      ? "required for tested outcomes"
      : "optional";
  }
  function renderAttempts(incident) {
    const attempts = incident.attempts || [];
    const signature = JSON.stringify([
      incident.id,
      incident.version,
      attempts,
      canManage(),
    ]);
    if (signature === attemptSignature) return;
    captureAttemptDrafts();
    attemptSignature = signature;
    const focused = document.activeElement;
    const activeId = focused?.closest(".attempt-outcome-form")?.dataset
      .attemptId;
    const field = focused?.tagName?.toLowerCase();
    const selectionStart = focused?.selectionStart;
    const selectionEnd = focused?.selectionEnd;
    const list = $("#attempt-list");
    list.replaceChildren();
    $("#attempt-count").textContent = attempts.length;
    if (!attempts.length)
      list.append(
        element(
          "p",
          "empty-state",
          "No attempts recorded yet. Save a proposed action or record something the team has already tried.",
        ),
      );
    for (const attempt of [...attempts].reverse()) {
      const card = element("article", "attempt-card");
      const meta = element("div", "attempt-meta");
      meta.append(
        badge(
          outcomes[attempt.outcome] || "Not tested",
          `attempt-${attempt.outcome}`,
        ),
        element(
          "span",
          "muted",
          `Added by ${authorText(attempt.author)} · ${dateText(attempt.created_at)}`,
        ),
      );
      card.append(meta, element("p", "attempt-action", attempt.action));
      if (attempt.result)
        card.append(element("p", "attempt-result", attempt.result));
      const latest = [...(attempt.source_update_ids || [])]
        .reverse()
        .map((id) => incident.updates.find((update) => update.id === id))
        .find(Boolean);
      if (latest && latest.id !== attempt.source_update_ids?.[0])
        card.append(
          element(
            "p",
            "muted",
            `Latest outcome recorded by ${authorText(latest.author)} · ${dateText(latest.created_at)}`,
          ),
        );
      card.append(sourceLinks(attempt, incident));
      if (canManage() && incident.status !== "resolved") {
        const key = `${incident.id}:${attempt.id}`;
        const saved = attemptDrafts.get(key);
        const form = element("form", "attempt-outcome-form");
        form.dataset.attemptId = attempt.id;
        form.dataset.version = saved?.version ?? incident.version;
        form.dataset.dirty = saved ? "true" : "false";
        const outcome = element("select");
        outcome.id = `outcome-${encodeURIComponent(String(attempt.id))}`;
        const label = element("label", "", "Record outcome");
        label.htmlFor = outcome.id;
        for (const [value, text] of Object.entries(outcomes)) {
          const option = element("option", "", text);
          option.value = value;
          outcome.append(option);
        }
        outcome.value = saved?.outcome || attempt.outcome;
        const result = element("textarea");
        result.id = `result-${encodeURIComponent(String(attempt.id))}`;
        result.rows = 2;
        result.maxLength = 4000;
        result.placeholder = "What happened, and how did you verify it?";
        result.value = saved?.result ?? attempt.result ?? "";
        result.required = outcome.value !== "not_tested";
        const resultLabel = element("label", "", "Result and verification");
        resultLabel.htmlFor = result.id;
        const save = element("button", "quiet-button", "Save outcome");
        save.type = "submit";
        form.append(label, outcome, resultLabel, result, save);
        form.addEventListener("input", () => {
          form.dataset.dirty = "true";
        });
        form.addEventListener("change", () => {
          form.dataset.dirty = "true";
          result.required = outcome.value !== "not_tested";
        });
        form.addEventListener("submit", recordAttemptOutcome);
        card.append(form);
      }
      list.append(card);
    }
    if (activeId && field) {
      const input = [...list.querySelectorAll(".attempt-outcome-form")]
        .find((form) => form.dataset.attemptId === activeId)
        ?.querySelector(field);
      if (input) {
        input.focus({ preventScroll: true });
        if (typeof selectionStart === "number" && input.setSelectionRange)
          input.setSelectionRange(selectionStart, selectionEnd);
      }
    }
  }
  function fillSources(incident, chosen) {
    const input = $("#update-sources");
    const values =
      chosen || [...input.selectedOptions].map((option) => option.value);
    input.replaceChildren();
    for (const update of incident.updates) {
      const option = element(
        "option",
        "",
        `${kinds[update.kind] || "Update"} · ${authorText(update.author)} · ${update.content.slice(0, 70)}`,
      );
      option.value = update.id;
      option.selected = values.includes(String(update.id));
      input.append(option);
    }
    composerMode();
  }
  function composerMode() {
    const summary = $("#update-kind").value === "summary";
    $("#update-sources").required = summary;
    $("#source-requirement").textContent = summary
      ? "required for summaries"
      : "optional";
    $("#sources-help").textContent = summary
      ? "A summary must cite at least one existing update."
      : "Choose timeline entries that support this update.";
    $("#composer-help").textContent =
      selected()?.status === "resolved"
        ? "This incident is resolved. A person can reopen it to add updates."
        : "Visible to everyone in this incident.";
  }
  function renderList() {
    const active = state.incidents.filter(
      (incident) => incident.status !== "resolved",
    );
    $("#active-count").textContent = `${active.length} active`;
    const query = $("#incident-search").value.trim().toLowerCase();
    const incidents = state.incidents
      .filter((incident) => {
        const matchesFilter =
          filter === "all" ||
          (filter === "resolved"
            ? incident.status === "resolved"
            : incident.status !== "resolved");
        return (
          matchesFilter &&
          [
            incident.title,
            incident.summary,
            incident.affected_service,
            incident.owner,
          ]
            .join(" ")
            .toLowerCase()
            .includes(query)
        );
      })
      .sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at));
    const signature = JSON.stringify([
      incidents.map(({ updates, ...incident }) => incident),
      selectedId,
      loaded,
      filter,
      query,
      actionLocked(),
    ]);
    if (signature === listSignature) return;
    listSignature = signature;
    const focusedId = document.activeElement?.dataset.incidentId;
    const list = $("#incident-list");
    list.replaceChildren();
    if (!incidents.length) {
      list.append(
        element(
          "p",
          "empty-state",
          !loaded
            ? "Loading incidents…"
            : query
              ? "No incidents match your search."
              : filter === "resolved"
                ? "No resolved incidents yet."
                : filter === "active"
                  ? "No active incidents. Start one when your team needs to investigate."
                  : "No incidents yet. Create the first investigation.",
        ),
      );
      return;
    }
    for (const incident of incidents) {
      const button = element("button", "incident-card");
      button.type = "button";
      button.disabled = actionLocked();
      button.dataset.incidentId = incident.id;
      button.setAttribute("aria-pressed", String(incident.id === selectedId));
      const labels = element("div", "card-badges");
      labels.append(
        badge(incident.severity, incident.severity.toLowerCase()),
        badge(statuses[incident.status] || incident.status, incident.status),
      );
      button.append(
        labels,
        element("h3", "", incident.title),
        element(
          "div",
          "card-meta",
          `${incident.affected_service} · ${incident.owner || "Unassigned"}`,
        ),
      );
      button.addEventListener("click", () => selectIncident(incident.id));
      list.append(button);
      if (focusedId === incident.id) button.focus({ preventScroll: true });
    }
  }
  function incidentURL(id, hash = "") {
    return "/incidents?incident=" + encodeURIComponent(String(id)) + hash;
  }
  function ticketLink(id, label, className = "") {
    const link = element("a", className, label);
    link.href = incidentURL(id);
    link.dataset.incidentLink = id;
    return link;
  }
  function selectIncident(
    id,
    { updateHistory = true, reveal = false, hash = "" } = {},
  ) {
    if (
      actionLocked() ||
      !state.incidents.some((incident) => incident.id === id)
    )
      return;
    if (selectedId !== id) captureDraft();
    selectedId = id;
    if (reveal) {
      filter = "all";
      $("#incident-search").value = "";
      for (const button of document.querySelectorAll("[data-filter]"))
        button.setAttribute(
          "aria-pressed",
          String(button.dataset.filter === filter),
        );
    }
    if (
      updateHistory &&
      window.location.pathname +
        window.location.search +
        window.location.hash !==
        incidentURL(id, hash)
    )
      window.history.pushState({}, "", incidentURL(id, hash));
    render();
    if (reveal && !hash)
      $("#detail-title").scrollIntoView?.({ block: "start" });
    if (hash)
      document
        .getElementById(decodeURIComponent(hash.slice(1)))
        ?.scrollIntoView?.({ block: "nearest" });
  }
  function renderTimeline(incident) {
    const timeline = $("#timeline");
    const scrollTop = timeline.scrollTop;
    const nearBottom =
      timeline.scrollHeight - timeline.scrollTop - timeline.clientHeight < 50;
    timeline.replaceChildren();
    $("#update-count").textContent =
      `${incident.updates.length} ${incident.updates.length === 1 ? "entry" : "entries"}`;
    if (!incident.updates.length)
      timeline.append(
        element(
          "li",
          "empty-state",
          "No updates yet. Share the first observation or hypothesis.",
        ),
      );
    for (const update of incident.updates) {
      const item = element(
        "li",
        `timeline-entry ${Object.hasOwn(kinds, update.kind) ? update.kind : "update"}`,
      );
      item.id = updateAnchor(update.id);
      const heading = element("div", "entry-heading");
      const time = element("time", "", dateText(update.created_at));
      time.dateTime = update.created_at || "";
      heading.append(
        element("strong", "", authorText(update.author)),
        badge(kinds[update.kind] || "Update"),
        time,
      );
      if (update.author?.kind === "agent")
        heading.insertBefore(badge("AI agent"), time);
      item.append(
        heading,
        element("p", "entry-content", update.content),
        sourceLinks(update, incident),
      );
      if (update.review)
        item.append(
          element(
            "p",
            "entry-review",
            `${update.review.verdict === "supported" ? "Supported" : "Ruled out"} by ${authorText(update.review.reviewed_by)} · ${update.review.rationale}`,
          ),
        );
      timeline.append(item);
    }
    timeline.scrollTop = nearBottom ? timeline.scrollHeight : scrollTop;
  }
  function renderBrief(incident) {
    $("#brief-summary").textContent = incident.summary;
    const findings = $("#brief-findings");
    findings.replaceChildren();
    for (const [label, value] of [
      ["Confirmed root cause", incident.root_cause],
      ["Resolution", incident.resolution],
    ]) {
      if (!value) continue;
      const finding = element("div", "brief-finding");
      finding.append(
        element("strong", "", label),
        document.createTextNode(value),
      );
      findings.append(finding);
    }
    const recent = $("#brief-recent");
    recent.replaceChildren();
    const entries = incident.updates
      .filter((update) =>
        ["update", "summary", "evidence", "action"].includes(update.kind),
      )
      .slice(-3)
      .reverse();
    if (entries.length)
      recent.append(
        element("div", "brief-recent-heading", "Recent contributions"),
      );
    for (const update of entries) {
      const excerpt = element("div", "brief-excerpt");
      excerpt.append(
        element(
          "p",
          "",
          update.content.length > 180
            ? `${update.content.slice(0, 180)}…`
            : update.content,
        ),
      );
      const link = element(
        "a",
        "source-link",
        `${authorText(update.author)} · View update`,
      );
      link.href = `#${updateAnchor(update.id)}`;
      excerpt.append(link);
      recent.append(excerpt);
    }
  }
  function renderHypotheses(incident) {
    captureReviews();
    const activeReviewId =
      document.activeElement?.closest(".review-form")?.dataset.updateId;
    const selectionStart = activeReviewId
      ? document.activeElement.selectionStart
      : null;
    const selectionEnd = activeReviewId
      ? document.activeElement.selectionEnd
      : null;
    const container = $("#hypotheses");
    const hypotheses = incident.updates.filter(
      (update) => update.kind === "hypothesis",
    );
    container.replaceChildren();
    $("#hypothesis-count").textContent = hypotheses.length;
    if (!hypotheses.length)
      container.append(
        element(
          "p",
          "empty-state",
          "Post a hypothesis to compare possible causes. Attach evidence as the investigation develops.",
        ),
      );
    for (const update of hypotheses) {
      const card = element("article", "hypothesis-card");
      const meta = element("div", "hypothesis-meta");
      meta.append(
        element("span", "", authorText(update.author)),
        badge(
          update.review
            ? update.review.verdict === "supported"
              ? "Supported"
              : "Ruled out"
            : "Unreviewed",
          update.review?.verdict || "",
        ),
      );
      card.append(
        meta,
        element("p", "", update.content),
        sourceLinks(update, incident),
      );
      if (update.review) {
        card.append(
          element(
            "div",
            "hypothesis-review",
            `${update.review.rationale}\nReviewed by ${authorText(update.review.reviewed_by)}`,
          ),
        );
      } else if (canManage() && incident.status !== "resolved") {
        const form = element("form", "review-form");
        form.dataset.updateId = update.id;
        const saved = reviews.get(`${incident.id}:${update.id}`);
        form.dataset.version = saved?.rationale
          ? saved.version
          : incident.version;
        const input = element("textarea");
        input.id = `review-${encodeURIComponent(String(update.id))}`;
        input.rows = 2;
        input.maxLength = 4000;
        input.required = true;
        input.placeholder = "What evidence supports this review?";
        input.value = saved?.rationale || "";
        const label = element("label", "", "Review rationale");
        label.htmlFor = input.id;
        const actions = element("div", "review-actions");
        for (const [verdict, name] of [
          ["supported", "Mark supported"],
          ["ruled_out", "Rule out"],
        ]) {
          const button = element("button", "quiet-button", name);
          button.type = "submit";
          button.dataset.verdict = verdict;
          button.disabled = busy;
          actions.append(button);
        }
        form.append(label, input, actions);
        form.addEventListener("submit", reviewHypothesis);
        card.append(form);
        if (String(update.id) === activeReviewId) {
          input.focus({ preventScroll: true });
          if (typeof selectionStart === "number")
            input.setSelectionRange(selectionStart, selectionEnd);
        }
      }
      container.append(card);
    }
    // Restore focus only after rebuilt cards have been attached to the document.
    if (activeReviewId) {
      const input = [...container.querySelectorAll(".review-form")]
        .find((form) => form.dataset.updateId === activeReviewId)
        ?.querySelector("textarea");
      if (input) {
        input.focus({ preventScroll: true });
        if (typeof selectionStart === "number")
          input.setSelectionRange(selectionStart, selectionEnd);
      }
    }
  }
  function activeRelatedPending(incident) {
    const related = incident?.related;
    if (related?.status !== "pending") return false;
    if (!related.expires_at) return true;
    const deadline = new Date(related.expires_at).getTime();
    return !Number.isFinite(deadline) || deadline > Date.now();
  }
  function renderRelated(incident) {
    const related = incident.related || { status: "not_checked", matches: [] };
    const pending = activeRelatedPending(incident);
    const expired = related.status === "pending" && !pending;
    const matches = Array.isArray(related.matches) ? related.matches : [];
    const sources = matches.map((match) => {
      const source = state.incidents.find(
        (ticket) => ticket.id === match.incident_id,
      );
      return source
        ? [source.id, source.version, source.status, source.updated_at]
        : null;
    });
    const signature = JSON.stringify([
      incident.id,
      incident.version,
      related,
      pending,
      sources,
    ]);
    $("#check-related").textContent = pending
      ? "Checking…"
      : related.status === "not_checked"
        ? "Check related tickets"
        : "Check again";
    const statusLabels = {
      not_checked: "Not checked",
      pending: "Checking…",
      complete: "Checked",
      failed: "Needs review",
    };
    $("#related-status").textContent = expired
      ? "Timed out"
      : statusLabels[related.status] || "Not checked";
    if (signature === relatedSignature) return;
    relatedSignature = signature;
    const notice = $("#related-notice");
    notice.replaceChildren();
    if (pending)
      notice.append(
        element(
          "p",
          "",
          "Looking for related tickets and reviewing their relevance. Results will update automatically.",
        ),
      );
    if (expired)
      notice.append(
        element(
          "p",
          "related-warning",
          "The previous check did not finish before its deadline. Check again to start a new review." +
            (matches.length
              ? " Existing suggestions are from the earlier check; verify them before use."
              : ""),
        ),
      );
    if (related.status === "failed")
      notice.append(
        element(
          "p",
          "related-warning",
          "AI review could not finish" +
            (related.error ? ": " + related.error : ".") +
            (matches.length
              ? " These candidates still need AI review."
              : " Try checking again when the assistant is available."),
        ),
      );
    if (
      related.source_version != null &&
      related.source_version !== incident.version
    )
      notice.append(
        element(
          "p",
          "related-warning",
          "This ticket changed since the check. Check again before relying on these suggestions.",
        ),
      );
    const list = $("#related-list");
    list.replaceChildren();
    if (!matches.length) {
      if (related.status === "complete")
        list.append(
          element(
            "p",
            "related-empty",
            "No similar tickets found in this check.",
          ),
        );
      else if (related.status === "not_checked")
        list.append(
          element(
            "p",
            "related-empty",
            "New tickets are checked automatically. You can also check this ticket now.",
          ),
        );
      return;
    }
    const assessments = {
      reusable_fix: "Potential fix to verify",
      possible_regression: "Possible recurrence",
      related_investigation: "Related investigation",
      uncertain: "Uncertain match",
      unreviewed: "Needs AI review",
    };
    for (const match of matches) {
      if (!match.incident_id || match.incident_id === incident.id) continue;
      const source = state.incidents.find(
        (ticket) => ticket.id === match.incident_id,
      );
      const currentStatus =
        source?.status || match.current_status || match.status;
      const changed =
        !!match.source_changed ||
        !!(
          source &&
          match.source_version != null &&
          source.version !== match.source_version
        ) ||
        currentStatus !== match.status;
      const assessment =
        related.status === "failed"
          ? "unreviewed"
          : match.assessment || "unreviewed";
      const card = element("article", "related-card");
      const labels = element("div", "card-badges");
      labels.append(
        badge(statuses[currentStatus] || "Status unavailable", currentStatus),
        badge(
          assessments[assessment] || "Needs AI review",
          assessment === "possible_regression" || assessment === "unreviewed"
            ? "related-caution"
            : "",
        ),
      );
      card.append(
        labels,
        ticketLink(
          match.incident_id,
          match.title || source?.title || "Related incident",
          "related-ticket-title",
        ),
      );
      card.append(
        element(
          "p",
          "related-service",
          match.affected_service ||
            source?.affected_service ||
            "Service not specified",
        ),
      );
      if (match.reason)
        card.append(element("p", "related-reason", match.reason));
      if (changed)
        card.append(
          element(
            "p",
            "related-warning",
            "Source ticket changed since this review" +
              (currentStatus !== match.status
                ? " (was " +
                  (statuses[match.status] || match.status) +
                  "; now " +
                  (statuses[currentStatus] || currentStatus) +
                  ")"
                : "") +
              ". Recheck its current evidence before reusing earlier findings.",
          ),
        );
      else if (!source)
        card.append(
          element(
            "p",
            "related-warning",
            "Source ticket is unavailable in this workspace. These details are from an earlier snapshot.",
          ),
        );
      if (match.status === "resolved") {
        for (const [label, text] of [
          [
            changed ? "Earlier recorded cause" : "Recorded cause",
            match.root_cause,
          ],
          [
            changed ? "Earlier recorded resolution" : "Recorded resolution",
            match.resolution,
          ],
        ]) {
          if (!text) continue;
          const finding = element("div", "related-finding");
          finding.append(element("strong", "", label), element("p", "", text));
          card.append(finding);
        }
        card.append(
          element(
            "p",
            "related-warning",
            assessment === "possible_regression"
              ? "Possible recurrence or a fix that did not hold. Investigate the differences before trying the earlier resolution."
              : "A past fix is a lead. Verify the cause and current conditions before reusing it.",
          ),
        );
      } else
        card.append(
          element(
            "p",
            "related-open-note",
            "This is an active investigation, not a confirmed fix. Compare evidence and coordinate next steps.",
          ),
        );
      if (assessment === "unreviewed")
        card.append(
          element(
            "p",
            "related-warning",
            "Candidate similarity only; the AI has not verified relevance or a reusable fix.",
          ),
        );
      if (
        Array.isArray(match.recommended_checks) &&
        match.recommended_checks.length
      ) {
        card.append(
          element("strong", "related-checks-label", "Suggested checks"),
        );
        const checks = element("ul", "related-checks");
        for (const check of match.recommended_checks)
          checks.append(element("li", "", check));
        card.append(checks);
      }
      const evidence = element("div", "entry-sources");
      for (const [index, id] of (match.source_update_ids || []).entries()) {
        const link = ticketLink(
          match.incident_id,
          "Source evidence " + (index + 1),
          "source-link",
        );
        link.href = incidentURL(match.incident_id, "#" + updateAnchor(id));
        evidence.append(link);
      }
      if (evidence.childNodes.length) card.append(evidence);
      if (related.status === "complete" && assessment !== "unreviewed") {
        const compare = element(
          "button",
          "quiet-button compare-fix",
          "Compare this fix",
        );
        compare.type = "button";
        compare.dataset.relatedId = match.incident_id;
        compare.addEventListener("click", (event) =>
          askTicketAI(event, "compare_fix", match.incident_id),
        );
        card.append(compare);
      }
      list.append(card);
    }
  }
  function activeChatPending(incident) {
    return (incident.chat || []).find(
      (turn) =>
        turn.status === "pending" &&
        (!turn.expires_at || new Date(turn.expires_at).getTime() > Date.now()),
    );
  }
  function chatAnchor(id) {
    return `chat-${encodeURIComponent(String(id))}`;
  }
  function renderChat(incident) {
    const ownStream = streaming?.incidentId === incident.id ? streaming : null;
    const attempt = chatAttempts.get(incident.id);
    const turns = [...(incident.chat || [])];
    if (ownStream && !turns.some((turn) => turn.id === ownStream.turnId))
      turns.push({
        id: ownStream.turnId || "sending",
        author: state.actor,
        prompt: ownStream.prompt,
        response: "",
        status: "pending",
        purpose: ownStream.purpose,
        related_incident_id: ownStream.relatedId,
        created_at: ownStream.createdAt,
      });
    const signature = JSON.stringify([
      incident.id,
      turns,
      turns.map(
        (turn) =>
          turn.status === "pending" &&
          turn.expires_at &&
          new Date(turn.expires_at).getTime() <= Date.now(),
      ),
      ownStream?.partial,
      ownStream?.phase,
      attempt?.uncertain,
      attempt?.partial,
      chatErrors.get(incident.id),
    ]);
    const activePending = activeChatPending(incident);
    $("#chat-state").textContent = ownStream
      ? ownStream.phase === "connecting"
        ? "Connecting…"
        : "Replying…"
      : activePending
        ? "Teammate reply pending"
        : "Ticket context";
    $("#chat-error").textContent = chatErrors.get(incident.id) || "";
    if (signature === chatSignature) return;
    chatSignature = signature;
    const transcript = $("#ticket-chat");
    const atBottom =
      transcript.scrollHeight - transcript.scrollTop - transcript.clientHeight <
      60;
    const oldScroll = transcript.scrollTop;
    transcript.replaceChildren();
    if (!turns.length)
      transcript.append(
        element(
          "p",
          "empty-chat",
          "Ask the first question. Your teammates can pick up the same conversation using this ticket's context.",
        ),
      );
    for (const turn of turns) {
      const container = element("article", "chat-turn");
      container.id = chatAnchor(turn.id);
      const prompt = element("div", "chat-bubble chat-prompt-bubble");
      const attribution = element("div", "chat-attribution");
      const time = element("time", "", dateText(turn.created_at));
      time.dateTime = turn.created_at || "";
      attribution.append(element("strong", "", authorText(turn.author)), time);
      const purposeLabels = {
        catch_up: "Catch-up",
        next_steps: "Next steps",
        compare_fix: "Fix comparison",
      };
      if (purposeLabels[turn.purpose])
        attribution.append(badge(purposeLabels[turn.purpose]));
      if (turn.author?.kind === "agent") attribution.append(badge("AI agent"));
      const comparisonId =
        turn.related_incident_id || turn.context_related_ids?.[0];
      const comparisonTitle = state.incidents.find(
        (ticket) => ticket.id === comparisonId,
      )?.title;
      const promptLabels = {
        catch_up: "Catch me up on this incident.",
        next_steps: "What should we try next?",
        compare_fix: comparisonTitle
          ? `Compare this incident with ${comparisonTitle}.`
          : "Compare the earlier findings and fix with this incident.",
      };
      prompt.append(
        attribution,
        element("p", "chat-message", promptLabels[turn.purpose] || turn.prompt),
      );
      const reply = element("div", "chat-bubble chat-assistant-bubble");
      const replyHeader = element("div", "chat-attribution");
      replyHeader.append(element("strong", "", "Ticket AI"));
      if (turn.completed_at)
        replyHeader.append(element("time", "", dateText(turn.completed_at)));
      reply.append(replyHeader);
      const local =
        ownStream && (turn.id === ownStream.turnId || turn.id === "sending");
      const interrupted =
        attempt?.uncertain &&
        attempt.turnId === turn.id &&
        turn.status === "pending";
      const text = local
        ? ownStream.partial
        : interrupted
          ? attempt.partial || turn.response
          : turn.response;
      if (text) reply.append(element("p", "chat-message", text));
      if (local)
        reply.append(
          element(
            "p",
            "chat-progress",
            ownStream.phase === "connecting"
              ? "Connecting to the ticket assistant…"
              : "Writing a shared reply…",
          ),
        );
      else if (turn.status === "failed")
        reply.append(
          element(
            "p",
            "chat-failure",
            `Reply failed${turn.error ? `: ${turn.error}` : ". You can ask again."}`,
          ),
        );
      else if (turn.status === "pending")
        reply.append(
          element(
            "p",
            "chat-progress",
            interrupted
              ? "Live connection stopped. The saved reply may still finish; refreshing checks its status."
              : turn.expires_at &&
                  new Date(turn.expires_at).getTime() <= Date.now()
                ? "This reply timed out. You can ask again."
                : "Reply in progress. It will appear here when saved.",
          ),
        );
      const context = element("div", "chat-context-sources");
      for (const id of turn.context_update_ids || []) {
        const update = incident.updates.find((entry) => entry.id === id);
        if (!update) continue;
        const link = element(
          "a",
          "source-link",
          `Context · ${kinds[update.kind] || "Update"}`,
        );
        link.href = `#${updateAnchor(id)}`;
        context.append(link);
      }
      for (const id of turn.context_turn_ids || []) {
        if (!(incident.chat || []).some((entry) => entry.id === id)) continue;
        const link = element(
          "a",
          "source-link",
          "Context · Earlier conversation",
        );
        link.href = `#${chatAnchor(id)}`;
        context.append(link);
      }
      for (const id of turn.context_related_ids || []) {
        const source = state.incidents.find((entry) => entry.id === id);
        if (!source) continue;
        context.append(
          ticketLink(id, "Context · " + source.title, "source-link"),
        );
      }
      if (context.childNodes.length) reply.append(context);
      container.append(prompt, reply);
      transcript.append(container);
    }
    transcript.scrollTop = atBottom ? transcript.scrollHeight : oldScroll;
  }
  function acceptChatIncident(incident) {
    if (!incident) return;
    mutationEpoch += 1;
    const index = state.incidents.findIndex(
      (candidate) => candidate.id === incident.id,
    );
    if (index >= 0) {
      const current = state.incidents[index];
      // Chat writes preserve the decision version. UTC timestamps retain their
      // microseconds here so delayed stream events cannot erase newer turns.
      if (
        incident.version > current.version ||
        (incident.version === current.version &&
          incident.updated_at >= current.updated_at)
      )
        state.incidents[index] = incident;
    }
    render();
  }
  async function consumeChatStream(response, receive) {
    if (!response.body?.getReader)
      throw new Error("The server did not provide a live reply stream.");
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    try {
      while (true) {
        const { value, done } = await reader.read();
        buffer += done
          ? decoder.decode()
          : decoder.decode(value, { stream: true });
        let boundary;
        while ((boundary = /\r?\n\r?\n/.exec(buffer))) {
          const frame = buffer.slice(0, boundary.index);
          buffer = buffer.slice(boundary.index + boundary[0].length);
          const data = frame
            .split(/\r?\n/)
            .filter((line) => line.startsWith("data:"))
            .map((line) => line.slice(5).trimStart())
            .join("\n");
          if (!data) continue;
          let event;
          try {
            event = JSON.parse(data);
            if (!event || typeof event.type !== "string")
              throw new Error("Invalid event");
          } catch {
            throw new Error(
              "The live reply stream could not be read. Your prompt is kept; refresh to check the saved reply.",
            );
          }
          if (receive(event)) return;
        }
        if (done)
          throw new Error(
            "The live reply stopped before completion. Your prompt is kept; refresh to check the saved reply before retrying.",
          );
      }
    } finally {
      if (reader.cancel) await reader.cancel().catch(() => {});
    }
  }
  async function askTicketAI(event, purpose = "chat", relatedId = null) {
    event.preventDefault();
    const contextual = purpose !== "chat";
    if (
      actionLocked() ||
      !canWrite() ||
      (!contextual && !event.currentTarget.reportValidity())
    )
      return;
    const incident = selected();
    if (!incident || activeChatPending(incident)) return;
    if (
      purpose === "compare_fix" &&
      (incident.related?.status !== "complete" ||
        !(incident.related.matches || []).some(
          (match) =>
            match.incident_id === relatedId &&
            match.assessment &&
            match.assessment !== "unreviewed",
        ))
    )
      return;
    const contextualPrompts = {
      catch_up: "Catch me up on this incident.",
      next_steps: "What should we try next?",
      compare_fix: "Compare the earlier findings and fix with this incident.",
    };
    const prompt = contextual
      ? contextualPrompts[purpose]
      : $("#chat-prompt").value.trim();
    if (!prompt) {
      chatErrors.set(incident.id, "Enter a question for the ticket AI.");
      render();
      return;
    }
    const requestKey = JSON.stringify([incident.id, purpose, relatedId]);
    const previous = chatRequests.get(requestKey);
    const key =
      previous?.uncertain &&
      previous.prompt === prompt &&
      (previous.purpose || "chat") === purpose
        ? previous.key
        : crypto.randomUUID
          ? crypto.randomUUID()
          : [...crypto.getRandomValues(new Uint8Array(16))]
              .map((byte) => byte.toString(16).padStart(2, "0"))
              .join("");
    const attempt = {
      incidentId: incident.id,
      key,
      prompt,
      purpose,
      relatedId,
      uncertain: true,
      turnId: null,
      partial: "",
    };
    chatAttempts.set(incident.id, attempt);
    chatRequests.set(requestKey, attempt);
    chatErrors.delete(incident.id);
    streaming = {
      incidentId: incident.id,
      prompt,
      purpose,
      relatedId,
      key,
      phase: "connecting",
      turnId: null,
      partial: "",
      createdAt: new Date().toISOString(),
    };
    mutationEpoch += 1;
    render();
    let terminal = false;
    try {
      const response = await fetch(
        `/incidents/api/incidents/${encodeURIComponent(incident.id)}/chat/stream`,
        {
          method: "POST",
          credentials: "same-origin",
          headers: {
            "Content-Type": "application/json",
            Accept: "text/event-stream",
          },
          body: JSON.stringify({
            prompt,
            idempotency_key: key,
            ...(contextual ? { purpose } : {}),
            ...(relatedId ? { related_incident_id: relatedId } : {}),
          }),
        },
      );
      if (!response.ok) {
        attempt.uncertain = false;
        const data = await response.json().catch(() => ({}));
        const error = new Error(
          typeof data.detail === "string"
            ? data.detail
            : "The ticket assistant could not start a reply. Your prompt is kept.",
        );
        error.status = response.status;
        throw error;
      }
      await consumeChatStream(response, (message) => {
        if (message.incident && message.incident.id !== incident.id)
          throw new Error(
            "Received a reply for a different incident. Your prompt is kept; refresh to check this ticket.",
          );
        if (message.type === "start") {
          streaming.turnId = message.turn?.id;
          attempt.turnId = streaming.turnId;
          streaming.phase = "replying";
          acceptChatIncident(message.incident);
          render();
        } else if (message.type === "token") {
          streaming.phase = "replying";
          streaming.partial += message.text || "";
          attempt.partial = streaming.partial;
          renderChat(selected());
        } else if (message.type === "done") {
          if (!message.incident || message.turn?.status !== "complete")
            throw new Error(
              "The assistant ended without a saved complete reply. Refresh to check its status.",
            );
          terminal = true;
          attempt.uncertain = false;
          streaming = null;
          if (!contextual) $("#chat-prompt").value = "";
          chatAttempts.delete(incident.id);
          chatRequests.delete(requestKey);
          chatErrors.delete(incident.id);
          acceptChatIncident(message.incident);
          return true;
        } else if (message.type === "error") {
          terminal = true;
          attempt.uncertain = false;
          streaming = null;
          chatErrors.set(
            incident.id,
            `${message.message || "The assistant reply failed."} Your prompt is kept.`,
          );
          acceptChatIncident(message.incident);
          return true;
        }
        return false;
      });
    } catch (error) {
      chatErrors.set(incident.id, error.message);
      if (error.status === 401) {
        state.actor = null;
        showDialog($("#join-dialog"));
      }
    } finally {
      streaming = null;
      mutationEpoch += 1;
      render();
      schedulePoll();
      // A snapshot can reveal a saved completion after the transport was interrupted.
      if (!terminal && state.actor) loadState();
    }
  }
  function renderControls(incident) {
    const writable =
      canWrite() && incident.status !== "resolved" && !actionLocked();
    $("#new-incident").disabled = !canManage() || actionLocked();
    for (const id of [
      "update-kind",
      "update-content",
      "update-source",
      "update-sources",
      "post-update",
    ])
      $(`#${id}`).disabled = !writable;
    $("#manage-fields").disabled = !canManage() || actionLocked();
    $("#resolve-fields").disabled = !canManage() || actionLocked();
    $("#manage-form").hidden = incident.status === "resolved";
    $("#resolve-details").hidden =
      incident.status === "resolved" || !canManage();
    $("#reopen-incident").hidden =
      incident.status !== "resolved" || !canManage();
    $("#reopen-incident").disabled = actionLocked();
    $("#manage-help").textContent = canManage()
      ? "People confirm status changes and the final resolution."
      : state.actor?.kind === "agent"
        ? "AI agents can contribute updates. A team member confirms status, hypotheses, and resolution."
        : "This identity has read access. A team member with write access can manage the incident.";
    composerMode();
    const pending = activeChatPending(incident);
    $("#chat-prompt").disabled = !canWrite() || actionLocked();
    $("#chat-send").disabled = !canWrite() || actionLocked() || !!pending;
    $("#catch-up").disabled = !canWrite() || actionLocked() || !!pending;
    $("#catch-up").textContent =
      streaming?.purpose === "catch_up" ? "Catching up…" : "Catch me up";
    $("#next-steps").disabled = !canWrite() || actionLocked() || !!pending;
    $("#next-steps").textContent =
      streaming?.purpose === "next_steps"
        ? "Finding next steps…"
        : "Suggest next steps";
    for (const button of document.querySelectorAll(".compare-fix")) {
      button.disabled = !canWrite() || actionLocked() || !!pending;
      button.textContent =
        streaming?.purpose === "compare_fix" &&
        streaming.relatedId === button.dataset.relatedId
          ? "Comparing…"
          : "Compare this fix";
    }
    for (const id of ["attempt-action", "attempt-result", "add-attempt"])
      $(`#${id}`).disabled = !writable;
    $("#attempt-outcome").disabled = !writable || !canManage();
    if (!canManage()) $("#attempt-outcome").value = "not_tested";
    $("#attempt-help").textContent =
      incident.status === "resolved"
        ? "Reopen this incident to record another attempt."
        : !canWrite()
          ? "Read access: you can follow the team's attempts."
          : !canManage()
            ? "Agents can suggest untested actions. A team member records outcomes."
            : "People record outcomes after checking the result.";
    attemptMode();
    for (const input of document.querySelectorAll(
      ".attempt-outcome-form select, .attempt-outcome-form textarea, .attempt-outcome-form button",
    ))
      input.disabled = !writable || !canManage();
    $("#check-related").disabled =
      !canWrite() || actionLocked() || activeRelatedPending(incident);
    const attempt = chatAttempts.get(incident.id);
    $("#chat-send").textContent = streaming
      ? "Replying…"
      : attempt?.uncertain &&
          (attempt.purpose || "chat") === "chat" &&
          attempt.prompt === $("#chat-prompt").value.trim()
        ? "Retry request"
        : "Ask ticket AI";
    $("#chat-help").textContent = !canWrite()
      ? "Read access: you can follow the shared conversation."
      : pending
        ? "A ticket reply is in progress. You can draft the next question while waiting."
        : "Prompts and replies are shared with this ticket.";
  }
  function render() {
    $("#actor-name").textContent = state.actor?.name || "";
    $("#new-incident").disabled = !canManage() || actionLocked();
    renderList();
    const incident = selected();
    $("#empty-detail").hidden = !!incident;
    $("#incident-detail").hidden = !incident;
    if (!incident) return;
    const switched = renderedId !== incident.id;
    if (switched) {
      captureDraft();
      $("#hypotheses").replaceChildren();
      $("#attempt-list").replaceChildren();
      renderedId = incident.id;
      restoreDraft(incident);
    }
    const signature = JSON.stringify(incident);
    if (signature !== detailSignature || switched) {
      detailSignature = signature;
      $("#detail-title").textContent = incident.title;
      $("#detail-description").textContent = incident.summary;
      $("#detail-severity").textContent = incident.severity;
      $("#detail-severity").className =
        `badge ${incident.severity.toLowerCase()}`;
      $("#detail-status").textContent =
        statuses[incident.status] || incident.status;
      $("#detail-status").className = `badge ${incident.status}`;
      $("#detail-meta").replaceChildren(
        element("span", "", `Service · ${incident.affected_service}`),
        element("span", "", `Owner · ${incident.owner || "Unassigned"}`),
        element("span", "", `Opened ${dateText(incident.created_at)}`),
      );
      if (!manageDirty) {
        $("#incident-owner").value = incident.owner || "";
        $("#incident-severity").value = incident.severity;
        $("#incident-status").value =
          incident.status === "resolved" ? "monitoring" : incident.status;
        manageVersion = incident.version;
      }
      if (!resolveDirty) {
        $("#root-cause").value = incident.root_cause || "";
        $("#resolution").value = incident.resolution || "";
        resolveVersion = incident.version;
      }
      fillSources(
        incident,
        switched ? drafts.get(incident.id)?.sources : undefined,
      );
      renderTimeline(incident);
      renderBrief(incident);
      renderHypotheses(incident);
    }
    renderAttempts(incident);
    renderChat(incident);
    renderRelated(incident);
    renderControls(incident);
    for (const button of document.querySelectorAll(".review-actions button"))
      button.disabled = actionLocked();
  }

  function schedulePoll() {
    clearTimeout(pollTimer);
    if (!document.hidden && !$("#join-dialog").open)
      pollTimer = setTimeout(() => loadState(), 3000);
  }
  async function loadState({ force = false, resetVersions = false } = {}) {
    if (loading || (busy && !force)) {
      schedulePoll();
      return;
    }
    loading = true;
    const epoch = mutationEpoch;
    try {
      pendingLoad = request("/incidents/api/state");
      const next = await pendingLoad;
      if (epoch !== mutationEpoch) return;
      captureDraft();
      state = next;
      for (const incident of state.incidents) {
        // Retain transport retries per action, including actions used before the
        // latest request. A saved failure must not replay on the next retry.
        for (const attempt of chatRequests.values()) {
          if (attempt.incidentId !== incident.id) continue;
          const turn = (incident.chat || []).find(
            (entry) =>
              entry.id === attempt.turnId ||
              entry.idempotency_key === attempt.key,
          );
          if (turn) {
            attempt.turnId = turn.id;
            if (turn.status === "failed") attempt.uncertain = false;
          }
        }
      }
      loaded = true;
      if (initialSelectionPending) {
        initialSelectionPending = false;
        if (
          requestedIncidentId &&
          state.incidents.some(
            (incident) => incident.id === requestedIncidentId,
          )
        ) {
          selectedId = requestedIncidentId;
          filter = "all";
          for (const button of document.querySelectorAll("[data-filter]"))
            button.setAttribute(
              "aria-pressed",
              String(button.dataset.filter === filter),
            );
        } else if (requestedIncidentId)
          showStatus(
            "That ticket is not available in this workspace. Select another incident.",
            true,
          );
      }
      if (!state.incidents.some((incident) => incident.id === selectedId))
        selectedId =
          state.incidents.find((incident) => incident.status !== "resolved")
            ?.id ||
          state.incidents[0]?.id ||
          null;
      if (resetVersions && selected()) {
        manageVersion = selected().version;
        resolveVersion = selected().version;
        for (const [key, draft] of reviews)
          if (key.startsWith(`${selectedId}:`))
            draft.version = selected().version;
        for (const form of document.querySelectorAll(".review-form"))
          form.dataset.version = selected().version;
        for (const [key, draft] of attemptDrafts)
          if (key.startsWith(`${selectedId}:`))
            draft.version = selected().version;
        for (const form of document.querySelectorAll(".attempt-outcome-form"))
          form.dataset.version = selected().version;
      }
      $("#join-dialog").close();
      $("#sync-state").textContent =
        `Live · ${new Date().toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })}`;
      $("#sync-dot").classList.remove("is-error");
      if ($("#workspace-status").textContent === syncFailure) showStatus();
      render();
    } catch (error) {
      if (epoch !== mutationEpoch) return;
      $("#sync-dot").classList.add("is-error");
      if (error.status === 401) {
        state.actor = null;
        $("#sync-state").textContent = "Join to contribute";
        showDialog($("#join-dialog"));
        render();
      } else {
        $("#sync-state").textContent = "Sync paused · retrying";
        if (!loaded)
          $("#incident-list").replaceChildren(
            element(
              "p",
              "empty-state",
              "Could not load incidents. Use Refresh to try again.",
            ),
          );
        showStatus(syncFailure, true);
      }
    } finally {
      pendingLoad = null;
      loading = false;
      schedulePoll();
    }
  }
  async function mutate(path, method, body, onSuccess, errorTarget) {
    if (actionLocked()) return false;
    busy = true;
    mutationEpoch += 1;
    if (errorTarget) errorTarget.textContent = "";
    showStatus();
    render();
    try {
      const data = await request(path, method, body);
      const incident = data.incident;
      if (incident) {
        const index = state.incidents.findIndex(
          (candidate) => candidate.id === incident.id,
        );
        if (index < 0) state.incidents.push(incident);
        else state.incidents[index] = incident;
      }
      onSuccess?.(data);
      return true;
    } catch (error) {
      let message = error.message;
      if (error.status === 409) {
        // Let an older in-flight poll finish before the conflict refresh; its epoch is discarded.
        if (pendingLoad) await pendingLoad.catch(() => {});
        await loadState({ force: true, resetVersions: true });
        message =
          "Another teammate changed this incident. Latest details refreshed; your draft is kept. Review the current incident and submit again.";
      } else if (error.status === 401) {
        state.actor = null;
        showDialog($("#join-dialog"));
      }
      if (errorTarget) errorTarget.textContent = message;
      else showStatus(message, true);
      return false;
    } finally {
      busy = false;
      mutationEpoch += 1;
      render();
      schedulePoll();
    }
  }
  async function reviewHypothesis(event) {
    event.preventDefault();
    const form = event.currentTarget;
    if (!form.reportValidity() || !canManage()) return;
    const verdict = event.submitter?.dataset.verdict;
    if (!verdict) return;
    const id = selectedId;
    const updateId = form.dataset.updateId;
    await mutate(
      `/incidents/api/incidents/${encodeURIComponent(id)}/updates/${encodeURIComponent(updateId)}/review`,
      "POST",
      {
        expected_version: Number(form.dataset.version),
        verdict,
        rationale: form.querySelector("textarea").value.trim(),
      },
      () => {
        reviews.delete(`${id}:${updateId}`);
        showStatus(
          verdict === "supported"
            ? "Hypothesis marked supported."
            : "Hypothesis ruled out.",
        );
      },
    );
  }
  async function recordAttemptOutcome(event) {
    event.preventDefault();
    const form = event.currentTarget;
    if (
      !form.reportValidity() ||
      !canManage() ||
      selected()?.status === "resolved"
    )
      return;
    const id = selectedId;
    const attemptId = form.dataset.attemptId;
    await mutate(
      `/incidents/api/incidents/${encodeURIComponent(id)}/attempts/${encodeURIComponent(attemptId)}`,
      "PATCH",
      {
        expected_version: Number(form.dataset.version),
        outcome: form.querySelector("select").value,
        result: form.querySelector("textarea").value.trim() || null,
      },
      () => {
        form.dataset.dirty = "false";
        attemptDrafts.delete(`${id}:${attemptId}`);
        showStatus("Attempt outcome recorded in the shared investigation.");
      },
    );
  }

  document.addEventListener("click", (event) => {
    const link = event.target.closest("a[data-incident-link]");
    if (
      !link ||
      event.button !== 0 ||
      event.ctrlKey ||
      event.metaKey ||
      event.shiftKey ||
      event.altKey
    )
      return;
    if (actionLocked()) {
      event.preventDefault();
      showStatus(
        "Wait for the current reply or change to finish before switching tickets.",
      );
      return;
    }
    if (
      state.incidents.some(
        (incident) => incident.id === link.dataset.incidentLink,
      )
    ) {
      event.preventDefault();
      selectIncident(link.dataset.incidentLink, {
        reveal: true,
        hash: new URL(link.href).hash,
      });
    }
  });
  window.addEventListener("popstate", () => {
    if (actionLocked()) {
      if (selectedId)
        window.history.replaceState({}, "", incidentURL(selectedId));
      return;
    }
    const id = new URLSearchParams(window.location.search).get("incident");
    if (id)
      selectIncident(id, {
        updateHistory: false,
        reveal: true,
        hash: window.location.hash,
      });
  });
  $("#check-related").addEventListener("click", async () => {
    if (!canWrite() || actionLocked() || activeRelatedPending(selected()))
      return;
    await mutate(
      "/incidents/api/incidents/" + encodeURIComponent(selectedId) + "/related",
      "POST",
      {},
      () =>
        showStatus(
          "Related-ticket check requested. Results appear here when ready.",
        ),
    );
  });
  $("#refresh").addEventListener("click", () => loadState());
  $("#chat-form").addEventListener("submit", askTicketAI);
  $("#catch-up").addEventListener("click", (event) =>
    askTicketAI(event, "catch_up"),
  );
  $("#next-steps").addEventListener("click", (event) =>
    askTicketAI(event, "next_steps"),
  );
  $("#attempt-outcome").addEventListener("change", attemptMode);
  $("#attempt-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (
      !event.currentTarget.reportValidity() ||
      !canWrite() ||
      selected()?.status === "resolved"
    )
      return;
    await mutate(
      `/incidents/api/incidents/${encodeURIComponent(selectedId)}/attempts`,
      "POST",
      {
        action: $("#attempt-action").value.trim(),
        outcome: canManage() ? $("#attempt-outcome").value : "not_tested",
        result: $("#attempt-result").value.trim() || null,
      },
      () => {
        $("#attempt-form").reset();
        attemptMode();
        showStatus("Attempt saved for everyone on this ticket.");
      },
    );
  });
  $("#chat-prompt").addEventListener("input", () => {
    if (selected()) renderControls(selected());
  });
  $("#incident-search").addEventListener("input", renderList);
  for (const button of document.querySelectorAll("[data-filter]"))
    button.addEventListener("click", () => {
      filter = button.dataset.filter;
      for (const candidate of document.querySelectorAll("[data-filter]"))
        candidate.setAttribute("aria-pressed", String(candidate === button));
      renderList();
    });
  $("#new-incident").addEventListener("click", () => {
    $("#create-error").textContent = "";
    showDialog($("#create-dialog"));
    $("#create-name").focus();
  });
  $("#create-cancel").addEventListener("click", () =>
    $("#create-dialog").close(),
  );
  $("#create-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!event.currentTarget.reportValidity() || !canManage()) return;
    $("#create-submit").disabled = true;
    await mutate(
      "/incidents/api/incidents",
      "POST",
      {
        title: $("#create-name").value.trim(),
        summary: $("#create-summary").value.trim(),
        affected_service: $("#create-service").value.trim(),
        severity: $("#create-severity").value,
        owner: $("#create-owner").value.trim() || null,
      },
      (data) => {
        captureDraft();
        selectedId = data.incident.id;
        window.history.pushState({}, "", incidentURL(selectedId));
        filter = "active";
        for (const button of document.querySelectorAll("[data-filter]"))
          button.setAttribute(
            "aria-pressed",
            String(button.dataset.filter === filter),
          );
        $("#create-dialog").close();
        $("#create-form").reset();
        showStatus(
          "Incident created. Share the first update to start the investigation.",
        );
      },
      $("#create-error"),
    );
    $("#create-submit").disabled = false;
  });
  $("#join-dialog").addEventListener("cancel", (event) =>
    event.preventDefault(),
  );
  $("#join-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!event.currentTarget.reportValidity()) return;
    $("#join-submit").disabled = true;
    $("#join-error").textContent = "";
    try {
      await request("/shared-context/api/join", "POST", {
        name: $("#join-name").value.trim(),
      });
      await loadState();
    } catch (error) {
      $("#join-error").textContent = error.message;
    } finally {
      $("#join-submit").disabled = false;
    }
  });
  $("#update-kind").addEventListener("change", composerMode);
  $("#update-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!event.currentTarget.reportValidity() || !canWrite()) return;
    const source = $("#update-source").value.trim();
    if (source && !safeURL(source)) {
      showStatus(
        "Evidence links must use http:// or https:// without sign-in details.",
        true,
      );
      $("#update-source").focus();
      return;
    }
    const id = selectedId;
    await mutate(
      `/incidents/api/incidents/${encodeURIComponent(id)}/updates`,
      "POST",
      {
        kind: $("#update-kind").value,
        content: $("#update-content").value.trim(),
        source_url: source || undefined,
        source_update_ids: [...$("#update-sources").selectedOptions].map(
          (option) => option.value,
        ),
      },
      () => {
        $("#update-content").value = "";
        $("#update-source").value = "";
        for (const option of $("#update-sources").options)
          option.selected = false;
        showStatus("Update posted to the live timeline.");
      },
    );
  });
  $("#manage-form").addEventListener("input", () => {
    manageDirty = true;
  });
  $("#manage-form").addEventListener("change", () => {
    manageDirty = true;
  });
  $("#resolve-form").addEventListener("input", () => {
    resolveDirty = true;
  });
  $("#resolve-form").addEventListener("change", () => {
    resolveDirty = true;
  });
  $("#manage-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!canManage()) return;
    await mutate(
      `/incidents/api/incidents/${encodeURIComponent(selectedId)}`,
      "PATCH",
      {
        expected_version: manageVersion,
        owner: $("#incident-owner").value.trim() || null,
        severity: $("#incident-severity").value,
        status: $("#incident-status").value,
      },
      () => {
        manageDirty = false;
        showStatus("Incident details updated.");
      },
    );
  });
  $("#resolve-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!event.currentTarget.reportValidity() || !canManage()) return;
    await mutate(
      `/incidents/api/incidents/${encodeURIComponent(selectedId)}`,
      "PATCH",
      {
        expected_version: resolveVersion,
        status: "resolved",
        root_cause: $("#root-cause").value.trim(),
        resolution: $("#resolution").value.trim(),
      },
      () => {
        resolveDirty = false;
        $("#confirm-resolution").checked = false;
        $("#resolve-details").open = false;
        showStatus(
          "Resolution confirmed. The full investigation stays available in Resolved.",
        );
      },
    );
  });
  $("#reopen-incident").addEventListener("click", async () => {
    await mutate(
      `/incidents/api/incidents/${encodeURIComponent(selectedId)}`,
      "PATCH",
      { expected_version: selected().version, status: "investigating" },
      () => {
        manageDirty = false;
        resolveDirty = false;
        showStatus(
          "Investigation reopened. Post an update with the new symptoms or evidence.",
        );
      },
    );
  });
  document.addEventListener("visibilitychange", () => {
    clearTimeout(pollTimer);
    if (!document.hidden) loadState();
  });
  window.addEventListener("pagehide", () => clearTimeout(pollTimer));
  loadState();
})();
