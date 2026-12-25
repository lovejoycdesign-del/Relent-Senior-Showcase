"""Prepare Storyboard 2.0 panels as Batch 1 plates and readable Shot 06 street details."""
from __future__ import annotations

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PROD = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(PROD))
PANELS = os.path.join(REPO, "film", "storyboard-redesign", "panels")
OUT01 = os.path.join(PROD, "07-batch01", "assets")
OUT06 = os.path.join(PROD, "06-shot-06", "layers", "batch0")
PLATE = os.path.join(PROD, "06-shot-06", "approved", "shot-06-env-clean-APPROVED.png")
os.makedirs(OUT01, exist_ok=True)
os.makedirs(OUT06, exist_ok=True)

INK = np.array([8, 8, 8], dtype=np.int16)
CREAM = np.array([232, 221, 197], dtype=np.int16)
RED = np.array([142, 41, 41], dtype=np.int16)
PALETTE = np.stack([INK, CREAM, RED, np.array([48, 42, 38]), np.array([92, 78, 64])])


def quantize(im: Image.Image) -> Image.Image:
    arr = np.array(im.convert("RGB")).astype(np.int16)
    flat = arr.reshape(-1, 3)
    dist = ((flat[:, None, :] - PALETTE[None, :, :]) ** 2).sum(axis=2)
    chosen = PALETTE[dist.argmin(axis=1)].astype(np.uint8)
    return Image.fromarray(chosen.reshape(arr.shape), "RGB")


def upscale_panel(name: str) -> Image.Image:
    im = Image.open(os.path.join(PANELS, name)).convert("RGB")
    im = im.resize((1920, 1080), Image.Resampling.LANCZOS)
    return quantize(im)


def erase_labels(im: Image.Image, boxes):
    draw = ImageDraw.Draw(im)
    for box in boxes:
        draw.rectangle(box, fill=(8, 8, 8))
    return im


def save(im, folder, name):
    path = os.path.join(folder, name)
    im.save(path)
    print("wrote", name, im.size)


def split_shot05(plate: Image.Image):
    arr = np.array(plate)
    # Cream doorway is the bright field. Figure is the dark mass inside it.
    cream = (arr[:, :, 0] > 180) & (arr[:, :, 1] > 160) & (arr[:, :, 2] > 130)
    # Restrict to central doorway
    region = np.zeros(cream.shape, dtype=bool)
    region[80:1040, 520:1400] = True
    door = cream & region
    figure = region & ~cream & (arr.sum(axis=2) < 220)
    # keep figure pixels that sit inside the doorway band
    fig = Image.new("RGBA", plate.size, (0, 0, 0, 0))
    fa = np.array(fig)
    fa[figure] = [8, 8, 8, 255]
    # restore red hair if present
    red = (arr[:, :, 0] > 90) & (arr[:, :, 0] > arr[:, :, 1] + 25) & region
    fa[red] = [142, 41, 41, 255]
    fig = Image.fromarray(fa)
    bg = plate.copy()
    ba = np.array(bg)
    # fill figure holes in the doorway with cream so the walk can move off the original pose
    ba[figure] = [232, 221, 197]
    bg = Image.fromarray(ba)
    return bg, fig


