#!/usr/bin/env python3
"""Web search without an API key (ddgs metasearch: DuckDuckGo, Bing, Brave, ...).

Examples:
  python tools/search.py "أفضل طرق الادخار" --region xa-ar --max 10
  python tools/search.py "Morocco World Cup 2030 stadiums" --type news --time w
  python tools/search.py "Casablanca skyline" --type images --max 20 --out projects/x/research/images.json
"""
from __future__ import annotations

import argparse
import json
import sys

from _common import write_json


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("query")
    ap.add_argument("--type", choices=["text", "news", "images", "videos"], default="text")
    ap.add_argument("--max", type=int, default=10, help="max results (default 10)")
    ap.add_argument("--region", default="wt-wt", help="e.g. xa-ar (Arabic), fr-fr, us-en, wt-wt (all)")
    ap.add_argument("--time", choices=["d", "w", "m", "y"], help="limit to last day/week/month/year")
    ap.add_argument("--out", help="also save the results as JSON here")
    a = ap.parse_args()

    try:
        from ddgs import DDGS
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt")

    kwargs = dict(region=a.region, safesearch="moderate", max_results=a.max)
    if a.time:
        kwargs["timelimit"] = a.time
    try:
        results = getattr(DDGS(), a.type)(a.query, **kwargs)
    except Exception as e:  # ddgs raises when every backend fails or rate-limits
        sys.exit(f"Search failed: {e}\nWait a minute and retry, or rephrase the query.")

    if a.out:
        write_json(a.out, {"query": a.query, "type": a.type, "results": results})

    for i, r in enumerate(results, 1):
        title = r.get("title", "")
        url = r.get("href") or r.get("url") or r.get("image") or r.get("content", "")
        meta = " · ".join(str(r[k]) for k in ("date", "source", "duration", "publisher") if r.get(k))
        body = (r.get("body") or r.get("description") or "").replace("\n", " ")
        print(f"{i}. {title}\n   {url}" + (f"\n   {meta}" if meta else ""))
        if body:
            print(f"   {body[:300]}")
    if not results:
        print("No results.")


if __name__ == "__main__":
    main()
