# WBLH Claude kit installer for Windows (PowerShell).
# Run from the unzipped kit folder:  powershell -ExecutionPolicy Bypass -File install.ps1 -Project "C:\path\to\Video Studio"
param([string]$Project = (Get-Location).Path)
$ErrorActionPreference = "Stop"
$Kit = Split-Path -Parent $MyInvocation.MyCommand.Path
$Skills = Join-Path $HOME ".claude\skills"
New-Item -ItemType Directory -Force -Path $Skills | Out-Null

Write-Host "1/4 Installing skills into $Skills"
Get-ChildItem (Join-Path $Kit "skills") -Directory | ForEach-Object {
  $dest = Join-Path $Skills $_.Name
  if (Test-Path $dest) { $bak = "$dest.bak-$(Get-Date -Format yyyyMMddHHmmss)"; Move-Item $dest $bak; Write-Host "   kept old $($_.Name) as $bak" }
  Copy-Item $_.FullName $dest -Recurse
  Write-Host "   + $($_.Name)"
}

Write-Host "2/4 Memory bank into $Project"
New-Item -ItemType Directory -Force -Path $Project | Out-Null
$claudeMd = Join-Path $Project "CLAUDE.md"
if (Test-Path $claudeMd) { Copy-Item $claudeMd "$claudeMd.bak-$(Get-Date -Format yyyyMMddHHmmss)"; Write-Host "   backed up your existing CLAUDE.md" }
Copy-Item (Join-Path $Kit "project\CLAUDE.md") $claudeMd -Force
Copy-Item (Join-Path $Kit "project\memory") $Project -Recurse -Force

Write-Host "3/4 Checking tools"
$missing = @()
foreach ($t in @("node", "python", "ffmpeg")) { if (-not (Get-Command $t -ErrorAction SilentlyContinue)) { $missing += $t } }
if ($missing.Count) {
  Write-Host "   Missing: $($missing -join ', '). Install with winget, then re-run this script:" -ForegroundColor Yellow
  if ($missing -contains "node")   { Write-Host "     winget install OpenJS.NodeJS.LTS" }
  if ($missing -contains "python") { Write-Host "     winget install Python.Python.3.12" }
  if ($missing -contains "ffmpeg") { Write-Host "     winget install Gyan.FFmpeg" }
  exit 1
}

Write-Host "4/4 Video engine dependencies (a few minutes the first time)"
$studio = Join-Path $Skills "animated-shorts-studio"
Push-Location $studio
npm install --silent
npm install --silent playwright
npx playwright install chromium
python -m pip install -q -r requirements.txt
Pop-Location
Write-Host "Done. Restart Claude (fully quit from the tray icon, then reopen) so it finds the new skills." -ForegroundColor Green
Write-Host "Open '$Project' in Claude Code and try:  make a flat short about <topic>"
