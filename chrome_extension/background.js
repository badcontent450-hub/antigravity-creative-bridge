/**
 * Antigravity Creative Bridge — Manifest V3 Background Service Worker
 * - Syncs queued jobs from local Windows Companion (http://127.0.0.1:48921).
 * - Automatically detects completed Chrome downloads from Google Flow, Storyblocks,
 *   and Envato Elements and routes them to Antigravity's Google Drive inbox via Companion.
 * - Opens Side Panel on toolbar click and maintains live badge count.
 */

const DEFAULT_SETTINGS = {
  companionUrl: "http://127.0.0.1:48921",
  token: "",
  autoCapture: true,
  captureFlow: true,
  captureStoryblocks: true,
  captureEnvato: true,
  captureArtlist: true,
  captureMotionArray: true,
  captureIstock: true,
  driveInboxUrls: {
    root: "https://drive.google.com/drive/folders/1a2YKkci8zHWS09gUYJ846FuPe7cwpSfN",
    flow: "https://drive.google.com/drive/folders/1Jaxm-fiOsBvwM99H99HbSv4mhDppTJIC",
    storyblocks: "https://drive.google.com/drive/folders/1_Oo9eWzlsNPnMZFe0QxYvqICNncNsjm4",
    envato: "https://drive.google.com/drive/folders/1W6n4IUkg8bAKrdw9BfP5q_WjNbLbrElm",
    artlist: "https://drive.google.com/drive/folders/1abk3gf7n-E9buZ_VyoVooRCzsqnQqD6A",
    motionarray: "https://drive.google.com/drive/folders/1WBD214zzYjtNFhd_8k6BCzmSv2iodf6V",
    istock: "https://drive.google.com/drive/folders/15KUVEjIPdQD__ehTID58tgPxyn97OblK",
  },
};

const MEDIA_EXT_RE = /\.(mp4|mov|webm|mkv|avi|m4v|png|jpg|jpeg|webp|gif|tif|tiff|wav|mp3|m4a|aac|flac|ogg|zip|rar|7z|aep|mogrt|prproj|prfpset|ffx|dra|drfx|setting|fcpxml|motn|cube|look|otf|ttf|pdf|svg|eps|psd|ai)$/i;

let cachedBundledConfig = null;

async function loadBundledConfig() {
  if (cachedBundledConfig) return cachedBundledConfig;
  try {
    const resp = await fetch(chrome.runtime.getURL("bridge_config.json"));
    if (resp.ok) {
      cachedBundledConfig = await resp.json();
      return cachedBundledConfig;
    }
  } catch (_) {}
  return {};
}

async function getSettings() {
  const bundled = await loadBundledConfig();
  const stored = await chrome.storage.local.get(["settings"]);
  const s = stored.settings || {};
  return {
    ...DEFAULT_SETTINGS,
    companionUrl: s.companionUrl || bundled.companion_url || DEFAULT_SETTINGS.companionUrl,
    token: s.token || bundled.token || "",
    autoCapture: s.autoCapture !== undefined ? s.autoCapture : true,
    captureFlow: s.captureFlow !== undefined ? s.captureFlow : true,
    captureStoryblocks: s.captureStoryblocks !== undefined ? s.captureStoryblocks : true,
    captureEnvato: s.captureEnvato !== undefined ? s.captureEnvato : true,
    captureArtlist: s.captureArtlist !== undefined ? s.captureArtlist : true,
    captureMotionArray: s.captureMotionArray !== undefined ? s.captureMotionArray : true,
    captureIstock: s.captureIstock !== undefined ? s.captureIstock : true,
    driveInboxUrls: { ...DEFAULT_SETTINGS.driveInboxUrls, ...(bundled.drive_inbox_urls || {}) },
  };
}

async function companionFetch(path, options = {}) {
  const settings = await getSettings();
  const base = (settings.companionUrl || "http://127.0.0.1:48921").replace(/\/+$/, "");
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (settings.token) {
    headers["X-Bridge-Token"] = settings.token;
  }
  const resp = await fetch(`${base}${path}`, {
    ...options,
    headers,
  });
  const text = await resp.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch (_) {
    data = { raw: text };
  }
  if (!resp.ok) {
    throw new Error(data?.error || `Companion HTTP ${resp.status}`);
  }
  return data;
}

