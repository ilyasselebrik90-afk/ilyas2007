#!/usr/bin/env python3
"""Captions for a project, timed to the voice-over.

  --mode scenes  (default, no extra install) splits each scene's narration into short
                 phrases and spreads them over the scene's speech time (from timeline.json).
  --mode whisper word-accurate timing with faster-whisper (pip install -r requirements-optional.txt).
                 Runs locally on CPU; the "small" model is a good balance for Arabic.

Writes captions.json ([{start, end, text, words?}]) and captions.srt in the project folder.
  python tools/captions.py <project> [--mode whisper] [--words 4]
"""
from __future__ import annotations

import argparse
import re
import sys

from _common import project_dir, read_json, write_json


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def phrases(text: str, max_words: int) -> list[str]:
    out = []
    for sentence in re.split(r"(?<=[.!?؟،,;:…])\s+", text.strip()):
        words = sentence.split()
        chunks = [words[i:i + max_words] for i in range(0, len(words), max_words)]
        # never leave a lone word on screen: fold it into the previous chunk
        if len(chunks) > 1 and len(chunks[-1]) == 1:
            last = chunks.pop()
            chunks[-1] += last
        out += [" ".join(c) for c in chunks]
    return [p for p in out if p]


def from_scenes(tl: dict, max_words: int) -> list[dict]:
    caps = []
    for k, s in enumerate(tl["scenes"]):
        ps = phrases(s["narration"], max_words)
        span = s["speech_end"] - s["start"]
        total = sum(len(p) for p in ps) or 1
        t = s["start"]
        for p in ps:
            d = span * len(p) / total
            caps.append({"start": round(t, 3), "end": round(t + d, 3), "text": p, "scene": s["id"]})
            t += d
        # hold the scene's last caption through the pause (and to the end of the video)
        caps[-1]["end"] = round(s["end"] if k < len(tl["scenes"]) - 1 else tl["total"], 3)
    return caps


def from_whisper(d, lang: str, model_size: str, max_words: int) -> list[dict]:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("pip install -r requirements-optional.txt  (or use --mode scenes)")
    model = WhisperModel(model_size, device="auto", compute_type="int8")
    segments, _ = model.transcribe(str(d / "audio" / "voiceover.wav"), language=lang, word_timestamps=True)
    words = [w for seg in segments for w in seg.words]
    caps = []
    for i in range(0, len(words), max_words):
        chunk = words[i:i + max_words]
        caps.append({"start": round(chunk[0].start, 3), "end": round(chunk[-1].end, 3),
                     "text": "".join(w.word for w in chunk).strip(),
                     "words": [{"start": round(w.start, 3), "end": round(w.end, 3), "word": w.word.strip()} for w in chunk]})
    return caps


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--mode", choices=["scenes", "whisper"], default="scenes")
    ap.add_argument("--words", type=int, default=3, help="max words per caption (default 3)")
    ap.add_argument("--model", default="small", help="whisper model: tiny, base, small, medium, large-v3")
    a = ap.parse_args()

    d = project_dir(a.project)
    if not (d / "timeline.json").exists():
        sys.exit("No timeline.json yet: run tools/tts.py first.")
    tl = read_json(d / "timeline.json")
    lang = read_json(d / "script.json").get("language", "ar")
    caps = from_scenes(tl, a.words) if a.mode == "scenes" else from_whisper(d, lang, a.model, a.words)
    write_json(d / "captions.json", caps)
    (d / "captions.srt").write_text(
        "\n".join(f"{i}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n{c['text']}\n" for i, c in enumerate(caps, 1)),
        encoding="utf-8")
    print(f"{len(caps)} captions → captions.json, captions.srt")


if __name__ == "__main__":
    main()
