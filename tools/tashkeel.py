#!/usr/bin/env python3
"""Add tashkeel (Arabic diacritics) to a project's narration so Chatterbox pronounces it right.

Chatterbox reads the harakat (its Arabic tokenizer has them), so a vocalized text fixes most
mispronunciations: passive vs active (تُؤَجِّلُ / تُؤَجَّلُ), case endings, shadda, tanween.

  python tools/tashkeel.py <project>            fill scenes[].tts_text from scenes[].narration
  python tools/tashkeel.py <project> --force    redo scenes that already have tts_text
  python tools/tashkeel.py --text "جملة"        just print the vocalized text
  python tools/tashkeel.py <project> --waqf     stop on a sukun before every pause (من جديدْ... لكنَّ)
  python tools/tashkeel.py <project> --check    tts_text already written (by Claude): compare it
                                                with the model and list every word they disagree on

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


SHADDA, SUKUN, TAN_FATH = "\u0651", "\u0652", "\u064b"
TANWEEN = "\u064b\u064c\u064d"
# particles everyone reads right: no marks needed on their first letter
PARTICLES = {"في", "من", "ما", "هل", "لا", "لم", "لن", "أن", "إن", "إلى", "على", "عن", "مع", "قد", "ثم", "أو",
             "كل", "هذا", "هذه", "ذلك", "تلك", "الذي", "التي", "كان", "و", "ف", "يا"}


def letters(word: str) -> list[list[str]]:
    """'كَتَبَ' → [['ك','َ'], ['ت','َ'], ['ب','َ']]"""
    out: list[list[str]] = []
    for ch in word:
        if H_RE.match(ch) and out:
            out[-1][1] += ch
        else:
            out.append([ch, ""])
    return out


def partial(word: str, at_pause: bool) -> str:
    """Keep only the marks that change how Chatterbox reads a word (tested: fewer errors than full
    tashkeel or none): shadda (sun letters after ال included), tanween, the first letter's vowel (يُ / يَ: verb form and voice), the
    vowel under a shadda, and the case ending when the word doesn't end a phrase. No sukun.
    Before a pause the last letter stays bare (the narrator stops on it), except tanween fath (غدًا)."""
    ls = letters(word)
    arabic = [i for i, (c, _) in enumerate(ls) if ARABIC_LETTER.match(c)]
    if not arabic:
        return word
    first, last = arabic[0], arabic[-1]
    bare = strip(word)
    if bare.startswith(("ال", "وال", "فال", "بال", "لل")) or bare in PARTICLES or bare[1:] in PARTICLES:
        first = -1
    for i, (c, m) in enumerate(ls):
        keep = ""
        if SHADDA in m:
            keep = SHADDA + "".join(x for x in m if x not in (SHADDA, SUKUN))
        elif any(t in m for t in TANWEEN):
            keep = "".join(x for x in m if x in TANWEEN)
        elif i == first or (i == last and not at_pause):
            keep = m.replace(SUKUN, "")
        if i == last and at_pause and TAN_FATH not in m:
            keep = keep.replace("\u064c", "").replace("\u064d", "")
            keep = SHADDA if SHADDA in keep else ""
        ls[i][1] = keep
    return "".join(c + m for c, m in ls)


def _split(text: str):
    parts = [p for p in TOKEN_RE.split(text) if p]
    words = [i for i, p in enumerate(parts) if ARABIC_LETTER.search(p) and not TOKEN_RE.fullmatch(p)]
    return parts, words


def _pause_after(parts, words, n, i) -> bool:
    nxt = next((p for p in parts[i + 1:] if not p.isspace()), None)
    return nxt is None or any(c in PAUSE for c in nxt) or n == len(words) - 1


def full(text: str) -> str:
    """Full tashkeel from the CATT model, punctuation kept."""
    parts, words = _split(strip(text))
    if not words:
        return text
    out = model().do_tashkeel(" ".join(parts[i] for i in words), verbose=False).split()
    if len(out) == len(words) and all(strip(o) == parts[i] for o, i in zip(out, words)):
        for o, i in zip(out, words):
            parts[i] = o
    else:  # model merged/split words: do them one by one (slower, still fine)
        for i in words:
            parts[i] = model().do_tashkeel(parts[i], verbose=False).strip() or parts[i]
    return "".join(parts)


def vocalize(text: str, mode: str = "partial") -> str:
    f = full(text)
    if mode == "full":
        return f
    parts, words = _split(f)
    for n, i in enumerate(words):
        parts[i] = partial(parts[i], _pause_after(parts, words, n, i))
    return "".join(parts)


def stop_word(word: str) -> str:
    """Waqf on one word: the narrator stops on a sukun. Final short vowel / tanween dam-kasr → sukun
    (جَدِيدٍ → جَدِيدْ، يَتَغَيَّرُ → يَتَغَيَّرْ), a final shadda stays alone (اسْتَمِرَّ → اسْتَمِرّ), taa marbuta read
    as ه (نَتِيجَةٍ → نَتِيجَهْ), tanween fath kept as the long ā it becomes (يَوْمًا)."""
    ls = letters(word)
    idx = [i for i, (c, _) in enumerate(ls) if ARABIC_LETTER.match(c)]
    if not idx:
        return word
    i = idx[-1]
    c, m = ls[i]
    keep = SHADDA if SHADDA in m else ""
    if c == "\u0629":                       # ة (even with tanween fath: عَظِيمَةً → عَظِيمَهْ)
        ls[i] = ["\u0647", keep + SUKUN]   # ه + sukun
    elif TAN_FATH in m:
        return word
    elif c in "اىو" and not m:             # long vowel: nothing to stop on
        return word
    else:  # shadda alone when there is one: shadda + sukun (اسْتَمِرّْ) made Chatterbox garble the word
        ls[i] = [c, keep or SUKUN]
    return "".join(a + b for a, b in ls)


def waqf_text(text: str) -> str:
    """Apply waqf to every word that ends a phrase (before … ... ، , . ؟ ! : ؛ and at the end)."""
    parts, words = _split(text)
    for n, i in enumerate(words):
        if _pause_after(parts, words, n, i):
            parts[i] = stop_word(parts[i])
    return "".join(parts)


def disagreements(mine: str) -> list[str]:
    """Letters where the script has a mark and the model puts a different one (sukun ignored)."""
    theirs = full(mine)
    out = []
    for w1, w2 in zip(mine.split(), theirs.split()):
        if strip(w1) != strip(w2):
            continue
        for (c, m1), (_, m2) in zip(letters(w1), letters(w2)):
            a = set(m1) - {SUKUN}
            if a and not a <= set(m2):
                out.append(f"**{w1}** (script) vs {w2} (model)")
                break
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?")
    ap.add_argument("--text", help="vocalize this text and print it")
    ap.add_argument("--force", action="store_true", help="redo scenes that already have tts_text")
    ap.add_argument("--full", action="store_true", help="every mark (default: partial tashkeel, tested better)")
    ap.add_argument("--check", action="store_true", help="compare existing tts_text with the model, change nothing")
    ap.add_argument("--waqf", action="store_true",
                    help="stop on a sukun before every pause in tts_text (or --text); changes only those words")
    a = ap.parse_args()
    if a.waqf and a.text:
        print(waqf_text(a.text))
        return
    if a.text:
        print(vocalize(a.text, "full" if a.full else "partial"))
        return
    if not a.project:
        ap.error("give a project or --text")
    d = project_dir(a.project)
    script = read_json(d / "script.json")
    if a.waqf:
        d = project_dir(a.project)
        script = read_json(d / "script.json")
        for sc in script["scenes"]:
            if sc.get("tts_text"):
                sc["tts_text"] = waqf_text(sc["tts_text"])
        write_json(d / "script.json", script)
        print("waqf applied to tts_text of every scene")
        return
    if a.check:
        report = []
        for s in script["scenes"]:
            mine = (s.get("tts_text") or "").strip()
            if not mine:
                report.append(f"- {s['id']}: no tts_text yet")
                continue
            report += [f"- {s['id']}: {x}" for x in disagreements(mine)]
        out = d / "tashkeel_check.md"
        out.write_text("# Tashkeel check\n\nWords where the script and the CATT model disagree. Decide each one "
                       "with the grammar (the model is often wrong on verb voice and case).\n\n"
                       + ("\n".join(report) or "No disagreements.") + "\n", encoding="utf-8")
        print(f"{len(report)} disagreements → {out}")
        return
    rows = []
    for s in script["scenes"]:
        nar = (s.get("narration") or "").strip()
        if not nar:
            continue
        if a.force or not s.get("tts_text"):
            s["tts_text"] = vocalize(nar, "full" if a.full else "partial")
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
