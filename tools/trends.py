#!/usr/bin/env python3
"""What people are searching and talking about right now.

  python tools/trends.py google [--geo MA] [--lang ar]                     trending searches now (Google Trends)
  python tools/trends.py interest "ادخار" "استثمار" [--geo MA] [--time "today 3-m"]   compare interest
  python tools/trends.py related "ادخار" [--geo MA]              rising / top related queries
  python tools/trends.py news ["query"] [--lang ar --geo MA]     Google News headlines (RSS)
  python tools/trends.py reddit <subreddit> [--t week]           top posts of a subreddit
For YouTube trends use: python tools/viral_fetch.py search "<topic>" --sort views --date week
Add --out file.json to save. Google Trends is unofficial and rate-limited: wait and retry if it fails.
"""
from __future__ import annotations

import argparse
import sys
import urllib.parse

from _common import write_json

UA = {"User-Agent": "Mozilla/5.0 (video-factory research)"}


def trends_client():
    try:
        from trendspy import Trends
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt")
    return Trends()


def google(a):
    items = trends_client().trending_now(geo=a.geo, language=a.lang)
    rows = []
    for t in items[: a.n]:
        row = {"keyword": getattr(t, "keyword", str(t)), "volume": getattr(t, "volume", None),
               "related": list(getattr(t, "trend_keywords", []) or [])[:6],
               "started": str(getattr(t, "started_timestamp", "") or "")}
        rows.append(row)
        print(f"- {row['keyword']}  (volume {row['volume'] or '?'})  {', '.join(row['related'][1:4])}")
    return rows


def interest(a):
    df = trends_client().interest_over_time(a.terms, timeframe=a.time, geo=a.geo)
    if df is None or not len(df):
        sys.exit("No data for these terms.")
    cols = [c for c in df.columns if c in a.terms]
    print(df[cols].tail(12).to_string())
    print("\nAverage:", {c: round(float(df[c].mean()), 1) for c in cols})
    return {"terms": a.terms, "series": {c: [[str(i), int(v)] for i, v in df[c].items()] for c in cols}}


def related(a):
    res = trends_client().related_queries(a.term, geo=a.geo, timeframe="today 3-m")
    out = {}
    for kind in ("top", "rising"):
        df = res.get(kind) if isinstance(res, dict) else None
        if df is not None and len(df):
            print(f"\n{kind.upper()}:\n{df.head(15).to_string(index=False)}")
            out[kind] = df.head(25).to_dict(orient="records")
    return out


def news(a):
    try:
        import feedparser
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt")
    ceid = f"{a.geo}:{a.lang}"
    if a.query:
        url = (f"https://news.google.com/rss/search?q={urllib.parse.quote(a.query)}"
               f"&hl={a.lang}&gl={a.geo}&ceid={ceid}")
    else:
        url = f"https://news.google.com/rss?hl={a.lang}&gl={a.geo}&ceid={ceid}"
    feed = feedparser.parse(url, agent=UA["User-Agent"])
    rows = [{"title": e.get("title"), "link": e.get("link"), "published": e.get("published"),
             "source": (e.get("source") or {}).get("title")} for e in feed.entries[: a.n]]
    for r in rows:
        print(f"- {r['title']}\n  {r['published']} · {r['link']}")
    if not rows:
        print("No headlines (network blocked or no results).")
    return rows


def reddit(a):
    import requests
    r = requests.get(f"https://www.reddit.com/r/{a.sub}/top.json", params={"t": a.t, "limit": a.n},
                     headers=UA, timeout=30)
    if r.status_code != 200:
        sys.exit(f"Reddit answered {r.status_code}. It sometimes blocks anonymous requests: retry later.")
    rows = []
    for c in r.json()["data"]["children"]:
        d = c["data"]
        rows.append({"title": d["title"], "score": d["score"], "comments": d["num_comments"],
                     "url": "https://www.reddit.com" + d["permalink"]})
        print(f"- [{d['score']:>6}↑ {d['num_comments']:>4}💬] {d['title'][:100]}")
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("google", "interest", "related", "news", "reddit"):
        s = sub.add_parser(name)
        s.add_argument("--out")
        s.add_argument("--n", type=int, default=20)
        if name in ("google", "interest", "related", "news"):
            s.add_argument("--geo", default="MA", help="country code: MA, DZ, SA, EG, FR, US… ('' = world)")
        if name == "interest":
            s.add_argument("terms", nargs="+")
            s.add_argument("--time", default="today 3-m", help="now 7-d, today 1-m, today 3-m, today 12-m, today 5-y")
        if name == "related":
            s.add_argument("term")
        if name in ("google", "news"):
            s.add_argument("--lang", default="ar")
        if name == "news":
            s.add_argument("query", nargs="?")
        if name == "reddit":
            s.add_argument("sub")
            s.add_argument("--t", default="week", choices=["day", "week", "month", "year", "all"])
    a = ap.parse_args()
    try:
        data = globals()[a.cmd](a)
    except SystemExit:
        raise
    except Exception as e:
        sys.exit(f"{a.cmd} failed: {e}\n(Rate limit or blocked network: wait a minute and retry.)")
    if a.out:
        write_json(a.out, data)


if __name__ == "__main__":
    main()
