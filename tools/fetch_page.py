#!/usr/bin/env python3
"""Download web pages and keep only the readable article text (trafilatura).

Examples:
  python tools/fetch_page.py https://example.com/article
  python tools/fetch_page.py URL1 URL2 --out projects/x/research/sources
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def slugify(url: str) -> str:
    s = re.sub(r"^https?://(www\.)?", "", url)
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")[:80] or "page"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--out", help="folder to save one .md file per page (otherwise prints)")
    ap.add_argument("--max-chars", type=int, default=20000, help="truncate each page (default 20000)")
    a = ap.parse_args()

    try:
        import trafilatura
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt")

    for url in a.urls:
        html = trafilatura.fetch_url(url)
        text = trafilatura.extract(html, include_comments=False, include_tables=True, with_metadata=True,
                                   output_format="markdown") if html else None
        if not text:
            print(f"!! Could not extract: {url}", file=sys.stderr)
            continue
        text = text[: a.max_chars]
        doc = f"Source: {url}\n\n{text}\n"
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            path = out / f"{slugify(url)}.md"
            path.write_text(doc, encoding="utf-8")
            print(f"saved {path} ({len(text)} chars)")
        else:
            print(doc + "\n" + "-" * 60)


if __name__ == "__main__":
    main()
