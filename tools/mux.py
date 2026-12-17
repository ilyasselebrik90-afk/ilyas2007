#!/usr/bin/env python3
"""Put the final audio on a rendered video: voice-over + background music (auto-ducked under the voice).

  python tools/mux.py <project> --video <rendered.mp4> [--music assets/music.mp3] [--music-volume 0.12]

Music defaults to script.json → music.file / music.volume. Output: <project>/renders/<title or slug>_final.mp4
Use this when the composition was rendered without audio; if the composition already
plays the voice-over, don't run it (you would hear the voice twice).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from _common import duration, ffmpeg, project_dir, read_json


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--video", required=True)
    ap.add_argument("--music")
    ap.add_argument("--music-volume", type=float)
    ap.add_argument("--out")
    a = ap.parse_args()

    d = project_dir(a.project)
    script = read_json(d / "script.json")
    vo = d / "audio" / "voiceover.wav"
    if not vo.exists():
        sys.exit("No audio/voiceover.wav: run tools/tts.py first.")
    video = Path(a.video) if Path(a.video).is_absolute() or Path(a.video).exists() else d / a.video
    music_cfg = script.get("music") or {}
    music = a.music or music_cfg.get("file")
    music = (d / music) if music and not Path(music).is_absolute() else (Path(music) if music else None)
    vol = a.music_volume if a.music_volume is not None else float(music_cfg.get("volume", 0.12))
    out = Path(a.out) if a.out else d / "renders" / f"{re.sub(r'[^A-Za-z0-9]+', '-', d.name)}_final.mp4"
    out.parent.mkdir(exist_ok=True)
    total = max(duration(video), duration(vo))

    if music and music.exists():
        # Loop the music, lower it, duck it under the voice, fade it out at the end
        fade_start = max(total - 2, 0)
        filt = (f"[2:a]aloop=loop=-1:size=2e9,atrim=0:{total:.3f},volume={vol},"
                f"afade=t=out:st={fade_start:.3f}:d=2[m];"
                f"[1:a]asplit=2[v][vs];"
                f"[m][vs]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
                f"[v][md]amix=inputs=2:duration=longest:normalize=0[a]")
        ffmpeg("-i", str(video), "-i", str(vo), "-i", str(music), "-filter_complex", filt,
               "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
               "-t", f"{total:.3f}", str(out))
    else:
        if music:
            print(f"Note: music file {music} not found, voice only.")
        ffmpeg("-i", str(video), "-i", str(vo), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
               "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", str(out))
    print(f"→ {out}")


if __name__ == "__main__":
    main()
