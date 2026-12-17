#!/usr/bin/env python3
"""AI images for scenes, backgrounds and thumbnails.

Backends:
  colab        FLUX.1-schnell on your Colab GPU (colab/Visuals_Server.ipynb, VISUALS_URL in .env). Open model, Apache-2.0.
  pollinations free web API (image.pollinations.ai), no install; optional POLLINATIONS_TOKEN in .env (key from pollinations.ai) removes the 45 s wait.

  python tools/gen_image.py "<prompt>" --out projects/<p>/assets/s03.png [--format portrait] [--n 2] [--seed 7]
  python tools/gen_image.py upscale <image.png> [--scale 4] [--out big.png]       (colab only, Real-ESRGAN)
Prompts in English work best. Never ask for text inside the image: titles are added in HyperFrames.
Each image is logged in <out folder>/credits.json (model, prompt, seed).
"""
from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import sys
import urllib.parse
from pathlib import Path

from _colab import call, client
from _common import load_env

SIZES = {"portrait": (768, 1344), "landscape": (1344, 768), "square": (1024, 1024)}
STYLE = ", high detail, professional photography, cinematic lighting, no text, no watermark"


def log(out: Path, entry: dict) -> None:
    cp = out.parent / "credits.json"
    data = json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else []
    data = [d for d in data if d.get("file") != out.name] + [{"file": out.name, **entry}]
    cp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def pollinations(prompt: str, w: int, h: int, seed: int, out: Path) -> None:
    import requests
    q = f"width={w}&height={h}&seed={seed}&model=flux&nologo=true&private=true"
    headers = {"User-Agent": "video-factory/1.0"}
    token = os.environ.get("POLLINATIONS_TOKEN")
    if token:  # keyed API: no 45 s wait between images
        url = f"https://gen.pollinations.ai/image/{urllib.parse.quote(prompt)}?{q}"
        headers["Authorization"] = f"Bearer {token}"
    else:      # anonymous free tier: about 1 image every 45 s per network
        url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?{q}"
    import re
    import time
    for attempt in range(4):
        r = requests.get(url, headers=headers, timeout=180)
        if r.status_code not in (402, 429):
            break
        m = re.search(r"[Rr]etry after (\d+)", r.text)
        wait = int(m.group(1)) + 2 if m else 45
        print(f"   free-tier limit, waiting {wait}s…")
        time.sleep(wait)
    if r.status_code != 200 or not r.headers.get("content-type", "").startswith("image"):
        sys.exit(f"Pollinations answered {r.status_code}: {r.text[:200]}")
    out.write_bytes(r.content)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "upscale":
        ap = argparse.ArgumentParser(prog="gen_image.py upscale")
        ap.add_argument("cmd")
        ap.add_argument("image")
        ap.add_argument("--scale", type=int, default=4, choices=[2, 3, 4])
        ap.add_argument("--out")
        ap.add_argument("--url")
        a = ap.parse_args()
        load_env()
        from gradio_client import handle_file
        res = call(client("VISUALS_URL", a.url, "Visuals_Server.ipynb"), handle_file(a.image), a.scale,
                   api_name="/upscale")
        out = Path(a.out or Path(a.image).with_name(Path(a.image).stem + f"_x{a.scale}.png"))
        shutil.copy(res, out)
        print(f"saved {out}")
        return

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt")
    ap.add_argument("--out", required=True, help="file path (with --n > 1, _1, _2… are added)")
    ap.add_argument("--backend", choices=["colab", "pollinations"], default=None,
                    help="default: colab if VISUALS_URL is set, else pollinations")
    ap.add_argument("--format", choices=SIZES, default="portrait")
    ap.add_argument("--width", type=int)
    ap.add_argument("--height", type=int)
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--seed", type=int, default=0, help="0 = random")
    ap.add_argument("--raw", action="store_true", help="don't append the default quality/style words")
    ap.add_argument("--url")
    a = ap.parse_args()
    load_env()

    backend = a.backend or ("colab" if (a.url or os.environ.get("VISUALS_URL")) else "pollinations")
    w, h = SIZES[a.format]
    w, h = a.width or w, a.height or h
    prompt = a.prompt if a.raw else a.prompt + STYLE
    base = Path(a.out)
    base.parent.mkdir(parents=True, exist_ok=True)
    c = client("VISUALS_URL", a.url, "Visuals_Server.ipynb") if backend == "colab" else None
    for i in range(a.n):
        seed = (a.seed + i) if a.seed else random.randint(1, 2**31 - 1)
        out = base if a.n == 1 else base.with_name(f"{base.stem}_{i + 1}{base.suffix or '.png'}")
        if backend == "colab":
            shutil.copy(call(c, prompt, w, h, 4, seed, api_name="/image"), out)
            model = "FLUX.1-schnell (Colab)"
        else:
            pollinations(prompt, w, h, seed, out)
            model = "flux via pollinations.ai"
        log(out, {"source": "AI generated", "model": model, "prompt": prompt, "seed": seed,
                  "license": "generated: check the model's terms"})
        print(f"saved {out}  ({w}x{h}, seed {seed})")


if __name__ == "__main__":
    main()
