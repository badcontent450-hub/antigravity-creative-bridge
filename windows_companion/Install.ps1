<#
.SYNOPSIS
    Installs Antigravity Creative Bridge (Windows Companion + Chrome Extension)
    with zero Admin privileges required.
#>

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms

$sourceDir = $PSScriptRoot
$parentDir = Split-Path -Parent $sourceDir
$appDir = Join-Path $env:LOCALAPPDATA "AntigravityCreativeBridge"
$extDst = Join-Path $appDir "chrome_extension"
$configPath = Join-Path $appDir "config.json"
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

Write-Host ""
Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host "   Antigravity Creative Bridge - Windows Installer (v1.3.0)   " -ForegroundColor Cyan
Write-Host "   Flow · iStock · Motion Array · Artlist · Envato · SB       " -ForegroundColor Cyan
Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Stop any running instance first
try {
    $running = Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like "*AntigravityCreativeBridge.ps1*" }
    foreach ($proc in $running) {
        Write-Host "[*] Stopping existing Creative Bridge process (PID $($proc.ProcessId))..." -ForegroundColor Yellow
        Stop-Process -Id $proc.ProcessId -Force -ErrorAction SilentlyContinue
    }
    Start-Sleep -Milliseconds 600
} catch { }

# 2. Copy companion scripts + chrome_extension to %LOCALAPPDATA%\AntigravityCreativeBridge
if (-not (Test-Path -LiteralPath $appDir)) {
    [void][System.IO.Directory]::CreateDirectory($appDir)
}

foreach ($f in @("AntigravityCreativeBridge.ps1", "StartCreativeBridge.vbs", "Uninstall.ps1", "Uninstall.bat", "README.txt")) {
    $src = Join-Path $sourceDir $f
    if (Test-Path -LiteralPath $src) {
        $dst = Join-Path $appDir $f
        Copy-Item -LiteralPath $src -Destination $dst -Force
        Unblock-File -LiteralPath $dst -ErrorAction SilentlyContinue
    }
}

# Locate bundled chrome_extension folder (either sibling or child of installer dir)
$extSrc = $null
foreach ($cand in @(
    (Join-Path $sourceDir "chrome_extension"),
    (Join-Path $parentDir "chrome_extension")
)) {
    if (Test-Path -LiteralPath (Join-Path $cand "manifest.json")) {
        $extSrc = $cand
        break
    }
}

if (-not $extSrc) {
    throw "Could not find bundled chrome_extension folder next to Install.ps1!"
}

if (Test-Path -LiteralPath $extDst) {
    Remove-Item -LiteralPath $extDst -Recurse -Force
}
Copy-Item -LiteralPath $extSrc -Destination $extDst -Recurse -Force
Get-ChildItem -LiteralPath $extDst -Recurse -File | ForEach-Object { Unblock-File -LiteralPath $_.FullName -ErrorAction SilentlyContinue }
Write-Host "[OK] Installed companion + Chrome extension to: $appDir" -ForegroundColor Green

