"""Save BEFORE isolated layer crops for shots 10 and 11."""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
R2 = ROOT / "film" / "production" / "08-batch02" / "review" / "gate1_articulation_r2"
BEFORE = R2 / "before_layers"
OUT = R2 / "_diag_layers"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1920, 1080


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def on(arr, rgb):
    canvas = Image.new("RGBA", (W, H), (*rgb, 255))
    return Image.alpha_composite(canvas, Image.fromarray(arr, "RGBA")).convert("RGB")


def crop(im, box, name, scale=3):
    c = im.crop(box)
    if scale != 1:
        c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
    c.save(OUT / name)


def main():
    b10 = load(BEFORE / "shot10" / "shot10-body.png")
    a10 = load(BEFORE / "shot10" / "shot10-scan-arm.png")
    box = (470, 390, 700, 560)
    crop(on(b10, (255, 0, 255)), box, "10_body_before.png")
    crop(on(a10, (255, 0, 255)), box, "10_arm_before.png")
    crop(on(b10, (255, 255, 255)), box, "10_body_before_white.png")

    b11 = load(BEFORE / "shot11" / "shot11-body.png")
    h11 = load(BEFORE / "shot11" / "shot11-head-support.png")
    crop(on(b11, (255, 0, 255)), (640, 560, 920, 760), "11_body_before.png")
    crop(on(h11, (255, 0, 255)), (640, 560, 920, 760), "11_head_before.png")
    crop(on(b11, (255, 0, 255)), (600, 500, 860, 720), "11_body_hair_before.png")
    crop(on(h11, (255, 0, 255)), (600, 500, 860, 720), "11_head_hair_before.png")

    # Shot 08 before body from gate1 corrected copy
    b08 = load(BEFORE / "shot08" / "shot08-body.png")
    crop(on(b08, (255, 0, 255)), (900, 220, 1120, 420), "08_body_before.png")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
