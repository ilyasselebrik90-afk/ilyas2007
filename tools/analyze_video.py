#!/usr/bin/env python3
"""Break a video down so we can learn why it works: cuts, pacing, hook, transcript, frames.

  python tools/analyze_video.py research/viral/<id>          # a folder from viral_fetch.py get
  python tools/analyze_video.py some/video.mp4 [--out dir] [--whisper]

Writes into the folder (or --out):
  analysis.json   metrics: duration, shots, avg shot length, cuts/min, hook cut time, words/min…
  contact.jpg     one frame per shot (up to 48) with timestamps: LOOK AT IT to read the style
  hook.jpg        frames at 0, 0.5, 1, 1.5, 2, 3 s: the first impression
  transcript.txt  from the downloaded subtitles, or faster-whisper with --whisper
  report.md       metrics filled in + the sections to write after looking at the images
Needs: scenedetect + opencv (requirements.txt), ffmpeg. Optional: faster-whisper.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from _common import duration, ffmpeg, write_json

VIDEO_EXT = {".mp4", ".mkv", ".webm", ".mov", ".m4v"}


def find_video(path: Path) -> tuple[Path, Path]:
    if path.is_file():
        return path, path.parent
    vids = [p for p in path.iterdir() if p.suffix.lower() in VIDEO_EXT]
    if not vids:
        sys.exit(f"No video file in {path}")
    return max(vids, key=lambda p: p.stat().st_size), path


def shots(video: Path, threshold: float) -> list[tuple[float, float]]:
    try:
        from scenedetect import ContentDetector, detect
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt")
    scenes = detect(str(video), ContentDetector(threshold=threshold), show_progress=False)
    if not scenes:
        return [(0.0, duration(video))]
    sec = lambda t: t.seconds if isinstance(getattr(type(t), "seconds", None), property) else t.get_seconds()
    return [(sec(s), sec(e)) for s, e in scenes]


def vtt_text(folder: Path) -> tuple[str, list[dict]]:
    subs = sorted(folder.glob("*.vtt"), key=lambda p: (".ar" not in p.name, ".en" not in p.name))
    if not subs:
        return "", []
    cues, last = [], ""
    ts = r"(\d+:)?\d+:\d+\.\d+"
    for block in subs[0].read_text(encoding="utf-8", errors="ignore").split("\n\n"):
        m = re.search(rf"({ts}) --> ({ts})", block)
        if not m:
            continue
        text = " ".join(re.sub(r"<[^>]+>", "", l).strip() for l in block.splitlines()[1:] if "-->" not in l).strip()
        if text and text != last:  # auto-subs repeat lines
            def sec(t):
                parts = [float(x) for x in t.split(":")]
                return sum(v * 60 ** i for i, v in enumerate(reversed(parts)))
            cues.append({"start": round(sec(m.group(1)), 2), "text": text})
            last = text
    return f"(from {subs[0].name})\n" + "\n".join(f"[{c['start']:6.1f}] {c['text']}" for c in cues), cues


def whisper_text(video: Path) -> tuple[str, list[dict]]:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("faster-whisper not installed: pip install -r requirements-optional.txt", file=sys.stderr)
        return "", []
    model = WhisperModel("small", device="auto", compute_type="int8")
    segs, info = model.transcribe(str(video), task="transcribe")
    cues = [{"start": round(s.start, 2), "text": s.text.strip()} for s in segs]
    return f"(faster-whisper, language {info.language})\n" + "\n".join(
        f"[{c['start']:6.1f}] {c['text']}" for c in cues), cues


def frame(video: Path, t: float, out: Path, width: int = 270) -> None:
    ffmpeg("-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3", str(out))


def sheet(images: list[tuple[Path, str]], out: Path, cols: int) -> None:
    from PIL import Image, ImageDraw
    ims = [(Image.open(p).convert("RGB"), label) for p, label in images if p.exists()]
    if not ims:
        return
    w, h = ims[0][0].size
    rows = (len(ims) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * w, rows * (h + 22)), (20, 20, 20))
    d = ImageDraw.Draw(canvas)
    for i, (im, label) in enumerate(ims):
        x, y = (i % cols) * w, (i // cols) * (h + 22)
        canvas.paste(im.resize((w, h)), (x, y + 22))
        d.text((x + 6, y + 5), label, fill=(255, 220, 0))
    canvas.save(out, quality=85)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--out")
    ap.add_argument("--threshold", type=float, default=27.0, help="cut sensitivity (lower = more cuts)")
    ap.add_argument("--whisper", action="store_true", help="transcribe with faster-whisper if no subtitles")
    a = ap.parse_args()

    video, folder = find_video(Path(a.path))
    out = Path(a.out) if a.out else folder
    out.mkdir(parents=True, exist_ok=True)
    info_files = list(folder.glob("*.info.json"))
    meta = json.loads(info_files[0].read_text(encoding="utf-8")) if info_files else {}

    total = duration(video)
    sh = shots(video, a.threshold)
    lengths = [e - s for s, e in sh]
    cuts = [s for s, _ in sh[1:]]
    text, cues = vtt_text(folder)
    if not text and a.whisper:
        text, cues = whisper_text(video)
    words = sum(len(c["text"].split()) for c in cues)
    hook_text = " ".join(c["text"] for c in cues if c["start"] < 3.5)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        pick = sh if len(sh) <= 48 else [sh[round(i * (len(sh) - 1) / 47)] for i in range(48)]
        imgs = []
        for i, (s, e) in enumerate(pick):
            p = tmp / f"s{i:03}.jpg"
            frame(video, min(s + (e - s) / 2, total - 0.05), p)
            imgs.append((p, f"#{sh.index((s, e)) + 1}  {s:.1f}s  ({e - s:.1f}s)"))
        sheet(imgs, out / "contact.jpg", cols=8 if len(imgs) > 24 else 6)
        hook = []
        for t in (0, 0.5, 1, 1.5, 2, 3):
            if t < total:
                p = tmp / f"h{t}.jpg"
                frame(video, t, p, width=360)
                hook.append((p, f"{t}s"))
        sheet(hook, out / "hook.jpg", cols=6)

    m = {
        "file": video.name,
        "title": meta.get("title"), "channel": meta.get("channel") or meta.get("uploader"),
        "url": meta.get("webpage_url"), "views": meta.get("view_count"), "likes": meta.get("like_count"),
        "comments": meta.get("comment_count"), "upload_date": meta.get("upload_date"),
        "width": meta.get("width"), "height": meta.get("height"),
        "duration_s": round(total, 2),
        "shots": len(sh),
        "avg_shot_s": round(sum(lengths) / len(lengths), 2),
        "median_shot_s": round(sorted(lengths)[len(lengths) // 2], 2),
        "cuts_per_min": round(len(cuts) / total * 60, 1) if total else 0,
        "first_cut_s": round(cuts[0], 2) if cuts else None,
        "shots_in_first_3s": sum(1 for s, _ in sh if s < 3),
        "words": words, "words_per_min": round(words / total * 60) if total and words else None,
        "hook_text": hook_text,
        "like_rate": round(meta["like_count"] / meta["view_count"], 4)
        if meta.get("like_count") and meta.get("view_count") else None,
        "shot_list": [{"start": round(s, 2), "len": round(e - s, 2)} for s, e in sh],
    }
    write_json(out / "analysis.json", m)
    if text:
        (out / "transcript.txt").write_text(text + "\n", encoding="utf-8")

    (out / "report.md").write_text(f"""# Breakdown: {m['title'] or video.name}

