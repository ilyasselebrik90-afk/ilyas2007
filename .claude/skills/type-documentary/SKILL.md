---
name: type-documentary
description: Video type - documentary / history / investigation style, real photos and footage (Pexels, Pixabay, archival) with motion graphics on top - Ken Burns moves, maps, dates, quotes, captions, calm narration - vertical or horizontal. Use for "documentary", "wata2i9i", history stories, "9issat", investigations, explainers of real events or places.
---

# Type: documentary

## Spec
- Format: landscape 1920×1080 for YouTube (3–12 min) or portrait for Shorts (45–90 s), as asked.
- Real visuals only (no AI): Pexels + Pixabay footage/photos (`stock_media.py --source pexels|pixabay`),
  public-domain/CC archival from Openverse/Wikimedia (check `credits.json`), screenshots of real
  sources (`screen-capture`), maps and charts built in HyperFrames.
- Facts: every claim in `research.md` with a source; dates and numbers exact.

## Structure
1. **Cold open (0–10 s):** the most intriguing moment/question over the strongest image.
2. **Context:** when/where (map animation + date stamp).
3. **Chapters:** 3–6 beats, each with a chapter title card; alternate footage / photo / graphic.
4. **Climax / reveal**, then **meaning** (why it matters today), then CTA.

## Look
- Photos: slow Ken Burns (scale 1.0 → 1.08 over the shot, slight pan toward the subject);
  2.5D parallax for key photos: cut the subject out (`remove_bg.py`) and move it slightly faster than
  the background.
- Footage: 3–6 s per shot, cut on sentence ends; subtle grade via `/media-use` treatments, not CSS filters.
- Graphics: map pins and routes, date stamps (top-left, monospace), lower-thirds for names/places,
  quote cards (serif or Cairo light, large), number counters.
- Palette: muted, filmic; one accent colour for highlights. Light film grain is fine.
- Captions: smaller and lower than shorts (landscape: 80–120 px from the bottom).
- Sound: low ambient music bed (Pixabay), room tone/ambience SFX per place, soft whooshes on chapter cards.

## Voice
**Default: Microsoft `ar-SA-HamedNeural`, `rate` -8%** (`engine: microsoft`, the user's choice for documentaries, Dec 2026). Chatterbox settings below only for a cloned voice:
Normal voice (no reference), `exaggeration` 0.45, `cfg_weight` 0.5, `temperature` 0.8, `comma_pause` 0.35, `sentence_pause` 0.7, `pause_after` 0.5–0.8. Deep narrator preset (see `voiceover`) only on request.
(longer at chapter ends).

## Checklist
- [ ] Every image/clip logged in `assets/credits.json` with license
- [ ] No shot longer than 8 s without movement
- [ ] Dates, names, numbers match `research.md`
- [ ] Storyboard sheet approved before the full render

## Lessons
