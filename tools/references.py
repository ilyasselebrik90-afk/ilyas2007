#!/usr/bin/env python3
"""Our motion-design reference library: videos, clips and stills we want to learn from or match.

  python tools/references.py add <url | video file | image files…> --name <slug> --tags "kinetic,3d,arabic" [--notes "…"]
  python tools/references.py list [--tag kinetic]
  python tools/references.py show <slug>

`add` stores everything in references/library/<slug>/: videos are downloaded (yt-dlp) and analyzed
(cuts, pacing, contact sheet, hook frames: tools/analyze_video.py); images are copied. It records
the entry in references/index.json. Downloaded videos stay local (git-ignored); the analysis,
contact sheets and notes are committed, so the library survives a fresh clone.
Look at contact.jpg / hook.jpg, then write what to copy in notes.md (skill motion-references).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from _common import ROOT

LIB = ROOT / "references" / "library"
INDEX = ROOT / "references" / "index.json"
IMG = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
VID = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}


def load():
    return json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.exists() else []


def save(items):
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def tool(name, *args):
    r = subprocess.run([sys.executable, str(Path(__file__).with_name(name)), *map(str, args)], text=True)
    if r.returncode:
        sys.exit(f"{name} failed")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    ad = sub.add_parser("add")
    ad.add_argument("sources", nargs="+")
    ad.add_argument("--name", required=True)
    ad.add_argument("--tags", default="")
    ad.add_argument("--notes", default="")
    ls = sub.add_parser("list")
    ls.add_argument("--tag")
    sh = sub.add_parser("show")
    sh.add_argument("name")
    a = ap.parse_args()
    items = load()

    if a.cmd == "add":
        slug = re.sub(r"[^a-z0-9]+", "-", a.name.lower()).strip("-")
        d = LIB / slug
        d.mkdir(parents=True, exist_ok=True)
        kinds, urls = set(), []
        for src in a.sources:
            p = Path(src)
            if src.startswith("http"):
                urls.append(src)
                tool("viral_fetch.py", "get", src, "--out", d / "_dl")
                for f in (d / "_dl").rglob("*"):
                    if f.is_file():
                        shutil.move(str(f), d / f.name)
                shutil.rmtree(d / "_dl", ignore_errors=True)
                kinds.add("video")
            elif p.suffix.lower() in VID:
                shutil.copy2(p, d / p.name)
                kinds.add("video")
            elif p.suffix.lower() in IMG:
                shutil.copy2(p, d / p.name)
                kinds.add("image")
            else:
                print(f"skip {src}")
        if "video" in kinds:
            tool("analyze_video.py", d)
        notes = d / "notes.md"
        if not notes.exists():
            notes.write_text(f"# {a.name}\n\nTags: {a.tags}\nSource: {', '.join(urls) or 'local files'}\n\n"
                             f"{a.notes}\n\n## What to copy (timings, easing, layout, colours, type)\n\n"
                             f"## HyperFrames / Blender recipe\n", encoding="utf-8")
        metrics = {}
        if (d / "analysis.json").exists():
            m = json.loads((d / "analysis.json").read_text(encoding="utf-8"))
            metrics = {k: m.get(k) for k in ("duration_s", "shots", "avg_shot_s", "cuts_per_min", "title", "views")}
        entry = {"name": slug, "tags": [t.strip() for t in a.tags.split(",") if t.strip()], "kind": sorted(kinds),
                 "sources": urls, "added": str(dt.date.today()), "notes": a.notes, **metrics}
        items = [i for i in items if i["name"] != slug] + [entry]
        save(items)
        print(f"added references/library/{slug}  (look at contact.jpg / hook.jpg, then fill notes.md)")
    elif a.cmd == "list":
        for i in items:
            if a.tag and a.tag not in i.get("tags", []):
                continue
            extra = f"{i.get('duration_s')}s, {i.get('cuts_per_min')} cuts/min" if i.get("duration_s") else ""
            print(f"{i['name']:<32} [{', '.join(i.get('tags', []))}] {extra}  {i.get('notes', '')[:50]}")
        if not items:
            print("Library is empty: python tools/references.py add <url> --name <slug> --tags …")
    else:
        d = LIB / a.name
        if not d.exists():
            sys.exit(f"No reference {a.name}")
        for f in sorted(d.iterdir()):
            print(f.relative_to(ROOT))


if __name__ == "__main__":
    main()