function detectProviderFromUrl(urlStr = "") {
  const u = (urlStr || "").toLowerCase();
  if (!u) return "";
  if (
    u.includes("flow.google.com") ||
    u.includes("labs.google") ||
    u.includes("aitestkitchen") ||
    u.startsWith("blob:https://flow.google.com") ||
    u.startsWith("blob:https://labs.google")
  ) {
    return "flow";
  }
  if (
    u.includes("storyblocks.com") ||
    u.includes("videoblocks.com") ||
    u.includes("audioblocks.com") ||
    u.includes("graphicstock.com") ||
    u.includes("dm0qx8t0i9gc9.cloudfront.net")
  ) {
    return "storyblocks";
  }
  if (
    u.includes("elements.envato.com") ||
    u.includes("app.envato.com") ||
    u.includes("envatousercontent.com") ||
    u.includes("envato-shoebox")
  ) {
    return "envato";
  }
  if (
    u.includes("motionarray.com") ||
    u.includes("cms-artifacts.motionarray") ||
    u.includes("motionarray.imgix.net") ||
    u.includes("production-ma-files.s3")
  ) {
    return "motionarray";
  }
  if (
    u.includes("istockphoto.com") ||
    u.includes("delivery.gettyimages.com") ||
    u.includes("media.gettyimages.com")
  ) {
    return "istock";
  }
  if (
    u.includes("artlist.io") ||
    u.includes("artgrid.io") ||
    u.includes("artlist-dev") ||
    u.includes("cms-artifacts.artlist")
  ) {
    return "artlist";
  }
  return "";
}

async function getLastProviderContext() {
  const res = await chrome.storage.session.get(["lastProviderContext", "activeJobByProvider"]);
  return {
    last: res.lastProviderContext || null,
    activeJobByProvider: res.activeJobByProvider || {},
  };
}

async function setLastProviderContext(ctx) {
  await chrome.storage.session.set({
    lastProviderContext: {
      ...ctx,
      timestamp: Date.now(),
    },
  });
}

async function getOfflineJobs() {
  const res = await chrome.storage.local.get(["offlineJobs"]);
  return Array.isArray(res.offlineJobs) ? res.offlineJobs : [];
}

async function addRecentCapture(entry) {
  const res = await chrome.storage.local.get(["recentCaptures"]);
  const list = Array.isArray(res.recentCaptures) ? res.recentCaptures : [];
  list.unshift({ ...entry, captured_at: new Date().toISOString() });
  await chrome.storage.local.set({ recentCaptures: list.slice(0, 40) });
}

async function updateBadge(jobs = []) {
  const openCount = jobs.filter((j) => j.status !== "done" && j.status !== "dismissed").length;
  await chrome.action.setBadgeBackgroundColor({ color: "#01F1AA" });
  await chrome.action.setBadgeTextColor?.({ color: "#071310" }).catch?.(() => {});
  await chrome.action.setBadgeText({ text: openCount > 0 ? String(openCount) : "" });
}

async function syncCompanionState(notifyNew = false) {
  let health = { ok: false, error: "Companion offline" };
  let remoteJobs = [];

  try {
    health = await companionFetch("/api/health", { method: "GET" });
    if (health.ok) {
      const jobsResp = await companionFetch("/api/jobs", { method: "GET" });
      remoteJobs = Array.isArray(jobsResp?.jobs) ? jobsResp.jobs : [];

      // Heartbeat extension presence back to Companion so Antigravity sees extension=online
      const activeTabs = await chrome.tabs.query({ active: true, lastFocusedWindow: true }).catch(() => []);
      const activeUrl = activeTabs?.[0]?.url || "";
      await companionFetch("/api/ping-context", {
        method: "POST",
        body: JSON.stringify({
          extension_version: chrome.runtime.getManifest().version,
          active_provider: detectProviderFromUrl(activeUrl) || "none",
          active_url: activeUrl.slice(0, 200),
        }),
      }).catch(() => {});
    }
  } catch (err) {
    health = { ok: false, error: String(err?.message || err) };
  }

  const offlineJobs = await getOfflineJobs();
  const seenIds = new Set(remoteJobs.map((j) => j.job_id));
  const mergedJobs = [...remoteJobs, ...offlineJobs.filter((j) => !seenIds.has(j.job_id))];

  // Notify user if brand-new queued job arrived from Antigravity
  if (notifyNew && mergedJobs.length > 0) {
    const prev = await chrome.storage.local.get(["knownJobIds"]);
    const known = new Set(Array.isArray(prev.knownJobIds) ? prev.knownJobIds : []);
    const newOnes = mergedJobs.filter(
      (j) => j.status !== "done" && j.status !== "dismissed" && !known.has(j.job_id)
    );
    if (newOnes.length > 0) {
      const first = newOnes[0];
      chrome.notifications.create(`ag_job_${first.job_id}`, {
        type: "basic",
        iconUrl: "icons/icon128.png",
        title: `New Antigravity Job (${(first.provider || "studio").toUpperCase()})`,
        message: first.title || first.prompt?.slice(0, 90) || first.query || "Open Side Panel to view.",
      });
    }
    await chrome.storage.local.set({ knownJobIds: mergedJobs.map((j) => j.job_id).slice(0, 200) });
  }

  await chrome.storage.local.set({
    companionHealth: health,
    cachedJobs: mergedJobs,
    lastSyncUtc: new Date().toISOString(),
  });
  await updateBadge(mergedJobs);
  return { health, jobs: mergedJobs };
}

