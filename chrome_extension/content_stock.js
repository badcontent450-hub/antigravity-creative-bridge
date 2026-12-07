/**
 * Antigravity Creative Bridge — Storyblocks & Envato Elements Content Script
 * Runs visibly inside storyblocks.com and elements.envato.com.
 * - User-triggered visible card scan -> sends titles, URLs & preview thumbs to Antigravity.
 * - Highlights Antigravity's chosen stock pick(s) right on the page so you can download/license in 1 click.
 * - Tracks currently viewed/clicked item metadata so completed downloads carry exact license/source URLs.
 */
(() => {
  if (window.__AG_STOCK_BRIDGE_LOADED__) return;
  window.__AG_STOCK_BRIDGE_LOADED__ = true;

  const host = window.location.hostname.toLowerCase();
  const provider = host.includes("storyblocks")
    ? "storyblocks"
    : host.includes("motionarray")
    ? "motionarray"
    : host.includes("istockphoto")
    ? "istock"
    : host.includes("artlist")
    ? "artlist"
    : "envato";
  let lastClickedItem = { url: window.location.href, title: document.title };
  let toastTimer = null;

  function showToast(msg, durationMs = 4200) {
    let el = document.getElementById("ag-bridge-toast");
    if (!el) {
      el = document.createElement("div");
      el.id = "ag-bridge-toast";
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.classList.add("ag-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("ag-visible"), durationMs);
  }

  function cleanUrl(href) {
    try {
      const u = new URL(href, window.location.origin);
      return `${u.origin}${u.pathname}`;
    } catch (_) {
      return href || "";
    }
  }

  function isStockItemHref(href) {
    if (!href) return false;
    try {
      const u = new URL(href, window.location.origin);
      const p = u.pathname;
      if (provider === "storyblocks") {
        return /\/(video|audio|images)\/stock\/[^/]+/i.test(p);
      }
      if (provider === "artlist") {
        return /\/(royalty-free-music\/song|sfx\/track|stock-footage\/clip|video-templates\/[^/]+|luts\/[^/]+)\/[^/]+/i.test(p);
      }
      if (provider === "motionarray") {
        // Motion Array item pages: /<category>/<slug>-<numeric-id>/
        return /^\/(stock-video|stock-motion-graphics|after-effects-templates|after-effects-presets|premiere-pro-templates|premiere-pro-presets|motion-graphics-templates|premiere-rush-templates|davinci-resolve-templates|davinci-resolve-macros|final-cut-pro-templates|royalty-free-music|sound-effects|stock-photos|graphics|luts|plugins|fonts)\/[^/]+-\d{3,}\/?$/i.test(p);
      }
      if (provider === "istock") {
        // iStock item pages (English + localized prefixes): /photo/<slug>-gm<id>-<id>
        return /^\/(?:[a-z]{2}(?:-[a-z]{2})?\/)?(photo|video|vector|illustration|foto|vektor|ilustracion)\/[^/]+-gm\d+-\d+\/?$/i.test(p);
      }
      // Envato Elements item pages end in -<6-8 uppercase alphanumeric ID>, e.g. /melting-glacier-VW7Q9EV
      if (provider === "envato") {
        if (/^\/(stock-video|video-templates|audio|sound-effects|photos|graphics|fonts|3d|all-items|search|pricing|learn|account|my-downloads)/i.test(p)) {
          return false;
        }
        return /-[A-Z0-9]{5,10}\/?$/.test(p);
      }
    } catch (_) {
      return false;
    }
    return false;
  }

  function extractThumbFromContainer(container) {
    if (!container) return "";
    const img = container.querySelector("img[src]");
    if (img && img.src && !img.src.startsWith("data:")) return img.src;
    const vid = container.querySelector("video[poster]");
    if (vid && vid.poster) return vid.poster;
    const bgEl = container.querySelector('[style*="background-image"]');
    if (bgEl) {
      const m = (bgEl.getAttribute("style") || "").match(/url\(["']?(https?:[^"')]+)["']?\)/i);
      if (m) return m[1];
    }
    return "";
  }

  function extractCardContainer(anchor) {
    let cur = anchor;
    for (let depth = 0; depth < 6 && cur && cur.parentElement; depth++) {
      const tag = cur.tagName.toLowerCase();
      if (tag === "article" || tag === "li") return cur;
      const role = (cur.getAttribute("role") || "").toLowerCase();
      if (role === "listitem" || role === "article") return cur;
      const cls = String(cur.className || "").toLowerCase();
      if (/card|item|tile|result|asset|clip/.test(cls) && cur.querySelector("img, video")) {
        return cur;
      }
      cur = cur.parentElement;
    }
    return anchor.parentElement || anchor;
  }

  function scanVisibleItems(limit = 24) {
    const anchors = Array.from(document.querySelectorAll("a[href]"));
    const seen = new Set();
    const items = [];

    for (const a of anchors) {
      if (!isStockItemHref(a.href)) continue;
      const url = cleanUrl(a.href);
      if (!url || seen.has(url)) continue;

      const card = extractCardContainer(a);
      const rect = card.getBoundingClientRect();
      if (rect.width < 30 || rect.height < 20) continue;

      const img = card.querySelector("img");
      const rawTitle =
        a.getAttribute("title") ||
        a.getAttribute("aria-label") ||
        img?.getAttribute("alt") ||
        a.textContent ||
        card.querySelector("h1, h2, h3, h4")?.textContent ||
        "";
      const title = rawTitle.replace(/\s+/g, " ").trim().slice(0, 140) || url.split("/").pop();
      const cardText = (card.textContent || "").replace(/\s+/g, " ");
      const durMatch = cardText.match(/\b\d{1,2}:\d{2}\b/);
      const resMatch = cardText.match(/\b(4K|UHD|HD|1080p|2K|60\s?fps|30\s?fps)\b/i);

      seen.add(url);
      items.push({
        index: items.length + 1,
        provider,
        title,
        url,
        thumbnail: extractThumbFromContainer(card),
        duration: durMatch ? durMatch[0] : "",
        badge: resMatch ? resMatch[0].toUpperCase() : "",
      });

      if (items.length >= limit) break;
    }
    return items;
  }

  function highlightPicks(picks = []) {
    // Clear previous highlights
    document.querySelectorAll(".ag-pick-highlight").forEach((el) => el.classList.remove("ag-pick-highlight"));
    document.querySelectorAll(".ag-pick-badge").forEach((el) => el.remove());

    if (!picks.length) return 0;
    const normalizedTargets = picks.map((p) => {
      const u = typeof p === "string" ? p : p.url || "";
      const cleaned = cleanUrl(u).toLowerCase();
      const slug = cleaned.split("/").filter(Boolean).pop() || "";
      return { cleaned, slug, note: (typeof p === "object" && p.note) || "ANTIGRAVITY PICK" };
    });

    const anchors = Array.from(document.querySelectorAll("a[href]"));
    const highlightedCards = new Set();
    let firstCard = null;

    for (const a of anchors) {
      const cleanedHref = cleanUrl(a.href).toLowerCase();
      const match = normalizedTargets.find(
        (t) => (t.cleaned && cleanedHref === t.cleaned) || (t.slug && t.slug.length > 6 && cleanedHref.endsWith(t.slug))
      );
      if (!match) continue;

      const card = extractCardContainer(a);
      if (!card || highlightedCards.has(card)) continue;
      highlightedCards.add(card);

      card.classList.add("ag-pick-highlight");
      const badge = document.createElement("div");
      badge.className = "ag-pick-badge";
      badge.textContent = `★ ${match.note.slice(0, 28).toUpperCase()}`;
      card.appendChild(badge);
      if (!firstCard) firstCard = card;
    }

    if (firstCard) {
      firstCard.scrollIntoView({ behavior: "smooth", block: "center" });
      showToast(`Highlighted ${highlightedCards.size} Antigravity pick(s) on this page! Click Download to auto-sync.`);
    } else {
      showToast("Antigravity pick not on this page — click 'Open Pick' in the Side Panel to jump straight to it.");
    }
    return highlightedCards.size;
  }

  function reportContext(overrideItem = null) {
    if (overrideItem) lastClickedItem = overrideItem;
    chrome.runtime.sendMessage(
      {
        type: "REPORT_PAGE_CONTEXT",
        provider,
        pageUrl: lastClickedItem.url || window.location.href,
        pageTitle: lastClickedItem.title || document.title,
        lastPrompt: "",
      },
      () => void chrome.runtime.lastError
    );
  }

  document.addEventListener(
    "click",
    (e) => {
      const anchor = e.target?.closest?.("a[href]");
      if (anchor && isStockItemHref(anchor.href)) {
        const title = (anchor.getAttribute("title") || anchor.getAttribute("aria-label") || anchor.textContent || document.title)
          .replace(/\s+/g, " ")
          .trim();
        reportContext({ url: cleanUrl(anchor.href), title });
      } else {
        reportContext({ url: window.location.href, title: document.title });
      }
    },
    true
  );

  function mountFloatingPill() {
    if (document.getElementById("ag-bridge-pill")) return;
    const label =
      provider === "storyblocks"
        ? "Storyblocks"
        : provider === "motionarray"
        ? "Motion Array"
        : provider === "istock"
        ? "iStock"
        : provider === "artlist"
        ? "Artlist"
        : "Envato";
    const pill = document.createElement("div");
    pill.id = "ag-bridge-pill";
    pill.innerHTML = `
      <span class="ag-dot" title="Antigravity Creative Bridge active"></span>
      <span class="ag-label">AG Bridge · ${label}</span>
      <button type="button" id="ag-scan-btn" title="Send visible search cards to Antigravity">Scan to AG</button>
      <button type="button" class="ag-primary" id="ag-open-panel">Queue</button>
      <button type="button" class="ag-close" id="ag-hide-pill" title="Hide pill">✕</button>
    `;
    document.body.appendChild(pill);

    pill.querySelector("#ag-scan-btn").addEventListener("click", () => {
      const items = scanVisibleItems(24);
      chrome.runtime.sendMessage(
        {
          type: "SEND_SCAN_RESULTS",
          provider,
          pageUrl: window.location.href,
          pageTitle: document.title,
          items,
        },
        (resp) => {
          void chrome.runtime.lastError;
          if (resp?.ok) {
            showToast(`Sent ${items.length} visible ${label} items to Antigravity!`);
          } else {
            showToast(`Scanned ${items.length} items (open Side Panel to view/copy or connect Companion).`);
          }
        }
      );
    });

    pill.querySelector("#ag-open-panel").addEventListener("click", () => {
      chrome.runtime.sendMessage({ type: "OPEN_SIDE_PANEL" }, () => void chrome.runtime.lastError);
    });

    pill.querySelector("#ag-hide-pill").addEventListener("click", () => {
      pill.style.display = "none";
    });
  }

  chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
    if (msg?.type === "SCAN_VISIBLE_ITEMS") {
      const items = scanVisibleItems(msg.limit || 24);
      sendResponse({
        ok: true,
        provider,
        pageUrl: window.location.href,
        pageTitle: document.title,
        items,
      });
      return true;
    }

    if (msg?.type === "HIGHLIGHT_PICKS") {
      const count = highlightPicks(msg.picks || []);
      sendResponse({ ok: true, highlighted: count });
      return true;
    }

    if (msg?.type === "GET_PAGE_CONTEXT") {
      sendResponse({
        ok: true,
        provider,
        pageUrl: lastClickedItem.url || window.location.href,
        pageTitle: lastClickedItem.title || document.title,
      });
      return true;
    }
    return false;
  });

  mountFloatingPill();
  setTimeout(() => reportContext(), 1000);
})();
