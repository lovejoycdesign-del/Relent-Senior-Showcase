"""
I22 — Clean transparent arm/leg assets.
Key out charcoal plate (~24,24,24) via edge flood; KEEP pure-black ink (~8,8,8) and cream.
Remove NEUTRAL/CHECKPOINT label remnants. Write padded RGBA + inspection sheet.
"""
from __future__ import annotations

from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\06-shot-06")
SRC_DIR = ROOT / "layers" / "character_I22_I24"
OUT_DIR = SRC_DIR / "clean"
REVIEW = ROOT / "review" / "I22_I24_ae"
CREAM = (232, 221, 197)
BLACK = (8, 8, 8)


def is_plate(rgb: np.ndarray) -> np.ndarray:
    """Charcoal presentation plate — NOT pure black ink."""
    lum = rgb.astype(np.float32).mean(axis=2)
    chroma = rgb.max(2).astype(np.float32) - rgb.min(2).astype(np.float32)
    # Plate cluster ~24; ink ~0–12. Keep ink by requiring lum >= 14.
    return (lum >= 14.0) & (lum <= 55.0) & (chroma <= 28.0)


def is_label(rgb: np.ndarray, a: np.ndarray) -> np.ndarray:
    lum = rgb.astype(np.float32).mean(axis=2)
    chroma = rgb.max(2).astype(np.float32) - rgb.min(2).astype(np.float32)
    return (a > 200) & (lum >= 160.0) & (chroma <= 50.0)


def flood_clear_plate(rgba: np.ndarray) -> np.ndarray:
    h, w = rgba.shape[:2]
    rgb = rgba[:, :, :3]
    a = rgba[:, :, 3].copy()
    plate = is_plate(rgb) | (a < 16)
    visited = np.zeros((h, w), dtype=bool)
    q: deque = deque()
    for x in range(w):
        for y in (0, h - 1):
            if plate[y, x]:
                visited[y, x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if plate[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((x, y))
    while q:
        x, y = q.popleft()
        a[y, x] = 0
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny, nx] and plate[ny, nx]:
                visited[ny, nx] = True
                q.append((nx, ny))
    out = rgba.copy()
    out[:, :, 3] = a
    return out


def remove_labels(rgba: np.ndarray, max_blob: int = 15000) -> np.ndarray:
    h, w = rgba.shape[:2]
    rgb = rgba[:, :, :3]
    a = rgba[:, :, 3]
    seed = is_label(rgb, a)
    visited = np.zeros((h, w), dtype=bool)
    out = rgba.copy()
    for y in range(h):
        for x in range(w):
            if not seed[y, x] or visited[y, x]:
                continue
            blob = []
            q = deque([(x, y)])
            visited[y, x] = True
            while q:
                cx, cy = q.popleft()
                blob.append((cx, cy))
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny, nx] and seed[ny, nx]:
                        visited[ny, nx] = True
                        q.append((nx, ny))
            if len(blob) > max_blob:
                continue
            ys = [p[1] for p in blob]
            ymid = 0.5 * (min(ys) + max(ys))
            # Labels near top/bottom; also kill small bright flecks anywhere
            if ymid < h * 0.22 or ymid > h * 0.78 or len(blob) < 4000:
                for cx, cy in blob:
                    out[cy, cx, 3] = 0
    return out


def crop_pad(rgba: np.ndarray, pad: int = 140) -> np.ndarray:
    mask = rgba[:, :, 3] > 8
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return rgba
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    h, w = rgba.shape[:2]
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(w, x1 + pad), min(h, y1 + pad)
    return rgba[y0:y1, x0:x1]


def clean_file(path: Path) -> Image.Image:
    rgba = np.array(Image.open(path).convert("RGBA"))
    # Force fully opaque RGB plate to be processable
    rgba = flood_clear_plate(rgba)
    rgba = remove_labels(rgba)
    rgba = crop_pad(rgba, pad=160)
    return Image.fromarray(rgba, "RGBA")