async function resolveDownloadProvider(downloadItem) {
  const candidates = [downloadItem.url, downloadItem.finalUrl, downloadItem.referrer];
  for (const c of candidates) {
    const p = detectProviderFromUrl(c);
    if (p) return { provider: p, via: "url" };
  }

  // Fallback: check active tab or recently clicked provider tab within 90s for media/asset files
  const filename = downloadItem.filename || "";
  if (!MEDIA_EXT_RE.test(filename)) return { provider: "", via: "" };

  const activeTabs = await chrome.tabs.query({ active: true, lastFocusedWindow: true }).catch(() => []);
  const tabProv = detectProviderFromUrl(activeTabs?.[0]?.url || "");
  if (tabProv) {
    return {
      provider: tabProv,
      via: "active_tab",
      tabUrl: activeTabs[0].url,
      tabTitle: activeTabs[0].title,
    };
  }

  const { last } = await getLastProviderContext();
  if (last && last.provider && Date.now() - (last.timestamp || 0) < 90_000) {
    return {
      provider: last.provider,
      via: "recent_context",
      tabUrl: last.pageUrl,
      tabTitle: last.pageTitle,
    };
  }

  return { provider: "", via: "" };
}

async function captureDownloadItem(downloadItem, forcedProvider = "", forcedJobId = "") {
  const settings = await getSettings();
  const { last, activeJobByProvider } = await getLastProviderContext();

  let provider = forcedProvider;
  let tabUrl = "";
  let tabTitle = "";

  if (!provider) {
    const resolved = await resolveDownloadProvider(downloadItem);
    provider = resolved.provider;
    tabUrl = resolved.tabUrl || "";
    tabTitle = resolved.tabTitle || "";
  }
  if (!provider) return null;

  // Respect per-provider toggles on automatic capture
  if (!forcedProvider) {
    if (!settings.autoCapture) return null;
    if (provider === "flow" && !settings.captureFlow) return null;
    if (provider === "storyblocks" && !settings.captureStoryblocks) return null;
    if (provider === "envato" && !settings.captureEnvato) return null;
    if (provider === "artlist" && !settings.captureArtlist) return null;
    if (provider === "motionarray" && !settings.captureMotionArray) return null;
    if (provider === "istock" && !settings.captureIstock) return null;
  }

  const jobId = forcedJobId || activeJobByProvider[provider] || "";
  const pageUrl = tabUrl || (last?.provider === provider ? last.pageUrl : "") || downloadItem.referrer || "";
  const pageTitle = tabTitle || (last?.provider === provider ? last.pageTitle : "") || "";
  const prompt = provider === "flow" && last?.provider === "flow" ? last.lastPrompt || "" : "";

  const payload = {
    file_path: downloadItem.filename,
    provider,
    job_id: jobId,
    source_url: downloadItem.finalUrl || downloadItem.url || "",
    page_url: pageUrl,
    title: pageTitle,
    prompt,
    mime: downloadItem.mime || "",
    file_size: downloadItem.fileSize || 0,
  };

  const baseName = (downloadItem.filename || "").split(/[\\/]/).pop() || "asset";

  try {
    const resp = await companionFetch("/api/capture", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    const record = {
      status: "synced",
      provider,
      job_id: jobId,
      filename: baseName,
      file_path: downloadItem.filename,
      size_bytes: resp.size_bytes || downloadItem.fileSize || 0,
      sha256: resp.sha256 || "",
      synced_filename: resp.synced_filename || baseName,
      page_url: pageUrl,
      prompt,
    };
    await addRecentCapture(record);
    chrome.notifications.create(`ag_cap_${Date.now()}`, {
      type: "basic",
      iconUrl: "icons/icon128.png",
      title: `Synced to Antigravity (${provider.toUpperCase()})`,
      message: `${baseName} is now available in Antigravity!`,
    });
    return { ok: true, record };
  } catch (err) {
    const record = {
      status: "companion_offline",
      provider,
      job_id: jobId,
      filename: baseName,
      file_path: downloadItem.filename,
      download_id: downloadItem.id,
      size_bytes: downloadItem.fileSize || 0,
      error: String(err?.message || err),
      page_url: pageUrl,
      prompt,
    };
    await addRecentCapture(record);
    return { ok: false, record, error: record.error };
  }
}

// Watch completed Chrome downloads automatically
chrome.downloads.onChanged.addListener(async (delta) => {
  if (delta.state?.current !== "complete") return;
  try {
    const items = await chrome.downloads.search({ id: delta.id });
    if (items && items[0] && items[0].filename) {
      await captureDownloadItem(items[0]);
    }
  } catch (_) {}
});

// Setup on install / startup
async function initExtension() {
  try {
    await chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true });
  } catch (_) {}

  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({
      id: "ag-open-panel",
      title: "Open Antigravity Creative Bridge",
      contexts: ["page", "link", "image", "video", "audio"],
      documentUrlPatterns: [
        "https://flow.google.com/*",
        "https://labs.google/*",
        "https://*.storyblocks.com/*",
        "https://elements.envato.com/*",
        "https://artlist.io/*",
        "https://*.artlist.io/*",
        "https://motionarray.com/*",
        "https://*.motionarray.com/*",
        "https://istockphoto.com/*",
        "https://*.istockphoto.com/*",
      ],
    });
    chrome.contextMenus.create({
      id: "ag-send-link",
      title: "Save this item URL to Antigravity Bridge",
      contexts: ["page", "link"],
      documentUrlPatterns: [
        "https://flow.google.com/*",
        "https://labs.google/*",
        "https://*.storyblocks.com/*",
        "https://elements.envato.com/*",
        "https://artlist.io/*",
        "https://*.artlist.io/*",
        "https://motionarray.com/*",
        "https://*.motionarray.com/*",
        "https://istockphoto.com/*",
        "https://*.istockphoto.com/*",
      ],
    });
  });

  chrome.alarms.create("ag-poll-jobs", { periodInMinutes: 0.5 });
  await syncCompanionState(false);
}

