#!/usr/bin/env python3
"""3D kinetic typography with Blender (free, open source): extruded, beveled, lit 3D words that
animate in, rendered with a transparent background to drop into a HyperFrames scene.

  python tools/blender3d.py "النجاح يبدأ الآن" --out projects/<p>/assets/title3d.webm --preset pop --highlight "الآن"
  python tools/blender3d.py "BIG IDEA" --out .../t.webm --preset orbit --format landscape --color "#ffffff" --accent "#ff4d4d"
  python tools/blender3d.py "سطر أول|سطر ثاني" --out .../t.webm --still 1.5     # preview one frame as PNG first

Presets: pop (scale + twist with overshoot), flip (cards flip up), slam (drop from the camera, squash),
         rise (rise and stand up), orbit (static words, camera orbits)
Output: .webm (VP9 with alpha, plays in HyperFrames over anything), .mov (ProRes 4444 with alpha,
        for other editors), .mp4 (no alpha: add --bg "#101820"), or a folder of PNG frames.
Arabic: Blender can't join Arabic letters itself, so this tool shapes each word with HarfBuzz
(the engine browsers use) and builds the letters as 3D curves: correct joining with ANY font.
Words animate one by one, never letter by letter.
Needs Blender 4.2+ installed (https://www.blender.org/download/). Set BLENDER_PATH if it's not found.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from _common import ROOT, ffmpeg

SIZES = {"portrait": (1080, 1920), "landscape": (1920, 1080), "square": (1080, 1080)}
ARABIC = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")


def find_blender() -> str | None:
    if os.environ.get("BLENDER_PATH"):
        return os.environ["BLENDER_PATH"]
    exe = shutil.which("blender")
    if exe:
        return exe
    candidates = []
    if platform.system() == "Windows":
        base = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Blender Foundation"
        candidates = sorted(base.glob("Blender*/blender.exe"), reverse=True)
    elif platform.system() == "Darwin":
        candidates = [Path("/Applications/Blender.app/Contents/MacOS/Blender")]
    return next((str(c) for c in candidates if Path(c).exists()), None)


class _Outline:
    """fontTools pen → closed bezier contours as Blender points [x, y, hlx, hly, hrx, hry]."""

    def __new__(cls, *a, **k):
        from fontTools.pens.basePen import BasePen

        class Pen(BasePen):
            def __init__(self, glyphset, dx, scale):
                super().__init__(glyphset)
                self.dx, self.k, self.contours, self.cur = dx, scale, [], None

            def _p(self, pt):
                return ((pt[0] + self.dx) * self.k, pt[1] * self.k)

            def _moveTo(self, pt):
                p = self._p(pt)
                self.cur = [[p, p, p]]  # [point, handle_left, handle_right]

            def _lineTo(self, pt):
                p0 = self.cur[-1][0]
                p = self._p(pt)
                self.cur[-1][2] = (p0[0] + (p[0] - p0[0]) / 3, p0[1] + (p[1] - p0[1]) / 3)
                self.cur.append([p, (p0[0] + 2 * (p[0] - p0[0]) / 3, p0[1] + 2 * (p[1] - p0[1]) / 3), p])

            def _curveToOne(self, c1, c2, pt):
                self.cur[-1][2] = self._p(c1)
                self.cur.append([self._p(pt), self._p(c2), self._p(pt)])

            def _qCurveToOne(self, q, pt):
                p0 = self.cur[-1][0]
                q, p = self._p(q), self._p(pt)
                self.cur[-1][2] = (p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1]))
                self.cur.append([p, (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1])), p])

            def _closePath(self):
                c = self.cur
                if len(c) > 1 and abs(c[-1][0][0] - c[0][0][0]) < 1e-9 and abs(c[-1][0][1] - c[0][0][1]) < 1e-9:
                    c[0][1] = c[-1][1]  # last point duplicates the first: merge
                    c.pop()
                if len(c) > 2:
                    self.contours.append([[*pt, *hl, *hr] for pt, hl, hr in c])
                self.cur = None

            _endPath = _closePath

        return Pen(*a, **k)


def outline(word: str, font_path: str) -> dict:
    """Shape a word with HarfBuzz (real Arabic joining, ligatures, any font) and return its glyph
    outlines in em units, laid out left to right in visual order, plus its width."""
    try:
        import uharfbuzz as hb
        from fontTools.ttLib import TTFont
    except ImportError:
        sys.exit("pip install -r requirements.txt  (uharfbuzz, fonttools)")
    cache = outline.__dict__.setdefault("fonts", {})
    if font_path not in cache:
        tt = TTFont(font_path)
        face = hb.Face(hb.Blob.from_file_path(font_path))
        cache[font_path] = (tt, tt.getGlyphSet(), hb.Font(face), tt["head"].unitsPerEm)
    tt, gs, font, upem = cache[font_path]
    buf = hb.Buffer()
    buf.add_str(word)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"liga": True, "kern": True})
    order = tt.getGlyphOrder()
    x, contours = 0, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = _Outline(gs, x + pos.x_offset, 1 / upem)
        gs[order[info.codepoint]].draw(pen)
        contours += pen.contours
        x += pos.x_advance
    return {"contours": contours, "width": x / upem}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", help="use | for a new line")
    ap.add_argument("--out", required=True, help=".webm / .mov / .mp4 file, or a folder for PNG frames")
    ap.add_argument("--preset", choices=["pop", "flip", "slam", "rise", "orbit"], default="pop")
    ap.add_argument("--format", choices=SIZES, default="portrait")
    ap.add_argument("--seconds", type=float, default=3.0)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--font", help="TTF/OTF (default: Tajawal ExtraBold from templates/fonts)")
    ap.add_argument("--color", default="#ffffff")
    ap.add_argument("--accent", default="#ffcc00")
    ap.add_argument("--highlight", help="word(s) drawn in the accent colour, comma-separated")
    ap.add_argument("--metallic", type=float, default=0.0)
    ap.add_argument("--glow", type=float, default=0.0, help="emission strength (0 = none, 0.5 = soft neon)")
    ap.add_argument("--extrude", type=float, default=0.18, help="depth relative to text size")
    ap.add_argument("--angle", type=float, default=18, help="camera angle from the front, degrees (0 = flat)")
    ap.add_argument("--bevel", type=float, default=0.012)
    ap.add_argument("--stagger", type=float, default=0.12, help="seconds between words")
    ap.add_argument("--intro", type=float, default=0.6, help="seconds each word takes to land")
    ap.add_argument("--bg", help="solid background colour (default: transparent)")
    ap.add_argument("--engine", choices=["eevee", "cycles"], default="eevee",
                    help="eevee = fast (needs a GPU); cycles = slower, works everywhere")
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--gpu", action="store_true", help="cycles on the GPU")
    ap.add_argument("--dof", action="store_true", help="depth of field")
    ap.add_argument("--margin", type=float, default=1.2, help="frame padding around the text")
    ap.add_argument("--draft", action="store_true", help="half resolution, few samples: fast check of the motion")
    ap.add_argument("--still", type=float, help="render only this second to <out>.png (quick preview)")
    ap.add_argument("--keep-blend", action="store_true", help="also save the .blend to tweak by hand")
    ap.add_argument("--blender", help="path to the Blender executable")
    a = ap.parse_args()

    blender = a.blender or find_blender()
    if not blender:
        sys.exit("Blender not found. Install it from https://www.blender.org/download/ (or winget install "
                 "BlenderFoundation.Blender) or set BLENDER_PATH.")
    w, h = SIZES[a.format]
    hl = {x.strip() for x in (a.highlight or "").split(",") if x.strip()}
    raw_lines = [l.strip() for l in a.text.split("|") if l.strip()]
    rtl = bool(ARABIC.search(a.text))
    font = str(Path(a.font or ROOT / "templates" / "fonts" / "Tajawal-ExtraBold.ttf").resolve())
    lines = [[{**outline(word, font), "accent": word.strip("،.!؟?") in hl} for word in line.split()]
             for line in raw_lines]

    out = Path(a.out)
    tmp = Path(tempfile.mkdtemp(prefix="text3d_"))
    frames_dir = out if not out.suffix else tmp / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    job = {
        "width": w, "height": h, "fps": a.fps, "seconds": a.seconds, "preset": a.preset,
        "lines": lines, "rtl": rtl, "size": 1.0, "color": a.color, "accent": a.accent,
        "metallic": a.metallic, "glow": a.glow, "extrude": a.extrude, "bevel": a.bevel,
        "stagger": a.stagger, "intro": a.intro, "transparent": not a.bg, "background": a.bg or "#0e1116",
        "engine": a.engine, "samples": 4 if a.draft else a.samples, "gpu": a.gpu, "dof": a.dof, "margin": a.margin, "angle": a.angle,
        "out": str(frames_dir), "still": a.still, "pct": 50 if a.draft else 100,
        "blend": str(out.with_suffix(".blend")) if a.keep_blend else None,
    }
    job_file = tmp / "job.json"
    job_file.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
    script = Path(__file__).with_name("blender") / "text3d.py"
    cmd = [blender, "-b", "--factory-startup", "-P", str(script), "--", str(job_file)]
    if blender.endswith(".py") or "python" in Path(blender).name:  # bpy-as-a-module (testing)
        cmd = [blender, str(script), "--", str(job_file)]
    print(f"Rendering {len(sum(lines, []))} words, {a.preset}, {w}x{h}, {a.seconds}s with {a.engine}…")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or "TEXT3D_DONE" not in r.stdout:
        tail = "\n".join((r.stdout + r.stderr).splitlines()[-25:])
        hint = "\nNo GPU / EEVEE failed? Retry with --engine cycles." if a.engine == "eevee" else ""
        sys.exit(f"Blender failed:\n{tail}{hint}")

    if a.still is not None:
        dest = out.with_suffix(".png") if out.suffix else out / "still.png"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(frames_dir / "still.png"), dest)
        print(f"saved {dest}")
    elif out.suffix:
        out.parent.mkdir(parents=True, exist_ok=True)
        src = str(frames_dir / "frame_%04d.png")
        ext = out.suffix.lower()
        if ext == ".webm":
            ffmpeg("-framerate", str(a.fps), "-i", src, "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
                   "-b:v", "0", "-crf", "28", "-row-mt", "1", "-auto-alt-ref", "0", str(out))
        elif ext == ".mov":
            ffmpeg("-framerate", str(a.fps), "-i", src, "-c:v", "prores_ks", "-profile:v", "4444",
                   "-pix_fmt", "yuva444p10le", str(out))
        else:
            ffmpeg("-framerate", str(a.fps), "-i", src, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out))
        print(f"saved {out}")
    else:
        print(f"saved frames in {frames_dir}")
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
