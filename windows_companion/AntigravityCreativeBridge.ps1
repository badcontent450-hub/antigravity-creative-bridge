<#
.SYNOPSIS
    Antigravity Creative Bridge - Windows System Tray Companion (v1.0.0)
.DESCRIPTION
    Bridges the Chrome Extension (Google Flow, Storyblocks, Envato Elements)
    to Antigravity via your local Google Drive for Desktop synced folder
    (Antigravity_Creative_Bridge).
    - Runs a loopback-only HTTP server on 127.0.0.1:48921 (no Admin needed).
    - Requires a local per-install X-Bridge-Token header (never leaves your PC).
    - Auto-copies completed Flow / Storyblocks / Envato downloads + SHA-256 metadata
      into Antigravity_Creative_Bridge\inbox\<provider>\ for instant cloud access.
#>

$ErrorActionPreference = "Continue"

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Web.Extensions

# Enforce single instance per user
$createdNew = $false
$script:SingleMutex = New-Object System.Threading.Mutex($true, "Local\AntigravityCreativeBridge_Mutex_v1", [ref]$createdNew)
if (-not $createdNew) {
    exit 0
}

$appDir = Join-Path $env:LOCALAPPDATA "AntigravityCreativeBridge"
$configPath = Join-Path $appDir "config.json"
$logPath = Join-Path $appDir "bridge.log"
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Write-BridgeLog {
    param([string]$Message)
    try {
        $line = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $Message"
        [System.IO.File]::AppendAllText($logPath, $line + [Environment]::NewLine, $utf8NoBom)
    } catch { }
}

if (-not (Test-Path -LiteralPath $configPath)) {
    [System.Windows.Forms.MessageBox]::Show(
        "Config not found at $configPath. Please run Install.bat first.",
        "Antigravity Creative Bridge",
        [System.Windows.Forms.MessageBoxButtons]::OK,
        [System.Windows.Forms.MessageBoxIcon]::Warning
    ) | Out-Null
    exit 1
}

$config = Get-Content -LiteralPath $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
$bridgeRoot = [string]$config.bridge_root
$bridgeToken = [string]$config.bridge_token
$port = if ($config.port) { [int]$config.port } else { 48921 }

# Ensure required subfolders exist inside bridgeRoot
function Ensure-BridgeFolders {
    param([string]$Root)
    if ([string]::IsNullOrWhiteSpace($Root) -or -not [System.IO.Directory]::Exists($Root)) { return $false }
    foreach ($sub in @(
        "jobs",
        "responses",
        "from_antigravity",
        "status",
        "inbox",
        "inbox\flow",
        "inbox\storyblocks",
        "inbox\envato",
        "inbox\artlist",
        "inbox\motionarray",
        "inbox\istock",
        "inbox\other"
    )) {
        $full = Join-Path $Root $sub
        if (-not [System.IO.Directory]::Exists($full)) {
            [void][System.IO.Directory]::CreateDirectory($full)
        }
    }
    return $true
}

[void](Ensure-BridgeFolders -Root $bridgeRoot)

# Embedded C# multi-threaded loopback HTTP server (zero Admin/http.sys ACL needed)
$csharpCode = @'
using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;

public class CreativeBridgeServer
{
    private TcpListener _listener;
    private volatile bool _running = false;
    private readonly int _port;
    private readonly string _token;
    public string BridgeRoot;
    public volatile bool Paused = false;
    public string LastExtensionPingUtc = "";
    public string ActiveProvider = "none";
    public string ExtensionVersion = "";
    public int TotalCaptured = 0;
    public string LastCapturedFile = "";
    private readonly string _logPath;

    private static readonly Regex SafeIdRe = new Regex("^[A-Za-z0-9_-]{1,80}$", RegexOptions.Compiled);
    private static readonly HashSet<string> ValidProviders = new HashSet<string>(StringComparer.OrdinalIgnoreCase)
        { "flow", "storyblocks", "envato", "artlist", "motionarray", "istock", "other" };

