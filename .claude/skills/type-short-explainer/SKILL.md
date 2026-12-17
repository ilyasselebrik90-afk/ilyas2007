---
name: type-short-explainer
description: Video type - vertical short explainer (TikTok / Reels / YouTube Shorts), 30-60 s, Arabic voice-over, one idea explained fast with captions and B-roll. Use for "short", "reel", "tiktok", "video qsira", "chr7 f 1 minute", explainers of a fact, concept, tip or news item.
---

# Type: short explainer (vertical)

## Spec
- Format: `portrait` 1080×1920, 30–60 s (≈ 400–800 Arabic characters of narration), 6–10 scenes.
- Language: `ar` (MSA, simple words). Captions always on (most people watch muted).
- Goal: one clear takeaway + a call to action (follow / comment).

## Structure
1. **Hook (s01, ≤ 3 s):** question or surprising number. On-screen: the hook in 3–5 words, visible at 0 s.
2. **Context (1 scene):** why it matters to the viewer.
3. **Body (3–6 scenes):** one point per scene, concrete example or number each.
4. **Payoff (1 scene):** the takeaway in one sentence.
5. **CTA (last, ≤ 3 s):** "تابعنا لمزيد من…" / ask a question to drive comments.

## Voice
`exaggeration` 0.55, `cfg_weight` 0.5, `temperature` 0.8, `comma_pause` 0.25, `sentence_pause` 0.45, `pause_after` 0.25 (fast pace;
0.5 before the payoff, **1.5 after the CTA** so the closing line stays ≥ 2 s on screen). Energetic but clear.

## Look
- Background: B-roll video per scene (Pexels, `--orientation portrait`), slow zoom, dark gradient on top.
  No media? Solid/gradient background with big kinetic headline.
- Headline: Tajawal ExtraBold, top 18%, white, one accent colour (`--accent`) on the key word.
- Captions: Cairo 800, 3 words at a time, bottom edge ≥ 672 px from the bottom, clear of the right-hand 20% (TikTok buttons).
- Cuts on scene boundaries; a quick (0.3 s) transition between scenes; no letter-by-letter Arabic animation.
- Music: light, low (`volume` 0.08–0.12), no vocals.

## Checklist before render
- [ ] Hook text visible on frame 0 (thumbnail)
- [ ] `npx hyperframes check` passes with no errors
- [ ] Snapshots at the hook, a middle scene and the CTA look right
- [ ] Every fact traceable to `research.md`

## Lessons
- 2026-12-17: Baseline from `tools/build_video.py` passes HyperFrames safe-zone checks with 3-word captions; 4+ long words can touch TikTok's right edge.
