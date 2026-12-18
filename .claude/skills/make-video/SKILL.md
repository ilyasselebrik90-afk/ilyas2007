---
name: make-video
description: The full video-factory pipeline, from an idea to a finished MP4 - research, script, Chatterbox voice-over on Colab, HyperFrames render. Use for any request to make, plan or redo a video in this repo ("dir lia video 3la...", "make a video about...", "new episode"), and to resume a project already in projects/.
---

# Make a video (video-factory pipeline)

Every video is a folder in `projects/`. Work through the stages in order; each stage
has its own skill with the details. Never skip the type skill: it holds what we learned.

| # | Stage | Skill | Output in the project folder |
|---|-------|-------|------------------------------|
| – | Ideas (optional) | `find-trends`, `analyze-viral`, `channel-analytics` | `research/ideas-*.md`, breakdowns |
| 0 | Pick the type | `type-<name>` (list: `ls .claude/skills \| grep type-`) | - |
| 1 | Start the project | this file | `brief.md`, `script.json`, `research.md` |
| 2 | Research | `web-research` (+ `screen-capture` for proof shots) | `research.md`, `research/sources/*.md` |
| 3 | Script (فصحى) + partial tashkeel | `video-script`, `tools/tashkeel.py --check` | `script.json` (scenes, `tts_text`), `tashkeel_check.md` |
| 4 | Voice-over | `voiceover` | `audio/voiceover.wav`, `timeline.json` |
| 5 | Captions | `voiceover` (end) | `captions.json`, `captions.srt` |
| 5b | Storyboard + approval | `storyboard` (+ `motion-references` for the look) | `storyboard.md`, `storyboard.png` |
| 6a | Visuals | `visuals` (motion graphics, Pexels/Pixabay, cutouts, icons; AI only if asked), `blender-3d` for 3D type | `assets/*` + `credits.json` |
| 6b | Sound | `sound-design` (music, SFX) | `assets/audio/*` |
| 6c | Build + render | `render-video` + the type skill + `/hyperframes` | `video/index.html`, `video/renders/*.mp4` |
| 6d | Thumbnail | `thumbnails` | `thumb_*.png` |
| 7 | Learn | `new-video-type` (update); every ~10 videos `channel-analytics` | the type skill, improved |

## 0. Pick the type
Match the request to a `type-*` skill and read it **first**: it sets format, length, tone,
scene structure, voice settings and look. No type fits? Make the video with the closest
type, then run `new-video-type` at the end to save the new type.

## 1. Start
```bash
python tools/new_project.py "<slug-in-latin>" --type <type> --format portrait|landscape|square --lang ar
```
Fill `brief.md` from the request (ask the user only for what you can't infer: audience,
length, call to action). Use `.venv` if present (`source .venv/bin/activate`, Windows: `.venv\Scripts\activate`).

## 2–5
Follow `web-research`, `video-script`, `voiceover`. **Stop after the script** and show the
user the scene list (vocalized `tts_text` + on-screen text) for approval before spending Colab time,
unless they said to go straight through.

## 6. Render
Follow `render-video`. Look at snapshots before the full render.

## 7. Learn (always)
After the user is happy, update the type skill with anything that worked or failed
(voice settings, pacing, visual tricks, mistakes). Commit and push:
```bash
git add -A && git commit -m "video: <slug>" && git push
```
`audio/`, `video/renders/` and `video/node_modules` are git-ignored; the script, timeline,
captions and `video/index.html` are committed, so every video can be rebuilt.

## Rules
- Motion graphics first: no AI-generated images or video unless the user asks for them.
- Facts come from `research.md` with a source URL. No source, no claim.
- Media you download is logged in `assets/credits.json`; credit it in the description.
- Clone only voices the user has the rights to.
