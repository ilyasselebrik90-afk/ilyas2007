#!/usr/bin/env python3
"""AI video clips (Wan 2.1 text-to-video 1.3B, Apache-2.0) on your Colab GPU.

Run colab/Visuals_Server.ipynb with MODE = Video, put VISUALS_URL in .env, then:
  python tools/gen_video.py "<prompt>" --out projects/<p>/assets/s04.mp4 [--format portrait] [--seconds 3] [--seed 7]
Slow on a free T4 (minutes per clip): use for the few shots stock footage can't give you.
One simple motion per clip; no text. Logged in <out folder>/credits.json.
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
from pathlib import Path

from _colab import call, client
from _common import load_env

SIZES = {"portrait": (480, 832), "landscape": (832, 480), "square": (624, 624)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt")
    ap.add_argument("--out", required=True)
    ap.add_argument("--format", choices=SIZES, default="portrait")
    ap.add_argument("--seconds", type=float, default=3.0, help="16 fps; 2-5 s is the sweet spot")
    ap.add_argument("--steps", type=int, default=30, help="fewer = faster, rougher (20-40)")
    ap.add_argument("--negative", default="")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--url")
    a = ap.parse_args()
    load_env()

    w, h = SIZES[a.format]
    frames = int(a.seconds * 16) // 4 * 4 + 1
    seed = a.seed or random.randint(1, 2**31 - 1)
    print(f"Generating {frames} frames at {w}x{h} (this takes minutes on a T4)...")
    res = call(client("VISUALS_URL", a.url, "Visuals_Server.ipynb"), a.prompt, a.negative, w, h, frames, a.steps,
               seed, api_name="/video")
    path = res.get("video") if isinstance(res, dict) else res
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(path, out)
    cp = out.parent / "credits.json"
    data = json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else []
    data = [d for d in data if d.get("file") != out.name] + [{
        "file": out.name, "source": "AI generated", "model": "Wan 2.1 T2V 1.3B (Colab)", "prompt": a.prompt,
        "seed": seed, "license": "Apache-2.0 model; generated content"}]
    cp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"saved {out}")


if __name__ == "__main__":
    main()
