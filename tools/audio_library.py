#!/usr/bin/env python3
"""Music and sound effects with clear licenses.

Sources:
  openverse  CC-licensed music + sounds (Jamendo, Freesound, ccMixter, Wikimedia), no key.
             --license commercial (default) keeps only licenses that allow commercial use.
  freesound  the biggest SFX library (whoosh, pop, click, swoosh, impact…), free API key in .env
             FREESOUND_API_KEY (https://freesound.org/apiv2/apply). Downloads the HQ mp3 preview.

  python tools/audio_library.py search "lofi chill" --kind music [--min 60 --max 240]
  python tools/audio_library.py search "whoosh" --kind sfx --source freesound --max 3
  python tools/audio_library.py get <id-from-search> --out projects/<p>/assets/audio
Everything downloaded is logged in <out>/credits.json: CC-BY needs the attribution line in
the video description.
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


def req(url, **kw):
    import requests
    r = requests.get(url, timeout=60, headers={**UA, **kw.pop("headers", {})}, **kw)
    r.raise_for_status()
    return r


def openverse_search(q, kind, lic, n, dmin, dmax):
    params = {"q": q, "page_size": 20}  # anonymous max
    if lic == "commercial":
        params["license_type"] = "commercial"
    params["category"] = "music" if kind == "music" else "sound_effect"
    rows = []
    for r in req("https://api.openverse.org/v1/audio/", params=params).json().get("results", []):
        d = (r.get("duration") or 0) / 1000
        if (dmin and d < dmin) or (dmax and d > dmax):
            continue
        rows.append({"id": f"ov:{r['id']}", "title": r.get("title"), "author": r.get("creator"),
                     "duration": round(d, 1), "license": f"CC {r.get('license', '').upper()} {r.get('license_version', '')}".strip(),
                     "url": r.get("url"), "page": r.get("foreign_landing_url"), "attribution": r.get("attribution"),
                     "provider": r.get("source")})
    return rows[:n]


def freesound_key():
    k = os.environ.get("FREESOUND_API_KEY")
    if not k:
        sys.exit("Set FREESOUND_API_KEY in .env (free: https://freesound.org/apiv2/apply) or use --source openverse")
    return k


def freesound_search(q, lic, n, dmin, dmax):
    filt = []
    if dmin or dmax:
        filt.append(f"duration:[{dmin or 0} TO {dmax or '*'}]")
    if lic == "commercial":
        filt.append('license:("Creative Commons 0" OR "Attribution")')
    params = {"query": q, "page_size": n, "fields": "id,name,username,duration,license,previews,url",
              "sort": "rating_desc", "token": freesound_key()}
    if filt:
        params["filter"] = " ".join(filt)
    rows = []
    for r in req("https://freesound.org/apiv2/search/text/", params=params).json().get("results", []):
        rows.append({"id": f"fs:{r['id']}", "title": r["name"], "author": r["username"],
                     "duration": round(r["duration"], 1), "license": r["license"],
                     "url": r["previews"]["preview-hq-mp3"], "page": r["url"], "provider": "freesound"})
    return rows


def lookup(item_id):
    src, ident = item_id.split(":", 1)
    if src == "ov":
        r = req(f"https://api.openverse.org/v1/audio/{ident}/").json()
        return {"id": item_id, "title": r.get("title"), "author": r.get("creator"),
                "license": f"CC {r.get('license', '').upper()} {r.get('license_version', '')}".strip(),
                "url": r.get("url"), "page": r.get("foreign_landing_url"), "attribution": r.get("attribution"),
                "duration": round((r.get("duration") or 0) / 1000, 1)}
    r = req(f"https://freesound.org/apiv2/sounds/{ident}/",
            params={"token": freesound_key(), "fields": "id,name,username,duration,license,previews,url"}).json()
    return {"id": item_id, "title": r["name"], "author": r["username"], "license": r["license"],
            "url": r["previews"]["preview-hq-mp3"], "page": r["url"], "duration": round(r["duration"], 1)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--kind", choices=["music", "sfx"], default="music")
    s.add_argument("--source", choices=["openverse", "freesound"], default="openverse")
    s.add_argument("--license", choices=["commercial", "any"], default="commercial")
    s.add_argument("--n", type=int, default=15)
    s.add_argument("--min", type=float, help="min duration (s)")
    s.add_argument("--max", type=float, help="max duration (s)")
    g = sub.add_parser("get")
    g.add_argument("ids", nargs="+")
    g.add_argument("--out", required=True)
    a = ap.parse_args()
    load_env()

    try:
        if a.cmd == "search":
            rows = (openverse_search(a.query, a.kind, a.license, a.n, a.min, a.max) if a.source == "openverse"
                    else freesound_search(a.query, a.license, a.n, a.min, a.max))
            for r in rows:
                print(f"{r['id']:<44} {r['duration']:>6}s  {r['license']:<16} {(r['title'] or '')[:40]} — {r['author']}")
            if not rows:
                print("No results: try other words (English works best) or --license any.")
            return
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        cp = out / "credits.json"
        credits = json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else []
        for item_id in a.ids:
            it = lookup(item_id)
            ext = Path(it["url"].split("?")[0]).suffix or ".mp3"
            name = re.sub(r"[^a-z0-9]+", "-", (it["title"] or "audio").lower()).strip("-")[:40] + f"-{item_id.split(':')[1][:8]}{ext}"
            (out / name).write_bytes(req(it["url"]).content)
            credits = [c for c in credits if c.get("id") != item_id] + [{"file": name, **it}]
            print(f"saved {out / name}  ({it['license']}, by {it['author']})")
        cp.write_text(json.dumps(credits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except SystemExit:
        raise
    except Exception as e:
        sys.exit(f"Request failed: {e}")


if __name__ == "__main__":
    main()
