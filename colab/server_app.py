# Chatterbox TTS server for Google Colab.
# This exact code is embedded in Chatterbox_Server.ipynb (built by colab/build_notebook.py).
# It needs a global `model` (ChatterboxMultilingualTTS or ChatterboxTTS) before it runs.
import os
import random
import re
import tempfile

import gradio as gr
import numpy as np
import torch
import torchaudio as ta

LANGS = ["ar", "da", "de", "el", "en", "es", "fi", "fr", "he", "hi", "it", "ja", "ko", "ms",
         "nl", "no", "pl", "pt", "ru", "sv", "sw", "tr", "zh"]
IS_MULTI = type(model).__name__ == "ChatterboxMultilingualTTS"  # noqa: F821 (model is defined in the notebook)


def split_text(text, max_chars=250):
    """Chatterbox is best on short passages: cut long text at sentence ends."""
    sentences = re.split(r"(?<=[.!?؟。！？…])\s+", text.strip())
    chunks, cur = [], ""
    for s in sentences:
        if cur and len(cur) + len(s) + 1 > max_chars:
            chunks.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}".strip()
    if cur:
        chunks.append(cur)
    return chunks


def tts(text, language_id, ref_audio, exaggeration, cfg_weight, temperature, seed):
    text = (text or "").strip()
    if not text:
        raise gr.Error("The text is empty.")
    seed = int(seed or 0)
    if seed > 0:
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    kw = dict(audio_prompt_path=ref_audio or None, exaggeration=float(exaggeration),
              cfg_weight=float(cfg_weight), temperature=float(temperature))
    pieces = []
    for chunk in split_text(text):
        if IS_MULTI:
            wav = model.generate(chunk, language_id=language_id or "ar", **kw)  # noqa: F821
        else:
            wav = model.generate(chunk, **kw)  # noqa: F821
        pieces.append(wav.cpu())
        pieces.append(torch.zeros(1, int(model.sr * 0.15)))  # noqa: F821  (short breath between chunks)
    wav = torch.cat(pieces[:-1], dim=-1)
    fd, path = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    ta.save(path, wav, model.sr)  # noqa: F821
    return path


with gr.Blocks(title="Chatterbox TTS server") as demo:
    gr.Markdown("## Chatterbox TTS server\nUsed by `tools/tts.py` through its API. You can also try it here.")
    with gr.Row():
        with gr.Column():
            text_in = gr.Textbox(label="Text", lines=5, value="مرحبا! هذا اختبار للصوت.")
            lang_in = gr.Dropdown(LANGS, value="ar", label="Language (multilingual model)")
            ref_in = gr.Audio(label="Reference voice to clone (optional, ~10 s)", type="filepath",
                              sources=["upload", "microphone"])
            ex_in = gr.Slider(0.25, 2.0, value=0.5, step=0.05, label="Exaggeration")
            cfg_in = gr.Slider(0.0, 1.0, value=0.5, step=0.05, label="CFG weight (lower = slower)")
            temp_in = gr.Slider(0.05, 2.0, value=0.8, step=0.05, label="Temperature")
            seed_in = gr.Number(value=0, precision=0, label="Seed (0 = random)")
            btn = gr.Button("Generate", variant="primary")
        with gr.Column():
            audio_out = gr.Audio(label="Result", type="filepath")
    btn.click(tts, [text_in, lang_in, ref_in, ex_in, cfg_in, temp_in, seed_in], audio_out, api_name="tts")

demo.queue(default_concurrency_limit=1)
_app, _local_url, share_url = demo.launch(share=SHARE, prevent_thread_lock=True, show_error=True)  # noqa: F821
print("\n" + "=" * 70)
print("✅ Server is running. Put this line in your .env file (or pass --url):\n")
print(f"CHATTERBOX_URL={share_url or _local_url}")
print("\nKeep this Colab tab open. The link changes every time you restart.")
print("=" * 70)
