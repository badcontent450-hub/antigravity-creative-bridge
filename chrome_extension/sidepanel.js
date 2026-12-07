/**
 * Antigravity Creative Bridge — Side Panel Controller
 */
const $ = (sel) => document.querySelector(sel);

let state = {
  settings: {},
  health: { ok: false },
  jobs: [],
  recentCaptures: [],
  activeJobByProvider: {},
  recentDownloads: [],
};

function sendBg(msg) {
  return new Promise((resolve) => {
    chrome.runtime.sendMessage(msg, (resp) => {
      if (chrome.runtime.lastError) {
        resolve({ ok: false, error: chrome.runtime.lastError.message });
      } else {
        resolve(resp || { ok: false });
      }
    });
  });
}

function showBanner(text, kind = "info") {
  const b = $("#banner");
  b.textContent = text;
  b.className = `banner ${kind === "warn" ? "warn" : kind === "err" ? "err" : ""}`;
  b.classList.remove("hidden");
  clearTimeout(window.__bannerTimer);
  window.__bannerTimer = setTimeout(() => b.classList.add("hidden"), 5500);
}

function formatBytes(bytes) {
  if (!bytes || bytes <= 0) return "";
  const units = ["B", "KB", "MB", "GB"];
  let i = 0;
  let v = bytes;
  while (v >= 1024 && i < units.length - 1) {
    v /= 1024;
    i++;
  }
  return `${v.toFixed(v >= 10 || i === 0 ? 0 : 1)} ${units[i]}`;
}