    public CreativeBridgeServer(int port, string token, string bridgeRoot, string logPath)
    {
        _port = port;
        _token = token ?? "";
        BridgeRoot = bridgeRoot ?? "";
        _logPath = logPath;
    }

    private void Log(string msg)
    {
        try
        {
            File.AppendAllText(_logPath, DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + " [HTTP] " + msg + Environment.NewLine, new UTF8Encoding(false));
        }
        catch { }
    }

    public void Start()
    {
        _listener = new TcpListener(IPAddress.Loopback, _port);
        _listener.Start();
        _running = true;
        Log("Listening on http://127.0.0.1:" + _port);
        Task.Run(() => AcceptLoop());
    }

    public void Stop()
    {
        _running = false;
        try { if (_listener != null) _listener.Stop(); } catch { }
    }

    private async Task AcceptLoop()
    {
        while (_running)
        {
            try
            {
                var client = await _listener.AcceptTcpClientAsync();
                Task.Run(() => HandleClient(client));
            }
            catch
            {
                if (!_running) break;
                await Task.Delay(100);
            }
        }
    }

    private static string ComputeSha256(string path)
    {
        using (var sha = SHA256.Create())
        using (var fs = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1024 * 1024))
        {
            byte[] hash = sha.ComputeHash(fs);
            var sb = new StringBuilder(hash.Length * 2);
            foreach (byte b in hash) sb.Append(b.ToString("x2"));
            return sb.ToString();
        }
    }

    private static string SanitizeFileName(string name)
    {
        if (string.IsNullOrWhiteSpace(name)) return "asset.bin";
        foreach (char c in Path.GetInvalidFileNameChars()) name = name.Replace(c, '_');
        return name.Trim();
    }

    private static string WaitAndCopyFile(string srcPath, string dstPath, out long sizeBytes, out string sha256)
    {
        Exception lastErr = null;
        for (int attempt = 0; attempt < 16; attempt++)
        {
            try
            {
                if (!File.Exists(srcPath)) throw new FileNotFoundException("Source file not found: " + srcPath);
                var fi = new FileInfo(srcPath);
                string tmpDst = dstPath + ".agtmp";
                using (var src = new FileStream(srcPath, FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1024 * 1024))
                using (var dst = new FileStream(tmpDst, FileMode.Create, FileAccess.Write, FileShare.None, 1024 * 1024))
                {
                    src.CopyTo(dst);
                }
                if (File.Exists(dstPath)) File.Delete(dstPath);
                File.Move(tmpDst, dstPath);
                sizeBytes = new FileInfo(dstPath).Length;
                sha256 = ComputeSha256(dstPath);
                return null;
            }
            catch (Exception ex)
            {
                lastErr = ex;
                Thread.Sleep(500);
            }
        }
        sizeBytes = 0;
        sha256 = "";
        return lastErr != null ? lastErr.Message : "Unknown copy error";
    }

    private static JavaScriptSerializer NewJson()
    {
        var js = new JavaScriptSerializer();
        js.MaxJsonLength = 32 * 1024 * 1024;
        return js;
    }

    private static void SendResponse(NetworkStream stream, int statusCode, string statusText, string origin, string jsonBody)
    {
        byte[] bodyBytes = string.IsNullOrEmpty(jsonBody) ? new byte[0] : Encoding.UTF8.GetBytes(jsonBody);
        var sb = new StringBuilder();
        sb.Append("HTTP/1.1 ").Append(statusCode).Append(" ").Append(statusText).Append("\r\n");
        sb.Append("Content-Type: application/json; charset=utf-8\r\n");
        sb.Append("Content-Length: ").Append(bodyBytes.Length).Append("\r\n");
        sb.Append("Cache-Control: no-store\r\n");
        if (!string.IsNullOrEmpty(origin) && origin.StartsWith("chrome-extension://", StringComparison.OrdinalIgnoreCase))
        {
            sb.Append("Access-Control-Allow-Origin: ").Append(origin).Append("\r\n");
            sb.Append("Access-Control-Allow-Headers: Content-Type, X-Bridge-Token\r\n");
            sb.Append("Access-Control-Allow-Methods: GET, POST, OPTIONS\r\n");
        }
        sb.Append("Connection: close\r\n\r\n");
        byte[] hdrBytes = Encoding.ASCII.GetBytes(sb.ToString());
        stream.Write(hdrBytes, 0, hdrBytes.Length);
        if (bodyBytes.Length > 0) stream.Write(bodyBytes, 0, bodyBytes.Length);
        stream.Flush();
    }

    private void HandleClient(TcpClient client)
    {
        using (client)
        {
            client.ReceiveTimeout = 15000;
            client.SendTimeout = 15000;
            try
            {
                using (var stream = client.GetStream())
                {
                    // Read HTTP header block
                    var headerBuf = new MemoryStream();
                    byte[] one = new byte[1];
                    int matchState = 0;
                    while (headerBuf.Length < 65536)
                    {
                        int n = stream.Read(one, 0, 1);
                        if (n <= 0) return;
                        byte b = one[0];
                        headerBuf.WriteByte(b);
                        if ((matchState == 0 || matchState == 2) && b == 13) matchState++;
                        else if ((matchState == 1 || matchState == 3) && b == 10) matchState++;
                        else matchState = (b == 13 ? 1 : 0);
                        if (matchState == 4) break;
                    }

                    string headerText = Encoding.ASCII.GetString(headerBuf.ToArray());
                    string[] lines = headerText.Split(new[] { "\r\n" }, StringSplitOptions.None);
                    if (lines.Length == 0) return;

                    string[] reqParts = lines[0].Split(' ');
                    if (reqParts.Length < 2) return;
                    string method = reqParts[0].ToUpperInvariant();
                    string rawPath = reqParts[1];
                    string path = rawPath.Split('?')[0];

                    var headers = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
                    for (int i = 1; i < lines.Length; i++)
                    {
                        int idx = lines[i].IndexOf(':');
                        if (idx > 0)
                        {
                            headers[lines[i].Substring(0, idx).Trim()] = lines[i].Substring(idx + 1).Trim();
                        }
                    }

                    string origin = headers.ContainsKey("Origin") ? headers["Origin"] : "";
                    if (method == "OPTIONS")
                    {
                        SendResponse(stream, 204, "No Content", origin, "");
                        return;
                    }

                    int contentLength = 0;
                    if (headers.ContainsKey("Content-Length")) int.TryParse(headers["Content-Length"], out contentLength);
                    string bodyText = "";
                    if (contentLength > 0 && contentLength < 16 * 1024 * 1024)
                    {
                        byte[] bodyBytes = new byte[contentLength];
                        int readTotal = 0;
                        while (readTotal < contentLength)
                        {
                            int n = stream.Read(bodyBytes, readTotal, contentLength - readTotal);
                            if (n <= 0) break;
                            readTotal += n;
                        }
                        bodyText = Encoding.UTF8.GetString(bodyBytes, 0, readTotal);
                    }

                    var js = NewJson();

                    // Public local health endpoint (no secret leaked)
                    if (method == "GET" && path == "/api/health")
                    {
                        bool driveOk = !string.IsNullOrWhiteSpace(BridgeRoot) && Directory.Exists(BridgeRoot);
                        string provided = headers.ContainsKey("X-Bridge-Token") ? headers["X-Bridge-Token"] : "";
                        bool authOk = string.IsNullOrEmpty(_token) || string.Equals(provided, _token, StringComparison.Ordinal);
                        var res = new Dictionary<string, object>
                        {
                            { "ok", true },
                            { "version", "1.3.0" },
                            { "auth_ok", authOk },
                            { "drive_connected", driveOk },
                            { "drive_path", authOk ? BridgeRoot : "" },
                            { "bridge_folder_name", driveOk ? Path.GetFileName(BridgeRoot.TrimEnd('\\')) : "" },
                            { "paused", Paused },
                            { "total_captured", TotalCaptured }
                        };
                        SendResponse(stream, 200, "OK", origin, js.Serialize(res));
                        return;
                    }

                    // Authenticate all non-health endpoints
                    string reqToken = headers.ContainsKey("X-Bridge-Token") ? headers["X-Bridge-Token"] : "";
                    if (!string.IsNullOrEmpty(_token) && !string.Equals(reqToken, _token, StringComparison.Ordinal))
                    {
                        SendResponse(stream, 401, "Unauthorized", origin, js.Serialize(new Dictionary<string, object> { { "ok", false }, { "error", "Invalid X-Bridge-Token" } }));
                        return;
                    }

                    if (string.IsNullOrWhiteSpace(BridgeRoot) || !Directory.Exists(BridgeRoot))
                    {
                        SendResponse(stream, 503, "Service Unavailable", origin, js.Serialize(new Dictionary<string, object> { { "ok", false }, { "error", "Bridge Drive folder not found: " + BridgeRoot } }));
                        return;
                    }

                    if (method == "POST" && path == "/api/ping-context")
                    {
                        var data = string.IsNullOrWhiteSpace(bodyText) ? new Dictionary<string, object>() : js.Deserialize<Dictionary<string, object>>(bodyText);
                        LastExtensionPingUtc = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ");
                        if (data.ContainsKey("active_provider")) ActiveProvider = Convert.ToString(data["active_provider"]);
                        if (data.ContainsKey("extension_version")) ExtensionVersion = Convert.ToString(data["extension_version"]);
                        SendResponse(stream, 200, "OK", origin, js.Serialize(new Dictionary<string, object> { { "ok", true } }));
                        return;
                    }

                    if (method == "GET" && path == "/api/jobs")
                    {
                        string jobsDir = Path.Combine(BridgeRoot, "jobs");
                        var jobList = new List<object>();
                        if (Directory.Exists(jobsDir))
                        {
                            var files = new DirectoryInfo(jobsDir).GetFiles("*.json");
                            Array.Sort(files, (a, b) => b.LastWriteTimeUtc.CompareTo(a.LastWriteTimeUtc));
                            foreach (var f in files)
                            {
                                try
                                {
                                    string raw = File.ReadAllText(f.FullName, Encoding.UTF8);
                                    var obj = js.Deserialize<Dictionary<string, object>>(raw);
                                    if (obj != null) jobList.Add(obj);
                                }
                                catch { }
                            }
                        }
                        SendResponse(stream, 200, "OK", origin, js.Serialize(new Dictionary<string, object> { { "ok", true }, { "jobs", jobList } }));
                        return;
                    }

                    if (method == "POST" && path == "/api/jobs/complete")
                    {
                        var data = js.Deserialize<Dictionary<string, object>>(bodyText);
                        string jobId = data.ContainsKey("job_id") ? Convert.ToString(data["job_id"]) : "";
                        string newStatus = data.ContainsKey("status") ? Convert.ToString(data["status"]) : "done";
                        if (!SafeIdRe.IsMatch(jobId))
                        {
                            SendResponse(stream, 400, "Bad Request", origin, js.Serialize(new Dictionary<string, object> { { "ok", false }, { "error", "Invalid job_id" } }));
                            return;
                        }
                        string jf = Path.Combine(BridgeRoot, "jobs", jobId + ".json");
                        if (File.Exists(jf))
                        {
                            var job = js.Deserialize<Dictionary<string, object>>(File.ReadAllText(jf, Encoding.UTF8));
                            job["status"] = newStatus;
                            job["updated_utc"] = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ");
                            File.WriteAllText(jf, js.Serialize(job), new UTF8Encoding(false));
                        }
                        SendResponse(stream, 200, "OK", origin, js.Serialize(new Dictionary<string, object> { { "ok", true }, { "job_id", jobId }, { "status", newStatus } }));
                        return;
                    }

                    if (method == "POST" && path == "/api/results")
                    {
                        var data = js.Deserialize<Dictionary<string, object>>(bodyText);
                        string jobId = data.ContainsKey("job_id") ? Convert.ToString(data["job_id"]) : ("scan_" + DateTimeOffset.UtcNow.ToUnixTimeSeconds());
                        jobId = Regex.Replace(jobId, "[^A-Za-z0-9_-]+", "_");
                        data["received_utc"] = DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ");
                        string respDir = Path.Combine(BridgeRoot, "responses");
                        Directory.CreateDirectory(respDir);
                        string outFile = Path.Combine(respDir, jobId + "_results.json");
                        File.WriteAllText(outFile, js.Serialize(data), new UTF8Encoding(false));
                        Log("Saved scan results: " + outFile);
                        SendResponse(stream, 200, "OK", origin, js.Serialize(new Dictionary<string, object> { { "ok", true }, { "file", Path.GetFileName(outFile) } }));
                        return;
                    }

                    if (method == "POST" && path == "/api/open-ref-folder")
                    {
                        var data = js.Deserialize<Dictionary<string, object>>(bodyText);
                        string jobId = data.ContainsKey("job_id") ? Convert.ToString(data["job_id"]) : "";
                        string baseRef = Path.Combine(BridgeRoot, "from_antigravity");
                        string target = (!string.IsNullOrEmpty(jobId) && SafeIdRe.IsMatch(jobId)) ? Path.Combine(baseRef, jobId) : baseRef;
                        if (!Directory.Exists(target)) target = baseRef;
                        if (Directory.Exists(target))
                        {
                            Process.Start(new ProcessStartInfo("explorer.exe", "\"" + target + "\"") { UseShellExecute = true });
                        }
                        SendResponse(stream, 200, "OK", origin, js.Serialize(new Dictionary<string, object> { { "ok", true }, { "folder", target } }));
                        return;
                    }

                    if (method == "POST" && path == "/api/capture")
                    {
                        if (Paused)
                        {
                            SendResponse(stream, 409, "Conflict", origin, js.Serialize(new Dictionary<string, object> { { "ok", false }, { "error", "Bridge sync is paused from Tray menu." } }));
                            return;
                        }
                        var data = js.Deserialize<Dictionary<string, object>>(bodyText);
                        string filePath = data.ContainsKey("file_path") ? Convert.ToString(data["file_path"]) : "";
                        string provider = data.ContainsKey("provider") ? Convert.ToString(data["provider"]).ToLowerInvariant() : "other";
                        if (!ValidProviders.Contains(provider)) provider = "other";

                        if (string.IsNullOrWhiteSpace(filePath) || !File.Exists(filePath))
                        {
                            SendResponse(stream, 404, "Not Found", origin, js.Serialize(new Dictionary<string, object> { { "ok", false }, { "error", "Downloaded file not found on disk: " + filePath } }));
                            return;
                        }

                        string origName = SanitizeFileName(Path.GetFileName(filePath));
                        string ts = DateTime.UtcNow.ToString("yyyyMMdd_HHmmss");
                        string syncedName = ts + "__" + origName;
                        string inboxDir = Path.Combine(BridgeRoot, "inbox", provider);
                        Directory.CreateDirectory(inboxDir);
                        string dstPath = Path.Combine(inboxDir, syncedName);

                        long sizeBytes;
                        string sha256;
                        string copyErr = WaitAndCopyFile(filePath, dstPath, out sizeBytes, out sha256);
                        if (copyErr != null)
                        {
                            SendResponse(stream, 500, "Internal Server Error", origin, js.Serialize(new Dictionary<string, object> { { "ok", false }, { "error", copyErr } }));
                            return;
                        }

                        var meta = new Dictionary<string, object>
                        {
                            { "provider", provider },
                            { "job_id", data.ContainsKey("job_id") ? Convert.ToString(data["job_id"]) : "" },
                            { "original_filename", origName },
                            { "synced_filename", syncedName },
                            { "size_bytes", sizeBytes },
                            { "sha256", sha256 },
                            { "source_url", data.ContainsKey("source_url") ? Convert.ToString(data["source_url"]) : "" },
                            { "page_url", data.ContainsKey("page_url") ? Convert.ToString(data["page_url"]) : "" },
                            { "title", data.ContainsKey("title") ? Convert.ToString(data["title"]) : "" },
                            { "prompt", data.ContainsKey("prompt") ? Convert.ToString(data["prompt"]) : "" },
                            { "mime", data.ContainsKey("mime") ? Convert.ToString(data["mime"]) : "" },
                            { "captured_utc", DateTime.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ") }
                        };
                        File.WriteAllText(dstPath + ".meta.json", js.Serialize(meta), new UTF8Encoding(false));

                        TotalCaptured++;
                        LastCapturedFile = syncedName;
                        Log("Captured (" + provider + "): " + syncedName + " [" + sizeBytes + " bytes]");

                        SendResponse(stream, 200, "OK", origin, js.Serialize(new Dictionary<string, object>
                        {
                            { "ok", true },
                            { "provider", provider },
                            { "synced_filename", syncedName },
                            { "size_bytes", sizeBytes },
                            { "sha256", sha256 }
                        }));
                        return;
                    }

                    SendResponse(stream, 404, "Not Found", origin, js.Serialize(new Dictionary<string, object> { { "ok", false }, { "error", "Unknown route: " + path } }));
                }
            }
            catch (Exception ex)
            {
                Log("Request error: " + ex.Message);
            }
        }
    }
}
'@

