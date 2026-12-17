#!/usr/bin/env python3
"""Remove the background of images (rembg, MIT, runs on your CPU) → transparent PNG cutouts.

  python tools/remove_bg.py photo.jpg [more.jpg ...] [--out assets/cutouts] [--model birefnet-general]
Models: birefnet-general (best edges, slower), isnet-general-use (good, fast, default),
u2net_human_seg (people), u2net (classic). The model downloads once on first use.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--out", help="folder (default: next to each image, name_cut.png)")
    ap.add_argument("--model", default="isnet-general-use")
    ap.add_argument("--matting", action="store_true", help="softer hair/fur edges (slower)")
    a = ap.parse_args()
    try:
        from PIL import Image
        from rembg import new_session, remove
    except ImportError:
        sys.exit("pip install -r requirements-optional.txt   (rembg + onnxruntime)")
    session = new_session(a.model)
    for p in map(Path, a.images):
        out = (Path(a.out) if a.out else p.parent) / f"{p.stem}_cut.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        remove(Image.open(p), session=session, alpha_matting=a.matting).save(out)
        print(f"saved {out}")


if __name__ == "__main__":
    main()
