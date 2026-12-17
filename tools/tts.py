#!/usr/bin/env python3
"""Voice-over for a project with Chatterbox running on Google Colab (nothing runs on your PC).

1. Open colab/Chatterbox_Server.ipynb in Colab, run it, copy the https://xxxx.gradio.live link.
2. Put it in .env as CHATTERBOX_URL=... (or pass --url).
3. python tools/tts.py <project>

Per scene it writes audio/sNN.wav (cached: only changed scenes are regenerated),
then audio/voiceover.wav (all scenes + pauses, loudness-normalised) and timeline.json
(start/end of every scene in seconds) which the video composition uses for timing.

Options:
  --only s03,s05   regenerate just these scenes
  --force          ignore the cache
  --dry-run        only rebuild voiceover.wav + timeline.json from existing scene files
  --estimate       no server: silent placeholder audio timed at ~14 Arabic chars/s, so the video can
                   be built and storyboarded before the real voice exists (re-run without it later)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

from _common import ROOT, duration, ffmpeg, load_env, project_dir, read_json, write_json

SR = 48000


def scene_hash(scene: dict, voice: dict) -> str:
    ref = voice.get("reference") or ""
    ref_path = ROOT / ref if ref else None
    ref_sig = hashlib.sha1(ref_path.read_bytes()).hexdigest() if ref_path and ref_path.is_file() else ""
    key = json.dumps([scene["narration"], {k: v for k, v in voice.items() if k != "reference"}, ref_sig],
                     ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(key.encode()).hexdigest()[:16]


def connect(url: str):
    try:
        from gradio_client import Client
    except ImportError:
        sys.exit("Missing dependency: pip install -r requirements.txt")
    try:
        return Client(url, verbose=False)
    except Exception as e:
        sys.exit(f"Can't reach the Chatterbox server at {url}: {e}\n"
                 "Is the Colab notebook still running? The gradio.live link changes every session.")


def synth(client, text: str, voice: dict, ref: Path | None, seed: int | None = None, retries: int = 3) -> str:
    from gradio_client import handle_file
    args = [
        text,
        voice.get("language_id", "ar"),
        handle_file(str(ref)) if ref else None,
        float(voice.get("exaggeration", 0.5)),
        float(voice.get("cfg_weight", 0.5)),
        float(voice.get("temperature", 0.8)),
        int(voice.get("seed", 0)) if seed is None else seed,
    ]
    for attempt in range(1, retries + 1):
        try:
            return client.predict(*args, api_name="/tts")
        except Exception as e:
            if attempt == retries:
                sys.exit(f"TTS failed after {retries} tries: {e}")
            print(f"   retry {attempt} ({e})")
            time.sleep(3 * attempt)


# Chatterbox sometimes keeps "talking" after the sentence: gibberish that whisper reads as random
# words. Arabic narration runs ~12-15 chars/s, so a take far longer than the text explains is redone.
SLOW_CPS = 13.0


def too_long(text: str, seconds: float) -> bool:
    return seconds > len(text) / SLOW_CPS * 1.6 + 1.0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--url", help="gradio.live link of the Colab server (default: CHATTERBOX_URL in .env)")
    ap.add_argument("--only", help="comma-separated scene ids to regenerate")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--estimate", action="store_true", help="silent placeholder timing, no server needed")
    ap.add_argument("--cps", type=float, default=14.0, help="--estimate: characters per second")
    a = ap.parse_args()
    load_env()

    d = project_dir(a.project)
    script = read_json(d / "script.json")
    voice = script.get("voice", {})
    scenes = [s for s in script["scenes"] if s.get("narration", "").strip()]
    if not scenes:
        sys.exit("script.json has no narration yet.")
    audio = d / "audio"
    audio.mkdir(exist_ok=True)
    cache_file = audio / "cache.json"
    cache = json.loads(cache_file.read_text()) if cache_file.exists() else {}
    only = set(a.only.split(",")) if a.only else None

    ref = None
    if voice.get("reference"):
        ref = (ROOT / voice["reference"]) if not Path(voice["reference"]).is_absolute() else Path(voice["reference"])
        if not ref.is_file():
            print(f"Note: reference voice {voice['reference']} not found, using Chatterbox's default voice.")
            ref = None

    todo = []
    for s in scenes:
        h = scene_hash(s, voice)
        out = audio / f"{s['id']}.wav"
        stale = a.force or not out.exists() or cache.get(s["id"]) != h
        if (only and s["id"] in only) or (not only and stale):
            todo.append((s, h, out))

    if a.estimate:
        for s in scenes:
            out = audio / f"{s['id']}.wav"
            dur = max(len(s["narration"].strip()) / a.cps, 0.6)
            ffmpeg("-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{dur:.3f}", "-c:a", "pcm_s16le", str(out))
            cache[s["id"]] = "estimate"  # never matches a real hash: the real voice replaces it
        cache_file.write_text(json.dumps(cache, indent=2))
        print(f"Placeholder (silent) timing for {len(scenes)} scenes at {a.cps} chars/s.")
    elif todo and not a.dry_run:
        url = a.url or os.environ.get("CHATTERBOX_URL")
        if not url:
            sys.exit("No server link. Run colab/Chatterbox_Server.ipynb and set CHATTERBOX_URL in .env or pass --url.")
        client = connect(url)
        for i, (s, h, out) in enumerate(todo, 1):
            print(f"[{i}/{len(todo)}] {s['id']}: {s['narration'][:60]}...")
            text = s["narration"].strip()
            base_seed = int(voice.get("seed", 0))
            best = None  # (seconds, file)
            for take in range(3):
                seed = base_seed + take if base_seed else 0
                tmp = synth(client, text, voice, ref, seed=seed)
                # Normalise format: 48 kHz mono 16-bit, trim leading/trailing silence
                cand = audio / f"_{s['id']}_take{take}.wav"
                ffmpeg("-i", str(tmp), "-af",
                       "silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
                       "silenceremove=start_periods=1:start_threshold=-50dB,areverse",
                       "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(cand))
                sec = duration(cand)
                if best is None or sec < best[0]:
                    best = (sec, cand)
                if not too_long(text, sec):
                    break
                print(f"   take {take + 1}: {sec:.1f}s is too long for this text (Chatterbox kept talking), retrying")
            else:
                print(f"   ⚠ {s['id']}: every take ran long; kept the shortest ({best[0]:.1f}s). Listen to it, "
                      "or split the sentence / change the seed in script.json.")
            shutil.move(str(best[1]), out)
            for f in audio.glob(f"_{s['id']}_take*.wav"):
                f.unlink()
            cache[s["id"]] = h
            cache_file.write_text(json.dumps(cache, indent=2))
    elif not todo:
        print("All scenes up to date.")

    # Build the timeline and the full voice-over
    missing = [s["id"] for s in scenes if not (audio / f"{s['id']}.wav").exists()]
    if missing:
        sys.exit(f"Missing audio for scenes {missing}; run without --dry-run.")
    timeline, t, parts = [], 0.0, []
    lead_in = float(script.get("lead_in", 0.3))
    silence_dir = audio / "_silence"
    silence_dir.mkdir(exist_ok=True)

    def silence(sec: float) -> Path:
        p = silence_dir / f"{int(round(sec * 1000))}ms.wav"
        if not p.exists():
            ffmpeg("-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{sec:.3f}", "-c:a", "pcm_s16le", str(p))
        return p

    if lead_in > 0:
        parts.append(silence(lead_in))
        t = lead_in
    for s in scenes:
        f = audio / f"{s['id']}.wav"
        dur = duration(f)
        pause = float(s.get("pause_after", 0.35))
        timeline.append({
            "id": s["id"], "start": round(t, 3), "speech_end": round(t + dur, 3), "end": round(t + dur + pause, 3),
            "duration": round(dur + pause, 3), "narration": s["narration"],
            "on_screen_text": s.get("on_screen_text", ""), "visual": s.get("visual", ""),
            "media": s.get("media", []), "audio": f"audio/{s['id']}.wav",
        })
        parts.append(f)
        if pause > 0:
            parts.append(silence(pause))
        t += dur + pause

    lst = audio / "_concat.txt"
    lst.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in parts), encoding="utf-8")
    raw = audio / "_voiceover_raw.wav"
    ffmpeg("-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le", str(raw))
    if a.estimate:
        shutil.copy(raw, audio / "voiceover.wav")
    else:
        ffmpeg("-i", str(raw), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1",
               "-c:a", "pcm_s16le", str(audio / "voiceover.wav"))
    raw.unlink(missing_ok=True)
    total = round(duration(audio / "voiceover.wav"), 3)
    write_json(d / "timeline.json", {"total": total, "placeholder_voice": bool(a.estimate), "width": script.get("width"), "height": script.get("height"),
                                     "voiceover": "audio/voiceover.wav", "scenes": timeline})
    print(f"voiceover.wav: {total:.1f}s, {len(timeline)} scenes → timeline.json")


if __name__ == "__main__":
    main()
