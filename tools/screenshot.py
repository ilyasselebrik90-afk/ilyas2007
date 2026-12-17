#!/usr/bin/env python3
"""Screenshots and scrolling screen recordings of web pages (Playwright + Chromium), for
"real UI" scenes: a real article, tweet, chart or website shown in the video.

  python tools/screenshot.py shot <url> --out assets/article.png [--device "iPhone 15 Pro"] [--full]
         [--selector "article"] [--highlight "40%"] [--dark] [--width 1080 --height 1920] [--scale 2]
  python tools/screenshot.py scroll <url> --out assets/site.mp4 [--seconds 8] [--device ...]

--highlight wraps every occurrence of the text in a yellow marker before the shot.
Cookie banners are dismissed when a common "accept" button is found; --hide "css,css" hides more.
First run: python -m playwright install chromium  (setup scripts do it).
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

from _common import ffmpeg

ACCEPT = ["Accept all", "Accept", "I agree", "Agree", "Allow all", "OK", "Got it",
          "Tout accepter", "Accepter", "J'accepte", "قبول", "موافق", "أوافق"]

HIGHLIGHT_JS = """(needle) => {
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const hits = [];
  while (walk.nextNode()) { if (walk.currentNode.nodeValue.includes(needle)) hits.push(walk.currentNode); }
  for (const node of hits) {
    const parts = node.nodeValue.split(needle);
    const frag = document.createDocumentFragment();
    parts.forEach((p, i) => {
      frag.appendChild(document.createTextNode(p));
      if (i < parts.length - 1) {
        const m = document.createElement('mark');
        m.textContent = needle;
        m.style.cssText = 'background:#ffe14d;color:#000;padding:0 .15em;border-radius:.15em';
        frag.appendChild(m);
      }
    });
    node.parentNode.replaceChild(frag, node);
  }
  const first = document.querySelector('mark');
  if (first) first.scrollIntoView({block: 'center'});
  return hits.length;
}"""


def browser_context(p, a):
    exe = os.environ.get("CHROMIUM_PATH")
    try:
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    except Exception as e:
        sys.exit(f"Can't start Chromium: {e}\nRun: python -m playwright install chromium")
    if a.device:
        if a.device not in p.devices:
            sys.exit(f"Unknown device. Examples: {', '.join(list(p.devices)[:12])}…")
        opts = dict(p.devices[a.device])
    else:
        opts = {"viewport": {"width": a.width, "height": a.height}, "device_scale_factor": a.scale}
    opts["color_scheme"] = "dark" if a.dark else "light"
    opts["locale"] = a.locale
    return browser, browser.new_context(**opts)


def prepare(page, a):
    page.goto(a.url, wait_until="domcontentloaded", timeout=60000)
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:
        pass
    for label in ACCEPT:
        try:
            btn = page.get_by_role("button", name=label, exact=True)
            if btn.count():
                btn.first.click(timeout=1500)
                break
        except Exception:
            continue
    if a.hide:
        page.add_style_tag(content=f"{a.hide} {{ display: none !important; }}")
    page.wait_for_timeout(int(a.wait * 1000))
    if a.highlight:
        n = page.evaluate(HIGHLIGHT_JS, a.highlight)
        print(f"highlighted {n} match(es) of '{a.highlight}'")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["shot", "scroll"])
    ap.add_argument("url")
    ap.add_argument("--out", required=True)
    ap.add_argument("--device", help='Playwright device name, e.g. "iPhone 15 Pro", "Pixel 7"')
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=800)
    ap.add_argument("--scale", type=float, default=2)
    ap.add_argument("--dark", action="store_true")
    ap.add_argument("--locale", default="ar-MA")
    ap.add_argument("--full", action="store_true", help="whole page, not just the viewport")
    ap.add_argument("--selector", help="screenshot only this element (CSS selector)")
    ap.add_argument("--highlight", help="text to mark in yellow")
    ap.add_argument("--hide", help="CSS selectors to hide (ads, banners), comma-separated")
    ap.add_argument("--wait", type=float, default=1.5, help="extra seconds to wait after load")
    ap.add_argument("--seconds", type=float, default=8, help="scroll: video length")
    ap.add_argument("--max-scroll", type=int, default=6000, help="scroll: max pixels to travel")
    a = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt")
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        if a.mode == "shot":
            browser, ctx = browser_context(p, a)
            page = ctx.new_page()
            prepare(page, a)
            if a.selector:
                page.locator(a.selector).first.screenshot(path=str(out))
            else:
                page.screenshot(path=str(out), full_page=a.full)
            browser.close()
            print(f"saved {out}")
            return

        # Scroll capture = one screenshot per frame, then ffmpeg: smooth, deterministic, no screen recorder needed
        tmp = Path(tempfile.mkdtemp())
        browser, ctx = browser_context(p, a)
        page = ctx.new_page()
        prepare(page, a)
        page.add_style_tag(content="html { scroll-behavior: auto !important; } ::-webkit-scrollbar { display: none; }")
        start = page.evaluate("window.scrollY")
        height = page.evaluate("document.documentElement.scrollHeight - window.innerHeight")
        fps = 30
        steps = max(int(a.seconds * fps), 1)
        dist = max(min(height - start, a.max_scroll), 0)
        for i in range(steps):
            t = i / max(steps - 1, 1)
            ease = t * t * (3 - 2 * t)  # ease in-out
            page.evaluate(f"window.scrollTo(0, {start + dist * ease:.1f})")
            page.screenshot(path=str(tmp / f"f{i:05}.jpg"), type="jpeg", quality=90)
        browser.close()
        ffmpeg("-framerate", str(fps), "-i", str(tmp / "f%05d.jpg"), "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out))
        shutil.rmtree(tmp, ignore_errors=True)
        print(f"saved {out}")


if __name__ == "__main__":
    main()
