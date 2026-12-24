#!/usr/bin/env python3
"""
Antigravity Creative Studio Connector CLI (v1.13.0)
====================================================
Zero third-party dependencies (pure Python 3.12 standard library).

Unified studio connector for Antigravity:
1. Storyblocks Official MCP (https://mcp.storyblocks.com/mcp)
   - Full OAuth 2.1 PKCE (S256) + Client ID Metadata Document (CIMD) + refresh_token
   - Direct search & download of pre-licensed 4K video, music, SFX, templates, images
2. Freepik / Magnific Official MCP (https://mcp.magnific.com)
   - Full OAuth 2.1 PKCE (S256) + Dynamic Client Registration + refresh_token
   - 326 official tools: Freepik 250M+ stock search & direct licensed download, AI video/image/audio/3D
3. Frame.io V4 Official MCP (https://mcp.frame.io/v1/mcp)
   - Full OAuth 2.1 PKCE (S256) + Dynamic Client Registration via Adobe IMS + refresh_token
   - 23 official tools: projects, folders, direct media links, uploads, versions, comments, shares
4. Framekit / Digisell Official MCP (https://framekit.ai/mcp — app.digisell.io)
   - Full OAuth 2.1 PKCE (S256) + Dynamic Client Registration + refresh_token
   - 130 official tools: video reviews, client galleries, websites, pitch decks, and digital store
5. Cloudflare Official API MCP (https://mcp.cloudflare.com/mcp + Drive _auth/cloudflare_oauth.json)
   - Full Workers, Static Assets, Secrets, Builds, Pages, D1, R2, KV, and DNS management
6. Google Colab Official Hosted MCP (https://colaboratory.googleapis.com/mcp + Drive _auth/colab_oauth.json)
   - 10 official tools: CPU/GPU (T4/L4/A100/G4/H100)/TPU (v5e-1/v6e-1) runtimes, stateful Jupyter sessions, execute_code & direct file transfer
7. Sume CLI & API (https://api.sume.com — https://github.com/sumelabs/cli)
   - Persistent API key(s) stored privately in Drive _auth/sume_auth.json (primary + optional backup fallback)
   - 115 live AI image, video, lipsync, upscale, SFX & caption models
8. Seamlift (https://seamlift.com/) Zero-PC Drive Sync & Public Share Reader
   - Push/list cuts straight in Antigravity_Creative_Bridge/Seamlift_Sync (streaming upload, 0 MB on PC)
   - Read public share link metadata, timecoded comments, ranges, to-dos, drawings & optional video download
9. YouTube Data API v3 & Analytics API v2 (OAuth 2.0 PKCE + Drive _auth/youtube_oauth.json)
   - Resumable upload (videos/Shorts), thumbnails, metadata/schedule updates, playlists, comments & analytics
10. Slack Web API & Official Remote MCP (https://mcp.slack.com/mcp + Drive _auth/slack_auth.json)
   - Official xoxp-/xoxb- tokens (multi-workspace, zero browser cookies): channels, history, threads, search, send, files download/upload
11. Envato Elements Official MCP (https://app.envato.com/api/public/v1/mcp) + Guest Search
12. Google Flow, Artlist, Motion Array & iStock (istockphoto.com) Browser Companion Bridge
"""

from __future__ import annotations

import argparse
import base64
import datetime
import hashlib
import json
import mimetypes
import os
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Configuration & Constants
# ---------------------------------------------------------------------------

VERSION = "1.13.0"
MCP_PROTOCOL_VERSION = "2025-03-26"
CLIENT_NAME = "Antigravity Creative Studio Bridge"

# Official Remote MCP Endpoints
ENVATO_MCP_ENDPOINT = "https://app.envato.com/api/public/v1/mcp"
ENVATO_PRM_URL = "https://app.envato.com/.well-known/oauth-protected-resource/api/public/v1/mcp"
ENVATO_GUEST_MCP_ENDPOINT = "https://mcp.envato.com/mcp"
ENVATO_DEFAULT_REDIRECT_URI = "http://127.0.0.1:18766/callback"

STORYBLOCKS_MCP_ENDPOINT = "https://mcp.storyblocks.com/mcp"
STORYBLOCKS_PRM_URL = "https://mcp.storyblocks.com/.well-known/oauth-protected-resource"
STORYBLOCKS_DEFAULT_CIMD_URL = (
    "https://cdn.jsdelivr.net/gh/badcontent450-hub/antigravity-creative-bridge@main/oauth/storyblocks-client.json"
)
STORYBLOCKS_DEFAULT_REDIRECT_URI = "http://127.0.0.1:18767/callback"
STORYBLOCKS_DEFAULT_SCOPES = "openid email profile offline_access"

FREEPIK_MCP_ENDPOINT = "https://mcp.magnific.com"
FREEPIK_PRM_URL = "https://mcp.magnific.com/.well-known/oauth-protected-resource"
FREEPIK_DEFAULT_REDIRECT_URI = "http://127.0.0.1:18769/callback"
FREEPIK_DEFAULT_SCOPES = "openid profile email offline_access mcp:custom-audience"

FRAMEIO_MCP_ENDPOINT = "https://mcp.frame.io/v1/mcp"
FRAMEIO_PRM_URL = "https://mcp.frame.io/.well-known/oauth-protected-resource/v1/mcp"
FRAMEIO_DEFAULT_REDIRECT_URI = "http://127.0.0.1:18770/callback"
FRAMEIO_DEFAULT_SCOPES = "openid AdobeID"

FRAMEKIT_MCP_ENDPOINT = "https://framekit.ai/mcp"
FRAMEKIT_PRM_URL = "https://framekit.ai/.well-known/oauth-protected-resource"
FRAMEKIT_DEFAULT_REDIRECT_URI = "http://127.0.0.1:18771/callback"
FRAMEKIT_DEFAULT_SCOPES = "sites:read sites:write"

CLOUDFLARE_MCP_ENDPOINT = "https://mcp.cloudflare.com/mcp"
CLOUDFLARE_PRM_URL = "https://mcp.cloudflare.com/.well-known/oauth-protected-resource/mcp"
CLOUDFLARE_DEFAULT_REDIRECT_URI = "http://127.0.0.1:18773/callback"
CLOUDFLARE_DEFAULT_SCOPES = (
    "offline_access user:read account:read account-settings.read account-settings.write "
    "workers-scripts.read workers-scripts.write workers-scripts.edit workers-scripts.admin "
    "workers-ci.read workers-ci.write workers-routes.read workers-routes.write "
    "workers-kv-storage.read workers-kv-storage.write workers-r2.read workers-r2.write "
    "workers-observability.read page.read page.write d1.read d1.write "
    "dns.read dns.write zone.read zone.write secrets-store.read secrets-store.write"
)

SUME_API_BASE_URL = "https://api.sume.com"
SUME_INSTALL_URL = "https://raw.githubusercontent.com/sumelabs/cli/main/install.sh"
SUME_LOCAL_AUTH_PATH = Path.home() / ".config" / "antigravity-creative-studio" / "sume_auth.json"
SUME_DRIVE_AUTH_NAME = "sume_auth.json"

SEAMLIFT_API_BASE_URL = "https://api.seamlift.com"

YOUTUBE_AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
YOUTUBE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
YOUTUBE_REVOKE_ENDPOINT = "https://oauth2.googleapis.com/revoke"
YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"
YOUTUBE_UPLOAD_BASE = "https://www.googleapis.com/upload/youtube/v3"
YOUTUBE_ANALYTICS_BASE = "https://youtubeanalytics.googleapis.com/v2"
YOUTUBE_DEFAULT_REDIRECT_URI = "http://127.0.0.1:18772/callback"
YOUTUBE_DEFAULT_SCOPES = " ".join(
    [
        "https://www.googleapis.com/auth/youtube",
        "https://www.googleapis.com/auth/youtube.upload",
        "https://www.googleapis.com/auth/youtube.force-ssl",
        "https://www.googleapis.com/auth/yt-analytics.readonly",
    ]
)
YOUTUBE_LOCAL_AUTH_PATH = Path.home() / ".config" / "antigravity-creative-studio" / "youtube_oauth.json"
YOUTUBE_LOCAL_PENDING_PATH = Path.home() / ".config" / "antigravity-creative-studio" / "youtube_pending_auth.json"
YOUTUBE_DRIVE_AUTH_NAME = "youtube_oauth.json"
YOUTUBE_DRIVE_PENDING_NAME = "youtube_pending_auth.json"

SLACK_API_BASE = "https://slack.com/api"
SLACK_MCP_ENDPOINT = "https://mcp.slack.com/mcp"
SLACK_LOCAL_AUTH_PATH = Path.home() / ".config" / "antigravity-creative-studio" / "slack_auth.json"
SLACK_DRIVE_AUTH_NAME = "slack_auth.json"

COLAB_MCP_ENDPOINT = "https://colaboratory.googleapis.com/mcp"
COLAB_AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/auth"
COLAB_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
COLAB_REMOTE_REDIRECT_URI = "https://sdk.cloud.google.com/applicationdefaultauthcode.html"
COLAB_DEFAULT_SCOPES = " ".join(
    [
        "openid",
        "https://www.googleapis.com/auth/userinfo.profile",
        "https://www.googleapis.com/auth/userinfo.email",
        "https://www.googleapis.com/auth/cloud-platform",
        "https://www.googleapis.com/auth/colaboratory",
        "https://www.googleapis.com/auth/drive.file",
    ]
)
COLAB_LOCAL_AUTH_PATH = Path.home() / ".config" / "antigravity-creative-studio" / "colab_oauth.json"
COLAB_LOCAL_PENDING_PATH = Path.home() / ".config" / "antigravity-creative-studio" / "colab_pending_auth.json"
COLAB_CLI_TOKEN_PATH = Path.home() / ".config" / "colab-cli" / "token.json"
COLAB_DRIVE_AUTH_NAME = "colab_oauth.json"
COLAB_DRIVE_PENDING_NAME = "colab_pending_auth.json"
COLAB_DEFAULT_QUOTA_PROJECT = "drive-to-vimeo"

# Local secure config directory
CONFIG_DIR = Path.home() / ".config" / "antigravity-creative-studio"

# Google Drive Bridge Folder IDs (Antigravity_Creative_Bridge)
DRIVE_FOLDERS: Dict[str, str] = {
    "root": "1a2YKkci8zHWS09gUYJ846FuPe7cwpSfN",
    "jobs": "1vhy9vYs5E9LY8Ln_N8Mndte8xv6UtDCf",
    "responses": "16VMFpCO7g-4cqV1db8opbTjLdMZxkimU",
    "from_antigravity": "11B1HvMB_qoSGlgK0v1CpbZgW0EIi3gOh",
    "inbox": "1DXFVZZd1_R1v2kVjgs8bRoECbbCfSwPd",
    "status": "1AALQ7Q10Y3wLBlCM1FpdGjaJ6t5kiyip",
    "plugin_package": "1b5l_GWHKv3dVqkz1tV-mn7saH3AaHqUr",
    "auth": "1zbUO8BqP13RY2cP-SkLDJwkGSc8T1SUB",
    "inbox_flow": "1Jaxm-fiOsBvwM99H99HbSv4mhDppTJIC",
    "inbox_storyblocks": "1_Oo9eWzlsNPnMZFe0QxYvqICNncNsjm4",
    "inbox_envato": "1W6n4IUkg8bAKrdw9BfP5q_WjNbLbrElm",
    "inbox_artlist": "1abk3gf7n-E9buZ_VyoVooRCzsqnQqD6A",
    "inbox_motionarray": "1WBD214zzYjtNFhd_8k6BCzmSv2iodf6V",
    "inbox_istock": "15KUVEjIPdQD__ehTID58tgPxyn97OblK",
    "inbox_freepik": "1ikW_wtvmBLBu02huV1iLfP0HcSQa1IGK",
    "inbox_frameio": "16Iot6rrSavTjnYobml6V1VAQ2GojaAiT",
    "inbox_framekit": "1lEc-k4WSulIkarRReRmHTBS6iuoB9GUq",
    "inbox_sume": "1Z69kPAAfFobw2E940KzjZM_161lF1p-J",
    "seamlift_sync": "1gzWqKXKNeb4mzQEXsyqb1fhwTSmOdi9J",
    "inbox_other": "1q4jBtHyEs-zA580OK3HcKYhJZWvCdUHs",
}

UPLOAD_ID_RE = re.compile(r"\(ID:\s*([A-Za-z0-9_-]+)\)")
TRANSIENT_DRIVE_ERRORS = (
    "error 500",
    "error 502",
    "error 503",
    "error 504",
    "error 429",
    "internalerror",
    "backenderror",
    "ratelimitexceeded",
    "userratelimitexceeded",
    "connection reset",
    "tls handshake timeout",
    "i/o timeout",
    "eof",
)


# ---------------------------------------------------------------------------
# General Utilities
# ---------------------------------------------------------------------------

def utc_now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def utc_now_iso() -> str:
    return utc_now().strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso_utc(value: str) -> Optional[datetime.datetime]:
    if not value:
        return None
    try:
        return datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except Exception:
        return None


def ensure_config_dir() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(CONFIG_DIR, stat.S_IRWXU)
    except OSError:
        pass


def write_secure_json(path: Path, data: Dict[str, Any]) -> None:
    ensure_config_dir()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    try:
        os.chmod(tmp, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass
    tmp.replace(path)


def read_json_if_exists(path: Path) -> Optional[Dict[str, Any]]:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def pkce_pair() -> Tuple[str, str]:
    verifier = b64url(secrets.token_bytes(48))
    challenge = b64url(hashlib.sha256(verifier.encode("ascii")).digest())
    return verifier, challenge


def sanitize_slug(text: str, max_len: int = 48) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", (text or "").strip()).strip("_")
    return slug[:max_len] or "item"


def http_request(
    url: str,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    body: Optional[bytes] = None,
    timeout: float = 60.0,
) -> Tuple[int, Dict[str, str], bytes]:
    req_headers = {"User-Agent": f"Antigravity-Creative-Studio/{VERSION}"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, data=body, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp_headers = {k.lower(): v for k, v in resp.headers.items()}
            return resp.status, resp_headers, resp.read()
    except urllib.error.HTTPError as e:
        resp_headers = {k.lower(): v for k, v in e.headers.items()} if e.headers else {}
        return e.code, resp_headers, e.read()


def http_json(
    url: str,
    method: str = "GET",
    headers: Optional[Dict[str, str]] = None,
    json_body: Optional[Any] = None,
    form_body: Optional[Dict[str, str]] = None,
    timeout: float = 60.0,
) -> Tuple[int, Dict[str, str], Any]:
    hdrs = dict(headers or {})
    raw_body: Optional[bytes] = None
    if json_body is not None:
        hdrs.setdefault("Content-Type", "application/json")
        raw_body = json.dumps(json_body).encode("utf-8")
    elif form_body is not None:
        hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded")
        raw_body = urllib.parse.urlencode(form_body).encode("utf-8")
    status, resp_headers, data = http_request(url, method=method, headers=hdrs, body=raw_body, timeout=timeout)
    text = data.decode("utf-8", errors="replace")
    try:
        parsed = json.loads(text) if text.strip() else None
    except json.JSONDecodeError:
        parsed = text
    return status, resp_headers, parsed


# ---------------------------------------------------------------------------
# Google Drive Helpers (Persistence + Bridge Transport)
# ---------------------------------------------------------------------------

def find_gdrive_bin() -> Optional[str]:
    found = shutil.which("gdrive")
    if found:
        return found
    fallback = "/opt/antigravity/plugins/gdrive/skills/gdrive/scripts/gdrive"
    return fallback if os.path.isfile(fallback) else None


def drive_available() -> bool:
    return find_gdrive_bin() is not None


def run_gdrive(args: List[str], parse_json: bool = False, retries: int = 4) -> Any:
    gdrive_bin = find_gdrive_bin()
    if not gdrive_bin:
        raise RuntimeError("gdrive CLI not found. Ensure the Google Drive plugin is connected.")
    cmd = [gdrive_bin] + args
    if parse_json and "--json" not in cmd:
        cmd.append("--json")
    last_err = ""
    for attempt in range(1, retries + 1):
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0:
            out = proc.stdout.strip()
            if parse_json:
                return json.loads(out) if out else []
            return out
        last_err = (proc.stderr or proc.stdout or "").strip()
        if attempt < retries and any(tok in last_err.lower() for tok in TRANSIENT_DRIVE_ERRORS):
            time.sleep(0.8 * attempt)
            continue
        break
    raise RuntimeError(f"gdrive failed ({' '.join(args)}): {last_err}")


def drive_list_folder(folder_id: str) -> List[Dict[str, Any]]:
    items = run_gdrive(["readonly", "ls", folder_id], parse_json=True)
    return items if isinstance(items, list) else []


def drive_download_json(file_id: str) -> Dict[str, Any]:
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tf:
        tmp_path = Path(tf.name)
    try:
        run_gdrive(["readonly", "download", file_id, "--out", str(tmp_path)])
        return json.loads(tmp_path.read_text(encoding="utf-8-sig"))
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def drive_read_json(folder_id: str, filename: str) -> Optional[Dict[str, Any]]:
    if not drive_available():
        return None
    try:
        items = drive_list_folder(folder_id)
        match = next((it for it in items if it.get("name") == filename), None)
        if not match:
            return None
        return drive_download_json(match["id"])
    except Exception:
        return None


def drive_upsert_file(
    folder_id: str,
    filename: str,
    content_bytes: bytes,
    mime_type: Optional[str] = None,
) -> Optional[str]:
    if not drive_available():
        return None
    tmp_dir = Path(tempfile.mkdtemp(prefix="ag_creative_"))
    tmp_path = tmp_dir / filename
    try:
        tmp_path.write_bytes(content_bytes)
        items = drive_list_folder(folder_id)
        existing = next((it for it in items if it.get("name") == filename), None)
        if existing:
            args = ["mutate", "update", existing["id"], str(tmp_path)]
            if mime_type:
                args += ["--mime-type", mime_type]
            run_gdrive(args)
            return existing["id"]
        args = ["mutate", "upload", str(tmp_path), "--parent", folder_id]
        if mime_type:
            args += ["--mime-type", mime_type]
        out = run_gdrive(args)
        m = UPLOAD_ID_RE.search(out)
        return m.group(1) if m else None
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def drive_upsert_json(folder_id: str, filename: str, data: Dict[str, Any]) -> Optional[str]:
    return drive_upsert_file(
        folder_id,
        filename,
        json.dumps(data, indent=2).encode("utf-8"),
        mime_type="application/json",
    )


def drive_mkdir(name: str, parent_id: str) -> str:
    items = drive_list_folder(parent_id)
    existing = next(
        (it for it in items if it.get("name") == name and it.get("mimeType") == "application/vnd.google-apps.folder"),
        None,
    )
    if existing:
        return existing["id"]
    out = run_gdrive(["mutate", "mkdir", name, "--parent", parent_id])
    m = UPLOAD_ID_RE.search(out)
    if not m:
        raise RuntimeError(f"Could not parse created folder ID from: {out}")
    return m.group(1)


def _split_drive_subpath(subpath: str) -> List[str]:
    parts = [seg.strip() for seg in re.split(r"[/\\]+", (subpath or "").strip()) if seg.strip()]
    for seg in parts:
        if seg in (".", ".."):
            raise RuntimeError(f"Invalid subfolder segment: {seg!r}")
    return parts


def drive_mkdir_path(subpath: str, parent_id: str) -> str:
    cur = parent_id
    for seg in _split_drive_subpath(subpath):
        cur = drive_mkdir(seg, cur)
    return cur


def drive_find_subfolder(subpath: str, parent_id: str) -> Optional[str]:
    cur = parent_id
    for seg in _split_drive_subpath(subpath):
        items = drive_list_folder(cur)
        existing = next(
            (it for it in items if it.get("name") == seg and it.get("mimeType") == "application/vnd.google-apps.folder"),
            None,
        )
        if not existing:
            return None
        cur = existing["id"]
    return cur


def drive_upsert_path(
    folder_id: str,
    src_path: Path,
    filename: Optional[str] = None,
    mime_type: Optional[str] = None,
) -> Tuple[Optional[str], str]:
    """Stream-upload or update a file from disk without loading it into RAM."""
    if not drive_available():
        raise RuntimeError("gdrive CLI not found. Ensure the Google Drive plugin is connected.")
    if not src_path.is_file():
        raise RuntimeError(f"File not found: {src_path}")
    target_name = Path(filename).name if filename else src_path.name
    if not target_name or target_name in (".", ".."):
        raise RuntimeError(f"Invalid target filename: {filename!r}")
    if mime_type is None:
        guessed, _ = mimetypes.guess_type(target_name)
        mime_type = guessed

    items = drive_list_folder(folder_id)
    existing = next(
        (it for it in items if it.get("name") == target_name and it.get("mimeType") != "application/vnd.google-apps.folder"),
        None,
    )
    if existing:
        args = ["mutate", "update", existing["id"], str(src_path)]
        if mime_type:
            args += ["--mime-type", mime_type]
        run_gdrive(args)
        return existing["id"], "updated"

    tmp_dir: Optional[Path] = None
    upload_path = src_path
    try:
        if target_name != src_path.name:
            tmp_dir = Path(tempfile.mkdtemp(prefix="ag_creative_up_"))
            upload_path = tmp_dir / target_name
            try:
                os.link(src_path, upload_path)
            except OSError:
                shutil.copy2(src_path, upload_path)
        args = ["mutate", "upload", str(upload_path), "--parent", folder_id]
        if mime_type:
            args += ["--mime-type", mime_type]
        out = run_gdrive(args)
        m = UPLOAD_ID_RE.search(out)
        return (m.group(1) if m else None), "created"
    finally:
        if tmp_dir is not None:
            shutil.rmtree(tmp_dir, ignore_errors=True)


def drive_trash_named(folder_id: str, filename: str) -> bool:
    if not drive_available():
        return False
    try:
        items = drive_list_folder(folder_id)
        trashed = False
        for it in items:
            if it.get("name") == filename:
                run_gdrive(["mutate", "trash", it["id"]])
                trashed = True
        return trashed
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Generic Streamable HTTP MCP + OAuth 2.1 PKCE Provider Engine
# ---------------------------------------------------------------------------

class OAuthMCPProvider:
    def __init__(
        self,
        name: str,
        mcp_endpoint: str,
        prm_url: str,
        default_redirect_uri: str,
        default_scopes: str,
        use_cimd: bool = False,
        default_cimd_url: str = "",
        force_scopes: bool = False,
    ) -> None:
        self.name = name
        self.mcp_endpoint = mcp_endpoint
        self.prm_url = prm_url
        self.default_redirect_uri = default_redirect_uri
        self.default_scopes = default_scopes
        self.use_cimd = use_cimd
        self.default_cimd_url = default_cimd_url
        self.force_scopes = force_scopes

        self.local_session_path = CONFIG_DIR / f"{name}_session.json"
        self.local_pending_path = CONFIG_DIR / f"{name}_pending_auth.json"
        self.drive_session_name = f"{name}_oauth.json"
        self.drive_pending_name = f"{name}_pending_auth.json"

    def discover_oauth(self) -> Dict[str, Any]:
        resource = self.mcp_endpoint
        auth_server = ""
        scopes = self.default_scopes
        parsed_ep = urllib.parse.urlparse(self.mcp_endpoint)
        ep_origin = f"{parsed_ep.scheme}://{parsed_ep.netloc}"

        status, _, prm = http_json(self.prm_url, timeout=15.0)
        if status == 200 and isinstance(prm, dict):
            resource = prm.get("resource") or resource
            servers = prm.get("authorization_servers") or []
            if servers:
                auth_server = servers[0].rstrip("/")
            if not self.force_scopes and prm.get("scopes_supported"):
                scopes = " ".join(prm["scopes_supported"])

        if not auth_server:
            auth_server = ep_origin

        candidates = [
            f"{auth_server}/.well-known/oauth-authorization-server",
            f"{auth_server}/.well-known/openid-configuration",
        ]
        if ep_origin != auth_server:
            candidates.append(f"{ep_origin}/.well-known/oauth-authorization-server")

        asm = None
        for well_known in candidates:
            st, _, data = http_json(well_known, timeout=15.0)
            if st == 200 and isinstance(data, dict) and data.get("authorization_endpoint"):
                asm = data
                break

        if not asm:
            raise RuntimeError(f"Failed to discover OAuth metadata for {self.name} from {auth_server}")

        if not scopes and asm.get("scopes_supported"):
            scopes = " ".join(asm["scopes_supported"])

        return {
            "resource": resource,
            "issuer": asm.get("issuer") or auth_server,
            "authorization_endpoint": asm["authorization_endpoint"],
            "token_endpoint": asm["token_endpoint"],
            "registration_endpoint": asm.get("registration_endpoint"),
            "revocation_endpoint": asm.get("revocation_endpoint"),
            "client_id_metadata_document_supported": bool(asm.get("client_id_metadata_document_supported")),
            "scopes": scopes or self.default_scopes,
        }

    def register_dcr_client(
        self,
        registration_endpoint: str,
        redirect_uri: str,
        client_name: str,
        preferred_auth_method: str = "none",
    ) -> Dict[str, Any]:
        methods = [preferred_auth_method]
        if preferred_auth_method != "client_secret_post":
            methods.append("client_secret_post")
        last_status = 0
        last_data: Any = None
        for auth_method in methods:
            payload = {
                "client_name": client_name,
                "redirect_uris": [redirect_uri],
                "grant_types": ["authorization_code", "refresh_token"],
                "response_types": ["code"],
                "token_endpoint_auth_method": auth_method,
            }
            status, _, data = http_json(registration_endpoint, method="POST", json_body=payload, timeout=20.0)
            if status in (200, 201) and isinstance(data, dict) and data.get("client_id"):
                return data
            last_status, last_data = status, data
        raise RuntimeError(f"{self.name} Dynamic Client Registration failed (HTTP {last_status}): {last_data}")

    def load_session(self, sync_drive: bool = True) -> Optional[Dict[str, Any]]:
        local = read_json_if_exists(self.local_session_path)
        now = int(time.time())
        if local and local.get("access_token") and int(local.get("expires_at", 0)) > now + 120:
            return local
        if sync_drive:
            remote = drive_read_json(DRIVE_FOLDERS["auth"], self.drive_session_name)
            if remote and remote.get("access_token"):
                local_exp = int((local or {}).get("expires_at", 0))
                remote_exp = int(remote.get("expires_at", 0))
                if not local or remote_exp >= local_exp or remote.get("refresh_token") != local.get("refresh_token"):
                    write_secure_json(self.local_session_path, remote)
                    return remote
        return local

    def save_session(self, sess: Dict[str, Any], sync_drive: bool = True) -> None:
        write_secure_json(self.local_session_path, sess)
        if sync_drive and drive_available():
            try:
                drive_upsert_json(DRIVE_FOLDERS["auth"], self.drive_session_name, sess)
            except Exception:
                pass

    def load_pending(self) -> Optional[Dict[str, Any]]:
        pending = read_json_if_exists(self.local_pending_path)
        if pending:
            return pending
        pending = drive_read_json(DRIVE_FOLDERS["auth"], self.drive_pending_name)
        if pending:
            write_secure_json(self.local_pending_path, pending)
            return pending
        return None

    def start_auth(
        self,
        redirect_uri: str = "",
        client_id: str = "",
        client_name: str = CLIENT_NAME,
    ) -> Dict[str, Any]:
        meta = self.discover_oauth()
        redir = redirect_uri or self.default_redirect_uri
        cid = client_id.strip()
        csec = ""

        if not cid:
            if self.use_cimd or (meta.get("client_id_metadata_document_supported") and not meta.get("registration_endpoint")):
                cid = self.default_cimd_url
                if not cid:
                    raise RuntimeError(f"{self.name} requires a CIMD --client-id HTTPS URL.")
            else:
                existing = self.load_session(sync_drive=True)
                if existing and existing.get("client_id") and existing.get("redirect_uri") == redir:
                    cid = existing["client_id"]
                    csec = existing.get("client_secret") or ""
                else:
                    reg_ep = meta.get("registration_endpoint")
                    if not reg_ep:
                        raise RuntimeError(f"{self.name} OAuth server does not advertise registration_endpoint.")
                    dcr = self.register_dcr_client(reg_ep, redir, client_name)
                    cid = dcr["client_id"]
                    csec = dcr.get("client_secret") or ""

        verifier, challenge = pkce_pair()
        state = b64url(secrets.token_bytes(24))

        params = {
            "response_type": "code",
            "client_id": cid,
            "redirect_uri": redir,
            "scope": meta["scopes"],
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "state": state,
            "resource": meta["resource"],
        }
        authorize_url = f"{meta['authorization_endpoint']}?{urllib.parse.urlencode(params)}"

        pending = {
            "provider": self.name,
            "created_utc": utc_now_iso(),
            "client_id": cid,
            "client_secret": csec or None,
            "redirect_uri": redir,
            "code_verifier": verifier,
            "state": state,
            "issuer": meta["issuer"],
            "token_endpoint": meta["token_endpoint"],
            "revocation_endpoint": meta.get("revocation_endpoint"),
            "resource": meta["resource"],
            "scope": meta["scopes"],
        }
        write_secure_json(self.local_pending_path, pending)
        if drive_available():
            try:
                drive_upsert_json(DRIVE_FOLDERS["auth"], self.drive_pending_name, pending)
            except Exception:
                pass

        return {
            "status": "pending_user_login",
            "provider": self.name,
            "mcp_endpoint": self.mcp_endpoint,
            "authorize_url": authorize_url,
            "redirect_uri": redir,
            "next_step": (
                f"1. Open authorize_url in your browser and sign in / approve {self.name.title()}.\n"
                f"2. Your browser will redirect to {redir}?code=... (an expected localhost error page).\n"
                f"3. Copy the FULL address bar URL and paste it back to Antigravity.\n"
                f"4. Antigravity runs: {self.name} auth finish '<pasted_callback_url>'"
            ),
        }

    def finish_auth(self, raw_callback: str) -> Dict[str, Any]:
        pending = self.load_pending()
        if not pending:
            raise RuntimeError(f"No pending OAuth login found for {self.name}. Run `{self.name} auth start` first.")

        raw = raw_callback.strip().strip('"').strip("'")
        code = ""
        returned_state = ""
        returned_iss = ""

        if raw.startswith("http://") or raw.startswith("https://") or "?" in raw:
            parsed = urllib.parse.urlparse(raw)
            qs = urllib.parse.parse_qs(parsed.query)
            if "error" in qs:
                err = qs.get("error", ["unknown"])[0]
                desc = qs.get("error_description", [""])[0]
                raise RuntimeError(f"{self.name} OAuth error '{err}': {desc}")
            code = (qs.get("code") or [""])[0]
            returned_state = (qs.get("state") or [""])[0]
            returned_iss = (qs.get("iss") or [""])[0]
        else:
            code = raw

        if not code:
            raise RuntimeError("Could not find `code` parameter in the pasted callback URL.")
        if returned_state and returned_state != pending["state"]:
            raise RuntimeError("OAuth state mismatch! Run `auth start` again and use the newest sign-in URL.")
        if returned_iss and returned_iss.rstrip("/") != pending["issuer"].rstrip("/"):
            raise RuntimeError(
                f"RFC 9207 issuer mismatch: expected '{pending['issuer']}', got '{returned_iss}'."
            )

        form = {
            "grant_type": "authorization_code",
            "client_id": pending["client_id"],
            "code": code,
            "redirect_uri": pending["redirect_uri"],
            "code_verifier": pending["code_verifier"],
            "resource": pending["resource"],
        }
        if pending.get("client_secret"):
            form["client_secret"] = pending["client_secret"]
        status, _, data = http_json(pending["token_endpoint"], method="POST", form_body=form, timeout=25.0)
        if status != 200 or not isinstance(data, dict) or not data.get("access_token"):
            raise RuntimeError(f"{self.name} token exchange failed (HTTP {status}): {data}")

        now = int(time.time())
        expires_in = int(data.get("expires_in", 3600))
        sess = {
            "provider": self.name,
            "authenticated_utc": utc_now_iso(),
            "client_id": pending["client_id"],
            "client_secret": pending.get("client_secret"),
            "redirect_uri": pending["redirect_uri"],
            "issuer": pending["issuer"],
            "token_endpoint": pending["token_endpoint"],
            "revocation_endpoint": pending.get("revocation_endpoint"),
            "resource": pending["resource"],
            "token_type": data.get("token_type", "Bearer"),
            "scope": data.get("scope", pending.get("scope", self.default_scopes)),
            "access_token": data["access_token"],
            "refresh_token": data.get("refresh_token"),
            "expires_at": now + expires_in,
        }
        self.save_session(sess, sync_drive=True)

        if self.local_pending_path.exists():
            self.local_pending_path.unlink()
        drive_trash_named(DRIVE_FOLDERS["auth"], self.drive_pending_name)

        client = StreamableMCPClient(self.mcp_endpoint, provider=self)
        init_info = client.initialize()
        tools = client.list_tools()

        return {
            "status": "connected",
            "provider": self.name,
            "mcp_endpoint": self.mcp_endpoint,
            "server_info": init_info.get("serverInfo"),
            "tools_count": len(tools),
            "tool_names": [t.get("name") for t in tools[:50]],
            "has_refresh_token": bool(sess.get("refresh_token")),
            "drive_persistence": drive_available(),
        }

    def refresh_token(self, sess: Dict[str, Any], allow_drive_resync: bool = True) -> Dict[str, Any]:
        rt = sess.get("refresh_token")
        if not rt:
            raise RuntimeError(f"No refresh_token stored for {self.name}. Run `{self.name} auth start` to sign in again.")
        form = {
            "grant_type": "refresh_token",
            "client_id": sess["client_id"],
            "refresh_token": rt,
            "resource": sess.get("resource", self.mcp_endpoint),
        }
        if sess.get("client_secret"):
            form["client_secret"] = sess["client_secret"]
        status, _, data = http_json(sess["token_endpoint"], method="POST", form_body=form, timeout=25.0)
        if status != 200 or not isinstance(data, dict) or not data.get("access_token"):
            if allow_drive_resync and drive_available():
                remote = drive_read_json(DRIVE_FOLDERS["auth"], self.drive_session_name)
                if remote and remote.get("access_token"):
                    now_chk = int(time.time())
                    if int(remote.get("expires_at", 0)) > now_chk + 60:
                        write_secure_json(self.local_session_path, remote)
                        return remote
                    if remote.get("refresh_token") and remote.get("refresh_token") != rt:
                        write_secure_json(self.local_session_path, remote)
                        return self.refresh_token(remote, allow_drive_resync=False)
            raise RuntimeError(
                f"{self.name} token refresh failed (HTTP {status}): {data}. Run `{self.name} auth start` to reconnect."
            )
        now = int(time.time())
        expires_in = int(data.get("expires_in", 3600))
        updated = dict(sess)
        updated["access_token"] = data["access_token"]
        if data.get("refresh_token"):
            updated["refresh_token"] = data["refresh_token"]
        updated["token_type"] = data.get("token_type", "Bearer")
        updated["scope"] = data.get("scope", sess.get("scope", self.default_scopes))
        updated["expires_at"] = now + expires_in
        updated["refreshed_utc"] = utc_now_iso()
        self.save_session(updated, sync_drive=True)
        return updated

    def get_valid_session(self, force_refresh: bool = False) -> Dict[str, Any]:
        sess = self.load_session(sync_drive=True)
        if not sess or not sess.get("access_token"):
            raise RuntimeError(
                f"Not signed into {self.name} MCP yet. Run `{self.name} auth start` to get a 1-click sign-in link."
            )
        now = int(time.time())
        expires_at = int(sess.get("expires_at", 0))
        if force_refresh or (expires_at and now >= expires_at - 120):
            if sess.get("refresh_token"):
                sess = self.refresh_token(sess)
        return sess

    def logout(self) -> Dict[str, Any]:
        sess = self.load_session(sync_drive=True)
        revoked = False
        if sess and sess.get("revocation_endpoint"):
            tok = sess.get("refresh_token") or sess.get("access_token")
            if tok:
                try:
                    st, _, _ = http_json(
                        sess["revocation_endpoint"],
                        method="POST",
                        form_body={"client_id": sess["client_id"], "token": tok},
                        timeout=15.0,
                    )
                    revoked = st in (200, 204)
                except Exception:
                    pass
        for p in (self.local_session_path, self.local_pending_path):
            if p.exists():
                p.unlink()
        drive_trash_named(DRIVE_FOLDERS["auth"], self.drive_session_name)
        drive_trash_named(DRIVE_FOLDERS["auth"], self.drive_pending_name)
        return {"status": "logged_out", "provider": self.name, "revoked_upstream": revoked}


class StreamableMCPClient:
    def __init__(self, endpoint: str, provider: Optional[OAuthMCPProvider] = None) -> None:
        self.endpoint = endpoint
        self.provider = provider
        self.session: Optional[Dict[str, Any]] = provider.get_valid_session() if provider else None
        self.mcp_session_id: Optional[str] = None
        self._req_id = 0
        self._initialized = False

    def _next_id(self) -> int:
        self._req_id += 1
        return self._req_id

    @staticmethod
    def _parse_mcp_body(content_type: str, raw: bytes) -> List[Dict[str, Any]]:
        text = raw.decode("utf-8", errors="replace").strip()
        if not text:
            return []
        if "text/event-stream" in content_type.lower() or text.startswith("event:") or text.startswith("data:"):
            events: List[Dict[str, Any]] = []
            data_lines: List[str] = []
            for line in text.splitlines():
                if line.startswith("data:"):
                    data_lines.append(line[5:].lstrip())
                elif line.strip() == "" and data_lines:
                    chunk = "\n".join(data_lines).strip()
                    data_lines = []
                    if chunk:
                        try:
                            events.append(json.loads(chunk))
                        except json.JSONDecodeError:
                            pass
            if data_lines:
                chunk = "\n".join(data_lines).strip()
                if chunk:
                    try:
                        events.append(json.loads(chunk))
                    except json.JSONDecodeError:
                        pass
            return events
        parsed = json.loads(text)
        return parsed if isinstance(parsed, list) else [parsed]

    def _post_rpc(
        self,
        payload: Dict[str, Any],
        allow_retry_401: bool = True,
        timeout: float = 120.0,
    ) -> List[Dict[str, Any]]:
        headers: Dict[str, str] = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": MCP_PROTOCOL_VERSION,
        }
        if self.session and self.session.get("access_token"):
            headers["Authorization"] = f"Bearer {self.session['access_token']}"
        if self.mcp_session_id:
            headers["Mcp-Session-Id"] = self.mcp_session_id

        status, resp_headers, raw = http_request(
            self.endpoint,
            method="POST",
            headers=headers,
            body=json.dumps(payload).encode("utf-8"),
            timeout=timeout,
        )

        if status == 401 and allow_retry_401 and self.provider and self.session and self.session.get("refresh_token"):
            self.session = self.provider.refresh_token(self.session)
            self.mcp_session_id = None
            self._initialized = False
            if payload.get("method") != "initialize":
                self.initialize()
            return self._post_rpc(payload, allow_retry_401=False, timeout=timeout)

        if resp_headers.get("mcp-session-id"):
            self.mcp_session_id = resp_headers["mcp-session-id"]

        if status == 202:
            return []
        if status >= 400:
            snippet = raw.decode("utf-8", errors="replace")[:600]
            raise RuntimeError(f"MCP HTTP {status} ({self.endpoint}): {snippet}")

        return self._parse_mcp_body(resp_headers.get("content-type", ""), raw)

    def initialize(self) -> Dict[str, Any]:
        if self._initialized:
            return {}
        req_id = self._next_id()
        msgs = self._post_rpc(
            {
                "jsonrpc": "2.0",
                "id": req_id,
                "method": "initialize",
                "params": {
                    "protocolVersion": MCP_PROTOCOL_VERSION,
                    "capabilities": {},
                    "clientInfo": {"name": CLIENT_NAME, "version": VERSION},
                },
            }
        )
        result = next((m.get("result", {}) for m in msgs if m.get("id") == req_id), {})
        try:
            self._post_rpc({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}})
        except Exception:
            pass
        self._initialized = True
        return result

    def rpc(self, method: str, params: Optional[Dict[str, Any]] = None, timeout: float = 120.0) -> Any:
        self.initialize()
        req_id = self._next_id()
        msgs = self._post_rpc(
            {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}},
            timeout=timeout,
        )
        for msg in msgs:
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"MCP error ({method}): {json.dumps(msg['error'])}")
                return msg.get("result")
        return msgs[-1].get("result") if msgs else None

    def list_tools(self) -> List[Dict[str, Any]]:
        tools: List[Dict[str, Any]] = []
        cursor: Optional[str] = None
        while True:
            params: Dict[str, Any] = {}
            if cursor:
                params["cursor"] = cursor
            res = self.rpc("tools/list", params)
            if not isinstance(res, dict):
                break
            tools.extend(res.get("tools", []))
            cursor = res.get("nextCursor")
            if not cursor:
                break
        return tools

    def call_tool(self, name: str, arguments: Optional[Dict[str, Any]] = None, timeout: float = 180.0) -> Any:
        return self.rpc("tools/call", {"name": name, "arguments": arguments or {}}, timeout=timeout)


