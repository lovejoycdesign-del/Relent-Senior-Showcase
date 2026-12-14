#!/usr/bin/env python3
"""
RELENT Century Typography Portrait — B&W calligram
Subject likeness: animation_hero
Structure guide: calligram direction study (technique only; all marks rebuilt in Century)
Typeface: Century Regular exclusively
Colors: #000000 / #FFFFFF only
"""

from __future__ import annotations

import base64
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
HERO = ROOT / "film" / "character" / "animation_hero.png"
GUIDE = ROOT / "images" / "works" / "_direction_study.jpg"
FONT = ROOT / "fonts" / "Century-Regular.ttf"
OUT = ROOT / "images" / "works"
PNG_OUT = OUT / "RELENT_Century_Typography_Portrait.png"
SVG_OUT = OUT / "RELENT_Century_Typography_Portrait.svg"

PRAYER = (
    "God, grant me the serenity to accept the things I cannot change, "
    "courage to change the things I can, and wisdom to know the difference."
)
WORDS = [
    "RELENT", "ACCEPTANCE", "COURAGE", "CHANGE", "WISDOM", "GROWTH",
    "PERSEVERANCE", "IDENTITY", "PURPOSE", "DISCIPLINE", "SACRIFICE",
    "TRANSFORM", "UNDERSTANDING", "STRENGTH", "PROGRESS", "SERENITY",
    "GRANT", "DIFFERENCE", "KNOW", "THINGS", "ACCEPT", "CANNOT",
]

# Poster size — tall exhibition format matching hero proportions
W, H = 1800, 5400


def corpus(n=150000):
    rng = random.Random(13)
    parts = PRAYER.replace(",", "").replace(".", "").split()
    bag = WORDS * 30 + [p.upper() for p in parts] * 12
    rng.shuffle(bag)
    t = " ".join(bag)
    while len(t) < n:
        rng.shuffle(bag)
        t += " " + " ".join(bag)
    return t


def hard(arr, thr=165):
    return np.where(arr < thr, 0, 255).astype(np.uint8)


def text_wall(size=11, leading=13):
    font = ImageFont.truetype(str(FONT), size)
    img = Image.new("L", (W, H), 255)
    draw = ImageDraw.Draw(img)
    words = corpus().split()
    x = 6
    y = 2
    i = 0
    space = draw.textlength(" ", font=font)
    while y < H - leading and i < len(words):
        line = []
        widths = []
        lw = 0
        while i < len(words):
            tw = draw.textlength(words[i], font=font)
            need = tw if not line else tw + space
            if line and lw + need > W - 12:
                break
            line.append(words[i])
            widths.append(tw)
            lw += need
            i += 1
        if not line:
            break
        if len(line) == 1:
            draw.text((6, y), line[0], font=font, fill=0)
        else:
            pure = sum(widths)
            gap = (W - 12 - pure) / (len(line) - 1)
            cx = 6.0
            for t, tw in zip(line, widths):
                draw.text((cx, y), t, font=font, fill=0)
                cx += tw + gap
        y += leading
    return np.array(img, dtype=np.float32)


def displace(gray, disp, amount):
    h, w = gray.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = (disp - disp.mean()) * amount
    dy = (disp - disp.mean()) * amount
    return ndimage.map_coordinates(
        gray, [np.clip(yy + dy, 0, h - 1), np.clip(xx + dx, 0, w - 1)], order=1, mode="nearest"
    )


def stamp(canvas, text, xy, font, angle=0.0):
    bbox = font.getbbox(text)
    if not bbox:
        return
    tw = bbox[2] - bbox[0] + 4
    th = bbox[3] - bbox[1] + 4
    pad = int(max(tw, th) * 0.75) + 12
    tile = Image.new("L", (pad * 2, pad * 2), 0)
    ImageDraw.Draw(tile).text((pad, pad), text, font=font, fill=255, anchor="mm")
    if abs(angle) > 0.2:
        tile = tile.rotate(-angle, resample=Image.Resampling.BICUBIC, expand=True)
    mask = tile.point(lambda p: 255 if p > 100 else 0)
    black = Image.new("RGB", mask.size, (0, 0, 0))
    canvas.paste(black, (int(xy[0] - mask.size[0] / 2), int(xy[1] - mask.size[1] / 2)), mask)


