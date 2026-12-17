# Visuals server for Google Colab: AI images (FLUX.1-schnell, Apache-2.0), upscaling
# (Real-ESRGAN x4plus, BSD-3) and AI video clips (Wan 2.1 T2V 1.3B, Apache-2.0).
# Embedded in Visuals_Server.ipynb by colab/build_notebook.py. Needs the global MODE
# ("Images" or "Video") and SHARE set by the notebook cell above it.
import os
import random
import tempfile
import urllib.request

import gradio as gr
import numpy as np
import torch
from PIL import Image

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
# T4 GPUs have no fast bfloat16: use float16 there
DTYPE = torch.bfloat16 if DEVICE == "cuda" and torch.cuda.is_bf16_supported() else torch.float16


def _seed(seed):
    seed = int(seed or 0) or random.randint(1, 2**31 - 1)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    return torch.Generator(device="cpu").manual_seed(seed)


def _tmp(suffix):
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    return path


# ---------- Upscaler (loaded in both modes; small) ----------
ESRGAN_URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth"
if not os.path.exists("RealESRGAN_x4plus.pth"):
    urllib.request.urlretrieve(ESRGAN_URL, "RealESRGAN_x4plus.pth")
from spandrel import ModelLoader  # noqa: E402

upscaler = ModelLoader().load_from_file("RealESRGAN_x4plus.pth").to(DEVICE).eval()


@torch.no_grad()
def upscale(image_path, scale=4, tile=384, pad=16):
    """x4 Real-ESRGAN in tiles (fits a T4), then resized to the requested scale (2-4)."""
    if not image_path:
        raise gr.Error("No image.")
    img = Image.open(image_path).convert("RGB")
    x = torch.from_numpy(np.asarray(img)).permute(2, 0, 1).float().div(255).unsqueeze(0).to(DEVICE)
    _, _, h, w = x.shape
    out = torch.zeros(1, 3, h * 4, w * 4)
    for y0 in range(0, h, tile):
        for x0 in range(0, w, tile):
            ya, xa = max(y0 - pad, 0), max(x0 - pad, 0)
            yb, xb = min(y0 + tile + pad, h), min(x0 + tile + pad, w)
            o = upscaler(x[:, :, ya:yb, xa:xb]).float().cpu()
            oy, ox = (y0 - ya) * 4, (x0 - xa) * 4
            th, tw = (min(y0 + tile, h) - y0) * 4, (min(x0 + tile, w) - x0) * 4
            out[:, :, y0 * 4:y0 * 4 + th, x0 * 4:x0 * 4 + tw] = o[:, :, oy:oy + th, ox:ox + tw]
    res = Image.fromarray(out.clamp(0, 1).mul(255).byte()[0].permute(1, 2, 0).numpy())
    scale = float(scale or 4)
    if scale != 4:
        res = res.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
    path = _tmp(".png")
    res.save(path)
    return path


