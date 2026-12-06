---
name: creative-studio-connector
description: Unified connector between Antigravity and Storyblocks (Official MCP OAuth 2.1 PKCE + CIMD — LIVE), Freepik / Magnific (Official MCP https://mcp.magnific.com OAuth 2.1 PKCE + DCR — LIVE, 326 tools for Freepik 250M+ stock search/download + AI video/image/audio/3D/Magnific upscale), Frame.io V4 (Official Adobe MCP https://mcp.frame.io/v1/mcp OAuth 2.1 PKCE + DCR — LIVE, 23 tools for projects, folders, direct media links, uploads, version stacks, timecoded comments, shares, reviewers, metadata, and audit logs), Envato Elements (Official MCP OAuth + Guest Search), Google Flow / flow.google.com, and Artlist / artlist.io (Chrome Extension v1.1.0 + Windows Tray Companion + Google Drive auto-sync). Activate whenever the user asks to connect, search, license, download, upload, review, comment, upscale, or generate assets using Storyblocks, Freepik, Magnific, Frame.io, Envato Elements, Artlist (music, SFX, footage, templates), or Google Flow (Veo 3.1 / Omni 1.2 / Nano Banana), or pull auto-captured browser downloads from Antigravity_Creative_Bridge.
---
# Antigravity Creative Studio Connector v1.3.0 (Storyblocks + Freepik/Magnific + Frame.io V4 + Envato + Google Flow + Artlist)

This skill connects **Antigravity** to all six creative platforms using the user's existing subscriptions:
1. **Storyblocks — Official Remote MCP (LIVE)** (`https://mcp.storyblocks.com/mcp`, OAuth 2.1 PKCE + CIMD) — 19 production tools for direct cloud-to-cloud search and unwatermarked 4K video, image, music, and SFX downloads (`search_videos`, `search_images`, `search_audio`, `get_download_url`, etc.).
2. **Freepik / Magnific — Official Remote MCP (LIVE)** (`https://mcp.magnific.com`, OAuth 2.1 PKCE + DCR, zero API key required) — **326 official tools** covering Freepik's 250M+ stock library (`stock_search`, `stock_get`, **`stock_download`** with automatic 3D-to-GLB conversion), 51 AI video tools, 28 AI image/Magnific-upscale tools, 12 AI audio tools, 43 3D model/scene tools, Designs/Mockups, Brand Kits, and Spaces — all direct cloud-to-cloud (`0 MB` on user's PC).
3. **Frame.io V4 — Official Remote MCP (LIVE)** (`https://mcp.frame.io/v1/mcp`, OAuth 2.1 PKCE + DCR via Adobe IMS) — **23 official tools** covering accounts, workspaces, projects, folders, assets & direct media download links (`read_assets`), uploads (`upload_media`, `get_upload_status`), version stacks (`manage_versions`), timecoded review comments (`read_comments`, `write_comments`), review share links (`read_shares`, `manage_shares`, `manage_reviewers`), custom metadata, members, and audit logs.
4. **Envato Elements — Official Remote MCP** (`https://app.envato.com/api/public/v1/mcp` OAuth + instant unauthenticated Guest Catalog Search at `https://mcp.envato.com/mcp`) + Chrome Extension download auto-sync.
5. **Google Flow (`https://flow.google.com/`) & Artlist (`https://artlist.io/`) + Browser Auto-Sync Bridge** — bidirectional Google Drive (`Antigravity_Creative_Bridge`) ↔ Windows System Tray Companion (`127.0.0.1:48921`) ↔ Manifest V3 Chrome Extension (`v1.1.0`). Pushes Flow shot briefs + reference keyframes and Artlist/Envato/Storyblocks search jobs straight to the Chrome Side Panel, and auto-captures completed downloads straight back into Antigravity.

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

## 3. Freepik / Magnific Official MCP (`freepik` or alias `magnific` — LIVE, 326 Tools)

Freepik runs its official AI + Stock MCP platform under **Magnific** (`https://mcp.magnific.com`). Uses OAuth 2.1 PKCE + Dynamic Client Registration with the user's normal Freepik / Magnific login (no API key needed; shares account subscription & credits).

Sessions persist privately in Google Drive (`Antigravity_Creative_Bridge/_auth/freepik_oauth.json`) with `offline_access` auto-refresh.

