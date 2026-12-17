# One-time setup on Windows (PowerShell). Safe to run again.
#   powershell -ExecutionPolicy Bypass -File setup.ps1
#   powershell -ExecutionPolicy Bypass -File setup.ps1 -UpdateSkills
param([switch]$UpdateSkills)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$HF_VERSION = "0.10.46"

$missing = @()
foreach ($t in "python", "node", "npx", "ffmpeg", "ffprobe", "git") {
  if (-not (Get-Command $t -ErrorAction SilentlyContinue)) { $missing += $t }
}
if ($missing.Count -gt 0) {
  Write-Host "Missing: $($missing -join ', ')"
  Write-Host "Install them with (then open a NEW PowerShell window):"
  Write-Host "  winget install Python.Python.3.12 OpenJS.NodeJS.LTS Gyan.FFmpeg Git.Git"
  Write-Host "  (3D text, optional: winget install BlenderFoundation.Blender)"
  exit 1
}
$nodeOk = node -e "const [a,b]=process.versions.node.split('.').map(Number); process.exit(a>22||(a===22&&b>=19)?0:1)"
if ($LASTEXITCODE -ne 0) { Write-Host "Node $(node -v) is too old: HyperFrames needs 22.19+ (winget upgrade OpenJS.NodeJS.LTS)"; exit 1 }

if (-not (Test-Path .venv)) { python -m venv .venv }
& .venv\Scripts\python.exe -m pip install -q --upgrade pip
& .venv\Scripts\python.exe -m pip install -q -r requirements.txt
& .venv\Scripts\python.exe -m pip install -q --no-deps catt-tashkeel   # Arabic tashkeel (its deps pin a GPU runtime we don't need)
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
Write-Host "Installing Chromium for screenshots/thumbnails (once)..."
& .venv\Scripts\python.exe -m playwright install chromium
if ($LASTEXITCODE -ne 0) { Write-Host "Chromium download failed: screenshots/thumbnails need it, run setup again later" }

Write-Host "Warming up HyperFrames $HF_VERSION (downloads it once)..."
npx --yes "hyperframes@$HF_VERSION" --version | Out-Null

if ($UpdateSkills) {
  npx --yes hyperframes@latest skills update
  foreach ($s in "hyperframes", "hyperframes-cli", "hyperframes-registry", "media-use") {
    $src = Join-Path $HOME ".claude\skills\$s"
    if (Test-Path $src) { Remove-Item -Recurse -Force ".claude\skills\$s" -ErrorAction SilentlyContinue; Copy-Item -Recurse $src ".claude\skills\$s" }
  }
  Write-Host "Skills refreshed in .claude\skills: review with git diff, then commit."
}

if (-not (Get-Command blender -ErrorAction SilentlyContinue) -and -not (Test-Path "$env:ProgramFiles\Blender Foundation")) { Write-Host "Optional: Blender for 3D text (winget install BlenderFoundation.Blender)" }
Write-Host "Ready. Activate with: .venv\Scripts\activate"
Write-Host "Optional (word-level captions, background removal): .venv\Scripts\pip install -r requirements-optional.txt"