ENVATO_PROVIDER = OAuthMCPProvider(
    name="envato",
    mcp_endpoint=ENVATO_MCP_ENDPOINT,
    prm_url=ENVATO_PRM_URL,
    default_redirect_uri=ENVATO_DEFAULT_REDIRECT_URI,
    default_scopes="mcp",
    use_cimd=False,
)

STORYBLOCKS_PROVIDER = OAuthMCPProvider(
    name="storyblocks",
    mcp_endpoint=STORYBLOCKS_MCP_ENDPOINT,
    prm_url=STORYBLOCKS_PRM_URL,
    default_redirect_uri=STORYBLOCKS_DEFAULT_REDIRECT_URI,
    default_scopes=STORYBLOCKS_DEFAULT_SCOPES,
    use_cimd=True,
    default_cimd_url=STORYBLOCKS_DEFAULT_CIMD_URL,
)

FREEPIK_PROVIDER = OAuthMCPProvider(
    name="freepik",
    mcp_endpoint=FREEPIK_MCP_ENDPOINT,
    prm_url=FREEPIK_PRM_URL,
    default_redirect_uri=FREEPIK_DEFAULT_REDIRECT_URI,
    default_scopes=FREEPIK_DEFAULT_SCOPES,
    use_cimd=False,
    force_scopes=True,
)

FRAMEIO_PROVIDER = OAuthMCPProvider(
    name="frameio",
    mcp_endpoint=FRAMEIO_MCP_ENDPOINT,
    prm_url=FRAMEIO_PRM_URL,
    default_redirect_uri=FRAMEIO_DEFAULT_REDIRECT_URI,
    default_scopes=FRAMEIO_DEFAULT_SCOPES,
    use_cimd=False,
    force_scopes=True,
)

FRAMEKIT_PROVIDER = OAuthMCPProvider(
    name="framekit",
    mcp_endpoint=FRAMEKIT_MCP_ENDPOINT,
    prm_url=FRAMEKIT_PRM_URL,
    default_redirect_uri=FRAMEKIT_DEFAULT_REDIRECT_URI,
    default_scopes=FRAMEKIT_DEFAULT_SCOPES,
    use_cimd=False,
    force_scopes=True,
)

CLOUDFLARE_PROVIDER = OAuthMCPProvider(
    name="cloudflare",
    mcp_endpoint=CLOUDFLARE_MCP_ENDPOINT,
    prm_url=CLOUDFLARE_PRM_URL,
    default_redirect_uri=CLOUDFLARE_DEFAULT_REDIRECT_URI,
    default_scopes=CLOUDFLARE_DEFAULT_SCOPES,
    use_cimd=False,
    force_scopes=True,
)


# ---------------------------------------------------------------------------
# Search URL Builders (for Chrome Browser Companion)
# ---------------------------------------------------------------------------

def build_search_url(provider: str, query: str, category: str = "video") -> str:
    q_enc = urllib.parse.quote(query.strip())
    q_plus = urllib.parse.quote_plus(query.strip())
    cat = (category or "video").lower().strip()

    if provider == "storyblocks":
        if cat in ("audio", "music"):
            return f"https://www.storyblocks.com/audio/search/{q_enc}?media-type=music"
        if cat in ("sfx", "sound-effects", "sound_effects"):
            return f"https://www.storyblocks.com/audio/search/{q_enc}?media-type=sound-effects"
        if cat in ("image", "images", "photo", "photos"):
            return f"https://www.storyblocks.com/images/search/{q_enc}"
        if cat in ("template", "templates", "after-effects", "premiere"):
            return f"https://www.storyblocks.com/video/search/{q_enc}?media-type=templates"
        return f"https://www.storyblocks.com/video/search/{q_enc}"

    if provider == "envato":
        cat_map = {
            "video": "stock-video",
            "stock-video": "stock-video",
            "footage": "stock-video",
            "templates": "video-templates",
            "video-templates": "video-templates",
            "music": "audio",
            "audio": "audio",
            "sfx": "sound-effects",
            "sound-effects": "sound-effects",
            "photos": "photos",
            "photo": "photos",
            "graphics": "graphics",
            "3d": "3d",
            "fonts": "fonts",
            "all": "all-items",
        }
        seg = cat_map.get(cat, "stock-video")
        return f"https://elements.envato.com/{seg}/{q_plus}"

    if provider == "artlist":
        if cat in ("sfx", "sound-effects", "sound_effects"):
            return f"https://artlist.io/sfx/search?terms={q_plus}"
        if cat in ("video", "footage", "stock-footage", "stock-video"):
            return f"https://artlist.io/stock-footage/search?terms={q_plus}"
        if cat in ("template", "templates", "video-templates"):
            return f"https://artlist.io/video-templates/search?terms={q_plus}"
        if cat in ("ai", "ai-video"):
            return "https://artlist.io/ai/video-generator"
        return f"https://artlist.io/royalty-free-music/search?terms={q_plus}"

    if provider == "motionarray":
        cat_pages = {
            "video": "stock-video",
            "footage": "stock-video",
            "stock-video": "stock-video",
            "motion-graphics": "stock-motion-graphics",
            "stock-motion-graphics": "stock-motion-graphics",
            "ae": "after-effects-templates",
            "after-effects": "after-effects-templates",
            "after-effects-templates": "after-effects-templates",
            "ae-presets": "after-effects-presets",
            "premiere": "premiere-pro-templates",
            "premiere-pro": "premiere-pro-templates",
            "premiere-pro-templates": "premiere-pro-templates",
            "premiere-presets": "premiere-pro-presets",
            "mogrt": "motion-graphics-templates",
            "mogrts": "motion-graphics-templates",
            "motion-graphics-templates": "motion-graphics-templates",
            "davinci": "davinci-resolve-templates",
            "resolve": "davinci-resolve-templates",
            "davinci-resolve": "davinci-resolve-templates",
            "davinci-macros": "davinci-resolve-macros",
            "fcp": "final-cut-pro-templates",
            "final-cut": "final-cut-pro-templates",
            "music": "royalty-free-music",
            "audio": "royalty-free-music",
            "sfx": "sound-effects",
            "sound-effects": "sound-effects",
            "photo": "stock-photos",
            "photos": "stock-photos",
            "graphics": "graphics",
            "lut": "luts",
            "luts": "luts",
        }
        q_clean = query.strip()
        if not q_clean:
            seg = cat_pages.get(cat, "browse")
            return f"https://motionarray.com/{seg}/"
        if cat in ("preset", "presets"):
            return f"https://motionarray.com/browse/search/{q_enc}/?category=presets"
        return f"https://motionarray.com/browse/search/{q_enc}/"

    if provider == "istock":
        q_clean = query.strip()
        if not q_clean:
            if cat in ("photo", "photos", "image", "images", "photography"):
                return "https://www.istockphoto.com/stock-photos"
            return "https://www.istockphoto.com/"
        if cat in ("video", "videos", "footage", "stock-video", "film"):
            return f"https://www.istockphoto.com/search/2/film?phrase={q_plus}"
        if cat in ("photo", "photos", "photography"):
            return f"https://www.istockphoto.com/search/2/image?mediatype=photography&phrase={q_plus}"
        if cat in ("illustration", "illustrations"):
            return f"https://www.istockphoto.com/search/2/image?mediatype=illustration&phrase={q_plus}"
        if cat in ("vector", "vectors", "svg", "eps", "graphics"):
            return f"https://www.istockphoto.com/search/2/image?mediatype=vector&phrase={q_plus}"
        if cat in ("image", "images"):
            return f"https://www.istockphoto.com/search/2/image?phrase={q_plus}"
        return f"https://www.istockphoto.com/search/2/image-film?phrase={q_plus}"

    if provider in ("freepik", "magnific"):
        if cat in ("video", "footage", "stock-video"):
            return f"https://www.freepik.com/videos/search?format=search&query={q_plus}"
        if cat in ("vector", "vectors", "svg"):
            return f"https://www.freepik.com/search?format=search&query={q_plus}&type=vector"
        if cat in ("photo", "photos", "image", "images"):
            return f"https://www.freepik.com/search?format=search&query={q_plus}&type=photo"
        if cat in ("icon", "icons"):
            return f"https://www.freepik.com/search?format=search&query={q_plus}&type=icon"
        return f"https://www.freepik.com/search?format=search&query={q_plus}"

    return "https://flow.google.com/"


# ---------------------------------------------------------------------------
# Command Implementations — Shared MCP Helpers
# ---------------------------------------------------------------------------

def _handle_provider_auth_status(provider: OAuthMCPProvider, verify: bool = False, refresh: bool = False) -> Tuple[int, Dict[str, Any]]:
    sess = provider.load_session(sync_drive=True)
    if not sess or not sess.get("access_token"):
        return 1, {
            "provider": provider.name,
            "status": "disconnected",
            "mcp_endpoint": provider.mcp_endpoint,
            "message": f"Not signed in yet. Run `{provider.name} auth start` to generate a 1-click OAuth link.",
        }

    now = int(time.time())
    expires_at = int(sess.get("expires_at", 0))
    refreshed = False
    if refresh or (expires_at and now >= expires_at - 120 and sess.get("refresh_token")):
        sess = provider.refresh_token(sess)
        expires_at = int(sess.get("expires_at", 0))
        refreshed = True

    remaining = max(0, expires_at - int(time.time())) if expires_at else None
    out: Dict[str, Any] = {
        "provider": provider.name,
        "status": "connected",
        "mcp_endpoint": provider.mcp_endpoint,
        "authenticated_utc": sess.get("authenticated_utc"),
        "refreshed_now": refreshed,
        "expires_in_sec": remaining,
        "has_refresh_token": bool(sess.get("refresh_token")),
        "scope": sess.get("scope"),
    }
    if verify:
        client = StreamableMCPClient(provider.mcp_endpoint, provider=provider)
        tools = client.list_tools()
        out["live_verified"] = True
        out["tools_count"] = len(tools)
    return 0, out


def _handle_provider_tools(client: StreamableMCPClient, filter_str: str = "", schema_name: str = "") -> int:
    tools = client.list_tools()
    if schema_name:
        match = next((t for t in tools if t.get("name") == schema_name), None)
        if not match:
            raise RuntimeError(f"Tool '{schema_name}' not found on {client.endpoint}.")
        print(json.dumps(match, indent=2))
        return 0
    needle = (filter_str or "").lower().strip()
    filtered = [
        {
            "name": t.get("name"),
            "description": (t.get("description") or "").splitlines()[0][:180],
        }
        for t in tools
        if not needle
        or needle in (t.get("name") or "").lower()
        or needle in (t.get("description") or "").lower()
    ]
    print(json.dumps({"endpoint": client.endpoint, "total": len(tools), "matched": len(filtered), "tools": filtered}, indent=2))
    return 0


def _handle_provider_call(client: StreamableMCPClient, tool_name: str, args_json: str, args_file: str, timeout: float) -> int:
    if args_file:
        tool_args = json.loads(Path(args_file).read_text(encoding="utf-8"))
    elif args_json:
        tool_args = json.loads(args_json)
    else:
        tool_args = {}
    res = client.call_tool(tool_name, tool_args, timeout=timeout)
    print(json.dumps(res, indent=2))
    return 0


def _handle_download(url: str, out_dir_str: str, filename: str, archive_folder_key: Optional[str]) -> int:
    out_dir = Path(out_dir_str)
    out_dir.mkdir(parents=True, exist_ok=True)
    parsed = urllib.parse.urlparse(url)
    fname = filename or os.path.basename(parsed.path) or f"asset_{int(time.time())}.bin"
    dest = out_dir / fname

    status, headers, data = http_request(url, method="GET", timeout=300.0)
    if status >= 400:
        raise RuntimeError(f"Download failed (HTTP {status}) for {url}")
    dest.write_bytes(data)

    drive_id = None
    if archive_folder_key and drive_available():
        drive_id = drive_upsert_file(DRIVE_FOLDERS[archive_folder_key], fname, data)

    print(
        json.dumps(
            {
                "status": "downloaded",
                "local_path": str(dest),
                "filename": fname,
                "size_bytes": len(data),
                "sha256": sha256_file(dest),
                "content_type": headers.get("content-type"),
                "drive_file_id": drive_id,
            },
            indent=2,
        )
    )
    return 0


# ---------------------------------------------------------------------------
# Unified Status Command
# ---------------------------------------------------------------------------

def _get_bridge_heartbeat() -> Dict[str, Any]:
    if not drive_available():
        return {"status": "gdrive_disconnected"}
    items = drive_list_folder(DRIVE_FOLDERS["status"])
    hb_item = next((it for it in items if it.get("name") == "heartbeat.json"), None)
    if not hb_item:
        return {
            "status": "not_installed_yet",
            "message": "Run Install.bat from Antigravity_Creative_Bridge/Plugin_Package/ and load chrome_extension in Chrome.",
            "plugin_folder_url": f"https://drive.google.com/drive/folders/{DRIVE_FOLDERS['plugin_package']}",
        }
    data = drive_download_json(hb_item["id"])
    ts = parse_iso_utc(data.get("timestamp_utc", ""))
    age_sec = int((utc_now() - ts).total_seconds()) if ts else None
    effective = data.get("status", "unknown")
    if effective == "online" and age_sec is not None and age_sec > 300:
        effective = "stale"
    data["effective_status"] = effective
    data["heartbeat_age_sec"] = age_sec
    return data


def _safe_provider_status(provider: OAuthMCPProvider, verify: bool = False) -> Dict[str, Any]:
    try:
        _, st = _handle_provider_auth_status(provider, verify=verify)
        return st
    except Exception as exc:
        return {
            "provider": provider.name,
            "status": "error",
            "mcp_endpoint": provider.mcp_endpoint,
            "error": str(exc),
        }


def _mask_sume_key(key: str) -> str:
    k = (key or "").strip()
    if len(k) <= 8:
        return "****"
    prefix = k.split("_", 2)
    head = "_".join(prefix[:2]) + "_" if len(prefix) >= 2 else k[:4]
    return f"{head}****{k[-4:]}"


def _find_sume_bin() -> Optional[str]:
    for cand in (
        str(Path.home() / ".sume" / "bin" / "sume"),
        str(Path.home() / ".local" / "bin" / "sume"),
        shutil.which("sume") or "",
    ):
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return None


def _ensure_sume_binary() -> str:
    found = _find_sume_bin()
    if found:
        return found
    proc = subprocess.run(
        ["sh", "-c", f"curl -fsSL {SUME_INSTALL_URL} | sh"],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to install Sume CLI: {(proc.stderr or proc.stdout).strip()[:400]}")
    found = _find_sume_bin()
    if not found:
        raise RuntimeError("Sume CLI installer finished but binary was not found at ~/.sume/bin/sume.")
    return found


def _load_sume_auth(sync_drive: bool = True) -> Optional[Dict[str, Any]]:
    data = read_json_if_exists(SUME_LOCAL_AUTH_PATH)
    if data and data.get("keys"):
        return data
    if sync_drive and drive_available():
        remote = drive_read_json(DRIVE_FOLDERS["auth"], SUME_DRIVE_AUTH_NAME)
        if remote and remote.get("keys"):
            write_secure_json(SUME_LOCAL_AUTH_PATH, remote)
            return remote
    return None


def _save_sume_auth(data: Dict[str, Any], sync_drive: bool = True) -> None:
    write_secure_json(SUME_LOCAL_AUTH_PATH, data)
    if sync_drive and drive_available():
        try:
            drive_upsert_json(DRIVE_FOLDERS["auth"], SUME_DRIVE_AUTH_NAME, data)
        except Exception:
            pass


def _ordered_sume_keys(auth: Dict[str, Any]) -> List[Dict[str, Any]]:
    keys = [k for k in (auth.get("keys") or []) if k.get("api_key")]
    active = auth.get("active_slot") or "primary"
    keys.sort(key=lambda x: (0 if x.get("slot") == active else (1 if x.get("slot") == "primary" else 2)))
    return keys


def _sume_balance(api_key: str) -> Optional[Dict[str, Any]]:
    st, _, data = http_json(
        f"{SUME_API_BASE_URL}/v1/open/balance",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=10.0,
    )
    if st == 200 and isinstance(data, dict) and isinstance(data.get("data"), dict):
        d = data["data"]
        return {
            "key_type": "dashboard_api_key",
            "balance_usd": round(float(d.get("balance", 0.0)), 4),
            "usage_this_month_usd": round(float(d.get("usage_this_month", 0.0)), 4),
            "currency": d.get("currency", "USD"),
            "billing_type": d.get("billing_type"),
        }
    st2, _, data2 = http_json(
        f"{SUME_API_BASE_URL}/v1/balance",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=10.0,
    )
    if st2 == 200 and isinstance(data2, dict) and isinstance(data2.get("data"), dict):
        bal = data2["data"].get("balance") or {}
        usd_val = bal.get("available_usd")
        return {
            "key_type": "developer_api_key",
            "balance_usd": round(float(usd_val), 4) if usd_val is not None else None,
            "available_credits": bal.get("available_credits"),
            "state": bal.get("state"),
            "currency": "USD",
        }
    return None


def _get_sume_status(verify: bool = False) -> Dict[str, Any]:
    sume_bin = _find_sume_bin()
    auth = _load_sume_auth(sync_drive=True)
    if not auth or not auth.get("keys"):
        return {
            "provider": "sume",
            "status": "disconnected",
            "cli_installed": bool(sume_bin),
            "base_url": SUME_API_BASE_URL,
            "message": "No Sume API key saved yet. Create a sume_live_... key at https://www.sume.com/dashboard/api-keys.",
        }
    slots = []
    for entry in _ordered_sume_keys(auth):
        item: Dict[str, Any] = {
            "slot": entry.get("slot", "primary"),
            "key": _mask_sume_key(entry["api_key"]),
        }
        if verify:
            bal = _sume_balance(entry["api_key"])
            item["valid"] = bal is not None
            if bal:
                item.update(bal)
        slots.append(item)
    return {
        "provider": "sume",
        "status": "connected",
        "cli_installed": bool(sume_bin),
        "cli_path": sume_bin,
        "base_url": auth.get("base_url", SUME_API_BASE_URL),
        "active_slot": auth.get("active_slot", "primary"),
        "keys": slots,
        "backup_fallback_ready": len(slots) > 1,
    }


def cmd_sume_ensure(args: argparse.Namespace) -> int:
    sume_bin = _ensure_sume_binary()
    auth = _load_sume_auth(sync_drive=True)
    if not auth or not auth.get("keys"):
        raise RuntimeError("No Sume API key found locally or in Drive _auth/sume_auth.json.")
    ordered = _ordered_sume_keys(auth)
    chosen = None
    for entry in ordered:
        env = os.environ.copy()
        env["NO_COLOR"] = "1"
        p = subprocess.run(
            [sume_bin, "auth", "login", "--with-key"],
            input=entry["api_key"] + "\n",
            capture_output=True,
            text=True,
            env=env,
        )
        if p.returncode == 0:
            chosen = entry
            break
    if not chosen:
        raise RuntimeError("All stored Sume API keys were rejected by https://api.sume.com.")
    if chosen.get("slot") != auth.get("active_slot"):
        auth["active_slot"] = chosen.get("slot", "primary")
        _save_sume_auth(auth, sync_drive=True)
    print(json.dumps({"status": "ready", **_get_sume_status(verify=True)}, indent=2))
    return 0


def cmd_sume_status(args: argparse.Namespace) -> int:
    print(json.dumps(_get_sume_status(verify=not args.no_verify), indent=2))
    return 0


def cmd_sume_doctor(args: argparse.Namespace) -> int:
    sume_bin = _ensure_sume_binary()
    auth = _load_sume_auth(sync_drive=True) or {}
    raw_keys = [k["api_key"] for k in auth.get("keys", []) if k.get("api_key")]
    env = os.environ.copy()
    env["NO_COLOR"] = "1"
    p = subprocess.run([sume_bin, "doctor"], capture_output=True, text=True, env=env)
    out = p.stdout
    err = p.stderr
    for rk in raw_keys:
        out = out.replace(rk, _mask_sume_key(rk))
        err = err.replace(rk, _mask_sume_key(rk))
    if out:
        print(out, end="")
    if err:
        print(err, file=sys.stderr, end="")
    return p.returncode


def cmd_sume_set_key(args: argparse.Namespace) -> int:
    raw = sys.stdin.read().strip() if args.stdin else (args.key or "").strip()
    if not raw:
        raise RuntimeError("Empty API key. Pass via --stdin or --key.")
    sume_bin = _ensure_sume_binary()
    env = os.environ.copy()
    env["NO_COLOR"] = "1"
    env["SUME_API_KEY"] = raw
    chk = subprocess.run([sume_bin, "auth", "status", "--json"], capture_output=True, text=True, env=env)
    if chk.returncode != 0:
        raise RuntimeError(f"Sume rejected {_mask_sume_key(raw)} (exit {chk.returncode}). Expect a live sume_live_... key.")
    auth = _load_sume_auth(sync_drive=True) or {"provider": "sume", "base_url": SUME_API_BASE_URL, "active_slot": "primary", "keys": []}
    keys = [k for k in auth.get("keys", []) if k.get("slot") != args.slot]
    keys.append({"slot": args.slot, "label": _mask_sume_key(raw), "api_key": raw})
    auth["keys"] = keys
    if args.slot == "primary" or len(keys) == 1:
        auth["active_slot"] = args.slot
        subprocess.run([sume_bin, "auth", "login", "--with-key"], input=raw + "\n", capture_output=True, text=True)
    _save_sume_auth(auth, sync_drive=True)
    print(json.dumps({"status": "saved", "slot": args.slot, **_get_sume_status(verify=True)}, indent=2))
    return 0


def cmd_sume_exec(args: argparse.Namespace) -> int:
    sume_args = list(args.sume_args or [])
    if sume_args and sume_args[0] == "--":
        sume_args = sume_args[1:]
    if not sume_args:
        raise RuntimeError("Pass Sume CLI arguments after `--`, e.g. `sume exec -- models --brief`.")
    sume_bin = _ensure_sume_binary()
    auth = _load_sume_auth(sync_drive=True)
    if not auth or not auth.get("keys"):
        raise RuntimeError("No Sume API key saved. Run `sume set-key --slot primary --stdin`.")
    ordered = _ordered_sume_keys(auth)
    last_rc = 1
    for idx, entry in enumerate(ordered):
        env = os.environ.copy()
        env["NO_COLOR"] = "1"
        env["SUME_API_KEY"] = entry["api_key"]
        p = subprocess.run([sume_bin] + sume_args, capture_output=True, text=True, env=env)
        last_rc = p.returncode
        # Exit 3 = key/auth error, Exit 7 = balance/cap error -> auto-fallback to backup key!
        if p.returncode in (3, 7) and idx + 1 < len(ordered):
            continue
        out = p.stdout.replace(entry["api_key"], _mask_sume_key(entry["api_key"]))
        err = p.stderr.replace(entry["api_key"], _mask_sume_key(entry["api_key"]))
        if out:
            print(out, end="")
        if err:
            print(err, file=sys.stderr, end="")
        return p.returncode
    return last_rc


def cmd_status(args: argparse.Namespace) -> int:
    env_status = _safe_provider_status(ENVATO_PROVIDER, verify=args.verify)
    sb_status = _safe_provider_status(STORYBLOCKS_PROVIDER, verify=args.verify)
    fp_status = _safe_provider_status(FREEPIK_PROVIDER, verify=args.verify)
    fio_status = _safe_provider_status(FRAMEIO_PROVIDER, verify=args.verify)
    fk_status = _safe_provider_status(FRAMEKIT_PROVIDER, verify=args.verify)
    cf_status = _safe_provider_status(CLOUDFLARE_PROVIDER, verify=args.verify)
    colab_status = _safe_colab_status(verify=args.verify)
    sume_status = _get_sume_status(verify=args.verify)
    yt_status = _safe_youtube_status(verify=args.verify)
    slack_status = _safe_slack_status(verify=args.verify)
    bridge_hb = _get_bridge_heartbeat()

    out = {
        "version": VERSION,
        "bridge_root_url": f"https://drive.google.com/drive/folders/{DRIVE_FOLDERS['root']}",
        "storyblocks_mcp": sb_status,
        "freepik_mcp": fp_status,
        "frameio_mcp": fio_status,
        "framekit_digisell_mcp": fk_status,
        "cloudflare_mcp": cf_status,
        "colab_mcp": colab_status,
        "sume_cli": sume_status,
        "youtube_oauth": yt_status,
        "slack": slack_status,
        "seamlift_drive_sync": {
            "status": "ready_zero_pc",
            "official_mcp_available": False,
            "folder_name": "Antigravity_Creative_Bridge/Seamlift_Sync",
            "folder_id": DRIVE_FOLDERS["seamlift_sync"],
            "folder_url": f"https://drive.google.com/drive/folders/{DRIVE_FOLDERS['seamlift_sync']}",
            "commands": ["seamlift push", "seamlift ls", "seamlift read"],
            "note": "Zero-PC cloud workflow: push cuts via `seamlift push`, list synced files via `seamlift ls`, and read comments/timestamps/to-dos/drawings via `seamlift read <share_url>`.",
        },
        "envato_mcp": {
            **env_status,
            "guest_search_available": True,
            "guest_endpoint": ENVATO_GUEST_MCP_ENDPOINT,
        },
        "motionarray_bridge": {
            "status": "ready_via_chrome_bridge_and_drive",
            "official_mcp_available": False,
            "inbox_folder_name": "Antigravity_Creative_Bridge/inbox/motionarray",
            "inbox_folder_url": f"https://drive.google.com/drive/folders/{DRIVE_FOLDERS['inbox_motionarray']}",
            "note": "Motion Array has no official MCP/public REST API yet. Use `bridge search-job --provider motionarray` + Chrome Extension v1.3.0 or drop files in inbox/motionarray.",
        },
        "istock_bridge": {
            "status": "ready_via_chrome_bridge_and_drive",
            "official_mcp_available": "sales_gated_via_getty",
            "official_mcp_endpoint": "https://mcp.gettyimages.com/v1",
            "official_api_endpoint": "https://api.gettyimages.com/v3",
            "inbox_folder_name": "Antigravity_Creative_Bridge/inbox/istock",
            "inbox_folder_url": f"https://drive.google.com/drive/folders/{DRIVE_FOLDERS['inbox_istock']}",
            "note": "Getty/iStock MCP & API v3 require a sales-gated API key + secret from a Getty Images rep (no self-service DCR). Use `bridge search-job --provider istock` + Chrome Extension v1.3.0 or drop files in inbox/istock.",
        },
        "google_flow_chrome_bridge": bridge_hb,
    }
    print(json.dumps(out, indent=2))
    return 0


# ---------------------------------------------------------------------------
# Seamlift (https://seamlift.com/) Zero-PC Drive Sync & Public Share Reader
# ---------------------------------------------------------------------------

SEAMLIFT_SHARE_URL_RE = re.compile(
    r"^https?://(?:www\.|app\.)?seamlift\.com/share/([A-Za-z0-9_-]{8,128})(?:[/?#].*)?$",
    re.IGNORECASE,
)
SEAMLIFT_SHARE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{8,128}$")


def parse_seamlift_share_id(url_or_id: str) -> str:
    raw = (url_or_id or "").strip()
    m = SEAMLIFT_SHARE_URL_RE.match(raw)
    if m:
        return m.group(1)
    if SEAMLIFT_SHARE_ID_RE.match(raw):
        return raw
    raise RuntimeError(
        f"Invalid Seamlift share URL or ID: {url_or_id!r}. "
        "Expected https://seamlift.com/share/<id> or a share UUID."
    )


def format_seamlift_tc(seconds: Optional[float]) -> Optional[str]:
    if seconds is None:
        return None
    try:
        val = max(0.0, float(seconds))
    except (TypeError, ValueError):
        return None
    total_cs = int(round(val * 100))
    cs = total_cs % 100
    total_s = total_cs // 100
    s = total_s % 60
    total_m = total_s // 60
    m = total_m % 60
    h = total_m // 60
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}.{cs:02d}"
    return f"{m:02d}:{s:02d}.{cs:02d}"


