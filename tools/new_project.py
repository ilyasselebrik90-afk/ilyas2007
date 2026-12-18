#!/usr/bin/env python3
"""Start a new video project folder from a video type.

Examples:
  python tools/new_project.py "saving-money-tips" --type short-explainer
  python tools/new_project.py "news-recap-week-50" --type short-explainer --format landscape --lang en

Creates projects/<YYYY-MM-DD>-<slug>/ with brief.md, research.md, script.json and assets/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys

from _common import PROJECTS, ROOT, write_json

FORMATS = {"portrait": (1080, 1920), "landscape": (1920, 1080), "square": (1080, 1080)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", help="short name in latin letters, e.g. saving-money-tips")
    ap.add_argument("--type", default="short-explainer", help="video type = skill folder .claude/skills/type-<type>")
    ap.add_argument("--format", choices=FORMATS, default="portrait")
    ap.add_argument("--lang", default="ar", help="Chatterbox language id: ar, en, fr, es, ... (default ar)")
    ap.add_argument("--voice", default="", help="reference voice to clone with Chatterbox (optional file; empty = Microsoft Hamed voice)")
    a = ap.parse_args()

    slug = re.sub(r"[^a-z0-9]+", "-", a.slug.lower()).strip("-")
    if not slug:
        sys.exit("Slug must contain latin letters or digits.")
    skill = ROOT / ".claude" / "skills" / f"type-{a.type}"
    if not skill.exists():
        types = sorted(p.name[5:] for p in (ROOT / ".claude" / "skills").glob("type-*"))
        print(f"Warning: no skill for type '{a.type}'. Known types: {types}. Continuing anyway.", file=sys.stderr)

    d = PROJECTS / f"{dt.date.today():%Y-%m-%d}-{slug}"
    if d.exists():
        sys.exit(f"Already exists: {d}")
    (d / "assets").mkdir(parents=True)
    (d / "research" / "sources").mkdir(parents=True)
    w, h = FORMATS[a.format]

    (d / "brief.md").write_text(f"""# Brief: {slug}

- **Type:** {a.type}
- **Format:** {a.format} ({w}x{h})
- **Language:** {a.lang}
- **Target length:** 
- **Audience:** 
- **Goal / call to action:** 
- **Must include:** 
- **Avoid:** 
- **References (links, videos to imitate):** 
""", encoding="utf-8")
    (d / "research.md").write_text("# Research notes\n\nFacts with their source URL, one per line.\n\n", encoding="utf-8")
    write_json(d / "script.json", {
        "title": "",
        "type": a.type,
        "language": a.lang,
        "format": a.format,
        "width": w,
        "height": h,
        "voice": {
            "engine": "chatterbox" if a.voice else "microsoft",
            "voice_name": "ar-SA-HamedNeural",
            "rate": "-8%",
            "language_id": a.lang,
            "reference": a.voice,
            "exaggeration": 0.5,
            "cfg_weight": 0.5,
            "temperature": 0.8,
            "seed": 42,
            "comma_pause": 0.2,
            "sentence_pause": 0.35,
            "ellipsis_pause": 0.3,
            "tempo": 1.0,
            "pitch_semitones": 0.0,
        },
        "music": {"file": "", "volume": 0.12},
        "scenes": [
            {
                "id": "s01",
                "narration": "",
                "tts_text": "",
                "emotion": "neutral",
                "on_screen_text": "",
                "visual": "",
                "media": [],
                "pause_after": 0.35,
            }
        ],
    })
    print(f"Created {d.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
