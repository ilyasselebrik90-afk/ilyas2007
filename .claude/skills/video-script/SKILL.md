---
name: video-script
description: Write or edit the scene-by-scene script (script.json) of a video-factory project - hook, narration written for Chatterbox TTS (Arabic rules), on-screen text, visuals per scene. Use for stage 3 of make-video and whenever the user wants to change what the video says.
---

# Script (script.json)

Read the type skill first: it sets length, structure and tone.

## Format
```json
{
  "title": "…", "type": "short-explainer", "language": "ar", "format": "portrait",
  "width": 1080, "height": 1920,
  "voice": {"language_id": "ar", "reference": "voices/default.wav",
            "exaggeration": 0.5, "cfg_weight": 0.5, "temperature": 0.8, "seed": 42},
  "music": {"file": "assets/music.mp3", "volume": 0.12},
  "lead_in": 0.3,
  "scenes": [
    {"id": "s01", "narration": "…spoken text…", "on_screen_text": "…short title…",
     "visual": "what we see (for you, the editor)", "media": ["clip.mp4"], "pause_after": 0.35}
  ]
}
```
- `media` paths are relative to the project's `assets/` folder; first item = scene background.
- `id`s are stable (`s01`, `s02`…): the voice-over cache is per id + text. Inserting a scene?
  Use `s02b` instead of renumbering, so other scenes aren't regenerated.

## Writing narration for Chatterbox (Arabic)
- One idea per scene, **1–2 short sentences, ≤ 200 characters**. Long scenes drift.
- Full punctuation: `،` `.` `؟` `!` drive the pauses and intonation.
- Numbers, dates, percentages, currencies **in words** (`ثلاثون بالمئة`, not `30%`).
- No abbreviations, Latin letters, emojis, hashtags or URLs in narration (put those in `on_screen_text`).
- Add تشكيل only on words the model could misread (e.g. `عِلم` vs `عَلَم`).
- Modern Standard Arabic is the most reliable. Darija works partially: test one scene
  first and record the result in the type skill.
- Hook in the first 2 seconds: a question, a surprising number, or a bold claim.

## On-screen text
3–6 words, the key idea, not a copy of the narration (captions already show that).

## Before moving on
Show the user a numbered list: narration + on-screen text per scene, and the estimated length
(≈ 13–15 Arabic characters per second of speech).
