#!/usr/bin/env python3
"""Find and download viral videos to study (yt-dlp: YouTube, Shorts, TikTok, Instagram, X, ...).

Subcommands:
  search   python tools/viral_fetch.py search "money tips arabic" --n 20 --sort views --short --date month
  profile  python tools/viral_fetch.py profile https://www.youtube.com/@channel/shorts --n 30
           (also TikTok/Instagram profile URLs; yt-dlp support for those changes often)
  get      python tools/viral_fetch.py get <url> [<url>...] --out research/viral

`search` / `profile` print a table sorted by views and save it with --out file.json.
`get` downloads the video (≤1080p), its metadata (.info.json) and auto subtitles (ar/en/fr)
into <out>/<id>/ ready for tools/analyze_video.py.
Videos are for internal analysis only: never re-upload or reuse other people's footage or audio.
"""
from __future__ import annotations

import argparse
import base64
import json
import sys
import urllib.parse
from pathlib import Path

from _common import write_json

DATES = {"hour": 1, "today": 2, "week": 3, "month": 4, "year": 5}


def yt_search_url(query: str, sort: str, short: bool, date: str | None) -> str:
    """Build a YouTube results URL with the 'sp' filter (protobuf: sort, upload date, type, duration)."""
    sp = b""
    if sort == "views":
        sp += b"\x08\x03"
    elif sort == "date":
        sp += b"\x08\x02"
    filt = b""
    if date:
        filt += bytes([0x08, DATES[date]])
    filt += b"\x10\x01"  # type: video
    if short:
        filt += b"\x18\x01"  # duration: under 4 minutes
    sp += b"\x12" + bytes([len(filt)]) + filt
    return ("https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
            + "&sp=" + urllib.parse.quote(base64.b64encode(sp).decode()))


def ydl(opts: dict):
    try:
        from yt_dlp import YoutubeDL
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt")
    return YoutubeDL({"quiet": True, "no_warnings": True, "ignoreerrors": True, **opts})


def listing(url: str, n: int, full: bool) -> list[dict]:
    opts = {"skip_download": True, "playlistend": n}
    if not full:
        opts["extract_flat"] = "in_playlist"
    with ydl(opts) as y:
        info = y.extract_info(url, download=False)
    entries = [e for e in (info or {}).get("entries") or [] if e]
    rows = []
    for e in entries[:n]:
        url_e = e.get("webpage_url") or e.get("url") or ""
        if url_e and not url_e.startswith("http"):
            url_e = f"https://www.youtube.com/watch?v={url_e}"
        rows.append({k: e.get(k) for k in ("id", "title", "channel", "uploader", "view_count", "like_count",
                                           "comment_count", "duration", "upload_date", "timestamp")} | {"url": url_e})
    return rows


def show(rows: list[dict]) -> None:
    rows.sort(key=lambda r: r.get("view_count") or 0, reverse=True)
    for i, r in enumerate(rows, 1):
        views = f"{r['view_count']:,}" if r.get("view_count") else "?"
        dur = f"{int(r['duration'])}s" if r.get("duration") else "?"
        who = r.get("channel") or r.get("uploader") or ""
        print(f"{i:2}. {views:>13} views  {dur:>6}  {who[:22]:22}  {(r.get('title') or '')[:70]}\n    {r['url']}")
    if not rows:
        print("No results (blocked network, private profile, or yt-dlp needs an update: pip install -U yt-dlp).")


def get(urls: list[str], out: Path, max_height: int) -> None:
    for url in urls:
        opts = {
            "format": f"bv*[height<={max_height}]+ba/b[height<={max_height}]/b",
            "merge_output_format": "mp4",
            "outtmpl": str(out / "%(id)s" / "%(id)s.%(ext)s"),
            "writeinfojson": True,
            "writeautomaticsub": True,
            "writesubtitles": True,
            "subtitleslangs": ["ar", "en", "fr"],
            "subtitlesformat": "vtt",
            "noplaylist": True,
        }
        with ydl(opts) as y:
            info = y.extract_info(url, download=True)
        if not info:
            print(f"!! failed: {url} (try: pip install -U yt-dlp)", file=sys.stderr)
            continue
        print(f"saved {out / info['id']}  ({info.get('view_count') or '?'} views, {info.get('duration') or '?'}s) "
              f"{info.get('title', '')[:60]}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search", help="YouTube search with filters")
    s.add_argument("query")
    s.add_argument("--n", type=int, default=20)
    s.add_argument("--sort", choices=["relevance", "views", "date"], default="views")
    s.add_argument("--short", action="store_true", help="only videos under 4 minutes (Shorts-length)")
    s.add_argument("--date", choices=list(DATES), help="uploaded in the last hour/today/week/month/year")
    s.add_argument("--full", action="store_true", help="exact likes/comments (slower: one request per video)")
    s.add_argument("--out")
    p = sub.add_parser("profile", help="top videos of a channel / profile / playlist URL")
    p.add_argument("url")
    p.add_argument("--n", type=int, default=30)
    p.add_argument("--full", action="store_true")
    p.add_argument("--out")
    g = sub.add_parser("get", help="download videos + metadata + subtitles")
    g.add_argument("urls", nargs="+")
    g.add_argument("--out", default="research/viral")
    g.add_argument("--max-height", type=int, default=1080)
    a = ap.parse_args()

    if a.cmd == "get":
        get(a.urls, Path(a.out), a.max_height)
        return
    url = yt_search_url(a.query, a.sort, a.short, a.date) if a.cmd == "search" else a.url
    rows = listing(url, a.n, a.full)
    show(rows)
    if a.out:
        write_json(a.out, {"source": url, "results": rows})


if __name__ == "__main__":
    main()
