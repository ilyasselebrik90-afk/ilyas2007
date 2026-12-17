# video-factory: install everything on a Windows PC in one go. Safe to run again (it updates).
#   irm https://raw.githubusercontent.com/ilyasselebrik90-afk/ilyas2007/main/install.ps1 | iex
# or, from a clone:  powershell -ExecutionPolicy Bypass -File install.ps1 [-Dir D:\video-factory] [-Full]
#   -Dir   where the repo lives (default: $HOME\video-factory)
#   -Full  also install the optional extras (word-level captions, background removal)
param([string]$Dir = "$HOME\video-factory", [switch]$Full)
$ErrorActionPreference = "Stop"
$Repo = "https://github.com/ilyasselebrik90-afk/ilyas2007.git"

function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}
function Has($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function Has-Python {
  # The Microsoft Store "python" alias exists but is not Python: ask it for a version.
  if (-not (Has "python")) { return $false }
  try { $v = & python --version 2>&1; return ($LASTEXITCODE -eq 0 -and "$v" -match "Python 3\.(1[0-9])") } catch { return $false }
}

if (-not (Has "winget")) {
  Write-Host "winget is missing: install 'App Installer' from the Microsoft Store, then run this again."
  exit 1
}

Write-Host "== 1/4 Programs (Git, Python, Node, FFmpeg, Blender) =="
$apps = @(
  @{ id = "Git.Git";                    ok = { Has "git" } },
  @{ id = "Python.Python.3.12";         ok = { Has-Python } },
  @{ id = "OpenJS.NodeJS.LTS";          ok = { Has "node" } },
  @{ id = "Gyan.FFmpeg";                ok = { (Has "ffmpeg") -and (Has "ffprobe") } },
  @{ id = "BlenderFoundation.Blender";  ok = { (Has "blender") -or (Test-Path "$env:ProgramFiles\Blender Foundation") } }
)
foreach ($a in $apps) {
  if (& $a.ok) { Write-Host "  ok  $($a.id)"; continue }
  Write-Host "  ->  installing $($a.id)"
  winget install --id $a.id -e --silent --accept-source-agreements --accept-package-agreements
  Refresh-Path
}
Refresh-Path
if (Has "node") {
  node -e "const [a,b]=process.versions.node.split('.').map(Number); process.exit(a>22||(a===22&&b>=19)?0:1)"
  if ($LASTEXITCODE -ne 0) { Write-Host "  ->  Node is older than 22.19, upgrading"; winget upgrade --id OpenJS.NodeJS.LTS -e --silent --accept-source-agreements --accept-package-agreements; Refresh-Path }
}
foreach ($t in "git", "node", "npx", "ffmpeg") {
  if (-not (Has $t)) { Write-Host "$t is still not found. Close PowerShell, open a NEW window and run this again."; exit 1 }
}
if (-not (Has-Python)) { Write-Host "Python is still not found. Close PowerShell, open a NEW window and run this again."; exit 1 }

Write-Host "== 2/4 Repo -> $Dir =="
if (Test-Path (Join-Path $Dir ".git")) {
  git -C $Dir pull --ff-only
} elseif (Test-Path $Dir) {
  Write-Host "$Dir exists but is not our repo: pick another place with -Dir"; exit 1
} else {
  git clone $Repo $Dir
}

Write-Host "== 3/4 Python tools, Chromium, HyperFrames (setup.ps1) =="
powershell -ExecutionPolicy Bypass -File (Join-Path $Dir "setup.ps1")
if ($LASTEXITCODE -ne 0) { Write-Host "setup.ps1 failed (see above)."; exit 1 }
if ($Full) { & (Join-Path $Dir ".venv\Scripts\python.exe") -m pip install -q -r (Join-Path $Dir "requirements-optional.txt") }

Write-Host "== 4/4 Done =="
Write-Host "Folder: $Dir"
Write-Host "Next:"
Write-Host "  1. Put your keys in $Dir\.env (PEXELS_API_KEY, PIXABAY_API_KEY)."
Write-Host "  2. Voice: open colab/Chatterbox_Server.ipynb in Colab (button in README), copy CHATTERBOX_URL=... into .env."
Write-Host "  3. Open the folder in Claude (Claude Desktop, or 'claude' in a terminal there) and ask for a video."
if (-not $Full) { Write-Host "  Extras (word-level captions, background removal): run again with -Full" }