chrome.runtime.onInstalled.addListener(() => {
  initExtension();
});

chrome.runtime.onStartup.addListener(() => {
  initExtension();
});

chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name === "ag-poll-jobs") {
    syncCompanionState(true);
  }
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === "ag-open-panel" && tab?.windowId) {
    chrome.sidePanel.open({ windowId: tab.windowId }).catch(() => {});
  } else if (info.menuItemId === "ag-send-link") {
    const targetUrl = info.linkUrl || info.pageUrl || tab?.url || "";
    const provider = detectProviderFromUrl(targetUrl) || "other";
    try {
      await companionFetch("/api/results", {
        method: "POST",
        body: JSON.stringify({
          job_id: `bookmark_${Date.now()}`,
          provider,
          page_url: targetUrl,
          page_title: tab?.title || targetUrl,
          items: [{ index: 1, provider, title: tab?.title || targetUrl, url: targetUrl }],
        }),
      });
      chrome.notifications.create(`ag_link_${Date.now()}`, {
        type: "basic",
        iconUrl: "icons/icon128.png",
        title: "Saved to Antigravity",
        message: targetUrl,
      });
    } catch (_) {}
  }
});

// Unified Message Bus (Side Panel <-> Background <-> Content Scripts)
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  (async () => {
    try {
      switch (msg?.type) {
        case "OPEN_SIDE_PANEL": {
          const winId = sender?.tab?.windowId;
          if (winId) {
            await chrome.sidePanel.open({ windowId: winId });
          }
          sendResponse({ ok: true });
          break;
        }

        case "REPORT_PAGE_CONTEXT": {
          await setLastProviderContext({
            provider: msg.provider,
            pageUrl: msg.pageUrl,
            pageTitle: msg.pageTitle,
            lastPrompt: msg.lastPrompt || "",
          });
          sendResponse({ ok: true });
          break;
        }

        case "GET_STATE": {
          const settings = await getSettings();
          const stored = await chrome.storage.local.get(["companionHealth", "cachedJobs", "recentCaptures", "lastSyncUtc"]);
          const ctx = await getLastProviderContext();
          sendResponse({
            ok: true,
            settings,
            health: stored.companionHealth || { ok: false },
            jobs: stored.cachedJobs || [],
            recentCaptures: stored.recentCaptures || [],
            lastSyncUtc: stored.lastSyncUtc || "",
            activeJobByProvider: ctx.activeJobByProvider || {},
          });
          break;
        }

        case "REFRESH_JOBS": {
          const res = await syncCompanionState(false);
          sendResponse({ ok: true, ...res });
          break;
        }

        case "UPDATE_SETTINGS": {
          const current = await getSettings();
          const updated = { ...current, ...(msg.settings || {}) };
          await chrome.storage.local.set({ settings: updated });
          const res = await syncCompanionState(false);
          sendResponse({ ok: true, settings: updated, ...res });
          break;
        }

        case "SET_ACTIVE_JOB": {
          const { activeJobByProvider } = await getLastProviderContext();
          activeJobByProvider[msg.provider] = msg.jobId || "";
          await chrome.storage.session.set({ activeJobByProvider });
          sendResponse({ ok: true, activeJobByProvider });
          break;
        }

        case "FILL_FLOW_PROMPT": {
          const { activeJobByProvider } = await getLastProviderContext();
          if (msg.jobId) {
            activeJobByProvider.flow = msg.jobId;
            await chrome.storage.session.set({ activeJobByProvider });
          }
          await setLastProviderContext({
            provider: "flow",
            pageUrl: msg.targetUrl || "https://flow.google.com/",
            pageTitle: msg.title || "Google Flow",
            lastPrompt: msg.prompt || "",
          });

          const flowTabs = await chrome.tabs.query({ url: ["https://flow.google.com/*", "https://labs.google/*"] });
          let targetTab = flowTabs.find((t) => t.active) || flowTabs[0];
          if (!targetTab) {
            targetTab = await chrome.tabs.create({ url: msg.targetUrl || "https://flow.google.com/", active: true });
            sendResponse({
              ok: true,
              openedNewTab: true,
              note: "Opened Google Flow! Once your project loads, click 'Fill Prompt' again (or press Ctrl+V).",
            });
            return;
          }
          await chrome.tabs.update(targetTab.id, { active: true });
          await chrome.windows.update(targetTab.windowId, { focused: true }).catch(() => {});

          const resp = await chrome.tabs.sendMessage(targetTab.id, {
            type: "FILL_FLOW_PROMPT",
            prompt: msg.prompt,
            model: msg.model,
            aspect_ratio: msg.aspect_ratio,
          });
          sendResponse(resp || { ok: true });
          break;
        }

        case "OPEN_JOB_URL": {
          if (msg.provider && msg.jobId) {
            const { activeJobByProvider } = await getLastProviderContext();
            activeJobByProvider[msg.provider] = msg.jobId;
            await chrome.storage.session.set({ activeJobByProvider });
          }
          const tab = await chrome.tabs.create({ url: msg.url, active: true });
          sendResponse({ ok: true, tabId: tab.id });
          break;
        }

        case "OPEN_REF_FOLDER": {
          const resp = await companionFetch("/api/open-ref-folder", {
            method: "POST",
            body: JSON.stringify({ job_id: msg.jobId }),
          });
          sendResponse({ ok: true, ...resp });
          break;
        }

        case "MARK_JOB_DONE": {
          // Remove from offline jobs if present
          const offline = await getOfflineJobs();
          await chrome.storage.local.set({ offlineJobs: offline.filter((j) => j.job_id !== msg.jobId) });
          try {
            await companionFetch("/api/jobs/complete", {
              method: "POST",
              body: JSON.stringify({ job_id: msg.jobId, status: msg.status || "done" }),
            });
          } catch (_) {}
          const res = await syncCompanionState(false);
          sendResponse({ ok: true, ...res });
          break;
        }

        case "IMPORT_OFFLINE_JOB": {
          const parsed = typeof msg.job === "string" ? JSON.parse(msg.job) : msg.job;
          const jobObj = parsed.job || parsed;
          if (!jobObj || !jobObj.provider) throw new Error("Invalid job JSON (missing 'provider').");
          if (!jobObj.job_id) jobObj.job_id = `manual_${Date.now()}`;
          const offline = await getOfflineJobs();
          const next = [jobObj, ...offline.filter((j) => j.job_id !== jobObj.job_id)];
          await chrome.storage.local.set({ offlineJobs: next });
          const res = await syncCompanionState(false);
          sendResponse({ ok: true, ...res });
          break;
        }

        case "SCAN_ACTIVE_TAB": {
          const tabs = await chrome.tabs.query({ active: true, lastFocusedWindow: true });
          const tab = tabs[0];
          if (!tab) throw new Error("No active browser tab found.");
          const prov = detectProviderFromUrl(tab.url || "");
          if (
            prov !== "storyblocks" &&
            prov !== "envato" &&
            prov !== "artlist" &&
            prov !== "motionarray" &&
            prov !== "istock"
          ) {
            throw new Error("Open an iStock, Motion Array, Artlist, Envato Elements, or Storyblocks tab first.");
          }
          const scan = await chrome.tabs.sendMessage(tab.id, { type: "SCAN_VISIBLE_ITEMS", limit: 24 });
          const { activeJobByProvider } = await getLastProviderContext();
          const jobId = msg.jobId || activeJobByProvider[prov] || `scan_${prov}_${Date.now()}`;
          let synced = false;
          try {
            await companionFetch("/api/results", {
              method: "POST",
              body: JSON.stringify({
                job_id: jobId,
                provider: prov,
                page_url: scan.pageUrl,
                page_title: scan.pageTitle,
                items: scan.items || [],
              }),
            });
            synced = true;
          } catch (_) {}
          sendResponse({ ok: true, synced, jobId, ...scan });
          break;
        }

        case "SEND_SCAN_RESULTS": {
          const { activeJobByProvider } = await getLastProviderContext();
          const jobId = msg.jobId || activeJobByProvider[msg.provider] || `scan_${msg.provider}_${Date.now()}`;
          await companionFetch("/api/results", {
            method: "POST",
            body: JSON.stringify({
              job_id: jobId,
              provider: msg.provider,
              page_url: msg.pageUrl,
              page_title: msg.pageTitle,
              items: msg.items || [],
            }),
          });
          sendResponse({ ok: true, jobId, count: (msg.items || []).length });
          break;
        }

        case "HIGHLIGHT_PICKS": {
          const tabs = await chrome.tabs.query({ active: true, lastFocusedWindow: true });
          const tab = tabs[0];
          if (!tab) throw new Error("No active tab.");
          const resp = await chrome.tabs.sendMessage(tab.id, { type: "HIGHLIGHT_PICKS", picks: msg.picks || [] });
          sendResponse(resp || { ok: true });
          break;
        }

        case "LIST_RECENT_CHROME_DOWNLOADS": {
          const items = await chrome.downloads.search({
            state: "complete",
            orderBy: ["-startTime"],
            limit: 15,
          });
          sendResponse({
            ok: true,
            downloads: items
              .filter((d) => d.filename)
              .map((d) => ({
                id: d.id,
                filename: d.filename,
                basename: d.filename.split(/[\\/]/).pop(),
                fileSize: d.fileSize || 0,
                mime: d.mime || "",
                url: d.finalUrl || d.url || "",
                referrer: d.referrer || "",
                endTime: d.endTime || d.startTime || "",
                detectedProvider: detectProviderFromUrl(d.finalUrl || d.url || d.referrer) || "other",
              })),
          });
          break;
        }

        case "MANUAL_CAPTURE_DOWNLOAD": {
          const items = await chrome.downloads.search({ id: Number(msg.downloadId) });
          if (!items || !items[0]) throw new Error("Download item not found.");
          const res = await captureDownloadItem(items[0], msg.provider || "other", msg.jobId || "");
          sendResponse(res || { ok: false, error: "Capture failed" });
          break;
        }

        case "SHOW_DOWNLOAD_IN_FOLDER": {
          chrome.downloads.show(Number(msg.downloadId));
          sendResponse({ ok: true });
          break;
        }

        default:
          sendResponse({ ok: false, error: `Unknown message type: ${msg?.type}` });
      }
    } catch (err) {
      sendResponse({ ok: false, error: String(err?.message || err) });
    }
  })();
  return true;
});