# 3. Auto-detect Google Drive Antigravity_Creative_Bridge folder
function Find-CreativeBridgeDriveFolder {
    # Check if run right from inside ...\Antigravity_Creative_Bridge\Plugin_Package
    $grandParent = Split-Path -Parent $parentDir
    foreach ($c in @($parentDir, $grandParent)) {
        if ($c -and ([System.IO.Path]::GetFileName($c) -ieq "Antigravity_Creative_Bridge") -and [System.IO.Directory]::Exists($c)) {
            return $c.TrimEnd('\')
        }
    }

    foreach ($drive in [System.IO.DriveInfo]::GetDrives()) {
        if (-not $drive.IsReady) { continue }
        $root = $drive.RootDirectory.FullName
        foreach ($cand in @(
            (Join-Path $root "My Drive\Antigravity_Creative_Bridge"),
            (Join-Path $root "Antigravity_Creative_Bridge")
        )) {
            if ([System.IO.Directory]::Exists($cand)) { return $cand.TrimEnd('\') }
        }
        if ($root -ine "C:\") {
            try {
                foreach ($sub in [System.IO.Directory]::GetDirectories($root)) {
                    $cand = Join-Path $sub "Antigravity_Creative_Bridge"
                    if ([System.IO.Directory]::Exists($cand)) { return $cand.TrimEnd('\') }
                }
            } catch { }
        }
    }

    foreach ($cand in @(
        (Join-Path $env:USERPROFILE "My Drive\Antigravity_Creative_Bridge"),
        (Join-Path $env:USERPROFILE "Google Drive\My Drive\Antigravity_Creative_Bridge"),
        (Join-Path $env:USERPROFILE "Google Drive\Antigravity_Creative_Bridge")
    )) {
        if ([System.IO.Directory]::Exists($cand)) { return $cand.TrimEnd('\') }
    }
    return $null
}

$bridgeRoot = Find-CreativeBridgeDriveFolder

if (-not $bridgeRoot) {
    Write-Host ""
    Write-Host "[!] Could not auto-detect 'Antigravity_Creative_Bridge' on Google Drive for Desktop." -ForegroundColor Yellow
    Write-Host "    Make sure Google Drive for Desktop is installed & signed into your Antigravity Google account." -ForegroundColor Yellow
    Write-Host "    Select your 'Antigravity_Creative_Bridge' folder (or any synced Google Drive folder) in the dialog..." -ForegroundColor Yellow

    $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
    $dlg.Description = "Select your Google Drive 'Antigravity_Creative_Bridge' folder (Cancel to create a local staging folder)"
    $dlg.ShowNewFolderButton = $true
    if ($dlg.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK -and -not [string]::IsNullOrWhiteSpace($dlg.SelectedPath)) {
        $bridgeRoot = $dlg.SelectedPath.TrimEnd('\')
    } else {
        $bridgeRoot = Join-Path $env:USERPROFILE "Antigravity_Creative_Bridge_Local"
        if (-not (Test-Path -LiteralPath $bridgeRoot)) {
            [void][System.IO.Directory]::CreateDirectory($bridgeRoot)
        }
        Write-Host "[!] Using local staging folder: $bridgeRoot" -ForegroundColor Yellow
        Write-Host "    Install Google Drive for Desktop (https://www.google.com/drive/download/) and re-run Install.bat to enable cloud auto-sync." -ForegroundColor Yellow
    }
}

Write-Host "[OK] Bridge Sync Folder: $bridgeRoot" -ForegroundColor Green

# 4. Generate or preserve local cryptographically random 32-byte Bridge Token
$token = $null
if (Test-Path -LiteralPath $configPath) {
    try {
        $oldCfg = Get-Content -LiteralPath $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($oldCfg.bridge_token -and $oldCfg.bridge_token.Length -ge 32) {
            $token = [string]$oldCfg.bridge_token
        }
    } catch { }
}
if (-not $token) {
    $bytes = New-Object byte[] 32
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($bytes)
    $rng.Dispose()
    $token = ([System.BitConverter]::ToString($bytes) -replace "-", "").ToLowerInvariant()
}

# Save config.json (for Companion)
$cfgObj = @{
    version = "1.3.0"
    port = 48921
    bridge_root = $bridgeRoot
    bridge_token = $token
    installed_utc = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
} | ConvertTo-Json -Depth 4
[System.IO.File]::WriteAllText($configPath, $cfgObj, $utf8NoBom)

# Auto-inject local token into local chrome_extension\bridge_config.json (never touches cloud/Drive!)
$extCfgPath = Join-Path $extDst "bridge_config.json"
$extCfgObj = @{
    companion_url = "http://127.0.0.1:48921"
    token = $token
    drive_inbox_urls = @{
        root = "https://drive.google.com/drive/folders/1a2YKkci8zHWS09gUYJ846FuPe7cwpSfN"
        flow = "https://drive.google.com/drive/folders/1Jaxm-fiOsBvwM99H99HbSv4mhDppTJIC"
        storyblocks = "https://drive.google.com/drive/folders/1_Oo9eWzlsNPnMZFe0QxYvqICNncNsjm4"
        envato = "https://drive.google.com/drive/folders/1W6n4IUkg8bAKrdw9BfP5q_WjNbLbrElm"
        artlist = "https://drive.google.com/drive/folders/1abk3gf7n-E9buZ_VyoVooRCzsqnQqD6A"
        motionarray = "https://drive.google.com/drive/folders/1WBD214zzYjtNFhd_8k6BCzmSv2iodf6V"
        istock = "https://drive.google.com/drive/folders/15KUVEjIPdQD__ehTID58tgPxyn97OblK"
    }
} | ConvertTo-Json -Depth 4
[System.IO.File]::WriteAllText($extCfgPath, $extCfgObj, $utf8NoBom)
Write-Host "[OK] Auto-paired local security token between Companion & Chrome Extension." -ForegroundColor Green

# 5. Add Windows Startup shortcut
$startupDir = [Environment]::GetFolderPath("Startup")
$vbsPath = Join-Path $appDir "StartCreativeBridge.vbs"
$shortcutPath = Join-Path $startupDir "AntigravityCreativeBridge.lnk"
try {
    $ws = New-Object -ComObject WScript.Shell
    $sc = $ws.CreateShortcut($shortcutPath)
    $sc.TargetPath = "wscript.exe"
    $sc.Arguments = "`"$vbsPath`""
    $sc.WorkingDirectory = $appDir
    $sc.Description = "Antigravity Creative Bridge (Google Flow, Storyblocks, Envato)"
    $sc.Save()
    Write-Host "[OK] Added Windows Startup auto-launch shortcut." -ForegroundColor Green
} catch {
    Write-Host "[!] Could not create Startup shortcut (non-fatal): $_" -ForegroundColor Yellow
}

# 6. Launch Tray Companion now & verify live health
Start-Process -FilePath "wscript.exe" -ArgumentList "`"$vbsPath`""
Start-Sleep -Seconds 2

try {
    $health = Invoke-RestMethod -Uri "http://127.0.0.1:48921/api/health" -TimeoutSec 5
    if ($health.ok) {
        Write-Host "[OK] Companion is LIVE on http://127.0.0.1:48921 (look for the mint AG icon in your System Tray!)" -ForegroundColor Green
    }
} catch {
    Write-Host "[*] Companion starting in background (check System Tray for the mint AG icon)." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "==============================================================" -ForegroundColor Green
Write-Host "   FINAL STEP (30 SECONDS) - LOAD THE CHROME EXTENSION:       " -ForegroundColor Green
Write-Host "==============================================================" -ForegroundColor Green
Write-Host "  1. Open Chrome and go to:  chrome://extensions" -ForegroundColor White
Write-Host "  2. Toggle 'Developer mode' ON (top-right corner)." -ForegroundColor White
Write-Host "  3. Click 'Load unpacked' and select this folder:" -ForegroundColor White
Write-Host "     $extDst" -ForegroundColor Cyan
Write-Host "  4. Pin 'Antigravity Creative Bridge' and click its icon!" -ForegroundColor White
Write-Host ""
Write-Host "Opening the chrome_extension folder now so it's ready to pick..." -ForegroundColor Gray

try {
    Start-Process explorer.exe "`"$extDst`""
} catch { }

Write-Host ""
Read-Host "Press Enter to close this installer window"