function escapeHtml(str = "") {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderStatus() {
  const pill = $("#conn-pill");
  const txt = $("#conn-text");
  const sub = $("#status-sub");

  if (state.health?.ok) {
    pill.className = "status-pill online";
    txt.textContent = "Connected";
    sub.textContent = state.health.drive_connected
      ? `Synced · ${state.health.bridge_folder_name || "Antigravity_Creative_Bridge"}`
      : "Companion online (set Drive folder)";
  } else {
    pill.className = "status-pill offline";
    txt.textContent = "Extension-Only";
    sub.textContent = "Run Install.bat for auto-sync";
  }

  const s = state.settings || {};
  $("#toggle-auto-top").checked = s.autoCapture !== false;
  $("#cfg-url").value = s.companionUrl || "http://127.0.0.1:48921";
  $("#cfg-token").value = s.token || "";
  $("#cfg-auto").checked = s.autoCapture !== false;
  $("#cfg-flow").checked = s.captureFlow !== false;
  $("#cfg-sb").checked = s.captureStoryblocks !== false;
  $("#cfg-env").checked = s.captureEnvato !== false;
  $("#cfg-art").checked = s.captureArtlist !== false;
  $("#cfg-ma").checked = s.captureMotionArray !== false;
  $("#cfg-ist").checked = s.captureIstock !== false;
  $("#diag-text").textContent = state.health?.ok
    ? `Companion v${state.health.version || "1.3.0"} online · Drive path: ${state.health.drive_path || "configured"}`
    : `Local companion not reachable (${state.health?.error || "not started"}). Manual Prompt Fill & Drive links still work!`;
}

function renderFlowJobs() {
  const container = $("#flow-list");
  const flowJobs = (state.jobs || []).filter(
    (j) => j.provider === "flow" && j.status !== "done" && j.status !== "dismissed"
  );
  $("#badge-flow").textContent = String(flowJobs.length);

  if (!flowJobs.length) {
    container.innerHTML = `
      <div class="empty-state">
        No queued Google Flow shots yet.<br /><br />
        Ask Antigravity for a <strong>Google Flow</strong> shot — it will appear here with 1-click Prompt Fill &amp; auto-sync when you download!
      </div>`;
    return;
  }

  container.innerHTML = flowJobs
    .map((j) => {
      const isActive = state.activeJobByProvider?.flow === j.job_id;
      const refs = Array.isArray(j.reference_files) ? j.reference_files : [];
      return `
        <div class="card ${isActive ? "active-job" : ""}" data-job-id="${escapeHtml(j.job_id)}">
          <div class="meta-row">
            <span class="chip mint">${escapeHtml(j.model || "Veo 3.1")}</span>
            <span class="chip">${escapeHtml(j.aspect_ratio || "16:9")}</span>
            ${j.duration ? `<span class="chip">${escapeHtml(j.duration)}</span>` : ""}
            <span class="chip">${escapeHtml(j.shot_id || j.job_id)}</span>
          </div>
          <h3>${escapeHtml(j.title || j.shot_id || "Flow Shot")}</h3>
          <div class="prompt-box">${escapeHtml(j.prompt || "")}</div>
          ${j.notes ? `<div class="notes-text"><strong>Notes:</strong> ${escapeHtml(j.notes)}</div>` : ""}
          ${
            refs.length
              ? `<div class="notes-text"><strong>Reference Keyframes (${refs.length}):</strong> ${refs
                  .map((r) => escapeHtml(r.filename))
                  .join(", ")}</div>`
              : ""
          }
          <div class="row">
            <button class="btn primary small" data-action="fill-flow" data-id="${escapeHtml(j.job_id)}">
              Fill Prompt in Flow
            </button>
            <button class="btn small" data-action="copy-prompt" data-id="${escapeHtml(j.job_id)}">
              Copy
            </button>
            ${
              refs.length
                ? `<button class="btn small" data-action="open-refs" data-id="${escapeHtml(j.job_id)}">Open Ref Folder</button>`
                : ""
            }
            <button class="btn ghost small" data-action="mark-done" data-id="${escapeHtml(j.job_id)}">Done ✓</button>
          </div>
        </div>
      `;
    })
    .join("");
}

function renderStockJobs() {
  const container = $("#stock-list");
  const stockJobs = (state.jobs || []).filter(
    (j) =>
      (j.provider === "storyblocks" ||
        j.provider === "envato" ||
        j.provider === "artlist" ||
        j.provider === "motionarray" ||
        j.provider === "istock") &&
      j.status !== "done" &&
      j.status !== "dismissed"
  );
  $("#badge-stock").textContent = String(stockJobs.length);

  if (!stockJobs.length) {
    container.innerHTML = `
      <div class="empty-state">
        No queued iStock / Motion Array / Artlist / Envato / Storyblocks browser jobs.<br /><br />
        Browse any site normally — click <strong>Scan Tab → AG</strong> for Antigravity to review results, or click <strong>Download</strong> on any photo, template, song, SFX, or clip to auto-sync it straight to Antigravity.
      </div>`;
    return;
  }

  container.innerHTML = stockJobs
    .map((j) => {
      const pCls =
        j.provider === "storyblocks"
          ? "sb"
          : j.provider === "motionarray"
          ? "ma"
          : j.provider === "istock"
          ? "ist"
          : j.provider === "artlist"
          ? "art"
          : "env";
      const picks = Array.isArray(j.picks) ? j.picks : [];
      const picksHtml = picks
        .map(
          (p) => `
          <div class="pick-item">
            <span>★ ${escapeHtml(p.note || "Antigravity Pick")}</span>
            <button class="btn primary small" data-action="open-url" data-url="${escapeHtml(p.url)}" data-provider="${escapeHtml(j.provider)}" data-id="${escapeHtml(j.job_id)}">Open Pick</button>
          </div>`
        )
        .join("");

      return `
        <div class="card">
          <div class="meta-row">
            <span class="chip ${pCls}">${escapeHtml(j.provider.toUpperCase())}</span>
            ${j.category ? `<span class="chip">${escapeHtml(j.category)}</span>` : ""}
            ${j.project ? `<span class="chip">${escapeHtml(j.project)}</span>` : ""}
          </div>
          <h3>${escapeHtml(j.title || j.query || "Stock Search")}</h3>
          ${j.notes ? `<div class="notes-text">${escapeHtml(j.notes)}</div>` : ""}
          <div class="row">
            <button class="btn primary small" data-action="open-url" data-url="${escapeHtml(j.target_url)}" data-provider="${escapeHtml(j.provider)}" data-id="${escapeHtml(j.job_id)}">
              Open Search
            </button>
            <button class="btn small" data-action="scan-for-job" data-id="${escapeHtml(j.job_id)}">Scan Page → AG</button>
            ${
              picks.length
                ? `<button class="btn small" data-action="highlight-picks" data-id="${escapeHtml(j.job_id)}">Highlight ★</button>`
                : ""
            }
            <button class="btn ghost small" data-action="mark-done" data-id="${escapeHtml(j.job_id)}">Done ✓</button>
          </div>
          ${picksHtml}
        </div>
      `;
    })
    .join("");
}

function renderCaptures() {
  const container = $("#captures-list");
  const caps = state.recentCaptures || [];
  $("#badge-captures").textContent = String(caps.length);

  if (!caps.length) {
    container.innerHTML = `
      <div class="empty-state">
        No auto-captured downloads yet.<br />
        Download any photo/template/clip/audio on Google Flow, iStock, Motion Array, Artlist, Envato, or Storyblocks and it will automatically sync here!
      </div>`;
  } else {
    container.innerHTML = caps
      .slice(0, 15)
      .map((c) => {
        const synced = c.status === "synced";
        const driveUrl = state.settings?.driveInboxUrls?.[c.provider] || state.settings?.driveInboxUrls?.root;
        return `
          <div class="card">
            <div class="row between">
              <span class="chip ${synced ? "mint" : ""}">${escapeHtml((c.provider || "file").toUpperCase())} · ${synced ? "SYNCED ✓" : "LOCAL ONLY"}</span>
              <span class="muted small">${escapeHtml(formatBytes(c.size_bytes))}</span>
            </div>
            <div style="font-weight: 600; margin-top: 6px; word-break: break-all;">${escapeHtml(c.filename || "asset")}</div>
            ${c.job_id ? `<div class="muted small">Job: ${escapeHtml(c.job_id)}</div>` : ""}
            ${
              !synced
                ? `<div class="row" style="margin-top: 8px;">
                     ${c.download_id ? `<button class="btn small" data-action="reveal-dl" data-dl-id="${c.download_id}">Show File</button>` : ""}
                     <button class="btn primary small" data-action="open-url" data-url="${escapeHtml(driveUrl)}">Upload to Drive Inbox</button>
                   </div>`
                : ""
            }
          </div>
        `;
      })
      .join("");
  }

  const dlContainer = $("#downloads-list");
  const dls = state.recentDownloads || [];
  if (!dls.length) {
    dlContainer.innerHTML = `<div class="muted small">No recent completed Chrome downloads found.</div>`;
  } else {
    dlContainer.innerHTML = dls
      .slice(0, 8)
      .map(
        (d) => `
        <div class="card" style="padding: 9px 10px;">
          <div class="row between">
            <div style="font-weight: 600; max-width: 190px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${escapeHtml(d.basename)}">${escapeHtml(d.basename)}</div>
            <span class="muted small">${escapeHtml(formatBytes(d.fileSize))}</span>
          </div>
          <div class="row" style="margin-top: 6px;">
            <button class="btn small" data-action="push-dl" data-dl-id="${d.id}" data-provider="istock">→ iStock</button>
            <button class="btn small" data-action="push-dl" data-dl-id="${d.id}" data-provider="motionarray">→ MA</button>
            <button class="btn small" data-action="push-dl" data-dl-id="${d.id}" data-provider="flow">→ Flow</button>
            <button class="btn small" data-action="push-dl" data-dl-id="${d.id}" data-provider="artlist">→ Artlist</button>
            <button class="btn small" data-action="push-dl" data-dl-id="${d.id}" data-provider="envato">→ Envato</button>
            <button class="btn small" data-action="push-dl" data-dl-id="${d.id}" data-provider="storyblocks">→ SB</button>
          </div>
        </div>`
      )
      .join("");
  }
}

function renderAll() {
  renderStatus();
  renderFlowJobs();
  renderStockJobs();
  renderCaptures();
}

async function loadState(forceRefresh = false) {
  if (forceRefresh) {
    await sendBg({ type: "REFRESH_JOBS" });
  }
  const resp = await sendBg({ type: "GET_STATE" });
  if (resp?.ok) {
    state.settings = resp.settings || {};
    state.health = resp.health || { ok: false };
    state.jobs = resp.jobs || [];
    state.recentCaptures = resp.recentCaptures || [];
    state.activeJobByProvider = resp.activeJobByProvider || {};
  }
  const dls = await sendBg({ type: "LIST_RECENT_CHROME_DOWNLOADS" });
  if (dls?.ok) state.recentDownloads = dls.downloads || [];
  renderAll();
}

// Tab switching
document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    $(`#tab-${btn.dataset.tab}`).classList.add("active");
  });
});