def parse_seamlift_drawing(raw: Any) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    """Return (parsed_drawing_dict, summary_dict) from Seamlift drawing_data."""
    if raw is None or raw == "":
        return None, None
    data = raw
    if isinstance(raw, str):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return None, {"parse_error": "invalid_json", "raw_length": len(raw)}
    if not isinstance(data, dict):
        return None, {"parse_error": "unexpected_type", "type": type(data).__name__}

    paths = data.get("paths")
    if not isinstance(paths, list):
        paths = []
    colors: List[str] = []
    total_points = 0
    min_x: Optional[float] = None
    max_x: Optional[float] = None
    min_y: Optional[float] = None
    max_y: Optional[float] = None
    outside_frame = False

    for p in paths:
        if not isinstance(p, dict):
            continue
        c = p.get("color")
        if isinstance(c, str) and c and c not in colors:
            colors.append(c)
        pts = p.get("points")
        if not isinstance(pts, list):
            continue
        for pt in pts:
            if isinstance(pt, (list, tuple)) and len(pt) >= 2:
                try:
                    x, y = float(pt[0]), float(pt[1])
                except (TypeError, ValueError):
                    continue
                total_points += 1
                min_x = x if min_x is None else min(min_x, x)
                max_x = x if max_x is None else max(max_x, x)
                min_y = y if min_y is None else min(min_y, y)
                max_y = y if max_y is None else max(max_y, y)
                if x < 0.0 or x > 1.0 or y < 0.0 or y > 1.0:
                    outside_frame = True

    extra_keys = [k for k in data.keys() if k != "paths"]
    if not paths and not extra_keys:
        return None, None

    summary: Dict[str, Any] = {
        "path_count": len(paths),
        "point_count": total_points,
        "colors": colors,
        "outside_frame": outside_frame,
    }
    if min_x is not None and max_x is not None and min_y is not None and max_y is not None:
        summary["bbox"] = {
            "min_x": round(min_x, 4),
            "min_y": round(min_y, 4),
            "max_x": round(max_x, 4),
            "max_y": round(max_y, 4),
        }
    if extra_keys:
        summary["extra_keys"] = extra_keys
    return data, summary


def _download_seamlift_video(share_id: str, out_dir: Path, original_name: str) -> Dict[str, Any]:
    dl_endpoint = f"{SEAMLIFT_API_BASE_URL}/share/{urllib.parse.quote(share_id, safe='')}/download"
    status, _, payload = http_json(dl_endpoint, timeout=30.0)
    if status != 200 or not isinstance(payload, dict):
        raise RuntimeError(f"Seamlift download endpoint returned HTTP {status}")
    signed_url = ((payload.get("data") or {}) if isinstance(payload.get("data"), dict) else {}).get("url")
    if not isinstance(signed_url, str) or not signed_url.startswith("https://"):
        raise RuntimeError("Seamlift download endpoint did not return a valid HTTPS URL")

    out_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(original_name or f"seamlift_{share_id}.mp4").name
    if not safe_name or safe_name in (".", ".."):
        safe_name = f"seamlift_{share_id}.mp4"
    dest = out_dir / safe_name
    tmp = dest.with_suffix(dest.suffix + ".part")

    req = urllib.request.Request(signed_url, headers={"User-Agent": f"Antigravity-Creative-Studio/{VERSION}"})
    h = hashlib.sha256()
    written = 0
    try:
        with urllib.request.urlopen(req, timeout=300.0) as resp, open(tmp, "wb") as f:
            while True:
                chunk = resp.read(1024 * 1024)
                if not chunk:
                    break
                f.write(chunk)
                h.update(chunk)
                written += len(chunk)
        tmp.replace(dest)
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise

    return {
        "path": str(dest),
        "filename": safe_name,
        "size_bytes": written,
        "sha256": h.hexdigest().lower(),
    }


def _parse_hex_color(color: Any, default: Tuple[int, int, int] = (224, 17, 95)) -> Tuple[int, int, int]:
    if not isinstance(color, str):
        return default
    c = color.strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    if len(c) == 6 and all(ch in "0123456789abcdefABCDEF" for ch in c):
        return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))
    return default


def _render_seamlift_drawings(
    video_path: Path,
    comments: List[Dict[str, Any]],
    out_dir: Path,
) -> Dict[str, Any]:
    drawing_comments = [
        (idx, c) for idx, c in enumerate(comments, start=1)
        if isinstance(c.get("drawing"), dict) and c["drawing"].get("paths")
    ]
    if not drawing_comments:
        return {"rendered": [], "contact_sheet": None, "note": "No vector drawings found in comments."}
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        return {"rendered": [], "contact_sheet": None, "warning": "ffmpeg not found on PATH; skipped drawing render."}
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore
    except ImportError:
        return {"rendered": [], "contact_sheet": None, "warning": "Pillow (PIL) not installed; skipped drawing render."}

    out_dir.mkdir(parents=True, exist_ok=True)
    rendered_paths: List[Dict[str, Any]] = []
    pil_tiles: List[Any] = []

    font = None
    for font_candidate in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.isfile(font_candidate):
            try:
                font = ImageFont.truetype(font_candidate, 24)
                break
            except Exception:
                pass
    if font is None:
        font = ImageFont.load_default()

    for idx, c in drawing_comments:
        ts = float(c.get("timestamp_secs") or 0.0)
        ts = max(0.0, ts)
        tc_label = c.get("timestamp_tc") or format_seamlift_tc(ts) or "00:00.00"
        tc_slug = re.sub(r"[^0-9]+", "_", tc_label).strip("_")
        raw_frame = out_dir / f"_raw_{idx:02d}_{tc_slug}.png"
        out_img = out_dir / f"drawing_{idx:02d}_{tc_slug}.png"

        try:
            proc = subprocess.run(
                [ffmpeg_bin, "-y", "-loglevel", "error", "-ss", f"{ts:.3f}", "-i", str(video_path), "-frames:v", "1", str(raw_frame)],
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0 or not raw_frame.is_file() or raw_frame.stat().st_size == 0:
                subprocess.run(
                    [ffmpeg_bin, "-y", "-loglevel", "error", "-sseof", "-0.1", "-i", str(video_path), "-frames:v", "1", str(raw_frame)],
                    capture_output=True,
                    text=True,
                )
            if not raw_frame.is_file() or raw_frame.stat().st_size == 0:
                rendered_paths.append({"comment_index": idx, "comment_id": c["id"], "error": "frame_extract_failed"})
                continue

            with Image.open(raw_frame) as im_in:
                frame = im_in.convert("RGB")
            fw, fh = frame.size
            paths = c["drawing"].get("paths") or []

            # Compute padding if strokes extend outside normalized [0, 1] video frame
            summary = c.get("drawing_summary") or {}
            bbox = summary.get("bbox") or {}
            pad_l = int(max(0.0, -float(bbox.get("min_x", 0.0))) * fw)
            pad_r = int(max(0.0, float(bbox.get("max_x", 1.0)) - 1.0) * fw)
            pad_t = int(max(0.0, -float(bbox.get("min_y", 0.0))) * fh)
            pad_b = int(max(0.0, float(bbox.get("max_y", 1.0)) - 1.0) * fh)
            if any((pad_l, pad_r, pad_t, pad_b)):
                margin = max(24, int(min(fw, fh) * 0.04))
                pad_l = min(fw, pad_l + margin)
                pad_r = min(fw, pad_r + margin)
                pad_t = min(fh, pad_t + margin)
                pad_b = min(fh, pad_b + margin)

            banner_h = 56
            cw = fw + pad_l + pad_r
            ch = fh + pad_t + pad_b + banner_h
            canvas = Image.new("RGB", (cw, ch), (18, 20, 26))
            canvas.paste(frame, (pad_l, banner_h + pad_t))
            draw = ImageDraw.Draw(canvas)

            # Frame outline when padded so out-of-frame strokes are unmistakable
            if any((pad_l, pad_r, pad_t, pad_b)):
                draw.rectangle(
                    [pad_l, banner_h + pad_t, pad_l + fw - 1, banner_h + pad_t + fh - 1],
                    outline=(120, 130, 150),
                    width=2,
                )

            scale_ref = max(1.0, fw / 420.0)
            for p in paths:
                if not isinstance(p, dict):
                    continue
                rgb = _parse_hex_color(p.get("color"))
                try:
                    raw_w = float(p.get("width", 3))
                except (TypeError, ValueError):
                    raw_w = 3.0
                stroke_w = max(3, int(round(raw_w * scale_ref)))
                pts_px: List[Tuple[float, float]] = []
                for pt in p.get("points") or []:
                    if isinstance(pt, (list, tuple)) and len(pt) >= 2:
                        try:
                            px = pad_l + float(pt[0]) * fw
                            py = banner_h + pad_t + float(pt[1]) * fh
                            pts_px.append((px, py))
                        except (TypeError, ValueError):
                            continue
                if len(pts_px) >= 2:
                    draw.line(pts_px, fill=rgb, width=stroke_w, joint="curve")
                rad = stroke_w / 2.0
                for px, py in pts_px:
                    draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=rgb)

            # Top label strip
            draw.rectangle([0, 0, cw, banner_h], fill=(24, 27, 36))
            status_tag = "DONE" if c.get("resolved") else (c.get("issue_status") or c.get("kind") or "note").upper()
            label_text = f"#{idx} | {c.get('range_label') or tc_label} | {c.get('author') or 'Anon'} [{status_tag}] — {(c.get('text') or '').replace(chr(10), ' ')[:80]}"
            draw.text((16, 14), label_text, fill=(245, 247, 250), font=font)

            canvas.save(out_img, format="PNG")
            rendered_paths.append(
                {
                    "comment_index": idx,
                    "comment_id": c["id"],
                    "timestamp_tc": tc_label,
                    "text": c.get("text") or "",
                    "path": str(out_img),
                    "padded_for_out_of_frame_strokes": bool(any((pad_l, pad_r, pad_t, pad_b))),
                }
            )
            thumb = canvas.copy()
            thumb.thumbnail((720, 1280))
            pil_tiles.append(thumb)
        finally:
            if raw_frame.exists():
                raw_frame.unlink()

    contact_sheet_path: Optional[str] = None
    if pil_tiles:
        cols = min(3, len(pil_tiles))
        rows = (len(pil_tiles) + cols - 1) // cols
        cell_w = max(t.width for t in pil_tiles)
        cell_h = max(t.height for t in pil_tiles)
        gap = 16
        sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * gap, rows * cell_h + (rows + 1) * gap), (12, 14, 18))
        for i, tile in enumerate(pil_tiles):
            r, col = divmod(i, cols)
            ox = gap + col * (cell_w + gap) + (cell_w - tile.width) // 2
            oy = gap + r * (cell_h + gap) + (cell_h - tile.height) // 2
            sheet.paste(tile, (ox, oy))
        cs_file = out_dir / "drawings_contact_sheet.jpg"
        sheet.save(cs_file, format="JPEG", quality=90)
        contact_sheet_path = str(cs_file)

    return {"rendered": rendered_paths, "contact_sheet": contact_sheet_path}


def _format_seamlift_markdown(result: Dict[str, Any]) -> str:
    ver = result.get("version") or {}
    summary = result.get("summary") or {}
    lines = [
        f"### Seamlift Review — `{ver.get('original_name') or result.get('share_id')}`",
        f"- **Share URL:** {result.get('share_url')}",
    ]
    if result.get("locked"):
        lines.append("- **Status:** Locked (password-protected share link)")
        return "\n".join(lines)
    dims = f"{ver.get('video_width')}x{ver.get('video_height')}" if ver.get("video_width") and ver.get("video_height") else "unknown"
    dur_tc = format_seamlift_tc(ver.get("video_duration_secs")) or "unknown"
    size_mb = f"{ver['file_size'] / (1024 * 1024):.2f} MB" if isinstance(ver.get("file_size"), (int, float)) else "unknown"
    lines.append(f"- **Video:** {dims} · {dur_tc} · {size_mb} · downloads `{'on' if (result.get('link') or {}).get('allow_downloads') else 'off'}`")
    lines.append(
        f"- **Counts:** {summary.get('total_comments', 0)} total · "
        f"{summary.get('open_count', 0)} open · "
        f"{summary.get('todo_count', 0)} todo · "
        f"{summary.get('range_comment_count', 0)} range · "
        f"{summary.get('drawing_count', 0)} with drawings"
    )
    comments = result.get("comments") or []
    if not comments:
        lines.append("\n_No comments matching filter._")
    else:
        lines.append("")
        lines.append("| # | Timecode / Range | Author | Status | Drawing | Comment |")
        lines.append("|---:|---|---|---|---|---|")
        for idx, c in enumerate(comments, start=1):
            tc = c.get("range_label") or c.get("timestamp_tc") or "General"
            author = (c.get("author") or "Anonymous").replace("|", "\\|")
            st = "resolved" if c.get("resolved") else (c.get("issue_status") or c.get("kind") or "note")
            if c.get("reply_to"):
                st = f"reply · {st}"
            ds = c.get("drawing_summary") or {}
            if c.get("has_drawing"):
                cols = ",".join(ds.get("colors") or [])
                draw_txt = f"Yes ({ds.get('path_count', 0)} path, {cols})" if cols else f"Yes ({ds.get('path_count', 0)} path)"
            else:
                draw_txt = "—"
            body = (c.get("text") or "").replace("\r", " ").replace("\n", " ").replace("|", "\\|")
            lines.append(f"| {idx} | `{tc}` | {author} | `{st}` | {draw_txt} | {body} |")
    if result.get("download"):
        lines.append(f"\n- **Downloaded video:** `{result['download']['path']}` ({result['download']['size_bytes'] / (1024 * 1024):.2f} MB)")
    if (result.get("rendered_drawings") or {}).get("contact_sheet"):
        lines.append(f"- **Drawing contact sheet:** `{result['rendered_drawings']['contact_sheet']}`")
    return "\n".join(lines)


def cmd_seamlift_push(args: argparse.Namespace) -> int:
    src = Path(args.file)
    if not src.is_file():
        raise RuntimeError(f"File not found: {src}")
    target_folder_id = DRIVE_FOLDERS["seamlift_sync"]
    subfolder_clean = "/".join(_split_drive_subpath(args.subfolder)) if args.subfolder else ""
    if subfolder_clean:
        target_folder_id = drive_mkdir_path(subfolder_clean, target_folder_id)
    fname = Path(args.filename).name if args.filename else src.name
    mime_type = args.mime_type or mimetypes.guess_type(fname)[0]
    fid, action = drive_upsert_path(target_folder_id, src, filename=fname, mime_type=mime_type)
    print(
        json.dumps(
            {
                "status": "uploaded_to_seamlift_sync",
                "action": action,
                "filename": fname,
                "subfolder": subfolder_clean or None,
                "mime_type": mime_type,
                "size_bytes": src.stat().st_size,
                "sha256": sha256_file(src),
                "drive_file_id": fid,
                "drive_file_url": f"https://drive.google.com/file/d/{fid}/view" if fid else None,
                "drive_folder_id": target_folder_id,
                "drive_folder_url": f"https://drive.google.com/drive/folders/{target_folder_id}",
                "note": "Uploaded directly cloud-to-cloud (0 MB on PC). Seamlift picks up new files from linked Google Drive folders automatically.",
            },
            indent=2,
        )
    )
    return 0


def cmd_seamlift_ls(args: argparse.Namespace) -> int:
    target_folder_id = DRIVE_FOLDERS["seamlift_sync"]
    subfolder_clean = "/".join(_split_drive_subpath(args.subfolder)) if args.subfolder else ""
    if subfolder_clean:
        found = drive_find_subfolder(subfolder_clean, target_folder_id)
        if not found:
            print(
                json.dumps(
                    {
                        "folder": f"Antigravity_Creative_Bridge/Seamlift_Sync/{subfolder_clean}",
                        "exists": False,
                        "count": 0,
                        "items": [],
                    },
                    indent=2,
                )
            )
            return 0
        target_folder_id = found
    items = drive_list_folder(target_folder_id)
    cleaned: List[Dict[str, Any]] = []
    for it in items:
        is_folder = it.get("mimeType") == "application/vnd.google-apps.folder"
        fid = it.get("id")
        cleaned.append(
            {
                "id": fid,
                "name": it.get("name"),
                "type": "folder" if is_folder else "file",
                "mimeType": it.get("mimeType"),
                "size": it.get("size"),
                "modifiedTime": it.get("modifiedTime"),
                "url": (
                    f"https://drive.google.com/drive/folders/{fid}"
                    if is_folder
                    else f"https://drive.google.com/file/d/{fid}/view"
                ) if fid else None,
            }
        )
    cleaned.sort(key=lambda x: (0 if x["type"] == "folder" else 1, (x.get("name") or "").lower()))
    print(
        json.dumps(
            {
                "folder": (
                    f"Antigravity_Creative_Bridge/Seamlift_Sync/{subfolder_clean}"
                    if subfolder_clean
                    else "Antigravity_Creative_Bridge/Seamlift_Sync"
                ),
                "folder_id": target_folder_id,
                "folder_url": f"https://drive.google.com/drive/folders/{target_folder_id}",
                "exists": True,
                "count": len(cleaned),
                "items": cleaned,
            },
            indent=2,
        )
    )
    return 0


def cmd_seamlift_read(args: argparse.Namespace) -> int:
    share_id = parse_seamlift_share_id(args.share)
    share_url = f"https://seamlift.com/share/{share_id}"
    quoted_id = urllib.parse.quote(share_id, safe="")

    status, _, share_resp = http_json(f"{SEAMLIFT_API_BASE_URL}/share/{quoted_id}", timeout=30.0)
    if status == 404:
        raise RuntimeError(f"Seamlift share link not found or revoked (HTTP 404): {share_url}")
    if status != 200 or not isinstance(share_resp, dict):
        raise RuntimeError(f"Failed to read Seamlift share link (HTTP {status}): {share_resp!r}")

    data = share_resp.get("data") if isinstance(share_resp.get("data"), dict) else {}
    locked = bool(data.get("locked"))
    link = data.get("link") if isinstance(data.get("link"), dict) else {}
    version = data.get("version") if isinstance(data.get("version"), dict) else {}

    if locked:
        out = {
            "status": "locked",
            "share_id": share_id,
            "share_url": share_url,
            "locked": True,
            "note": "This Seamlift share link is password-protected. Remove the password or share an unlocked review link to read comments via the public endpoint.",
        }
        if args.save_json:
            Path(args.save_json).parent.mkdir(parents=True, exist_ok=True)
            Path(args.save_json).write_text(json.dumps(out, indent=2), encoding="utf-8")
        print(_format_seamlift_markdown(out) if args.markdown else json.dumps(out, indent=2))
        return 0

    raw_comments: List[Dict[str, Any]] = []
    comments_visible = link.get("show_comments", True) is not False
    if comments_visible:
        c_status, _, c_resp = http_json(f"{SEAMLIFT_API_BASE_URL}/share/{quoted_id}/comments", timeout=30.0)
        if c_status == 200 and isinstance(c_resp, dict) and isinstance(c_resp.get("data"), list):
            raw_comments = [c for c in c_resp["data"] if isinstance(c, dict)]
        elif c_status not in (200, 403):
            raise RuntimeError(f"Failed to fetch Seamlift comments (HTTP {c_status})")

    parsed_comments: List[Dict[str, Any]] = []
    for c in raw_comments:
        ts = c.get("timestamp_secs")
        end_ts = c.get("drawing_end_secs")
        ts_num = float(ts) if isinstance(ts, (int, float)) else None
        end_num = float(end_ts) if isinstance(end_ts, (int, float)) else None
        tc = format_seamlift_tc(ts_num)
        end_tc = format_seamlift_tc(end_num)
        range_label: Optional[str] = None
        if tc is not None and end_tc is not None and end_num is not None and ts_num is not None and end_num > ts_num:
            range_label = f"{tc} -> {end_tc}"
        elif tc is not None:
            range_label = tc

        author_obj = c.get("author") if isinstance(c.get("author"), dict) else {}
        author_name = author_obj.get("name") or c.get("guest_name") or "Anonymous"
        drawing_obj, drawing_summary = parse_seamlift_drawing(c.get("drawing_data"))
        resolved = bool(c.get("resolved"))
        issue_status = c.get("issue_status")
        is_open = (not resolved) and (str(issue_status or "").lower() not in ("done", "resolved", "closed"))

        item: Dict[str, Any] = {
            "id": c.get("id"),
            "timestamp_secs": ts_num,
            "timestamp_tc": tc,
            "end_secs": end_num,
            "end_tc": end_tc,
            "range_label": range_label,
            "text": c.get("text") or "",
            "kind": c.get("kind"),
            "author": author_name,
            "is_anonymous": bool(c.get("is_anonymous")),
            "resolved": resolved,
            "issue_status": issue_status,
            "is_open": is_open,
            "reply_to": c.get("reply_to"),
            "created_at": c.get("created_at"),
            "attachments": c.get("attachments") or [],
            "model_pin": c.get("model_pin"),
            "has_drawing": drawing_obj is not None,
            "drawing_summary": drawing_summary,
            "drawing": drawing_obj,
        }
        parsed_comments.append(item)

    parsed_comments.sort(
        key=lambda x: (
            1 if x["timestamp_secs"] is None else 0,
            x["timestamp_secs"] if x["timestamp_secs"] is not None else 0.0,
            x.get("created_at") or "",
        )
    )

    if args.open_only:
        filtered_comments = [c for c in parsed_comments if c["is_open"]]
    else:
        filtered_comments = parsed_comments

    out_dir = Path(args.out) if args.out else Path("/tmp/creative_studio/seamlift") / share_id
    download_info: Optional[Dict[str, Any]] = None
    video_for_render: Optional[Path] = Path(args.video) if args.video else None
    if video_for_render is not None and not video_for_render.is_file():
        raise RuntimeError(f"--video file not found: {video_for_render}")

    if args.download:
        if not link.get("allow_downloads", False):
            raise RuntimeError(
                "Downloads are disabled on this Seamlift share link (`allow_downloads: false`). "
                "Enable downloads in Seamlift Share settings or pass --video <local_path>."
            )
        download_info = _download_seamlift_video(
            share_id,
            out_dir,
            str(version.get("original_name") or f"seamlift_{share_id}.mp4"),
        )
        video_for_render = Path(download_info["path"])

    rendered_drawings: Optional[Dict[str, Any]] = None
    if args.render_drawings:
        if video_for_render is None:
            if link.get("allow_downloads", False):
                download_info = _download_seamlift_video(
                    share_id,
                    out_dir,
                    str(version.get("original_name") or f"seamlift_{share_id}.mp4"),
                )
                video_for_render = Path(download_info["path"])
            else:
                rendered_drawings = {
                    "rendered": [],
                    "contact_sheet": None,
                    "warning": "Cannot render drawing frames without video (allow_downloads is false and --video not provided).",
                }
        if video_for_render is not None:
            rendered_drawings = _render_seamlift_drawings(video_for_render, filtered_comments, out_dir / "drawings")

    if args.no_points:
        for c in filtered_comments:
            if isinstance(c.get("drawing"), dict):
                c["drawing"] = {
                    "paths": [
                        {k: v for k, v in p.items() if k != "points"}
                        for p in (c["drawing"].get("paths") or [])
                        if isinstance(p, dict)
                    ]
                }

    summary = {
        "total_comments": len(parsed_comments),
        "returned_comments": len(filtered_comments),
        "open_count": sum(1 for c in parsed_comments if c["is_open"]),
        "resolved_count": sum(1 for c in parsed_comments if not c["is_open"]),
        "todo_count": sum(1 for c in parsed_comments if str(c.get("issue_status") or "").lower() == "todo" and not c["resolved"]),
        "in_progress_count": sum(1 for c in parsed_comments if str(c.get("issue_status") or "").lower() == "in_progress" and not c["resolved"]),
        "range_comment_count": sum(
            1 for c in parsed_comments
            if c["end_secs"] is not None and c["timestamp_secs"] is not None and c["end_secs"] > c["timestamp_secs"]
        ),
        "drawing_count": sum(1 for c in parsed_comments if c["has_drawing"]),
        "reply_count": sum(1 for c in parsed_comments if c.get("reply_to")),
    }

    result: Dict[str, Any] = {
        "status": "ok",
        "share_id": share_id,
        "share_url": share_url,
        "locked": False,
        "link": {
            "id": link.get("id") or share_id,
            "show_comments": comments_visible,
            "allow_anonymous_comments": bool(link.get("allow_anonymous_comments")),
            "allow_downloads": bool(link.get("allow_downloads")),
        },
        "version": {
            "id": version.get("id"),
            "original_name": version.get("original_name"),
            "content_type": version.get("content_type"),
            "file_size": version.get("file_size"),
            "video_duration_secs": version.get("video_duration_secs"),
            "video_duration_tc": format_seamlift_tc(version.get("video_duration_secs")),
            "video_width": version.get("video_width"),
            "video_height": version.get("video_height"),
            "available_renditions": version.get("available_renditions"),
            "proxy_status": version.get("proxy_status"),
            "label": version.get("label"),
            "notes": version.get("notes"),
            "created_at": version.get("created_at"),
        },
        "summary": summary,
        "comments": filtered_comments,
    }
    if download_info is not None:
        result["download"] = download_info
    if rendered_drawings is not None:
        result["rendered_drawings"] = rendered_drawings

    if args.save_json:
        save_path = Path(args.save_json)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_path.write_text(json.dumps(result, indent=2), encoding="utf-8")

    if args.markdown:
        print(_format_seamlift_markdown(result))
    else:
        print(json.dumps(result, indent=2))
    return 0


# ---------------------------------------------------------------------------
# YouTube Data API v3 & Analytics API v2 (OAuth 2.0 PKCE + Drive Persistence)
# ---------------------------------------------------------------------------

YOUTUBE_VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
YOUTUBE_URL_VIDEO_RE = re.compile(
    r"^https?://(?:(?:www|m|music)\.)?(?:youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|live/|embed/)|youtu\.be/|studio\.youtube\.com/video/)([A-Za-z0-9_-]{11})(?:[/?#&].*)?$",
    re.IGNORECASE,
)


