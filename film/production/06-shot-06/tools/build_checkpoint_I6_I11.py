#!/usr/bin/env python3
"""Checkpoint I revisions I6–I11: refined side + independent parts from parts sheet."""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
REV = ROOT / "review"
OUT = ROOT / "layers" / "character_checkpoint_I_v2"
HERO = ROOT.parent.parent / "character" / "animation_hero.png"
I6_RAW = REV / "CHECKPOINT_I6_gen_raw.jpg"
I8_RAW = REV / "CHECKPOINT_I8_gen_raw.jpg"

INK = (8, 8, 8)
CREAM = (232, 221, 197)
CHARCOAL = (48, 46, 42)

ORDER = [
    "head",
    "torso",
    "pelvis",
    "arm-upper-near",
    "arm-lower-near",
    "hand-near",
    "arm-upper-far",
    "arm-lower-far",
    "hand-far",
    "thigh-near",
    "shin-near",
    "foot-near",
    "thigh-far",
    "shin-far",
    "foot-far",
]


def cream_seed_grow(rgb: np.ndarray) -> np.ndarray:
    h, w = rgb.shape[:2]
    cream = (rgb[:, :, 0] > 160) & (rgb[:, :, 1] > 150) & (rgb[:, :, 2] > 120)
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
            if 35 <= r <= 90 and 33 <= g <= 88 and 30 <= b <= 85 and not (
                r < 22 and g < 22 and b < 22
            ):
                continue
            if (r < 42 and g < 42 and b < 42) or cream[ny, nx] or red[ny, nx]:
                vis[ny, nx] = True
                organic[ny, nx] = True
                q.append((ny, nx))
    return organic


def to_rgba(rgb: np.ndarray, mask: np.ndarray) -> Image.Image:
    a = np.zeros((*mask.shape, 4), dtype=np.uint8)
    a[mask, :3] = rgb[mask]
    a[mask, 3] = 255
    return Image.fromarray(a, "RGBA")


def label_bar(im: Image.Image, text: str) -> Image.Image:
    out = im.copy()
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, out.size[0], 34], fill=INK)
    d.text((12, 8), text, fill=CREAM)
    return out


def checker(size, cell=16):
    w, h = size
    im = Image.new("RGB", (w, h), (190, 190, 190))
    d = ImageDraw.Draw(im)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 0:
                d.rectangle([x, y, x + cell, y + cell], fill=(130, 130, 130))
    return im


