#!/usr/bin/env python3
"""Voice-over for a project: Microsoft neural voices (default: ar-SA-HamedNeural, the user's pick
for documentaries) or Chatterbox running on Google Colab (voice cloning). Nothing heavy runs on your PC.

Engine = script.json → voice.engine ("microsoft" or "chatterbox"), or --engine.
  microsoft:  needs internet only (edge-tts). voice.voice_name, voice.rate ("-8%"), voice.pitch ("+0Hz").
  chatterbox: steps 1-3 below.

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
  --no-verify      skip the Whisper check (by default each scene is transcribed and redone, up to
                   3 tries, if >15% of its words don't match: needs requirements-optional.txt)
  --tries 5 --max-wer 0   best quality: up to 5 takes per scene, stop only at a perfect one
  --engine microsoft|chatterbox   override voice.engine
  --estimate       no server: silent placeholder audio timed at ~14 Arabic chars/s, so the video can
                   be built and storyboarded before the real voice exists (re-run without it later)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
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
    key = json.dumps([scene.get("tts_text") or scene["narration"], {k: v for k, v in voice.items() if k != "reference"}, ref_sig],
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


# ---------- Emotions: script.json → scene "emotion": joy | anger | calm | sad | neutral ----------
# Microsoft's Arabic voices have no emotion styles, so an emotion is speed + pitch + loudness
# (tested Dec 2026 on Hamed: joy lifts pitch 137 → 165 Hz, anger +2.5 dB, calm −3.5 dB and slower).
# Chatterbox gets a mild exaggeration change (above ~0.8 it breaks words). A scene's own "voice"
# block still wins over the preset. For a real silence, give the scene before it pause_after 1.2-1.5.
EMOTIONS = {
    "microsoft": {
        "joy": {"rate": "+14%", "pitch": "+25Hz", "volume": "+0%"},
        "anger": {"rate": "+5%", "pitch": "+6Hz", "volume": "+35%"},
        "calm": {"rate": "-28%", "pitch": "-15Hz", "volume": "-35%"},
        "sad": {"rate": "-18%", "pitch": "-10Hz", "volume": "-20%"},
        "neutral": {},
    },
    "chatterbox": {
        "joy": {"exaggeration": 0.65, "temperature": 0.85},
        "anger": {"exaggeration": 0.7},
        "calm": {"exaggeration": 0.35, "tempo": 0.92},
        "sad": {"exaggeration": 0.4, "tempo": 0.94},
        "neutral": {},
    },
}


def scene_voice(voice: dict, scene: dict) -> dict:
    emo = (scene.get("emotion") or "neutral").strip().lower()
    presets = EMOTIONS.get(voice.get("engine", "chatterbox"), {})
    if emo not in presets:
        print(f"   note: unknown emotion «{emo}» in {scene.get('id')}, use one of {sorted(presets)}")
    return {**voice, **presets.get(emo, {}), **scene.get("voice", {})}


# ---------- Microsoft neural voices (the free voices crikk.com and Edge "Read aloud" use) ----------
MS_VOICE = "ar-SA-HamedNeural"


def ms_synth(text: str, voice: dict, out_mp3: Path, retries: int = 3) -> None:
    import asyncio
    import ssl
    try:
        import edge_tts
        import edge_tts.communicate as ec
        import edge_tts.network as en
    except ImportError:
        sys.exit("pip install edge-tts   (the Microsoft voices need it)")
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    if ca and Path(ca).is_file():  # behind a TLS proxy: edge-tts only trusts certifi
        ctx = ssl.create_default_context(cafile=ca)
        for m in (en, ec):
            if hasattr(m, "SSL_CTX"):
                m.SSL_CTX = ctx
    name = voice.get("voice_name") or MS_VOICE
    kw = {"rate": voice.get("rate", "-8%"), "pitch": voice.get("pitch", "+0Hz"), "volume": voice.get("volume", "+0%")}
    for attempt in range(1, retries + 1):
        try:
            asyncio.run(edge_tts.Communicate(text, name, **kw).save(str(out_mp3)))
            if out_mp3.exists() and out_mp3.stat().st_size > 1000:
                return
            raise RuntimeError("empty audio")
        except Exception as e:
            if attempt == retries:
                sys.exit(f"Microsoft TTS failed after {retries} tries: {e}")
            print(f"   retry {attempt} ({e})")
            time.sleep(3 * attempt)


def ms_scene(sid: str, text: str, voice: dict, audio: Path, out: Path) -> None:
    """Whole scene in one call: Microsoft phrases naturally and keeps the intonation across commas."""
    tmp = audio / f"_{sid}_ms.mp3"
    ms_synth(text, voice, tmp)
    ffmpeg("-i", str(tmp), "-af",
           "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
           "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse",
           "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out))
    tmp.unlink(missing_ok=True)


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
    return seconds > len(text) / SLOW_CPS * 1.6 + 1.6  # +1.6 s: short phrases (اسمعني جيِّدًا) need room


_whisper = None
H_RE = re.compile("[\u064b-\u0652\u0670\u0640]")


def _words(t: str) -> list[str]:
    t = H_RE.sub("", t)
    t = re.sub("[إأآ]", "ا", t).replace("ة", "ه").replace("ى", "ي")
    return re.sub(r"[^\u0621-\u064a\w ]", " ", t).split()


def _wer(ref: list[str], hyp: list[str]) -> float:
    d = list(range(len(hyp) + 1))
    for i, x in enumerate(ref, 1):
        prev, d[0] = d[0], i
        for j, y in enumerate(hyp, 1):
            prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (x != y))
    return d[-1] / max(len(ref), 1)


def heard(path: Path, text: str, lang: str) -> float | None:
    """Word error rate of a take, by Whisper (faster-whisper, optional). None = can't check."""
    global _whisper
    if _whisper is None:
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            _whisper = False
            print("   (pip install -r requirements-optional.txt to let Whisper check every take)")
            return None
        _whisper = WhisperModel(os.environ.get("WHISPER_MODEL", "large-v3-turbo"), device="auto", compute_type="int8")
    if _whisper is False:
        return None
    import subprocess

    import numpy as np  # comes with faster-whisper
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout  # our own decode: no PyAV version issues
    segs, _ = _whisper.transcribe(np.frombuffer(pcm, np.float32), language=lang, beam_size=5)
    ref, hyp = _words(text), _words(" ".join(x.text for x in segs))
    if any(w.isdigit() for w in hyp):  # Whisper writes "859" for ثمانمئة وتسعة وخمسين: compare without numbers
        hyp = [w for w in hyp if not w.isdigit()]
        ref = [w for w in ref if not NUM_RE.match(w)]
    return _wer(ref, hyp)


