# Antigravity Creative Studio Bridge (`v1.3.0`)

One unified system connecting **Storyblocks**, **Freepik / Magnific**, **Frame.io V4**, **Envato Elements**, **Google Flow (`flow.google.com`)**, and **Artlist (`artlist.io`)** directly to **Antigravity** — using your existing subscriptions with zero extra API fees, zero cookie theft, and zero CAPTCHA bypass.

---

## Architecture (Best-of-Both-Worlds)

| Platform | Direct Official MCP (Zero-Click in Antigravity, 0 MB on PC) | Chrome Extension + Windows Tray Bridge |
|---|---|---|
| **Storyblocks** | **Official Storyblocks MCP** (`https://mcp.storyblocks.com/mcp`, OAuth 2.1 PKCE + CIMD) — directly search & download pre-licensed 4K video, music, SFX, templates, and images! | Auto-captures any manual browser download from `storyblocks.com`, plus visible-page scan & `★ ANTIGRAVITY PICK` highlighting. |
| **Freepik / Magnific** | **Official Freepik / Magnific MCP** (`https://mcp.magnific.com`, OAuth 2.1 PKCE + DCR) — **326 official tools**: Freepik 250M+ stock search & **direct licensed download** (`stock_search`, `stock_download`), AI video/image/audio/3D generation, Magnific 2x–16x upscale, lip-sync, relighting, VFX, and Spaces — zero API key needed! | Optional Drive archive in `inbox/freepik`. |
| **Frame.io V4** | **Official Adobe Frame.io MCP** (`https://mcp.frame.io/v1/mcp`, OAuth 2.1 PKCE + DCR via Adobe IMS) — **23 official tools**: browse workspaces/projects/folders, pull direct media links (`read_assets`), read & reply to timecoded comments, upload cuts (`upload_media`), manage version stacks, create share links & invite reviewers, and inspect audit logs! | Optional Drive archive in `inbox/frameio`. |
| **Envato Elements** | **Official Envato MCP** (`https://app.envato.com/api/public/v1/mcp`, OAuth 2.1 PKCE + DCR) — 37 tools *(plus instant unauthenticated Guest Search at `https://mcp.envato.com/mcp` with 15 catalog tools).* | Auto-captures any manual browser download from `elements.envato.com`, plus visible-page scan & `★ ANTIGRAVITY PICK` highlighting. |
| **Google Flow (`flow.google.com`)** | *(No official Google REST/MCP API exists)* | **First-class Chrome Side Panel + Windows Companion:** Antigravity pushes shot briefs (prompt, model, aspect ratio, reference keyframes) straight to Chrome → 1-click **Fill Prompt in Flow** → you click **Generate** cleanly → when you click **Download**, the video/image + prompt metadata auto-syncs back to Antigravity in seconds! |
| **Artlist (`artlist.io`)** | *(Artlist MCP is currently allowlist-locked to Claude/ChatGPT/VS Code and does not download stock files)* | Search jobs, visible-page scan, `★ ANTIGRAVITY PICK` highlighting, and automatic download capture straight into `inbox/artlist`! |

---

## Setup Guide

### Part 1 — Storyblocks, Freepik / Magnific, Frame.io V4 & Envato (30 seconds, zero install!)
Ask Antigravity to run:
```bash
python3 cli/creative_studio.py storyblocks auth start
python3 cli/creative_studio.py freepik auth start
python3 cli/creative_studio.py frameio auth start
python3 cli/creative_studio.py envato auth start
```
Open each sign-in link in your browser, approve access with your existing account, and paste the redirected `http://127.0.0.1:.../callback?code=...` URL back into Antigravity chat. Sessions persist privately in Google Drive (`Antigravity_Creative_Bridge/_auth/`) and auto-refresh across conversations.

### Part 2 — Google Flow, Artlist & Browser Auto-Sync Plugin (60 seconds on Windows)
1. Ensure **Google Drive for Desktop** is installed and signed into your Antigravity Google account (`https://www.google.com/drive/download/`).
2. Download & unzip **`Antigravity_Creative_Bridge_Plugin_v1.1.0.zip`** from your Google Drive folder `Antigravity_Creative_Bridge/Plugin_Package/` (or clone this repo).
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
- **Official OAuth 2.1 PKCE** for Storyblocks, Freepik / Magnific, Frame.io V4 (Adobe IMS), and Envato — Antigravity never sees your passwords.
- **100% Human-in-the-Loop on Google Flow & Artlist** — fills prompts visibly in your own logged-in Chrome browser; never bypasses reCAPTCHA or anti-bot checks.
- **Loopback-only local server (`127.0.0.1:48921`)** with a per-install random `X-Bridge-Token` that never leaves your PC and CORS restricted strictly to `chrome-extension://` origins.
- **No secrets in this repo**: `oauth/storyblocks-client.json` is a standard public OAuth Client ID Metadata Document (RFC CIMD).
