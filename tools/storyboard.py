#!/usr/bin/env python3
"""Storyboard sheet of a project, to approve the look before a full render.

  python tools/storyboard.py <project> [--at land|mid] [--cols 4]

Takes one HyperFrames snapshot per scene (from video/index.html, timed with timeline.json),
then lays them out with scene number, time, on-screen text and narration (Arabic-safe:
built as HTML and captured with Chromium). Output: <project>/storyboard.png (+ .html).
Run tools/build_video.py first. Much faster than a render: send the PNG to the user for approval.
"""
from __future__ import annotations

import argparse
import html
import os
import re
import subprocess
import sys
from pathlib import Path

from _common import ROOT, project_dir, read_json
from build_video import HF_VERSION


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--at", choices=["land", "mid"], default="land",
                    help="land = 1 s into each scene (after entrances), mid = middle of the scene")
    ap.add_argument("--cols", type=int, default=0, help="default: 4 for portrait, 3 for landscape")
    a = ap.parse_args()

    d = project_dir(a.project)
    v = d / "video"
    if not (v / "index.html").exists():
        sys.exit("No video/index.html: run tools/build_video.py first.")
    tl = read_json(d / "timeline.json")
    scenes = tl["scenes"]
    times = [round(min(s["start"] + 1.0, s["end"] - 0.05) if a.at == "land" else (s["start"] + s["end"]) / 2, 2)
             for s in scenes]
    npx = "npx.cmd" if os.name == "nt" else "npx"
    r = subprocess.run([npx, "--yes", f"hyperframes@{HF_VERSION}", "snapshot", "--at", ",".join(map(str, times))],
                       cwd=v, capture_output=True, text=True)
    shots = {}
    for m in re.finditer(r"(\S*frame-\d+-at-([\d.]+)s\.png)", r.stdout):
        shots[round(float(m.group(2)), 2)] = Path(m.group(1))
    if not shots:
        sys.exit(f"Snapshot failed:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")

    w, h = int(tl.get("width") or 1080), int(tl.get("height") or 1920)
    cols = a.cols or (4 if h > w else 3)
    thumb_w = 300 if h > w else 420
    fonts = (ROOT / "templates" / "fonts").as_uri()
    cards = []
    for i, (s, t) in enumerate(zip(scenes, times), 1):
        img = shots.get(t) or min(shots.items(), key=lambda kv: abs(kv[0] - t))[1]
        cards.append(f"""<div class="card"><img src="{img.resolve().as_uri()}">
<div class="meta"><b>#{i} · {s['id']}</b> <span dir="ltr">{s['start']:.1f}–{s['end']:.1f}s</span></div>
<div class="ost">{html.escape(s.get('on_screen_text') or '')}</div>
<div class="nar">{html.escape(s.get('narration') or '')}</div></div>""")
    title = html.escape(read_json(d / "script.json").get("title") or d.name)
    page = f"""<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>
@font-face {{ font-family: Cairo; src: url('{fonts}/Cairo-Variable.ttf'); font-weight: 200 1000; }}
body {{ margin: 0; padding: 28px; background: #16181d; color: #eee; font-family: Cairo, sans-serif; width: {cols * (thumb_w + 24) + 32}px; }}
h1 {{ font-size: 28px; margin: 0 0 18px; }}
.grid {{ display: grid; grid-template-columns: repeat({cols}, {thumb_w}px); gap: 24px; }}
.card {{ background: #20232a; border-radius: 10px; overflow: hidden; }}
.card img {{ width: 100%; display: block; }}
.meta {{ display: flex; justify-content: space-between; padding: 8px 12px 0; font-size: 15px; color: #ffcc00; }}
.ost {{ padding: 4px 12px; font-weight: 800; font-size: 17px; }}
.nar {{ padding: 0 12px 12px; font-size: 14px; color: #aab; line-height: 1.5; }}
</style></head><body><h1>{title} · {tl['total']:.1f}s · {len(scenes)} scenes</h1><div class="grid">{''.join(cards)}</div></body></html>"""
    out_html = d / "storyboard.html"
    out_html.write_text(page, encoding="utf-8")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit(f"Wrote {out_html} (install playwright for the PNG)")
    exe = os.environ.get("CHROMIUM_PATH")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 800})
        pg.goto(out_html.as_uri())
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(d / "storyboard.png"), full_page=True)
        b.close()
    print(f"→ {(d / 'storyboard.png').relative_to(ROOT)}  ({len(scenes)} scenes)")


if __name__ == "__main__":
    main()
