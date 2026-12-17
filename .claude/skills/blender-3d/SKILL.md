---
name: blender-3d
description: 3D kinetic typography and 3D titles with Blender (free, open source) - extruded, beveled, lit Arabic or Latin words animating in (pop, flip, slam, rise, camera orbit), rendered with a transparent background and placed into a HyperFrames scene. Use for "3D text", "kinetic typography 3D", big hook titles, logo-like word reveals, or when flat HTML text isn't enough.
---

# 3D text with Blender

Install once: Blender 4.2+ (https://www.blender.org/download/ or `winget install BlenderFoundation.Blender`).
`tools/blender3d.py` finds it (or set `BLENDER_PATH` in `.env`).

## 1. Preview a still, then the motion, then the final
```bash
python tools/blender3d.py "<words>|<second line>" --out projects/<p>/assets/title3d.webm --preset pop --highlight "<word>" --still 2    # one PNG
python tools/blender3d.py "<words>" --out projects/<p>/assets/title3d.webm --preset pop --draft     # half-res motion check
python tools/blender3d.py "<words>" --out projects/<p>/assets/title3d.webm --preset pop --seconds 3   # final
```
Look at the still (Read tool) before any animation render.

## 2. Options that matter
| Option | Use |
|---|---|
| `--preset pop/flip/slam/rise/orbit` | how words land; `orbit` = static words, camera moves |
| `--format portrait/landscape/square` | match the project |
| `--seconds`, `--stagger`, `--intro` | clip length, gap between words, time per word: match the voice timing in `timeline.json` |
| `--color`, `--accent`, `--highlight` | palette from the type skill; one accent word |
| `--extrude 0.18`, `--bevel 0.012`, `--angle 18` | depth, edge roundness, camera angle (0 = flat front) |
| `--metallic 0.6`, `--glow 0.5`, `--dof` | chrome look, neon glow, depth of field |
| `--font <ttf>` | any font: Arabic is shaped by HarfBuzz, so joining is always correct |
| `--engine eevee` (default, GPU) / `cycles` (no GPU, slower) | EEVEE fails on PCs without a GPU: use cycles |
| `--keep-blend` | also saves the .blend to open and tweak in Blender by hand |

## 3. Put it in the video
`.webm` keeps transparency (VP9 alpha) and plays in HyperFrames over any background:
```html
<video id="title3d" class="clip" data-start="<scene start>" data-duration="<seconds>" src="assets/title3d.webm" muted playsinline
       style="position:absolute;inset:0;width:100%;height:100%;object-fit:contain"></video>
```
Pair it with a whoosh/impact SFX on the first word (skill `sound-design`).

## Notes
- Render time: EEVEE on a GPU ≈ seconds per clip; Cycles on CPU ≈ 30 s per second of video at full HD.
- Words animate one by one; never split an Arabic word into letters (joining breaks).
- `.mov` = ProRes 4444 with alpha for other editors; `.mp4` has no alpha (use `--bg "#101820"`).
