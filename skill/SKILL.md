---
name: creative-studio-connector
description: Unified connector between Antigravity and Storyblocks (Official MCP OAuth 2.1 PKCE + CIMD — LIVE), Envato Elements (Official MCP OAuth + Guest Search), Google Flow / flow.google.com, and Artlist / artlist.io (Chrome Extension v1.1.0 + Windows Tray Companion + Google Drive auto-sync). Activate whenever the user asks to connect, search, license, download, or generate assets using Storyblocks, Envato Elements, Artlist (music, SFX, footage, templates), or Google Flow (Veo 3.1 / Omni 1.2 / Nano Banana), or pull auto-captured browser downloads from Antigravity_Creative_Bridge.
---
# Antigravity Creative Studio Connector v1.1.0 (Storyblocks + Envato + Google Flow + Artlist)

This skill connects **Antigravity** to all four creative platforms using the user's existing subscriptions:
1. **Storyblocks — Official Remote MCP (LIVE)** (`https://mcp.storyblocks.com/mcp`, OAuth 2.1 PKCE + CIMD) — 19 production tools for direct search and unwatermarked 4K video, image, music, and SFX downloads (`search_videos`, `search_images`, `search_audio`, `get_download_url`, etc.).
2. **Envato Elements — Official Remote MCP** (`https://app.envato.com/api/public/v1/mcp` OAuth + instant unauthenticated Guest Catalog Search at `https://mcp.envato.com/mcp`) + Chrome Extension download auto-sync.
3. **Google Flow (`https://flow.google.com/`) & Artlist (`https://artlist.io/`) + Browser Auto-Sync Bridge** — bidirectional Google Drive (`Antigravity_Creative_Bridge`) ↔ Windows System Tray Companion (`127.0.0.1:48921`) ↔ Manifest V3 Chrome Extension (`v1.1.0`). Pushes Flow shot briefs + reference keyframes and Artlist/Envato/Storyblocks search jobs straight to the Chrome Side Panel, and auto-captures completed downloads from Flow, Artlist, Envato, and Storyblocks straight back into Antigravity.

## Script Location

Fetch `scripts/creative_studio.py` via `get_skill_resources` for skill `creative-studio-connector`, write it to `/tmp/creative_studio.py` (or use `/home/antigravity/antigravity-creative-bridge/cli/creative_studio.py` if present), and run:

```bash
CS="python3 /tmp/creative_studio.py"
```

---

## 1. Check All Connections at Once

```bash
$CS status --verify
```

---

## 2. Storyblocks Official MCP (`storyblocks` — LIVE & PERSISTENT)

Uses OAuth 2.1 PKCE + Client ID Metadata Document hosted at:
`https://cdn.jsdelivr.net/gh/badcontent450-hub/antigravity-creative-bridge@main/oauth/storyblocks-client.json`

Sessions persist privately in Google Drive (`Antigravity_Creative_Bridge/_auth/storyblocks_oauth.json`) and auto-refresh across conversations.

### Search & Download Directly From Storyblocks (0 MB on user's PC)
```bash
$CS storyblocks tools
$CS storyblocks call search_videos --args '{"keywords":"aerial ocean waves","quality":"4K"}'
$CS storyblocks call search_images --args '{"keywords":"volcano lava"}'
$CS storyblocks call search_audio --args '{"keywords":"cinematic documentary ambient"}'
$CS storyblocks call get_download_url --args '{"contentClass":"videos","stockItemId":347170594}'
$CS storyblocks download "<signed_url>" --out /tmp/creative_studio/storyblocks --filename clip.mp4 --archive-drive
```

### Re-authenticate (only if refresh token ever expires)
```bash
$CS storyblocks auth start
$CS storyblocks auth finish '<pasted_callback_url>'
```

---

## 3. Envato Elements Official MCP (`envato`)

### Instant Guest Search (always available, zero auth required)
```bash
$CS envato guest-tools
$CS envato guest-call search_stock_video --args '{"searchTerms":"glacier melting","perPage":8}'
```

### Authenticated 37-Tool MCP (when enabled on user's `app.envato.com` account)
```bash
$CS envato auth start
$CS envato auth finish '<pasted_callback_url>'
$CS envato tools --filter video
$CS envato call <tool_name> --args '{"...":"..."}'
```

---

## 4. Google Flow (`flow.google.com`), Artlist (`artlist.io`) & Chrome Auto-Sync Bridge

Never bypass reCAPTCHA or steal cookies. Queue Flow briefs or Artlist/Envato/Storyblocks search jobs cleanly to the Chrome Extension Side Panel; downloads auto-sync back into Antigravity.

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

### Queue a Visual Browser Search on Artlist, Envato, or Storyblocks
```bash
# Artlist categories: music | sfx | footage | templates | ai
$CS bridge search-job --provider artlist --query "cinematic tension strings" --category music
$CS bridge search-job --provider artlist --query "deep sub boom impact" --category sfx
$CS bridge search-job --provider artlist --query "volcano aerial 4k" --category footage
$CS bridge search-job --provider envato --query "documentary title pack" --category templates

$CS bridge results <job_id> --download-thumbs
$CS bridge pick <job_id> --url "https://artlist.io/..." --note "Best documentary cue"
```

### Pull Auto-Captured Assets (Flow, Artlist, Envato, or Storyblocks)
```bash
$CS bridge inbox --provider artlist
$CS bridge inbox --provider flow --download-latest --out /tmp/creative_studio/inbox
$CS bridge wait <job_id> --timeout 300 --out /tmp/creative_studio/inbox
```

---

## Google Drive & GitHub Reference IDs

- **Drive Root (`Antigravity_Creative_Bridge`):** `1a2YKkci8zHWS09gUYJ846FuPe7cwpSfN`
- **`Plugin_Package` (Windows Installer + Chrome Extension v1.1.0 ZIP):** `1b5l_GWHKv3dVqkz1tV-mn7saH3AaHqUr`
- **Plugin ZIP File (`Antigravity_Creative_Bridge_Plugin_v1.1.0.zip`):** `1TVV8pkj9RITBo8bI4yLbVOfHXeE4-0wp`
- **`jobs`:** `1vhy9vYs5E9LY8Ln_N8Mndte8xv6UtDCf`
- **`responses`:** `16VMFpCO7g-4cqV1db8opbTjLdMZxkimU`
- **`from_antigravity`:** `11B1HvMB_qoSGlgK0v1CpbZgW0EIi3gOh`
- **`inbox/flow`:** `1Jaxm-fiOsBvwM99H99HbSv4mhDppTJIC`
- **`inbox/storyblocks`:** `1_Oo9eWzlsNPnMZFe0QxYvqICNncNsjm4`
- **`inbox/envato`:** `1W6n4IUkg8bAKrdw9BfP5q_WjNbLbrElm`
- **`inbox/artlist`:** `1abk3gf7n-E9buZ_VyoVooRCzsqnQqD6A`
- **`status`:** `1AALQ7Q10Y3wLBlCM1FpdGjaJ6t5kiyip`
- **`_auth`:** `1zbUO8BqP13RY2cP-SkLDJwkGSc8T1SUB`
- **GitHub Repo:** `https://github.com/badcontent450-hub/antigravity-creative-bridge`
