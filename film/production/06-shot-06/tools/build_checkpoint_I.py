#!/usr/bin/env python3
"""Checkpoint I — reconstruct organic side-profile character assets + review sheets.

Does NOT continue Rig v6 mask-stripping. Builds new illustrated cutouts from the
reconstructed side-neutral artwork using intentional organic regions with joint overlap.
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
REV = ROOT / "review"
OUT = ROOT / "layers" / "character_checkpoint_I"
HERO = ROOT.parent.parent / "character" / "animation_hero.png"
GEN = REV / "CHECKPOINT_I_gen_raw.jpg"

INK = (8, 8, 8)
CREAM = (232, 221, 197)
RED = (142, 41, 41)
CHARCOAL = (48, 46, 42)


def cream_seed_grow(rgb: np.ndarray) -> np.ndarray:
    h, w = rgb.shape[:2]
    cream = (
        (rgb[:, :, 0] > 160)
        & (rgb[:, :, 1] > 150)
        & (rgb[:, :, 2] > 120)
    )
    red = (
        (rgb[:, :, 0] > 80)
        & (rgb[:, :, 0] > rgb[:, :, 1] + 30)
        & (rgb[:, :, 0] > rgb[:, :, 2] + 30)
    )
    organic = cream | red
    vis = organic.copy()
    q = deque(zip(*np.where(organic)))
    while q:
        y, x = q.popleft()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            ny, nx = y + dy, x + dx
            if not (0 <= ny < h and 0 <= nx < w) or vis[ny, nx]:
                continue
            r, g, b = map(int, rgb[ny, nx])
            # skip mid charcoal background
            if 35 <= r <= 75 and 33 <= g <= 73 and 30 <= b <= 70 and not (
                r < 22 and g < 22 and b < 22
            ):
                continue
            if (r < 42 and g < 42 and b < 42) or cream[ny, nx] or red[ny, nx]:
                vis[ny, nx] = True
                organic[ny, nx] = True
                q.append((ny, nx))
    return organic


def make_rgba(rgb: np.ndarray, mask: np.ndarray) -> Image.Image:
    a = np.zeros((*mask.shape, 4), dtype=np.uint8)
    a[mask, :3] = rgb[mask]
    a[mask, 3] = 255
    return Image.fromarray(a, "RGBA")


def organic_ellipse_mask(shape, cx, cy, rx, ry, feather=0):
    h, w = shape
    yy, xx = np.ogrid[:h, :w]
    m = ((xx - cx) / max(rx, 1)) ** 2 + ((yy - cy) / max(ry, 1)) ** 2 <= 1.0
    return m


def polygon_mask(shape, pts):
    h, w = shape
    canvas = Image.new("L", (w, h), 0)
    ImageDraw.Draw(canvas).polygon(pts, fill=255)
    return np.array(canvas) > 0


def label_bar(im: Image.Image, text: str) -> Image.Image:
    out = im.copy()
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, out.size[0], 34], fill=INK)
    d.text((12, 8), text, fill=CREAM)
    return out


def paste_centered(canvas: Image.Image, layer: Image.Image, box=None):
    if box is None:
        x = (canvas.size[0] - layer.size[0]) // 2
        y = (canvas.size[1] - layer.size[1]) // 2
    else:
        x, y = box
    canvas.paste(layer, (x, y), layer if layer.mode == "RGBA" else None)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    REV.mkdir(parents=True, exist_ok=True)

    raw = Image.open(GEN).convert("RGB")
    rgb = np.array(raw)
    h, w = rgb.shape[:2]
    master = cream_seed_grow(rgb)

    # Kill stray pixels below cream sole bottom
    cream = (
        (rgb[:, :, 0] > 160)
        & (rgb[:, :, 1] > 150)
        & (rgb[:, :, 2] > 120)
        & master
    )
    sole_y = int(np.where(cream)[0].max())
    master[sole_y + 1 :, :] = False
    print(f"canvas {w}x{h} sole_y={sole_y} opaque={master.sum()}")

    full = make_rgba(rgb, master)
    full.save(OUT / "side_neutral_full.png")

    # --- Organic part regions (intentional contours + joint overlap) ---
    # Coordinates tuned to generated side-neutral facing right.
    ys, xs = np.where(master)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    cx = (x0 + x1) // 2
    body_h = y1 - y0
    print(f"content bbox ({x0},{y0})-({x1},{y1}) cx={cx}")

    # Approximate joint centers (fractions of body height)
    def jy(frac):
        return int(y0 + body_h * frac)

    head_c = (cx - 10, jy(0.10))
    neck = (cx + 5, jy(0.16))
    shoulder = (cx + 35, jy(0.22))
    elbow = (cx + 55, jy(0.38))
    wrist = (cx + 40, jy(0.48))
    hip = (cx + 5, jy(0.52))
    knee_n = (cx + 25, jy(0.72))
    knee_f = (cx - 25, jy(0.70))
    ankle_n = (cx + 40, jy(0.90))
    ankle_f = (cx - 15, jy(0.88))

    parts = {}

    # HEAD — organic oval covering hair + face, overlaps neck into torso
    parts["head"] = organic_ellipse_mask((h, w), head_c[0], head_c[1], 120, 140) & master
    parts["head"] |= organic_ellipse_mask((h, w), neck[0], neck[1], 55, 40) & master

    # TORSO — hoodie body with hem extending over pelvis (overlap pants)
    torso_poly = [
        (cx - 95, jy(0.14)),
        (cx + 40, jy(0.14)),
        (cx + 110, jy(0.22)),
        (cx + 120, jy(0.40)),
        (cx + 95, jy(0.55)),
        (cx + 70, jy(0.62)),  # hem below hip — overlap
        (cx - 40, jy(0.62)),
        (cx - 90, jy(0.50)),
        (cx - 100, jy(0.30)),
    ]
    parts["torso"] = polygon_mask((h, w), torso_poly) & master
    # ensure pocket/hoodie mass
    parts["torso"] |= organic_ellipse_mask((h, w), cx + 20, jy(0.38), 110, 160) & master

    # ARM UPPER — from shoulder with overlap into torso + elbow pad
    parts["arm-upper"] = organic_ellipse_mask((h, w), shoulder[0], shoulder[1], 55, 70) & master
    parts["arm-upper"] |= organic_ellipse_mask((h, w), (shoulder[0] + elbow[0]) // 2, (shoulder[1] + elbow[1]) // 2, 45, 85) & master
    parts["arm-upper"] |= organic_ellipse_mask((h, w), elbow[0], elbow[1], 50, 45) & master

    # ARM LOWER — elbow to wrist with sleeve cuff overlap onto hand
    parts["arm-lower"] = organic_ellipse_mask((h, w), elbow[0], elbow[1], 48, 45) & master
    parts["arm-lower"] |= organic_ellipse_mask((h, w), (elbow[0] + wrist[0]) // 2, (elbow[1] + wrist[1]) // 2, 40, 70) & master
    parts["arm-lower"] |= organic_ellipse_mask((h, w), wrist[0], wrist[1], 42, 40) & master  # cuff over hand

    # HAND — cream hand with wrist disc shared with sleeve
    parts["hand"] = organic_ellipse_mask((h, w), wrist[0] + 5, wrist[1] + 25, 38, 45) & master
    parts["hand"] |= organic_ellipse_mask((h, w), wrist[0], wrist[1], 35, 30) & master

    # THIGHS — organic, tops under hoodie hem; bottoms over knees
    parts["thigh-near"] = polygon_mask(
        (h, w),
        [
            (cx - 10, jy(0.48)),
            (cx + 85, jy(0.50)),
            (cx + 95, jy(0.62)),
            (cx + 80, jy(0.76)),
            (cx + 20, jy(0.78)),
            (cx - 20, jy(0.65)),
        ],
    ) & master
    parts["thigh-far"] = polygon_mask(
        (h, w),
        [
            (cx - 90, jy(0.50)),
            (cx + 5, jy(0.48)),
            (cx + 15, jy(0.62)),
            (cx - 5, jy(0.76)),
            (cx - 70, jy(0.74)),
            (cx - 95, jy(0.60)),
        ],
    ) & master

    # SHINS
    parts["shin-near"] = polygon_mask(
        (h, w),
        [
            (cx + 10, jy(0.70)),
            (cx + 85, jy(0.70)),
            (cx + 90, jy(0.86)),
            (cx + 55, jy(0.92)),
            (cx + 15, jy(0.88)),
        ],
    ) & master
    parts["shin-far"] = polygon_mask(
        (h, w),
        [
            (cx - 80, jy(0.68)),
            (cx + 5, jy(0.70)),
            (cx + 10, jy(0.86)),
            (cx - 30, jy(0.90)),
            (cx - 75, jy(0.84)),
        ],
    ) & master

    # FEET — organic shoe shapes hugging cream soles (no rectangular platform)
    parts["foot-near"] = polygon_mask(
        (h, w),
        [
            (cx + 15, jy(0.86)),
            (cx + 55, jy(0.84)),
            (cx + 110, jy(0.88)),
            (cx + 125, jy(0.94)),
            (cx + 110, sole_y),
            (cx + 20, sole_y),
            (cx + 10, jy(0.92)),
        ],
    ) & master
    parts["foot-far"] = polygon_mask(
        (h, w),
        [
            (cx - 70, jy(0.84)),
            (cx - 20, jy(0.84)),
            (cx + 10, jy(0.88)),
            (cx + 15, sole_y),
            (cx - 65, sole_y),
            (cx - 80, jy(0.92)),
        ],
    ) & master

    # Clamp every part to master; require minimum coverage
    for name, m in list(parts.items()):
        m2 = m & master
        parts[name] = m2
        print(f"  {name:12} pixels={m2.sum()}")

    # Write part PNGs on padded canvas for AE later (but Checkpoint I only delivers reviews)
    pad = 80
    cw, ch = w + pad * 2, h + pad * 2
    joints = {
        "head": [head_c[0] + pad, head_c[1] + pad],
        "shoulder": [shoulder[0] + pad, shoulder[1] + pad],
        "elbow": [elbow[0] + pad, elbow[1] + pad],
        "wrist": [wrist[0] + pad, wrist[1] + pad],
        "hip-near": [hip[0] + pad, hip[1] + pad],
        "hip-far": [hip[0] - 30 + pad, hip[1] + pad],
        "knee-near": [knee_n[0] + pad, knee_n[1] + pad],
        "knee-far": [knee_f[0] + pad, knee_f[1] + pad],
        "ankle-near": [ankle_n[0] + pad, ankle_n[1] + pad],
        "ankle-far": [ankle_f[0] + pad, ankle_f[1] + pad],
    }
    order = [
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
    for name in order:
        part_img = make_rgba(rgb, parts[name])
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        canvas.paste(part_img, (pad, pad), part_img)
        canvas.save(OUT / f"{name}.png")

    (OUT / "sole_y.txt").write_text(str(sole_y + pad))
    (OUT / "joints.json").write_text(json.dumps(joints, indent=2))
    full_pad = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    full_pad.paste(full, (pad, pad), full)
    full_pad.save(OUT / "side_neutral_full_padded.png")

    # ========== REVIEW SHEETS ==========

    # I1 — full-body neutral side
    sheet = Image.new("RGB", (900, 1400), CHARCOAL)
    scaled = full.resize((int(w * 1.1), int(h * 1.1)), Image.Resampling.LANCZOS)
    paste_centered(sheet, scaled, ((900 - scaled.size[0]) // 2, 60))
    d = ImageDraw.Draw(sheet)
    gy = 60 + int((sole_y) * 1.1)
    d.line([(80, gy), (820, gy)], fill=CREAM, width=2)
    label_bar(sheet, "CHECKPOINT I1 — Reconstructed neutral side profile").save(
        REV / "CHECKPOINT_I1_side_neutral.jpg", quality=95
    )

    # I2 — comparison with animation_hero
    hero = Image.open(HERO).convert("RGBA")
    # place hero on charcoal
    hero_bg = Image.new("RGB", (420, 1240), CHARCOAL)
    hs = hero.copy()
    hs.thumbnail((380, 1120), Image.Resampling.LANCZOS)
    hero_bg.paste(hs, ((420 - hs.size[0]) // 2, 80), hs)
    side_bg = Image.new("RGB", (420, 1240), CHARCOAL)
    ss = full.copy()
    ss.thumbnail((380, 1120), Image.Resampling.LANCZOS)
    side_bg.paste(ss, ((420 - ss.size[0]) // 2, 80), ss)
    comp = Image.new("RGB", (900, 1300), (20, 20, 20))
    ImageDraw.Draw(comp).rectangle([0, 0, 900, 34], fill=INK)
    ImageDraw.Draw(comp).text(
        (12, 8),
        "CHECKPOINT I2 — animation_hero (left) vs reconstructed side (right)",
        fill=CREAM,
    )
    ImageDraw.Draw(comp).text((40, 48), "animation_hero (approved)", fill=CREAM)
    ImageDraw.Draw(comp).text((480, 48), "Checkpoint I side neutral", fill=CREAM)
    comp.paste(hero_bg, (20, 70))
    comp.paste(side_bg, (460, 70))
    comp.save(REV / "CHECKPOINT_I2_comparison_hero.jpg", quality=95)

    # I3 — exploded body parts
    explode = Image.new("RGB", (1600, 1100), (24, 24, 24))
    ImageDraw.Draw(explode).rectangle([0, 0, 1600, 34], fill=INK)
    ImageDraw.Draw(explode).text(
        (12, 8),
        "CHECKPOINT I3 — Exploded reconstructed body parts (organic overlap regions)",
        fill=CREAM,
    )
    positions = {
        "head": (50, 60),
        "torso": (280, 80),
        "arm-upper": (560, 100),
        "arm-lower": (780, 200),
        "hand": (980, 280),
        "thigh-near": (200, 520),
        "thigh-far": (40, 520),
        "shin-near": (480, 560),
        "shin-far": (320, 560),
        "foot-near": (780, 700),
        "foot-far": (560, 700),
    }
    for name, (px, py) in positions.items():
        part = make_rgba(rgb, parts[name])
        # crop to content
        a = np.array(part)
        if not (a[:, :, 3] > 0).any():
            continue
        ys2, xs2 = np.where(a[:, :, 3] > 0)
        crop = part.crop((xs2.min(), ys2.min(), xs2.max() + 1, ys2.max() + 1))
        crop.thumbnail((220, 320), Image.Resampling.LANCZOS)
        cell = Image.new("RGBA", (240, 360), (0, 0, 0, 0))
        cell.paste(crop, ((240 - crop.size[0]) // 2, 30), crop)
        # checker under
        chk = Image.new("RGB", (240, 360), (40, 40, 40))
        for yy in range(0, 360, 12):
            for xx in range(0, 240, 12):
                if ((xx // 12) + (yy // 12)) % 2 == 0:
                    ImageDraw.Draw(chk).rectangle([xx, yy, xx + 12, yy + 12], fill=(70, 70, 70))
        chk.paste(cell, (0, 0), cell)
        ImageDraw.Draw(chk).text((8, 6), name, fill=CREAM)
        explode.paste(chk, (px, py))
    explode.save(REV / "CHECKPOINT_I3_exploded_parts.jpg", quality=95)

    # I4 — transparency proofs (cream / charcoal / checker)
    def proof_panel(bg_mode: str) -> Image.Image:
        panel = Image.new("RGB", (500, 1200), CHARCOAL)
        if bg_mode == "cream":
            panel = Image.new("RGB", (500, 1200), CREAM)
        elif bg_mode == "checker":
            panel = Image.new("RGB", (500, 1200), (180, 180, 180))
            d2 = ImageDraw.Draw(panel)
            for yy in range(0, 1200, 20):
                for xx in range(0, 500, 20):
                    if ((xx // 20) + (yy // 20)) % 2 == 0:
                        d2.rectangle([xx, yy, xx + 20, yy + 20], fill=(120, 120, 120))
        sc = full.copy()
        sc.thumbnail((420, 1100), Image.Resampling.LANCZOS)
        panel.paste(sc, ((500 - sc.size[0]) // 2, 50), sc)
        return panel

    h3 = Image.new("RGB", (1600, 1280), (16, 16, 16))
    ImageDraw.Draw(h3).rectangle([0, 0, 1600, 34], fill=INK)
    ImageDraw.Draw(h3).text(
        (12, 8),
        "CHECKPOINT I4 — Transparency proofs (charcoal | cream | checkerboard)",
        fill=CREAM,
    )
    for i, mode in enumerate(["charcoal", "cream", "checker"]):
        p = proof_panel(mode)
        ImageDraw.Draw(p).text((12, 12), mode.upper(), fill=INK if mode == "cream" else CREAM)
        h3.paste(p, (30 + i * 520, 50))
    h3.save(REV / "CHECKPOINT_I4_transparency_proofs.jpg", quality=95)

    # I5 — joint close-ups
    crops = [
        ("WAIST", (cx - 120, jy(0.45), cx + 120, jy(0.65))),
        ("SHOULDER", (cx - 40, jy(0.12), cx + 140, jy(0.32))),
        ("ELBOW", (cx + 10, jy(0.30), cx + 140, jy(0.48))),
        ("WRIST", (cx, jy(0.42), cx + 120, jy(0.58))),
        ("KNEE", (cx - 40, jy(0.64), cx + 120, jy(0.82))),
        ("ANKLE", (cx - 40, jy(0.82), cx + 150, y1 + 5)),
    ]
    e = Image.new("RGB", (960, 700), (16, 16, 16))
    ImageDraw.Draw(e).rectangle([0, 0, 960, 34], fill=INK)
    ImageDraw.Draw(e).text(
        (12, 8),
        "CHECKPOINT I5 — Joint close-ups (waist / shoulder / elbow / wrist / knee / ankle)",
        fill=CREAM,
    )
    # Use stacked composite so overlaps visible
    stack = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for name in order:
        stack.alpha_composite(make_rgba(rgb, parts[name]))
    stack_rgb = Image.new("RGB", (w, h), CHARCOAL)
    stack_rgb.paste(stack, (0, 0), stack)
    for i, (name, box) in enumerate(crops):
        r, c = divmod(i, 3)
        x0b, y0b, x1b, y1b = [int(v) for v in box]
        x0b = max(0, x0b)
        y0b = max(0, y0b)
        x1b = min(w, x1b)
        y1b = min(h, y1b)
        crop = stack_rgb.crop((x0b, y0b, x1b, y1b)).resize((280, 280), Image.Resampling.NEAREST)
        cell = Image.new("RGB", (300, 310), CHARCOAL)
        cell.paste(crop, (10, 24))
        ImageDraw.Draw(cell).text((10, 4), name, fill=CREAM)
        e.paste(cell, (20 + c * 310, 50 + r * 320))
    e.save(REV / "CHECKPOINT_I5_joint_closeups.jpg", quality=95)

    # Index
    (REV / "CHECKPOINT_I_INDEX.md").write_text(
        "\n".join(
            [
                "# Checkpoint I — Reconstructed character artwork",
                "",
                "**STOP after I.** No walk poses (J), AE motion (K), Corktree integrate (L), or 6s MP4 (M).",
                "",
                "Rig v6 rejected; B3 stationary camera + Checkpoint A env preserved.",
                "Rig v6 backed up under `ae/backup/*_RIG_v6.*` and `layers/character_v6_BACKUP/`.",
                "",
                "## Deliverables",
                "- `CHECKPOINT_I1_side_neutral.jpg` — reconstructed full-body side neutral",
                "- `CHECKPOINT_I2_comparison_hero.jpg` — animation_hero vs reconstructed side",
                "- `CHECKPOINT_I3_exploded_parts.jpg` — organic body-part assets",
                "- `CHECKPOINT_I4_transparency_proofs.jpg` — charcoal / cream / checkerboard",
                "- `CHECKPOINT_I5_joint_closeups.jpg` — waist, shoulder, elbow, wrist, knee, ankle",
                "",
                "## Assets",
                f"- `layers/character_checkpoint_I/` — editable transparent PNGs + joints.json",
                "",
                "## Method note",
                "New side-neutral illustration + intentional organic part regions with joint overlap.",
                "Not Rig v6 pixel-stripping on the defective sprite cutouts.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print("CHECKPOINT I complete ->", REV)


if __name__ == "__main__":
    main()
