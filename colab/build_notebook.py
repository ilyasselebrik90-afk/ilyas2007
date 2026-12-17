#!/usr/bin/env python3
"""Rebuild colab/Chatterbox_Server.ipynb from colab/server_app.py (run after editing server_app.py)."""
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
