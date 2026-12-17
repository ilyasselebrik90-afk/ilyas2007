#!/usr/bin/env python3
"""Add tashkeel (Arabic diacritics) to a project's narration so Chatterbox pronounces it right.

Chatterbox reads the harakat (its Arabic tokenizer has them), so a vocalized text fixes most
mispronunciations: passive vs active (تُؤَجِّلُ / تُؤَجَّلُ), case endings, shadda, tanween.

  python tools/tashkeel.py <project>            fill scenes[].tts_text from scenes[].narration
  python tools/tashkeel.py <project> --force    redo scenes that already have tts_text
  python tools/tashkeel.py --text "جملة"        just print the vocalized text

What it does, per scene:
  1. CATT (open source, Apache-2.0, runs on the PC, ~90 MB model downloaded once) adds the harakat.
  2. Waqf: the last word before a pause (. ، ؟ ! : ؛ and the end) loses its case vowel, the way a
     narrator stops on a sukun (تَعْلَمُ؟ → تَعْلَمْ؟). Tanween fath stays as a long ā (غَدًا).
  3. Writes tashkeel.md: plain text next to the vocalized one, for review.

The machine is right most of the time, NOT always: Claude reviews tashkeel.md word by word,
fixes script.json → tts_text, and shows it to the user before the voice is generated.
narration stays plain (captions and on-screen text use it); tts.py reads tts_text when present.
"""
from __future__ import annotations

import argparse
import re
import sys

from _common import project_dir, read_json, write_json

HARAKAT = "\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652\u0670"
H_RE = re.compile(f"[{HARAKAT}]")
PAUSE = ".،,؟?!:؛;…"
TOKEN_RE = re.compile(rf"([{re.escape(PAUSE)}]+|[\"«»()\-–—]+|\s+)")
ARABIC_LETTER = re.compile(r"[\u0621-\u064a]")

_model = None


def model():
    global _model
    if _model is None:
        try:
            from catt_tashkeel import CATTEncoderDecoder
        except ImportError:
            sys.exit("catt-tashkeel is missing: run setup again, or\n"
                     "  pip install --no-deps catt-tashkeel && pip install onnxruntime tqdm")
        _model = CATTEncoderDecoder()
    return _model


def strip(text: str) -> str:
    return H_RE.sub("", text)


def waqf(word: str) -> str:
    """Stop on a sukun: drop the final short vowel / tanween dam-kasr of the last word."""
    m = re.search(rf"([\u0621-\u064a])([{HARAKAT}]*)$", word)
    if not m:
        return word
    letter, marks = m.group(1), m.group(2)
    if "\u064b" in marks:            # tanween fath: غَدًا → read as غَدَا, keep it
        return word
    if letter == "\u0629":            # taa marbuta: stop on ـهْ, the model knows; just drop vowels
        marks = ""
    keep = "\u0651" if "\u0651" in marks else ""   # keep shadda
    new = keep + ("\u0652" if letter not in "اىو" and letter != "\u0629" else "")
    return word[: m.start(2)] + new


def vocalize(text: str, stop: bool = True) -> str:
    plain = strip(text)
    parts = [p for p in TOKEN_RE.split(plain) if p]
    words = [i for i, p in enumerate(parts) if ARABIC_LETTER.search(p) and not TOKEN_RE.fullmatch(p)]
    if not words:
        return text
    out = model().do_tashkeel(" ".join(parts[i] for i in words), verbose=False).split()
    if len(out) == len(words) and all(strip(o) == parts[i] for o, i in zip(out, words)):
        for o, i in zip(out, words):
            parts[i] = o
    else:  # model merged/split words: do them one by one (slower, still fine)
        for i in words:
            parts[i] = model().do_tashkeel(parts[i], verbose=False).strip() or parts[i]
    if stop:
        for n, i in enumerate(words):
            nxt = next((p for p in parts[i + 1:] if not p.isspace()), None)
            if nxt is None or any(c in PAUSE for c in nxt) or n == len(words) - 1:
                parts[i] = waqf(parts[i])
    return "".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?")
    ap.add_argument("--text", help="vocalize this text and print it")
    ap.add_argument("--force", action="store_true", help="redo scenes that already have tts_text")
    ap.add_argument("--no-waqf", action="store_true", help="keep case endings before pauses")
    a = ap.parse_args()
    if a.text:
        print(vocalize(a.text, stop=not a.no_waqf))
        return
    if not a.project:
        ap.error("give a project or --text")
    d = project_dir(a.project)
    script = read_json(d / "script.json")
    rows = []
    for s in script["scenes"]:
        nar = (s.get("narration") or "").strip()
        if not nar:
            continue
        if a.force or not s.get("tts_text"):
            s["tts_text"] = vocalize(nar, stop=not a.no_waqf)
        rows.append(f"| {s['id']} | {nar} | {s['tts_text']} |")
    write_json(d / "script.json", script)
    (d / "tashkeel.md").write_text(
        "# Tashkeel review\n\nCheck every word of the right column (passive/active, case endings, shadda), "
        "fix it in script.json → tts_text, then show the user.\n\n"
        "| scene | narration | tts_text (what Chatterbox reads) |\n|---|---|---|\n" + "\n".join(rows) + "\n",
        encoding="utf-8")
    print(f"tts_text filled for {len(rows)} scenes → script.json, review table → {d / 'tashkeel.md'}")


if __name__ == "__main__":
    main()
