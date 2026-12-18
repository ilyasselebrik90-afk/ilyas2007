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
     "visual": "what we see (for you, the editor)", "media": ["clip.mp4"], "pause_after": 0.35,
     "emotion": "neutral"}   # joy | anger | calm | sad | neutral (see voiceover → Emotion)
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
- **Short phrases**: ~4–7 words / ~3.5 s each, every one closed by punctuation. One breath, one image.
  Not shorter: 2-word phrases between commas (`الشجرةُ العظيمة،`) are the ones Chatterbox garbles.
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
Chatterbox reads harakat. Every scene gets a `tts_text` (what is spoken) next to the plain
`narration` (what captions show). **Partial tashkeel, written by you (Claude)**: tested on 8
sentences with the deep voice (Dec 2026, Whisper large-v3-turbo as judge), word errors were
**11 % with no tashkeel, 6 % with full tashkeel, 2 % with partial**. Small test, clear trend.

**Put a mark only where it changes the reading:**
- every **shadda** (`تُؤجِّلُ`، `كلُّ`، `إنَّ`، `يستحِقّ`), with its vowel, **including the sun-letter
  shadda after ال** (`الشَّجرة`، `التُّراب`، `الظَّلام`، `الصَّبر`، `النُّور`): it tells the model the ل is silent;
- every **tanween** (`شيءٍ`، `دقيقةٍ`، `غدًا`، `سهلًا`);
- the **vowels that decide the meaning or the verb form**: active/passive (`تُؤجِّلُ` not
  `تُؤجَّلُ`), `عِلم/عَلَم`, `مِلْك/مُلْك`, imperfect prefix (`يُؤلِمُ`، `ليَدرُسوا`);
- **case endings inside a phrase** where they carry grammar (`إنَّ اللهَ يغفرُ الذنوبَ`،
  `ما زالتِ اللحظةُ`، `أكثرُ`), and the helping kasra (`لم يكنِ الطريقُ`);
- **nothing on the last word before a pause** (the narrator stops on it), except tanween fath
  (`غدًا`). No sukun anywhere, no marks on particles everyone reads right (في، من، ما، هل، على…).

Example: `تُؤجِّلُ الصلاة، وتُؤجِّلُ التوبة، وتقول: سأعودُ غدًا.`

**Then check against the model:**
```bash
python tools/tashkeel.py <project> --check   # → tashkeel_check.md: words where you and CATT disagree
```
Decide each disagreement with the grammar. CATT (open source) is a second opinion, **not the
author**: in tests it wrote `تُؤجَّلُ` (is postponed) for `تُؤجِّلُ` (you postpone),
`دقيقةِ تمر` for `دقيقةٍ تَمُرّ`, `مُلْكُكْ` for `مِلْكَكْ`, and the same sentence came out
right in one context and wrong in another. `python tools/tashkeel.py <project>` (no `--check`)
writes a partial draft from the model when you want a starting point; review all of it.

## Pauses and waqf (the user's rule, Dec 2026)
Where the narration should breathe, there is **silence and a sukun**:
- Mark pauses with `...` (→ `ellipsis_pause`, 0.3 s: short, the reading must keep flowing): `وَتُحَاوِلُ مِنْ جَدِيدٍ... لَكِنَّ شَيْئًا لَا يَتَغَيَّرُ.`
- The word before every pause (`...` `،` `.` `؟`) ends on a sukun, as a narrator stops:
  `python tools/tashkeel.py <project> --waqf` does it (جَدِيدٍ → جَدِيدْ، نَتِيجَةٍ → نَتِيجَهْ،
  اسْتَمِرَّ → اسْتَمِرّ: shadda + sukun garbled the word; tanween fath stays: يَوْمًا).
- If the user brings a vocalized script (e.g. from ChatGPT), use it as is, point out grammar
  slips without changing them, then run `--waqf`.

## On-screen text
3–6 words, the key idea, not a copy of the narration (captions already show that).

## Before moving on (always)
Show the user, per scene: the **vocalized text** (`tts_text`), the on-screen text, and the
estimated length. They approve the tashkeel too, before any voice is generated.
