#!/usr/bin/env python3
"""Rebuild Rig v6 character cutouts: cream-grow organic silhouette, no foot platform."""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SIDE = ROOT.parent / "01-character" / "layers" / "side"
OUT = ROOT / "layers" / "character_v6"
REV = ROOT / "review"

SCALE = 4
PAD = 160
CW = 180 * SCALE + PAD * 2
CH = 690 * SCALE + PAD * 2

PARTS = [
    "thigh-far",
    "shin-far",
    "foot-far",
    "thigh-near",
    "shin-near",
    "foot-near",
    "torso",
    "arm-upper",
    "arm-lower",
    "hand",
    "head",
]

JOINT_1X = {
    "head": (96, 148),
    "shoulder": (128, 170),
    "elbow": (149, 290),
    "wrist": (128, 348),
    "hip-far": (72, 400),
    "hip-near": (118, 408),
    "knee-far": (78, 528),
    "knee-near": (124, 534),
    "ankle-far": (84, 622),
    "ankle-near": (136, 624),
}


def load_rgba(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA"))


def dilate(mask: np.ndarray, r: int) -> np.ndarray:
    if r <= 0:
        return mask
    out = mask.copy()
    h, w = mask.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > r * r:
                continue
            shifted = np.zeros_like(mask)
            y0, y1 = max(0, dy), min(h, h + dy)
            x0, x1 = max(0, dx), min(w, w + dx)
            sy0, sy1 = max(0, -dy), min(h, h - dy)
            sx0, sx1 = max(0, -dx), min(w, w - dx)
            shifted[y0:y1, x0:x1] = mask[sy0:sy1, sx0:sx1]
            out |= shifted
    return out


def place_scaled(part_1x: np.ndarray) -> Image.Image:
    im = Image.fromarray(part_1x, "RGBA")
    big = im.resize((180 * SCALE, 690 * SCALE), Image.Resampling.NEAREST)
    canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    canvas.paste(big, (PAD, PAD), big)
    return canvas


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    REV.mkdir(parents=True, exist_ok=True)

    sprite = load_rgba(SIDE / "sprite.png")
    rgb, a = sprite[:, :, :3], sprite[:, :, 3]
    cream = (
        (rgb[:, :, 0] > 180)
        & (rgb[:, :, 1] > 170)
        & (rgb[:, :, 2] > 140)
        & (a > 128)
    )
    red = (
        (rgb[:, :, 0] > 100)
        & (rgb[:, :, 0] > rgb[:, :, 1] + 40)
        & (rgb[:, :, 0] > rgb[:, :, 2] + 40)
        & (a > 128)
    )
    black = (
        (rgb[:, :, 0] < 50)
        & (rgb[:, :, 1] < 50)
        & (rgb[:, :, 2] < 50)
        & (a > 128)
    )
    last_cream = int(np.where(cream)[0].max())
    print(f"last cream sole row (1x): {last_cream}")

    # Strip platform rows below cream soles first
    clean = sprite.copy()
    clean[last_cream + 1 :, :, 3] = 0
    a2 = clean[:, :, 3]
    cream = cream & (a2 > 128)
    red = red & (a2 > 128)
    black = black & (a2 > 128)

    # Organic silhouette: BFS from cream|red into adjacent black
    organic = cream | red
    q = deque(zip(*np.where(organic)))
    vis = organic.copy()
    h, w = a2.shape
    while q:
        y, x = q.popleft()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            ny, nx = y + dy, x + dx
            if not (0 <= ny < h and 0 <= nx < w) or vis[ny, nx]:
                continue
            if a2[ny, nx] < 128:
                continue
            if black[ny, nx] or cream[ny, nx] or red[ny, nx]:
                vis[ny, nx] = True
                organic[ny, nx] = True
                q.append((ny, nx))

    # Foot wing trim: drop black outside cream-sole columns
    sole_cols = cream[640 : last_cream + 1].any(axis=0)
    sole_cols = dilate(sole_cols[np.newaxis, :], 2)[0]
    for y in range(600, last_cream + 1):
        kill = organic[y] & black[y] & ~sole_cols
        organic[y, kill] = False

    clean[:, :, 3] = np.where(organic, 255, 0).astype(np.uint8)
    clean[organic, :3] = sprite[organic, :3]
    master = organic
    print(
        f"master opaque={master.sum()} below_sole={(clean[last_cream + 1 :, :, 3] > 0).sum()}"
    )
    Image.fromarray(clean).save(OUT / "sprite_clean_1x.png")

    waist_lo, waist_hi = 385, 450
    joint_pads = {
        "torso": [(118, 408, 22), (72, 400, 18), (128, 170, 14)],
        "thigh-near": [(118, 408, 20), (124, 534, 16)],
        "thigh-far": [(72, 400, 20), (78, 528, 16)],
        "shin-near": [(124, 534, 16), (136, 624, 14)],
        "shin-far": [(78, 528, 16), (84, 622, 14)],
        "foot-near": [(136, 624, 14)],
        "foot-far": [(84, 622, 14)],
        "arm-upper": [(128, 170, 14), (149, 290, 14)],
        "arm-lower": [(149, 290, 14), (128, 348, 18)],
        "hand": [(128, 348, 20)],
        "head": [(96, 148, 12)],
    }

    for name in PARTS:
        part = load_rgba(SIDE / f"{name}.png")
        pa = part[:, :, 3] > 128
        keep = (pa & master) | (dilate(pa, 2) & master)

        if name == "torso":
            keep[waist_lo : waist_hi + 12, :] |= master[waist_lo : waist_hi + 12, :]
        if name in ("thigh-near", "thigh-far"):
            keep[waist_lo - 10 : waist_hi, :] |= master[waist_lo - 10 : waist_hi, :]
        if name in ("arm-lower", "hand"):
            yy, xx = np.ogrid[:690, :180]
            disk = (xx - 128) ** 2 + (yy - 348) ** 2 <= 22 * 22
            keep |= disk & master
            keep[330:370, 110:150] |= master[330:370, 110:150]

        for jx, jy, rad in joint_pads.get(name, []):
            yy, xx = np.ogrid[:690, :180]
            keep |= (((xx - jx) ** 2 + (yy - jy) ** 2) <= rad * rad) & master

        if name.startswith("foot"):
            keep[last_cream + 1 :, :] = False
            keep[:, ~sole_cols] = False
            keep &= master

        out = np.zeros_like(part)
        out[keep] = clean[keep]
        both = keep & pa
        out[both] = part[both]
        out[:, :, 3] = np.where(keep, 255, 0).astype(np.uint8)
        place_scaled(out).save(OUT / f"{name}.png")
        print(f"{name:12} keep={keep.sum()}")

    place_scaled(clean).save(OUT / "sprite.png")
    sole_y = int((last_cream + 1) * SCALE + PAD - 1)
    (OUT / "sole_y.txt").write_text(str(sole_y))
    joints = {
        k: [int(v[0] * SCALE + PAD), int(v[1] * SCALE + PAD)]
        for k, v in JOINT_1X.items()
    }
    (OUT / "joints.json").write_text(json.dumps(joints, indent=2))

    stack = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    for n in PARTS:
        stack.alpha_composite(Image.open(OUT / f"{n}.png"))
    sa = np.array(stack)
    print(f"sole_y={sole_y} below_sole_opaque={(sa[sole_y + 1 :, :, 3] > 0).sum()}")

    s = 1500 / CH
    stm = stack.resize((int(CW * s), int(CH * s)), Image.Resampling.NEAREST)
    for bg, name, line in [
        ((48, 46, 42), "DEBUG_v6_stack_dark.jpg", (232, 221, 197)),
        ((232, 221, 197), "DEBUG_v6_stack_light.jpg", (8, 8, 8)),
    ]:
        canvas = Image.new("RGB", (900, 1600), bg)
        x = (900 - stm.size[0]) // 2
        y = 40
        canvas.paste(stm, (x, y), stm)
        ImageDraw.Draw(canvas).line(
            [(50, y + int(sole_y * s)), (850, y + int(sole_y * s))],
            fill=line,
            width=2,
        )
        canvas.save(REV / name, quality=95)

    dark = Image.open(REV / "DEBUG_v6_stack_dark.jpg")
    light = Image.open(REV / "DEBUG_v6_stack_light.jpg")
    h3 = Image.new("RGB", (1920, 1080), (20, 20, 20))
    h3.paste(dark.resize((900, 1080)), (40, 0))
    h3.paste(light.resize((900, 1080)), (980, 0))
    d = ImageDraw.Draw(h3)
    d.rectangle([0, 0, 1920, 36], fill=(8, 8, 8))
    d.text(
        (12, 8),
        "CHECKPOINT H3 — Transparency proof (organic cream-grow + sole-column feet)",
        fill=(232, 221, 197),
    )
    h3.save(REV / "CHECKPOINT_H3_transparency_proof.jpg", quality=95)

    feet = clean[600 : last_cream + 1]
    fh, fw = feet.shape[:2]
    chk = np.zeros((fh, fw, 3), dtype=np.uint8)
    for y in range(fh):
        for x in range(fw):
            chk[y, x] = (
                (210, 210, 210) if ((x // 4) + (y // 4)) % 2 == 0 else (100, 100, 100)
            )
    op = feet[:, :, 3] > 0
    chk[op] = feet[op, :3]
    Image.fromarray(chk).resize((fw * 6, fh * 6), Image.Resampling.NEAREST).save(
        REV / "DEBUG_feet_organic_final.jpg", quality=95
    )

    for label, box in [
        ("waist", (300, 1650, 850, 2050)),
        ("wrist", (500, 1400, 850, 1750)),
    ]:
        crop = stack.crop(box)
        bg = Image.new("RGB", crop.size, (255, 0, 255))
        bg.paste(crop, (0, 0), crop)
        bg.resize(
            (max(1, bg.size[0] // 2), max(1, bg.size[1] // 2)),
            Image.Resampling.NEAREST,
        ).save(REV / f"DEBUG_{label}_magenta.jpg", quality=95)

    print("DONE", OUT)


if __name__ == "__main__":
    main()