def build_masks():
    # Coarse body envelope from direction study (blurred so letter silhouettes do NOT leak)
    guide = Image.open(GUIDE).convert("L")
    guide = ImageOps.fit(guide, (W, H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))
    g = np.array(guide, dtype=np.float32) / 255.0
    g_soft = ndimage.gaussian_filter(g, sigma=14)
    # Unified silhouette only — no individual letter shapes from the study
    envelope = g_soft < 0.82
    envelope = ndimage.binary_closing(envelope, iterations=4)
    envelope = ndimage.binary_opening(envelope, iterations=1)
    core_soft = g_soft < 0.62

    # Hero supplies actual likeness structure
    hero = Image.open(HERO).convert("RGBA")
    scale = min(W / hero.size[0], H / hero.size[1]) * 0.92
    nw, nh = int(hero.size[0] * scale), int(hero.size[1] * scale)
    hero_r = hero.resize((nw, nh), Image.Resampling.NEAREST)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ox, oy = (W - nw) // 2, (H - nh) // 2
    layer.paste(hero_r, (ox, oy))
    ha = np.array(layer)
    rgb = ha[:, :, :3].astype(np.float32)
    lum = (0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]) / 255.0
    alpha = ha[:, :, 3] / 255.0
    cream = (lum > 0.55) & (rgb[:, :, 0] > 170) & (alpha > 0.5)
    red = (
        (rgb[:, :, 0] > 90)
        & (rgb[:, :, 0] > rgb[:, :, 1] * 1.25)
        & (rgb[:, :, 0] > rgb[:, :, 2] * 1.25)
        & (alpha > 0.5)
    )
    dark = (lum < 0.22) & (alpha > 0.5)
    strokes = cream | red

    yy = np.arange(H)[:, None]
    xx = np.arange(W)[None, :]

    # Expand hero strokes into body mass, intersect with study envelope for fullness
    stroke_env = Image.fromarray((strokes.astype(np.uint8) * 255))
    for _ in range(10):
        stroke_env = stroke_env.filter(ImageFilter.MaxFilter(11))
    hero_body = np.array(stroke_env) > 127
    body = (hero_body | (envelope & (yy > oy + nh * 0.22))) & envelope

    head = yy < (oy + nh * 0.30)
    face_y0 = oy + int(nh * 0.08)
    face_y1 = oy + int(nh * 0.27)
    face_x0 = ox + int(nw * 0.33)
    face_x1 = ox + int(nw * 0.67)
    face_box = (yy > face_y0) & (yy < face_y1) & (xx > face_x0) & (xx < face_x1)

    hair = strokes & head & ~(cream & face_box)
    hair |= (red & head)
    # hanging locks
    hair |= strokes & (yy < oy + nh * 0.40) & ((xx < ox + nw * 0.38) | (xx > ox + nw * 0.62))
    face_shadow = dark & face_box
    face_cream = cream & face_box
    body_outline = strokes & ~face_box
    body_fill = body & ~head & ~face_box & ~hair

    ink = hair | face_shadow | body_outline | body_fill | red
    ink &= ~face_cream
    ink_core = (hair | face_shadow | (body_fill & core_soft) | red) & ink

    # Displacement from soft guide + hero (no letter-edge displace)
    disp = 1.0 - g_soft
    hero_disp = np.zeros_like(disp)
    hero_disp[alpha > 0.5] = 1.0 - lum[alpha > 0.5]
    hero_disp = ndimage.gaussian_filter(hero_disp, sigma=5)
    disp = np.clip(0.55 * disp + 0.45 * hero_disp, 0, 1)

    return {
        "ink": ink,
        "ink_core": ink_core,
        "hair": hair,
        "face_shadow": face_shadow,
        "face_cream": face_cream,
        "strokes": strokes,
        "disp": disp,
        "face_box": (face_x0, face_y0, face_x1, face_y1),
        "g": g_soft,
    }


