$ErrorActionPreference = "Continue"
Write-Host "Stopping Antigravity Creative Bridge..." -ForegroundColor Yellow

try {
    Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -like "*AntigravityCreativeBridge.ps1*" } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
} catch { }

$shortcut = Join-Path ([Environment]::GetFolderPath("Startup")) "AntigravityCreativeBridge.lnk"
if (Test-Path -LiteralPath $shortcut) { Remove-Item -LiteralPath $shortcut -Force -ErrorAction SilentlyContinue }

$appDir = Join-Path $env:LOCALAPPDATA "AntigravityCreativeBridge"
if (Test-Path -LiteralPath $appDir) {
    Remove-Item -LiteralPath $appDir -Recurse -Force -ErrorAction SilentlyContinue
}

Write-Host "[OK] Antigravity Creative Bridge uninstalled cleanly." -ForegroundColor Green
Write-Host "You can also remove the extension from chrome://extensions." -ForegroundColor Gray
Read-Host "Press Enter to exit"
