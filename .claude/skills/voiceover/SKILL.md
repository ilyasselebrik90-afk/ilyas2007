---
name: voiceover
description: Generate the voice-over of a video-factory project with the default Microsoft voice ar-SA-HamedNeural (edge-tts, no GPU) or Chatterbox TTS on Google Colab (voice cloning), then build the timeline and captions. Use for stages 4-5 of make-video, when the user wants to change the voice, redo a scene's audio, or when the Colab server link is missing or expired.
---

# Voice-over

Two engines, chosen by `script.json → voice.engine` (or `tts.py --engine`):

| engine | what | when |
|---|---|---|
| `microsoft` (**default**) | `ar-SA-HamedNeural`, Microsoft neural voice via `edge-tts` (the free voices crikk.com uses). Internet only, no GPU, seconds per scene | every video, unless the user wants a cloned voice. **The user's pick for documentaries (Dec 2026)** |
| `chatterbox` | Chatterbox Multilingual on Colab's GPU | a cloned voice (`voice.reference`, e.g. the user's own recording) |

## Microsoft (default)
```bash
python tools/tts.py <project>      # needs edge-tts (in requirements.txt) and internet
```
- Settings: `voice.voice_name` (default `ar-SA-HamedNeural`), `voice.rate` (`-8%`: calm documentary
  pace), `voice.pitch` (`+0Hz`). Other Arabic male voices that tested well: `ar-JO-TaimNeural`,
  `ar-MA-JamalNeural`, `ar-AE-HamdanNeural`. List all: `edge-tts --list-voices | grep ^ar-`.
- Each scene is read in one call (Microsoft phrases naturally); `comma_pause`/`sentence_pause` don't
  apply, `pause_after` does. Same text = same audio, so there are no retakes: the Whisper check only
  **reports** unclear words; fix them with tashkeel or wording, then `--only sNN`.
- **Tashkeel for Hamed: partial** (rules in `video-script`). Tested Dec 2026 on «جامع القرويين», 9
  scenes × 3 versions: partial = fewest errors; **full tashkeel is worse** (Hamed swallows the final
  ة: «القديمة» → «القديم», «المدينة» → «المدين», and garbles «فاسَ مِنْ مدينةِ»); no tashkeel
  misreads more than partial («فاس من» → «فسم»).
- Words Hamed says unclearly: «شابَّة» (sounds «شبة») and «لا يُمحى» (sounds «يمر»), «حيًّا»
  (sounds «حينا»). Reword instead: «في مُقتبَلِ العُمُر», «لا يزول», «باقيًا». Add new ones here.
- Whisper quirks that are **not** errors: numbers written as digits (the check ignores them),
  «لم يبقَ» written «يبقى», «ليدرسوا» written «ليدرس», «فاسَ» written «فاسا» (correct: diptote).
- Licence: crikk.com's terms allow commercial use of audio made **on their site** (free plan
  included). `edge-tts` uses Microsoft's Edge read-aloud service, which has no official commercial
  licence: for monetized videos, tell the user they can paste the vocalized script into crikk.com
  (voice "Hamed", Arabic, Saudi Arabia) and drop the MP3 in `audio/` instead. Say this, don't hide it.
- Behind a TLS proxy (cloud sessions) set `SSL_CERT_FILE` to the proxy CA; `tts.py` passes it on.

## Chatterbox (cloned voice)
Chatterbox runs on Colab's GPU, not on the PC. The PC talks to it with `tools/tts.py`.
Set `"engine": "chatterbox"` and `voice.reference` (new projects get it with `new_project.py --voice <file>`).

## 1. Server
Check `.env` for `CHATTERBOX_URL`. If missing, or `tts.py` says it can't reach the server, ask
the user to:
1. open `colab/Chatterbox_Server.ipynb` in Colab (from GitHub: File → Open notebook → GitHub,
   or the "Open in Colab" link in the README), Runtime → T4 GPU;
2. run Step 1 (it restarts), then Step 2;
3. paste the printed `CHATTERBOX_URL=https://….gradio.live` line (you write it into `.env`).