def extract_parts(rgb: np.ndarray) -> dict[str, Image.Image]:
    h, w = rgb.shape[:2]
    r = rgb[:, :, 0].astype(int)
    g = rgb[:, :, 1].astype(int)
    b = rgb[:, :, 2].astype(int)
    sat = np.maximum(np.maximum(np.abs(r - g), np.abs(g - b)), np.abs(r - b))
    checker_m = (sat < 18) & (r > 100)
    black = (r < 55) & (g < 55) & (b < 55)
    cream = (r > 160) & (g > 140) & (b > 90) & (r > b + 10)
    red = (r > 90) & (r > g + 35) & (r > b + 35)
    seed = (cream | red | black) & ~checker_m

    organic = seed.copy()
    vis = seed.copy()
    q = deque(zip(*np.where(seed)))
    while q:
        y, x = q.popleft()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            ny, nx = y + dy, x + dx
            if not (0 <= ny < h and 0 <= nx < w) or vis[ny, nx]:
                continue
            if checker_m[ny, nx]:
                continue
            rr, gg, bb = int(r[ny, nx]), int(g[ny, nx]), int(b[ny, nx])
            if rr < 70 and gg < 70 and bb < 70:
                vis[ny, nx] = True
                organic[ny, nx] = True
                q.append((ny, nx))
            elif rr > 150 and gg > 130 and bb > 90 and rr > bb + 5:
                vis[ny, nx] = True
                organic[ny, nx] = True
                q.append((ny, nx))
            elif rr > 90 and rr > gg + 30 and rr > bb + 30:
                vis[ny, nx] = True
                organic[ny, nx] = True
                q.append((ny, nx))

    seen = np.zeros((h, w), dtype=bool)
    blobs = []
    ys, xs = np.where(organic)
    for y, x in zip(ys, xs):
        if seen[y, x]:
            continue
        q = deque([(y, x)])
        seen[y, x] = True
        cells = []
        while q:
            cy, cx = q.popleft()
            cells.append((cy, cx))
            for dy, dx in (
                (0, 1),
                (0, -1),
                (1, 0),
                (-1, 0),
                (1, 1),
                (1, -1),
                (-1, 1),
                (-1, -1),
            ):
                ny, nx = cy + dy, cx + dx
                if (
                    0 <= ny < h
                    and 0 <= nx < w
                    and organic[ny, nx]
                    and not seen[ny, nx]
                ):
                    seen[ny, nx] = True
                    q.append((ny, nx))
        if len(cells) < 800:
            continue
        ys2 = [c[0] for c in cells]
        xs2 = [c[1] for c in cells]
        y0, y1, x0, x1 = min(ys2), max(ys2), min(xs2), max(xs2)
        if y1 < 60:
            continue
        mask = np.zeros((h, w), dtype=bool)
        for cy, cx in cells:
            mask[cy, cx] = True
        blobs.append(
            {
                "x0": x0,
                "y0": y0,
                "x1": x1,
                "y1": y1,
                "mask": mask,
                "area": len(cells),
                "cx": (x0 + x1) / 2,
                "cy": (y0 + y1) / 2,
            }
        )

    blobs = [b for b in sorted(blobs, key=lambda b: -b["area"]) if b["area"] < 120000][
        :18
    ]
    row1 = sorted([b for b in blobs if 60 <= b["cy"] <= 270], key=lambda b: b["cx"])
    row2 = sorted([b for b in blobs if 280 <= b["cy"] <= 460], key=lambda b: b["cx"])
    row3 = sorted([b for b in blobs if 470 <= b["cy"] <= 680], key=lambda b: b["cx"])
    print("rows", len(row1), len(row2), len(row3))

    names_r1 = ["head", "torso", "pelvis"]
    names_r2 = [
        "arm-upper-near",
        "arm-lower-near",
        "hand-near",
        "arm-upper-far",
        "arm-lower-far",
        "hand-far",
    ]
    names_r3 = [
        "thigh-near",
        "shin-near",
        "foot-near",
        "thigh-far",
        "shin-far",
        "foot-far",
    ]

    parts: dict[str, Image.Image] = {}
    for names, row in ((names_r1, row1), (names_r2, row2), (names_r3, row3)):
        for i, name in enumerate(names):
            if i >= len(row):
                continue
            b = row[i]
            pad = 6
            x0p = max(0, b["x0"] - pad)
            y0p = max(0, b["y0"] - pad)
            x1p = min(w - 1, b["x1"] + pad)
            y1p = min(h - 1, b["y1"] + pad)
            local = b["mask"][y0p : y1p + 1, x0p : x1p + 1]
            crop = rgb[y0p : y1p + 1, x0p : x1p + 1]
            a = np.zeros((local.shape[0], local.shape[1], 4), dtype=np.uint8)
            a[local, :3] = crop[local]
            a[local, 3] = 255
            rr, gg, bb = a[:, :, 0].astype(int), a[:, :, 1].astype(int), a[:, :, 2].astype(int)
            sat2 = np.maximum(
                np.maximum(np.abs(rr - gg), np.abs(gg - bb)), np.abs(rr - bb)
            )
            gray = (sat2 < 18) & (rr > 100) & (a[:, :, 3] > 0)
            a[gray, 3] = 0
            im = Image.fromarray(a, "RGBA")
            im.save(OUT / f"{name}.png")
            parts[name] = im
            print("saved", name, im.size, "area", b["area"])
    return parts