Add-Type -TypeDefinition $csharpCode -ReferencedAssemblies @("System.Web.Extensions")

$server = New-Object CreativeBridgeServer($port, $bridgeToken, $bridgeRoot, $logPath)
try {
    $server.Start()
} catch {
    Write-BridgeLog "Failed to start server on port ${port}: $_"
    [System.Windows.Forms.MessageBox]::Show(
        "Could not start local companion on port $port.`n$_",
        "Antigravity Creative Bridge",
        [System.Windows.Forms.MessageBoxButtons]::OK,
        [System.Windows.Forms.MessageBoxIcon]::Error
    ) | Out-Null
    exit 1
}

# Build crisp emerald-mint tray icon dynamically
function New-TrayIcon {
    param([bool]$Paused = $false)
    $bmp = New-Object System.Drawing.Bitmap(32, 32)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.Clear([System.Drawing.Color]::Transparent)

    $bgBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 11, 22, 20))
    $accent = if ($Paused) { [System.Drawing.Color]::FromArgb(255, 245, 185, 66) } else { [System.Drawing.Color]::FromArgb(255, 1, 241, 170) }
    $pen = New-Object System.Drawing.Pen($accent, 2.5)
    $g.FillEllipse($bgBrush, 2, 2, 28, 28)
    $g.DrawEllipse($pen, 2, 2, 28, 28)

    $font = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)
    $txtBrush = New-Object System.Drawing.SolidBrush($accent)
    $sf = New-Object System.Drawing.StringFormat
    $sf.Alignment = [System.Drawing.StringAlignment]::Center
    $sf.LineAlignment = [System.Drawing.StringAlignment]::Center
    $g.DrawString("AG", $font, $txtBrush, (New-Object System.Drawing.RectangleF(0, 0, 32, 32)), $sf)

    $g.Dispose()
    $hIcon = $bmp.GetHicon()
    return [System.Drawing.Icon]::FromHandle($hIcon)
}

