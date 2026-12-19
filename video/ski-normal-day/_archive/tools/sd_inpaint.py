"""Remove or replace an object in a keyframe with SDXL inpainting.

Only the masked box is changed; the rest of the image is kept pixel-exact.

Usage (run with ~/.venvs/sd/bin/python):
    python sd_inpaint.py input.png output.png --box x0 y0 x1 y1 [--box ...] --prompt "what should be there"
Boxes are in pixels of the input image.
"""
import argparse

import torch
from diffusers import StableDiffusionXLInpaintPipeline
from PIL import Image, ImageDraw, ImageFilter

BASE = "stabilityai/stable-diffusion-xl-base-1.0"
NEGATIVE = "backpack, bag, person, text, logo, watermark, extra objects"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--box", type=int, nargs=4, action="append", required=True)
    p.add_argument("--prompt", required=True)
    p.add_argument("--negative", default=NEGATIVE)
    p.add_argument("--seed", type=int, default=3)
    a = p.parse_args()

    src = Image.open(a.input).convert("RGB")
    W, H = src.size
    k = 1344 / max(W, H)
    w, h = (round(d * k / 64) * 64 for d in (W, H))
    small = src.resize((w, h), Image.LANCZOS)

    mask_full = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask_full)
    for x0, y0, x1, y1 in a.box:
        d.rectangle((x0, y0, x1, y1), fill=255)
    mask_small = mask_full.resize((w, h)).filter(ImageFilter.MaxFilter(9))

    pipe = StableDiffusionXLInpaintPipeline.from_pretrained(
        BASE, torch_dtype=torch.float16, variant="fp16", use_safetensors=True).to("mps")
    pipe.enable_attention_slicing()
    g = torch.Generator("cpu").manual_seed(a.seed)
    out = pipe(prompt=a.prompt, negative_prompt=a.negative, image=small, mask_image=mask_small,
               strength=0.99, num_inference_steps=35, guidance_scale=7.0, generator=g).images[0]

    # paste back only the masked area, with a soft edge
    out = out.resize((W, H), Image.LANCZOS)
    soft = mask_full.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(8))
    Image.composite(out, src, soft).save(a.output)
    print("saved", a.output)


if __name__ == "__main__":
    main()
