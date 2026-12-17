---
name: visuals
description: Get or make every visual a scene needs - stock footage, AI images (FLUX on Colab or Pollinations), AI video clips (Wan 2.1 on Colab), upscaling (Real-ESRGAN), background removal (rembg), icons (Iconify), screenshots. Use when planning the visuals of a script, when a scene has no good media, when an image is too small or needs a cutout, or for icons and logos.
---

# Visuals

Pick the cheapest source that looks right, in this order:

| Need | Tool | Notes |
|---|---|---|
| Real footage (people, places, objects) | `python tools/stock_media.py "<english query>" --kind videos --orientation portrait --n 5 --out projects/<p>/assets` | Pexels key in .env; best quality, free |
| Real photo, CC | `stock_media.py ... --source openverse` | check license in credits.json |
| Proof / real source on screen | skill `screen-capture` | headlines, charts, sites |
| Something that doesn't exist / stylized | `python tools/gen_image.py "<prompt>" --out .../s03.png --format portrait` | Colab FLUX if `VISUALS_URL` set, else Pollinations |
| Short moving shot stock can't give | `python tools/gen_video.py "<prompt>" --out .../s04.mp4 --seconds 3` | Colab Video mode, minutes per clip |
| Image too small / blurry | `python tools/gen_image.py upscale <img> --scale 4` | Colab Real-ESRGAN |
| Person/object without background | `python tools/remove_bg.py <img> --out .../cutouts` | CPU, transparent PNG |
| Icons, flags, emoji, logos | `python tools/icons.py search "<word>"` then `get prefix:name --out .../icons --color "#fff"` | SVG |
| Charts, maps, kinetic text, transitions | `/hyperframes-registry` (`npx hyperframes catalog`) | built in HyperFrames, no files needed |

## Colab visuals server
`colab/Visuals_Server.ipynb`: MODE = **Images** (FLUX + upscaler) or **Video** (Wan + upscaler),
one at a time. Put the printed `VISUALS_URL=` in `.env`. Not running → images fall back to
Pollinations; video and upscale need it.

## AI image prompts
English; subject + action + setting + light + lens/style, e.g. "a Moroccan craftsman weaving a
carpet in a sunlit workshop, close-up hands, shallow depth of field, warm light". Never text in
the image. Same `--seed` + prompt = same image (consistent series). Generate 2–3 (`--n 3`) and
look at them before choosing.

## AI video prompts (Wan)
One subject, one simple motion, camera move named: "slow dolly-in on a cup of mint tea, steam
rising, dark background". 3 s, then let HyperFrames slow-zoom/loop it.

## Cutouts in motion
A `_cut.png` over a blurred/darkened version of its own photo, sliding in with a shadow = a
cheap "3D pop-out" look.

Log everything in `assets/credits.json` (tools do it). AI media: say so if the platform asks.
