---
name: voiceover
description: Generate the voice-over of a video-factory project with Chatterbox TTS running on Google Colab (Arabic + 22 other languages, voice cloning), then build the timeline and captions. Use for stages 4-5 of make-video, when the user wants to change the voice, redo a scene's audio, or when the Colab server link is missing or expired.
---

# Voice-over (Chatterbox on Colab)

Chatterbox runs on Colab's GPU, not on the PC. The PC talks to it with `tools/tts.py`.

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

## 3. Listen / check
Durations in `timeline.json` should be ≈ characters ÷ 14 s. A scene much longer than that
usually means the model rambled or repeated: regenerate it with `--only` (change `seed`
in `voice` for a different take), or shorten the text.

Seen in the first real test (Dec 2026, Multilingual, default voice): a question ending in `؟`
came back 8.2 s instead of ~3.5 s, the sentence followed by gibberish. `tts.py` now catches
this itself: a take longer than `chars ÷ 13 × 1.6 + 1 s` is redone with the next seed (up to
3 takes, keeps the shortest) and prints a ⚠ if all ran long. The 2nd take was clean.
Measured on CPU, no GPU: ~40 s per sentence; on a Colab T4 expect a few seconds.

## Voice settings (`script.json → voice`)
| Setting | Default | Effect |
|---|---|---|
| `language_id` | `ar` | must match the narration language |
| `reference` | `voices/default.wav` | ~10 s clean clip of the voice to clone; missing = Chatterbox's default voice |
| `exaggeration` | 0.5 | 0.3 calm/documentary · 0.7+ energetic/dramatic |
| `cfg_weight` | 0.5 | lower (0.3) = slower, more deliberate; set ~0 if the reference voice has a strong accent different from the text language |
| `temperature` | 0.8 | lower = more stable, higher = more varied |
| `seed` | 42 | same seed + text = same take; change it to get another take |

## 4. Captions
```bash
python tools/captions.py <project>                 # from scene text (instant, no install)
python tools/captions.py <project> --mode whisper  # word-accurate (pip install -r requirements-optional.txt)
```
