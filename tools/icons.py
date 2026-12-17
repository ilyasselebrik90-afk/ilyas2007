#!/usr/bin/env python3
"""Icons from Iconify (200,000+ open-source icons: Material, Lucide, Tabler, Phosphor, flags, logos…).

  python tools/icons.py search "money" [--n 20] [--prefix lucide]
  python tools/icons.py get lucide:wallet mdi:bank --out projects/<p>/assets/icons [--color "#ffcc00"] [--size 512]
SVGs scale perfectly in HyperFrames (use <img src="assets/icons/x.svg">, or inline the SVG to animate paths).
Most sets are MIT/Apache/CC-BY: the license of each set is printed and logged in credits.json.
Brand logos (simple-icons, logos:) are trademarks: use only to refer to the brand.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

API = "https://api.iconify.design"


def get_json(path, **params):
    import requests
    r = requests.get(API + path, params=params, timeout=30, headers={"User-Agent": "video-factory/1.0"})
    r.raise_for_status()
    return r.json()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--n", type=int, default=30)
    s.add_argument("--prefix", help="limit to one set: lucide, mdi, tabler, ph, fluent-emoji-flat, flag, logos…")
    g = sub.add_parser("get")
    g.add_argument("icons", nargs="+", help="prefix:name, e.g. lucide:wallet")
    g.add_argument("--out", required=True)
    g.add_argument("--color", help="replace currentColor, e.g. '#ffffff'")
    g.add_argument("--size", type=int, help="height in px (width keeps the ratio)")
    a = ap.parse_args()

    try:
        if a.cmd == "search":
            params = {"query": a.query, "limit": max(a.n, 32)}
            if a.prefix:
                params["prefix"] = a.prefix
            res = get_json("/search", **params)
            icons = res.get("icons", [])[: a.n]
            for i in icons:
                print(i)
            if not icons:
                print("No icons. Try English words.")
            return

        import requests
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.mkdir(parents=True, exist_ok=True)
        cp = out / "credits.json"
        credits = json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else []
        for icon in a.icons:
            if ":" not in icon:
                sys.exit(f"Use prefix:name, got {icon}")
            prefix, name = icon.split(":", 1)
            params = {}
            if a.color:
                params["color"] = a.color
            if a.size:
                params["height"] = a.size
            r = requests.get(f"{API}/{prefix}/{name}.svg", params=params, timeout=30)
            if r.status_code != 200 or "<svg" not in r.text:
                print(f"!! not found: {icon}", file=sys.stderr)
                continue
            f = out / f"{prefix}-{name}.svg"
            f.write_text(r.text, encoding="utf-8")
            info = get_json("/collections", prefix=prefix).get(prefix, {})
            lic = (info.get("license") or {})
            credits = [c for c in credits if c.get("file") != f.name] + [{
                "file": f.name, "source": "Iconify", "set": info.get("name", prefix),
                "author": (info.get("author") or {}).get("name"), "license": lic.get("title") or lic.get("spdx")}]
            print(f"saved {f}  ({info.get('name', prefix)}, {lic.get('title', '?')})")
        cp.write_text(json.dumps(credits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except Exception as e:
        sys.exit(f"Iconify request failed: {e}")


if __name__ == "__main__":
    main()
