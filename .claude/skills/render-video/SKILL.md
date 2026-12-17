---
name: render-video
description: Turn a video-factory project (timeline.json + captions + assets) into an MP4 with HyperFrames (HTML/GSAP rendered to video, Apache-2.0) - build the baseline composition, restyle it per the video type, check, snapshot, render. Use for stage 6 of make-video and for any change to how a video looks.
---

# Render (HyperFrames)

Needs Node.js ≥ 22.19 and FFmpeg (see README → Setup). The `/hyperframes`, `/hyperframes-cli`,
`/hyperframes-registry` and `/media-use` skills in this repo are HyperFrames' own docs:
**read `/hyperframes` before editing `index.html`.**

## 1. Baseline
```bash
python tools/build_video.py <project>          # first time, or after a new voice-over (keeps your index.html)
python tools/build_video.py <project> --force  # regenerate index.html from scratch
```
It writes `projects/<p>/video/`: `index.html` (one scene per script scene, headline, captions,
voice-over + music `<audio>`), `timeline.js` (timing data), `assets/` (audio, media, Arabic
fonts Cairo + Tajawal). Times come from `timeline.json`: never hand-type scene times; if the
voice changes, re-run the build (or re-read `timeline.json`) and update the times.

## 2. Style it for the type
Apply the type skill's **Look** section to `index.html`: palette (`:root` variables), fonts,
layout, motion, transitions, B-roll treatment. Use `/hyperframes-registry` blocks
(`npx hyperframes catalog`, `npx hyperframes add <block>`) before hand-building effects.
Arabic: `dir="rtl"`, never animate Arabic letter by letter (breaks the joining), animate per word or line.

## 3. Check → look → render
```bash
cd projects/<p>/video
npx hyperframes check                 # lint, layout, safe zones, contrast, audio
npx hyperframes snapshot --at 1,5,10  # PNGs: look at them before rendering
npx hyperframes render                # → renders/<name>.mp4 (voice + music included)
```
Fix every error; fix warnings unless there's a reason (note it in the type skill).
`npm run dev` opens the live preview/Studio in the browser for the user.

## 4. Deliver
Tell the user the MP4 path and the length. Optional extras:
- `python tools/mux.py <p> --video video/renders/<file>.mp4 --music assets/music.mp3`
  re-mixes audio with ducked music (only if the render has no music already).
- `captions.srt` is ready to upload to YouTube/TikTok as subtitles.
