#!/usr/bin/env python3
"""Learn from our own (or any) channel's numbers: which videos win, and what they have in common.

  python tools/channel_stats.py https://www.youtube.com/@<channel>/shorts [--n 100] [--out research/stats.json]
  python tools/channel_stats.py https://www.youtube.com/@<channel>/videos --full

Prints every video ranked by views, the channel median, and the outliers (≥ 2× median) vs the
flops (≤ 0.5× median), plus averages of duration and title length per group. With --full it
also gets likes/comments (one request per video, slower). No API key needed (yt-dlp).
"""
from __future__ import annotations

import argparse
import statistics

from _common import write_json
from viral_fetch import listing


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()

    rows = [r for r in listing(a.url, a.n, a.full) if r.get("view_count") is not None]
    if not rows:
        raise SystemExit("No videos with view counts (blocked network, wrong URL, or update yt-dlp).")
    rows.sort(key=lambda r: r["view_count"], reverse=True)
    med = statistics.median(r["view_count"] for r in rows)
    for r in rows:
        r["x_median"] = round(r["view_count"] / med, 2) if med else None

    def summary(group):
        if not group:
            return {}
        durs = [r["duration"] for r in group if r.get("duration")]
        likes = [r["like_count"] / r["view_count"] for r in group if r.get("like_count") and r["view_count"]]
        return {"count": len(group), "avg_views": round(statistics.mean(r["view_count"] for r in group)),
                "avg_duration_s": round(statistics.mean(durs), 1) if durs else None,
                "avg_title_chars": round(statistics.mean(len(r.get("title") or "") for r in group), 1),
                "like_rate": round(statistics.mean(likes), 4) if likes else None}

    winners = [r for r in rows if r["x_median"] and r["x_median"] >= 2]
    flops = [r for r in rows if r["x_median"] is not None and r["x_median"] <= 0.5]
    print(f"{len(rows)} videos · median {med:,.0f} views\n")
    for i, r in enumerate(rows, 1):
        tag = "🔥" if r in winners else ("🧊" if r in flops else "  ")
        print(f"{tag} {i:3}. {r['view_count']:>12,}  x{r['x_median']:<5} {int(r.get('duration') or 0):>4}s  {(r.get('title') or '')[:70]}")
    s = {"median_views": med, "winners": summary(winners), "flops": summary(flops), "all": summary(rows)}
    print(f"\nWinners (≥2× median): {s['winners']}\nFlops (≤0.5× median): {s['flops']}")
    print("\nNext: analyze 2-3 winners and 1-2 flops with tools/analyze_video.py (skill analyze-viral).")
    if a.out:
        write_json(a.out, {"source": a.url, "summary": s, "videos": rows})


if __name__ == "__main__":
    main()