{m['url'] or ''}  ·  {m['channel'] or ''}  ·  {m['views'] or '?'} views  ·  {m['likes'] or '?'} likes  ·  uploaded {m['upload_date'] or '?'}

## Numbers
| Duration | Shots | Avg shot | Cuts/min | First cut | Shots in 0–3 s | Words/min | Like rate |
|---|---|---|---|---|---|---|---|
| {m['duration_s']} s | {m['shots']} | {m['avg_shot_s']} s | {m['cuts_per_min']} | {m['first_cut_s']} s | {m['shots_in_first_3s']} | {m['words_per_min'] or '?'} | {m['like_rate'] or '?'} |

Hook (first 3.5 s of speech): {hook_text or '(no transcript)'}

<!-- Fill in after looking at hook.jpg and contact.jpg and reading transcript.txt -->
## Hook (0–3 s): what stops the scroll

## Structure (beat by beat with timestamps)

## Visual style (layout, colours, fonts, captions, B-roll vs motion graphics, camera moves)

## Audio (voice tone and pace, music, sound effects)

## Retention tricks (pattern interrupts, open loops, payoffs, on-screen questions)

## CTA

## Why it works / what we copy / what we avoid
""", encoding="utf-8")
    print(f"{video.name}: {m['duration_s']}s, {m['shots']} shots, {m['cuts_per_min']} cuts/min, first cut "
          f"{m['first_cut_s']}s → {out}/analysis.json, contact.jpg, hook.jpg, report.md")


if __name__ == "__main__":
    main()