// Quick launch buttons
document.querySelectorAll(".launch-btn[data-url]").forEach((btn) => {
  btn.addEventListener("click", () => {
    chrome.tabs.create({ url: btn.dataset.url, active: true });
  });
});

$("#btn-open-drive").addEventListener("click", () => {
  const url = state.settings?.driveInboxUrls?.root || "https://drive.google.com/drive/folders/1a2YKkci8zHWS09gUYJ846FuPe7cwpSfN";
  chrome.tabs.create({ url, active: true });
});

$("#btn-refresh").addEventListener("click", async () => {
  await loadState(true);
  showBanner(state.health?.ok ? "Synced with Antigravity Companion!" : "Refreshed (Local Companion offline).");
});

$("#btn-toggle-import").addEventListener("click", () => $("#import-box").classList.toggle("hidden"));
$("#btn-cancel-import").addEventListener("click", () => $("#import-box").classList.add("hidden"));
$("#btn-do-import").addEventListener("click", async () => {
  const raw = $("#import-json").value.trim();
  if (!raw) return;
  const resp = await sendBg({ type: "IMPORT_OFFLINE_JOB", job: raw });
  if (resp?.ok) {
    $("#import-json").value = "";
    $("#import-box").classList.add("hidden");
    await loadState(false);
    showBanner("Added job to queue!");
  } else {
    showBanner(`Import failed: ${resp?.error || "Invalid JSON"}`, "err");
  }
});

