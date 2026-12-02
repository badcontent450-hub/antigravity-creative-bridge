---
name: creative-studio-connector
description: Unified connector between Antigravity and Envato Elements (Official MCP OAuth 2.1 PKCE + Guest Search), Storyblocks (Official MCP OAuth 2.1 PKCE + CIMD), and Google Flow / flow.google.com (Chrome Extension + Windows Tray Companion + Google Drive auto-sync). Activate whenever the user asks to connect, search, license, download, or generate assets using Google Flow (Veo 3.1 / Omni 1.2 / Nano Banana), Storyblocks, or Envato Elements, or asks to finish OAuth sign-in callbacks for Storyblocks or Envato, or pull auto-captured browser downloads from Antigravity_Creative_Bridge.
---
# Antigravity Creative Studio Connector (Envato + Storyblocks + Google Flow)

This skill connects **Antigravity** to all three creative platforms using the user's existing subscriptions:
1. **Envato Elements — Official Remote MCP** (`https://app.envato.com/api/public/v1/mcp`, 37 tools: stock search/preview, direct licensed downloads + PDF certificates, AI video/image/music/SFX/voice generation, 4K upscale, BG removal, Workspaces) + instant unauthenticated Guest Catalog Search (`https://mcp.envato.com/mcp`).
2. **Storyblocks — Official Remote MCP** (`https://mcp.storyblocks.com/mcp`, OAuth 2.1 PKCE + CIMD) — direct search and download of pre-licensed 4K video, music, SFX, templates, and images.
3. **Google Flow (`https://flow.google.com/`) + Browser Auto-Sync Bridge** — bidirectional Google Drive (`Antigravity_Creative_Bridge`) ↔ Windows System Tray Companion (`127.0.0.1:48921`) ↔ Manifest V3 Chrome Extension. Pushes Flow shot briefs + reference keyframes straight to the Chrome Side Panel for 1-click prompt fill, and auto-captures completed downloads from Flow, Storyblocks, and Envato back into Antigravity.

## Script Location

Fetch `scripts/creative_studio.py` via `get_skill_resources` for skill `creative-studio-connector`, write it to `/tmp/creative_studio.py` (or use `/home/antigravity/antigravity-creative-bridge/cli/creative_studio.py` if present), and run:

```bash
CS="python3 /tmp/creative_studio.py"
```

---

## 1. Check All 3 Connections at Once

```bash
$CS status --verify
```

---

## 2. Envato Elements Official MCP (`envato`)

Sessions persist privately in Google Drive (`Antigravity_Creative_Bridge/_auth/envato_oauth.json`) and auto-refresh.

### Sign in (once)
```bash
$CS envato auth start
# Share authorize_url with user; when they paste back http://127.0.0.1:18766/callback?code=...:
$CS envato auth finish '<pasted_callback_url>'
```

### Instant Guest Search (works even before sign-in!)
```bash
$CS envato guest-tools
$CS envato guest-call search_stock_video --args '{"searchTerms":"glacier melting","perPage":8}'
```

### Authenticated 37-Tool MCP (search, license/download, AI generate, upscale, Workspaces)
Always inspect the exact tool schema before calling a tool, and confirm credit spend before launching paid AI video generations:
```bash
$CS envato tools --filter video
$CS envato tools --schema <tool_name>
$CS envato call <tool_name> --args '{"...":"..."}'
$CS envato download "<download_url>" --out /tmp/creative_studio/envato --archive-drive
```

---

## 3. Storyblocks Official MCP (`storyblocks`)

Uses OAuth 2.1 PKCE + Client ID Metadata Document hosted at:
`https://cdn.jsdelivr.net/gh/badcontent450-hub/antigravity-creative-bridge@main/oauth/storyblocks-client.json`

Sessions persist privately in Google Drive (`Antigravity_Creative_Bridge/_auth/storyblocks_oauth.json`) and auto-refresh.

### Sign in (once)
```bash
$CS storyblocks auth start
# Share authorize_url with user; when they paste back http://127.0.0.1:18767/callback?code=...:
$CS storyblocks auth finish '<pasted_callback_url>'
```

### Search & Download Directly From Storyblocks
```bash
$CS storyblocks tools
$CS storyblocks tools --schema <tool_name>
$CS storyblocks call <tool_name> --args '{"...":"..."}'
$CS storyblocks download "<download_url>" --out /tmp/creative_studio/storyblocks --archive-drive
```

---

## 4. Google Flow (`flow.google.com`) & Chrome Auto-Sync Bridge

Never bypass reCAPTCHA or steal cookies. Queue Flow briefs cleanly to the Chrome Extension Side Panel; the user fills the prompt in 1 click, clicks Generate cleanly in Chrome, and downloads auto-sync back into Antigravity.

### Queue a Google Flow Shot (+ optional reference keyframes)
```bash
$CS flow queue \
  --project "astrum_earth" \
  --shot "S04_Volcano" \
  --model "Veo 3.1" \
  --aspect "16:9" \
  --duration "8s" \
  --prompt "Cinematic 35mm aerial push-in over dark basalt caldera at dusk..." \
  --ref /tmp/keyframe_start.png
```

### Queue a Visual Browser Search on Storyblocks or Envato (optional alongside direct MCP)
```bash
$CS bridge search-job --provider storyblocks --query "arctic icebreaker ocean" --category video
$CS bridge results <job_id> --download-thumbs
$CS bridge pick <job_id> --url "https://www.storyblocks.com/video/stock/..." --note "Best 4K framing"
```

### Pull Auto-Captured Assets (Flow, Storyblocks, or Envato)
```bash
# List recently captured files
$CS bridge inbox --provider flow

# Download newest captured asset with SHA-256 verification
$CS bridge inbox --provider flow --download-latest --out /tmp/creative_studio/inbox

# Wait for a specific queued job to finish syncing from Chrome
$CS bridge wait <job_id> --timeout 300 --out /tmp/creative_studio/inbox
```

---

## Google Drive & GitHub Reference IDs

- **Drive Root (`Antigravity_Creative_Bridge`):** `1a2YKkci8zHWS09gUYJ846FuPe7cwpSfN`
- **`Plugin_Package` (Windows Installer + Chrome Extension ZIP):** `1b5l_GWHKv3dVqkz1tV-mn7saH3AaHqUr`
- **Plugin ZIP File (`Antigravity_Creative_Bridge_Plugin_v1.0.0.zip`):** `1TVV8pkj9RITBo8bI4yLbVOfHXeE4-0wp`
- **`jobs`:** `1vhy9vYs5E9LY8Ln_N8Mndte8xv6UtDCf`
- **`responses`:** `16VMFpCO7g-4cqV1db8opbTjLdMZxkimU`
- **`from_antigravity`:** `11B1HvMB_qoSGlgK0v1CpbZgW0EIi3gOh`
- **`inbox/flow`:** `1Jaxm-fiOsBvwM99H99HbSv4mhDppTJIC`
- **`inbox/storyblocks`:** `1_Oo9eWzlsNPnMZFe0QxYvqICNncNsjm4`
- **`inbox/envato`:** `1W6n4IUkg8bAKrdw9BfP5q_WjNbLbrElm`
- **`status`:** `1AALQ7Q10Y3wLBlCM1FpdGjaJ6t5kiyip`
- **`_auth`:** `1zbUO8BqP13RY2cP-SkLDJwkGSc8T1SUB`
- **GitHub Repo:** `https://github.com/badcontent450-hub/antigravity-creative-bridge`