def _yt_mask(val: Optional[str]) -> Optional[str]:
    if not val:
        return None
    s = str(val)
    if len(s) <= 10:
        return "****"
    return f"{s[:6]}****{s[-4:]}"


def parse_youtube_video_id(url_or_id: str) -> str:
    raw = (url_or_id or "").strip()
    if YOUTUBE_VIDEO_ID_RE.match(raw):
        return raw
    m = YOUTUBE_URL_VIDEO_RE.match(raw)
    if m:
        return m.group(1)
    raise RuntimeError(
        f"Invalid YouTube video URL or 11-character ID: {url_or_id!r}. "
        "Expected watch?v=..., youtu.be/..., shorts/..., studio.youtube.com/video/..., or a bare ID."
    )


def _yt_load_auth(force_drive: bool = False) -> Optional[Dict[str, Any]]:
    local_doc = None if force_drive else read_json_if_exists(YOUTUBE_LOCAL_AUTH_PATH)
    drive_doc = drive_read_json(DRIVE_FOLDERS["auth"], YOUTUBE_DRIVE_AUTH_NAME)
    if local_doc and drive_doc:
        lt = parse_iso_utc(str(local_doc.get("obtained_at") or ""))
        dt = parse_iso_utc(str(drive_doc.get("obtained_at") or ""))
        chosen = drive_doc if (dt and (not lt or dt > lt)) else local_doc
        if chosen is drive_doc:
            write_secure_json(YOUTUBE_LOCAL_AUTH_PATH, drive_doc)
        return chosen
    if drive_doc:
        write_secure_json(YOUTUBE_LOCAL_AUTH_PATH, drive_doc)
        return drive_doc
    return local_doc


def _yt_save_auth(doc: Dict[str, Any]) -> None:
    write_secure_json(YOUTUBE_LOCAL_AUTH_PATH, doc)
    if drive_available():
        drive_upsert_json(DRIVE_FOLDERS["auth"], YOUTUBE_DRIVE_AUTH_NAME, doc)


def _yt_load_pending() -> Optional[Dict[str, Any]]:
    local_doc = read_json_if_exists(YOUTUBE_LOCAL_PENDING_PATH)
    if local_doc:
        return local_doc
    drive_doc = drive_read_json(DRIVE_FOLDERS["auth"], YOUTUBE_DRIVE_PENDING_NAME)
    if drive_doc:
        write_secure_json(YOUTUBE_LOCAL_PENDING_PATH, drive_doc)
    return drive_doc


def _yt_save_pending(doc: Dict[str, Any]) -> None:
    write_secure_json(YOUTUBE_LOCAL_PENDING_PATH, doc)
    if drive_available():
        drive_upsert_json(DRIVE_FOLDERS["auth"], YOUTUBE_DRIVE_PENDING_NAME, doc)


def _yt_clear_pending() -> None:
    if YOUTUBE_LOCAL_PENDING_PATH.exists():
        YOUTUBE_LOCAL_PENDING_PATH.unlink()
    drive_trash_named(DRIVE_FOLDERS["auth"], YOUTUBE_DRIVE_PENDING_NAME)


def _yt_extract_client_config(raw: Dict[str, Any]) -> Dict[str, Any]:
    client_type = "installed"
    body = raw
    if isinstance(raw.get("installed"), dict):
        client_type = "installed"
        body = raw["installed"]
    elif isinstance(raw.get("web"), dict):
        client_type = "web"
        body = raw["web"]
    elif isinstance(raw.get("client_type"), str):
        client_type = raw["client_type"]
    cid = str(body.get("client_id") or "").strip()
    csec = str(body.get("client_secret") or "").strip()
    ruris = body.get("redirect_uris") if isinstance(body.get("redirect_uris"), list) else []
    if not cid or not csec:
        raise RuntimeError(
            "Google OAuth client config must include both `client_id` and `client_secret` "
            "(download the JSON from Google Cloud Console -> APIs & Services -> Credentials)."
        )
    return {
        "client_type": client_type,
        "client_id": cid,
        "client_secret": csec,
        "redirect_uris": [str(u).strip() for u in ruris if str(u).strip()],
    }


def _yt_pick_redirect_uri(cfg: Dict[str, Any], override: str) -> str:
    if override and override.strip():
        return override.strip()
    if cfg.get("client_type") == "web":
        for uri in cfg.get("redirect_uris") or []:
            if uri.startswith(("http://127.0.0.1", "http://localhost")):
                return uri
        if cfg.get("redirect_uris"):
            return cfg["redirect_uris"][0]
    return YOUTUBE_DEFAULT_REDIRECT_URI


def _yt_refresh_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    cid = str(doc.get("client_id") or "").strip()
    csec = str(doc.get("client_secret") or "").strip()
    rtok = str(doc.get("refresh_token") or "").strip()
    if not (cid and csec and rtok):
        raise RuntimeError("YouTube OAuth session lacks refresh_token/client credentials. Run `youtube auth start`.")
    status, _, payload = http_json(
        YOUTUBE_TOKEN_ENDPOINT,
        method="POST",
        form_body={
            "client_id": cid,
            "client_secret": csec,
            "refresh_token": rtok,
            "grant_type": "refresh_token",
        },
        timeout=30.0,
    )
    if status != 200 or not isinstance(payload, dict) or not payload.get("access_token"):
        err = payload.get("error") if isinstance(payload, dict) else f"HTTP {status}"
        desc = payload.get("error_description") if isinstance(payload, dict) else str(payload)[:200]
        raise RuntimeError(f"YouTube token refresh failed ({err}): {desc}")
    now = utc_now()
    expires_in = int(payload.get("expires_in") or 3600)
    updated = dict(doc)
    updated["access_token"] = payload["access_token"]
    if payload.get("refresh_token"):
        updated["refresh_token"] = payload["refresh_token"]
    if payload.get("scope"):
        updated["scopes"] = payload["scope"]
    updated["obtained_at"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    updated["expires_at"] = (now + datetime.timedelta(seconds=expires_in)).strftime("%Y-%m-%dT%H:%M:%SZ")
    _yt_save_auth(updated)
    return updated


def _yt_ensure_token(force_refresh: bool = False) -> Tuple[str, Dict[str, Any]]:
    doc = _yt_load_auth()
    if not doc or not (doc.get("access_token") or doc.get("refresh_token")):
        raise RuntimeError(
            "YouTube is not connected yet. Run `youtube auth start --client-secret-file <client_secret.json>`."
        )
    exp = parse_iso_utc(str(doc.get("expires_at") or ""))
    needs_refresh = force_refresh or not doc.get("access_token") or not exp or exp <= utc_now() + datetime.timedelta(seconds=120)
    if needs_refresh:
        try:
            doc = _yt_refresh_doc(doc)
        except RuntimeError as first_err:
            # Resync once from Drive in case another VM/chat refreshed or re-authorized
            if "invalid_grant" in str(first_err).lower():
                fresh = _yt_load_auth(force_drive=True)
                if fresh and fresh.get("refresh_token") and fresh.get("refresh_token") != doc.get("refresh_token"):
                    doc = _yt_refresh_doc(fresh)
                else:
                    raise
            else:
                raise
    return str(doc["access_token"]), doc


def _yt_build_url(base_url: str, rel_path: str, params: Optional[Dict[str, Any]] = None) -> str:
    raw = (rel_path or "").strip()
    if not raw or raw.startswith("//") or "://" in raw:
        raise RuntimeError(f"Invalid relative YouTube API path: {rel_path!r}")
    cleaned = raw.lstrip("/")
    if not cleaned or ".." in cleaned.split("/"):
        raise RuntimeError(f"Invalid relative YouTube API path: {rel_path!r}")
    url = f"{base_url.rstrip('/')}/{cleaned}"
    if params:
        pairs = [(k, str(v)) for k, v in params.items() if v is not None and str(v) != ""]
        if pairs:
            sep = "&" if "?" in url else "?"
            url = f"{url}{sep}{urllib.parse.urlencode(pairs)}"
    return url


def _yt_api_json(
    method: str,
    rel_path: str,
    params: Optional[Dict[str, Any]] = None,
    json_body: Optional[Any] = None,
    base_url: str = YOUTUBE_API_BASE,
    timeout: float = 60.0,
) -> Any:
    url = _yt_build_url(base_url, rel_path, params)
    for attempt in range(2):
        token, _ = _yt_ensure_token(force_refresh=(attempt == 1))
        status, _, payload = http_json(
            url,
            method=method.upper(),
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"},
            json_body=json_body,
            timeout=timeout,
        )
        if status == 401 and attempt == 0:
            continue
        if status == 204:
            return {"status": "no_content"}
        if 200 <= status < 300:
            return payload
        msg = ""
        if isinstance(payload, dict) and isinstance(payload.get("error"), dict):
            err_obj = payload["error"]
            msg = str(err_obj.get("message") or err_obj)
        else:
            msg = str(payload)[:400]
        raise RuntimeError(f"YouTube API {method.upper()} /{rel_path.lstrip('/')} failed (HTTP {status}): {msg}")
    raise RuntimeError("YouTube API authentication failed after token refresh.")


def _yt_fetch_my_channel_summary() -> Optional[Dict[str, Any]]:
    resp = _yt_api_json("GET", "channels", params={"part": "snippet,statistics,contentDetails", "mine": "true"})
    items = resp.get("items") if isinstance(resp, dict) and isinstance(resp.get("items"), list) else []
    if not items:
        return None
    ch = items[0]
    sn = ch.get("snippet") or {}
    st = ch.get("statistics") or {}
    cd = (ch.get("contentDetails") or {}).get("relatedPlaylists") or {}
    return {
        "id": ch.get("id"),
        "title": sn.get("title"),
        "custom_url": sn.get("customUrl"),
        "country": sn.get("country"),
        "uploads_playlist_id": cd.get("uploads"),
        "subscriber_count": st.get("subscriberCount"),
        "video_count": st.get("videoCount"),
        "view_count": st.get("viewCount"),
    }


def _safe_youtube_status(verify: bool = False) -> Dict[str, Any]:
    try:
        doc = _yt_load_auth()
    except Exception as exc:
        return {"status": "error", "error": str(exc)[:200]}
    if not doc:
        pending = None
        try:
            pending = _yt_load_pending()
        except Exception:
            pass
        return {
            "status": "pending_authorization" if pending else "not_connected",
            "auth_file": f"Antigravity_Creative_Bridge/_auth/{YOUTUBE_DRIVE_AUTH_NAME}",
            "note": (
                "Authorization started — run `youtube auth finish <callback_url>`."
                if pending
                else "Not connected yet. Run `youtube auth start --client-secret-file <client_secret.json>`."
            ),
        }
    info: Dict[str, Any] = {
        "status": "connected",
        "client_type": doc.get("client_type") or "installed",
        "client_id": _yt_mask(doc.get("client_id")),
        "has_client_secret": bool(doc.get("client_secret")),
        "has_refresh_token": bool(doc.get("refresh_token")),
        "scopes": str(doc.get("scopes") or "").split(),
        "obtained_at": doc.get("obtained_at"),
        "expires_at": doc.get("expires_at"),
        "channel": doc.get("channel"),
        "auth_file": f"Antigravity_Creative_Bridge/_auth/{YOUTUBE_DRIVE_AUTH_NAME}",
    }
    if verify:
        try:
            ch = _yt_fetch_my_channel_summary()
            info["verified"] = True
            info["channel"] = ch
            if ch:
                latest = _yt_load_auth() or doc
                latest["channel"] = ch
                _yt_save_auth(latest)
                info["expires_at"] = latest.get("expires_at")
        except Exception as exc:
            info["status"] = "needs_reauth" if "invalid_grant" in str(exc).lower() else "verify_failed"
            info["verified"] = False
            info["error"] = str(exc)[:300]
    return info


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any, newurl: str) -> Any:
        return None


def _yt_set_thumbnail(video_id: str, image_path: Path) -> Dict[str, Any]:
    if not image_path.is_file():
        raise RuntimeError(f"Thumbnail file not found: {image_path}")
    size = image_path.stat().st_size
    if size <= 0 or size > 2 * 1024 * 1024:
        raise RuntimeError(f"YouTube thumbnail must be between 1 byte and 2 MB (got {size} bytes).")
    mime_type, _ = mimetypes.guess_type(image_path.name)
    if mime_type not in ("image/jpeg", "image/png", "image/webp"):
        raise RuntimeError(f"Unsupported thumbnail format ({mime_type}); use .jpg, .png, or .webp.")
    data = image_path.read_bytes()
    url = _yt_build_url(YOUTUBE_UPLOAD_BASE, "thumbnails/set", {"videoId": video_id, "uploadType": "media"})
    for attempt in range(2):
        token, _ = _yt_ensure_token(force_refresh=(attempt == 1))
        status, _, raw = http_request(
            url,
            method="POST",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": mime_type,
                "Content-Length": str(size),
            },
            body=data,
            timeout=120.0,
        )
        if status == 401 and attempt == 0:
            continue
        text = raw.decode("utf-8", errors="replace")
        if 200 <= status < 300:
            return json.loads(text) if text.strip() else {"status": "ok"}
        raise RuntimeError(f"Thumbnail upload failed (HTTP {status}): {text[:400]}")
    raise RuntimeError("Thumbnail upload failed after token refresh.")