$("#btn-scan-tab").addEventListener("click", async () => {
  const resp = await sendBg({ type: "SCAN_ACTIVE_TAB" });
  if (resp?.ok) {
    const count = resp.items?.length || 0;
    if (resp.synced) {
      showBanner(`Sent ${count} visible items to Antigravity (job: ${resp.jobId})!`);
    } else {
      await navigator.clipboard.writeText(JSON.stringify(resp.items || [], null, 2)).catch(() => {});
      showBanner(`Scanned ${count} items & copied JSON to clipboard (Companion offline).`, "warn");
    }
  } else {
    showBanner(resp?.error || "Could not scan active tab.", "err");
  }
});

$("#toggle-auto-top").addEventListener("change", async (e) => {
  await sendBg({ type: "UPDATE_SETTINGS", settings: { autoCapture: e.target.checked } });
  await loadState(false);
});

$("#btn-reload-downloads").addEventListener("click", () => loadState(false));

$("#btn-save-settings").addEventListener("click", async () => {
  const resp = await sendBg({
    type: "UPDATE_SETTINGS",
    settings: {
      companionUrl: $("#cfg-url").value.trim() || "http://127.0.0.1:48921",
      token: $("#cfg-token").value.trim(),
      autoCapture: $("#cfg-auto").checked,
      captureFlow: $("#cfg-flow").checked,
      captureStoryblocks: $("#cfg-sb").checked,
      captureEnvato: $("#cfg-env").checked,
      captureArtlist: $("#cfg-art").checked,
      captureMotionArray: $("#cfg-ma").checked,
      captureIstock: $("#cfg-ist").checked,
    },
  });
  await loadState(false);
  if (resp?.health?.ok) {
    showBanner("Settings saved — Companion connected!");
  } else {
    showBanner(`Saved, but Companion offline: ${resp?.health?.error || "run Install.bat"}`, "warn");
  }
});