def assemble(parts: dict[str, Image.Image]) -> Image.Image:
    cw, ch = 700, 1100
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    layout = {
        "thigh-far": (220, 480),
        "shin-far": (230, 680),
        "foot-far": (210, 860),
        "thigh-near": (280, 490),
        "shin-near": (300, 690),
        "foot-near": (290, 870),
        "pelvis": (250, 430),
        "torso": (230, 200),
        "arm-upper-far": (180, 260),
        "arm-lower-far": (160, 360),
        "hand-far": (150, 450),
        "arm-upper-near": (360, 250),
        "arm-lower-near": (370, 370),
        "hand-near": (380, 470),
        "head": (270, 40),
    }
    order_a = [
        "thigh-far",
        "shin-far",
        "foot-far",
        "thigh-near",
        "shin-near",
        "foot-near",
        "pelvis",
        "torso",
        "arm-upper-far",
        "arm-lower-far",
        "hand-far",
        "arm-upper-near",
        "arm-lower-near",
        "hand-near",
        "head",
    ]
    for name in order_a:
        if name not in parts:
            continue
        p = parts[name].copy()
        max_h = {"head": 220, "torso": 280, "pelvis": 120}.get(name, 160)
        if name.startswith("foot"):
            max_h = 100
        if name.startswith("hand"):
            max_h = 90
        p.thumbnail((180, max_h), Image.Resampling.LANCZOS)
        canvas.alpha_composite(p, layout[name])
    return canvas


def rotate_about(im: Image.Image, angle: float) -> Image.Image:
    return im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)


