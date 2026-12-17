---
name: analyze-viral
description: Study viral videos to learn what makes them work - find the top videos of a niche or account, download them, measure cuts/pacing/hook, read frames and transcript, write a breakdown, and turn the lessons into a video-type skill. Use when the user shares a video/account link to imitate, asks "3lach had video dar views", "analyse this reel", "what's working in <niche>", or before creating a new type.
---

# Analyze viral videos

## 1. Find candidates
```bash
python tools/viral_fetch.py search "<topic>" --sort views --short --date month --n 20 --out research/viral/<topic>.json
python tools/viral_fetch.py profile https://www.youtube.com/@<channel>/shorts --n 30
python tools/viral_fetch.py profile https://www.tiktok.com/@<user> --n 30   # TikTok/Instagram: may need pip install -U yt-dlp
```
Pick 3–5 that **outperform their channel** (views far above that channel's usual), not just
the biggest channels. Search in Arabic and in English/French: formats travel across languages.

## 2. Download + measure
```bash
python tools/viral_fetch.py get <url1> <url2> --out research/viral
python tools/analyze_video.py research/viral/<id> [--whisper]
```
`research/` is committed except the videos (git-ignored): keep reports, drop the mp4s.

## 3. Look and read (the real analysis)
For each video: open `hook.jpg` and `contact.jpg` (Read tool) and `transcript.txt`, then fill
`report.md`: hook mechanics, beat-by-beat structure with timestamps, visual style (layout,
fonts, caption style, colours, B-roll vs motion graphics), audio (voice pace, music, SFX),
retention tricks, CTA. Back every claim with a number from `analysis.json` or a frame.

## 4. Synthesize
Write `research/viral/<topic>-patterns.md`: what the top videos share (hook type, length,
cuts/min, words/min, caption style, structure), with ranges, and what differs.

## 5. Turn it into a playbook
Update the matching `type-*` skill (or create one with `new-video-type`): copy the numbers
(target cuts/min, hook ≤ X s, words/min → our `pause_after` and script length), the structure
and the look. Commit + push.

## Rules
Internal study only: never reuse their footage, audio, exact script or branding. Copy
*patterns* (pacing, structure, hook types), not content.
