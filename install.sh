#!/usr/bin/env bash
# video-factory: install everything on macOS / Linux in one go. Safe to run again (it updates).
#   curl -fsSL https://raw.githubusercontent.com/ilyasselebrik90-afk/ilyas2007/main/install.sh | bash
#   DIR=~/somewhere FULL=1 bash install.sh     (FULL=1 adds word-level captions + background removal)
set -euo pipefail
REPO=https://github.com/ilyasselebrik90-afk/ilyas2007.git
DIR="${DIR:-$HOME/video-factory}"

echo "== 1/4 Programs =="
need=()
for t in git python3 node ffmpeg; do command -v "$t" >/dev/null || need+=("$t"); done
if [ ${#need[@]} -gt 0 ]; then
  if command -v brew >/dev/null; then
    brew install git python node ffmpeg
  elif command -v apt-get >/dev/null; then
    SUDO=""; [ "$(id -u)" = 0 ] || SUDO=sudo
    $SUDO apt-get update -q && $SUDO apt-get install -y -q git python3-venv python3-pip ffmpeg curl
    if ! command -v node >/dev/null; then
      curl -fsSL https://deb.nodesource.com/setup_22.x | $SUDO bash - && $SUDO apt-get install -y -q nodejs
    fi
  else
    echo "Install these first: ${need[*]}"; exit 1
  fi
fi
command -v blender >/dev/null || [ -d /Applications/Blender.app ] || \
  echo "  (optional) Blender for 3D text: brew install --cask blender  /  https://www.blender.org/download/"

echo "== 2/4 Repo -> $DIR =="
if [ -d "$DIR/.git" ]; then git -C "$DIR" pull --ff-only
elif [ -e "$DIR" ]; then echo "$DIR exists but is not our repo: set DIR=..."; exit 1
else git clone "$REPO" "$DIR"; fi

echo "== 3/4 setup.sh =="
bash "$DIR/setup.sh"
[ "${FULL:-0}" = 1 ] && "$DIR/.venv/bin/pip" install -q -r "$DIR/requirements-optional.txt"

echo "== 4/4 Done: $DIR =="
echo "Next: keys in .env, start colab/Chatterbox_Server.ipynb and paste CHATTERBOX_URL, then open the folder in Claude."
