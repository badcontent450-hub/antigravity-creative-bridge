---
name: creative-studio-connector
description: Unified connector between Antigravity and Storyblocks (Official MCP — LIVE, 19 tools), Freepik / Magnific (Official MCP https://mcp.magnific.com — LIVE, 326 tools), Frame.io V4 (Official Adobe MCP https://mcp.frame.io/v1/mcp — LIVE, 23 tools), Framekit / Digisell (Official MCP https://framekit.ai/mcp for app.digisell.io — LIVE, 130 tools), Envato Elements (Official MCP https://app.envato.com/api/public/v1/mcp — LIVE, 80 tools for stock search/licensing/download + AI image/video/music/voice/SFX/shortcuts/workspaces), Cloudflare (Official API MCP https://mcp.cloudflare.com/mcp — LIVE, full Workers/Pages/Secrets/Builds/DNS/D1/R2/KV management with Drive _auth/cloudflare_oauth.json), Google Colab (Official Hosted MCP https://colaboratory.googleapis.com/mcp — LIVE Pro+, 10 tools for H100/G4/A100/L4/T4 GPU, TPU v5e-1/v6e-1 & CPU runtimes, stateful Jupyter sessions, execute_code & direct file transfer with Drive _auth/colab_oauth.json), Sume CLI & API (https://api.sume.com — LIVE, 115+ image/video/lipsync/upscale models with Drive-persisted key & automatic backup fallback), YouTube Data API v3 & Analytics API v2 (OAuth 2.0 PKCE with Drive _auth/youtube_oauth.json — uploads, thumbnails, updates, playlists, comments, captions, analytics & retention curves), Slack (Official Web API & remote MCP https://mcp.slack.com/mcp, multi-workspace xoxp-/xoxb- tokens in Drive _auth/slack_auth.json — channels, history, threads, search, send, reactions, file download & v2 upload), Seamlift (seamlift.com native Google Drive auto-version sync + public share link reader), Google Flow / flow.google.com, Artlist / artlist.io, Motion Array / motionarray.com, and iStock / istockphoto.com (Chrome Extension v1.3.0 + Windows Tray Companion + web catalog search + Drive inbox; Getty MCP https://mcp.gettyimages.com/v1 if sales-gated API key supplied). Activate whenever the user asks to connect, search, license, download, upload, run GPU/TPU code on Google Colab, deploy Workers/Pages, set Cloudflare secrets, review, comment, message Slack, upscale, build sites/decks/galleries, analyze YouTube channel retention/analytics/captions, or generate images/videos using Google Colab, Cloudflare, Storyblocks, Freepik, Magnific, Frame.io, Framekit, Digisell, Envato Elements, Sume, YouTube, Slack, Seamlift, Artlist, Motion Array, iStock, Getty Images, or Google Flow.
---
# Antigravity Creative Studio Connector v1.13.0

Unified connector across all studio platforms:
1. **Storyblocks — Official Remote MCP (LIVE, 19 tools)** (`https://mcp.storyblocks.com/mcp`, OAuth 2.1 PKCE + CIMD) — direct cloud-to-cloud 4K video, image, music, and SFX search & download.
2. **Freepik / Magnific — Official Remote MCP (LIVE, 326 tools)** (`https://mcp.magnific.com`, OAuth 2.1 PKCE + DCR) — Freepik 250M+ stock library + AI video/image/audio/3D/Magnific 2x–16x upscale.
3. **Frame.io V4 — Official Remote MCP (LIVE, 23 tools)** (`https://mcp.frame.io/v1/mcp`, OAuth 2.1 PKCE + DCR via Adobe IMS) — projects, folders, direct media links, uploads, version stacks, timecoded comments, review shares, metadata, and audit logs.
4. **Framekit / Digisell (`app.digisell.io` / `framekit.ai`) — Official Remote MCP (LIVE, 130 tools)** (`https://framekit.ai/mcp`, OAuth 2.1 PKCE + DCR) — video reviews, client galleries, websites, pitch decks/slides, blog posts, and digital store/Stripe.
5. **Cloudflare — Official API Remote MCP (LIVE, `cloudflare` / `cf`)** (`https://mcp.cloudflare.com/mcp`, OAuth 2.1 PKCE + DCR, persisted in Drive `_auth/cloudflare_oauth.json`) — full Cloudflare API (`execute`, `search`, `docs`, `whoami`, `workers_diagram`, `d1_studio`, `dns_records`) for Workers, Static Assets, Secrets, Builds, Pages, R2, KV, D1, and DNS.
6. **Google Colab — Official Hosted MCP (LIVE Pro+, `colab`, 10 tools + `usage`/`stop-all`)** (`https://colaboratory.googleapis.com/mcp`, OAuth 2.0 PKCE persisted in Drive `_auth/colab_oauth.json`, quota project `drive-to-vimeo`, `google-colab-cli`) — provision & manage H100 / G4 (RTX Pro 6000 96GB) / A100 / L4 (24GB NVENC) / T4 GPU, TPU v6e-1 / v5e-1, and CPU runtimes, stateful Jupyter sessions, `execute_code` with automatic timeout reattach, live compute-unit `usage`, one-command `stop-all`, and direct chunked runtime file upload/download. **MANDATORY:** See global skill `colab-gpu-offload` for automatic GPU video-render offloading and mandatory auto-stop cleanup.
7. **Sume CLI (`sume` — LIVE, 115 models)** (`https://api.sume.com`, `https://github.com/sumelabs/cli`) — AI images (`gpt-image-2.6`, `nano-banana-2.1`/`pro`, `seedream-5.5`, `flux-3-image`, `ideogram-v4.5`, `topaz-upscale` 2K–8K), AI video (`gemini-omni-flash-1.2`, `kling-4-omni`, `seedance-2.5`, `veo-3.1`, `wan-3.0-prime`, `flux-3-video`, `topaz-video`, `mirelo-sfx-2.0`), lipsync (`sync-lipsync-3`, `heygen-avatar-6`, `omnihuman-2`), and captions (`veed-subtitles`). API key(s) persist privately in Drive `_auth/sume_auth.json` with primary → backup automatic fallback.
8. **Seamlift (`seamlift.com` — Zero-PC Cloud Workflow)** — streaming Google Drive auto-version sync (`seamlift push`, `seamlift ls` in `Antigravity_Creative_Bridge/Seamlift_Sync`) + public share link reader (`seamlift read <share_url>` for metadata, timecoded comments, ranges, to-dos, vector drawings, optional video download & annotated frame rendering).
9. **YouTube (`youtube.com` — Official Data API v3 & Analytics API v2, OAuth 2.0 PKCE)** — private Drive persistence (`_auth/youtube_oauth.json`), resumable uploads, thumbnails, metadata/schedule updates, playlists, comments/replies, captions (`.srt`/`.vtt`), analytics & 100-point retention curves (`youtube` / `yt`).
10. **Slack (`slack.com` — Official Web API & Remote MCP `https://mcp.slack.com/mcp`)** — multi-workspace official `xoxp-` / `xoxb-` tokens persisted privately in Drive `_auth/slack_auth.json` (rejects browser cookies `xoxc-` / `xoxd-`): channels, history, threads (incl. permalinks), search, send, reactions, users, streaming file download & v2 upload (`getUploadURLExternal`).
11. **Envato Elements — Official Remote MCP (LIVE, 80 tools)** (`https://app.envato.com/api/public/v1/mcp`, OAuth 2.1 PKCE + DCR, persisted in Drive `_auth/envato_oauth.json`) — direct stock search, licensing & download (`download_stock_item`, `get_license_certificate`), AI image/video/music/voice/SFX generation, 19 creative shortcuts, Workspaces & credit checks *(plus legacy unauthenticated Guest Search `guest-call` at `https://mcp.envato.com/mcp`)*.
12. **Google Flow (`flow.google.com`), Artlist (`artlist.io`), Motion Array (`motionarray.com`) & iStock (`istockphoto.com`)** — Chrome Extension v1.3.0 Side Panel + Windows Tray Companion (`127.0.0.1:48921`) + public catalog discovery via web search. Motion Array has no official MCP/REST API (behind Cloudflare WAF — never bypass). iStock shares Getty Images MCP (`https://mcp.gettyimages.com/v1`) & API v3 (`https://api.gettyimages.com/v3`), which require a sales-gated API key + secret from a Getty Images account representative (no self-service DCR).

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

## 2. Storyblocks Official MCP (`storyblocks` — LIVE, 19 Tools)

Sessions persist in Drive (`_auth/storyblocks_oauth.json`) with automatic cross-chat refresh-token sync.

```bash
$CS storyblocks tools
$CS storyblocks call search_videos --args '{"keywords":"aerial ocean waves","quality":"4K"}'
$CS storyblocks call search_images --args '{"keywords":"volcano lava"}'
$CS storyblocks call search_audio --args '{"keywords":"cinematic documentary ambient"}'
$CS storyblocks call get_download_url --args '{"contentClass":"videos","stockItemId":347170594}'
$CS storyblocks download "<signed_url>" --out /tmp/creative_studio/storyblocks --filename clip.mp4 --archive-drive
```

---

## 3. Freepik / Magnific Official MCP (`freepik` / `magnific` — LIVE, 326 Tools)

> **Credit Policy:** Relax mode does **not** apply over MCP — AI generations and premium `stock_download` draw from the account credit balance (non-premium photos can cost 0 credits on Magnific Plus). Preview with `stock_search` / `stock_get` / `simulate_*` before paid runs.

```bash
$CS freepik tools --filter stock
$CS freepik call account_profile --args '{}'
$CS freepik call account_balance --args '{}'
$CS freepik call stock_search --args '{"query":"cinematic dark mountain aerial","content_type":"video","orientation":"landscape"}'
$CS freepik call stock_get --args '{"id":415907420}'
$CS freepik call stock_download --args '{"id":415907420,"type":"photo"}'
$CS freepik download "<returned_downloadUrl>" --out /tmp/creative_studio/freepik --filename asset.jpg --archive-drive
```

---

## 4. Frame.io V4 Official MCP (`frameio` / `frame` — LIVE, 23 Tools)

Call `mandatory_init` first in a new session to load Frame.io usage guidance and list accessible accounts.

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

## 5. Framekit / Digisell Official MCP (`framekit` / `digisell` — LIVE, 130 Tools)

```bash
$CS framekit tools --filter Review
$CS framekit call whoami --args '{}'
$CS framekit call listReviews --args '{}'
$CS framekit call getReviewComments --args '{"reviewId":"<id>"}'
$CS framekit call listGalleries --args '{}'
$CS framekit call listSites --args '{}'
```

---

## 6. Sume CLI (`sume` — LIVE, 115 Models, Primary + Backup Key Fallback)

Host is always `https://api.sume.com` (never `api.open.sume.com`). Keys (`sume_live_...`) persist privately in Drive (`_auth/sume_auth.json`) — **never print raw keys or commit them to git.**

```bash
# Auto-install sume CLI if missing and restore primary key from Drive _auth/sume_auth.json
$CS sume ensure
$CS sume status        # shows masked key(s) + live USD balance via /v1/open/balance
$CS sume doctor        # runs sume doctor with installed binary

# Run models via wrapper (automatically retries with backup key on exit 3/7 if configured)
$CS sume exec -- models --brief
$CS sume exec -- estimate gpt-image-2 "a red kite over a beach" -q low --json
$CS sume exec -- run gpt-image-2 "a red kite over a beach" -q low -o /tmp/creative_studio/sume --max-usd 0.25 --json
$CS sume exec -- run seedance-2-mini "a paper boat" -d 4 -r 480p --max-usd 0.50 -o /tmp/creative_studio/sume --json

# Or invoke binary directly once ensured: /home/antigravity/.sume/bin/sume ...
# On timeout (exit 6) or interrupt (130), NEVER resubmit — resume with: sume jobs wait <job_id> -o out/
```

---

## 7. Seamlift (`seamlift.com`) Zero-PC Drive Sync & Public Share Reader

> **Zero PC required:** Both workflows run cloud-to-cloud from the Antigravity VM. Seamlift has no official MCP server or public write API (Firebase auth), so creating projects, toggling share links, resolving comments, and clicking Publish stay 1 click in Seamlift's web/mobile browser UI. For public share reading, keep the share link unlocked with **Show comments** enabled (and **Allow downloads** enabled when downloading video or rendering drawing frames).

```bash
# 1. Push a rendered cut straight to Antigravity_Creative_Bridge/Seamlift_Sync (streams from disk, 0 MB on PC)
$CS seamlift push /tmp/my_cut_v2.mp4 --subfolder "Client/Project_Name"
$CS seamlift push /tmp/my_cut_v2.mp4 --filename "Spotter_Ep04_V2.mp4"

# 2. List synced files / project subfolders inside Seamlift_Sync
$CS seamlift ls
$CS seamlift ls --subfolder "Client/Project_Name"

# 3. Read metadata, timestamps, ranges, to-dos & vector drawings from any Seamlift share link
$CS seamlift read "https://seamlift.com/share/<id>" --markdown
$CS seamlift read "https://seamlift.com/share/<id>" --open-only --no-points
$CS seamlift read "https://seamlift.com/share/<id>" --download --out /tmp/creative_studio/seamlift
$CS seamlift read "https://seamlift.com/share/<id>" --render-drawings --save-json /tmp/creative_studio/review.json
$CS seamlift read "https://seamlift.com/share/<id>" --render-drawings --video /tmp/local_cut.mp4
```

---

## 7b. YouTube Data API v3 & Analytics API v2 (`youtube` / `yt` — OAuth 2.0 PKCE)

> **Persistence:** Credentials & refresh token persist privately in Google Drive (`Antigravity_Creative_Bridge/_auth/youtube_oauth.json`) with automatic refresh & cross-chat resync.
> **Important limit for visual + audio video analysis:** Google's official YouTube Data API v3 does **not** provide a raw MP4 video/audio download endpoint (even for your own channel). Use this CLI for channel stats, video lists, metadata, comments, official caption tracks (`.srt`/`.vtt`), analytics & 100-point retention curves, thumbnails, and resumable uploads — and pass the video file via **Google Drive**, **Google Takeout ("Add to Drive")**, **Seamlift**, **Frame.io**, or **Framekit** to inspect actual video frames and audio natively (`view_file` + `ffmpeg`).

```bash
# One-time OAuth connect (Google Cloud Desktop app client_secret_*.json)
$CS youtube auth start --client-secret-file /path/to/client_secret.json
$CS youtube auth finish "http://127.0.0.1:18772/callback?code=...&state=..."
$CS youtube status --verify

# Channel inspection & analysis (~2 quota units for `videos`; 100 for `search`)
$CS youtube channel
$CS youtube videos --max 20
$CS youtube video "https://www.youtube.com/watch?v=<id>"
$CS youtube captions "<url_or_id>" --download-lang en --tfmt srt
$CS youtube analytics --days 28 --dimensions day
$CS youtube retention "<url_or_id>"
$CS youtube comments "<url_or_id>" --max 50

# Upload, update metadata, set thumbnail & reply to comments (defaults to privacy=private)
$CS youtube upload /tmp/cut.mp4 --title "My Video" --description-file /tmp/desc.txt --tags "tag1,tag2" --thumbnail /tmp/thumb.jpg --privacy private
$CS youtube update "<url_or_id>" --title "Updated Title" --thumbnail /tmp/thumb_v2.jpg
$CS youtube thumbnail "<url_or_id>" /tmp/thumb_v2.jpg
$CS youtube comment-reply "<parent_comment_id>" "Thanks for watching!"
$CS youtube playlists
```

---

## 7c. Slack (`slack` — Official Web API & Remote MCP, Multi-Workspace)

> **Persistence & security:** Saves official Slack App tokens (`xoxp-` user token and/or `xoxb-` bot token) privately in Google Drive (`Antigravity_Creative_Bridge/_auth/slack_auth.json`) keyed by workspace alias (`--workspace default|astrum|spotter`). Strictly rejects browser session cookies (`xoxc-` / `xoxd-`). Slack's official remote MCP (`https://mcp.slack.com/mcp`) does not support DCR; `slack mcp-tools` / `slack mcp-call` reuse the saved `xoxp-` user token when MCP is enabled on the app.

```bash
# Print ready-to-paste YAML App Manifest for https://api.slack.com/apps -> Create New App -> From a manifest
$CS slack manifest --mode both

# Verify via auth.test and save token (never echo raw token)
printf '%s' "$SLACK_TOKEN" | $CS slack set-token --workspace default --stdin
$CS slack status --verify

# Read channels, messages, threads (or permalink URLs), users & files
$CS slack channels --types public_channel,private_channel,im,mpim
$CS slack history "#general" --limit 25 --resolve-users
$CS slack thread "https://<team>.slack.com/archives/C01234567/p1700000000123456" --resolve-users
$CS slack search "in:#edits script" --kind messages --count 20
$CS slack files --types videos,pdfs --count 20
$CS slack users --filter "name"

# Download Slack-shared files (videos, audio, scripts) straight to this VM & upload rendered cuts (v2 API)
$CS slack download F0123456789 --out /tmp/creative_studio/slack
$CS slack upload /tmp/cut_v2.mp4 --channel "#edits" --title "Cut V2" --comment "Ready for review!"

# Post message / reply & react
$CS slack send "#edits" "Uploaded Cut V2 to Seamlift_Sync!" --thread-ts "1700000000.123456"
$CS slack react "#edits" "1700000000.123456" white_check_mark

# Official remote Slack MCP (if enabled on the Slack app)
$CS slack mcp-tools
$CS slack api pins.list --get --body '{"channel":"C01234567"}'
```

---

## 8. Envato Elements (`envato`), Google Flow (`flow`), Artlist, Motion Array & iStock (`bridge`)

> **Motion Array (`motionarray.com`):** Owned by Artlist Ltd.; has **no** official MCP server (`mcp.motionarray.com` does not exist) and **no** public REST/OAuth API, and sits behind Cloudflare WAF (never bypass). Discover items via `google_search` (`site:motionarray.com ...`), queue visual searches with `bridge search-job --provider motionarray`, and auto-sync downloads via Chrome Extension `v1.3.0` into `inbox/motionarray`.
>
> **iStock (`istockphoto.com`):** Owned by Getty Images. Shares official remote MCP (`https://mcp.gettyimages.com/v1`, OAuth AS `https://authentication.gettyimages.com`) & REST API v3 (`https://api.gettyimages.com/v3`), both of which require a **sales-gated API key + secret** from a Getty Images account representative (no self-service DCR). With a standard iStock subscription, use web search (`site:istockphoto.com ...`), `bridge search-job --provider istock`, and Chrome Extension `v1.3.0` auto-sync (photos, 4K video, `.eps`/`.svg`, `.tif`/`.tiff`, illustrations) into `inbox/istock` (supports `istockphoto.com`, `delivery.gettyimages.com`, and `media.gettyimages.com`). If the user obtains a Getty/iStock API key + secret, connect `https://mcp.gettyimages.com/v1` with `authorization_code` + PKCE (`S256`).

```bash
# Envato Elements Official Authenticated MCP (LIVE, 80 tools — Drive _auth/envato_oauth.json)
$CS envato auth status
$CS envato tools --filter stock
$CS envato call get_credit_balance --args '{}'
$CS envato call search --args '{"term":"glacier melting","item_type":"stock-video","page_size":8}'
$CS envato call download_stock_item --args '{"item_uuid":"<uuid>","project_name":"Project_Name"}'
# Legacy unauthenticated guest search fallback:
$CS envato guest-call search_stock_video --args '{"searchTerms":"glacier melting","perPage":8}'

$CS flow queue --project "astrum_earth" --shot "S04" --model "Veo 3.1" --aspect "16:9" --duration "8s" --prompt "..."
$CS bridge search-job --provider istock --query "aerial ocean waves" --category video
$CS bridge search-job --provider motionarray --query "zoom transitions" --category presets
$CS bridge search-job --provider artlist --query "cinematic tension strings" --category music
$CS bridge inbox --provider istock --download-latest --out /tmp/creative_studio/inbox
$CS bridge inbox --provider motionarray --download-latest --out /tmp/creative_studio/inbox
$CS bridge inbox --provider flow --download-latest --out /tmp/creative_studio/inbox
```

---

## 10. Cloudflare Official API MCP (`cloudflare` / `cf` — LIVE, Permanent OAuth)

Sessions persist in Drive (`_auth/cloudflare_oauth.json`) with automatic cross-chat refresh-token sync (`https://mcp.cloudflare.com/mcp`, account `958d543bd856965c15a6ce27eb70995e`, subdomain `badcontent450.workers.dev`).

```bash
$CS cloudflare tools
$CS cloudflare call whoami --args '{}'
$CS cloudflare call search --args '{"code":"async () => Object.keys(spec.paths).filter(p => p.includes(\"workers/scripts\")).slice(0, 20)"}'
$CS cloudflare call execute --args '{"account_id":"958d543bd856965c15a6ce27eb70995e","code":"async () => (await cloudflare.request({method:\"GET\",path:\"/accounts/958d543bd856965c15a6ce27eb70995e/workers/scripts\"})).result"}'
```

---

## 11. Google Colab Official Hosted MCP (`colab` — LIVE Pro+, 10 Tools + `usage` / `stop-all`)

Sessions persist privately in Drive (`_auth/colab_oauth.json`) with automatic refresh, `x-goog-user-project: drive-to-vimeo` (`colaboratory.googleapis.com` enabled), and automatic `~/.config/colab-cli/token.json` mirroring (`https://colaboratory.googleapis.com/mcp`).

> **Pro+ Account (`badcontent450@gmail.com` — Mandatory Auto-GPU Offload & Auto-Stop Rule):**
> - Eligible for all 11 runtime specs — GPUs (`H100`, `G4` RTX Pro 6000 96GB, `A100` Standard/High-RAM, `L4` 24GB, `T4` Standard/High-RAM), TPUs (`V6E1`, `V5E1`), and CPUs (`Standard`, `High-RAM`).
> - **Default Video / Render GPU = `L4` (`VARIANT_GPU`, `L4`, `SHAPE_STANDARD`)** — verified live: boots in **~5s**, **12 vCPUs**, **52 GB RAM**, **NVIDIA L4 (23 GiB VRAM)** with hardware **`h264_nvenc` / `hevc_nvenc`** (~4×+ realtime 1080p encode, 8×–30× faster than the 2-vCPU CPU-only VM) at low burn (~1.7–2 CU/hr).
> - **Heavy 3D / AI GPU = `G4` (`VARIANT_GPU`, `G4`, `SHAPE_STANDARD`)** — RTX Pro 6000 Blackwell **96 GB VRAM** + NVENC for heavy 4K Blender/Cycles, SAM2/RVM matting, or AI video upscaling. **Avoid `A100`/`H100` for FFmpeg encoding** (no hardware NVENC, high CU burn).
> - **MANDATORY AUTO-STOP:** Always wrap every Colab job in `try/finally` calling `delete_runtime` (or `$CS colab stop-all`) and confirm `$CS colab usage` shows `active_assignments: 0` and `usage_rate_hourly: 0.0` before finishing! Keep individual `execute_code` cells `< 300s`, transfer large media via `colab upload`/`colab download` or direct Google Drive inside Colab (never base64 in tool output). See global skill **`colab-gpu-offload`** for the complete automatic offloading SOP.

```bash
# Check status, live compute-unit balance/active runtimes, auto-install google-colab-cli, & inspect tools
$CS colab ensure
$CS colab usage
$CS colab auth status --verify
$CS colab tools

# Inspect subscription, eligible GPUs/TPUs, and active runtimes
$CS colab call get_subscription --args '{}'
$CS colab call list_runtime_specs --args '{}'
$CS colab call list_runtimes --args '{}'

# Provision default Video/Render GPU (L4: 12 vCPU, 52GB RAM, 24GB VRAM, NVENC) or Heavy 3D/AI GPU (G4: 96GB VRAM)
$CS colab call create_runtime --args '{"runtime":{"runtimeSpec":{"variant":"VARIANT_GPU","accelerator":"L4","shape":"SHAPE_STANDARD"}}}'

# Open a stateful Jupyter session & run Python code (keep each call < 300s; auto-reattaches on timeout)
$CS colab call create_session --args '{"parent":"runtimes/<runtime_id>"}'
$CS colab run "runtimes/<runtime_id>/sessions/<session_id>" --code "import torch; print(torch.cuda.get_device_name(0))"

# Transfer large files directly to/from the Colab runtime via Jupyter proxy (or use Drive API inside Colab)
$CS colab upload "runtimes/<runtime_id>" /tmp/input.mp4 content/input.mp4
$CS colab download "runtimes/<runtime_id>" content/output.mp4 --out /tmp/output.mp4

# MANDATORY CLEANUP: Delete runtime immediately when finished & verify 0 active assignments (0.00/hr)
$CS colab call delete_session --args '{"name":"runtimes/<runtime_id>/sessions/<session_id>"}'
$CS colab call delete_runtime --args '{"name":"runtimes/<runtime_id>"}'
$CS colab stop-all
$CS colab usage
```

---

## Google Drive & GitHub Reference IDs

- **Drive Root (`Antigravity_Creative_Bridge`):** `1a2YKkci8zHWS09gUYJ846FuPe7cwpSfN`
- **`Plugin_Package` (v1.3.0 ZIP):** `1b5l_GWHKv3dVqkz1tV-mn7saH3AaHqUr` (`1VvTng1BeDO5XHtFfXdo5utLzsO1614Ik`)
- **`Seamlift_Sync`:** `1gzWqKXKNeb4mzQEXsyqb1fhwTSmOdi9J`
- **`inbox/flow`:** `1Jaxm-fiOsBvwM99H99HbSv4mhDppTJIC`
- **`inbox/storyblocks`:** `1_Oo9eWzlsNPnMZFe0QxYvqICNncNsjm4`
- **`inbox/envato`:** `1W6n4IUkg8bAKrdw9BfP5q_WjNbLbrElm`
- **`inbox/artlist`:** `1abk3gf7n-E9buZ_VyoVooRCzsqnQqD6A`
- **`inbox/motionarray`:** `1WBD214zzYjtNFhd_8k6BCzmSv2iodf6V`
- **`inbox/istock`:** `15KUVEjIPdQD__ehTID58tgPxyn97OblK`
- **`inbox/freepik`:** `1ikW_wtvmBLBu02huV1iLfP0HcSQa1IGK`
- **`inbox/frameio`:** `16Iot6rrSavTjnYobml6V1VAQ2GojaAiT`
- **`inbox/framekit`:** `1lEc-k4WSulIkarRReRmHTBS6iuoB9GUq`
- **`inbox/sume`:** `1Z69kPAAfFobw2E940KzjZM_161lF1p-J`
- **`jobs`:** `1vhy9vYs5E9LY8Ln_N8Mndte8xv6UtDCf`
- **`responses`:** `16VMFpCO7g-4cqV1db8opbTjLdMZxkimU`
- **`from_antigravity`:** `11B1HvMB_qoSGlgK0v1CpbZgW0EIi3gOh`
- **`status`:** `1AALQ7Q10Y3wLBlCM1FpdGjaJ6t5kiyip`
- **`_auth`:** `1zbUO8BqP13RY2cP-SkLDJwkGSc8T1SUB`
- **GitHub Repo:** `https://github.com/badcontent450-hub/antigravity-creative-bridge`
