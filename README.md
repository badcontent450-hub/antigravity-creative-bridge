# Antigravity Creative Studio Bridge (`v1.10.0`)

One unified system connecting **Storyblocks**, **Freepik / Magnific**, **Frame.io V4**, **Framekit / Digisell (`app.digisell.io`)**, **Sume (`sume.com`)**, **Seamlift (`seamlift.com`)**, **YouTube (`youtube.com`)**, **Slack (`slack.com`)**, **Envato Elements**, **Google Flow (`flow.google.com`)**, **Artlist (`artlist.io`)**, **Motion Array (`motionarray.com`)**, and **iStock (`istockphoto.com`)** directly to **Antigravity** — zero cookie theft, zero CAPTCHA bypass, and zero secrets stored in git.

---

## Architecture (Best-of-Both-Worlds)

| Platform | Direct Official MCP / CLI (Zero-Click in Antigravity, 0 MB on PC) | Chrome / Drive Auto-Sync |
|---|---|---|
| **Storyblocks** | **Official Storyblocks MCP** (`https://mcp.storyblocks.com/mcp`, OAuth 2.1 PKCE + CIMD) — directly search & download pre-licensed 4K video, music, SFX, templates, and images! | Auto-captures manual browser downloads from `storyblocks.com` + `★ ANTIGRAVITY PICK`. |
| **Freepik / Magnific** | **Official Freepik / Magnific MCP** (`https://mcp.magnific.com`, OAuth 2.1 PKCE + DCR) — **326 official tools**: Freepik 250M+ stock search & direct download, AI video/image/audio/3D, Magnific 2x–16x upscale, lip-sync, relighting, VFX! | Optional Drive archive in `inbox/freepik`. |
| **Frame.io V4** | **Official Adobe Frame.io MCP** (`https://mcp.frame.io/v1/mcp`, OAuth 2.1 PKCE + DCR via Adobe IMS) — **23 official tools**: projects, folders, direct media links, uploads, version stacks, timecoded comments, review share links, metadata, & audit logs! | Optional Drive archive in `inbox/frameio`. |
| **Framekit / Digisell (`app.digisell.io`)** | **Official Framekit MCP** (`https://framekit.ai/mcp`, OAuth 2.1 PKCE + DCR) — **130 official tools**: video reviews, client galleries, filmmaker websites, pitch decks/slides, and digital store! | Optional Drive archive in `inbox/framekit`. |
| **Sume (`sume.com`)** | **Official Sume CLI** (`https://api.sume.com`, `sumelabs/cli`) — **115 live AI models** (images, video, lipsync, upscale, SFX, captions) with private Drive key persistence + primary/backup automatic fallback! | Optional Drive archive in `inbox/sume`. |
| **YouTube (`youtube.com`)** | **Official YouTube Data API v3 & Analytics API v2 CLI** (`youtube` / `yt`, Google OAuth 2.0 PKCE + private Drive `_auth/youtube_oauth.json`) — resumable uploads (videos/Shorts), thumbnails, metadata/schedule updates, playlists, comments/replies, captions (`.srt`/`.vtt`), analytics & 100-point retention curves! *(API has no raw video download endpoint; use Google Drive / Takeout / Seamlift for visual+audio file review.)* | Also supports zero-verification direct publishing via Seamlift. |
| **Slack (`slack.com`)** | **Official Slack Web API & Remote MCP CLI** (`slack`, `https://slack.com/api` + `https://mcp.slack.com/mcp`, multi-workspace `xoxp-`/`xoxb-` persisted privately in Drive `_auth/slack_auth.json`) — channels, history, threads (incl. permalinks), search, send, reactions, users, streaming file download & v2 upload (`getUploadURLExternal`). Strictly rejects browser cookies (`xoxc-`/`xoxd-`). | Zero PC needed (cloud-to-cloud). |
| **Seamlift (`seamlift.com`)** | **Zero-PC Public Share Reader (`seamlift read <url>`)** — reads metadata, timecoded comments, ranges, to-dos, vector drawings, optional video download & annotated frame PNGs (`api.seamlift.com/share/<id>`). *(No public MCP/write API yet.)* | **Zero-PC Google Drive Sync (`Seamlift_Sync`)** (`seamlift push` / `seamlift ls`, streaming upload — 0 MB on PC) + **Native Frame.io V4 Share Import (beta)**. |
| **Envato Elements** | **Official Envato MCP — LIVE (80 tools)** (`https://app.envato.com/api/public/v1/mcp`, OAuth 2.1 PKCE + DCR) — direct stock search, licensing & download (+ PDF license certificates), AI image/video/music/voice/SFX generation, 19 creative shortcuts, Workspaces & credit checks *(plus legacy unauthenticated Guest Search at `https://mcp.envato.com/mcp`, 15 tools).* | Auto-captures manual browser downloads from `elements.envato.com` + `★ ANTIGRAVITY PICK`. |
| **Google Flow (`flow.google.com`)** | *(No official Google REST/MCP API exists)* | **Chrome Side Panel + Windows Companion:** 1-click **Fill Prompt in Flow** → you click **Generate** → automatic download capture back to Antigravity! |
| **Artlist (`artlist.io`)** | *(Artlist MCP is currently allowlist-locked to Claude/ChatGPT/VS Code)* | Search jobs, visible-page scan, `★ ANTIGRAVITY PICK`, and auto-capture into `inbox/artlist`. |
| **Motion Array (`motionarray.com`)** | *(No official Motion Array MCP or public REST API exists yet; public catalog discovery works via web search)* | Search jobs, visible-page scan, `★ ANTIGRAVITY PICK`, and auto-capture of AE/Premiere/Resolve/FCP templates, MOGRTs, presets, LUTs, footage, music & SFX into `inbox/motionarray`. |
| **iStock (`istockphoto.com`)** | *(Shares Getty Images MCP `https://mcp.gettyimages.com/v1` & API v3 `https://api.gettyimages.com/v3` — requires sales-gated API key + secret from Getty Images rep; no self-service DCR)* | Search jobs (`/search/2/film`, `/search/2/image`), visible-page scan, `★ ANTIGRAVITY PICK`, and auto-capture of photos, 4K videos, vectors (`.eps`/`.svg`), `.tif` & illustrations into `inbox/istock`. |

