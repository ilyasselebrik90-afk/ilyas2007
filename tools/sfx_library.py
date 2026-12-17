#!/usr/bin/env python3
"""Our own sound-effects library (e.g. downloaded from pixabay.com/sound-effects, which has no API).

Folder: library/sfx/<category>/<file>.mp3|wav  (categories: whoosh, pop, click, impact, riser,
transition, typing, ui, ambience, swoosh, ding, glitch… any folder name works)

  python tools/sfx_library.py add ~/Downloads/whoosh-6316.mp3 --category whoosh [--url <pixabay page>]
  python tools/sfx_library.py add ~/Downloads/*.mp3 --category pop
  python tools/sfx_library.py scan                          # re-index after copying files in by hand
  python tools/sfx_library.py search "whoosh" [--max 1.5]   # by name/category, optional max seconds
  python tools/sfx_library.py use whoosh/whoosh-6316.mp3 --project <p>   # copy into the project + credits

The audio files stay on your PC (git-ignored: Pixabay's license doesn't allow sharing the
files as-is in a public repo). library/sfx/index.json IS committed: it remembers every file's
name, category and source page, so the library can be rebuilt after a fresh clone.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

from _common import ROOT, duration, project_dir

LIB = ROOT / "library" / "sfx"
INDEX = LIB / "index.json"
EXT = {".mp3", ".wav", ".ogg", ".m4a", ".flac"}


def load() -> dict:
    return json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.exists() else {}


def save(idx: dict) -> None:
    LIB.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps(dict(sorted(idx.items())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def tokens(s: str) -> set[str]:
    return {t for t in re.split(r"[^a-z0-9\u0600-\u06ff]+", s.lower()) if t and not t.isdigit()}


def scan(idx: dict) -> dict:
    present = set()
    for f in LIB.rglob("*"):
        if f.suffix.lower() in EXT:
            key = f.relative_to(LIB).as_posix()
            present.add(key)
            e = idx.get(key, {})
            e.setdefault("source", "pixabay.com" if "pixabay" in f.name.lower() else "unknown")
            e["category"] = f.parent.relative_to(LIB).as_posix() if f.parent != LIB else "misc"
            e["duration"] = round(duration(f), 2)
            idx[key] = e
    for key, e in idx.items():
        e["missing"] = key not in present
    return idx


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    ad = sub.add_parser("add")
    ad.add_argument("files", nargs="+")
    ad.add_argument("--category", required=True)
    ad.add_argument("--url", help="source page (pixabay.com/sound-effects/...)")
    ad.add_argument("--license", default="Pixabay Content License")
    ad.add_argument("--move", action="store_true", help="move instead of copy")
    sub.add_parser("scan")
    se = sub.add_parser("search")
    se.add_argument("query", nargs="?", default="")
    se.add_argument("--max", type=float, help="max duration in seconds")
    se.add_argument("--n", type=int, default=15)
    us = sub.add_parser("use")
    us.add_argument("keys", nargs="+", help="as printed by search, e.g. whoosh/whoosh-6316.mp3")
    us.add_argument("--project", required=True)
    a = ap.parse_args()
    idx = load()

    if a.cmd == "add":
        dest_dir = LIB / re.sub(r"[^a-z0-9_-]+", "-", a.category.lower())
        dest_dir.mkdir(parents=True, exist_ok=True)
        for src in map(Path, a.files):
            if src.suffix.lower() not in EXT:
                print(f"skip {src} (not audio)")
                continue
            name = re.sub(r"[^A-Za-z0-9._-]+", "-", src.name)
            dest = dest_dir / name
            (shutil.move if a.move else shutil.copy2)(src, dest)
            key = dest.relative_to(LIB).as_posix()
            idx[key] = {"source": "pixabay.com" if a.license.startswith("Pixabay") else "other",
                        "url": a.url, "license": a.license, "category": dest_dir.name,
                        "duration": round(duration(dest), 2), "missing": False}
            print(f"added {key} ({idx[key]['duration']}s)")
        save(idx)
    elif a.cmd == "scan":
        idx = scan(idx)
        save(idx)
        missing = [k for k, e in idx.items() if e.get("missing")]
        print(f"{len(idx) - len(missing)} files indexed" + (f", {len(missing)} listed but missing (re-download: see their url)" if missing else ""))
    elif a.cmd == "search":
        q = tokens(a.query)
        rows = []
        for key, e in idx.items():
            if e.get("missing") or (a.max and e.get("duration", 0) > a.max):
                continue
            score = len(q & (tokens(key) | tokens(e.get("category", "")))) if q else 1
            if score:
                rows.append((score, key, e))
        rows.sort(key=lambda r: (-r[0], r[2].get("duration", 0)))
        for _, key, e in rows[: a.n]:
            print(f"{key:<55} {e.get('duration', '?'):>6}s  {e.get('license', '')}")
        if not rows:
            print("Nothing found. Add sounds: python tools/sfx_library.py add <files> --category <name>"
                  + ("" if idx else "  (library is empty)"))
    elif a.cmd == "use":
        d = project_dir(a.project)
        out = d / "assets" / "audio"
        out.mkdir(parents=True, exist_ok=True)
        cp = out / "credits.json"
        credits = json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else []
        for key in a.keys:
            src = LIB / key
            if not src.exists():
                sys.exit(f"Not in library: {key}")
            shutil.copy2(src, out / src.name)
            e = idx.get(key, {})
            credits = [c for c in credits if c.get("file") != src.name] + [
                {"file": src.name, "source": e.get("source"), "page": e.get("url"), "license": e.get("license")}]
            print(f"→ {(out / src.name).relative_to(ROOT)}  (use src=\"assets/audio/{src.name}\")")
        cp.write_text(json.dumps(credits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
