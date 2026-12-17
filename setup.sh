#!/usr/bin/env bash
# One-time setup on macOS / Linux (Windows: setup.ps1). Safe to run again.
#   bash setup.sh                  install Python deps in .venv, create .env, warm up HyperFrames
#   bash setup.sh --update-skills  also refresh the vendored HyperFrames skills (then commit)
set -euo pipefail
cd "$(dirname "$0")"
HF_VERSION=0.10.46

missing=0
for t in python3 node npx ffmpeg ffprobe git; do
  command -v "$t" >/dev/null || { echo "✗ $t not found"; missing=1; }
done
if [ "$missing" = 1 ]; then
  echo "Install the missing tools first:"
  echo "  macOS:  brew install python node ffmpeg git"
  echo "  Ubuntu: sudo apt install python3-venv ffmpeg git  +  Node 22 from https://nodejs.org"
  exit 1
fi
node -e 'const [a,b]=process.versions.node.split(".").map(Number); if (a<22||(a===22&&b<19)) {console.error("✗ Node "+process.versions.node+" is too old: HyperFrames needs 22.19+"); process.exit(1)}'

[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt
.venv/bin/pip install -q --no-deps catt-tashkeel   # Arabic tashkeel (its own deps pin a GPU runtime we don't need)
[ -f .env ] || cp .env.example .env
echo "Installing Chromium for screenshots/thumbnails (once)..."
.venv/bin/python -m playwright install chromium || echo "⚠ Chromium download failed: screenshots/thumbnails need it, run setup again later"

echo "Warming up HyperFrames $HF_VERSION (downloads it once)..."
npx --yes "hyperframes@$HF_VERSION" --version >/dev/null

if [ "${1:-}" = "--update-skills" ]; then
  npx --yes hyperframes@latest skills update
  for s in hyperframes hyperframes-cli hyperframes-registry media-use; do
    [ -d "$HOME/.claude/skills/$s" ] && rm -rf ".claude/skills/$s" && cp -R "$HOME/.claude/skills/$s" .claude/skills/
  done
  echo "Skills refreshed in .claude/skills: review with git diff, then commit."
fi

command -v blender >/dev/null || [ -d /Applications/Blender.app ] || echo "Optional: install Blender 4.2+ for 3D text (https://www.blender.org/download/)"
echo "✅ Ready. Activate with: source .venv/bin/activate"
echo "   Optional (word-level captions, background removal): .venv/bin/pip install -r requirements-optional.txt"