def mini_rig(parts, arm_rot=0, leg_rot=0, label=""):
    bg = Image.new("RGB", (480, 800), CHARCOAL)
    base = Image.new("RGBA", (480, 800), (0, 0, 0, 0))
    body_items = [
        ("thigh-far", (140, 420)),
        ("shin-far", (150, 560)),
        ("foot-far", (140, 680)),
        ("pelvis", (170, 380)),
        ("torso", (150, 160)),
        ("head", (190, 20)),
    ]
    if leg_rot == 0:
        body_items += [
            ("thigh-near", (200, 430)),
            ("shin-near", (210, 570)),
            ("foot-near", (200, 690)),
        ]
    for name, pos in body_items:
        if name not in parts:
            continue
        p = parts[name].copy()
        p.thumbnail((140, 200), Image.Resampling.LANCZOS)
        base.alpha_composite(p, pos)
    if leg_rot != 0:
        for name, pos, ang in [
            ("thigh-near", (200, 430), leg_rot * 0.7),
            ("shin-near", (210, 570), leg_rot),
            ("foot-near", (200, 690), leg_rot * 0.3),
        ]:
            if name not in parts:
                continue
            p = parts[name].copy()
            p.thumbnail((140, 180), Image.Resampling.LANCZOS)
            p = rotate_about(p, ang)
            base.alpha_composite(p, pos)
    arm = Image.new("RGBA", (480, 800), (0, 0, 0, 0))
    for name, pos, mul in [
        ("arm-upper-near", (280, 200), 0.6),
        ("arm-lower-near", (290, 300), 1.0),
        ("hand-near", (300, 390), 1.0),
    ]:
        if name not in parts:
            continue
        p = parts[name].copy()
        p.thumbnail((100, 140), Image.Resampling.LANCZOS)
        if arm_rot:
            p = rotate_about(p, arm_rot * mul)
        arm.alpha_composite(p, pos)
    bg.paste(base, (0, 0), base)
    bg.paste(arm, (0, 0), arm)
    ImageDraw.Draw(bg).text((12, 12), label, fill=CREAM)
    return bg


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    # I6
    raw6 = Image.open(I6_RAW).convert("RGB")
    rgb6 = np.array(raw6)
    mask6 = cream_seed_grow(rgb6)
    cream = (
        (rgb6[:, :, 0] > 160)
        & (rgb6[:, :, 1] > 150)
        & (rgb6[:, :, 2] > 120)
        & mask6
    )
    sole = int(np.where(cream)[0].max()) if cream.any() else mask6.shape[0] - 1
    mask6[sole + 1 :, :] = False
    full6 = to_rgba(rgb6, mask6)
    full6.save(OUT / "side_neutral_full.png")
    (OUT / "sole_y.txt").write_text(str(sole))

    i6 = Image.new("RGB", (900, 1400), CHARCOAL)
    sc = full6.copy()
    sc.thumbnail((780, 1250), Image.Resampling.LANCZOS)
    i6.paste(sc, ((900 - sc.size[0]) // 2, 50), sc)
    label_bar(
        i6, "CHECKPOINT I6 — Refined neutral side (I1 preserved as backup)"
    ).save(REV / "CHECKPOINT_I6_refined_neutral.jpg", quality=95)

    # I7
    hero = Image.open(HERO).convert("RGBA")
    h1 = hero.copy()
    h1.thumbnail((400, 1000), Image.Resampling.LANCZOS)
    s1 = full6.copy()
    s1.thumbnail((400, 1000), Image.Resampling.LANCZOS)
    ground_y = 1180
    i7 = Image.new("RGB", (1000, 1300), CHARCOAL)
    ImageDraw.Draw(i7).rectangle([0, 0, 1000, 34], fill=INK)
    ImageDraw.Draw(i7).text(
        (12, 8),
        "CHECKPOINT I7 — Hero vs refined side (equal height, shared ground)",
        fill=CREAM,
    )
    ImageDraw.Draw(i7).text((80, 50), "animation_hero", fill=CREAM)
    ImageDraw.Draw(i7).text((560, 50), "I6 refined side", fill=CREAM)
    i7.paste(h1, (80, ground_y - h1.size[1]), h1)
    i7.paste(s1, (560, ground_y - s1.size[1]), s1)
    ImageDraw.Draw(i7).line([(40, ground_y), (960, ground_y)], fill=CREAM, width=2)
    i7.save(REV / "CHECKPOINT_I7_comparison_aligned.jpg", quality=95)

    # Parts
    sheet = np.array(Image.open(I8_RAW).convert("RGB"))
    parts = extract_parts(sheet)
    (OUT / "parts_manifest.json").write_text(
        json.dumps({"parts": list(parts.keys())}, indent=2)
    )

    # I8
    cols, rows = 5, 3
    cell_w, cell_h = 280, 320
    i8 = Image.new("RGB", (cols * cell_w + 40, rows * cell_h + 60), (24, 24, 24))
    ImageDraw.Draw(i8).rectangle([0, 0, i8.size[0], 34], fill=INK)
    ImageDraw.Draw(i8).text(
        (12, 8),
        "CHECKPOINT I8 — Independently reconstructed body parts",
        fill=CREAM,
    )
    for i, name in enumerate(ORDER):
        if name not in parts:
            continue
        r, c = divmod(i, cols)
        cell = checker((cell_w - 10, cell_h - 30))
        p = parts[name].copy()
        p.thumbnail((cell_w - 40, cell_h - 70), Image.Resampling.LANCZOS)
        cell.paste(p, ((cell.size[0] - p.size[0]) // 2, 20), p)
        ImageDraw.Draw(cell).text((8, 4), name, fill=INK)
        i8.paste(cell, (20 + c * cell_w, 50 + r * cell_h))
    i8.save(REV / "CHECKPOINT_I8_independent_parts.jpg", quality=95)

    # I9
    assembled = assemble(parts)
    i9 = Image.new("RGB", (1600, 1200), (16, 16, 16))
    ImageDraw.Draw(i9).rectangle([0, 0, 1600, 34], fill=INK)
    ImageDraw.Draw(i9).text(
        (12, 8),
        "CHECKPOINT I9 — Reassembled from independent I8 assets only",
        fill=CREAM,
    )
    for i, (mode, bg) in enumerate(
        [("CHARCOAL", CHARCOAL), ("CREAM", CREAM), ("CHECKER", None)]
    ):
        panel = (
            checker((480, 1100))
            if mode == "CHECKER"
            else Image.new("RGB", (480, 1100), bg)
        )
        a = assembled.copy()
        a.thumbnail((420, 1000), Image.Resampling.LANCZOS)
        panel.paste(a, ((480 - a.size[0]) // 2, 40), a)
        ImageDraw.Draw(panel).text(
            (12, 8), mode, fill=INK if mode == "CREAM" else CREAM
        )
        i9.paste(panel, (40 + i * 520, 50))
    i9.save(REV / "CHECKPOINT_I9_reassembled.jpg", quality=95)

    # I10
    i10 = Image.new("RGB", (1600, 900), (20, 20, 20))
    ImageDraw.Draw(i10).rectangle([0, 0, 1600, 34], fill=INK)
    ImageDraw.Draw(i10).text(
        (12, 8),
        "CHECKPOINT I10 — Joint articulation construction tests (not a walk)",
        fill=CREAM,
    )
    tests = [
        mini_rig(parts, 0, 0, "A NEUTRAL"),
        mini_rig(parts, -35, 0, "B ARM SWING"),
        mini_rig(parts, 0, 30, "C LEG RAISE"),
        mini_rig(parts, 25, -25, "D OPPOSITE"),
    ]
    for i, t in enumerate(tests):
        i10.paste(t.resize((360, 600), Image.Resampling.LANCZOS), (40 + i * 390, 60))
    i10.save(REV / "CHECKPOINT_I10_articulation_tests.jpg", quality=95)

    # I11
    i11 = Image.new("RGB", (1400, 900), (16, 16, 16))
    ImageDraw.Draw(i11).rectangle([0, 0, 1400, 34], fill=INK)
    ImageDraw.Draw(i11).text(
        (12, 8),
        "CHECKPOINT I11 — Joint close-ups (neutral N + articulated A)",
        fill=CREAM,
    )
    neu = mini_rig(parts, 0, 0, "")
    art = mini_rig(parts, -30, 25, "")
    crops = [
        ("SHOULDER N", neu, (200, 140, 380, 320)),
        ("ELBOW N", neu, (240, 240, 400, 400)),
        ("WRIST N", neu, (260, 340, 420, 500)),
        ("HIP N", neu, (160, 360, 340, 540)),
        ("KNEE N", neu, (180, 500, 360, 680)),
        ("ANKLE N", neu, (170, 620, 360, 780)),
        ("SHOULDER A", art, (200, 140, 380, 320)),
        ("ELBOW A", art, (220, 220, 400, 400)),
        ("WRIST A", art, (240, 320, 420, 500)),
        ("HIP A", art, (160, 360, 340, 540)),
        ("KNEE A", art, (160, 480, 360, 680)),
        ("ANKLE A", art, (150, 600, 360, 780)),
    ]
    for i, (name, src, box) in enumerate(crops):
        rr, cc = divmod(i, 6)
        x0, y0, x1, y1 = box
        crop = src.crop((x0, y0, x1, y1)).resize((200, 200), Image.Resampling.NEAREST)
        cell = Image.new("RGB", (210, 230), CHARCOAL)
        cell.paste(crop, (5, 22))
        ImageDraw.Draw(cell).text((6, 4), name, fill=CREAM)
        i11.paste(cell, (30 + cc * 225, 50 + rr * 400))
    i11.save(REV / "CHECKPOINT_I11_joint_closeups.jpg", quality=95)

    (REV / "CHECKPOINT_I6_I11_INDEX.md").write_text(
        "\n".join(
            [
                "# Checkpoint I revisions — I6–I11",
                "",
                "**STOP.** Still within Checkpoint I. No J/K/L/M. No 6s MP4.",
                "",
                "## Preserved",
                "- I1 approved static: `review/checkpoint_I_backup/CHECKPOINT_I1_side_neutral_APPROVED_STATIC.jpg`",
                "- Checkpoint A env + B3 stationary + Corktree",
                "",
                "## Deliverables",
                "- I6 `CHECKPOINT_I6_refined_neutral.jpg`",
                "- I7 `CHECKPOINT_I7_comparison_aligned.jpg`",
                "- I8 `CHECKPOINT_I8_independent_parts.jpg`",
                "- I9 `CHECKPOINT_I9_reassembled.jpg`",
                "- I10 `CHECKPOINT_I10_articulation_tests.jpg`",
                "- I11 `CHECKPOINT_I11_joint_closeups.jpg`",
                "",
                "## Assets",
                "- `layers/character_checkpoint_I_v2/`",
                "",
                "## Method",
                "Independent parts from illustrated parts sheet, cropped separately.",
                "Not region-masks of a flat composite (I3 failure mode).",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print("DONE", len(parts), "parts")


if __name__ == "__main__":
    main()
