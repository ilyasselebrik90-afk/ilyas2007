#!/usr/bin/env python3
"""Thumbnails / covers: a background image, an optional cutout, and a big bold title (Arabic-ready).

  python tools/thumbnail.py --title "كيف توفر ٣٠٪ من راتبك" --image bg.jpg --out projects/<p>/thumb.png
         [--highlight "٣٠٪"] [--cutout person_cut.png] [--format youtube|portrait|square]
         [--accent "#ffcc00"] [--dark 0.45] [--side right|left|center] [--badge "جديد"]
Make 2–3 variants (different words highlighted / images) and pick the clearest at small size:
the tool also writes <out>_small.png at 320 px wide to check readability on a phone.
"""
from __future__ import annotations

import argparse
import html
import os
import sys
import tempfile
from pathlib import Path

from _common import ROOT

SIZES = {"youtube": (1280, 720), "portrait": (1080, 1920), "square": (1080, 1080)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--title", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--image", help="background image")
    ap.add_argument("--cutout", help="transparent PNG (tools/remove_bg.py) placed on the side")
    ap.add_argument("--highlight", help="word(s) of the title drawn in the accent colour")
    ap.add_argument("--badge", help="small label in a box, e.g. جديد / NEW / 2026")
    ap.add_argument("--format", choices=SIZES, default="youtube")
    ap.add_argument("--accent", default="#ffcc00")
    ap.add_argument("--dark", type=float, default=0.45, help="darkening over the image (0-0.9)")
    ap.add_argument("--side", choices=["right", "left", "center"], default="right",
                    help="where the title sits (the cutout takes the other side)")
    ap.add_argument("--rtl", action=argparse.BooleanOptionalAction, default=True)
    a = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt")
    w, h = SIZES[a.format]
    fonts = (ROOT / "templates" / "fonts").as_uri()
    title = html.escape(a.title)
    if a.highlight and a.highlight in a.title:
        hl = html.escape(a.highlight)
        title = title.replace(hl, f'<span class="hl">{hl}</span>', 1)
    bg = f"url('{Path(a.image).resolve().as_uri()}')" if a.image else "radial-gradient(circle at 30% 30%, #2b3a55, #0b0f17)"
    cut = (f'<img class="cut" src="{Path(a.cutout).resolve().as_uri()}">' if a.cutout else "")
    text_w = "58%" if a.cutout else "88%"
    align = {"right": "flex-end", "left": "flex-start", "center": "center"}[a.side]
    cut_side = "left" if a.side == "right" else "right"
    size = round(min(w, h) * (0.13 if a.format == "youtube" else 0.11))
    badge = f'<div class="badge">{html.escape(a.badge)}</div>' if a.badge else ""
    page = f"""<!doctype html><html dir="{'rtl' if a.rtl else 'ltr'}"><head><meta charset="utf-8"><style>
@font-face {{ font-family: Tajawal; src: url('{fonts}/Tajawal-ExtraBold.ttf'); font-weight: 800; }}
@font-face {{ font-family: Cairo; src: url('{fonts}/Cairo-Variable.ttf'); font-weight: 200 1000; }}
* {{ margin: 0; box-sizing: border-box; }}
body {{ width: {w}px; height: {h}px; overflow: hidden; background: {bg} center/cover; font-family: Tajawal, Cairo, sans-serif; }}
.shade {{ position: absolute; inset: 0; background: linear-gradient(to {'left' if a.side == 'right' else 'right'}, rgba(0,0,0,{a.dark + 0.25}), rgba(0,0,0,{a.dark * 0.4})); }}
.wrap {{ position: absolute; inset: 5%; display: flex; flex-direction: column; justify-content: center; align-items: {align}; }}
h1 {{ width: {text_w}; color: #fff; font-weight: 800; font-size: {size}px; line-height: 1.15; text-align: {'center' if a.side == 'center' else 'start'};
     text-shadow: 0 6px 0 rgba(0,0,0,.35), 0 10px 40px rgba(0,0,0,.6); -webkit-text-stroke: {max(size // 40, 2)}px rgba(0,0,0,.25); paint-order: stroke fill; }}
.hl {{ color: {a.accent}; }}
.badge {{ display: inline-block; margin-bottom: {size // 4}px; background: {a.accent}; color: #111; font: 800 {size // 3}px Cairo, sans-serif; padding: .1em .5em; border-radius: .2em; }}
.cut {{ position: absolute; bottom: 0; {cut_side}: 2%; height: 96%; filter: drop-shadow(0 0 18px rgba(0,0,0,.6)); }}
</style></head><body><div class="shade"></div>{cut}<div class="wrap">{badge}<h1>{title}</h1></div></body></html>"""

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(page)
    exe = os.environ.get("CHROMIUM_PATH")
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        except Exception as e:
            sys.exit(f"Can't start Chromium: {e}\nRun: python -m playwright install chromium")
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto(Path(f.name).as_uri())
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(out))
        b.close()
    os.unlink(f.name)
    from PIL import Image
    im = Image.open(out)
    small = out.with_name(out.stem + "_small.png")
    im.resize((320, round(320 * h / w))).save(small)
    print(f"saved {out} ({w}x{h}) + {small.name} (phone-size check)")


if __name__ == "__main__":
    main()