# Arabic number words (with و / ل prefixes and dual/plural forms), dropped when Whisper wrote digits
NUM_RE = re.compile(r"^[ول]?(واحد|احد|اثن|ثلاث|اربع|خمس|ست|سبع|ثمان|تسع|عشر|مئ|ماي|مائ|الف|الاف|مليون|ملاي|"
                    r"مليار)\w*$")


def split_phrases(text: str, voice: dict) -> list[tuple[str, float]]:
    """Cut narration at its punctuation, like a narrator breathes: (phrase, pause after it).
    Short phrases sound better and Chatterbox rambles less on them. Single-word fragments are
    joined to the next phrase so they keep their intonation."""
    if not voice.get("split_phrases", True):
        return [(text, 0.0)]
    comma, stop = float(voice.get("comma_pause", 0.2)), float(voice.get("sentence_pause", 0.35))
    ell = float(voice.get("ellipsis_pause", 0.3))  # "..." = a deliberate silence, still short
    raw = [p.strip() for p in re.findall(r"[^.،,؟?!؛;:…]+[.،,؟?!؛;:…]*", text) if p.strip()]
    out: list[list] = []
    carry = ""
    for p in raw:
        p = f"{carry} {p}".strip() if carry else p
        if len(p.split()) < 2 and p is not raw[-1]:
            carry = p
            continue
        carry = ""
        pause = ell if p.endswith(("...", "…")) else comma if p[-1] in "،,؛;:" else stop
        out.append([p, pause])
    if carry:
        if out:
            out[-1][0] += " " + carry
        else:
            out.append([carry, stop])
    if out:
        out[-1][1] = 0.0  # the scene's own pause_after follows
    return [(p, x) for p, x in out]