> **Important Credit Policy (Magnific MCP):** Relax mode does **not** apply through MCP/CLI — every AI generation and `stock_download` over MCP spends credits from the user's plan balance (e.g., ~40 credits/photo, ~150–600 credits/video; standard non-premium photos can cost 0 credits on Magnific Plus). Always check/note credit usage (or preview with `stock_search` / `stock_get` / `simulate_*` first) before triggering paid generations or bulk downloads.

### Connect / Re-authenticate (only if refresh token ever expires)
```bash
$CS freepik auth start
$CS freepik auth finish '<pasted_callback_url>'
$CS freepik auth status --verify
```

### Search & Download Freepik Stock or Run Magnific AI Tools (0 MB on user's PC)
```bash
# Discover tools by keyword (326 total: stock, video, images, audio, scene3d, models3d, designs, mockups, simulate, account)
$CS freepik tools --filter stock
$CS freepik tools --schema stock_search
$CS freepik tools --schema stock_download

# Check account profile & credits (0 credits)
$CS freepik call account_profile --args '{}'
$CS freepik call account_balance --args '{}'

# Search & inspect Freepik stock (0 credits; content_type: photo|vector|illustration|psd|design|video|icon|3d)
$CS freepik call stock_search --args '{"query":"cinematic dark mountain aerial","content_type":"video","orientation":"landscape"}'
$CS freepik call stock_get --args '{"id":415907420}'

# Licensed direct download (spends item creditCost; type: photo|vector|video|icon|psd|3d)
$CS freepik call stock_download --args '{"id":415907420,"type":"photo"}'
$CS freepik download "<returned_downloadUrl>" --out /tmp/creative_studio/freepik --filename asset.jpg --archive-drive
```

---

## 4. Frame.io V4 Official MCP (`frameio` or alias `frame` — 23 Tools)

Official Adobe Frame.io V4 Remote MCP server (`https://mcp.frame.io/v1/mcp`). Uses OAuth 2.1 PKCE + Dynamic Client Registration through **Adobe IMS** (requires a Frame.io V4 account linked to an Adobe ID; Legacy V3 accounts are not supported). Sessions persist privately in Google Drive (`Antigravity_Creative_Bridge/_auth/frameio_oauth.json`) and auto-refresh via `offline_access`.

> **Usage Tip:** Call `mandatory_init` first in a new session to load Frame.io usage guidance and list accessible accounts. For write/delete actions (`upload_media`, `manage_assets`, `manage_shares`, `delete_resources`), confirm target project/folder before modifying client deliverables.

### Connect / Re-authenticate
```bash
$CS frameio auth start
$CS frameio auth finish '<pasted_callback_url>'
$CS frameio auth status --verify
```

### Browse Projects, Pull Raw Footage, Read Comments, Upload Cuts & Share Links
```bash
$CS frameio tools
$CS frameio call mandatory_init --args '{}'
$CS frameio call read_context --args '{}'
$CS frameio call search_assets --args '{"account_id":"<account_id>","query":"rough"}'
$CS frameio call read_assets --args '{"account_id":"<account_id>","asset_id":"<file_or_folder_id>"}'
$CS frameio call read_comments --args '{"account_id":"<account_id>","file_id":"<file_id>"}'
$CS frameio download "<media_link_url>" --out /tmp/creative_studio/frameio --filename clip.mp4
```

---

## 5. Envato Elements Official MCP (`envato`)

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

## 6. Google Flow (`flow.google.com`), Artlist (`artlist.io`) & Chrome Auto-Sync Bridge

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

### Pull Auto-Captured Assets (Flow, Artlist, Envato, Storyblocks, Freepik, or Frame.io)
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
- **`inbox/freepik`:** `1ikW_wtvmBLBu02huV1iLfP0HcSQa1IGK`
- **`inbox/frameio`:** `16Iot6rrSavTjnYobml6V1VAQ2GojaAiT`
- **`status`:** `1AALQ7Q10Y3wLBlCM1FpdGjaJ6t5kiyip`
- **`_auth`:** `1zbUO8BqP13RY2cP-SkLDJwkGSc8T1SUB`
- **GitHub Repo:** `https://github.com/badcontent450-hub/antigravity-creative-bridge`