def overlay_features(canvas, R):
    rng = random.Random(21)
    words = corpus(8000).split()
    qi = [0]

    def nxt(k=1):
        out = []
        for _ in range(k):
            out.append(words[qi[0] % len(words)])
            qi[0] += 1
        return " ".join(out)

    fonts = {s: ImageFont.truetype(str(FONT), s) for s in range(7, 40)}

    # Large hair words
    hair = R["hair"]
    for col in range(20, W - 20, 20):
        rows = np.where(hair[:, col])[0]
        if len(rows) < 16:
            continue
        y = int(rows[0])
        while y < rows[-1] - 8:
            size = rng.randint(18, 32)
            stamp(canvas, nxt(rng.choice([1, 1, 2])), (col, y), fonts[size], 90 + rng.uniform(-10, 10))
            y += int(size * 0.95) + rng.randint(8, 16)

    fx0, fy0, fx1, fy1 = R["face_box"]
    cx = (fx0 + fx1) / 2
    # brows
    stamp(canvas, nxt(2), (cx - (fx1 - fx0) * 0.18, fy0 + (fy1 - fy0) * 0.28), fonts[11], -22)
    stamp(canvas, nxt(2), (cx + (fx1 - fx0) * 0.18, fy0 + (fy1 - fy0) * 0.28), fonts[11], 22)
    # eyes
    for side in (-1, 1):
        ex = cx + side * (fx1 - fx0) * 0.16
        ey = fy0 + (fy1 - fy0) * 0.45
        for a in range(0, 360, 30):
            rad = 12
            stamp(
                canvas,
                nxt(1)[:5],
                (ex + math.cos(math.radians(a)) * rad, ey + math.sin(math.radians(a)) * rad * 0.65),
                fonts[7],
                a - 90,
            )
        stamp(canvas, nxt(1)[:4], (ex, ey), fonts[8], rng.uniform(-15, 15))
    # nose / mouth / jaw
    stamp(canvas, nxt(1), (cx, fy0 + (fy1 - fy0) * 0.62), fonts[9], 0)
    stamp(canvas, nxt(3), (cx, fy0 + (fy1 - fy0) * 0.78), fonts[12], 0)
    stamp(canvas, nxt(2), (cx, fy0 + (fy1 - fy0) * 0.88), fonts[10], 0)
    for t in np.linspace(-1, 1, 7):
        stamp(
            canvas,
            nxt(1),
            (cx + t * (fx1 - fx0) * 0.28, fy1 - 8 + 10 * t * t),
            fonts[9],
            t * 28,
        )


def specimen(canvas):
    fonts = {s: ImageFont.truetype(str(FONT), s) for s in (12, 16, 38, 8)}
    m = int(min(W, H) * 0.016)
    d = ImageDraw.Draw(canvas)
    d.rectangle([m, m, W - m, H - m], outline=(0, 0, 0), width=3)
    y = int(H * 0.05)
    for ch in "ABCDEFGHIJKLM":
        stamp(canvas, ch, (m + 14, y), fonts[12], 0)
        y += 16
    y = int(H * 0.05)
    for ch in "NOPQRSTUVWXYZ":
        stamp(canvas, ch, (W - m - 14, y), fonts[12], 0)
        y += 16
    stamp(canvas, "RELENT", (W / 2, H - m - 50), fonts[38], 0)
    stamp(canvas, "CENTURY TYPOGRAPHY PORTRAIT", (W / 2, H - m - 22), fonts[16], 0)
    stamp(canvas, PRAYER, (W / 2, H - m - 8), fonts[8], 0)


