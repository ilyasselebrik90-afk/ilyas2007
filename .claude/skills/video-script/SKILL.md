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
    {"id": "s01", "narration": "…plain text (captions)…", "tts_text": "…same text with tashkeel (spoken)…",
     "on_screen_text": "…short title…",
     "visual": "what we see (for you, the editor)", "media": ["clip.mp4"], "pause_after": 0.35}
  ]
}
```
- `media` paths are relative to the project's `assets/` folder; first item = scene background.
- `id`s are stable (`s01`, `s02`…): the voice-over cache is per id + text. Inserting a scene?
  Use `s02b` instead of renumbering, so other scenes aren't regenerated.

## Language: الفصحى only
We write **Modern Standard Arabic (العربية الفصحى)**, never Moroccan Darija, in narration,
on-screen text and captions. Simple, clear فصحى a wide audience follows (not classical, not
newsroom-stiff). Talk to the viewer directly (أنت، اسمعني، تخيّل).

## Narration style (learned from a deep Arabic narrator reference, Dec 2026)
What makes a narrator voice feel deep and moving is mostly the *writing and the pauses*:
- **Short phrases**: ~6 words / ~3.5 s each, every one closed by punctuation. One breath, one image.
- **Slow**: the reference runs ~8 characters per second including pauses (Chatterbox alone ~13).
  Plan length with **≈ 9–10 chars/s** for calm/emotional types, 13–14 for fast explainers.
- **Hook = a question to the viewer** (`هل تعلم…؟`, `هل فكّرت يومًا…؟`), then a pause.
- **Contrast lines** build tension: `تضحك مع الناس… ولكن في داخلك شيء مكسور.`
- **A turning point** on its own line, short, with a long pause before it: `اسمعني جيّدًا.`
- Quotes and verses get their own scene, introduced (`قال الله تعالى:`), never rushed.
- **Calm, direct ending**: an action in 2–4 short imperatives (`قم، توضّأ، وصلِّ ركعتين.`).

## Writing narration for Chatterbox
- One idea per scene, **1–3 short phrases, ≤ 200 characters**. Long scenes drift.
- Full punctuation: `،` → short pause, `.` `؟` `!` → long pause. `tts.py` voices each phrase
  separately and puts these pauses in (`voice.comma_pause`, `voice.sentence_pause`).
- Numbers, dates, percentages, currencies **in words** (`ثلاثون بالمئة`, not `30%`).
- No abbreviations, Latin letters, emojis, hashtags or URLs in narration (put those in `on_screen_text`).
- Hook in the first 2 seconds.

## Tashkeel: always, before showing the script
Chatterbox reads harakat, so every scene gets a vocalized `tts_text` (what is spoken) next to
the plain `narration` (what captions show):
```bash
python tools/tashkeel.py <project>      # fills scenes[].tts_text + writes tashkeel.md
```
1. The tool (CATT model) is right most of the time but **makes real mistakes**: in tests it
   wrote `تُؤَجَّلُ` (is postponed) for `تُؤَجِّلُ` (you postpone), `دَقِيقَةِ تَمْرْ` for
   `دَقِيقَةٍ تَمُرّ`, `مُلْكُكْ` for `مِلْكَكْ`, `وَنُتْعِبْ` for `وَنَتْعَبْ`.
2. **Read every word of `tts_text` yourself** and fix it in script.json: verb voice (active /
   passive), subject/object case, i3rab after إنّ / كان / ما زال, shadda, hamza, tanween.
3. Waqf is automatic: the word before a pause ends on a sukun (`مِنْكْ؟`), tanween fath stays (`غَدًا`).
   Keep it: that's how narrators stop.
4. Names, foreign words and numbers-in-words: check them most.

## On-screen text
3–6 words, the key idea, not a copy of the narration (captions already show that).

## Before moving on (always)
Show the user, per scene: the **vocalized text** (`tts_text`), the on-screen text, and the
estimated length. They approve the tashkeel too, before any voice is generated.