## 2. Generate
```bash
python tools/tts.py <project>                 # only new/changed scenes are generated
python tools/tts.py <project> --only s03,s05  # redo specific scenes (different take)
python tools/tts.py <project> --force         # redo everything
```
Output: `audio/sNN.wav`, `audio/voiceover.wav` (loudness-normalised, with pauses),
`timeline.json` (start/end per scene: the video is timed from it).

## Delivering audio to the user
Always send the script with the audio: a file with the vocalized `tts_text`, scene by scene,
so the user can read along while listening (they asked for this).

## 3. Listen / check
Durations in `timeline.json` should be ≈ characters ÷ 14 s. A scene much longer than that
usually means the model rambled or repeated: regenerate it with `--only` (change `seed`
in `voice` for a different take), or shorten the text.

Seen in the first real test (Dec 2026, Multilingual, default voice): a question ending in `؟`
came back 8.2 s instead of ~3.5 s, the sentence followed by gibberish. `tts.py` now catches
this itself: a take longer than `chars ÷ 13 × 1.6 + 1.6 s` is redone with the next seed (up to
3 takes, keeps the shortest) and prints a ⚠ if all ran long. The 2nd take was clean.
Measured on CPU, no GPU: ~40 s per sentence; on a Colab T4 expect a few seconds.

## Voice settings (`script.json → voice`)
| Setting | Default | Effect |
|---|---|---|
| `language_id` | `ar` | must match the narration language |
| `reference` | empty | empty = Chatterbox's normal voice (**the user's choice, Dec 2026**: clearer, no deep effect). Or a ~10 s clip to clone |
| `exaggeration` | 0.5 | 0.35 calm · 0.5 narrator · 0.7+ dramatic |
| `cfg_weight` | 0.5 | **keep 0.5.** At 0.3 Chatterbox stops mid-phrase for 1–3 s at random (tested). Slow the voice with `tempo` instead |
| `temperature` | 0.8 | lower = more stable, higher = more varied |
| `seed` | 42 | same seed + text = same take; change it to get another take |
| `comma_pause` / `sentence_pause` / `ellipsis_pause` | 0.2 / 0.35 / 0.3 s | silence after `،`, after `.` `؟` `!`, and after `...` inside a scene |
| `tempo` | 1.0 | 0.92 = slower, calmer narrator (pitch unchanged) |
| `pitch_semitones` | 0 | −1.5 = a little deeper (formants kept, stays natural) |

**Preset "deep narrator"** (only if the user asks for a deep voice; they preferred the normal voice): `narrator_deep.wav`,
exaggeration 0.5, cfg 0.5, tempo 0.92, pitch −1.5, pauses 0.35 / 0.7. Tested Dec 2026 against a
deep Arabic narrator reference: pitch 132 → 100 Hz, phrasing in 2–3 s breaths with ~0.6 s
pauses (reference: 84 Hz, ~0.5 s pauses), clearer words than before (whisper confidence −0.29 → −0.26).
Still higher and a bit less warm than a real deep voice: a recorded reference voice
(see `voices/README.md`) is the next big step.

## Emotion
**Per scene: `"emotion": "joy" | "anger" | "calm" | "sad" | "neutral"`** (default neutral). Presets in
`tools/tts.py → EMOTIONS`:

| emotion | Microsoft (Hamed) | Chatterbox |
|---|---|---|
| joy | rate +14%, pitch +25Hz | exaggeration 0.65 |
| anger | rate +5%, pitch +6Hz, volume +35% | exaggeration 0.7 |
| calm | rate −28%, pitch −15Hz, volume −35% | exaggeration 0.35, tempo 0.92 |
| sad | rate −18%, pitch −10Hz, volume −20% | exaggeration 0.4, tempo 0.94 |

- Microsoft's Arabic voices have **no emotion styles**: an emotion is speed + pitch + loudness, plus
  the punctuation you write (`!`, `؟!`, `...`). It reads as livelier / harder / softer, not as real
  shouting or laughing. Say so if the user wants more; a cloned emotional reference on Chatterbox
  is the only way further.