def extract_panel(sheet_path: Path, third: int = 0) -> Image.Image:
    rgb = np.array(Image.open(sheet_path).convert("RGB"))
    h, w = rgb.shape[:2]
    x0 = third * (w // 3)
    x1 = (third + 1) * (w // 3)
    panel = rgb[:, x0:x1].copy()
    # Scrub title / caption bands to plate color before key
    plate_c = tuple(int(x) for x in np.median(panel[:40, :].reshape(-1, 3), axis=0))
    panel[:75, :] = plate_c
    panel[int(h * 0.88) :, :] = plate_c
    rgba = np.dstack([panel, np.full(panel.shape[:2], 255, np.uint8)])
    rgba = flood_clear_plate(rgba)
    rgba = remove_labels(rgba)
    rgba = crop_pad(rgba, pad=160)
    return Image.fromarray(rgba, "RGBA")


def checkerboard(size, cell=20):
    w, h = size
    img = Image.new("RGB", (w, h), (190, 190, 190))
    dr = ImageDraw.Draw(img)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 0:
                dr.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(235, 235, 235))
    return img


def ink_stats(im: Image.Image):
    a = np.array(im)
    opq = a[:, :, 3] > 8
    lum = a[:, :, :3].mean(2)
    ink = int((opq & (lum < 14)).sum())
    cream = int((opq & (lum > 150)).sum())
    return int(opq.sum()), ink, cream


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REVIEW.mkdir(parents=True, exist_ok=True)

    arm = clean_file(SRC_DIR / "arm_neutral_source.png")
    leg = clean_file(SRC_DIR / "leg_neutral_source.png")

    # Prefer I19/I20 neutral panels when they retain more ink fill
    i19 = ROOT / "review" / "CHECKPOINT_I19_arm_construction.png"
    i20 = ROOT / "review" / "CHECKPOINT_I20_leg_construction.png"
    if i19.exists():
        alt = extract_panel(i19, 0)
        if ink_stats(alt)[1] >= ink_stats(arm)[1]:
            arm = alt
    if i20.exists():
        alt = extract_panel(i20, 0)
        if ink_stats(alt)[1] >= ink_stats(leg)[1]:
            leg = alt

    arm_path = OUT_DIR / "arm_clean.png"
    leg_path = OUT_DIR / "leg_clean.png"
    arm.save(arm_path)
    leg.save(leg_path)
    print("arm", arm.size, "opq/ink/cream", ink_stats(arm))
    print("leg", leg.size, "opq/ink/cream", ink_stats(leg))

    try:
        font = ImageFont.truetype("arial.ttf", 28)
        font_s = ImageFont.truetype("arial.ttf", 18)
    except Exception:
        font = ImageFont.load_default()
        font_s = font

    sheet = Image.new("RGBA", (1600, 1200), (20, 20, 18, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((40, 20), "CHECKPOINT I22 — Transparent limb asset inspection", fill=(255, 255, 255), font=font)
    draw.text(
        (40, 56),
        "Plate keyed; black ink + cream kept. No NEUTRAL/CHECKPOINT labels. Checker ≈ AE transparency grid.",
        fill=CREAM,
        font=font_s,
    )

    cells = [
        (40, 100, 780, 620, "ARM on checker", "checker", arm),
        (820, 100, 1560, 620, "ARM on dark", "dark", arm),
        (40, 660, 780, 1160, "LEG on checker", "checker", leg),
        (820, 660, 1560, 1160, "LEG on cream", "cream", leg),
    ]
    for x0, y0, x1, y1, title, mode, asset in cells:
        cw, ch = x1 - x0, y1 - y0
        if mode == "checker":
            bg = checkerboard((cw, ch)).convert("RGBA")
        elif mode == "cream":
            bg = Image.new("RGBA", (cw, ch), (*CREAM, 255))
        else:
            bg = Image.new("RGBA", (cw, ch), (*BLACK, 255))
        scale = min((cw - 48) / asset.width, (ch - 70) / asset.height, 1.35)
        aw, ah = max(1, int(asset.width * scale)), max(1, int(asset.height * scale))
        scaled = asset.resize((aw, ah), Image.Resampling.LANCZOS)
        ox, oy = (cw - aw) // 2, (ch - ah) // 2 + 8
        bg.alpha_composite(scaled, (ox, oy))
        sheet.alpha_composite(bg, (x0, y0))
        draw = ImageDraw.Draw(sheet)
        draw.rectangle([x0, y0, x1 - 1, y1 - 1], outline=CREAM, width=1)
        draw.text((x0 + 12, y0 + 8), title, fill=(255, 255, 255), font=font_s)

    out_sheet = REVIEW / "CHECKPOINT_I22_transparent_assets.png"
    sheet.convert("RGB").save(out_sheet, quality=95)
    print("sheet", out_sheet)
    (OUT_DIR / "README.txt").write_text(
        "Use arm_clean.png / leg_clean.png for AE I23–I24.\n"
        "Original arm_neutral_source.png / leg_neutral_source.png preserved.\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
