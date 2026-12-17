---
name: thumbnails
description: Make thumbnails and covers for videos (YouTube 1280x720, Shorts/Reels cover 1080x1920) - big Arabic title with a highlighted word, background image or AI image, optional cutout of a person/object, phone-size readability check. Use after a render, or when the user asks for a thumbnail, cover, miniature or "tswira dyal video".
---

# Thumbnails

```bash
python tools/thumbnail.py --title "<3-6 words>" --highlight "<key word>" --image <bg> --out projects/<p>/thumb_a.png [--cutout x_cut.png] [--format youtube|portrait] [--badge "جديد"]
```
Background options: a strong frame from the render (`npx hyperframes snapshot --at <s>` in
`video/`), a stock photo, or `tools/gen_image.py` (prompt: dramatic, simple, one subject, empty
space on one side for the text). Cutout: `tools/remove_bg.py`.

## Rules that make people click
- 3–6 words, **not** the video title repeated: the curiosity gap ("٣٠٪ من راتبك؟").
- One highlighted word (number or emotional word) in the accent colour.
- One subject, high contrast, readable at `_small.png` (320 px): look at it before delivering.
- Faces with clear emotion outperform objects; arrows/circles sparingly.
- Make 2–3 variants (different highlight or image); let the user pick, record the winner's
  pattern in the type skill.