def _yt_upload_resumable(
    video_path: Path,
    metadata: Dict[str, Any],
    chunk_mb: int = 16,
    mime_type: Optional[str] = None,
) -> Dict[str, Any]:
    if not video_path.is_file():
        raise RuntimeError(f"Video file not found: {video_path}")
    total_size = video_path.stat().st_size
    if total_size <= 0:
        raise RuntimeError(f"Video file is empty: {video_path}")
    ctype = mime_type or mimetypes.guess_type(video_path.name)[0] or "video/mp4"
    # Resumable upload chunks MUST be a multiple of 256 KiB
    unit = 256 * 1024
    chunk_size = max(unit, ((max(1, int(chunk_mb)) * 1024 * 1024) // unit) * unit)

    init_url = _yt_build_url(
        YOUTUBE_UPLOAD_BASE,
        "videos",
        {"uploadType": "resumable", "part": "snippet,status"},
    )
    meta_bytes = json.dumps(metadata).encode("utf-8")
    session_url: Optional[str] = None
    for attempt in range(2):
        token, _ = _yt_ensure_token(force_refresh=(attempt == 1))
        status, resp_headers, raw = http_request(
            init_url,
            method="POST",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json; charset=UTF-8",
                "Content-Length": str(len(meta_bytes)),
                "X-Upload-Content-Length": str(total_size),
                "X-Upload-Content-Type": ctype,
            },
            body=meta_bytes,
            timeout=60.0,
        )
        if status == 401 and attempt == 0:
            continue
        if status in (200, 201) and resp_headers.get("location"):
            session_url = resp_headers["location"].strip()
            break
        raise RuntimeError(f"YouTube upload session init failed (HTTP {status}): {raw.decode('utf-8', errors='replace')[:400]}")

    if not session_url or not session_url.startswith("https://www.googleapis.com/upload/youtube/"):
        raise RuntimeError("YouTube returned an unexpected upload session URL.")

    opener = urllib.request.build_opener(_NoRedirectHandler)
    offset = 0
    retries = 0
    range_re = re.compile(r"bytes=0-(\d+)")

    with open(video_path, "rb") as fh:
        while offset < total_size:
            fh.seek(offset)
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            end = offset + len(chunk) - 1
            headers = {
                "Content-Type": ctype,
                "Content-Length": str(len(chunk)),
                "Content-Range": f"bytes {offset}-{end}/{total_size}",
                "User-Agent": f"Antigravity-Creative-Studio/{VERSION}",
            }
            req = urllib.request.Request(session_url, data=chunk, headers=headers, method="PUT")
            try:
                with opener.open(req, timeout=300.0) as resp:
                    status = resp.status
                    body_bytes = resp.read()
                    if status in (200, 201):
                        print(f"[youtube] uploaded 100% ({total_size}/{total_size} bytes)", file=sys.stderr)
                        return json.loads(body_bytes.decode("utf-8", errors="replace"))
                    raise RuntimeError(f"Unexpected upload response HTTP {status}")
            except urllib.error.HTTPError as e:
                if e.code == 308:
                    retries = 0
                    rng = e.headers.get("Range") if e.headers else None
                    m = range_re.search(rng or "")
                    offset = int(m.group(1)) + 1 if m else end + 1
                    pct = (offset / total_size) * 100.0
                    print(f"[youtube] uploaded {pct:.1f}% ({offset}/{total_size} bytes)", file=sys.stderr)
                    continue
                if e.code in (429, 500, 502, 503, 504) and retries < 5:
                    retries += 1
                    time.sleep(min(16.0, 1.5 * (2 ** (retries - 1))))
                    # Probe current uploaded offset before retrying
                    probe = urllib.request.Request(
                        session_url,
                        headers={"Content-Length": "0", "Content-Range": f"bytes */{total_size}"},
                        method="PUT",
                    )
                    try:
                        with opener.open(probe, timeout=60.0) as presp:
                            if presp.status in (200, 201):
                                return json.loads(presp.read().decode("utf-8", errors="replace"))
                    except urllib.error.HTTPError as pe:
                        if pe.code == 308:
                            rng = pe.headers.get("Range") if pe.headers else None
                            m = range_re.search(rng or "")
                            offset = int(m.group(1)) + 1 if m else 0
                    continue
                err_txt = e.read().decode("utf-8", errors="replace")[:400]
                raise RuntimeError(f"YouTube upload chunk failed at byte {offset} (HTTP {e.code}): {err_txt}")
    raise RuntimeError("YouTube resumable upload ended before server returned the created video resource.")


def cmd_youtube_status(args: argparse.Namespace) -> int:
    print(json.dumps(_safe_youtube_status(verify=args.verify), indent=2))
    return 0


def cmd_youtube_auth_start(args: argparse.Namespace) -> int:
    cfg: Optional[Dict[str, Any]] = None
    if args.client_secret_file:
        p = Path(args.client_secret_file)
        if not p.is_file():
            raise RuntimeError(f"Client secret JSON file not found: {p}")
        cfg = _yt_extract_client_config(json.loads(p.read_text(encoding="utf-8-sig")))
    elif args.client_secret_json_stdin:
        raw_text = sys.stdin.read()
        cfg = _yt_extract_client_config(json.loads(raw_text))
    elif args.client_id:
        csec = sys.stdin.read().strip() if args.client_secret_stdin else (args.client_secret or "").strip()
        if not csec:
            raise RuntimeError("Provide --client-secret or --client-secret-stdin alongside --client-id.")
        cfg = _yt_extract_client_config({"client_type": args.client_type, "client_id": args.client_id, "client_secret": csec})
    else:
        existing = _yt_load_auth()
        if existing and existing.get("client_id") and existing.get("client_secret"):
            cfg = _yt_extract_client_config(existing)
        else:
            raise RuntimeError(
                "No saved YouTube OAuth client found. Pass --client-secret-file <client_secret.json>, "
                "--client-secret-json-stdin, or --client-id + --client-secret-stdin."
            )

    redirect_uri = _yt_pick_redirect_uri(cfg, args.redirect_uri)
    scopes = " ".join((args.scopes or YOUTUBE_DEFAULT_SCOPES).split())
    verifier, challenge = pkce_pair()
    state = secrets.token_urlsafe(24)

    pending = {
        "client_type": cfg["client_type"],
        "client_id": cfg["client_id"],
        "client_secret": cfg["client_secret"],
        "redirect_uri": redirect_uri,
        "scopes": scopes,
        "code_verifier": verifier,
        "state": state,
        "created_at": utc_now_iso(),
    }
    _yt_save_pending(pending)

    params = {
        "client_id": cfg["client_id"],
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": scopes,
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "access_type": "offline",
        "prompt": "consent",
        "include_granted_scopes": "true",
    }
    auth_url = f"{YOUTUBE_AUTH_ENDPOINT}?{urllib.parse.urlencode(params)}"
    print(
        json.dumps(
            {
                "status": "authorization_required",
                "client_type": cfg["client_type"],
                "client_id": _yt_mask(cfg["client_id"]),
                "redirect_uri": redirect_uri,
                "scopes": scopes.split(),
                "authorize_url": auth_url,
                "next_step": "Open authorize_url in your browser, approve YouTube access, then copy the full redirected http://127.0.0.1:... URL from the address bar (it is normal for the page to show connection refused) and pass it to `youtube auth finish <callback_url>`.",
            },
            indent=2,
        )
    )
    return 0


def cmd_youtube_auth_finish(args: argparse.Namespace) -> int:
    pending = _yt_load_pending()
    if not pending:
        raise RuntimeError("No pending YouTube OAuth login found. Run `youtube auth start` first.")
    raw = (args.callback or "").strip()
    if raw.startswith(("http://", "https://")):
        parsed = urllib.parse.urlparse(raw)
        qs = urllib.parse.parse_qs(parsed.query)
        if qs.get("error"):
            err = qs["error"][0]
            desc = (qs.get("error_description") or [""])[0]
            raise RuntimeError(f"Google OAuth returned error `{err}`: {desc}")
        code = (qs.get("code") or [""])[0].strip()
        state = (qs.get("state") or [""])[0].strip()
        if state and pending.get("state") and not secrets.compare_digest(state, str(pending["state"])):
            raise RuntimeError("OAuth state mismatch. Re-run `youtube auth start` and use the newest sign-in link.")
    else:
        code = raw
    if not code:
        raise RuntimeError("Could not find `code` parameter in the pasted callback URL.")

    status, _, payload = http_json(
        YOUTUBE_TOKEN_ENDPOINT,
        method="POST",
        form_body={
            "client_id": pending["client_id"],
            "client_secret": pending["client_secret"],
            "code": code,
            "code_verifier": pending["code_verifier"],
            "redirect_uri": pending["redirect_uri"],
            "grant_type": "authorization_code",
        },
        timeout=30.0,
    )
    if status != 200 or not isinstance(payload, dict) or not payload.get("access_token"):
        err = payload.get("error") if isinstance(payload, dict) else f"HTTP {status}"
        desc = payload.get("error_description") if isinstance(payload, dict) else str(payload)[:250]
        raise RuntimeError(f"YouTube token exchange failed ({err}): {desc}")

    existing = _yt_load_auth() or {}
    now = utc_now()
    expires_in = int(payload.get("expires_in") or 3600)
    doc = {
        "client_type": pending.get("client_type") or "installed",
        "client_id": pending["client_id"],
        "client_secret": pending["client_secret"],
        "redirect_uri": pending["redirect_uri"],
        "scopes": payload.get("scope") or pending.get("scopes") or YOUTUBE_DEFAULT_SCOPES,
        "access_token": payload["access_token"],
        "refresh_token": payload.get("refresh_token") or existing.get("refresh_token"),
        "obtained_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "expires_at": (now + datetime.timedelta(seconds=expires_in)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "channel": None,
    }
    _yt_save_auth(doc)
    _yt_clear_pending()

    channel = None
    channel_warning = None
    try:
        channel = _yt_fetch_my_channel_summary()
        if channel:
            doc["channel"] = channel
            _yt_save_auth(doc)
    except Exception as exc:
        channel_warning = str(exc)[:300]

    out: Dict[str, Any] = {
        "status": "connected",
        "client_id": _yt_mask(doc["client_id"]),
        "has_refresh_token": bool(doc.get("refresh_token")),
        "scopes": str(doc["scopes"]).split(),
        "expires_at": doc["expires_at"],
        "persisted_to_drive": drive_available(),
        "drive_auth_file": f"Antigravity_Creative_Bridge/_auth/{YOUTUBE_DRIVE_AUTH_NAME}",
        "channel": channel,
    }
    if channel_warning:
        out["warning"] = channel_warning
    print(json.dumps(out, indent=2))
    return 0


def cmd_youtube_auth_logout(args: argparse.Namespace) -> int:
    doc = _yt_load_auth()
    revoked = False
    if doc:
        tok = doc.get("refresh_token") or doc.get("access_token")
        if tok:
            try:
                st, _, _ = http_request(
                    YOUTUBE_REVOKE_ENDPOINT,
                    method="POST",
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    body=urllib.parse.urlencode({"token": tok}).encode("utf-8"),
                    timeout=15.0,
                )
                revoked = (st == 200)
            except Exception:
                pass
    if YOUTUBE_LOCAL_AUTH_PATH.exists():
        YOUTUBE_LOCAL_AUTH_PATH.unlink()
    trashed = drive_trash_named(DRIVE_FOLDERS["auth"], YOUTUBE_DRIVE_AUTH_NAME)
    _yt_clear_pending()
    print(json.dumps({"status": "logged_out", "google_token_revoked": revoked, "drive_auth_trashed": trashed}, indent=2))
    return 0


def cmd_youtube_channel(args: argparse.Namespace) -> int:
    resp = _yt_api_json("GET", "channels", params={"part": "snippet,statistics,contentDetails,status", "mine": "true"})
    print(json.dumps(resp, indent=2))
    return 0


def cmd_youtube_videos(args: argparse.Namespace) -> int:
    ch = _yt_fetch_my_channel_summary()
    if not ch or not ch.get("uploads_playlist_id"):
        print(json.dumps({"channel": ch, "count": 0, "videos": []}, indent=2))
        return 0
    pl = _yt_api_json(
        "GET",
        "playlistItems",
        params={
            "part": "contentDetails",
            "playlistId": ch["uploads_playlist_id"],
            "maxResults": max(1, min(50, int(args.max))),
            "pageToken": args.page_token or None,
        },
    )
    ids = [
        (it.get("contentDetails") or {}).get("videoId")
        for it in (pl.get("items") or [])
        if (it.get("contentDetails") or {}).get("videoId")
    ]
    videos: List[Dict[str, Any]] = []
    if ids:
        vresp = _yt_api_json(
            "GET",
            "videos",
            params={"part": "snippet,contentDetails,statistics,status", "id": ",".join(ids)},
        )
        for v in vresp.get("items") or []:
            sn = v.get("snippet") or {}
            st = v.get("statistics") or {}
            vs = v.get("status") or {}
            cd = v.get("contentDetails") or {}
            vid = v.get("id")
            videos.append(
                {
                    "id": vid,
                    "url": f"https://www.youtube.com/watch?v={vid}",
                    "title": sn.get("title"),
                    "published_at": sn.get("publishedAt"),
                    "privacy": vs.get("privacyStatus"),
                    "publish_at": vs.get("publishAt"),
                    "upload_status": vs.get("uploadStatus"),
                    "duration": cd.get("duration"),
                    "views": st.get("viewCount"),
                    "likes": st.get("likeCount"),
                    "comments": st.get("commentCount"),
                }
            )
    print(
        json.dumps(
            {
                "channel": ch.get("title"),
                "count": len(videos),
                "next_page_token": pl.get("nextPageToken"),
                "videos": videos,
            },
            indent=2,
        )
    )
    return 0


def cmd_youtube_video(args: argparse.Namespace) -> int:
    vid = parse_youtube_video_id(args.video)
    resp = _yt_api_json("GET", "videos", params={"part": "snippet,contentDetails,statistics,status", "id": vid})
    items = resp.get("items") or []
    if not items:
        raise RuntimeError(f"YouTube video not found: {vid}")
    print(json.dumps(items[0], indent=2))
    return 0


def cmd_youtube_search(args: argparse.Namespace) -> int:
    resp = _yt_api_json(
        "GET",
        "search",
        params={
            "part": "snippet",
            "q": args.query,
            "type": args.type,
            "order": args.order,
            "channelId": args.channel_id or None,
            "maxResults": max(1, min(50, int(args.max))),
        },
    )
    items = []
    for it in resp.get("items") or []:
        id_obj = it.get("id") or {}
        sn = it.get("snippet") or {}
        vid = id_obj.get("videoId")
        cid = id_obj.get("channelId")
        pid = id_obj.get("playlistId")
        items.append(
            {
                "kind": id_obj.get("kind"),
                "video_id": vid,
                "channel_id": cid or sn.get("channelId"),
                "playlist_id": pid,
                "url": (
                    f"https://www.youtube.com/watch?v={vid}"
                    if vid
                    else f"https://www.youtube.com/playlist?list={pid}"
                    if pid
                    else f"https://www.youtube.com/channel/{cid}"
                    if cid
                    else None
                ),
                "title": sn.get("title"),
                "channel_title": sn.get("channelTitle"),
                "published_at": sn.get("publishedAt"),
                "description": sn.get("description"),
            }
        )
    print(json.dumps({"query": args.query, "count": len(items), "items": items}, indent=2))
    return 0


def cmd_youtube_upload(args: argparse.Namespace) -> int:
    description = args.description or ""
    if args.description_file:
        description = Path(args.description_file).read_text(encoding="utf-8")
    tags = [t.strip() for t in (args.tags or "").split(",") if t.strip()]
    snippet: Dict[str, Any] = {
        "title": args.title,
        "description": description,
        "categoryId": str(args.category_id or "22"),
    }
    if tags:
        snippet["tags"] = tags
    if args.language:
        snippet["defaultLanguage"] = args.language
    privacy = "private" if args.publish_at else args.privacy
    status_obj: Dict[str, Any] = {
        "privacyStatus": privacy,
        "selfDeclaredMadeForKids": bool(args.made_for_kids),
    }
    if args.publish_at:
        status_obj["publishAt"] = args.publish_at

    created = _yt_upload_resumable(
        Path(args.file),
        {"snippet": snippet, "status": status_obj},
        chunk_mb=args.chunk_mb,
        mime_type=args.mime_type or None,
    )
    vid = created.get("id")
    out: Dict[str, Any] = {
        "status": "uploaded",
        "video_id": vid,
        "url": f"https://www.youtube.com/watch?v={vid}" if vid else None,
        "studio_url": f"https://studio.youtube.com/video/{vid}/edit" if vid else None,
        "title": (created.get("snippet") or {}).get("title"),
        "privacy": (created.get("status") or {}).get("privacyStatus"),
        "publish_at": (created.get("status") or {}).get("publishAt"),
        "upload_status": (created.get("status") or {}).get("uploadStatus"),
    }
    if vid and args.thumbnail:
        _yt_set_thumbnail(vid, Path(args.thumbnail))
        out["thumbnail_uploaded"] = True
    if vid and args.playlist_id:
        _yt_api_json(
            "POST",
            "playlistItems",
            params={"part": "snippet"},
            json_body={
                "snippet": {
                    "playlistId": args.playlist_id,
                    "resourceId": {"kind": "youtube#video", "videoId": vid},
                }
            },
        )
        out["added_to_playlist"] = args.playlist_id
    print(json.dumps(out, indent=2))
    return 0


def cmd_youtube_update(args: argparse.Namespace) -> int:
    vid = parse_youtube_video_id(args.video)
    cur_resp = _yt_api_json("GET", "videos", params={"part": "snippet,status", "id": vid})
    items = cur_resp.get("items") or []
    if not items:
        raise RuntimeError(f"YouTube video not found: {vid}")
    cur = items[0]
    sn = dict(cur.get("snippet") or {})
    st = dict(cur.get("status") or {})

    if args.title is not None:
        sn["title"] = args.title
    if args.description_file:
        sn["description"] = Path(args.description_file).read_text(encoding="utf-8")
    elif args.description is not None:
        sn["description"] = args.description
    if args.tags is not None:
        sn["tags"] = [t.strip() for t in args.tags.split(",") if t.strip()]
    if args.category_id is not None:
        sn["categoryId"] = str(args.category_id)
    if args.privacy is not None:
        st["privacyStatus"] = args.privacy
    if args.publish_at is not None:
        st["privacyStatus"] = "private"
        st["publishAt"] = args.publish_at

    # Keep only writable fields expected by videos.update
    snippet_payload = {
        k: sn[k]
        for k in ("title", "description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage")
        if k in sn
    }
    status_payload = {
        k: st[k]
        for k in ("privacyStatus", "publishAt", "embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids")
        if k in st
    }
    updated = _yt_api_json(
        "PUT",
        "videos",
        params={"part": "snippet,status"},
        json_body={"id": vid, "snippet": snippet_payload, "status": status_payload},
    )
    out: Dict[str, Any] = {
        "status": "updated",
        "video_id": vid,
        "url": f"https://www.youtube.com/watch?v={vid}",
        "title": (updated.get("snippet") or {}).get("title"),
        "privacy": (updated.get("status") or {}).get("privacyStatus"),
        "publish_at": (updated.get("status") or {}).get("publishAt"),
    }
    if args.thumbnail:
        _yt_set_thumbnail(vid, Path(args.thumbnail))
        out["thumbnail_uploaded"] = True
    print(json.dumps(out, indent=2))
    return 0


def cmd_youtube_thumbnail(args: argparse.Namespace) -> int:
    vid = parse_youtube_video_id(args.video)
    resp = _yt_set_thumbnail(vid, Path(args.image))
    print(json.dumps({"status": "thumbnail_updated", "video_id": vid, "response": resp}, indent=2))
    return 0


def cmd_youtube_playlists(args: argparse.Namespace) -> int:
    resp = _yt_api_json(
        "GET",
        "playlists",
        params={
            "part": "snippet,contentDetails,status",
            "mine": "true",
            "maxResults": max(1, min(50, int(args.max))),
        },
    )
    items = [
        {
            "id": p.get("id"),
            "title": (p.get("snippet") or {}).get("title"),
            "privacy": (p.get("status") or {}).get("privacyStatus"),
            "item_count": (p.get("contentDetails") or {}).get("itemCount"),
            "url": f"https://www.youtube.com/playlist?list={p.get('id')}",
        }
        for p in (resp.get("items") or [])
    ]
    print(json.dumps({"count": len(items), "playlists": items}, indent=2))
    return 0


def cmd_youtube_comments(args: argparse.Namespace) -> int:
    vid = parse_youtube_video_id(args.video)
    resp = _yt_api_json(
        "GET",
        "commentThreads",
        params={
            "part": "snippet,replies",
            "videoId": vid,
            "maxResults": max(1, min(100, int(args.max))),
            "order": args.order,
            "textFormat": "plainText",
        },
    )
    threads = []
    for th in resp.get("items") or []:
        top = ((th.get("snippet") or {}).get("topLevelComment") or {})
        tsn = top.get("snippet") or {}
        replies = [
            {
                "id": r.get("id"),
                "author": (r.get("snippet") or {}).get("authorDisplayName"),
                "text": (r.get("snippet") or {}).get("textDisplay"),
                "likes": (r.get("snippet") or {}).get("likeCount"),
                "published_at": (r.get("snippet") or {}).get("publishedAt"),
            }
            for r in ((th.get("replies") or {}).get("comments") or [])
        ]
        threads.append(
            {
                "id": top.get("id") or th.get("id"),
                "author": tsn.get("authorDisplayName"),
                "text": tsn.get("textDisplay"),
                "likes": tsn.get("likeCount"),
                "published_at": tsn.get("publishedAt"),
                "total_reply_count": (th.get("snippet") or {}).get("totalReplyCount", 0),
                "replies": replies,
            }
        )
    print(json.dumps({"video_id": vid, "count": len(threads), "comments": threads}, indent=2))
    return 0


def cmd_youtube_comment_reply(args: argparse.Namespace) -> int:
    resp = _yt_api_json(
        "POST",
        "comments",
        params={"part": "snippet"},
        json_body={"snippet": {"parentId": args.parent_id, "textOriginal": args.text}},
    )
    print(
        json.dumps(
            {
                "status": "replied",
                "comment_id": resp.get("id"),
                "parent_id": args.parent_id,
                "text": (resp.get("snippet") or {}).get("textDisplay"),
            },
            indent=2,
        )
    )
    return 0


def cmd_youtube_analytics(args: argparse.Namespace) -> int:
    today = utc_now().date()
    end_date = args.end or today.isoformat()
    start_date = args.start or (today - datetime.timedelta(days=max(1, int(args.days)))).isoformat()
    params: Dict[str, Any] = {
        "ids": "channel==MINE",
        "startDate": start_date,
        "endDate": end_date,
        "metrics": args.metrics,
    }
    if args.dimensions:
        params["dimensions"] = args.dimensions
    if args.video:
        params["filters"] = f"video=={parse_youtube_video_id(args.video)}"
    if args.sort:
        params["sort"] = args.sort
    if args.max:
        params["maxResults"] = max(1, min(200, int(args.max)))
    resp = _yt_api_json("GET", "reports", params=params, base_url=YOUTUBE_ANALYTICS_BASE)
    headers = [c.get("name") for c in (resp.get("columnHeaders") or [])]
    rows = [dict(zip(headers, r)) for r in (resp.get("rows") or [])] if headers else []
    print(json.dumps({"start_date": start_date, "end_date": end_date, "columns": headers, "row_count": len(rows), "rows": rows}, indent=2))
    return 0


def cmd_youtube_retention(args: argparse.Namespace) -> int:
    vid = parse_youtube_video_id(args.video)
    today = utc_now().date().isoformat()
    start_date = args.start or "2010-01-01"
    end_date = args.end or today
    params = {
        "ids": "channel==MINE",
        "startDate": start_date,
        "endDate": end_date,
        "metrics": "audienceWatchRatio,relativeRetentionPerformance",
        "dimensions": "elapsedVideoTimeRatio",
        "filters": f"video=={vid};audienceType=={args.audience_type}",
        "sort": "elapsedVideoTimeRatio",
    }
    resp = _yt_api_json("GET", "reports", params=params, base_url=YOUTUBE_ANALYTICS_BASE)
    headers = [c.get("name") for c in (resp.get("columnHeaders") or [])]
    rows = [dict(zip(headers, r)) for r in (resp.get("rows") or [])] if headers else []
    print(
        json.dumps(
            {
                "video_id": vid,
                "url": f"https://www.youtube.com/watch?v={vid}",
                "audience_type": args.audience_type,
                "start_date": start_date,
                "end_date": end_date,
                "points": len(rows),
                "rows": rows,
            },
            indent=2,
        )
    )
    return 0


def cmd_youtube_captions(args: argparse.Namespace) -> int:
    vid = parse_youtube_video_id(args.video)
    resp = _yt_api_json("GET", "captions", params={"part": "snippet", "videoId": vid})
    tracks = [
        {
            "id": it.get("id"),
            "language": (it.get("snippet") or {}).get("language"),
            "name": (it.get("snippet") or {}).get("name"),
            "track_kind": (it.get("snippet") or {}).get("trackKind"),
            "status": (it.get("snippet") or {}).get("status"),
            "last_updated": (it.get("snippet") or {}).get("lastUpdated"),
        }
        for it in (resp.get("items") or [])
    ]
    out: Dict[str, Any] = {"video_id": vid, "count": len(tracks), "tracks": tracks}
    if args.download_id or args.download_lang:
        chosen = None
        if args.download_id:
            chosen = next((t for t in tracks if t["id"] == args.download_id), None)
        else:
            lang = args.download_lang.lower()
            chosen = next((t for t in tracks if str(t.get("language") or "").lower() == lang and t.get("track_kind") != "ASR"), None)
            if not chosen:
                chosen = next((t for t in tracks if str(t.get("language") or "").lower().startswith(lang)), None)
        if not chosen:
            raise RuntimeError("No matching caption track found for this video.")
        dl_url = _yt_build_url(YOUTUBE_API_BASE, f"captions/{urllib.parse.quote(str(chosen['id']), safe='')}", {"tfmt": args.tfmt})
        raw_bytes: Optional[bytes] = None
        for attempt in range(2):
            token, _ = _yt_ensure_token(force_refresh=(attempt == 1))
            st, _, data = http_request(dl_url, method="GET", headers={"Authorization": f"Bearer {token}"}, timeout=60.0)
            if st == 401 and attempt == 0:
                continue
            if 200 <= st < 300:
                raw_bytes = data
                break
            raise RuntimeError(f"Caption download failed (HTTP {st}): {data.decode('utf-8', errors='replace')[:300]}")
        dest = Path(args.out) if args.out else Path(f"/tmp/creative_studio/youtube/{vid}_{chosen.get('language') or 'cap'}.{args.tfmt}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw_bytes or b"")
        out["downloaded"] = {"track": chosen, "format": args.tfmt, "path": str(dest), "size_bytes": len(raw_bytes or b"")}
    print(json.dumps(out, indent=2))
    return 0


def cmd_youtube_api(args: argparse.Namespace) -> int:
    params: Dict[str, Any] = {}
    for kv in args.query or []:
        if "=" not in kv:
            raise RuntimeError(f"Expected --query key=value, got: {kv!r}")
        k, v = kv.split("=", 1)
        params[k.strip()] = v.strip()
    body = json.loads(args.body) if args.body else None
    base = YOUTUBE_ANALYTICS_BASE if args.analytics else YOUTUBE_API_BASE
    resp = _yt_api_json(args.method.upper(), args.path, params=params, json_body=body, base_url=base)
    print(json.dumps(resp, indent=2))
    return 0


# ---------------------------------------------------------------------------
# Slack Web API & Official Remote MCP (Multi-Workspace + Drive Persistence)
# ---------------------------------------------------------------------------

SLACK_METHOD_RE = re.compile(r"^[A-Za-z][A-Za-z0-9._-]{1,64}$")
SLACK_CHANNEL_ID_RE = re.compile(r"^[CDG][A-Z0-9]{8,}$")
SLACK_PERMALINK_RE = re.compile(
    r"^https?://[A-Za-z0-9._-]+\.slack\.com/archives/([CDG][A-Z0-9]{8,})/p(\d{10})(\d{6})(?:[/?#].*)?$",
    re.IGNORECASE,
)
SLACK_ALLOWED_DOWNLOAD_SUFFIXES = (".slack.com", ".slack-edge.com")

SLACK_BOT_SCOPES = [
    "channels:history",
    "channels:read",
    "chat:write",
    "files:read",
    "files:write",
    "groups:history",
    "groups:read",
    "im:history",
    "im:read",
    "im:write",
    "mpim:history",
    "mpim:read",
    "reactions:read",
    "reactions:write",
    "users:read",
]
SLACK_USER_SCOPES = [
    "channels:history",
    "channels:read",
    "chat:write",
    "files:read",
    "files:write",
    "groups:history",
    "groups:read",
    "im:history",
    "im:read",
    "im:write",
    "mpim:history",
    "mpim:read",
    "reactions:read",
    "reactions:write",
    "search:read",
    "users:read",
    "users:read.email",
]


def _slack_build_manifest_yaml(mode: str = "both") -> str:
    lines = [
        "display_information:",
        "  name: Antigravity Studio",
        "  description: Connect Slack channels, threads, and files to Antigravity VMs",
    ]
    if mode in ("both", "bot"):
        lines += [
            "features:",
            "  bot_user:",
            "    display_name: Antigravity Studio",
            "    always_online: false",
        ]
    lines += [
        "oauth_config:",
        "  scopes:",
    ]
    if mode in ("both", "bot"):
        lines.append("    bot:")
        for s in SLACK_BOT_SCOPES:
            lines.append(f"      - {s}")
    if mode in ("both", "user"):
        lines.append("    user:")
        for s in SLACK_USER_SCOPES:
            lines.append(f"      - {s}")
    lines += [
        "settings:",
        "  org_deploy_enabled: false",
        "  socket_mode_enabled: false",
        "  token_rotation_enabled: false",
    ]
    return "\n".join(lines) + "\n"


def _slack_mask_token(tok: Optional[str]) -> Optional[str]:
    if not tok:
        return None
    s = str(tok)
    if len(s) <= 12:
        return "****"
    return f"{s[:9]}****{s[-4:]}"


def classify_slack_token(token: str) -> str:
    """Validate and classify official Slack OAuth tokens. Rejects browser cookie tokens."""
    t = (token or "").strip()
    if t.startswith(("xoxc-", "xoxd-")):
        raise RuntimeError(
            "Browser session/cookie tokens (`xoxc-` / `xoxd-`) are not allowed. "
            "Use an official Slack App User OAuth Token (`xoxp-...`) or Bot User OAuth Token (`xoxb-...`) from https://api.slack.com/apps."
        )
    if t.startswith(("xoxp-", "xoxe.xoxp-")):
        return "user"
    if t.startswith(("xoxb-", "xoxe.xoxb-")):
        return "bot"
    raise RuntimeError(
        "Unrecognized Slack token prefix. Expected an official User token (`xoxp-` / `xoxe.xoxp-`) "
        "or Bot token (`xoxb-` / `xoxe.xoxb-`) from https://api.slack.com/apps."
    )


def parse_slack_permalink(url: str) -> Optional[Tuple[str, str, Optional[str]]]:
    """Return (channel_id, message_ts, thread_ts_query) for a Slack archive permalink."""
    m = SLACK_PERMALINK_RE.match((url or "").strip())
    if not m:
        return None
    ch_id = m.group(1).upper()
    msg_ts = f"{m.group(2)}.{m.group(3)}"
    qs = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    thread_ts = (qs.get("thread_ts") or [None])[0]
    return ch_id, msg_ts, thread_ts


def _slack_is_allowed_download_url(url: str) -> bool:
    p = urllib.parse.urlparse((url or "").strip())
    host = (p.hostname or "").lower()
    if p.scheme != "https" or not host:
        return False
    return host == "slack.com" or any(host.endswith(suf) for suf in SLACK_ALLOWED_DOWNLOAD_SUFFIXES)


def _slack_load_store() -> Dict[str, Any]:
    local_doc = read_json_if_exists(SLACK_LOCAL_AUTH_PATH)
    drive_doc = drive_read_json(DRIVE_FOLDERS["auth"], SLACK_DRIVE_AUTH_NAME)
    chosen: Optional[Dict[str, Any]] = None
    if local_doc and drive_doc:
        lt = parse_iso_utc(str(local_doc.get("updated_at") or ""))
        dt = parse_iso_utc(str(drive_doc.get("updated_at") or ""))
        chosen = drive_doc if (dt and (not lt or dt > lt)) else local_doc
        if chosen is drive_doc:
            write_secure_json(SLACK_LOCAL_AUTH_PATH, drive_doc)
    elif drive_doc:
        write_secure_json(SLACK_LOCAL_AUTH_PATH, drive_doc)
        chosen = drive_doc
    else:
        chosen = local_doc
    if not isinstance(chosen, dict) or not isinstance(chosen.get("workspaces"), dict):
        return {"updated_at": None, "default": "default", "workspaces": {}}
    return chosen


def _slack_save_store(store: Dict[str, Any]) -> None:
    store["updated_at"] = utc_now_iso()
    write_secure_json(SLACK_LOCAL_AUTH_PATH, store)
    if drive_available():
        drive_upsert_json(DRIVE_FOLDERS["auth"], SLACK_DRIVE_AUTH_NAME, store)


def _slack_resolve_workspace(store: Dict[str, Any], name: str) -> Tuple[str, Dict[str, Any]]:
    workspaces = store.get("workspaces") or {}
    if not workspaces:
        raise RuntimeError(
            "No Slack workspace connected yet. Run `slack manifest` for a ready-to-paste Slack App YAML, "
            "then save your token via `slack set-token --stdin`."
        )
    key = (name or "").strip() or str(store.get("default") or "default")
    if key in workspaces:
        return key, workspaces[key]
    if not name and len(workspaces) == 1:
        only_key = next(iter(workspaces.keys()))
        return only_key, workspaces[only_key]
    raise RuntimeError(f"Slack workspace alias {key!r} not found. Connected: {', '.join(sorted(workspaces.keys()))}")


def _slack_get_token_entry(workspace: str, prefer: str = "auto") -> Tuple[str, str, Dict[str, Any]]:
    store = _slack_load_store()
    ws_key, ws = _slack_resolve_workspace(store, workspace)
    tokens = ws.get("tokens") if isinstance(ws.get("tokens"), dict) else {}
    if prefer == "user":
        entry = tokens.get("user")
        if not entry:
            raise RuntimeError(
                f"Slack workspace {ws_key!r} does not have a User OAuth token (`xoxp-`). "
                "Add one via `slack set-token --workspace " + ws_key + " --stdin`."
            )
        kind = "user"
    elif prefer == "bot":
        entry = tokens.get("bot")
        if not entry:
            raise RuntimeError(
                f"Slack workspace {ws_key!r} does not have a Bot OAuth token (`xoxb-`). "
                "Add one via `slack set-token --workspace " + ws_key + " --stdin`."
            )
        kind = "bot"
    else:
        if tokens.get("user"):
            kind, entry = "user", tokens["user"]
        elif tokens.get("bot"):
            kind, entry = "bot", tokens["bot"]
        else:
            raise RuntimeError(f"Slack workspace {ws_key!r} has no saved tokens.")

    tok = str(entry.get("access_token") or "").strip()
    if not tok:
        raise RuntimeError(f"Slack {kind} token for workspace {ws_key!r} is empty.")

    # Optional token rotation support if refresh_token + client_id + client_secret were stored
    exp = parse_iso_utc(str(entry.get("expires_at") or ""))
    if exp and exp <= utc_now() + datetime.timedelta(seconds=120) and entry.get("refresh_token") and entry.get("client_id") and entry.get("client_secret"):
        st, _, payload = http_json(
            f"{SLACK_API_BASE}/oauth.v2.access",
            method="POST",
            form_body={
                "client_id": entry["client_id"],
                "client_secret": entry["client_secret"],
                "grant_type": "refresh_token",
                "refresh_token": entry["refresh_token"],
            },
            timeout=30.0,
        )
        if st == 200 and isinstance(payload, dict) and payload.get("ok") and payload.get("access_token"):
            now = utc_now()
            entry["access_token"] = payload["access_token"]
            if payload.get("refresh_token"):
                entry["refresh_token"] = payload["refresh_token"]
            entry["expires_at"] = (now + datetime.timedelta(seconds=int(payload.get("expires_in") or 43200))).strftime("%Y-%m-%dT%H:%M:%SZ")
            _slack_save_store(store)
            tok = str(entry["access_token"])

    return ws_key, tok, entry


def _slack_api(
    method_name: str,
    *,
    workspace: str = "",
    prefer: str = "auto",
    params: Optional[Dict[str, Any]] = None,
    json_body: Optional[Dict[str, Any]] = None,
    form_body: Optional[Dict[str, str]] = None,
    token_override: Optional[str] = None,
    http_method: str = "POST",
    timeout: float = 45.0,
) -> Tuple[Dict[str, Any], Dict[str, str]]:
    mname = (method_name or "").strip()
    if not SLACK_METHOD_RE.match(mname):
        raise RuntimeError(f"Invalid Slack Web API method name: {method_name!r}")
    token = token_override if token_override is not None else _slack_get_token_entry(workspace, prefer=prefer)[1]
    url = f"{SLACK_API_BASE}/{mname}"
    if params:
        pairs = [(k, str(v)) for k, v in params.items() if v is not None and str(v) != ""]
        if pairs:
            url = f"{url}?{urllib.parse.urlencode(pairs)}"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
    st, resp_headers, payload = http_json(
        url,
        method=http_method.upper(),
        headers=headers,
        json_body=json_body,
        form_body=form_body,
        timeout=timeout,
    )
    if st == 429:
        retry_after = resp_headers.get("retry-after", "a few")
        raise RuntimeError(f"Slack rate-limited `{mname}` (HTTP 429; retry after {retry_after}s).")
    if st != 200 or not isinstance(payload, dict):
        raise RuntimeError(f"Slack API `{mname}` returned HTTP {st}: {str(payload)[:250]}")
    if not payload.get("ok"):
        err = payload.get("error") or "unknown_error"
        needed = payload.get("needed")
        extra = f" (needed scope: {needed})" if needed else ""
        raise RuntimeError(f"Slack API `{mname}` error: {err}{extra}")
    return payload, resp_headers


def _slack_resolve_channel_id(channel_ref: str, workspace: str = "", prefer: str = "auto") -> str:
    raw = (channel_ref or "").strip()
    pl = parse_slack_permalink(raw)
    if pl:
        return pl[0]
    if SLACK_CHANNEL_ID_RE.match(raw):
        return raw
    target = raw.lstrip("#").lower()
    if not target:
        raise RuntimeError("Channel ID or name is required.")
    for api_method in ("users.conversations", "conversations.list"):
        cursor = ""
        for _ in range(10):
            resp, _ = _slack_api(
                api_method,
                workspace=workspace,
                prefer=prefer,
                http_method="GET",
                params={
                    "types": "public_channel,private_channel",
                    "exclude_archived": "true",
                    "limit": 200,
                    "cursor": cursor or None,
                },
            )
            for ch in resp.get("channels") or []:
                if str(ch.get("name") or "").lower() == target or str(ch.get("name_normalized") or "").lower() == target:
                    return str(ch["id"])
            cursor = str((resp.get("response_metadata") or {}).get("next_cursor") or "").strip()
            if not cursor:
                break
    raise RuntimeError(f"Slack channel not found: {channel_ref!r}. Pass the channel ID (e.g. C01234567) or check `slack channels --mine`.")


def _slack_user_map(workspace: str = "", prefer: str = "auto") -> Dict[str, str]:
    mapping: Dict[str, str] = {}
    cursor = ""
    try:
        for _ in range(5):
            resp, _ = _slack_api(
                "users.list",
                workspace=workspace,
                prefer=prefer,
                http_method="GET",
                params={"limit": 200, "cursor": cursor or None},
            )
            for u in resp.get("members") or []:
                uid = u.get("id")
                prof = u.get("profile") or {}
                label = prof.get("display_name") or prof.get("real_name") or u.get("name") or uid
                if uid:
                    mapping[str(uid)] = str(label)
            cursor = str((resp.get("response_metadata") or {}).get("next_cursor") or "").strip()
            if not cursor:
                break
    except Exception:
        pass
    return mapping


def _safe_slack_status(verify: bool = False) -> Dict[str, Any]:
    try:
        store = _slack_load_store()
    except Exception as exc:
        return {"status": "error", "error": str(exc)[:200]}
    workspaces = store.get("workspaces") or {}
    if not workspaces:
        return {
            "status": "not_connected",
            "mcp_endpoint": SLACK_MCP_ENDPOINT,
            "auth_file": f"Antigravity_Creative_Bridge/_auth/{SLACK_DRIVE_AUTH_NAME}",
            "note": "No Slack workspace connected yet. Run `slack manifest` for the YAML app manifest, install to Slack, then save `xoxp-`/`xoxb-` via `slack set-token --stdin`.",
        }
    ws_summary: Dict[str, Any] = {}
    for ws_key, ws in workspaces.items():
        toks = ws.get("tokens") if isinstance(ws.get("tokens"), dict) else {}
        tok_out: Dict[str, Any] = {}
        for kind, entry in toks.items():
            item: Dict[str, Any] = {
                "token": _slack_mask_token(entry.get("access_token")),
                "team": entry.get("team"),
                "team_id": entry.get("team_id"),
                "user": entry.get("user"),
                "user_id": entry.get("user_id"),
                "bot_id": entry.get("bot_id"),
                "scopes": entry.get("scopes") or [],
                "saved_at": entry.get("saved_at"),
                "has_refresh_token": bool(entry.get("refresh_token")),
            }
            if verify:
                try:
                    auth_resp, hdrs = _slack_api("auth.test", workspace=ws_key, prefer=kind, http_method="POST")
                    item["verified"] = True
                    item["team"] = auth_resp.get("team")
                    item["user"] = auth_resp.get("user")
                    sc = hdrs.get("x-oauth-scopes")
                    if sc:
                        item["scopes"] = [s.strip() for s in sc.split(",") if s.strip()]
                except Exception as exc:
                    item["verified"] = False
                    item["error"] = str(exc)[:250]
            tok_out[kind] = item
        ws_summary[ws_key] = tok_out
    return {
        "status": "connected",
        "default_workspace": store.get("default") or next(iter(workspaces.keys())),
        "workspace_count": len(workspaces),
        "workspaces": ws_summary,
        "mcp_endpoint": SLACK_MCP_ENDPOINT,
        "auth_file": f"Antigravity_Creative_Bridge/_auth/{SLACK_DRIVE_AUTH_NAME}",
    }


def _slack_format_ts(ts: Any) -> Optional[str]:
    try:
        sec = float(str(ts))
        return datetime.datetime.fromtimestamp(sec, tz=datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError, OSError):
        return None


def _slack_compact_message(m: Dict[str, Any], users: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    uid = m.get("user")
    author = (users or {}).get(str(uid), uid) if uid else m.get("username") or m.get("bot_id") or "unknown"
    files = [
        {
            "id": f.get("id"),
            "name": f.get("name"),
            "mimetype": f.get("mimetype"),
            "size": f.get("size"),
            "url_private_download": f.get("url_private_download"),
        }
        for f in (m.get("files") or [])
        if isinstance(f, dict)
    ]
    out: Dict[str, Any] = {
        "ts": m.get("ts"),
        "time_utc": _slack_format_ts(m.get("ts")),
        "user_id": uid,
        "author": author,
        "text": m.get("text") or "",
    }
    if m.get("thread_ts") and m.get("thread_ts") != m.get("ts"):
        out["thread_ts"] = m.get("thread_ts")
    if m.get("reply_count"):
        out["reply_count"] = m.get("reply_count")
    if m.get("reactions"):
        out["reactions"] = [{"name": r.get("name"), "count": r.get("count")} for r in m["reactions"] if isinstance(r, dict)]
    if files:
        out["files"] = files
    return out


def cmd_slack_manifest(args: argparse.Namespace) -> int:
    print(_slack_build_manifest_yaml(args.mode), end="")
    return 0


def cmd_slack_status(args: argparse.Namespace) -> int:
    print(json.dumps(_safe_slack_status(verify=args.verify), indent=2))
    return 0


def cmd_slack_set_token(args: argparse.Namespace) -> int:
    if args.file:
        raw_tok = Path(args.file).read_text(encoding="utf-8-sig").strip()
    elif args.stdin:
        raw_tok = sys.stdin.read().strip()
    elif args.token:
        raw_tok = args.token.strip()
    else:
        raise RuntimeError("Provide token via --stdin (recommended), --file <path>, or --token <xoxp-/xoxb->.")
    detected = classify_slack_token(raw_tok)
    kind = detected if args.type == "auto" else args.type
    if kind != detected:
        raise RuntimeError(f"Token looks like a `{detected}` token, not `{kind}`.")

    auth_resp, hdrs = _slack_api("auth.test", token_override=raw_tok, http_method="POST")
    scopes = [s.strip() for s in (hdrs.get("x-oauth-scopes") or "").split(",") if s.strip()]
    ws_key = sanitize_slug(args.workspace or "default", max_len=40).lower()

    store = _slack_load_store()
    ws = store["workspaces"].setdefault(ws_key, {"tokens": {}})
    if not isinstance(ws.get("tokens"), dict):
        ws["tokens"] = {}
    entry: Dict[str, Any] = {
        "type": kind,
        "access_token": raw_tok,
        "team": auth_resp.get("team"),
        "team_id": auth_resp.get("team_id"),
        "url": auth_resp.get("url"),
        "user": auth_resp.get("user"),
        "user_id": auth_resp.get("user_id"),
        "bot_id": auth_resp.get("bot_id"),
        "enterprise_id": auth_resp.get("enterprise_id"),
        "scopes": scopes,
        "saved_at": utc_now_iso(),
    }
    if args.refresh_token:
        entry["refresh_token"] = args.refresh_token.strip()
    if args.client_id:
        entry["client_id"] = args.client_id.strip()
    if args.client_secret:
        entry["client_secret"] = args.client_secret.strip()
    ws["tokens"][kind] = entry
    if args.set_default or not store.get("default") or len(store["workspaces"]) == 1:
        store["default"] = ws_key
    _slack_save_store(store)

    print(
        json.dumps(
            {
                "status": "connected",
                "workspace": ws_key,
                "token_type": kind,
                "token_masked": _slack_mask_token(raw_tok),
                "team": entry["team"],
                "team_id": entry["team_id"],
                "workspace_url": entry["url"],
                "user": entry["user"],
                "user_id": entry["user_id"],
                "bot_id": entry["bot_id"],
                "scopes": scopes,
                "persisted_to_drive": drive_available(),
                "drive_auth_file": f"Antigravity_Creative_Bridge/_auth/{SLACK_DRIVE_AUTH_NAME}",
            },
            indent=2,
        )
    )
    return 0


def cmd_slack_remove(args: argparse.Namespace) -> int:
    if args.all:
        if SLACK_LOCAL_AUTH_PATH.exists():
            SLACK_LOCAL_AUTH_PATH.unlink()
        trashed = drive_trash_named(DRIVE_FOLDERS["auth"], SLACK_DRIVE_AUTH_NAME)
        print(json.dumps({"status": "removed_all", "drive_auth_trashed": trashed}, indent=2))
        return 0
    store = _slack_load_store()
    ws_key = sanitize_slug(args.workspace or store.get("default") or "default", max_len=40).lower()
    if ws_key not in store["workspaces"]:
        raise RuntimeError(f"Slack workspace {ws_key!r} not found.")
    del store["workspaces"][ws_key]
    if store.get("default") == ws_key:
        store["default"] = next(iter(store["workspaces"].keys()), "default")
    _slack_save_store(store)
    print(json.dumps({"status": "removed", "workspace": ws_key, "remaining": sorted(store["workspaces"].keys())}, indent=2))
    return 0


def cmd_slack_channels(args: argparse.Namespace) -> int:
    method = "users.conversations" if args.mine else "conversations.list"
    resp, _ = _slack_api(
        method,
        workspace=args.workspace,
        prefer=args.token_as,
        http_method="GET",
        params={
            "types": args.types,
            "exclude_archived": "false" if args.include_archived else "true",
            "limit": max(1, min(1000, int(args.limit))),
        },
    )
    flt = (args.filter or "").strip().lower()
    channels = []
    for ch in resp.get("channels") or []:
        name = ch.get("name") or ch.get("user") or ch.get("id")
        topic = (ch.get("topic") or {}).get("value") or ""
        purpose = (ch.get("purpose") or {}).get("value") or ""
        if flt and flt not in str(name).lower() and flt not in topic.lower() and flt not in purpose.lower():
            continue
        channels.append(
            {
                "id": ch.get("id"),
                "name": name,
                "is_private": bool(ch.get("is_private")),
                "is_im": bool(ch.get("is_im")),
                "is_mpim": bool(ch.get("is_mpim")),
                "is_member": ch.get("is_member"),
                "num_members": ch.get("num_members"),
                "topic": topic or None,
            }
        )
    print(json.dumps({"count": len(channels), "channels": channels}, indent=2))
    return 0


def cmd_slack_history(args: argparse.Namespace) -> int:
    ch_id = _slack_resolve_channel_id(args.channel, workspace=args.workspace, prefer=args.token_as)
    resp, _ = _slack_api(
        "conversations.history",
        workspace=args.workspace,
        prefer=args.token_as,
        http_method="GET",
        params={
            "channel": ch_id,
            "limit": max(1, min(200, int(args.limit))),
            "oldest": args.oldest or None,
            "latest": args.latest or None,
        },
    )
    users = _slack_user_map(args.workspace, args.token_as) if args.resolve_users else None
    msgs = [_slack_compact_message(m, users) for m in (resp.get("messages") or []) if isinstance(m, dict)]
    print(json.dumps({"channel_id": ch_id, "count": len(msgs), "has_more": bool(resp.get("has_more")), "messages": msgs}, indent=2))
    return 0


def cmd_slack_thread(args: argparse.Namespace) -> int:
    pl = parse_slack_permalink(args.channel)
    if pl:
        ch_id = pl[0]
        thread_ts = args.thread_ts or pl[2] or pl[1]
    else:
        if not args.thread_ts:
            raise RuntimeError("Provide `thread_ts` (or pass a full Slack message permalink URL).")
        ch_id = _slack_resolve_channel_id(args.channel, workspace=args.workspace, prefer=args.token_as)
        thread_ts = args.thread_ts.strip()
    resp, _ = _slack_api(
        "conversations.replies",
        workspace=args.workspace,
        prefer=args.token_as,
        http_method="GET",
        params={"channel": ch_id, "ts": thread_ts, "limit": max(1, min(200, int(args.limit)))},
    )
    users = _slack_user_map(args.workspace, args.token_as) if args.resolve_users else None
    msgs = [_slack_compact_message(m, users) for m in (resp.get("messages") or []) if isinstance(m, dict)]
    print(json.dumps({"channel_id": ch_id, "thread_ts": thread_ts, "count": len(msgs), "messages": msgs}, indent=2))
    return 0


def cmd_slack_search(args: argparse.Namespace) -> int:
    method = "search.files" if args.kind == "files" else "search.messages"
    resp, _ = _slack_api(
        method,
        workspace=args.workspace,
        prefer="user",
        http_method="GET",
        params={"query": args.query, "count": max(1, min(100, int(args.count))), "sort": args.sort},
    )
    if args.kind == "files":
        block = resp.get("files") or {}
        matches = [
            {
                "id": f.get("id"),
                "name": f.get("name"),
                "title": f.get("title"),
                "mimetype": f.get("mimetype"),
                "size": f.get("size"),
                "user": f.get("user"),
                "created_utc": _slack_format_ts(f.get("created")),
                "url_private_download": f.get("url_private_download"),
                "permalink": f.get("permalink"),
            }
            for f in (block.get("matches") or [])
        ]
    else:
        block = resp.get("messages") or {}
        matches = [
            {
                "channel_id": (m.get("channel") or {}).get("id"),
                "channel_name": (m.get("channel") or {}).get("name"),
                "ts": m.get("ts"),
                "time_utc": _slack_format_ts(m.get("ts")),
                "username": m.get("username") or m.get("user"),
                "text": m.get("text") or "",
                "permalink": m.get("permalink"),
            }
            for m in (block.get("matches") or [])
        ]
    print(json.dumps({"query": args.query, "kind": args.kind, "total": block.get("total", len(matches)), "count": len(matches), "matches": matches}, indent=2))
    return 0


def cmd_slack_send(args: argparse.Namespace) -> int:
    ch_id = _slack_resolve_channel_id(args.channel, workspace=args.workspace, prefer=args.token_as)
    body: Dict[str, Any] = {"channel": ch_id, "text": args.text}
    if args.thread_ts:
        body["thread_ts"] = args.thread_ts.strip()
    if args.reply_broadcast:
        body["reply_broadcast"] = True
    resp, _ = _slack_api("chat.postMessage", workspace=args.workspace, prefer=args.token_as, json_body=body)
    print(json.dumps({"status": "sent", "channel_id": resp.get("channel") or ch_id, "ts": resp.get("ts")}, indent=2))
    return 0


def cmd_slack_react(args: argparse.Namespace) -> int:
    ch_id = _slack_resolve_channel_id(args.channel, workspace=args.workspace, prefer=args.token_as)
    emoji = args.emoji.strip().strip(":")
    _slack_api(
        "reactions.add",
        workspace=args.workspace,
        prefer=args.token_as,
        json_body={"channel": ch_id, "timestamp": args.timestamp.strip(), "name": emoji},
    )
    print(json.dumps({"status": "reacted", "channel_id": ch_id, "timestamp": args.timestamp.strip(), "emoji": emoji}, indent=2))
    return 0


def cmd_slack_users(args: argparse.Namespace) -> int:
    resp, _ = _slack_api(
        "users.list",
        workspace=args.workspace,
        prefer=args.token_as,
        http_method="GET",
        params={"limit": max(1, min(1000, int(args.limit)))},
    )
    flt = (args.filter or "").strip().lower()
    users = []
    for u in resp.get("members") or []:
        if u.get("deleted") and not args.include_deleted:
            continue
        prof = u.get("profile") or {}
        rec = {
            "id": u.get("id"),
            "name": u.get("name"),
            "real_name": prof.get("real_name") or u.get("real_name"),
            "display_name": prof.get("display_name") or None,
            "email": prof.get("email") or None,
            "title": prof.get("title") or None,
            "is_bot": bool(u.get("is_bot")),
        }
        if flt and not any(flt in str(v or "").lower() for v in rec.values()):
            continue
        users.append(rec)
    print(json.dumps({"count": len(users), "users": users}, indent=2))
    return 0


def cmd_slack_files(args: argparse.Namespace) -> int:
    ch_id = _slack_resolve_channel_id(args.channel, workspace=args.workspace, prefer=args.token_as) if args.channel else None
    resp, _ = _slack_api(
        "files.list",
        workspace=args.workspace,
        prefer=args.token_as,
        http_method="GET",
        params={"channel": ch_id, "count": max(1, min(100, int(args.count))), "types": args.types or None},
    )
    files = [
        {
            "id": f.get("id"),
            "name": f.get("name"),
            "title": f.get("title"),
            "mimetype": f.get("mimetype"),
            "filetype": f.get("filetype"),
            "size": f.get("size"),
            "created_utc": _slack_format_ts(f.get("created")),
            "user": f.get("user"),
            "channels": f.get("channels") or [],
            "url_private_download": f.get("url_private_download"),
        }
        for f in (resp.get("files") or [])
    ]
    print(json.dumps({"count": len(files), "files": files}, indent=2))
    return 0


def cmd_slack_download(args: argparse.Namespace) -> int:
    ref = (args.file_ref or "").strip()
    _, token, _ = _slack_get_token_entry(args.workspace, prefer=args.token_as)
    filename = ""
    if ref.startswith("https://"):
        dl_url = ref
        filename = Path(urllib.parse.urlparse(ref).path).name
    else:
        info, _ = _slack_api("files.info", workspace=args.workspace, prefer=args.token_as, http_method="GET", params={"file": ref})
        fobj = info.get("file") or {}
        dl_url = str(fobj.get("url_private_download") or fobj.get("url_private") or "")
        filename = str(fobj.get("name") or f"slack_{ref}")
    if not _slack_is_allowed_download_url(dl_url):
        raise RuntimeError(f"Refusing to send Slack credentials to non-Slack download host: {dl_url!r}")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(args.filename or filename or "slack_file").name
    dest = out_dir / safe_name
    tmp = dest.with_suffix(dest.suffix + ".part")

    # Follow redirects manually so Authorization header is ONLY attached to *.slack.com / *.slack-edge.com
    opener = urllib.request.build_opener(_NoRedirectHandler)
    cur_url = dl_url
    h = hashlib.sha256()
    written = 0
    try:
        for _ in range(5):
            hdrs = {"User-Agent": f"Antigravity-Creative-Studio/{VERSION}"}
            if _slack_is_allowed_download_url(cur_url):
                hdrs["Authorization"] = f"Bearer {token}"
            req = urllib.request.Request(cur_url, headers=hdrs, method="GET")
            try:
                with opener.open(req, timeout=300.0) as resp, open(tmp, "wb") as fh:
                    while True:
                        chunk = resp.read(1024 * 1024)
                        if not chunk:
                            break
                        fh.write(chunk)
                        h.update(chunk)
                        written += len(chunk)
                tmp.replace(dest)
                break
            except urllib.error.HTTPError as e:
                loc = e.headers.get("Location") if e.headers else None
                if e.code in (301, 302, 303, 307, 308) and loc and loc.startswith("https://"):
                    cur_url = loc
                    continue
                raise RuntimeError(f"Slack file download failed (HTTP {e.code})")
        else:
            raise RuntimeError("Too many redirects while downloading Slack file.")
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise

    print(json.dumps({"status": "downloaded", "path": str(dest), "filename": safe_name, "size_bytes": written, "sha256": h.hexdigest().lower()}, indent=2))
    return 0


def cmd_slack_upload(args: argparse.Namespace) -> int:
    src = Path(args.file)
    if not src.is_file():
        raise RuntimeError(f"File not found: {src}")
    size = src.stat().st_size
    if size <= 0:
        raise RuntimeError(f"File is empty: {src}")
    fname = Path(args.filename or src.name).name
    ch_id = _slack_resolve_channel_id(args.channel, workspace=args.workspace, prefer=args.token_as) if args.channel else None

    # Step 1: getUploadURLExternal (replaces retired files.upload)
    ext, _ = _slack_api(
        "files.getUploadURLExternal",
        workspace=args.workspace,
        prefer=args.token_as,
        form_body={"filename": fname, "length": str(size)},
    )
    upload_url = str(ext.get("upload_url") or "")
    file_id = str(ext.get("file_id") or "")
    if not upload_url.startswith("https://") or not file_id:
        raise RuntimeError("Slack did not return a valid upload_url / file_id.")

    # Step 2: stream bytes to presigned upload URL (no Bearer token sent)
    ctype = mimetypes.guess_type(fname)[0] or "application/octet-stream"
    with open(src, "rb") as fh:
        req = urllib.request.Request(
            upload_url,
            data=fh,
            headers={
                "Content-Type": ctype,
                "Content-Length": str(size),
                "User-Agent": f"Antigravity-Creative-Studio/{VERSION}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=300.0) as resp:
            if not (200 <= resp.status < 300):
                raise RuntimeError(f"Slack external file byte upload failed (HTTP {resp.status})")

    # Step 3: completeUploadExternal
    complete_body: Dict[str, Any] = {"files": [{"id": file_id, "title": args.title or fname}]}
    if ch_id:
        complete_body["channel_id"] = ch_id
    if args.thread_ts:
        complete_body["thread_ts"] = args.thread_ts.strip()
    if args.comment:
        complete_body["initial_comment"] = args.comment
    done, _ = _slack_api("files.completeUploadExternal", workspace=args.workspace, prefer=args.token_as, json_body=complete_body)
    print(json.dumps({"status": "uploaded", "file_id": file_id, "filename": fname, "size_bytes": size, "channel_id": ch_id, "files": done.get("files")}, indent=2))
    return 0


def _slack_mcp_client(workspace: str) -> StreamableMCPClient:
    _, token, _ = _slack_get_token_entry(workspace, prefer="user")
    client = StreamableMCPClient(SLACK_MCP_ENDPOINT, None)
    client.session = {"access_token": token}
    return client


def cmd_slack_mcp_tools(args: argparse.Namespace) -> int:
    return _handle_provider_tools(_slack_mcp_client(args.workspace), args.filter, args.schema)


def cmd_slack_mcp_call(args: argparse.Namespace) -> int:
    return _handle_provider_call(_slack_mcp_client(args.workspace), args.tool_name, args.args, args.args_file, args.timeout)


def cmd_slack_api(args: argparse.Namespace) -> int:
    body = json.loads(args.body) if args.body else None
    if args.get:
        resp, _ = _slack_api(args.method_name, workspace=args.workspace, prefer=args.token_as, http_method="GET", params=body if isinstance(body, dict) else None)
    else:
        resp, _ = _slack_api(args.method_name, workspace=args.workspace, prefer=args.token_as, http_method="POST", json_body=body if isinstance(body, dict) else None)
    print(json.dumps(resp, indent=2))
    return 0


# ---------------------------------------------------------------------------
# Google Flow + Chrome Browser Bridge Commands
# ---------------------------------------------------------------------------

def cmd_flow_queue(args: argparse.Namespace) -> int:
    job_id = f"flow_{int(time.time())}_{uuid.uuid4().hex[:6]}"
    ref_files: List[Dict[str, Any]] = []

    if args.ref:
        job_ref_folder_id = drive_mkdir(job_id, DRIVE_FOLDERS["from_antigravity"])
        for ref_path_str in args.ref:
            ref_path = Path(ref_path_str)
            if not ref_path.is_file():
                raise RuntimeError(f"Reference file not found: {ref_path}")
            fid = drive_upsert_file(job_ref_folder_id, ref_path.name, ref_path.read_bytes())
            ref_files.append(
                {
                    "filename": ref_path.name,
                    "size_bytes": ref_path.stat().st_size,
                    "sha256": sha256_file(ref_path),
                    "relative_path": f"from_antigravity/{job_id}/{ref_path.name}",
                    "drive_file_id": fid,
                }
            )

    job = {
        "job_id": job_id,
        "provider": "flow",
        "type": "generate",
        "status": "queued",
        "created_utc": utc_now_iso(),
        "project": args.project or "default",
        "shot_id": args.shot or job_id,
        "title": args.title or (args.prompt[:64].strip() + ("..." if len(args.prompt) > 64 else "")),
        "prompt": args.prompt,
        "model": args.model,
        "aspect_ratio": args.aspect,
        "duration": args.duration,
        "mode": args.mode,
        "notes": args.notes or "",
        "target_url": args.flow_url or "https://flow.google.com/",
        "reference_files": ref_files,
        "inbox_folder_url": f"https://drive.google.com/drive/folders/{DRIVE_FOLDERS['inbox_flow']}",
    }

    drive_id = drive_upsert_json(DRIVE_FOLDERS["jobs"], f"{job_id}.json", job)
    print(
        json.dumps(
            {
                "status": "queued",
                "job_id": job_id,
                "drive_file_id": drive_id,
                "job": job,
                "next_step": (
                    "The job is live in your Chrome Extension Side Panel under Google Flow. "
                    "Click 'Fill Prompt in Flow', verify settings & click Generate, then click Download — "
                    "the file will auto-sync back to Antigravity!"
                ),
            },
            indent=2,
        )
    )
    return 0


def cmd_bridge_search_job(args: argparse.Namespace) -> int:
    job_id = f"{args.provider}_{int(time.time())}_{uuid.uuid4().hex[:6]}"
    search_url = args.url or build_search_url(args.provider, args.query, args.category)
    job = {
        "job_id": job_id,
        "provider": args.provider,
        "type": "search",
        "status": "queued",
        "created_utc": utc_now_iso(),
        "project": args.project or "default",
        "title": args.title or f"{args.provider.title()}: {args.query}",
        "query": args.query,
        "category": args.category,
        "notes": args.notes or "",
        "target_url": search_url,
        "picks": [],
        "inbox_folder_url": f"https://drive.google.com/drive/folders/{DRIVE_FOLDERS.get('inbox_' + args.provider, DRIVE_FOLDERS['inbox'])}",
    }
    drive_id = drive_upsert_json(DRIVE_FOLDERS["jobs"], f"{job_id}.json", job)
    print(
        json.dumps(
            {
                "status": "queued",
                "job_id": job_id,
                "drive_file_id": drive_id,
                "search_url": search_url,
                "job": job,
            },
            indent=2,
        )
    )
    return 0


def cmd_bridge_jobs(args: argparse.Namespace) -> int:
    items = drive_list_folder(DRIVE_FOLDERS["jobs"])
    jobs = []
    for it in sorted(items, key=lambda x: x.get("modifiedTime", ""), reverse=True)[: args.limit]:
        if not it.get("name", "").endswith(".json"):
            continue
        try:
            j = drive_download_json(it["id"])
            if args.provider and args.provider != "all" and j.get("provider") != args.provider:
                continue
            j["_drive_id"] = it["id"]
            jobs.append(j)
        except Exception:
            continue
    print(json.dumps({"count": len(jobs), "jobs": jobs}, indent=2))
    return 0


def cmd_bridge_results(args: argparse.Namespace) -> int:
    items = drive_list_folder(DRIVE_FOLDERS["responses"])
    matches = [it for it in items if args.job_id in it.get("name", "")]
    matches.sort(key=lambda x: x.get("modifiedTime", ""), reverse=True)
    if not matches:
        print(json.dumps({"status": "pending", "job_id": args.job_id, "message": "No scanned page results received yet."}, indent=2))
        return 1
    data = drive_download_json(matches[0]["id"])
    downloaded_thumbs: List[Dict[str, Any]] = []
    if args.download_thumbs:
        out_dir = Path(args.thumb_dir) / sanitize_slug(args.job_id)
        out_dir.mkdir(parents=True, exist_ok=True)
        for idx, cand in enumerate(data.get("items", [])[: args.max_thumbs], start=1):
            turl = cand.get("thumbnail") or ""
            if not turl.startswith("http"):
                continue
            try:
                st, hdrs, raw = http_request(turl, timeout=15.0)
                if st < 400 and raw:
                    ct = hdrs.get("content-type", "")
                    ext = ".png" if "png" in ct else (".webp" if "webp" in ct else ".jpg")
                    p = out_dir / f"{idx:02d}_{sanitize_slug(cand.get('title', 'item'), 30)}{ext}"
                    p.write_bytes(raw)
                    cand["local_thumb"] = str(p)
                    downloaded_thumbs.append({"index": idx, "path": str(p), "title": cand.get("title"), "url": cand.get("url")})
            except Exception:
                pass
    print(json.dumps({"status": "ok", "file": matches[0]["name"], "data": data, "downloaded_thumbs": downloaded_thumbs}, indent=2))
    return 0


def cmd_bridge_pick(args: argparse.Namespace) -> int:
    fname = f"{args.job_id}.json"
    items = drive_list_folder(DRIVE_FOLDERS["jobs"])
    match = next((it for it in items if it.get("name") == fname), None)
    if not match:
        raise RuntimeError(f"Job '{args.job_id}' not found in Drive jobs/.")
    job = drive_download_json(match["id"])
    picks = job.get("picks") or []
    for u in args.url:
        if not any(p.get("url") == u for p in picks):
            picks.append({"url": u, "note": args.note or "Recommended by Antigravity", "picked_utc": utc_now_iso()})
    job["picks"] = picks
    job["status"] = "picked"
    job["updated_utc"] = utc_now_iso()
    drive_upsert_json(DRIVE_FOLDERS["jobs"], fname, job)
    print(json.dumps({"status": "picked", "job_id": args.job_id, "picks": picks}, indent=2))
    return 0


def _collect_inbox_entries(provider_filter: str) -> List[Dict[str, Any]]:
    providers = ["flow", "storyblocks", "freepik", "frameio", "framekit", "sume", "envato", "artlist", "motionarray", "istock", "other"] if provider_filter == "all" else [provider_filter]
    entries: List[Dict[str, Any]] = []
    for prov in providers:
        fid = DRIVE_FOLDERS.get(f"inbox_{prov}")
        if not fid:
            continue
        items = drive_list_folder(fid)
        meta_by_stem: Dict[str, Dict[str, Any]] = {}
        media_items: List[Dict[str, Any]] = []
        for it in items:
            if it.get("mimeType") == "application/vnd.google-apps.folder":
                continue
            name = it.get("name", "")
            if name.endswith(".meta.json"):
                meta_by_stem[name[:-10]] = it
            else:
                media_items.append(it)
        for it in media_items:
            name = it["name"]
            meta_item = meta_by_stem.get(name) or meta_by_stem.get(Path(name).stem)
            entries.append(
                {
                    "provider": prov,
                    "id": it["id"],
                    "name": name,
                    "size_bytes": int(it.get("size", 0)) if it.get("size") else 0,
                    "modified_utc": it.get("modifiedTime"),
                    "meta_drive_id": meta_item["id"] if meta_item else None,
                }
            )
    entries.sort(key=lambda x: x.get("modified_utc") or "", reverse=True)
    return entries


def cmd_bridge_inbox(args: argparse.Namespace) -> int:
    entries = _collect_inbox_entries(args.provider)
    if args.name:
        needle = args.name.lower()
        entries = [e for e in entries if needle in e["name"].lower()]
    if args.job_id:
        filtered = []
        for e in entries:
            if args.job_id in e["name"]:
                filtered.append(e)
            elif e.get("meta_drive_id"):
                try:
                    m = drive_download_json(e["meta_drive_id"])
                    if m.get("job_id") == args.job_id:
                        e["meta"] = m
                        filtered.append(e)
                except Exception:
                    pass
        entries = filtered

    if not args.download_latest and not args.download_all:
        # Attach metadata for top 10
        for e in entries[:10]:
            if e.get("meta_drive_id") and "meta" not in e:
                try:
                    e["meta"] = drive_download_json(e["meta_drive_id"])
                except Exception:
                    pass
        print(json.dumps({"status": "ok", "count": len(entries), "items": entries[: args.limit]}, indent=2))
        return 0

    targets = entries[:1] if args.download_latest else entries[: args.limit]
    if not targets:
        print(json.dumps({"status": "empty", "message": "No matching assets in Creative Bridge inbox yet."}, indent=2))
        return 1

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    downloaded = []
    for e in targets:
        meta = e.get("meta")
        if not meta and e.get("meta_drive_id"):
            try:
                meta = drive_download_json(e["meta_drive_id"])
            except Exception:
                meta = None
        orig_name = (meta or {}).get("original_filename") or e["name"]
        dest = out_dir / orig_name
        run_gdrive(["readonly", "download", e["id"], "--out", str(dest)])
        actual_sha = sha256_file(dest)
        expected_sha = ((meta or {}).get("sha256") or "").lower()
        downloaded.append(
            {
                "provider": e["provider"],
                "local_path": str(dest),
                "filename": orig_name,
                "size_bytes": dest.stat().st_size,
                "sha256": actual_sha,
                "sha256_verified": (not expected_sha) or (actual_sha == expected_sha),
                "drive_file_id": e["id"],
                "meta": meta,
            }
        )
    print(json.dumps({"status": "ok", "count": len(downloaded), "downloaded": downloaded}, indent=2))
    return 0


def cmd_bridge_wait(args: argparse.Namespace) -> int:
    deadline = time.monotonic() + args.timeout
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    while time.monotonic() < deadline:
        entries = _collect_inbox_entries(args.provider)
        for e in entries:
            meta = None
            matched = args.job_id in e["name"]
            if e.get("meta_drive_id"):
                try:
                    meta = drive_download_json(e["meta_drive_id"])
                    if meta.get("job_id") == args.job_id:
                        matched = True
                except Exception:
                    pass
            if matched:
                expected_size = int((meta or {}).get("size_bytes", -1))
                if expected_size > 0 and e["size_bytes"] != expected_size:
                    continue
                orig_name = (meta or {}).get("original_filename") or e["name"]
                dest = out_dir / orig_name
                run_gdrive(["readonly", "download", e["id"], "--out", str(dest)])
                actual_sha = sha256_file(dest)
                expected_sha = ((meta or {}).get("sha256") or "").lower()
                if expected_sha and actual_sha != expected_sha:
                    time.sleep(2.0)
                    continue
                print(
                    json.dumps(
                        {
                            "status": "received",
                            "job_id": args.job_id,
                            "provider": e["provider"],
                            "local_path": str(dest),
                            "size_bytes": dest.stat().st_size,
                            "sha256": actual_sha,
                            "meta": meta,
                        },
                        indent=2,
                    )
                )
                return 0
        time.sleep(args.poll)

    print(json.dumps({"status": "timeout", "job_id": args.job_id, "waited_sec": args.timeout}, indent=2))
    return 2


# ---------------------------------------------------------------------------
# Argument Parser Wiring
# ---------------------------------------------------------------------------

def add_mcp_provider_subparser(
    sub: argparse._SubParsersAction,
    name: str,
    provider: OAuthMCPProvider,
    archive_key: str,
    with_guest: bool = False,
    aliases: Optional[List[str]] = None,
) -> None:
    p = sub.add_parser(name, aliases=aliases or [], help=f"Official {name.title()} MCP connector ({provider.mcp_endpoint})")
    s = p.add_subparsers(dest=f"{name}_cmd", required=True)

    # auth
    p_auth = s.add_parser("auth", help=f"OAuth 2.1 PKCE login for {name.title()} MCP")
    s_auth = p_auth.add_subparsers(dest=f"{name}_auth_cmd", required=True)

    p_as = s_auth.add_parser("start", help="Generate 1-click OAuth sign-in URL")
    p_as.add_argument("--redirect-uri", default=provider.default_redirect_uri)
    p_as.add_argument("--client-id", default=provider.default_cimd_url if provider.use_cimd else "")
    p_as.add_argument("--client-name", default=CLIENT_NAME)
    p_as.set_defaults(func=lambda a, pr=provider: (print(json.dumps(pr.start_auth(a.redirect_uri, a.client_id, a.client_name), indent=2)) or 0))

    p_af = s_auth.add_parser("finish", help="Complete OAuth using pasted callback URL")
    p_af.add_argument("callback", help="Full redirect callback URL (or code)")
    p_af.set_defaults(func=lambda a, pr=provider: (print(json.dumps(pr.finish_auth(a.callback), indent=2)) or 0))

    p_ast = s_auth.add_parser("status", help="Check connection status")
    p_ast.add_argument("--verify", action="store_true", help="Live-verify against remote MCP server")
    p_ast.add_argument("--refresh", action="store_true", help="Force OAuth token refresh")
    def _auth_stat(a: argparse.Namespace, pr: OAuthMCPProvider = provider) -> int:
        rc, out = _handle_provider_auth_status(pr, verify=a.verify, refresh=a.refresh)
        print(json.dumps(out, indent=2))
        return rc
    p_ast.set_defaults(func=_auth_stat)

    p_alo = s_auth.add_parser("logout", help="Revoke and clear stored OAuth tokens")
    p_alo.set_defaults(func=lambda a, pr=provider: (print(json.dumps(pr.logout(), indent=2)) or 0))

    # tools
    p_t = s.add_parser("tools", help=f"List or inspect {name.title()} MCP tools")
    p_t.add_argument("--filter", default="")
    p_t.add_argument("--schema", default="")
    p_t.set_defaults(func=lambda a, pr=provider: _handle_provider_tools(StreamableMCPClient(pr.mcp_endpoint, pr), a.filter, a.schema))

    # call
    p_c = s.add_parser("call", help=f"Call any {name.title()} MCP tool")
    p_c.add_argument("tool_name")
    p_c.add_argument("--args", default="")
    p_c.add_argument("--args-file", default="")
    p_c.add_argument("--timeout", type=float, default=180.0)
    p_c.set_defaults(func=lambda a, pr=provider: _handle_provider_call(StreamableMCPClient(pr.mcp_endpoint, pr), a.tool_name, a.args, a.args_file, a.timeout))

    # download
    p_d = s.add_parser("download", help=f"Download an asset URL from {name.title()} (+ optional Drive archive)")
    p_d.add_argument("url")
    p_d.add_argument("--out", default=f"/tmp/creative_studio/{name}")
    p_d.add_argument("--filename", default="")
    p_d.add_argument("--archive-drive", action="store_true")
    p_d.set_defaults(func=lambda a, ak=archive_key: _handle_download(a.url, a.out, a.filename, ak if a.archive_drive else None))

    if with_guest:
        p_gt = s.add_parser("guest-tools", help="List Envato public guest search MCP tools (zero auth required)")
        p_gt.add_argument("--filter", default="")
        p_gt.add_argument("--schema", default="")
        p_gt.set_defaults(func=lambda a: _handle_provider_tools(StreamableMCPClient(ENVATO_GUEST_MCP_ENDPOINT, None), a.filter, a.schema))

        p_gc = s.add_parser("guest-call", help="Search Envato catalog immediately without login (guest MCP)")
        p_gc.add_argument("tool_name")
        p_gc.add_argument("--args", default="")
        p_gc.add_argument("--args-file", default="")
        p_gc.add_argument("--timeout", type=float, default=60.0)
        p_gc.set_defaults(func=lambda a: _handle_provider_call(StreamableMCPClient(ENVATO_GUEST_MCP_ENDPOINT, None), a.tool_name, a.args, a.args_file, a.timeout))


# ---------------------------------------------------------------------------
# Google Colab Official Hosted MCP (https://colaboratory.googleapis.com/mcp)
# ---------------------------------------------------------------------------

def _colab_load_auth(force_drive: bool = False) -> Optional[Dict[str, Any]]:
    local_doc = None if force_drive else read_json_if_exists(COLAB_LOCAL_AUTH_PATH)
    drive_doc = drive_read_json(DRIVE_FOLDERS["auth"], COLAB_DRIVE_AUTH_NAME)
    if local_doc and drive_doc:
        l_ts = parse_iso_utc(local_doc.get("updated_at", "")) or datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)
        d_ts = parse_iso_utc(drive_doc.get("updated_at", "")) or datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)
        if d_ts >= l_ts:
            write_secure_json(COLAB_LOCAL_AUTH_PATH, drive_doc)
            return drive_doc
        return local_doc
    if drive_doc:
        write_secure_json(COLAB_LOCAL_AUTH_PATH, drive_doc)
        return drive_doc
    return local_doc


def _colab_sync_cli_token(doc: Dict[str, Any]) -> None:
    """Mirror Drive-persisted OAuth token into ~/.config/colab-cli/token.json so `colab` CLI also works seamlessly."""
    try:
        rt = str(doc.get("refresh_token") or "").strip()
        cid = str(doc.get("client_id") or "").strip()
        if not rt or not cid:
            return
        COLAB_CLI_TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
        scopes_list = [s for s in str(doc.get("scopes") or COLAB_DEFAULT_SCOPES).split() if s]
        cli_doc = {
            "token": doc.get("access_token") or "",
            "refresh_token": rt,
            "token_uri": COLAB_TOKEN_ENDPOINT,
            "client_id": cid,
            "client_secret": doc.get("client_secret") or "",
            "scopes": scopes_list,
            "universe_domain": "googleapis.com",
            "account": doc.get("email") or "",
            "expiry": doc.get("expires_at") or "",
        }
        tmp = COLAB_CLI_TOKEN_PATH.with_suffix(".tmp")
        tmp.write_text(json.dumps(cli_doc, indent=2), encoding="utf-8")
        try:
            os.chmod(tmp, stat.S_IRUSR | stat.S_IWUSR)
        except OSError:
            pass
        tmp.replace(COLAB_CLI_TOKEN_PATH)
    except Exception:
        pass


def _colab_save_auth(doc: Dict[str, Any], sync_drive: bool = True) -> None:
    doc["updated_at"] = utc_now_iso()
    write_secure_json(COLAB_LOCAL_AUTH_PATH, doc)
    _colab_sync_cli_token(doc)
    if sync_drive:
        drive_upsert_json(DRIVE_FOLDERS["auth"], COLAB_DRIVE_AUTH_NAME, doc)


def _colab_load_pending() -> Optional[Dict[str, Any]]:
    local_doc = read_json_if_exists(COLAB_LOCAL_PENDING_PATH)
    if local_doc:
        return local_doc
    drive_doc = drive_read_json(DRIVE_FOLDERS["auth"], COLAB_DRIVE_PENDING_NAME)
    if drive_doc:
        write_secure_json(COLAB_LOCAL_PENDING_PATH, drive_doc)
        return drive_doc
    return None


def _colab_save_pending(doc: Dict[str, Any]) -> None:
    doc["updated_at"] = utc_now_iso()
    write_secure_json(COLAB_LOCAL_PENDING_PATH, doc)
    drive_upsert_json(DRIVE_FOLDERS["auth"], COLAB_DRIVE_PENDING_NAME, doc)


def _colab_clear_pending() -> None:
    if COLAB_LOCAL_PENDING_PATH.exists():
        COLAB_LOCAL_PENDING_PATH.unlink()
    drive_trash_named(DRIVE_FOLDERS["auth"], COLAB_DRIVE_PENDING_NAME)


def _colab_ensure_cli_installed() -> Dict[str, Any]:
    colab_bin = shutil.which("colab")
    if not colab_bin:
        proc = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-q", "google-colab-cli"],
            capture_output=True,
            text=True,
            timeout=180,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Failed to install google-colab-cli: {(proc.stderr or proc.stdout).strip()[:400]}")
        colab_bin = shutil.which("colab") or str(Path(sys.executable).parent / "colab")
    return {"installed": True, "binary": colab_bin}


def _colab_load_client_config(client_secret_file: str = "") -> Dict[str, str]:
    raw_cfg: Optional[Dict[str, Any]] = None
    source = "bundled_google_colab_cli"
    if client_secret_file:
        p = Path(client_secret_file).expanduser()
        if not p.is_file():
            raise RuntimeError(f"Client secret file not found: {p}")
        raw_cfg = json.loads(p.read_text(encoding="utf-8-sig"))
        source = str(p)
    else:
        try:
            import importlib.resources as ilr

            cfg_res = ilr.files("colab_cli").joinpath("oauth_config.json")
            if cfg_res.is_file():
                raw_cfg = json.loads(cfg_res.read_text(encoding="utf-8"))
        except Exception:
            _colab_ensure_cli_installed()
            import importlib.resources as ilr

            cfg_res = ilr.files("colab_cli").joinpath("oauth_config.json")
            if cfg_res.is_file():
                raw_cfg = json.loads(cfg_res.read_text(encoding="utf-8"))
    if not isinstance(raw_cfg, dict):
        raise RuntimeError("Could not load Google Colab OAuth client config (install google-colab-cli or pass --client-secret-file).")
    inner = raw_cfg.get("installed") or raw_cfg.get("web") or raw_cfg
    cid = str(inner.get("client_id") or "").strip()
    csec = str(inner.get("client_secret") or "").strip()
    if not cid:
        raise RuntimeError(f"Invalid OAuth client config from {source}: missing client_id")
    return {
        "client_id": cid,
        "client_secret": csec,
        "project_id": str(inner.get("project_id") or "").strip(),
        "source": source,
    }


def _colab_refresh_token(doc: Dict[str, Any]) -> Dict[str, Any]:
    rt = str(doc.get("refresh_token") or "").strip()
    cid = str(doc.get("client_id") or "").strip()
    csec = str(doc.get("client_secret") or "").strip()
    if not rt or not cid:
        raise RuntimeError("Colab OAuth session missing refresh_token or client_id — run `colab auth start`.")
    form: Dict[str, str] = {
        "grant_type": "refresh_token",
        "refresh_token": rt,
        "client_id": cid,
    }
    if csec:
        form["client_secret"] = csec
    status, _, data = http_json(COLAB_TOKEN_ENDPOINT, method="POST", form_body=form, timeout=30.0)
    if status != 200 or not isinstance(data, dict) or not data.get("access_token"):
        raise RuntimeError(f"Colab OAuth refresh failed ({status}): {data}")
    expires_in = int(data.get("expires_in") or 3600)
    doc["access_token"] = data["access_token"]
    if data.get("refresh_token"):
        doc["refresh_token"] = data["refresh_token"]
    if data.get("scope"):
        doc["scopes"] = data["scope"]
    doc["expires_at"] = (utc_now() + datetime.timedelta(seconds=max(60, expires_in - 60))).strftime("%Y-%m-%dT%H:%M:%SZ")
    _colab_save_auth(doc, sync_drive=True)
    return doc


def _colab_get_valid_auth(force_refresh: bool = False) -> Dict[str, Any]:
    doc = _colab_load_auth()
    if not doc or not (doc.get("access_token") or doc.get("refresh_token")):
        raise RuntimeError("Google Colab MCP is not connected yet. Run `colab auth start` first.")
    exp = parse_iso_utc(doc.get("expires_at", ""))
    needs_refresh = force_refresh or not doc.get("access_token") or not exp or exp <= (utc_now() + datetime.timedelta(seconds=120))
    if needs_refresh and doc.get("refresh_token"):
        doc = _colab_refresh_token(doc)
    return doc


def _colab_discover_quota_project(access_token: str, preferred: str = "") -> Tuple[str, List[str]]:
    headers = {"Authorization": f"Bearer {access_token}"}
    status, _, data = http_json(
        "https://cloudresourcemanager.googleapis.com/v1/projects?filter=lifecycleState:ACTIVE",
        method="GET",
        headers=headers,
        timeout=25.0,
    )
    projects: List[str] = []
    if status == 200 and isinstance(data, dict):
        for p in data.get("projects") or []:
            pid = str(p.get("projectId") or "").strip()
            if pid:
                projects.append(pid)
    if preferred:
        return preferred, projects
    if COLAB_DEFAULT_QUOTA_PROJECT in projects:
        return COLAB_DEFAULT_QUOTA_PROJECT, projects
    if projects:
        return projects[0], projects
    return COLAB_DEFAULT_QUOTA_PROJECT, projects


def _colab_enable_api_on_project(access_token: str, project_id: str) -> Dict[str, Any]:
    if not project_id:
        return {"enabled": False, "reason": "no_project_id"}
    headers = {"Authorization": f"Bearer {access_token}"}
    check_url = f"https://serviceusage.googleapis.com/v1/projects/{urllib.parse.quote(project_id)}/services/colaboratory.googleapis.com"
    st, _, info = http_json(check_url, method="GET", headers=headers, timeout=25.0)
    if st == 200 and isinstance(info, dict) and info.get("state") == "ENABLED":
        return {"enabled": True, "project": project_id, "already_enabled": True}

    en_url = f"{check_url}:enable"
    st2, _, resp = http_json(en_url, method="POST", headers=headers, json_body={}, timeout=45.0)
    if st2 == 200 and isinstance(resp, dict):
        op_name = str(resp.get("name") or "").strip()
        if op_name and not resp.get("done"):
            for _ in range(10):
                time.sleep(2.0)
                st3, _, op = http_json(f"https://serviceusage.googleapis.com/v1/{op_name}", method="GET", headers=headers, timeout=20.0)
                if st3 == 200 and isinstance(op, dict) and op.get("done"):
                    return {"enabled": not bool(op.get("error")), "project": project_id, "operation": op_name, "error": op.get("error")}
        return {"enabled": True, "project": project_id, "operation": op_name}
    return {"enabled": False, "project": project_id, "http_status": st2, "detail": resp}


def _colab_parse_mcp_response(raw_bytes: bytes, content_type: str) -> Any:
    text = raw_bytes.decode("utf-8", errors="replace").strip()
    if not text:
        return None
    if "text/event-stream" in (content_type or "").lower() or text.startswith("data:") or "\ndata:" in text:
        last_msg: Any = None
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("data:"):
                payload = s[5:].strip()
                if not payload or payload == "[DONE]":
                    continue
                try:
                    ev = json.loads(payload)
                    if isinstance(ev, dict) and ("result" in ev or "error" in ev):
                        last_msg = ev
                except json.JSONDecodeError:
                    pass
        if last_msg is not None:
            return last_msg
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


def _colab_mcp_rpc(
    method: str,
    params: Optional[Dict[str, Any]] = None,
    *,
    require_auth: bool = True,
    timeout: float = 120.0,
) -> Dict[str, Any]:
    headers: Dict[str, str] = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    doc: Optional[Dict[str, Any]] = None
    if require_auth:
        doc = _colab_get_valid_auth()
        headers["Authorization"] = f"Bearer {doc['access_token']}"
        qp = str(doc.get("quota_project") or "").strip()
        if qp:
            headers["x-goog-user-project"] = qp

    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}
    raw_body = json.dumps(payload).encode("utf-8")

    status, resp_headers, raw = http_request(COLAB_MCP_ENDPOINT, method="POST", headers=headers, body=raw_body, timeout=timeout)
    if status == 401 and require_auth and doc and doc.get("refresh_token"):
        doc = _colab_get_valid_auth(force_refresh=True)
        headers["Authorization"] = f"Bearer {doc['access_token']}"
        status, resp_headers, raw = http_request(COLAB_MCP_ENDPOINT, method="POST", headers=headers, body=raw_body, timeout=timeout)

    parsed = _colab_parse_mcp_response(raw, resp_headers.get("content-type", ""))
    if status >= 400:
        raise RuntimeError(f"Colab MCP HTTP {status}: {parsed}")
    if isinstance(parsed, dict) and parsed.get("error"):
        raise RuntimeError(f"Colab MCP RPC error: {parsed['error']}")
    if not isinstance(parsed, dict) or "result" not in parsed:
        raise RuntimeError(f"Unexpected Colab MCP response ({status}): {str(parsed)[:400]}")
    return parsed["result"]


def _colab_extract_tool_payload(mcp_result: Dict[str, Any]) -> Tuple[bool, Any]:
    is_err = bool(mcp_result.get("isError"))
    if "structuredContent" in mcp_result and mcp_result["structuredContent"] is not None:
        return is_err, mcp_result["structuredContent"]
    content = mcp_result.get("content") or []
    texts = [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"]
    joined = "\n".join(texts).strip()
    if joined:
        try:
            return is_err, json.loads(joined)
        except json.JSONDecodeError:
            return is_err, joined
    return is_err, mcp_result


def _colab_call_tool(
    tool_name: str,
    arguments: Optional[Dict[str, Any]] = None,
    *,
    timeout: float = 360.0,
    reattach: bool = True,
    max_attempts: int = 8,
) -> Dict[str, Any]:
    args_copy = dict(arguments or {})
    if tool_name == "create_runtime" and not args_copy.get("requestId"):
        args_copy["requestId"] = str(uuid.uuid4())
    if tool_name == "execute_code" and args_copy.get("session") and not args_copy.get("executionId"):
        args_copy["executionId"] = str(uuid.uuid4())

    can_reattach = reattach and (
        (tool_name == "create_runtime" and bool(args_copy.get("requestId")))
        or (tool_name == "execute_code" and bool(args_copy.get("session")) and bool(args_copy.get("executionId")))
    )
    attempts = max_attempts if can_reattach else 1
    last_err: Optional[str] = None
    for attempt in range(1, attempts + 1):
        try:
            res = _colab_mcp_rpc("tools/call", {"name": tool_name, "arguments": args_copy}, require_auth=True, timeout=timeout)
            is_err, payload = _colab_extract_tool_payload(res)
            text_err = json.dumps(payload) if not isinstance(payload, str) else payload
            if is_err and can_reattach and attempt < attempts and ("DEADLINE_EXCEEDED" in text_err or "UNAVAILABLE" in text_err):
                last_err = text_err
                time.sleep(2.0)
                continue
            return {"ok": not is_err, "tool": tool_name, "result": payload, "raw": res}
        except Exception as exc:
            msg = str(exc)
            if can_reattach and attempt < attempts and ("DEADLINE_EXCEEDED" in msg or "UNAVAILABLE" in msg or "timed out" in msg.lower()):
                last_err = msg
                time.sleep(2.0)
                continue
            raise
    raise RuntimeError(f"Colab tool {tool_name} did not complete after {attempts} attempts: {last_err}")


def _colab_get_usage() -> Dict[str, Any]:
    url = "https://colab.research.google.com/tun/m/ccu-info?authuser=0"
    for attempt in range(2):
        doc = _colab_get_valid_auth(force_refresh=(attempt == 1))
        status, _, raw = http_request(
            url,
            method="GET",
            headers={
                "Authorization": f"Bearer {doc['access_token']}",
                "Accept": "application/json",
                "X-Colab-Client-Agent": "colab-cli",
            },
            timeout=25.0,
        )
        if status == 401 and attempt == 0:
            continue
        text = raw.decode("utf-8", errors="replace").strip()
        if text.startswith(")]}'"):
            text = text[4:].lstrip("\r\n")
        if 200 <= status < 300:
            data = json.loads(text) if text else {}
            return {
                "current_balance": float(data.get("currentBalance") or 0.0),
                "usage_rate_hourly": float(data.get("consumptionRateHourly") or 0.0),
                "active_assignments": int(data.get("assignmentsCount") or 0),
                "email": doc.get("email") or "",
            }
        raise RuntimeError(f"Colab ccu-info failed (HTTP {status}): {text[:300]}")
    raise RuntimeError("Colab ccu-info failed after token refresh.")


def _safe_colab_status(verify: bool = False) -> Dict[str, Any]:
    try:
        doc = _colab_load_auth()
        if not doc or not (doc.get("access_token") or doc.get("refresh_token")):
            return {
                "connected": False,
                "endpoint": COLAB_MCP_ENDPOINT,
                "auth_file": f"Antigravity_Creative_Bridge/_auth/{COLAB_DRIVE_AUTH_NAME}",
                "cli_installed": bool(shutil.which("colab")),
                "hint": "Run `colab auth start` to connect Google Colab Official Hosted MCP.",
            }
        info: Dict[str, Any] = {
            "connected": True,
            "endpoint": COLAB_MCP_ENDPOINT,
            "email": doc.get("email") or "",
            "quota_project": doc.get("quota_project") or "",
            "has_refresh_token": bool(doc.get("refresh_token")),
            "expires_at": doc.get("expires_at") or "",
            "cli_installed": bool(shutil.which("colab")),
            "auth_file": f"Antigravity_Creative_Bridge/_auth/{COLAB_DRIVE_AUTH_NAME}",
        }
        if verify:
            sub = _colab_call_tool("get_subscription", {}, timeout=30.0, reattach=False)
            info["verified"] = bool(sub.get("ok"))
            info["subscription"] = sub.get("result")
            try:
                info["usage"] = _colab_get_usage()
            except Exception as uexc:
                info["usage_error"] = str(uexc)[:200]
        return info
    except Exception as exc:
        return {"connected": False, "endpoint": COLAB_MCP_ENDPOINT, "error": str(exc)}


def cmd_colab_ensure(args: argparse.Namespace) -> int:
    cli_info = _colab_ensure_cli_installed()
    doc = _colab_load_auth(force_drive=True)
    if doc:
        _colab_sync_cli_token(doc)
    print(json.dumps({"status": "ok", "colab_cli": cli_info, "colab_mcp": _safe_colab_status(verify=bool(doc))}, indent=2))
    return 0


def cmd_colab_auth_start(args: argparse.Namespace) -> int:
    cfg = _colab_load_client_config(getattr(args, "client_secret_file", "") or "")
    verifier, challenge = pkce_pair()
    state = b64url(secrets.token_bytes(24))
    redirect_uri = COLAB_REMOTE_REDIRECT_URI
    params = {
        "response_type": "code",
        "client_id": cfg["client_id"],
        "redirect_uri": redirect_uri,
        "scope": COLAB_DEFAULT_SCOPES,
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "access_type": "offline",
        "prompt": "consent",
        "token_usage": "remote",
    }
    auth_url = f"{COLAB_AUTH_ENDPOINT}?{urllib.parse.urlencode(params)}"
    pending = {
        "client_id": cfg["client_id"],
        "client_secret": cfg["client_secret"],
        "redirect_uri": redirect_uri,
        "state": state,
        "code_verifier": verifier,
        "quota_project": (getattr(args, "quota_project", "") or "").strip(),
        "scopes": COLAB_DEFAULT_SCOPES,
        "created_at": utc_now_iso(),
    }
    _colab_save_pending(pending)
    print(
        json.dumps(
            {
                "status": "authorization_required",
                "provider": "google_colab_mcp",
                "endpoint": COLAB_MCP_ENDPOINT,
                "authorize_url": auth_url,
                "instructions": (
                    "Open authorize_url in your browser, sign in with your Google account, approve Colab access, "
                    "and copy the authorization code shown on Google's page, then run: colab auth finish \"<code>\""
                ),
            },
            indent=2,
        )
    )
    return 0


def cmd_colab_auth_finish(args: argparse.Namespace) -> int:
    raw_input = str(args.code_or_url or "").strip()
    pending = _colab_load_pending()
    if not pending:
        raise RuntimeError("No pending Colab OAuth login found. Run `colab auth start` first.")

    code = raw_input
    if raw_input.startswith("http://") or raw_input.startswith("https://"):
        parsed = urllib.parse.urlparse(raw_input)
        qs = urllib.parse.parse_qs(parsed.query)
        if qs.get("error"):
            raise RuntimeError(f"Google OAuth returned error: {qs['error'][0]}")
        code = (qs.get("code") or [""])[0].strip()
        returned_state = (qs.get("state") or [""])[0].strip()
        if returned_state and pending.get("state") and returned_state != pending["state"]:
            raise RuntimeError("OAuth state mismatch — re-run `colab auth start`.")
    if not code:
        raise RuntimeError("No authorization code found. Paste the code shown on Google's page.")

    form: Dict[str, str] = {
        "grant_type": "authorization_code",
        "code": code,
        "client_id": pending["client_id"],
        "redirect_uri": pending["redirect_uri"],
        "code_verifier": pending["code_verifier"],
    }
    if pending.get("client_secret"):
        form["client_secret"] = pending["client_secret"]

    status, _, tok = http_json(COLAB_TOKEN_ENDPOINT, method="POST", form_body=form, timeout=30.0)
    if status != 200 or not isinstance(tok, dict) or not tok.get("access_token"):
        raise RuntimeError(f"Colab OAuth token exchange failed ({status}): {tok}")

    access_token = tok["access_token"]
    expires_in = int(tok.get("expires_in") or 3600)

    # Fetch Google user email
    email = ""
    name = ""
    st_u, _, uinfo = http_json(
        "https://www.googleapis.com/oauth2/v3/userinfo",
        method="GET",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=20.0,
    )
    if st_u == 200 and isinstance(uinfo, dict):
        email = str(uinfo.get("email") or "")
        name = str(uinfo.get("name") or "")

    preferred_qp = (getattr(args, "quota_project", "") or pending.get("quota_project") or "").strip()
    quota_project, available_projects = _colab_discover_quota_project(access_token, preferred=preferred_qp)
    api_enable_result = _colab_enable_api_on_project(access_token, quota_project)

    auth_doc = {
        "provider": "google_colab_mcp",
        "endpoint": COLAB_MCP_ENDPOINT,
        "client_id": pending["client_id"],
        "client_secret": pending.get("client_secret") or "",
        "access_token": access_token,
        "refresh_token": tok.get("refresh_token") or "",
        "scopes": tok.get("scope") or pending.get("scopes") or COLAB_DEFAULT_SCOPES,
        "expires_at": (utc_now() + datetime.timedelta(seconds=max(60, expires_in - 60))).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "quota_project": quota_project,
        "email": email,
        "name": name,
        "connected_at": utc_now_iso(),
    }
    _colab_save_auth(auth_doc, sync_drive=True)
    _colab_clear_pending()

    # Live smoke check against https://colaboratory.googleapis.com/mcp
    verification: Dict[str, Any] = {}
    try:
        sub = _colab_call_tool("get_subscription", {}, timeout=30.0, reattach=False)
        specs = _colab_call_tool("list_runtime_specs", {}, timeout=30.0, reattach=False)
        verification = {
            "mcp_ok": bool(sub.get("ok") and specs.get("ok")),
            "subscription": sub.get("result"),
            "runtime_specs": specs.get("result"),
        }
    except Exception as exc:
        verification = {"mcp_ok": False, "error": str(exc)}

    print(
        json.dumps(
            {
                "status": "connected",
                "endpoint": COLAB_MCP_ENDPOINT,
                "email": email,
                "quota_project": quota_project,
                "available_projects": available_projects[:10],
                "api_enable": api_enable_result,
                "has_refresh_token": bool(auth_doc.get("refresh_token")),
                "persisted_to": f"Antigravity_Creative_Bridge/_auth/{COLAB_DRIVE_AUTH_NAME}",
                "verification": verification,
            },
            indent=2,
        )
    )
    return 0


def cmd_colab_auth_status(args: argparse.Namespace) -> int:
    print(json.dumps(_safe_colab_status(verify=bool(getattr(args, "verify", False))), indent=2))
    return 0


def cmd_colab_set_project(args: argparse.Namespace) -> int:
    doc = _colab_get_valid_auth()
    project_id = str(args.project_id or "").strip()
    if not project_id:
        raise RuntimeError("project_id is required.")
    en = _colab_enable_api_on_project(doc["access_token"], project_id)
    doc["quota_project"] = project_id
    _colab_save_auth(doc, sync_drive=True)
    print(json.dumps({"status": "updated", "quota_project": project_id, "api_enable": en, "verify": _safe_colab_status(verify=True)}, indent=2))
    return 0


def cmd_colab_tools(args: argparse.Namespace) -> int:
    res = _colab_mcp_rpc("tools/list", {}, require_auth=False, timeout=30.0)
    tools = res.get("tools") or []
    schema_name = (getattr(args, "schema", "") or "").strip()
    filt = (getattr(args, "filter", "") or "").strip().lower()
    if schema_name:
        matches = [t for t in tools if t.get("name") == schema_name]
        print(json.dumps({"endpoint": COLAB_MCP_ENDPOINT, "tool": matches[0] if matches else None}, indent=2))
        return 0
    matched = [
        {"name": t.get("name"), "description": (t.get("description") or "").splitlines()[0]}
        for t in tools
        if not filt or filt in str(t.get("name", "")).lower() or filt in str(t.get("description", "")).lower()
    ]
    print(json.dumps({"endpoint": COLAB_MCP_ENDPOINT, "total": len(tools), "matched": len(matched), "tools": matched}, indent=2))
    return 0


def cmd_colab_call(args: argparse.Namespace) -> int:
    raw_args: Dict[str, Any] = {}
    if getattr(args, "args_file", ""):
        raw_args = json.loads(Path(args.args_file).read_text(encoding="utf-8"))
    elif getattr(args, "args", ""):
        raw_args = json.loads(args.args)
    out = _colab_call_tool(
        args.tool_name,
        raw_args,
        timeout=float(getattr(args, "timeout", 360.0)),
        reattach=not bool(getattr(args, "no_reattach", False)),
    )
    print(json.dumps(out, indent=2))
    return 0 if out.get("ok") else 1


def cmd_colab_run(args: argparse.Namespace) -> int:
    code_str = args.code or ""
    if getattr(args, "code_file", ""):
        code_str = Path(args.code_file).read_text(encoding="utf-8")
    if not code_str.strip():
        raise RuntimeError("Provide --code or --code-file.")
    target = str(args.target or "").strip()
    call_args: Dict[str, Any] = {"code": code_str}
    if "/sessions/" in target:
        call_args["session"] = target
        call_args["executionId"] = str(uuid.uuid4())
    else:
        call_args["runtime"] = target if target.startswith("runtimes/") else f"runtimes/{target}"
    out = _colab_call_tool("execute_code", call_args, timeout=float(getattr(args, "timeout", 360.0)), reattach=True)
    print(json.dumps(out, indent=2))
    return 0 if out.get("ok") else 1


def _colab_runtime_connection(runtime_name: str) -> Tuple[str, str]:
    rname = runtime_name if runtime_name.startswith("runtimes/") else f"runtimes/{runtime_name}"
    res = _colab_call_tool("get_runtime", {"name": rname}, timeout=30.0, reattach=False)
    if not res.get("ok") or not isinstance(res.get("result"), dict):
        raise RuntimeError(f"Could not get runtime connectionInfo for {rname}: {res}")
    ci = res["result"].get("connectionInfo") or {}
    url = str(ci.get("url") or "").rstrip("/")
    tok = str(ci.get("token") or "")
    if not url or not tok:
        raise RuntimeError(f"Missing connectionInfo.url/token on runtime {rname}")
    return url, tok


def cmd_colab_upload(args: argparse.Namespace) -> int:
    local_path = Path(args.local_file).expanduser()
    if not local_path.is_file():
        raise RuntimeError(f"Local file not found: {local_path}")
    remote_path = str(args.remote_path).lstrip("/")
    url, tok = _colab_runtime_connection(args.runtime)
    hdrs = {"X-Colab-Runtime-Proxy-Token": tok, "Content-Type": "application/json"}

    # Ensure parent directories exist one level at a time
    parts = remote_path.split("/")[:-1]
    cur = ""
    for seg in parts:
        cur = f"{cur}/{seg}" if cur else seg
        http_json(f"{url}/api/contents/{urllib.parse.quote(cur, safe='/')}", method="PUT", headers=hdrs, json_body={"type": "directory"}, timeout=30.0)

    size = local_path.stat().st_size
    chunk_size = 24 * 1024 * 1024
    put_url = f"{url}/api/contents/{urllib.parse.quote(remote_path, safe='/')}"
    if size <= chunk_size:
        b64 = base64.b64encode(local_path.read_bytes()).decode("ascii")
        st, _, resp = http_json(put_url, method="PUT", headers=hdrs, json_body={"type": "file", "format": "base64", "content": b64}, timeout=180.0)
        if st >= 300:
            raise RuntimeError(f"Upload failed ({st}): {resp}")
    else:
        with open(local_path, "rb") as f:
            idx = 1
            sent = 0
            while sent < size:
                buf = f.read(chunk_size)
                sent += len(buf)
                chunk_num = -1 if sent >= size else idx
                b64 = base64.b64encode(buf).decode("ascii")
                st, _, resp = http_json(
                    put_url,
                    method="PUT",
                    headers=hdrs,
                    json_body={"type": "file", "format": "base64", "content": b64, "chunk": chunk_num},
                    timeout=180.0,
                )
                if st >= 300:
                    raise RuntimeError(f"Chunked upload failed at chunk {chunk_num} ({st}): {resp}")
                idx += 1
    print(json.dumps({"status": "uploaded", "runtime": args.runtime, "remote_path": f"/{remote_path}", "bytes": size}, indent=2))
    return 0


def cmd_colab_download(args: argparse.Namespace) -> int:
    remote_path = str(args.remote_path).lstrip("/")
    out_path = Path(args.out).expanduser()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    url, tok = _colab_runtime_connection(args.runtime)
    dl_url = f"{url}/files/{urllib.parse.quote(remote_path, safe='/')}"
    req = urllib.request.Request(dl_url, headers={"X-Colab-Runtime-Proxy-Token": tok, "User-Agent": f"Antigravity-Creative-Studio/{VERSION}"})
    total = 0
    with urllib.request.urlopen(req, timeout=300.0) as resp, open(out_path, "wb") as f:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)
            total += len(chunk)
    print(json.dumps({"status": "downloaded", "runtime": args.runtime, "remote_path": f"/{remote_path}", "saved_to": str(out_path), "bytes": total}, indent=2))
    return 0


def cmd_colab_usage(args: argparse.Namespace) -> int:
    usage = _colab_get_usage()
    runtimes_res = _colab_call_tool("list_runtimes", {}, timeout=30.0, reattach=False)
    runtimes = (runtimes_res.get("result") or {}).get("runtimes") if isinstance(runtimes_res.get("result"), dict) else []
    print(
        json.dumps(
            {
                "status": "ok",
                **usage,
                "active_runtimes": [
                    {
                        "name": r.get("name"),
                        "state": r.get("state"),
                        "spec": r.get("runtimeSpec"),
                    }
                    for r in (runtimes or [])
                ],
            },
            indent=2,
        )
    )
    return 0


def cmd_colab_stop_all(args: argparse.Namespace) -> int:
    runtimes_res = _colab_call_tool("list_runtimes", {}, timeout=30.0, reattach=False)
    runtimes = (runtimes_res.get("result") or {}).get("runtimes") if isinstance(runtimes_res.get("result"), dict) else []
    deleted: List[Dict[str, Any]] = []
    for r in runtimes or []:
        rname = r.get("name")
        if not rname:
            continue
        res = _colab_call_tool("delete_runtime", {"name": rname}, timeout=45.0, reattach=False)
        deleted.append({"name": rname, "ok": bool(res.get("ok"))})
    remaining_res = _colab_call_tool("list_runtimes", {}, timeout=30.0, reattach=False)
    remaining = (remaining_res.get("result") or {}).get("runtimes") if isinstance(remaining_res.get("result"), dict) else []
    usage = None
    try:
        usage = _colab_get_usage()
    except Exception:
        pass
    print(
        json.dumps(
            {
                "status": "ok",
                "deleted_count": len(deleted),
                "deleted": deleted,
                "remaining_runtimes": len(remaining or []),
                "usage": usage,
            },
            indent=2,
        )
    )
    return 0 if not remaining else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Antigravity Creative Studio Connector (Storyblocks + Freepik/Magnific + Frame.io V4 + Framekit/Digisell + Cloudflare + Google Colab + Seamlift + Envato + Google Flow + Artlist)")
    sub = p.add_subparsers(dest="group", required=True)

    # unified status
    p_st = sub.add_parser("status", help="Show live connection status across all studio MCPs and Drive/Chrome bridges")
    p_st.add_argument("--verify", action="store_true")
    p_st.set_defaults(func=cmd_status)

    # Official Remote MCPs
    add_mcp_provider_subparser(sub, "storyblocks", STORYBLOCKS_PROVIDER, "inbox_storyblocks", with_guest=False)
    add_mcp_provider_subparser(sub, "freepik", FREEPIK_PROVIDER, "inbox_freepik", with_guest=False, aliases=["magnific"])
    add_mcp_provider_subparser(sub, "frameio", FRAMEIO_PROVIDER, "inbox_frameio", with_guest=False, aliases=["frame"])
    add_mcp_provider_subparser(sub, "framekit", FRAMEKIT_PROVIDER, "inbox_framekit", with_guest=False, aliases=["digisell"])
    add_mcp_provider_subparser(sub, "envato", ENVATO_PROVIDER, "inbox_envato", with_guest=True)
    add_mcp_provider_subparser(sub, "cloudflare", CLOUDFLARE_PROVIDER, "inbox_other", with_guest=False, aliases=["cf"])

    # Google Colab Official Hosted MCP (https://colaboratory.googleapis.com/mcp)
    p_colab = sub.add_parser("colab", help="Google Colab Official Hosted MCP (https://colaboratory.googleapis.com/mcp) — CPU/GPU/TPU runtimes, sessions, execute_code & file transfer")
    s_colab = p_colab.add_subparsers(dest="colab_cmd", required=True)

    p_ca = s_colab.add_parser("auth", help="Authenticate Google Colab MCP (persisted privately in Drive _auth/colab_oauth.json)")
    s_ca = p_ca.add_subparsers(dest="colab_auth_cmd", required=True)
    p_cas = s_ca.add_parser("start", help="Generate 1-click Google OAuth URL with colaboratory scope")
    p_cas.add_argument("--quota-project", default="", help="Preferred Google Cloud quota project ID (defaults to drive-to-vimeo or auto-discovered)")
    p_cas.add_argument("--client-secret-file", default="", help="Optional custom Desktop OAuth client_secret.json (defaults to official google-colab-cli client)")
    p_cas.set_defaults(func=cmd_colab_auth_start)
    p_caf = s_ca.add_parser("finish", help="Exchange authorization code, auto-enable colaboratory.googleapis.com, and persist token to Drive")
    p_caf.add_argument("code_or_url", help="Authorization code shown on Google's page (or callback URL)")
    p_caf.add_argument("--quota-project", default="", help="Optional quota project override")
    p_caf.set_defaults(func=cmd_colab_auth_finish)
    p_cast = s_ca.add_parser("status", help="Check Google Colab MCP auth & subscription status")
    p_cast.add_argument("--verify", action="store_true")
    p_cast.set_defaults(func=cmd_colab_auth_status)
    p_casp = s_ca.add_parser("set-project", help="Switch Google Cloud quota project and enable colaboratory.googleapis.com")
    p_casp.add_argument("project_id")
    p_casp.set_defaults(func=cmd_colab_set_project)

    p_ce = s_colab.add_parser("ensure", help="Ensure google-colab-cli is installed and restore Drive-persisted Colab credentials")
    p_ce.set_defaults(func=cmd_colab_ensure)

    p_cus = s_colab.add_parser("usage", help="Check live Colab Pro+ compute-unit balance, hourly burn rate, and active runtimes")
    p_cus.set_defaults(func=cmd_colab_usage)

    p_csa = s_colab.add_parser("stop-all", help="Immediately terminate ALL active Colab runtimes and verify 0.00/hr burn rate")
    p_csa.set_defaults(func=cmd_colab_stop_all)

    p_ct = s_colab.add_parser("tools", help="List all 10 official tools on https://colaboratory.googleapis.com/mcp")
    p_ct.add_argument("--filter", default="")
    p_ct.add_argument("--schema", default="")
    p_ct.set_defaults(func=cmd_colab_tools)

    p_cc = s_colab.add_parser("call", help="Invoke any official Google Colab MCP tool (auto UUID + reattach on timeout)")
    p_cc.add_argument("tool_name")
    p_cc.add_argument("--args", default="")
    p_cc.add_argument("--args-file", default="")
    p_cc.add_argument("--timeout", type=float, default=360.0)
    p_cc.add_argument("--no-reattach", action="store_true")
    p_cc.set_defaults(func=cmd_colab_call)

    p_cr = s_colab.add_parser("run", help="Run Python code on a Colab runtime or stateful session")
    p_cr.add_argument("target", help="Runtime name (runtimes/<id>) or session name (runtimes/<id>/sessions/<sid>)")
    p_cr.add_argument("--code", default="")
    p_cr.add_argument("--code-file", default="")
    p_cr.add_argument("--timeout", type=float, default=360.0)
    p_cr.set_defaults(func=cmd_colab_run)

    p_cu = s_colab.add_parser("upload", help="Upload a local file directly to a Colab runtime via Jupyter proxy (supports large files)")
    p_cu.add_argument("runtime", help="Runtime ID or runtimes/<id>")
    p_cu.add_argument("local_file")
    p_cu.add_argument("remote_path", help="Destination path on runtime, e.g. content/data.mp4")
    p_cu.set_defaults(func=cmd_colab_upload)

    p_cd = s_colab.add_parser("download", help="Download a file directly from a Colab runtime via Jupyter proxy")
    p_cd.add_argument("runtime", help="Runtime ID or runtimes/<id>")
    p_cd.add_argument("remote_path", help="Path on runtime, e.g. content/output.mp4")
    p_cd.add_argument("--out", required=True, help="Local destination file path")
    p_cd.set_defaults(func=cmd_colab_download)

    # Sume CLI (115 live AI image/video/lipsync models + Drive key persistence & fallback)
    p_sume = sub.add_parser("sume", help="Sume CLI & API (https://api.sume.com) with Drive persistence and primary->backup fallback")
    s_sume = p_sume.add_subparsers(dest="sume_cmd", required=True)
    p_se = s_sume.add_parser("ensure", help="Ensure sume binary is installed and signed in using Drive _auth/sume_auth.json")
    p_se.set_defaults(func=cmd_sume_ensure)
    p_ss = s_sume.add_parser("status", help="Show masked Sume key slot(s) and live USD balance")
    p_ss.add_argument("--no-verify", action="store_true", help="Skip live balance API check")
    p_ss.set_defaults(func=cmd_sume_status)
    p_sd = s_sume.add_parser("doctor", help="Run `sume doctor` (with keys masked)")
    p_sd.set_defaults(func=cmd_sume_doctor)
    p_sk = s_sume.add_parser("set-key", help="Verify and save a live Sume API key to primary or backup slot (local + Drive)")
    p_sk.add_argument("--slot", choices=["primary", "backup"], default="primary")
    p_sk.add_argument("--stdin", action="store_true", help="Read API key from stdin (recommended)")
    p_sk.add_argument("--key", default="", help="API key string (prefer --stdin)")
    p_sk.set_defaults(func=cmd_sume_set_key)
    p_sx = s_sume.add_parser("exec", help="Run any `sume` CLI command with automatic primary->backup fallback on exit 3/7")
    p_sx.add_argument("sume_args", nargs=argparse.REMAINDER)
    p_sx.set_defaults(func=cmd_sume_exec)

    # Seamlift Zero-PC Drive Sync & Public Share Reader
    p_sl = sub.add_parser("seamlift", help="Seamlift (seamlift.com) zero-PC Google Drive sync & public share reader")
    s_sl = p_sl.add_subparsers(dest="seamlift_cmd", required=True)

    p_slp = s_sl.add_parser("push", help="Stream-upload a cut straight to Antigravity_Creative_Bridge/Seamlift_Sync (0 MB on PC)")
    p_slp.add_argument("file", help="Local video/media file path to upload")
    p_slp.add_argument("--subfolder", default="", help="Optional project subfolder (supports nested Client/Project)")
    p_slp.add_argument("--filename", default="", help="Optional target filename override")
    p_slp.add_argument("--mime-type", default="", help="Optional MIME type override (auto-guessed if omitted)")
    p_slp.set_defaults(func=cmd_seamlift_push)

    p_sll = s_sl.add_parser("ls", help="List files and project subfolders inside Seamlift_Sync")
    p_sll.add_argument("--subfolder", default="", help="Optional project subfolder inside Seamlift_Sync")
    p_sll.set_defaults(func=cmd_seamlift_ls)

    p_slr = s_sl.add_parser("read", help="Read video metadata, timecoded comments, ranges, to-dos & drawings from a Seamlift share link")
    p_slr.add_argument("share", help="Seamlift share URL (https://seamlift.com/share/<id>) or bare share ID")
    p_slr.add_argument("--open-only", action="store_true", help="Only return unresolved / non-done comments and to-dos")
    p_slr.add_argument("--no-points", action="store_true", help="Omit raw drawing polyline point arrays (keep drawing_summary)")
    p_slr.add_argument("--download", action="store_true", help="Download the review video (requires allow_downloads=true on share link)")
    p_slr.add_argument("--render-drawings", action="store_true", help="Extract frames & render vector drawings onto PNGs + contact sheet (requires ffmpeg + Pillow; downloads video unless --video passed)")
    p_slr.add_argument("--video", default="", help="Optional local video path to use with --render-drawings without re-downloading")
    p_slr.add_argument("--out", default="", help="Output directory for --download / --render-drawings (default: /tmp/creative_studio/seamlift/<id>)")
    p_slr.add_argument("--markdown", action="store_true", help="Print a human-readable Markdown revision checklist instead of JSON")
    p_slr.add_argument("--save-json", default="", help="Also save the full structured JSON payload to this file path")
    p_slr.set_defaults(func=cmd_seamlift_read)

    # YouTube Data API v3 & Analytics API v2 (OAuth 2.0 PKCE + Drive Persistence)
    p_yt = sub.add_parser("youtube", aliases=["yt"], help="YouTube Data API v3 & Analytics API v2 (OAuth 2.0 PKCE persisted in Drive _auth)")
    s_yt = p_yt.add_subparsers(dest="yt_cmd", required=True)

    p_yts = s_yt.add_parser("status", help="Show YouTube OAuth connection status (and live channel with --verify)")
    p_yts.add_argument("--verify", action="store_true", help="Refresh token if needed and query connected channel")
    p_yts.set_defaults(func=cmd_youtube_status)

    p_yta = s_yt.add_parser("auth", help="Connect, finish, or disconnect YouTube OAuth 2.0 login")
    s_yta = p_yta.add_subparsers(dest="yt_auth_cmd", required=True)

    p_ytas = s_yta.add_parser("start", help="Start Google OAuth 2.0 PKCE consent flow using client_secret.json (or saved client)")
    p_ytas.add_argument("--client-secret-file", default="", help="Path to downloaded Google Cloud OAuth client_secret_*.json")
    p_ytas.add_argument("--client-secret-json-stdin", action="store_true", help="Read full Google Cloud OAuth client JSON from stdin")
    p_ytas.add_argument("--client-id", default="", help="Google Cloud OAuth Client ID (if not passing JSON)")
    p_ytas.add_argument("--client-secret", default="", help="Google Cloud OAuth Client Secret (prefer --client-secret-stdin)")
    p_ytas.add_argument("--client-secret-stdin", action="store_true", help="Read Google Cloud OAuth Client Secret from stdin")
    p_ytas.add_argument("--client-type", choices=["installed", "web"], default="installed", help="OAuth client type (default: installed / Desktop app)")
    p_ytas.add_argument("--redirect-uri", default="", help=f"Optional redirect URI override (default: {YOUTUBE_DEFAULT_REDIRECT_URI})")
    p_ytas.add_argument("--scopes", default="", help="Optional space-separated Google OAuth scopes override")
    p_ytas.set_defaults(func=cmd_youtube_auth_start)

    p_ytaf = s_yta.add_parser("finish", help="Exchange pasted redirect callback URL (or code) for persistent Drive-stored refresh token")
    p_ytaf.add_argument("callback", help="Full redirected http://127.0.0.1:... URL or raw authorization code")
    p_ytaf.set_defaults(func=cmd_youtube_auth_finish)

    p_ytal = s_yta.add_parser("logout", help="Revoke YouTube token and delete local + Drive _auth/youtube_oauth.json")
    p_ytal.set_defaults(func=cmd_youtube_auth_logout)

    p_ytc = s_yt.add_parser("channel", help="Fetch full details & stats for the connected YouTube channel")
    p_ytc.set_defaults(func=cmd_youtube_channel)

    p_ytv = s_yt.add_parser("videos", help="List recent uploads (incl. private/unlisted/scheduled) on your channel (~2 quota units)")
    p_ytv.add_argument("--max", type=int, default=20, help="Number of videos to return (1-50)")
    p_ytv.add_argument("--page-token", default="", help="Optional next_page_token")
    p_ytv.set_defaults(func=cmd_youtube_videos)

    p_ytv1 = s_yt.add_parser("video", help="Get snippet, status, duration & statistics for a video URL or ID")
    p_ytv1.add_argument("video", help="YouTube URL (watch/shorts/youtu.be/studio) or 11-char video ID")
    p_ytv1.set_defaults(func=cmd_youtube_video)

    p_ytq = s_yt.add_parser("search", help="Search YouTube videos/channels/playlists (note: 100 quota units per call)")
    p_ytq.add_argument("query", help="Search query")
    p_ytq.add_argument("--max", type=int, default=10, help="Max results (1-50)")
    p_ytq.add_argument("--channel-id", default="", help="Restrict results to a specific channel ID")
    p_ytq.add_argument("--order", choices=["relevance", "date", "viewCount", "rating", "title"], default="relevance")
    p_ytq.add_argument("--type", choices=["video", "channel", "playlist"], default="video")
    p_ytq.set_defaults(func=cmd_youtube_search)

    p_ytu = s_yt.add_parser("upload", help="Resumable chunked upload of a video or Short (defaults to private)")
    p_ytu.add_argument("file", help="Path to local video file (.mp4, .mov, etc.)")
    p_ytu.add_argument("--title", required=True, help="Video title (max 100 chars)")
    p_ytu.add_argument("--description", default="", help="Video description text")
    p_ytu.add_argument("--description-file", default="", help="Read video description UTF-8 text from file")
    p_ytu.add_argument("--tags", default="", help="Comma-separated tags")
    p_ytu.add_argument("--category-id", default="22", help="YouTube category ID (default: 22 People & Blogs; 27 Education; 28 Science & Tech)")
    p_ytu.add_argument("--language", default="", help="Optional default language code (e.g. en)")
    p_ytu.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private", help="Visibility status (default: private)")
    p_ytu.add_argument("--publish-at", default="", help="Scheduled ISO-8601 UTC publish time (e.g. 2026-12-15T16:00:00Z; auto-sets privacy=private)")
    p_ytu.add_argument("--made-for-kids", action="store_true", help="Mark selfDeclaredMadeForKids=true")
    p_ytu.add_argument("--thumbnail", default="", help="Optional custom thumbnail image (.jpg/.png/.webp, <= 2 MB)")
    p_ytu.add_argument("--playlist-id", default="", help="Optional playlist ID to insert uploaded video into")
    p_ytu.add_argument("--chunk-mb", type=int, default=16, help="Upload chunk size in MiB (default: 16)")
    p_ytu.add_argument("--mime-type", default="", help="Optional MIME type override")
    p_ytu.set_defaults(func=cmd_youtube_upload)

    p_ytup = s_yt.add_parser("update", help="Update title/description/tags/category/privacy/schedule/thumbnail (preserves untouched fields)")
    p_ytup.add_argument("video", help="YouTube URL or 11-char video ID")
    p_ytup.add_argument("--title", default=None)
    p_ytup.add_argument("--description", default=None)
    p_ytup.add_argument("--description-file", default="")
    p_ytup.add_argument("--tags", default=None, help="Comma-separated replacement tags")
    p_ytup.add_argument("--category-id", default=None)
    p_ytup.add_argument("--privacy", choices=["private", "unlisted", "public"], default=None)
    p_ytup.add_argument("--publish-at", default=None, help="Scheduled ISO-8601 UTC time (forces privacy=private)")
    p_ytup.add_argument("--thumbnail", default="", help="Optional custom thumbnail (.jpg/.png/.webp, <= 2 MB)")
    p_ytup.set_defaults(func=cmd_youtube_update)

    p_ytt = s_yt.add_parser("thumbnail", help="Set/replace custom thumbnail for a video (.jpg/.png/.webp, <= 2 MB)")
    p_ytt.add_argument("video", help="YouTube URL or 11-char video ID")
    p_ytt.add_argument("image", help="Path to thumbnail image")
    p_ytt.set_defaults(func=cmd_youtube_thumbnail)

    p_ytp = s_yt.add_parser("playlists", help="List playlists owned by the connected channel")
    p_ytp.add_argument("--max", type=int, default=25)
    p_ytp.set_defaults(func=cmd_youtube_playlists)

    p_ytcm = s_yt.add_parser("comments", help="List comment threads (and replies) on a video")
    p_ytcm.add_argument("video", help="YouTube URL or 11-char video ID")
    p_ytcm.add_argument("--max", type=int, default=25)
    p_ytcm.add_argument("--order", choices=["time", "relevance"], default="time")
    p_ytcm.set_defaults(func=cmd_youtube_comments)

    p_ytcr = s_yt.add_parser("comment-reply", help="Reply to a top-level YouTube comment thread")
    p_ytcr.add_argument("parent_id", help="Top-level comment ID from `youtube comments`")
    p_ytcr.add_argument("text", help="Reply text")
    p_ytcr.set_defaults(func=cmd_youtube_comment_reply)

    p_ytan = s_yt.add_parser("analytics", help="Run a YouTube Analytics API v2 report for channel==MINE")
    p_ytan.add_argument("--days", type=int, default=28, help="Lookback window in days if --start omitted (default: 28)")
    p_ytan.add_argument("--start", default="", help="Start date YYYY-MM-DD")
    p_ytan.add_argument("--end", default="", help="End date YYYY-MM-DD")
    p_ytan.add_argument("--metrics", default="views,estimatedMinutesWatched,averageViewDuration,likes,subscribersGained")
    p_ytan.add_argument("--dimensions", default="day", help="e.g. day, video, country, insightTrafficSourceType (empty for totals)")
    p_ytan.add_argument("--video", default="", help="Optional video URL or ID filter")
    p_ytan.add_argument("--sort", default="", help="Optional sort expression (e.g. -views)")
    p_ytan.add_argument("--max", type=int, default=50)
    p_ytan.set_defaults(func=cmd_youtube_analytics)

    p_ytret = s_yt.add_parser("retention", help="Fetch 100-point audience retention curve for one of your videos")
    p_ytret.add_argument("video", help="YouTube URL or 11-char video ID")
    p_ytret.add_argument("--audience-type", choices=["ORGANIC", "AD_INSTREAM", "AD_INDISPLAY"], default="ORGANIC")
    p_ytret.add_argument("--start", default="", help="Start date YYYY-MM-DD (default: 2010-01-01)")
    p_ytret.add_argument("--end", default="", help="End date YYYY-MM-DD (default: today)")
    p_ytret.set_defaults(func=cmd_youtube_retention)

    p_ytcap = s_yt.add_parser("captions", help="List or download official caption tracks (.srt/.vtt) on your own channel video")
    p_ytcap.add_argument("video", help="YouTube URL or 11-char video ID")
    p_ytcap.add_argument("--download-lang", default="", help="Download best matching track for language code (e.g. en)")
    p_ytcap.add_argument("--download-id", default="", help="Download specific caption track ID")
    p_ytcap.add_argument("--tfmt", choices=["srt", "vtt", "sbv", "ttml"], default="srt")
    p_ytcap.add_argument("--out", default="", help="Optional output file path")
    p_ytcap.set_defaults(func=cmd_youtube_captions)

    p_ytapi = s_yt.add_parser("api", help="Call any YouTube Data API v3 (or --analytics v2) endpoint directly")
    p_ytapi.add_argument("method", choices=["GET", "POST", "PUT", "DELETE", "get", "post", "put", "delete"])
    p_ytapi.add_argument("path", help="Relative endpoint path (e.g. captions, playlists, videos)")
    p_ytapi.add_argument("--query", action="append", default=[], help="Query param key=value (repeatable)")
    p_ytapi.add_argument("--body", default="", help="Optional JSON request body string")
    p_ytapi.add_argument("--analytics", action="store_true", help="Target youtubeanalytics.googleapis.com/v2 instead of youtube/v3")
    p_ytapi.set_defaults(func=cmd_youtube_api)

    # Slack Web API & Official Remote MCP (Multi-Workspace + Drive Persistence)
    def _add_slack_common(sp: argparse.ArgumentParser, with_as: bool = True) -> None:
        sp.add_argument("--workspace", "-w", default="", help="Workspace alias (defaults to primary saved workspace)")
        if with_as:
            sp.add_argument("--as", dest="token_as", choices=["auto", "user", "bot"], default="auto", help="Token slot preference (default: auto, prefers user over bot)")

    p_slk = sub.add_parser("slack", help="Slack Web API & official remote MCP (https://mcp.slack.com/mcp, multi-workspace, Drive _auth)")
    s_slk = p_slk.add_subparsers(dest="slack_cmd", required=True)

    p_slkm = s_slk.add_parser("manifest", help="Print a ready-to-paste Slack App YAML manifest for https://api.slack.com/apps")
    p_slkm.add_argument("--mode", choices=["both", "bot", "user"], default="both")
    p_slkm.set_defaults(func=cmd_slack_manifest)

    p_slks = s_slk.add_parser("status", help="Show connected Slack workspace(s) and verify live token(s) with --verify")
    p_slks.add_argument("--verify", action="store_true")
    p_slks.set_defaults(func=cmd_slack_status)

    p_slkt = s_slk.add_parser("set-token", help="Verify via auth.test and persist an official xoxp-/xoxb- token (local + Drive _auth)")
    p_slkt.add_argument("--workspace", "-w", default="default", help="Workspace alias (e.g. default, astrum, spotter)")
    p_slkt.add_argument("--type", choices=["auto", "user", "bot"], default="auto")
    p_slkt.add_argument("--stdin", action="store_true", help="Read Slack token from stdin (recommended)")
    p_slkt.add_argument("--file", default="", help="Read Slack token from a text file")
    p_slkt.add_argument("--token", default="", help="Slack token string (prefer --stdin)")
    p_slkt.add_argument("--refresh-token", default="", help="Optional xoxe-1-... refresh token for rotating apps")
    p_slkt.add_argument("--client-id", default="", help="Optional Slack app Client ID (only for rotating tokens)")
    p_slkt.add_argument("--client-secret", default="", help="Optional Slack app Client Secret (only for rotating tokens)")
    p_slkt.add_argument("--set-default", action="store_true", help="Make this workspace alias the default")
    p_slkt.set_defaults(func=cmd_slack_set_token)

    p_slkr = s_slk.add_parser("remove", help="Remove a saved Slack workspace alias (or --all)")
    p_slkr.add_argument("--workspace", "-w", default="")
    p_slkr.add_argument("--all", action="store_true")
    p_slkr.set_defaults(func=cmd_slack_remove)

    p_slkc = s_slk.add_parser("channels", help="List public/private channels and DMs")
    _add_slack_common(p_slkc)
    p_slkc.add_argument("--types", default="public_channel,private_channel", help="Comma-separated: public_channel,private_channel,im,mpim")
    p_slkc.add_argument("--mine", action="store_true", help="Only list conversations the user/bot is a member of")
    p_slkc.add_argument("--limit", type=int, default=100)
    p_slkc.add_argument("--filter", default="", help="Substring filter on channel name/topic/purpose")
    p_slkc.add_argument("--include-archived", action="store_true")
    p_slkc.set_defaults(func=cmd_slack_channels)

    p_slkh = s_slk.add_parser("history", help="Read recent messages from a channel ID, #name, DM ID, or permalink")
    _add_slack_common(p_slkh)
    p_slkh.add_argument("channel", help="Channel ID (C.../G.../D...), #channel-name, or Slack permalink")
    p_slkh.add_argument("--limit", type=int, default=25)
    p_slkh.add_argument("--oldest", default="", help="Start Unix timestamp")
    p_slkh.add_argument("--latest", default="", help="End Unix timestamp")
    p_slkh.add_argument("--resolve-users", action="store_true", help="Map Slack user IDs to display names")
    p_slkh.set_defaults(func=cmd_slack_history)

    p_slkth = s_slk.add_parser("thread", help="Read a full message thread by (channel, thread_ts) or a single Slack permalink URL")
    _add_slack_common(p_slkth)
    p_slkth.add_argument("channel", help="Channel ID/#name OR full Slack message permalink URL")
    p_slkth.add_argument("thread_ts", nargs="?", default="", help="Parent message timestamp (optional if permalink passed)")
    p_slkth.add_argument("--limit", type=int, default=100)
    p_slkth.add_argument("--resolve-users", action="store_true")
    p_slkth.set_defaults(func=cmd_slack_thread)

    p_slkq = s_slk.add_parser("search", help="Search workspace messages or files (requires xoxp- user token with search:read)")
    _add_slack_common(p_slkq, with_as=False)
    p_slkq.add_argument("query", help="Slack search query (supports in:#channel, from:@user, has:link, etc.)")
    p_slkq.add_argument("--kind", choices=["messages", "files"], default="messages")
    p_slkq.add_argument("--count", type=int, default=20)
    p_slkq.add_argument("--sort", choices=["timestamp", "score"], default="timestamp")
    p_slkq.set_defaults(func=cmd_slack_search)

    p_slksend = s_slk.add_parser("send", help="Post a message or thread reply to a channel or DM")
    _add_slack_common(p_slksend)
    p_slksend.add_argument("channel", help="Channel ID (C.../G.../D...) or #channel-name")
    p_slksend.add_argument("text", help="Message text (Slack mrkdwn supported)")
    p_slksend.add_argument("--thread-ts", default="", help="Optional parent timestamp to reply inside a thread")
    p_slksend.add_argument("--reply-broadcast", action="store_true", help="Also send thread reply to the channel")
    p_slksend.set_defaults(func=cmd_slack_send)

    p_slkrx = s_slk.add_parser("react", help="Add an emoji reaction to a message")
    _add_slack_common(p_slkrx)
    p_slkrx.add_argument("channel", help="Channel ID or #channel-name")
    p_slkrx.add_argument("timestamp", help="Message ts")
    p_slkrx.add_argument("emoji", help="Emoji name (e.g. white_check_mark or :fire:)")
    p_slkrx.set_defaults(func=cmd_slack_react)

    p_slku = s_slk.add_parser("users", help="List workspace members")
    _add_slack_common(p_slku)
    p_slku.add_argument("--limit", type=int, default=200)
    p_slku.add_argument("--filter", default="")
    p_slku.add_argument("--include-deleted", action="store_true")
    p_slku.set_defaults(func=cmd_slack_users)

    p_slkf = s_slk.add_parser("files", help="List recent files uploaded/shared in Slack")
    _add_slack_common(p_slkf)
    p_slkf.add_argument("--channel", default="", help="Optional channel ID or #channel-name")
    p_slkf.add_argument("--count", type=int, default=20)
    p_slkf.add_argument("--types", default="", help="Optional Slack file types (e.g. videos,images,pdfs,gdocs)")
    p_slkf.set_defaults(func=cmd_slack_files)

    p_slkdl = s_slk.add_parser("download", help="Download a Slack file (ID or https://files.slack.com/... URL) straight into this VM")
    _add_slack_common(p_slkdl)
    p_slkdl.add_argument("file_ref", help="Slack file ID (F...) or url_private_download")
    p_slkdl.add_argument("--out", default="/tmp/creative_studio/slack", help="Output directory")
    p_slkdl.add_argument("--filename", default="", help="Optional filename override")
    p_slkdl.set_defaults(func=cmd_slack_download)

    p_slkup = s_slk.add_parser("upload", help="Upload a file (MP4, PNG, PDF, etc.) to Slack via v2 external upload API")
    _add_slack_common(p_slkup)
    p_slkup.add_argument("file", help="Local file path to upload")
    p_slkup.add_argument("--channel", default="", help="Target channel ID or #channel-name to share into")
    p_slkup.add_argument("--title", default="", help="Display title in Slack")
    p_slkup.add_argument("--comment", default="", help="Optional initial message posted with the file")
    p_slkup.add_argument("--thread-ts", default="", help="Optional parent thread timestamp")
    p_slkup.add_argument("--filename", default="", help="Optional filename override")
    p_slkup.set_defaults(func=cmd_slack_upload)

    p_slkmt = s_slk.add_parser("mcp-tools", help="List tools on Slack official remote MCP (https://mcp.slack.com/mcp; requires user token with MCP enabled)")
    _add_slack_common(p_slkmt, with_as=False)
    p_slkmt.add_argument("--filter", default="")
    p_slkmt.add_argument("--schema", default="")
    p_slkmt.set_defaults(func=cmd_slack_mcp_tools)

    p_slkmc = s_slk.add_parser("mcp-call", help="Invoke a tool on Slack official remote MCP (https://mcp.slack.com/mcp)")
    _add_slack_common(p_slkmc, with_as=False)
    p_slkmc.add_argument("tool_name")
    p_slkmc.add_argument("--args", default="")
    p_slkmc.add_argument("--args-file", default="")
    p_slkmc.add_argument("--timeout", type=float, default=60.0)
    p_slkmc.set_defaults(func=cmd_slack_mcp_call)

    p_slka = s_slk.add_parser("api", help="Call any official Slack Web API method (e.g. pins.list, bookmarks.list)")
    _add_slack_common(p_slka)
    p_slka.add_argument("method_name", help="Slack API method (e.g. auth.test, pins.list)")
    p_slka.add_argument("--body", default="", help="Optional JSON object of arguments")
    p_slka.add_argument("--get", action="store_true", help="Send arguments as URL query parameters via GET")
    p_slka.set_defaults(func=cmd_slack_api)

    # Google Flow Bridge
    p_flow = sub.add_parser("flow", help="Google Flow (flow.google.com) Chrome Bridge commands")
    s_flow = p_flow.add_subparsers(dest="flow_cmd", required=True)

    p_fq = s_flow.add_parser("queue", help="Send a Google Flow generation brief (+ optional reference frames) to Chrome")
    p_fq.add_argument("--prompt", required=True, help="Exact visual/motion prompt to fill into Google Flow")
    p_fq.add_argument("--model", default="Veo 3.1", help="Target Flow model (e.g., Veo 3.1, Omni 1.2, Nano Banana Pro)")
    p_fq.add_argument("--aspect", default="16:9", help="Aspect ratio (16:9, 9:16, 1:1)")
    p_fq.add_argument("--duration", default="8s", help="Target duration")
    p_fq.add_argument("--mode", default="video", choices=["video", "image", "extend", "edit"], help="Generation mode")
    p_fq.add_argument("--project", default="default", help="Project name")
    p_fq.add_argument("--shot", default="", help="Shot ID / beat label")
    p_fq.add_argument("--title", default="", help="Short card title")
    p_fq.add_argument("--notes", default="", help="Extra direction / camera notes shown in Side Panel")
    p_fq.add_argument("--flow-url", default="https://flow.google.com/", help="Specific Flow project URL (optional)")
    p_fq.add_argument("--ref", action="append", default=[], help="Local reference image/frame path to sync to PC (repeatable)")
    p_fq.set_defaults(func=cmd_flow_queue)

    p_fj = s_flow.add_parser("jobs", help="List queued/recent Google Flow jobs")
    p_fj.add_argument("--limit", type=int, default=20)
    p_fj.set_defaults(func=lambda a: (setattr(a, "provider", "flow") or cmd_bridge_jobs(a)))

    # Browser Bridge (shared across Flow, iStock, Motion Array, Artlist, Envato, Storyblocks)
    p_br = sub.add_parser("bridge", help="Chrome Extension + Windows Companion Bridge commands")
    s_br = p_br.add_subparsers(dest="bridge_cmd", required=True)

    p_bs = s_br.add_parser("status", help="Check Windows Companion & Chrome Extension heartbeat")
    p_bs.set_defaults(func=lambda a: (print(json.dumps(_get_bridge_heartbeat(), indent=2)) or 0))

    p_bsj = s_br.add_parser("search-job", help="Send an iStock, Motion Array, Storyblocks, Envato, Artlist, or Freepik search job to Chrome Side Panel")
    p_bsj.add_argument("--provider", required=True, choices=["storyblocks", "envato", "artlist", "motionarray", "istock", "freepik"])
    p_bsj.add_argument("--query", required=True)
    p_bsj.add_argument("--category", default="video")
    p_bsj.add_argument("--project", default="default")
    p_bsj.add_argument("--title", default="")
    p_bsj.add_argument("--notes", default="")
    p_bsj.add_argument("--url", default="")
    p_bsj.set_defaults(func=cmd_bridge_search_job)

    p_bj = s_br.add_parser("jobs", help="List jobs in Creative Bridge queue")
    p_bj.add_argument("--provider", default="all", choices=["all", "flow", "storyblocks", "envato", "artlist", "motionarray", "istock", "freepik"])
    p_bj.add_argument("--limit", type=int, default=25)
    p_bj.set_defaults(func=cmd_bridge_jobs)

    p_bres = s_br.add_parser("results", help="Fetch visible search results scanned from Chrome for a job")
    p_bres.add_argument("job_id")
    p_bres.add_argument("--download-thumbs", action="store_true")
    p_bres.add_argument("--max-thumbs", type=int, default=12)
    p_bres.add_argument("--thumb-dir", default="/tmp/creative_studio/previews")
    p_bres.set_defaults(func=cmd_bridge_results)

    p_bpick = s_br.add_parser("pick", help="Highlight Antigravity's chosen stock URL(s) on the user's open Chrome tab")
    p_bpick.add_argument("job_id")
    p_bpick.add_argument("--url", action="append", required=True)
    p_bpick.add_argument("--note", default="Top pick from Antigravity")
    p_bpick.set_defaults(func=cmd_bridge_pick)

    p_bin = s_br.add_parser("inbox", help="List or download assets auto-captured from Flow / iStock / Motion Array / Artlist / Envato / Storyblocks / Freepik / Frame.io / Framekit / Sume")
    p_bin.add_argument("--provider", default="all", choices=["all", "flow", "storyblocks", "freepik", "frameio", "framekit", "sume", "envato", "artlist", "motionarray", "istock", "other"])
    p_bin.add_argument("--job-id", default="")
    p_bin.add_argument("--name", default="")
    p_bin.add_argument("--download-latest", action="store_true")
    p_bin.add_argument("--download-all", action="store_true")
    p_bin.add_argument("--limit", type=int, default=20)
    p_bin.add_argument("--out", default="/tmp/creative_studio/inbox")
    p_bin.set_defaults(func=cmd_bridge_inbox)

    p_bw = s_br.add_parser("wait", help="Wait for an auto-captured Flow/Stock download for a specific job_id")
    p_bw.add_argument("job_id")
    p_bw.add_argument("--provider", default="all", choices=["all", "flow", "storyblocks", "freepik", "frameio", "framekit", "sume", "envato", "artlist", "motionarray", "istock", "other"])
    p_bw.add_argument("--timeout", type=float, default=300.0)
    p_bw.add_argument("--poll", type=float, default=2.5)
    p_bw.add_argument("--out", default="/tmp/creative_studio/inbox")
    p_bw.set_defaults(func=cmd_bridge_wait)

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
