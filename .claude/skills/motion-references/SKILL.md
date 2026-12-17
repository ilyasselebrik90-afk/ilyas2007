---
name: motion-references
description: Find, collect and use motion-graphics references - browse inspiration sources (Motion Prompt gallery of named moves, HyperFrames catalog, GSAP, Codrops, Behance, Dribbble, LottieFiles), save studied references in our library (references/), and turn a reference into a HyperFrames/Blender recipe. Use when the user says "bghit chi haja bhal hadi", shares a motion reference, asks for inspiration or "chno n9dro ndiro", or before designing the look of a new video type.
---

# Motion references

Sources and our library are listed in `references/README.md`. Read it first.

## When the user gives a reference (link, video file, screenshots)
1. Save it: `python tools/references.py add <url|file…> --name <slug> --tags "<style>,<technique>"`.
2. Look at `references/library/<slug>/hook.jpg` and `contact.jpg` (Read tool), read `analysis.json`
   (shot lengths, cuts/min). For stills, look at the images.
3. Fill `notes.md`: palette (hex), fonts/weights, layout grid, how elements enter/exit (direction,
   duration, easing, overshoot, stagger), transitions, camera moves, texture/grain, sound hits.
   Name moves with Motion Prompt numbers when one matches (gallery link in the README).
4. Write the **recipe**: which HyperFrames registry blocks (`npx hyperframes catalog`), which GSAP
   eases and durations, what goes to Blender (`blender-3d`), and what we can't match.
5. If it's a style we'll reuse, fold it into a `type-*` skill (`new-video-type`).

## When we need ideas
Browse 2–3 sources for the scene type (kinetic type, data, map, transition…), add the best 2–3 to
the library with tags, then present them to the user as options (screenshots + one line each)
before building.

## Rules
Copy techniques, timings and structure; never their footage, illustrations, logos or music.