// Delegated card actions
document.addEventListener("click", async (e) => {
  const btn = e.target.closest("[data-action]");
  if (!btn) return;
  const action = btn.dataset.action;
  const jobId = btn.dataset.id;
  const job = (state.jobs || []).find((j) => j.job_id === jobId);

  if (action === "fill-flow" && job) {
    await navigator.clipboard.writeText(job.prompt || "").catch(() => {});
    const resp = await sendBg({
      type: "FILL_FLOW_PROMPT",
      jobId: job.job_id,
      prompt: job.prompt,
      model: job.model,
      aspect_ratio: job.aspect_ratio,
      targetUrl: job.target_url,
      title: job.title,
    });
    if (resp?.ok) {
      showBanner(resp.note || "Prompt filled in Google Flow! Click Generate, then Download to auto-sync.");
      await loadState(false);
    } else {
      showBanner(`Prompt copied! Open flow.google.com and press Ctrl+V (${resp?.error || ""})`, "warn");
    }
  } else if (action === "copy-prompt" && job) {
    await navigator.clipboard.writeText(job.prompt || "");
    await sendBg({ type: "SET_ACTIVE_JOB", provider: "flow", jobId: job.job_id });
    showBanner("Prompt copied to clipboard & linked to next Flow download!");
  } else if (action === "open-refs" && job) {
    const resp = await sendBg({ type: "OPEN_REF_FOLDER", jobId: job.job_id });
    if (resp?.ok) {
      showBanner("Opened Reference Keyframes folder in Windows Explorer!");
    } else {
      showBanner(`Could not open folder: ${resp?.error || "Companion offline"}`, "warn");
    }
  } else if (action === "mark-done" && jobId) {
    await sendBg({ type: "MARK_JOB_DONE", jobId, status: "done" });
    await loadState(false);
    showBanner("Marked job done!");
  } else if (action === "open-url") {
    await sendBg({
      type: "OPEN_JOB_URL",
      url: btn.dataset.url,
      provider: btn.dataset.provider || "",
      jobId: jobId || "",
    });
  } else if (action === "scan-for-job" && jobId) {
    const resp = await sendBg({ type: "SCAN_ACTIVE_TAB", jobId });
    if (resp?.ok) {
      showBanner(`Sent ${resp.items?.length || 0} visible results for ${jobId} to Antigravity!`);
    } else {
      showBanner(resp?.error || "Open the search tab first.", "err");
    }
  } else if (action === "highlight-picks" && job) {
    const resp = await sendBg({ type: "HIGHLIGHT_PICKS", picks: job.picks || [] });
    if (resp?.ok) {
      showBanner(`Highlighted ${resp.highlighted || 0} pick(s) on the open page!`);
    } else {
      showBanner(resp?.error || "Open the Storyblocks/Envato tab first.", "warn");
    }
  } else if (action === "push-dl") {
    const resp = await sendBg({
      type: "MANUAL_CAPTURE_DOWNLOAD",
      downloadId: btn.dataset.dlId,
      provider: btn.dataset.provider,
    });
    await loadState(false);
    if (resp?.ok) {
      showBanner(`Synced to Antigravity (${btn.dataset.provider})!`);
    } else {
      showBanner(`Companion offline — click 'Upload to Drive Inbox' (${resp?.error || ""})`, "warn");
    }
  } else if (action === "reveal-dl") {
    await sendBg({ type: "SHOW_DOWNLOAD_IN_FOLDER", downloadId: btn.dataset.dlId });
  }
});

// Live auto-refresh every 4 seconds while Side Panel is open
loadState(true);
setInterval(() => loadState(true), 4000);
