#!/usr/bin/env python3
"""Rebuild the Colab notebooks from their .py sources (run after editing server_app.py or visuals_app.py):
colab/Chatterbox_Server.ipynb  <- server_app.py
colab/Visuals_Server.ipynb     <- visuals_app.py
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
server = (HERE / "server_app.py").read_text(encoding="utf-8")


def md(s):
    return {"cell_type": "markdown", "metadata": {}, "source": s.strip("\n")}


def code(s):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s.strip("\n")}


cells = [
    md("""
# 🎙️ Chatterbox TTS server (video-factory)

Runs [Chatterbox](https://github.com/resemble-ai/chatterbox) on Colab's free GPU and gives your PC a link,
so `tools/tts.py` makes the voice-over without anything heavy on your computer.

1. **Runtime → Change runtime type → T4 GPU**
2. Run **Step 1**. The session restarts by itself at the end (normal).
3. Run **Step 2**. Copy the `CHATTERBOX_URL=...` line it prints into the `.env` file of the repo.
4. Keep this tab open while you make videos. Free Colab stops after a while idle; just run Step 2 again (new link).
"""),
    code("""
# @title Step 1: Install (restarts the session when done)
!pip install -q chatterbox-tts
import os
print("Installed. Restarting... then run Step 2.")
os.kill(os.getpid(), 9)
"""),
    code("""
# @title Step 2: Load the model and start the server
# @markdown **Multilingual**: 23 languages incl. Arabic (default). **Standard**: English only, a bit more expressive.
MODEL = "Multilingual"  # @param ["Multilingual", "Standard"]
SHARE = True  # public gradio.live link so your PC can reach Colab

import torch
device = "cuda" if torch.cuda.is_available() else "cpu"
if device == "cpu":
    print("⚠️ No GPU: Runtime → Change runtime type → T4 GPU, then run Step 2 again.")
if MODEL == "Multilingual":
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    model = ChatterboxMultilingualTTS.from_pretrained(device=device)
else:
    from chatterbox.tts import ChatterboxTTS
    model = ChatterboxTTS.from_pretrained(device=device)
print(f"Loaded {MODEL} on {device}")

""" + server),
    md("""
### Tips
- The link works only while this tab runs. New session = new link: update `.env`.
- Test it in the browser first: open the link, type a sentence, press **Generate**.
- Arabic quality: short sentences, full punctuation, numbers written as words, diacritics (تشكيل) on ambiguous words.
- Voice cloning: put a clean ~10 s WAV in the repo's `voices/` folder; `script.json → voice.reference` points to it.
"""),
]
nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "T4"},
      "kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 0}
(HERE / "Chatterbox_Server.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("wrote colab/Chatterbox_Server.ipynb")

visuals = (HERE / "visuals_app.py").read_text(encoding="utf-8")
vcells = [
    md("""
# 🖼️ Visuals server (video-factory): AI images, upscaling, AI video clips

Runs open models on Colab's free GPU and gives your PC a link for `tools/gen_image.py` and `tools/gen_video.py`.

| Mode | Model | License | Speed on a free T4 (rough) |
|---|---|---|---|
| **Images** | FLUX.1-schnell (4-bit) + Real-ESRGAN x4 upscaler | Apache-2.0 / BSD-3 | tens of seconds per 1024px image |
| **Video** | Wan 2.1 text-to-video 1.3B + upscaler | Apache-2.0 | several minutes per 3 s clip at 832x480 |

1. **Runtime → Change runtime type → T4 GPU** (Video mode: a better GPU helps a lot).
2. Run **Step 1**, then **Step 2** with the mode you need (one at a time: the GPU can't hold both).
3. Copy the printed `VISUALS_URL=...` line into the repo's `.env`. Keep the tab open.

First run downloads the model (FLUX ≈ 25 GB, Wan ≈ 15 GB): it takes a while.
"""),
    code("""
# @title Step 1: Install
!pip install -q -U diffusers transformers accelerate bitsandbytes spandrel sentencepiece protobuf ftfy gradio
print("Installed. Run Step 2.")
"""),
    code("""
# @title Step 2: Load the models and start the server
MODE = "Images"  # @param ["Images", "Video"]
SHARE = True

""" + visuals),
    md("""
### Tips
- Images: describe subject, setting, light, camera and style; no text in images (we add text in HyperFrames).
- Video: one simple motion per clip ("slow drone shot over…"), 3 s clips, then upscale or use as background.
- Out of memory: Runtime → Restart session, run Step 2 again; lower width/height or frames.
"""),
]
nb["cells"] = vcells
(HERE / "Visuals_Server.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("wrote colab/Visuals_Server.ipynb")