---

## Setup Guide

### Part 1 — Official Remote MCPs & Sume CLI (30 seconds, zero install!)
Ask Antigravity to run:
```bash
python3 cli/creative_studio.py storyblocks auth start
python3 cli/creative_studio.py freepik auth start
python3 cli/creative_studio.py frameio auth start
python3 cli/creative_studio.py framekit auth start
python3 cli/creative_studio.py sume ensure
python3 cli/creative_studio.py envato auth start
```
Open each sign-in link in your browser, approve access with your existing account, and paste the redirected `http://127.0.0.1:.../callback?code=...` URL back into Antigravity chat. Sessions persist privately in Google Drive (`Antigravity_Creative_Bridge/_auth/`) and auto-refresh across conversations.

### Part 2 — Google Flow, iStock, Motion Array, Artlist & Browser Auto-Sync Plugin (60 seconds on Windows)
1. Ensure **Google Drive for Desktop** is installed and signed into your Antigravity Google account (`https://www.google.com/drive/download/`).
2. Download & unzip **`Antigravity_Creative_Bridge_Plugin_v1.3.0.zip`** from your Google Drive folder `Antigravity_Creative_Bridge/Plugin_Package/`.
3. Double-click **`Install.bat`** (no Administrator rights, Python, or Node.js required!).
4. Open `chrome://extensions` → Developer mode ON → **Load unpacked** → pick `%LOCALAPPDATA%\AntigravityCreativeBridge\chrome_extension`.

---

## Security & Compliance
- **Official OAuth 2.1 PKCE** for Storyblocks, Freepik / Magnific, Frame.io V4 (Adobe IMS), Framekit / Digisell, and Envato — Antigravity never sees your passwords.
- **100% Human-in-the-Loop on Google Flow, iStock, Motion Array & Artlist** — runs visibly inside your own logged-in Chrome browser; never bypasses Cloudflare/reCAPTCHA or anti-bot checks.
- **Loopback-only local server (`127.0.0.1:48921`)** with a per-install random `X-Bridge-Token` that never leaves your PC and CORS restricted strictly to `chrome-extension://` origins.
- **No secrets in this repo**: `oauth/storyblocks-client.json` is a standard public OAuth Client ID Metadata Document (RFC CIMD).
