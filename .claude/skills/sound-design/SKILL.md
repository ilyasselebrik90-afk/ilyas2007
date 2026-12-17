---
name: sound-design
description: Music and sound effects for a video-factory video - find licensed tracks and SFX (Openverse, Freesound), place them on the beats and cuts, set levels and ducking in HyperFrames. Use when a video needs music, whooshes/pops on transitions, risers, or when the audio feels flat or too loud.
---

# Sound design

## Get audio
**SFX from Pixabay (our main source):** pixabay.com/sound-effects has no API, so the user (or you
in a browser) downloads the files, then:
```bash
python tools/sfx_library.py add <downloaded files> --category whoosh --url <pixabay page>
python tools/sfx_library.py search "whoosh" --max 1.5
python tools/sfx_library.py use whoosh/<file> --project <p>     # copies into assets/audio + credits
```
The library (`library/sfx/`) grows with every video; its index is committed, the files stay local.
Music from Pixabay works the same way (put it in `library/music/` or the project's `assets/audio/`).

Automated alternatives (no browser needed):
```bash
python tools/audio_library.py search "lofi chill" --kind music --min 60 --max 240
python tools/audio_library.py search "whoosh" --kind sfx --max 2                      # openverse, no key
python tools/audio_library.py search "pop" --kind sfx --source freesound --max 1      # FREESOUND_API_KEY
python tools/audio_library.py get <id> [<id>...] --out projects/<p>/assets/audio
```
Licenses: CC0 / CC-BY are fine for commercial use (CC-BY = credit in the description:
`credits.json` has the line). Avoid NC (non-commercial) and ND for monetized channels.
Never use copyrighted chart music.

## Music
- Mood from the type skill. No vocals under narration.
- `script.json → music.file` = `assets/audio/<file>`, `volume` 0.08–0.15; `build_video.py` adds it
  with fade in/out. For automatic ducking under the voice, follow `/media-use` →
  `references/mixing.md` (data-automation volume lane), or `tools/mux.py` after render.
- Cut the video on the music's beats: `npx hyperframes beats --json` gives the beat grid.

## SFX (what makes motion graphics feel "pro")
| Moment | Sound | Level |
|---|---|---|
| Scene transition / fast slide | whoosh, swoosh | 0.3–0.5 |
| Text or icon pops in | pop, click, tick | 0.2–0.4 |
| Big number / reveal | impact, boom (soft), riser before it | 0.4–0.6 |
| List item | tick / typewriter | 0.2 |
Add each as an `<audio id="sfx-…" class="clip" src="assets/audio/x.mp3" data-start="<scene start>" data-volume="0.4">`
in `video/index.html`, timed from `timeline.json`. Don't overdo it: 1 SFX per 2–3 s at most.

## Check
`npx hyperframes check` (Audio section). Voice must stay clearly on top: listen to the first
10 s and the loudest moment before delivering.
