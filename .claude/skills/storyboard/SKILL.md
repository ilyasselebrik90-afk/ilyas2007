---
name: storyboard
description: Plan a video shot by shot and get approval before rendering - turn a reference video (or the user's idea) into a timed storyboard, recreate it in HyperFrames, and produce a storyboard sheet (one frame per scene with text and timing) for the user to approve. Use when the user says "storyboard", "timeline", "dir bhal had video", "recreate this style", or for any video where the look must be agreed first.
---

# Storyboard

## A. From a reference ("dir lina bhal hadi")
1. Save + analyze it: `python tools/references.py add <url|file> --name <slug> --tags …`
   (skill `motion-references`). Read `contact.jpg`, `hook.jpg`, `analysis.json`, transcript.
2. Write `projects/<p>/storyboard.md`: a table, one row per shot of the reference:
   | # | time | duration | layout (what's where) | motion in/out (direction, ease, duration) | transition | text | sound hit |
   Keep the reference's **rhythm** (shot lengths, cuts/min) and **structure**; replace content with ours.
3. Map rows to our scenes: each scene's `pause_after`/length in `script.json` so the voice timing
   lands near the reference's shot lengths. Note what needs Blender (`blender-3d`) or registry blocks.
4. Build (`render-video`), then step 5.

## B. From an idea
Write the same `storyboard.md` from the script: one row per scene, with the motion chosen from
the type skill and `references/`.

## 5. Storyboard sheet → approval → render
```bash
python tools/build_video.py <p>
python tools/storyboard.py <p>          # → projects/<p>/storyboard.png
```
Look at `storyboard.png`, fix obvious problems, then send it to the user and **wait for approval**
before `npx hyperframes render`. For a reference remake, put the reference's contact sheet next to
ours and compare shot by shot.

Format: portrait (Shorts/Reels/TikTok) or landscape (YouTube), as the user asks: set it at
`new_project.py --format`.