# ---------- Images: FLUX.1-schnell, 4-bit so it fits a free T4 ----------
def generate_image(prompt, width=1024, height=1024, steps=4, seed=0):
    if MODE != "Images":  # noqa: F821
        raise gr.Error("This server runs in Video mode. Restart it with MODE = Images.")
    if not (prompt or "").strip():
        raise gr.Error("Empty prompt.")
    w, h = (int(width) // 16) * 16, (int(height) // 16) * 16
    img = pipe(prompt, width=w, height=h, num_inference_steps=int(steps or 4), guidance_scale=0.0,
               max_sequence_length=256, generator=_seed(seed)).images[0]
    path = _tmp(".png")
    img.save(path)
    return path


# ---------- Video: Wan 2.1 text-to-video 1.3B ----------
WAN_NEG = ("blurry, low quality, distorted, deformed, text, watermark, subtitles, static, "
           "overexposed, jpeg artifacts, extra fingers, bad hands, bad face")


def generate_video(prompt, negative="", width=832, height=480, num_frames=49, steps=30, seed=0):
    if MODE != "Video":  # noqa: F821
        raise gr.Error("This server runs in Images mode. Restart it with MODE = Video.")
    from diffusers.utils import export_to_video
    frames = int(num_frames) // 4 * 4 + 1  # Wan wants 4k+1 frames
    out = pipe(prompt=prompt, negative_prompt=negative or WAN_NEG, width=int(width) // 16 * 16,
               height=int(height) // 16 * 16, num_frames=frames, num_inference_steps=int(steps),
               guidance_scale=5.0, generator=_seed(seed)).frames[0]
    path = _tmp(".mp4")
    export_to_video(out, path, fps=16)
    return path


if MODE == "Images":  # noqa: F821
    from diffusers import FluxPipeline, PipelineQuantizationConfig
    qc = PipelineQuantizationConfig(
        quant_backend="bitsandbytes_4bit",
        quant_kwargs={"load_in_4bit": True, "bnb_4bit_quant_type": "nf4", "bnb_4bit_compute_dtype": DTYPE},
        components_to_quantize=["transformer", "text_encoder_2"],
    )
    pipe = FluxPipeline.from_pretrained("black-forest-labs/FLUX.1-schnell", quantization_config=qc,
                                        torch_dtype=DTYPE)
    pipe.enable_model_cpu_offload()
else:
    from diffusers import AutoencoderKLWan, WanPipeline
    wan_id = "Wan-AI/Wan2.1-T2V-1.3B-Diffusers"
    vae = AutoencoderKLWan.from_pretrained(wan_id, subfolder="vae", torch_dtype=torch.float32)
    pipe = WanPipeline.from_pretrained(wan_id, vae=vae, torch_dtype=DTYPE)
    pipe.enable_model_cpu_offload()

with gr.Blocks(title="Visuals server") as demo:
    gr.Markdown(f"## Visuals server ({MODE} mode)\nUsed by `tools/gen_image.py` and `tools/gen_video.py`.")  # noqa: F821
    with gr.Tab("Image"):
        p = gr.Textbox(label="Prompt", lines=3)
        with gr.Row():
            w_ = gr.Number(1024, label="Width", precision=0)
            h_ = gr.Number(1024, label="Height", precision=0)
            st = gr.Number(4, label="Steps", precision=0)
            sd = gr.Number(0, label="Seed (0 = random)", precision=0)
        b = gr.Button("Generate image", variant="primary")
        o = gr.Image(type="filepath")
        b.click(generate_image, [p, w_, h_, st, sd], o, api_name="image")
    with gr.Tab("Upscale"):
        ui = gr.Image(type="filepath", label="Image")
        sc = gr.Slider(2, 4, value=4, step=1, label="Scale")
        ub = gr.Button("Upscale", variant="primary")
        uo = gr.Image(type="filepath")
        ub.click(upscale, [ui, sc], uo, api_name="upscale")
    with gr.Tab("Video"):
        vp = gr.Textbox(label="Prompt", lines=3)
        vn = gr.Textbox(label="Negative prompt (empty = default)")
        with gr.Row():
            vw = gr.Number(832, label="Width", precision=0)
            vh = gr.Number(480, label="Height", precision=0)
            vf = gr.Number(49, label="Frames (16 fps)", precision=0)
            vs = gr.Number(30, label="Steps", precision=0)
            vsd = gr.Number(0, label="Seed", precision=0)
        vb = gr.Button("Generate video", variant="primary")
        vo = gr.Video()
        vb.click(generate_video, [vp, vn, vw, vh, vf, vs, vsd], vo, api_name="video")

demo.queue(default_concurrency_limit=1)
_app, _local_url, share_url = demo.launch(share=SHARE, prevent_thread_lock=True, show_error=True)  # noqa: F821
print("\n" + "=" * 70)
print(f"✅ Visuals server ({MODE} mode) is running. Put this line in your .env file:\n")  # noqa: F821
print(f"VISUALS_URL={share_url or _local_url}")
print("\nKeep this Colab tab open. The link changes every time you restart.")
print("=" * 70)