- **Silence** = a long `pause_after` (1.2–1.5 s) on the scene *before* the quiet one.
- The final mix keeps the loud and quiet scenes apart (loudnorm LRA 20).
- Tested Dec 2026 (Hamed): joy pitch 137 → 162–177 Hz, anger +2.5 dB, calm −3.5 dB; Whisper heard
  the joy scenes perfectly; slow calm phrases sometimes get one word misheard («عمَّ الهدوء» →
  «عمل هدوء»), listen before keeping.
- A scene's own `"voice": {...}` still overrides the preset.

### Chatterbox notes
A scene can override any voice setting: `"voice": {"exaggeration": 0.6}` inside the scene.
Tested Dec 2026 (4 scenes, normal voice, exaggeration 0.5 / 0.8 / 1.1, Whisper + pitch analysis):
- Higher exaggeration does **not** add the calm, moving emotion of a good narrator. It raises the
  voice (median pitch 117 → 150 Hz, more excited) and breaks words: wrong words 13 % → 30 % → 38 %,
  `اسمعني جيِّدًا` was unintelligible at 0.8 and 1.1.
- Our pitch already moves more than the ElevenLabs narrator (6 vs 4.4 semitones spread): its
  emotion comes from a controlled, warm delivery, not bigger swings.
- So: keep exaggeration 0.45–0.6. Emotion comes from the **reference voice** (Chatterbox copies the
  delivery of the clip it clones: record 10–15 s of the wanted emotion, with rights) and from the
  writing (short phrases, questions, a turning point, pauses).

## Pronunciation
**Whisper check (default when `requirements-optional.txt` is installed):** each finished scene is
transcribed and redone (3 tries, new seeds) if more than 15 % of its words don't match. It checks
whole scenes on purpose: on 1–2 s phrases alone Whisper is unreliable (it flagged good takes).
**Best quality:** `python tools/tts.py <project> --tries 5 --max-wer 0` (keeps trying until Whisper
hears every word). Second test, normal voice + sun-letter shadda: 8 of 9 scenes word-perfect,
the 9th one consonant off (`بذرة` heard `بثرة`); ~45 min on CPU, a few minutes on a Colab T4.
First full test (script "البذرة", 9 scenes, 58 s): 3 scenes came out garbled before the check,
all clean after it except one word per scene at most. Very short phrases (2 words: `الشجرةُ
العظيمة،`) are where Chatterbox fails most: prefer phrases of 4+ words.

`tts.py` speaks `tts_text` (partial tashkeel, see `video-script`) when a scene has it,
else `narration`. Each phrase is a separate take, so a bad word costs one phrase to redo.
Silences (reviewed Dec 2026 on "البذرة"): Chatterbox leaves 0.2–0.4 s holes between words inside a
phrase, which sound like stuttering. Each take's gaps of 0.18 s+ under -45 dB are squeezed to
0.08 s; shorter ones stay (squeezing 0.12 s gaps ate a weak consonant: `جذر` → `جتر`). Real
pauses come only from punctuation: `comma_pause` 0.2, `sentence_pause` 0.35, `ellipsis_pause` 0.3,
scene `pause_after` 0.35 (0.5 around a turning point). **The user found 0.6 s pauses after every
`...` and 0.5–0.8 s between scenes too long ("it stops a lot when it finds a word"): keep the reading
flowing.** With these values: silence 14 % of the audio (ElevenLabs narrator 15 %), pauses mean 0.36 s. Result: pauses mean 0.42 s / max 0.85 s, the
deep-narrator reference had 0.47 / 0.86; silence fell from 33 % to 24 % of the audio, every word
still heard right. Full-vowel the odd word Whisper keeps mishearing (`بِذْرَةً`، `جِذْرٌ`).

## 4. Captions
```bash
python tools/captions.py <project>                 # from scene text (instant, no install)
python tools/captions.py <project> --mode whisper  # word-accurate (pip install -r requirements-optional.txt)
```
