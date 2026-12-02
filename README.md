# Antigravity Creative Studio Bridge (`v1.0.0`)

One unified system connecting **Google Flow (`flow.google.com`)**, **Storyblocks**, and **Envato Elements** directly to **Antigravity** — using your existing subscriptions with zero extra API fees, zero cookie theft, and zero CAPTCHA bypass.

---

## Architecture (Best-of-Both-Worlds)

| Platform | Direct Official MCP (Zero-Click in Antigravity) | Chrome Extension + Windows Tray Bridge |
|---|---|---|
| **Envato Elements** | **Official Envato MCP** (`https://app.envato.com/api/public/v1/mcp`, OAuth 2.1 PKCE + DCR) — 37 tools: stock search, previews, **direct licensed downloads + PDF certificates**, AI video/image/music/SFX/voice generation, 4K upscale, BG removal, Workspaces! *(Plus instant Guest Search at `mcp.envato.com/mcp`.)* | Auto-captures any manual browser download from `elements.envato.com`, plus visible-page scan & `★ ANTIGRAVITY PICK` highlighting. |
| **Storyblocks** | **Official Storyblocks MCP** (`https://mcp.storyblocks.com/mcp`, OAuth 2.1 PKCE + CIMD) — directly search & download pre-licensed 4K video, music, SFX, templates, and images! | Auto-captures any manual browser download from `storyblocks.com`, plus visible-page scan & `★ ANTIGRAVITY PICK` highlighting. |
| **Google Flow (`flow.google.com`)** | *(No official Google REST/MCP API exists)* | **First-class Chrome Side Panel + Windows Companion:** Antigravity pushes shot briefs (prompt, model, aspect ratio, reference keyframes) straight to Chrome → 1-click **Fill Prompt in Flow** → you click **Generate** cleanly → when you click **Download**, the video/image + prompt metadata auto-syncs back to Antigravity in seconds! |

---

## Setup Guide

### Part 1 — Envato Elements & Storyblocks (30 seconds, zero install!)
Ask Antigravity to run:
```bash
python3 cli/creative_studio.py envato auth start
python3 cli/creative_studio.py storyblocks auth start
```
Open each sign-in link in your browser, approve access with your existing Envato / Storyblocks account, and paste the redirected `http://127.0.0.1:.../callback?code=...` URL back into Antigravity chat. Sessions persist privately in Google Drive (`Antigravity_Creative_Bridge/_auth/`) and auto-refresh.

### Part 2 — Google Flow & Browser Auto-Sync Plugin (60 seconds on Windows)
1. Ensure **Google Drive for Desktop** is installed and signed into your Antigravity Google account (`https://www.google.com/drive/download/`).
2. Download & unzip **`Antigravity_Creative_Bridge_Plugin_v1.0.0.zip`** from your Google Drive folder `Antigravity_Creative_Bridge/Plugin_Package/` (or clone this repo).
3. Double-click **`Install.bat`** (no Administrator rights, Python, or Node.js required!).
   - Installs the silent Windows System Tray Companion (mint **AG** icon near your clock, bound strictly to `127.0.0.1:48921`).
   - Automatically generates a private local security token and pairs it with the Chrome Extension.
4. Load the Chrome Extension:
   - Open `chrome://extensions` in Google Chrome.
   - Turn **Developer mode** ON (top-right).
   - Click **Load unpacked** and pick `%LOCALAPPDATA%\AntigravityCreativeBridge\chrome_extension` (the installer opens this folder for you automatically!).
   - Pin **Antigravity Creative Bridge** and click its mint icon to open the Side Panel.

---

## Security & Compliance
- **Official OAuth 2.1 PKCE** for Envato and Storyblocks — Antigravity never sees your passwords.
- **100% Human-in-the-Loop on Google Flow** — fills prompts visibly in your own logged-in Chrome browser; never bypasses reCAPTCHA or anti-bot checks.
- **Loopback-only local server (`127.0.0.1:48921`)** with a per-install random `X-Bridge-Token` that never leaves your PC and CORS restricted strictly to `chrome-extension://` origins.
- **No secrets in this repo**: `oauth/storyblocks-client.json` is a standard public OAuth Client ID Metadata Document (RFC CIMD).
