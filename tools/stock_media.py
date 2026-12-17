#!/usr/bin/env python3
"""Find and download free stock media.

Sources:
  pexels    photos + videos, free API key in .env (PEXELS_API_KEY) — https://www.pexels.com/api/
  pixabay   photos, illustrations, vectors + videos, free API key in .env (PIXABAY_API_KEY) — https://pixabay.com/api/docs/
  openverse photos only, no key (Creative Commons; check each license in credits.json)

Examples:
  python tools/stock_media.py "desert sunset" --kind videos --orientation portrait --n 3 --out projects/x/assets
  python tools/stock_media.py "Marrakech market" --source pixabay --kind videos --n 5 --out projects/x/assets
  python tools/stock_media.py "old map" --source pixabay --type illustration --n 5 --out projects/x/assets
  python tools/stock_media.py "Marrakech market" --source openverse --n 5 --out projects/x/assets
Every download is recorded in <out>/credits.json (source, author, license, page URL).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

from _common import load_env

UA = {"User-Agent": "video-factory/1.0"}


def get(url, **kw):
    import requests
    r = requests.get(url, timeout=30, headers={**UA, **kw.pop("headers", {})}, **kw)
    r.raise_for_status()
    return r


def pexels(query, kind, orientation, n):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        sys.exit("Set PEXELS_API_KEY in .env (free at https://www.pexels.com/api/) or use --source openverse")
    h = {"Authorization": key}
    params = {"query": query, "per_page": n}
    if orientation:
        params["orientation"] = orientation
    if kind == "videos":
        data = get("https://api.pexels.com/videos/search", headers=h, params=params).json()
        for v in data.get("videos", []):
            # Pick the largest file up to 1920 on the long side
            files = sorted((f for f in v["video_files"] if f.get("width") and max(f["width"], f["height"]) <= 1920),
                           key=lambda f: f["width"] * f["height"], reverse=True) or v["video_files"]
            f = files[0]
            yield {"id": f"pexels-{v['id']}", "url": f["link"], "ext": "mp4", "author": v["user"]["name"],
                   "page": v["url"], "license": "Pexels License", "width": f.get("width"),
                   "height": f.get("height"), "duration": v.get("duration")}
    else:
        data = get("https://api.pexels.com/v1/search", headers=h, params=params).json()
        for p in data.get("photos", []):
            yield {"id": f"pexels-{p['id']}", "url": p["src"]["large2x"], "ext": "jpg", "author": p["photographer"],
                   "page": p["url"], "license": "Pexels License", "width": p["width"], "height": p["height"],
                   "alt": p.get("alt")}


def pixabay(query, kind, orientation, n, image_type="photo"):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        sys.exit("Set PIXABAY_API_KEY in .env (free at https://pixabay.com/api/docs/) or use another --source")
    params = {"key": key, "q": query[:100], "per_page": max(3, min(n, 200)), "safesearch": "true"}
    if kind == "videos":
        data = get("https://pixabay.com/api/videos/", params=params).json()
        for v in data.get("hits", [])[:n]:
            vids = v.get("videos", {})
            f = next((vids[k] for k in ("large", "medium", "small", "tiny") if vids.get(k, {}).get("url")), None)
            if not f:
                continue
            w, h = f.get("width"), f.get("height")
            if orientation == "portrait" and w and h and w > h:
                continue  # Pixabay videos have no orientation filter
            if orientation == "landscape" and w and h and h > w:
                continue
            yield {"id": f"pixabay-{v['id']}", "url": f["url"], "ext": "mp4", "author": v.get("user"),
                   "page": v.get("pageURL"), "license": "Pixabay Content License", "width": w, "height": h,
                   "duration": v.get("duration"), "tags": v.get("tags")}
    else:
        params["image_type"] = image_type
        if orientation in ("portrait", "landscape"):
            params["orientation"] = {"portrait": "vertical", "landscape": "horizontal"}[orientation]
        data = get("https://pixabay.com/api/", params=params).json()
        for p in data.get("hits", [])[:n]:
            url = p.get("largeImageURL") or p.get("webformatURL")
            ext = url.rsplit(".", 1)[-1].split("?")[0].lower() if url else "jpg"
            yield {"id": f"pixabay-{p['id']}", "url": url, "ext": ext, "author": p.get("user"),
                   "page": p.get("pageURL"), "license": "Pixabay Content License", "width": p.get("imageWidth"),
                   "height": p.get("imageHeight"), "tags": p.get("tags")}


def openverse(query, kind, orientation, n):
    if kind == "videos":
        sys.exit("Openverse has no videos; use --source pexels")
    params = {"q": query, "page_size": n, "license_type": "commercial,modification"}
    if orientation:
        params["aspect_ratio"] = {"portrait": "tall", "landscape": "wide", "square": "square"}[orientation]
    data = get("https://api.openverse.org/v1/images/", params=params).json()
    for r in data.get("results", []):
        ext = (r.get("filetype") or "jpg").lower()
        yield {"id": f"openverse-{r['id'][:8]}", "url": r["url"], "ext": ext, "author": r.get("creator"),
               "page": r.get("foreign_landing_url"), "license": f"{r.get('license', '').upper()} {r.get('license_version', '')}".strip(),
               "attribution": r.get("attribution"), "width": r.get("width"), "height": r.get("height"),
               "alt": r.get("title")}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query")
    ap.add_argument("--kind", choices=["photos", "videos"], default="photos")
    ap.add_argument("--source", choices=["pexels", "pixabay", "openverse"], default="pexels")
    ap.add_argument("--type", default="photo", choices=["photo", "illustration", "vector", "all"],
                    help="pixabay images only")
    ap.add_argument("--orientation", choices=["portrait", "landscape", "square"])
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--out", help="download into this folder (otherwise only lists)")
    a = ap.parse_args()
    load_env()

    if a.source == "pixabay":
        items = list(pixabay(a.query, a.kind, a.orientation, a.n, a.type))
    else:
        items = list((pexels if a.source == "pexels" else openverse)(a.query, a.kind, a.orientation, a.n))
    if not items:
        print("No results.")
        return
    credits_path = Path(a.out) / "credits.json" if a.out else None
    credits = json.loads(credits_path.read_text(encoding="utf-8")) if credits_path and credits_path.exists() else []
    for it in items:
        line = f"{it['id']}  {it.get('width')}x{it.get('height')}  {it['license']}  by {it['author']}  {it['page']}"
        if a.out:
            Path(a.out).mkdir(parents=True, exist_ok=True)
            name = f"{re.sub(r'[^a-z0-9]+', '-', a.query.lower()).strip('-')[:30]}-{it['id']}.{it['ext']}"
            dest = Path(a.out) / name
            if not dest.exists():
                dest.write_bytes(get(it["url"]).content)
            it["file"] = name
            credits = [c for c in credits if c.get("id") != it["id"]] + [it]
            line = f"saved {dest}  ({it['license']}, by {it['author']})"
        print(line)
    if credits_path:
        credits_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