def silence(folder: Path, sec: float) -> Path:
    folder.mkdir(exist_ok=True)
    p = folder / f"{int(round(sec * 1000))}ms.wav"
    if not p.exists():
        ffmpeg("-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono", "-t", f"{sec:.3f}", "-c:a", "pcm_s16le", str(p))
    return p


def make_scene(client, sid: str, text: str, voice: dict, ref: Path | None, audio: Path, out: Path,
               seed_shift: int = 0) -> None:
    """Voice one scene phrase by phrase (retrying takes that run on), with pauses, into `out`."""
    base_seed = int(voice.get("seed", 0))
    pieces = []
    for k, (phrase, pause) in enumerate(split_phrases(text, voice)):
        best = None  # (seconds, file)
        for take in range(3):
            seed = base_seed + seed_shift + take if base_seed else 0
            tmp = synth(client, phrase, voice, ref, seed=seed)
            # 48 kHz mono 16-bit, trim the ends, and squeeze gaps between words (≥0.18 s under -45 dB) to 0.08 s: Chatterbox
            # leaves 0.2-0.4 s holes mid-phrase that sound like stuttering. Real pauses are added
            # after each phrase from its punctuation (comma_pause / sentence_pause). Shorter gaps
            # (0.12 s) are left alone: squeezing them ate a weak consonant (جذر was heard جتر).
            cand = audio / f"_{sid}_p{k}_take{take}.wav"
            ffmpeg("-i", str(tmp), "-af",
                   "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
                   "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
                   "silenceremove=stop_periods=-1:stop_duration=0.18:stop_threshold=-45dB:stop_silence=0.08",
                   "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(cand))
            sec = duration(cand)
            if best is None or sec < best[0]:
                best = (sec, cand)
            if not too_long(phrase, sec):
                break
            print(f"   take {take + 1} of «{phrase[:30]}»: {sec:.1f}s, too long (Chatterbox kept talking), retrying")
        pieces.append(best[1])
        if pause > 0:
            pieces.append(silence(audio / "_silence", pause))
    lst = audio / f"_{sid}_parts.txt"
    lst.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in pieces), encoding="utf-8")
    tempo, semis = float(voice.get("tempo", 1.0)), float(voice.get("pitch_semitones", 0.0))
    if tempo != 1.0 or semis != 0.0:  # slower / deeper delivery, formants kept so it stays natural
        joined = audio / f"_{sid}_joined.wav"
        ffmpeg("-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le", str(joined))
        ffmpeg("-i", str(joined), "-af",
               f"rubberband=tempo={tempo}:pitch={2 ** (semis / 12):.4f}:formant=preserved:pitchq=quality",
               "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out))
        joined.unlink()
    else:
        ffmpeg("-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le", str(out))
    lst.unlink()
    for f in audio.glob(f"_{sid}_p*_take*.wav"):
        f.unlink()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--url", help="gradio.live link of the Colab server (default: CHATTERBOX_URL in .env)")
    ap.add_argument("--only", help="comma-separated scene ids to regenerate")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-verify", dest="verify", action="store_false",
                    help="don't let Whisper check each scene (on when faster-whisper is installed)")
    ap.add_argument("--tries", type=int, default=3, help="Whisper check: takes per scene at most (default 3)")
    ap.add_argument("--max-wer", type=float, default=0.15,
                    help="Whisper check: share of wrong words accepted (default 0.15; 0 = keep trying for a perfect take)")
    ap.add_argument("--engine", choices=["microsoft", "chatterbox"], help="override voice.engine")
    ap.add_argument("--estimate", action="store_true", help="silent placeholder timing, no server needed")
    ap.add_argument("--cps", type=float, default=14.0, help="--estimate: characters per second")
    a = ap.parse_args()
    load_env()

    d = project_dir(a.project)
    script = read_json(d / "script.json")
    voice = script.get("voice", {})
    if a.engine:
        voice = {**voice, "engine": a.engine}
    engine = voice.get("engine", "chatterbox")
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
        h = scene_hash(s, scene_voice(voice, s))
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
        client = None
        if engine == "chatterbox":
            url = a.url or os.environ.get("CHATTERBOX_URL")
            if not url:
                sys.exit("No server link. Run colab/Chatterbox_Server.ipynb and set CHATTERBOX_URL in .env or pass --url.")
            client = connect(url)
        for i, (s, h, out) in enumerate(todo, 1):
            print(f"[{i}/{len(todo)}] {s['id']}: {s['narration'][:60]}...")
            text = (s.get("tts_text") or s["narration"]).strip()
            best = None  # (wer, file)
            # Microsoft gives the same audio for the same text: one take, the check only reports
            for attempt in range(a.tries if a.verify and engine == "chatterbox" else 1):
                cand = audio / f"_{s['id']}_try{attempt}.wav"
                sv = scene_voice(voice, s)  # emotion preset + the scene's own voice overrides
                if engine == "microsoft":
                    ms_scene(s["id"], text, sv, audio, cand)
                else:
                    make_scene(client, s["id"], text, sv, ref, audio, cand, seed_shift=attempt * 10)
                # Whisper checks the whole scene (on 1-2 s phrases alone it is unreliable)
                wer = heard(cand, text, voice.get("language_id", "ar")) if a.verify else None
                if best is None or (wer or 0) < best[0]:
                    best = (wer or 0, cand)
                if wer is None or wer <= a.max_wer:
                    break
                if engine == "microsoft":
                    print(f"   ⚠ {s['id']}: Whisper heard {wer:.0%} of the words wrong. Listen; adjust the tashkeel or wording.")
                    break
                print(f"   try {attempt + 1}: Whisper heard {wer:.0%} of the words wrong, redoing the scene")
            else:
                print(f"   ⚠ {s['id']}: best take still has {best[0]:.0%} unclear words. Listen to it; "
                      "reword / lighten the tashkeel of the bad word, or change voice.seed.")
            shutil.move(str(best[1]), out)
            for f in audio.glob(f"_{s['id']}_try*.wav"):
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

    if lead_in > 0:
        parts.append(silence(silence_dir, lead_in))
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
            parts.append(silence(silence_dir, pause))
        t += dur + pause

    lst = audio / "_concat.txt"
    lst.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in parts), encoding="utf-8")
    raw = audio / "_voiceover_raw.wav"
    ffmpeg("-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "pcm_s16le", str(raw))
    if a.estimate:
        shutil.copy(raw, audio / "voiceover.wav")
    else:  # LRA 20: keep the loud (anger) and quiet (calm) scenes apart
        ffmpeg("-i", str(raw), "-af", "loudnorm=I=-16:TP=-1.5:LRA=20", "-ar", str(SR), "-ac", "1",
               "-c:a", "pcm_s16le", str(audio / "voiceover.wav"))
    raw.unlink(missing_ok=True)
    total = round(duration(audio / "voiceover.wav"), 3)
    write_json(d / "timeline.json", {"total": total, "placeholder_voice": bool(a.estimate), "width": script.get("width"), "height": script.get("height"),
                                     "voiceover": "audio/voiceover.wav", "scenes": timeline})
    print(f"voiceover.wav: {total:.1f}s, {len(timeline)} scenes → timeline.json")


if __name__ == "__main__":
    main()
