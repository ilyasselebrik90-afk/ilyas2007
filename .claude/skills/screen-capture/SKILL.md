---
name: screen-capture
description: Capture real web pages for videos - screenshots of articles, posts, charts and websites (desktop or phone frame, dark mode, highlighted words) and smooth scrolling recordings, for the "real UI" style where the video shows the actual source. Use when a scene should show a headline, tweet, website, statistic page or app, or as proof of a claim.
---

# Screen capture

```bash
python tools/screenshot.py shot <url> --out projects/<p>/assets/headline.png --device "iPhone 15 Pro" --highlight "40%"
python tools/screenshot.py shot <url> --out .../chart.png --selector "figure" --scale 2
python tools/screenshot.py shot <url> --out .../site.png --width 1440 --height 900 --dark
python tools/screenshot.py scroll <url> --out .../site.mp4 --seconds 6 --device "iPhone 15 Pro"
```
- `--highlight` marks the key number/phrase in yellow (the viewer's eye goes there).
- `--selector` crops to one element (article body, tweet, chart) = cleaner than full page.
- Ads/popups: `--hide ".ad, .newsletter-popup"`. Cookie banners are clicked away automatically.
- Logged-in pages (private posts) can't be captured: use public URLs.

## In the video
Put the PNG/MP4 in the scene's `media`. Best motion: start zoomed on the highlighted part,
slow push-in (scale 1 → 1.08), or pan down the page; a soft shadow + rounded corners on a
blurred background for "card" look. Credit the source on screen (small, bottom) and in
`assets/credits.json`.
