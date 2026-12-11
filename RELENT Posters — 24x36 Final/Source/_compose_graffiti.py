"""Composite ¿? and fist onto the wall plate; save a clean ¿? cutout."""
from __future__ import annotations

import os

import numpy as np
from PIL import Image, ImageFilter

LINKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Links")


def load(name: str) -> Image.Image:
    return Image.open(os.path.join(LINKS, name)).convert("RGB")


def extract_qq(src: Image.Image) -> Image.Image:
    """Tight double-¿? cutout from the question plate."""
    w, h = src.size
    box = (0.775, 0.385, 0.942, 0.575)
    crop = src.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    arr = np.asarray(crop).astype(np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = arr.max(axis=2)
    red = (r > g + 14) & (r > b + 14) & (r > 45)
    cream = (lum > 55) & (np.maximum(np.abs(r - g), np.abs(r - b)) < 60)
    mask = ((cream) | (red & (r > 70))).astype(np.uint8) * 255
    m = Image.fromarray(mask, "L")
    m = m.filter(ImageFilter.MaxFilter(5))
    m = m.filter(ImageFilter.MinFilter(3))
    m = m.filter(ImageFilter.GaussianBlur(0.8))
    alpha = np.asarray(m).astype(np.float32) / 255.0
    alpha = np.where(alpha > 0.28, 1.0, 0.0)
    alpha = np.maximum(alpha, (lum > 90).astype(np.float32))
    alpha = np.maximum(alpha, (red & (r > 90)).astype(np.float32))
    out = np.zeros((arr.shape[0], arr.shape[1], 4), np.uint8)
    out[:, :, :3] = arr.astype(np.uint8)
    out[:, :, 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(out, "RGBA")
    a = out[:, :, 3]
    ys, xs = np.where(a > 40)
    return im.crop(
        (
            max(0, int(xs.min()) - 1),
            max(0, int(ys.min()) - 1),
            min(im.width, int(xs.max()) + 2),
            min(im.height, int(ys.max()) + 2),
        )
    )


def extract_fist(src: Image.Image) -> Image.Image:
    w, h = src.size
    box = (0.30, 0.52, 0.70, 0.94)
    crop = src.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))
    arr = np.asarray(crop).astype(np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = arr.max(axis=2)
    red = (r > g + 16) & (r > b + 16) & (r > 48)
    alpha = np.clip((lum - 32) / 28, 0, 1)
    alpha = np.maximum(alpha, red.astype(np.float32) * np.clip((r - 30) / 50, 0, 1))
    alpha[lum < 16] = 0
    alpha = np.where(alpha > 0.22, np.clip(alpha * 1.35, 0, 1), alpha * 0.25)
    out = np.zeros((arr.shape[0], arr.shape[1], 4), np.uint8)
    out[:, :, :3] = arr.astype(np.uint8)
    out[:, :, 3] = (alpha * 255).astype(np.uint8)
    im = Image.fromarray(out, "RGBA")
    a = out[:, :, 3]
    ys, xs = np.where(a > 20)
    im = im.crop(
        (
            max(0, int(xs.min()) - 2),
            max(0, int(ys.min()) - 2),
            min(im.width, int(xs.max()) + 3),
            min(im.height, int(ys.max()) + 3),
        )
    )
    a_im = im.split()[-1].filter(ImageFilter.GaussianBlur(0.5))
    im.putalpha(a_im)
    return im


def paste_scaled(base: Image.Image, plate: Image.Image, x_frac: float, y_frac: float, w_frac: float):
    w, h = base.size
    pw = max(1, int(w * w_frac))
    ph = max(1, int(pw * plate.height / max(1, plate.width)))
    resized = plate.resize((pw, ph), Image.Resampling.LANCZOS)
    x = int(w * x_frac)
    y = int(h * y_frac)
    x = min(max(0, x), max(0, w - pw))
    y = min(max(0, y), max(0, h - ph))
    base.alpha_composite(resized, (x, y))
    print(f"  paste {plate.size}->({pw},{ph}) at ({x},{y}) frac=({x_frac:.2f},{y_frac:.2f})")
    return base


def main():
    wall = load("graffiti-wall-orig.jpg")
    fist_src = load("graffiti-fist-orig.jpg")
    q_src = load("graffiti-question.jpg")
    w, h = wall.size

    qq = extract_qq(q_src)
    qq.save(os.path.join(LINKS, "graffiti-qq.png"))
    qq.save(os.path.join(LINKS, "_dbg_q.png"))
    fist = extract_fist(fist_src)
    fist.save(os.path.join(LINKS, "_dbg_fist.png"))
    print("qq", qq.size, "fist", fist.size)

    # Cover-safe: right edge under ~0.94 after side crop.
    wall_out = wall.convert("RGBA")
    paste_scaled(wall_out, qq, 0.78, 0.36, 0.175)
    wall_rgb = wall_out.convert("RGB")
    wall_rgb.save(os.path.join(LINKS, "graffiti-wall.jpg"), "JPEG", quality=95)
    wall_rgb.crop((int(0.70 * w), int(0.28 * h), int(0.98 * w), int(0.60 * h))).save(
        os.path.join(LINKS, "_wall_right.jpg"), quality=92
    )

    fist_out = wall.convert("RGBA")
    paste_scaled(fist_out, qq, 0.78, 0.36, 0.175)
    paste_scaled(fist_out, fist, 0.28, 0.52, 0.42)
    fist_rgb = fist_out.convert("RGB")
    fist_rgb.save(os.path.join(LINKS, "graffiti-fist.jpg"), "JPEG", quality=95)
    fist_rgb.crop((int(0.70 * w), int(0.28 * h), int(0.98 * w), int(0.60 * h))).save(
        os.path.join(LINKS, "_fist_right.jpg"), quality=92
    )
    fist_rgb.crop((int(0.22 * w), int(0.48 * h), int(0.78 * w), int(0.96 * h))).save(
        os.path.join(LINKS, "_fist_lower.jpg"), quality=92
    )
    print("done")


if __name__ == "__main__":
    main()