$tray = New-Object System.Windows.Forms.NotifyIcon
$tray.Icon = New-TrayIcon -Paused $false
$tray.Text = "Antigravity Creative Bridge (Online)"
$tray.Visible = $true

$menu = New-Object System.Windows.Forms.ContextMenuStrip

$miStatus = $menu.Items.Add("Status: Online (127.0.0.1:$port)")
$miStatus.Enabled = $false
[void]$menu.Items.Add("-")

$miOpenDrive = $menu.Items.Add("Open Antigravity_Creative_Bridge Folder")
$miOpenDrive.Add_Click({
    if (Test-Path -LiteralPath $bridgeRoot) { Start-Process explorer.exe "`"$bridgeRoot`"" }
})

$miOpenExt = $menu.Items.Add("Open Chrome Extension Folder")
$miOpenExt.Add_Click({
    $extDir = Join-Path $appDir "chrome_extension"
    if (Test-Path -LiteralPath $extDir) { Start-Process explorer.exe "`"$extDir`"" }
})

$miOpenInbox = $menu.Items.Add("Open Flow / Stock Inbox")
$miOpenInbox.Add_Click({
    $inDir = Join-Path $bridgeRoot "inbox"
    if (Test-Path -LiteralPath $inDir) { Start-Process explorer.exe "`"$inDir`"" }
})

[void]$menu.Items.Add("-")

$miPause = $menu.Items.Add("Pause Auto-Sync")
$miPause.Add_Click({
    $server.Paused = -not $server.Paused
    $miPause.Text = if ($server.Paused) { "Resume Auto-Sync" } else { "Pause Auto-Sync" }
    $miStatus.Text = if ($server.Paused) { "Status: PAUSED" } else { "Status: Online (127.0.0.1:$port)" }
    $tray.Icon = New-TrayIcon -Paused $server.Paused
    $tray.Text = if ($server.Paused) { "Antigravity Creative Bridge (PAUSED)" } else { "Antigravity Creative Bridge (Online)" }
})

$miExit = $menu.Items.Add("Exit Antigravity Creative Bridge")
$miExit.Add_Click({
    $heartbeatTimer.Stop()
    $server.Stop()
    $tray.Visible = $false
    $tray.Dispose()
    [System.Windows.Forms.Application]::Exit()
})

$tray.ContextMenuStrip = $menu

# Write live heartbeat.json into Drive status/ every 30s
function Write-Heartbeat {
    try {
        if (-not [System.IO.Directory]::Exists($bridgeRoot)) { return }
        $statusDir = Join-Path $bridgeRoot "status"
        if (-not [System.IO.Directory]::Exists($statusDir)) { [void][System.IO.Directory]::CreateDirectory($statusDir) }

        $jobsCount = 0
        $jobsDir = Join-Path $bridgeRoot "jobs"
        if ([System.IO.Directory]::Exists($jobsDir)) {
            $jobsCount = ([System.IO.Directory]::GetFiles($jobsDir, "*.json")).Length
        }

        $hb = @{
            status = if ($server.Paused) { "paused" } else { "online" }
            version = "1.3.0"
            timestamp_utc = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
            pc_name = $env:COMPUTERNAME
            user = $env:USERNAME
            port = $port
            bridge_root = $bridgeRoot
            chrome_extension_last_ping_utc = $server.LastExtensionPingUtc
            chrome_extension_version = $server.ExtensionVersion
            active_provider = $server.ActiveProvider
            jobs_count = $jobsCount
            total_captured = $server.TotalCaptured
            last_captured_file = $server.LastCapturedFile
        } | ConvertTo-Json -Depth 4

        $hbPath = Join-Path $statusDir "heartbeat.json"
        $tmpPath = "$hbPath.tmp"
        [System.IO.File]::WriteAllText($tmpPath, $hb, $utf8NoBom)
        if ([System.IO.File]::Exists($hbPath)) { [System.IO.File]::Delete($hbPath) }
        [System.IO.File]::Move($tmpPath, $hbPath)
    } catch {
        Write-BridgeLog "Heartbeat error: $_"
    }
}

Write-Heartbeat

$heartbeatTimer = New-Object System.Windows.Forms.Timer
$heartbeatTimer.Interval = 30000
$heartbeatTimer.Add_Tick({ Write-Heartbeat })
$heartbeatTimer.Start()

$tray.ShowBalloonTip(3500, "Antigravity Creative Bridge", "Running on 127.0.0.1:$port - ready for Flow, iStock, Motion Array, Artlist, Envato & Storyblocks!", [System.Windows.Forms.ToolTipIcon]::Info)

[System.Windows.Forms.Application]::Run()
