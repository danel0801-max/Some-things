"""Restyle an image into a low-fi console-game look with SDXL img2img + PS1Redmond LoRA.

Keeps the composition and design of the input image; `--strength` controls how much
is redrawn (0.25 = light touch, 0.5 = heavy), `--lora` how strong the retro style is.

Usage (run with ~/.venvs/sd/bin/python):
    python sd_restyle.py input.png out_dir --prompt "..." [--strength 0.35 0.45] [--lora 0.5 0.8] [--seed 7]

Every strength x lora combination is saved as out_dir/<stem>_s<strength>_l<lora>.png
"""
import argparse
import itertools
from pathlib import Path

import torch
from diffusers import StableDiffusionXLImg2ImgPipeline
from PIL import Image

BASE = "stabilityai/stable-diffusion-xl-base-1.0"
LORA_REPO = "artificialguybr/ps1redmond-ps1-game-graphics-lora-for-sdxl"
LORA_FILE = "PS1Redmond-PS1Game-Playstation1Graphics.safetensors"
STYLE = ("playstation 2 graphics, PS1 Game, 2006 console game screenshot, low poly 3d model, "
         "blurry low resolution textures, smeared fabric texture, shiny skin highlights")
NEGATIVE = ("photorealistic, photo, sharp detailed textures, high detail, 4k, modern render, "
            "unreal engine, text, logo, watermark, deformed hands, extra fingers, blurry face")


def fit(im: Image.Image, long_side=1344) -> Image.Image:
    """Resize so the long side is ~long_side and both sides are multiples of 64."""
    k = long_side / max(im.size)
    w, h = (max(64, round(d * k / 64) * 64) for d in im.size)
    return im.convert("RGB").resize((w, h), Image.LANCZOS)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("input")
    p.add_argument("out_dir")
    p.add_argument("--prompt", required=True, help="what is in the picture")
    p.add_argument("--strength", type=float, nargs="+", default=[0.35, 0.45])
    p.add_argument("--lora", type=float, nargs="+", default=[0.5, 0.8])
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--steps", type=int, default=30)
    p.add_argument("--long-side", type=int, default=1344)
    a = p.parse_args()

    pipe = StableDiffusionXLImg2ImgPipeline.from_pretrained(
        BASE, torch_dtype=torch.float16, variant="fp16", use_safetensors=True)
    pipe.load_lora_weights(LORA_REPO, weight_name=LORA_FILE, adapter_name="ps1")
    pipe.to("mps")  # the SDXL VAE config has force_upcast, so it decodes in fp32 itself
    pipe.enable_attention_slicing()

    src = fit(Image.open(a.input), a.long_side)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    prompt = f"{a.prompt}, {STYLE}"
    for s, l in itertools.product(a.strength, a.lora):
        pipe.set_adapters(["ps1"], adapter_weights=[l])
        g = torch.Generator("cpu").manual_seed(a.seed)
        img = pipe(prompt=prompt, negative_prompt=NEGATIVE, image=src, strength=s,
                   num_inference_steps=a.steps, guidance_scale=6.0, generator=g).images[0]
        path = out / f"{Path(a.input).stem}_s{s}_l{l}.png"
        img.save(path)
        print("saved", path, flush=True)


if __name__ == "__main__":
    main()