def build_svg(R):
    b64 = base64.b64encode(FONT.read_bytes()).decode("ascii")
    words = corpus(10000).split()
    rng = random.Random(8)
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<title>RELENT Century Typography Portrait</title>",
        "<desc>Black-and-white Century calligram portrait of animation_hero. No photograph remains.</desc>",
        "<defs><style><![CDATA[",
        f"@font-face{{font-family:'Century';src:url('data:font/ttf;base64,{b64}') format('truetype');}}",
        "text{font-family:'Century',serif;fill:#000000;}",
        "]]></style></defs>",
        '<rect width="100%" height="100%" fill="#FFFFFF"/>',
    ]

    def T(x, y, text, size, rot=0):
        esc = str(text).replace("&", "&amp;").replace("<", "&lt;")
        tr = f' transform="rotate({rot:.1f} {x:.1f} {y:.1f})"' if abs(rot) > 0.2 else ""
        parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="middle" dominant-baseline="middle"{tr}>{esc}</text>'
        )

    parts.append('<g id="field">')
    ys, xs = np.where(R["ink"])
    step = max(1, len(xs) // 4200)
    for n, i in enumerate(range(0, len(xs), step)):
        T(int(xs[i]), int(ys[i]), words[n % len(words)], rng.randint(9, 16), rng.choice([0, 0, 90, -90, 12, -12]))
    parts.append("</g>")

    parts.append('<g id="hair">')
    for col in range(24, W - 24, 24):
        rows = np.where(R["hair"][:, col])[0]
        if len(rows) < 12:
            continue
        y = int(rows[0])
        while y < rows[-1]:
            T(col, y, words[(col + y) % len(words)], rng.randint(16, 28), 90)
            y += 34
    parts.append("</g>")

    fx0, fy0, fx1, fy1 = R["face_box"]
    cx = (fx0 + fx1) / 2
    parts.append('<g id="face">')
    T(cx - 40, fy0 + 30, "COURAGE WISDOM", 11, -22)
    T(cx + 40, fy0 + 30, "ACCEPTANCE", 11, 22)
    T(cx - 35, fy0 + 55, "RELENT", 8, 0)
    T(cx + 35, fy0 + 55, "RELENT", 8, 0)
    T(cx, fy0 + 90, "STRENGTH PURPOSE CHANGE", 12, 0)
    parts.append("</g>")

    m = int(min(W, H) * 0.016)
    parts.append(f'<rect x="{m}" y="{m}" width="{W-2*m}" height="{H-2*m}" fill="none" stroke="#000" stroke-width="3"/>')
    y = int(H * 0.05)
    for ch in "ABCDEFGHIJKLM":
        T(m + 14, y, ch, 12)
        y += 16
    y = int(H * 0.05)
    for ch in "NOPQRSTUVWXYZ":
        T(W - m - 14, y, ch, 12)
        y += 16
    T(W / 2, H - m - 50, "RELENT", 38)
    T(W / 2, H - m - 22, "CENTURY TYPOGRAPHY PORTRAIT", 16)
    T(W / 2, H - m - 8, PRAYER, 8)
    parts.append("</svg>")
    SVG_OUT.write_text("\n".join(parts), encoding="utf-8")


def main():
    assert FONT.exists(), FONT
    assert HERO.exists(), HERO
    assert GUIDE.exists(), GUIDE
    OUT.mkdir(parents=True, exist_ok=True)

    print("Building ink masks from hero + technique guide…")
    R = build_masks()
    print(f"ink%={R['ink'].mean()*100:.1f} core%={R['ink_core'].mean()*100:.1f}")

    print("Century text wall…")
    wall = text_wall(11, 13)

    print("Displace + clip…")
    warped = displace(wall, R["disp"], amount=22)
    warped = displace(warped, R["disp"], amount=10)

    # Density: core uses darker threshold (more ink), edges lighter
    field = np.full((H, W), 255, dtype=np.float32)
    field[R["ink"]] = warped[R["ink"]]
    # Strengthen core shadows by compositing a second denser wall
    wall2 = text_wall(9, 10)
    warped2 = displace(wall2, R["disp"], amount=16)
    core = R["ink_core"]
    field[core] = np.minimum(field[core], warped2[core])

    bw = hard(field, thr=168)
    canvas = Image.fromarray(np.repeat(bw[:, :, None], 3, axis=2))

    print("Contour feature words…")
    overlay_features(canvas, R)
    a = hard(np.array(canvas.convert("L")), 175)
    canvas = Image.fromarray(np.repeat(a[:, :, None], 3, axis=2))

    specimen(canvas)
    a = hard(np.array(canvas.convert("L")), 175)
    final = Image.fromarray(np.repeat(a[:, :, None], 3, axis=2))
    final.save(PNG_OUT, "PNG", optimize=True)

    print("SVG…")
    build_svg(R)
    print("Wrote", PNG_OUT, final.size)
    print("Wrote", SVG_OUT)


if __name__ == "__main__":
    main()
