export function setupBuildout(api) {
  const {
    $,
    esc,
    state,
    request,
    callTool,
    loadMemories,
    notice,
    report,
    pretty,
    date,
  } = api;
  let timer = null,
    activityItems = [],
    selectedCall = null,
    agents = [],
    editing = null;
  let pendingEvent = null,
    reviewEvent = null,
    runs = [];
  const split = (value) =>
    value
      .split(",")
      .map((v) => v.trim())
      .filter(Boolean);
  const sources = (values) =>
    (values || [])
      .map((source) =>
        source.kind === "url" && /^https?:\/\//i.test(source.reference)
          ? `<a href="${esc(source.reference)}" target="_blank" rel="noopener noreferrer">${esc(source.label || source.reference)} ↗</a>`
          : `<span>${esc(source.kind)} · ${esc(source.label || source.reference)}</span>`,
      )
      .join("");
  async function scoped(path, options) {
    const epoch = state.epoch;
    try {
      const result = await request(path, options);
      if (epoch !== state.epoch)
        throw new DOMException("Connection changed", "AbortError");
      return result;
    } catch (error) {
      if (epoch !== state.epoch)
        throw new DOMException("Connection changed", "AbortError");
      throw error;
    }
  }
  function clear() {
    clearInterval(timer);
    timer = null;
    activityItems = [];
    selectedCall = null;
    agents = [];
    runs = [];
    pendingEvent = null;
    reviewEvent = null;
    for (const name of [
      "agent",
      "token",
      "review",
      "source",
      "lifecycle",
      "perspective",
    ]) {
      $(`#${name}-dialog`).close();
      $(`#${name}-dialog`)
        .querySelectorAll("input,textarea")
        .forEach((input) => {
          input.value = "";
          input.checked = false;
        });
      $(`#${name}-dialog`)
        .querySelectorAll(".form-error")
        .forEach((node) => (node.textContent = ""));
    }
    $("#issued-token").value = "";
    $("#create-agent").disabled = true;
    $("#run-benchmark").disabled = true;
    $("#activity-list").innerHTML =
      '<div class="empty-state"><h3>Connect to follow agent activity</h3><p>Only currently accessible results will appear here.</p></div>';
    $("#activity-response").textContent =
      "Select a call to inspect its response.";
    $("#activity-status").textContent = "DISCONNECTED";
    $("#agent-list").innerHTML =
      '<div class="empty-state"><h3>Administrator access required</h3></div>';
    $("#storage-info").textContent = "";
    $("#evaluation-list").innerHTML =
      '<div class="empty-state"><h3>Run your first benchmark</h3></div>';
    $("#evaluation-response").textContent = "Select a completed run.";
    $("#review-variants").innerHTML = "";
    $("#review-history").innerHTML = "";
    $("#review-memory").textContent = "";
    $("#search-mode").value = "lexical";
    $("#as-of").value = "";
    $("#include-inactive").checked = false;
  }
  function connected() {
    $("#create-agent").disabled = !state.user?.is_admin;
    $("#run-benchmark").disabled = !state.user;
    $("#activity-tool").innerHTML =
      '<option value="">All tools</option>' +
      state.tools.map((tool) => `<option>${esc(tool.name)}</option>`).join("");
    clearInterval(timer);
    timer = setInterval(() => {
      if (state.view === "activity" && state.user && !document.hidden)
        refreshActivity();
    }, 3000);
    view(state.view);
  }
  function view(name) {
    for (const id of ["activity", "agents", "evaluations"])
      $(`#${id}-view`).classList.toggle("hidden", name !== id);
    if (!state.user) return;
    if (name === "activity") refreshActivity();
    if (name === "agents") refreshAgents();
    if (name === "evaluations") refreshRuns();
  }
  async function refreshActivity() {
    if (!state.user) return;
    try {
      const query = new URLSearchParams({ limit: "100" });
      if ($("#activity-agent").value.trim())
        query.set("agent_id", $("#activity-agent").value.trim());
      if ($("#activity-tool").value)
        query.set("tool", $("#activity-tool").value);
      const response = await scoped("/console/activity?" + query);
      activityItems = response.items;
      $("#activity-status").textContent = "LIVE · 3s";
      $("#activity-list").innerHTML = activityItems.length
        ? activityItems
            .map(
              (entry) =>
                `<button class="activity-row" data-call="${esc(entry.id)}"><span class="call-indicator ${entry.status === "error" ? "failed" : ""}"></span><span><strong>${esc(entry.tool)}</strong><small>${esc(entry.user_id)} · ${esc(entry.transport)} · ${esc(date(entry.timestamp))}</small></span><span class="call-duration">${Number(entry.duration_ms).toFixed(0)} ms</span></button>`,
            )
            .join("")
        : '<div class="empty-state"><h3>No accessible calls yet</h3><p>Run a tool here or connect an external MCP agent.</p></div>';
      $("#activity-list")
        .querySelectorAll("[data-call]")
        .forEach((button) =>
          button.addEventListener("click", () => {
            selectedCall = button.dataset.call;
            renderCall();
          }),
        );
      // Replace, rather than merge, so revoked results disappear on every refresh.
      renderCall();
    } catch (error) {
      if (error.name !== "AbortError") {
        $("#activity-status").textContent = "RETRYING";
        report(error);
      }
    }
  }
  function renderCall() {
    const entry = activityItems.find((item) => item.id === selectedCall);
    $("#activity-response").textContent = entry
      ? pretty({
          tool: entry.tool,
          agent: entry.user_id,
          transport: entry.transport,
          arguments: entry.arguments,
          result: entry.result,
        })
      : "Select an accessible call to inspect its response.";
  }
  $("#activity-refresh").addEventListener("click", refreshActivity);
  $("#activity-tool").addEventListener("change", refreshActivity);
  $("#activity-agent").addEventListener("change", refreshActivity);
  async function refreshAgents() {
    if (!state.user?.is_admin) {
      $("#agent-list").innerHTML =
        '<div class="empty-state"><h3>Administrator access required</h3><p>Your memory role does not grant workspace administration.</p></div>';
      return;
    }
    try {
      agents = await scoped("/console/agents");
      $("#agent-list").innerHTML = agents
        .map(
          (agent) =>
            `<article class="agent-card"><div class="agent-card-heading"><span class="agent-avatar">${esc(agent.id.slice(0, 2).toUpperCase())}</span><div><h3>${esc(agent.id)}</h3><span>${esc(agent.role)}${agent.is_admin ? " · Administrator" : ""}</span></div><span class="protocol-badge">${agent.disabled ? "DISABLED" : "ACTIVE"}</span></div><p>${esc(agent.teams.join(", ") || "No team membership")}</p><div class="detail-actions"><button class="button edit-agent" data-agent="${esc(agent.id)}">Edit access</button><button class="button rotate-agent" data-agent="${esc(agent.id)}">Rotate token</button></div></article>`,
        )
        .join("");
      $("#agent-list")
        .querySelectorAll(".edit-agent")
        .forEach((button) =>
          button.addEventListener("click", () =>
            openAgent(
              agents.find((agent) => agent.id === button.dataset.agent),
            ),
          ),
        );
      $("#agent-list")
        .querySelectorAll(".rotate-agent")
        .forEach((button) =>
          button.addEventListener("click", async () => {
            if (
              !confirm(
                "Rotate this token? Existing connections using it will lose access.",
              )
            )
              return;
            try {
              const result = await scoped(
                `/console/agents/${encodeURIComponent(button.dataset.agent)}/rotate`,
                { method: "POST" },
              );
              if (result.id === state.user.id) state.token = result.token;
              showToken(result);
              notice(`Token rotated for ${result.id}.`);
            } catch (error) {
              report(error);
            }
          }),
        );
      const storage = await scoped("/console/storage");
      $("#storage-info").textContent =
        `${storage.provider || storage.backend} · MCP: ${storage.mcp_endpoint}`;
    } catch (error) {
      report(error);
    }
  }
  function openAgent(agent) {
    editing = agent?.id ?? null;
    $("#agent-form").reset();
    $("#agent-error").textContent = "";
    $("#agent-title").textContent = agent ? "Edit agent" : "Add agent";
    $("#agent-id").value = agent?.id ?? "";
    $("#agent-id").disabled = Boolean(agent);
    $("#agent-role").value = agent?.role ?? "editor";
    $("#agent-teams").value = agent?.teams.join(", ") ?? "";
    $("#agent-admin").checked = agent?.is_admin ?? false;
    $("#agent-disabled").checked = agent?.disabled ?? false;
    $("#agent-disabled").disabled = !agent;
    $("#agent-dialog").showModal();
  }
  $("#create-agent").addEventListener("click", () => openAgent());
  $("#agent-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    $("#save-agent").disabled = true;
    $("#agent-error").textContent = "";
    try {
      const payload = {
        role: $("#agent-role").value,
        teams: split($("#agent-teams").value),
        is_admin: $("#agent-admin").checked,
      };
      if (editing) payload.disabled = $("#agent-disabled").checked;
      else payload.id = $("#agent-id").value.trim();
      const result = await scoped(
        "/console/agents" + (editing ? "/" + encodeURIComponent(editing) : ""),
        { method: editing ? "PUT" : "POST", body: pretty(payload) },
      );
      $("#agent-dialog").close();
      if (result.id === state.user.id) {
        state.user = { ...state.user, ...result };
        $("#identity-role").textContent =
          `${result.role} · ${result.teams.join(", ")}`;
        api.setBusy(false);
      }
      if (result.token) showToken(result);
      await refreshAgents();
      notice(
        "Agent settings saved. Existing connections use the updated permissions.",
      );
    } catch (error) {
      if (error.name !== "AbortError")
        $("#agent-error").textContent = error.message;
    } finally {
      $("#save-agent").disabled = false;
    }
  });
  function showToken(agent) {
    $("#issued-token").value = agent.token;
    $("#token-title").textContent = `Token for ${agent.id}`;
    $("#token-dialog").showModal();
  }
  $("#token-dialog").addEventListener("close", () => {
    $("#issued-token").value = "";
  });
  $("#copy-token").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText($("#issued-token").value);
      notice("Token copied.");
    } catch {
      notice("Select the token and copy it manually.", true);
    }
  });
  async function refreshRuns() {
    if (!state.user) return;
    try {
      runs = await scoped("/console/evaluations");
      $("#evaluation-list").innerHTML = runs.length
        ? runs
            .map((run, index) => {
              const report = run.report;
              const previous = runs
                .slice(index + 1)
                .find((other) => other.benchmark === run.benchmark);
              const delta = previous
                ? (report.recall_accuracy - previous.report.recall_accuracy) *
                  100
                : null;
              return `<button class="evaluation-row" data-run="${esc(run.id)}"><div><strong>${esc(run.benchmark)} <span class="${report.passed ? "passed-text" : "failed-text"}">${report.passed ? "PASS" : "FAIL"}</span></strong><small>${esc(date(run.timestamp))}${delta == null ? "" : ` · Recall ${delta >= 0 ? "+" : ""}${delta.toFixed(1)} points`}</small></div><div class="run-metrics"><span><b>${(report.recall_accuracy * 100).toFixed(0)}%</b>Recall</span><span><b>${Number(report.privacy_leakage_pct).toFixed(1)}%</b>Leakage</span><span><b>${Number(report.latency_p95_ms).toFixed(0)} ms</b>p95</span></div></button>`;
            })
            .join("")
        : '<div class="empty-state"><h3>No benchmark runs yet</h3><p>Run exact-tag or semantic evaluation to establish a baseline.</p></div>';
      $("#evaluation-list")
        .querySelectorAll("[data-run]")
        .forEach((button) =>
          button.addEventListener("click", () => {
            $("#evaluation-response").textContent = pretty(
              runs.find((run) => run.id === button.dataset.run),
            );
          }),
        );
    } catch (error) {
      report(error);
    }
  }
  $("#run-benchmark").addEventListener("click", async () => {
    $("#run-benchmark").disabled = true;
    $("#benchmark-status").textContent = "Running isolated benchmark…";
    try {
      const run = await scoped(
        "/console/evaluations?benchmark=" + $("#benchmark-select").value,
        { method: "POST" },
      );
      await refreshRuns();
      $("#evaluation-response").textContent = pretty(run);
      $("#benchmark-status").textContent = run.report.passed
        ? "Acceptance checks passed"
        : "Acceptance checks failed";
    } catch (error) {
      if (error.name !== "AbortError") {
        $("#benchmark-status").textContent = "Evaluation failed";
        report(error);
      }
    } finally {
      $("#run-benchmark").disabled = !state.user;
    }
  });
  async function openReview(event, preferred) {
    try {
      const latest = await callTool("history", { event_id: event.id });
      reviewEvent = latest.versions.at(-1);
      const conflict = await callTool("conflicts", { event_id: event.id });
      $("#review-memory").textContent =
        `${reviewEvent.content} · version ${reviewEvent.version}`;
      $("#review-variants").innerHTML = reviewEvent.perspectives
        .map(
          (p) =>
            `<label class="review-variant"><div><input type="radio" name="winner" value="${esc(p.id)}" ${p.id === preferred ? "checked" : ""} required><strong>${esc(p.author)}</strong><span>${Math.round(p.confidence * 100)}%</span></div><p>${esc(p.interpretation)}</p><small>${esc(date(p.timestamp))}</small><div class="source-list">${sources(p.evidence)}</div></label>`,
        )
        .join("");
      $("#review-history").innerHTML =
        (conflict.resolutions || [])
          .map(
            (r) =>
              `<article class="decision-record"><strong>${esc(r.arbitrated_by)} · ${esc(date(r.resolved_at))}</strong><p>${esc(r.reason)}</p><small>Winner: ${esc(r.winner_author || r.winner)}</small><div class="source-list">${sources(r.evidence)}</div></article>`,
          )
          .join("") || "<p>No previous decisions.</p>";
      $("#review-error").textContent = "";
      $("#review-reason").value = "";
      $("#review-evidence").value = "";
      if (!$("#review-dialog").open) $("#review-dialog").showModal();
    } catch (error) {
      report(error);
    }
  }
  $("#reload-review").addEventListener("click", () => {
    if (reviewEvent) openReview(reviewEvent);
  });
  $("#review-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    $("#submit-review").disabled = true;
    $("#review-error").textContent = "";
    try {
      const winner = $("#review-form").querySelector(
        'input[name="winner"]:checked',
      );
      if (!winner) throw new Error("Select a perspective first.");
      await callTool("resolve_conflict", {
        event_id: reviewEvent.id,
        perspective_id: winner.value,
        reason: $("#review-reason").value.trim(),
        expected_version: reviewEvent.version,
        evidence: $("#review-evidence").value
          ? [
              {
                kind: "url",
                reference: $("#review-evidence").value,
                label: "Arbitration evidence",
              },
            ]
          : [],
      });
      $("#review-dialog").close();
      await loadMemories({ record: false });
      notice(
        "Decision recorded. All previous interpretations remain in the history.",
      );
    } catch (error) {
      if (error.name !== "AbortError")
        $("#review-error").textContent = error.message;
    } finally {
      $("#submit-review").disabled = false;
    }
  });
  function detail(event, editable, owner) {
    const target = $("#detail-panel .detail-content");
    if (!target) return;
    target.insertAdjacentHTML(
      "beforeend",
      `<div class="detail-section"><div class="section-label">PROVENANCE</div><div class="source-list">${sources(event.sources) || "<span>No sources attached.</span>"}</div><div class="detail-actions">${editable ? '<button id="attach-source" class="button">Attach source</button>' : ""}<button id="show-history" class="button">Revision history</button>${owner ? '<button id="edit-lifecycle" class="button">Expiry & replacement</button>' : ""}</div>${event.expires_at ? `<p class="section-empty">Expires ${esc(date(event.expires_at))}</p>` : ""}${event.superseded_by || event.superseded ? `<p class="section-empty">Superseded${event.superseded_by ? ": " + esc(event.superseded_by) : ""}</p>` : ""}<div id="revision-history"></div></div>`,
    );
    $("#attach-source")?.addEventListener("click", () => {
      pendingEvent = event;
      $("#source-form").reset();
      $("#source-error").textContent = "";
      $("#source-dialog").showModal();
    });
    $("#edit-lifecycle")?.addEventListener("click", () => {
      pendingEvent = event;
      $("#lifecycle-expiry").value = event.expires_at
        ? new Date(
            new Date(event.expires_at).getTime() -
              new Date(event.expires_at).getTimezoneOffset() * 60000,
          )
            .toISOString()
            .slice(0, 16)
        : "";
      $("#lifecycle-successor").value = event.superseded_by || "";
      $("#lifecycle-error").textContent = "";
      $("#lifecycle-dialog").showModal();
    });
    $("#show-history").addEventListener("click", async () => {
      try {
        const history = await callTool("history", { event_id: event.id });
        if (state.selected?.id !== event.id) return;
        $("#revision-history").innerHTML = history.versions
          .map(
            (version) =>
              `<details class="revision"><summary>Version ${version.version} · ${esc(date(version.updated_at))}</summary><p>${esc(version.content)}</p><small>${version.perspectives.length} perspectives${version.archived ? " · Archived" : ""}${version.expires_at ? " · Expiry set" : ""}</small></details>`,
          )
          .join("");
      } catch (error) {
        report(error);
      }
    });
  }
  function openPerspective(event) {
    pendingEvent = event;
    $("#perspective-form").reset();
    $("#perspective-confidence").value = "0.9";
    $("#perspective-error").textContent = "";
    $("#perspective-dialog").showModal();
  }
  function formMutation(name, tool, args) {
    $(`#${name}-form`).addEventListener("submit", async (event) => {
      event.preventDefault();
      $(`#submit-${name}`).disabled = true;
      $(`#${name}-error`).textContent = "";
      try {
        await callTool(tool, args());
        $(`#${name}-dialog`).close();
        await loadMemories({ record: false });
        notice("Memory updated.");
      } catch (error) {
        if (error.name !== "AbortError")
          $(`#${name}-error`).textContent = error.message;
      } finally {
        $(`#submit-${name}`).disabled = false;
      }
    });
  }
  formMutation("source", "add_sources", () => ({
    event_id: pendingEvent.id,
    expected_version: pendingEvent.version,
    sources: [
      {
        kind: $("#source-kind").value,
        reference: $("#source-reference").value.trim(),
        label: $("#source-label").value.trim(),
      },
    ],
  }));
  formMutation("lifecycle", "lifecycle", () => ({
    event_id: pendingEvent.id,
    expected_version: pendingEvent.version,
    expires_at: $("#lifecycle-expiry").value
      ? new Date($("#lifecycle-expiry").value).toISOString()
      : null,
    superseded_by: $("#lifecycle-successor").value.trim() || null,
  }));
  formMutation("perspective", "add_perspective", () => ({
    event_id: pendingEvent.id,
    expected_version: pendingEvent.version,
    interpretation: $("#perspective-text").value.trim(),
    confidence: Number($("#perspective-confidence").value),
    evidence: $("#perspective-evidence").value
      ? [
          {
            kind: "url",
            reference: $("#perspective-evidence").value,
            label: "Supporting evidence",
          },
        ]
      : [],
  }));
  return { clear, connected, view, detail, openReview, openPerspective };
}
