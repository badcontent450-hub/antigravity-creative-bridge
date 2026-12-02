/**
 * Antigravity Creative Bridge — Google Flow Content Script
 * Runs visibly inside flow.google.com / labs.google.
 * - Assists with 1-click prompt insertion into Flow's prompt editor.
 * - Tracks the active prompt text so downloaded Flow renders carry prompt metadata.
 * - NEVER auto-submits generation or bypasses reCAPTCHA (100% human-in-the-loop).
 */
(() => {
  if (window.__AG_FLOW_BRIDGE_LOADED__) return;
  window.__AG_FLOW_BRIDGE_LOADED__ = true;

  let lastObservedPrompt = "";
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

  function isVisible(el) {
    if (!el) return false;
    const rect = el.getBoundingClientRect();
    if (rect.width < 40 || rect.height < 18) return false;
    const style = window.getComputedStyle(el);
    return style.visibility !== "hidden" && style.display !== "none" && style.opacity !== "0";
  }

  function scorePromptInput(el) {
    if (!isVisible(el)) return -1;
    const rect = el.getBoundingClientRect();
    let score = 10;
    const tag = el.tagName.toLowerCase();
    const attrs = [
      el.getAttribute("placeholder") || "",
      el.getAttribute("aria-label") || "",
      el.getAttribute("data-placeholder") || "",
      el.getAttribute("role") || "",
      el.className || "",
    ]
      .join(" ")
      .toLowerCase();

    if (tag === "textarea") score += 25;
    if (el.isContentEditable) score += 20;
    if (/prompt|describe|create|video|image|scene|generate|what do you|tell|idea/.test(attrs)) score += 35;
    if (/search|filter|title|name|rename|comment/.test(attrs)) score -= 30;
    if (rect.width >= 260) score += 15;
    if (rect.bottom > window.innerHeight * 0.45) score += 10;
    return score;
  }

  function findFlowPromptInput() {
    const candidates = Array.from(
      document.querySelectorAll(
        'textarea, [contenteditable="true"][role="textbox"], [contenteditable="true"], [role="textbox"]'
      )
    );
    let best = null;
    let bestScore = -1;
    for (const el of candidates) {
      if (el.closest("#ag-bridge-pill")) continue;
      const sc = scorePromptInput(el);
      if (sc > bestScore) {
        bestScore = sc;
        best = el;
      }
    }
    return best;
  }

  function readPromptText(el) {
    if (!el) return "";
    if (el.tagName && el.tagName.toLowerCase() === "textarea") {
      return (el.value || "").trim();
    }
    return (el.innerText || el.textContent || "").trim();
  }

  function fillPromptElement(el, promptText) {
    el.focus();

    if (el.tagName.toLowerCase() === "textarea" || el.tagName.toLowerCase() === "input") {
      const proto =
        el.tagName.toLowerCase() === "textarea"
          ? window.HTMLTextAreaElement.prototype
          : window.HTMLInputElement.prototype;
      const setter = Object.getOwnPropertyDescriptor(proto, "value")?.set;
      if (setter) {
        setter.call(el, promptText);
      } else {
        el.value = promptText;
      }
      el.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: promptText }));
      el.dispatchEvent(new Event("change", { bubbles: true }));
    } else if (el.isContentEditable) {
      // Select existing text cleanly and replace via execCommand / InputEvent for Slate/ProseMirror/Lexical
      const sel = window.getSelection();
      const range = document.createRange();
      range.selectNodeContents(el);
      sel.removeAllRanges();
      sel.addRange(range);
      let inserted = false;
      try {
        inserted = document.execCommand("insertText", false, promptText);
      } catch (_) {
        inserted = false;
      }
      if (!inserted || !readPromptText(el).includes(promptText.slice(0, 20))) {
        el.textContent = promptText;
        el.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: promptText }));
      }
    }

    el.classList.add("ag-flow-filled-pulse");
    setTimeout(() => el.classList.remove("ag-flow-filled-pulse"), 2200);
    lastObservedPrompt = promptText;
    reportContext(promptText);
  }

  async function copyClipboardSafe(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (_) {
      return false;
    }
  }

  function reportContext(promptOverride = "") {
    const promptEl = findFlowPromptInput();
    const prompt = promptOverride || readPromptText(promptEl) || lastObservedPrompt;
    if (prompt) lastObservedPrompt = prompt;
    chrome.runtime.sendMessage(
      {
        type: "REPORT_PAGE_CONTEXT",
        provider: "flow",
        pageUrl: window.location.href,
        pageTitle: document.title,
        lastPrompt: lastObservedPrompt,
      },
      () => void chrome.runtime.lastError
    );
  }

  function mountFloatingPill() {
    if (document.getElementById("ag-bridge-pill")) return;
    const pill = document.createElement("div");
    pill.id = "ag-bridge-pill";
    pill.innerHTML = `
      <span class="ag-dot" title="Antigravity Creative Bridge active"></span>
      <span class="ag-label">AG Bridge · Flow</span>
      <button type="button" class="ag-primary" id="ag-open-panel">Open Queue</button>
      <button type="button" class="ag-close" id="ag-hide-pill" title="Hide pill for this page">✕</button>
    `;
    document.body.appendChild(pill);

    pill.querySelector("#ag-open-panel").addEventListener("click", () => {
      chrome.runtime.sendMessage({ type: "OPEN_SIDE_PANEL" }, () => void chrome.runtime.lastError);
    });
    pill.querySelector("#ag-hide-pill").addEventListener("click", () => {
      pill.style.display = "none";
    });
  }

  // Listen for user typing / clicking download to capture prompt context cleanly
  let debounceTimer = null;
  document.addEventListener(
    "input",
    () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => reportContext(), 600);
    },
    true
  );
  document.addEventListener(
    "click",
    () => {
      reportContext();
    },
    true
  );

  // Handle commands from Side Panel / Background
  chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
    if (msg?.type === "FILL_FLOW_PROMPT") {
      const promptText = String(msg.prompt || "").trim();
      if (!promptText) {
        sendResponse({ ok: false, error: "Empty prompt" });
        return true;
      }

      copyClipboardSafe(promptText);
      const target = findFlowPromptInput();
      if (target) {
        fillPromptElement(target, promptText);
        showToast(
          `Prompt filled (${msg.model || "Flow"} · ${msg.aspect_ratio || "16:9"}). Check settings & click Generate — downloads auto-sync to Antigravity!`
        );
        sendResponse({ ok: true, filled: true, copied: true });
      } else {
        showToast(
          "Copied prompt to clipboard! Click into a Flow project's prompt box and press Ctrl+V."
        );
        sendResponse({ ok: true, filled: false, copied: true, note: "Open a Flow project composer first, or press Ctrl+V." });
      }
      return true;
    }

    if (msg?.type === "GET_PAGE_CONTEXT") {
      reportContext();
      sendResponse({
        ok: true,
        provider: "flow",
        pageUrl: window.location.href,
        pageTitle: document.title,
        lastPrompt: lastObservedPrompt,
      });
      return true;
    }
    return false;
  });

  mountFloatingPill();
  setTimeout(() => reportContext(), 1200);
})();
