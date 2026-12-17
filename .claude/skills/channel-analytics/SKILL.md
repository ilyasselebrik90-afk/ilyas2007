---
name: channel-analytics
description: Learn from published videos' numbers - rank a channel's videos by views, find outliers and flops vs the channel median, compare durations and titles, then analyze winners vs flops and update the type skills. Use when the user asks "chno nja7 w chno la", "analyse my channel", "which videos worked", or every 10 published videos.
---

# Channel analytics

```bash
python tools/channel_stats.py https://www.youtube.com/@<our-channel>/shorts --n 100 --out research/stats-<date>.json
python tools/channel_stats.py <competitor channel URL> --n 50
```
🔥 = ≥ 2× channel median (winner), 🧊 = ≤ 0.5× median (flop). Compare against our own
median, not against other channels.

## Method
1. Run on our channel (and 1–2 competitors in the niche).
2. Analyze 2–3 winners and 1–2 flops with skill `analyze-viral` (download + `analyze_video.py`).
3. Write `research/learnings-<date>.md`: what winners share that flops don't (topic, hook type,
   first 3 s, length, pacing, thumbnail/title pattern), with numbers.
4. Update the type skills' **Lessons** (and main sections when a pattern holds for 2+ checks).
5. Commit + push.

TikTok/Instagram profiles also work with yt-dlp sometimes (`profile` URLs); YouTube is the most
reliable. Views of very recent videos (< 3 days) are not final: exclude them.
