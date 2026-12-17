---
name: type-kinetic-typography
description: Video type - kinetic typography, the words ARE the visuals - bold animated type synced word-by-word to the voice-over, 2D in HyperFrames with 3D hero words from Blender, vertical or horizontal. Use for "kinetic typography", "typo animée", "ktaba katdour", quote videos, motivational/explainer text videos, lyric-style videos.
---

# Type: kinetic typography

## Spec
- Format: portrait (Shorts/Reels/TikTok) or landscape (YouTube), as asked. 20–60 s.
- No stock footage needed: type, colour, shapes, simple icons. Voice-over drives everything.
- Word-level timing: always `python tools/captions.py <p> --mode whisper` (word timestamps), then
  animate each word/phrase at its exact time. Without whisper, scene-level timing looks off.

## Structure
1. **Hook (0–2 s):** the key phrase as a 3D title (`blender-3d`, preset `slam` or `pop`) + impact SFX.
2. **Body:** 1–4 words on screen at a time, big; each new phrase replaces or pushes the previous.
3. **Emphasis words:** scale up, accent colour, or a 3D word (one per 10–15 s max).
4. **Outro:** the takeaway line holds ≥ 2 s, then CTA.

## Look
- Two typefaces max: Tajawal ExtraBold (display) + Cairo (support); Latin: the registry/bundled fonts.
- Palette: 1 background, 1 ink, 1 accent (from the brand). High contrast.
- Layout: centred stack; vary scale between lines (big/small/big) for rhythm; words never cross
  the safe zones (`npx hyperframes check`).
- Motion vocabulary (pick 3–4 per video, keep them consistent): slide-up mask reveal per word,
  scale pop with overshoot (back.out), slam with screen shake, line push (previous line moves up),
  kerning/tracking expand, colour fill wipe, 3D flip. Motion Prompt numbers in `references/`.
- Arabic: animate **per word or per line, never per letter**; RTL order: first word enters on the right.
- Transitions: hard cuts on the beat or a fast whip (0.2 s) with a whoosh.
- Sound: music with a clear beat (`npx hyperframes beats`), SFX on emphasis words (pop, impact, whoosh).

## Voice
`exaggeration` 0.6, `cfg_weight` 0.5 (below 0.5 Chatterbox pauses at random), `tempo` 1.0, `pause_after` 0.15–0.3; longer pause before the takeaway.

## Checklist
- [ ] Every word appears within ±0.1 s of being spoken
- [ ] Max 4 words on screen at once (except the final line)
- [ ] 3D words: rendered with `--format` matching the project, transparent `.webm`
- [ ] Storyboard sheet approved before the full render (`storyboard`)

## Lessons
