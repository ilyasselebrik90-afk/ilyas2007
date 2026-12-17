"""Shared helpers: repo paths, .env loading, ffmpeg wrappers."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "projects"


def load_env() -> None:
    """Load KEY=VALUE lines from the repo's .env into os.environ (without overriding)."""
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def project_dir(name: str) -> Path:
    """Accept a project folder name, a path, or a unique prefix/suffix of a name."""
    p = Path(name)
    if p.is_dir():
        return p.resolve()
    if (PROJECTS / name).is_dir():
        return PROJECTS / name
    matches = [d for d in PROJECTS.iterdir() if d.is_dir() and name in d.name] if PROJECTS.exists() else []
    if len(matches) == 1:
        return matches[0]
    sys.exit(f"Project not found (or ambiguous): {name}. Folders: {[d.name for d in matches] or 'none'}")


def read_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def need(tool: str) -> str:
    exe = shutil.which(tool)
    if not exe:
        sys.exit(f"'{tool}' is not installed or not on PATH. See README → Setup.")
    return exe


def ffmpeg(*args: str) -> None:
    cmd = [need("ffmpeg"), "-hide_banner", "-loglevel", "error", "-y", *args]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"ffmpeg failed: {' '.join(cmd)}\n{r.stderr}")


def duration(path: Path) -> float:
    r = subprocess.run(
        [need("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    )
    return float(r.stdout.strip() or 0)