def shot06_details():
    plate = Image.open(PLATE).convert("RGBA")
    cars = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(cars)

    def car(x, y, s):
        w, h = int(170 * s), int(58 * s)
        body = [x, y - h, x + w, y]
        d.rounded_rectangle(body, radius=6, fill=(8, 8, 8, 255), outline=(232, 221, 197, 255), width=2)
        d.polygon(
            [
                (x + int(30 * s), y - h),
                (x + int(52 * s), y - h - int(24 * s)),
                (x + int(112 * s), y - h - int(24 * s)),
                (x + int(132 * s), y - h),
            ],
            fill=(8, 8, 8, 255),
            outline=(232, 221, 197, 255),
        )
        d.rectangle(
            [x + int(56 * s), y - h - int(18 * s), x + int(108 * s), y - h - int(4 * s)],
            fill=(232, 221, 197, 255),
        )
        d.ellipse([x + int(16 * s), y - int(14 * s), x + int(48 * s), y + int(12 * s)], fill=(8, 8, 8, 255), outline=(232, 221, 197, 255))
        d.ellipse([x + int(112 * s), y - int(14 * s), x + int(144 * s), y + int(12 * s)], fill=(8, 8, 8, 255), outline=(232, 221, 197, 255))

    # Far curb, small, clear of the walking path and the Corktree sign.
    car(1248, 838, 0.38)
    car(1388, 844, 0.32)
    save(cars, OUT06, "env-cars.png")

    peds = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(peds)

    def ped(x, y, h):
        d.ellipse([x - 8, y - h, x + 8, y - h + 18], fill=(8, 8, 8, 255), outline=(232, 221, 197, 255))
        d.polygon([(x - 12, y - h + 20), (x + 12, y - h + 20), (x + 9, y - 28), (x - 9, y - 28)], fill=(8, 8, 8, 255))
        d.line([(x - 5, y - 28), (x - 12, y)], fill=(8, 8, 8, 255), width=4)
        d.line([(x + 5, y - 28), (x + 12, y)], fill=(8, 8, 8, 255), width=4)
        d.line([(x - 10, y - h + 22), (x - 16, y - 40)], fill=(232, 221, 197, 255), width=2)
        d.line([(x + 10, y - h + 22), (x + 16, y - 40)], fill=(232, 221, 197, 255), width=2)

    ped(900, 858, 86)
    ped(948, 862, 78)
    save(peds, OUT06, "env-pedestrians.png")

    light = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(light)
    px, top = 1088, 640
    d.rectangle([px, top + 70, px + 7, 852], fill=(8, 8, 8, 255))
    d.rounded_rectangle([px - 14, top, px + 22, top + 74], radius=3, fill=(8, 8, 8, 255), outline=(232, 221, 197, 255), width=2)
    save(light, OUT06, "env-traffic-housing.png")

    red = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(red)
    d.ellipse([px - 8, top + 6, px + 16, top + 28], fill=(142, 41, 41, 255))
    save(red, OUT06, "env-traffic-red.png")

    go = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(go)
    d.ellipse([px - 8, top + 46, px + 16, top + 68], fill=(232, 221, 197, 255))
    save(go, OUT06, "env-traffic-go.png")

    store = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    d = ImageDraw.Draw(store)
    font = ImageFont.truetype(os.path.join(REPO, "fonts", "Century-Regular.ttf"), 16)
    d.rectangle([36, 455, 150, 486], fill=(8, 8, 8, 255), outline=(232, 221, 197, 255), width=2)
    d.text((46, 460), "MARKET", font=font, fill=(232, 221, 197, 255))
    save(store, OUT06, "env-storefront.png")

    preview = plate.copy()
    for layer_name in ["env-cars.png", "env-pedestrians.png", "env-traffic-housing.png", "env-traffic-red.png", "env-storefront.png"]:
        preview.alpha_composite(Image.open(os.path.join(OUT06, layer_name)).convert("RGBA"))
    save(preview.convert("RGB"), OUT06, "shot06-detail-preview.jpg")


def main():
    shots = {
        "panel-01-dream.jpg": ("shot01-plate.png", [(20, 16, 280, 110)]),
        "panel-02-realization.jpg": ("shot02-plate.png", [(16, 12, 340, 120)]),
        "panel-03-financial.jpg": ("shot03-plate.png", []),
        "panel-04-reflection.jpg": ("shot04-plate.png", []),
        "panel-05-heading-out.jpg": ("shot05-plate.png", [(16, 12, 280, 110), (1480, 980, 1900, 1060)]),
    }
    plates = {}
    for src, (dest, boxes) in shots.items():
        im = upscale_panel(src)
        if boxes:
            im = erase_labels(im, boxes)
        save(im, OUT01, dest)
        plates[dest] = im

    bg, fig = split_shot05(plates["shot05-plate.png"])
    save(bg, OUT01, "shot05-door-clean.png")
    save(fig, OUT01, "shot05-figure.png")

    # Opening skyline cropped from the Shot 01 window.
    window = plates["shot01-plate.png"].crop((980, 90, 1860, 700))
    save(window, OUT01, "opening-window.png")
    shot06_details()
    print("PLATES DONE")


if __name__ == "__main__":
    main()
