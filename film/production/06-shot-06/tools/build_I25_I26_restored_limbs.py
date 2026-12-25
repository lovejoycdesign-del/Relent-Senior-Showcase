"""
I25/I26 — Restore limb artwork from I19/I20 (plate key only) + hard opaque-overlap
segments for FK (no semi-transparent feather bands that darken seams).
Also builds large I25 inspection sheet comparing to I19–I21.
"""
from __future__ import annotations

from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\06-shot-06")
OUT = ROOT / "layers" / "character_I25_I27"
SEG = OUT / "segments"
REVIEW = ROOT / "review" / "I25_I27_ae"
CREAM = (232, 221, 197)
INK = (8, 8, 8)


def is_plate(rgb: np.ndarray) -> np.ndarray:
    """Charcoal presentation plate only — never pure black ink or cream."""
    lum = rgb.astype(np.float32).mean(axis=2)
    chroma = rgb.max(2).astype(np.float32) - rgb.min(2).astype(np.float32)
    return (lum >= 14.0) & (lum <= 55.0) & (chroma <= 28.0)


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


def remove_edge_labels(rgba: np.ndarray) -> np.ndarray:
    """Remove bright/mid label blobs near top/bottom only — never cream folds mid-limb."""
    h, w = rgba.shape[:2]
    rgb = rgba[:, :, :3].astype(np.float32)
    a = rgba[:, :, 3]
    lum = rgb.mean(2)
    chroma = rgb.max(2) - rgb.min(2)
    ys = np.arange(h)[:, None]
    near_edge = (ys < h * 0.14) | (ys > h * 0.86)
    # Labels: bright low-chroma OR mid-gray text on plate residue
    seed = (a > 8) & near_edge & (
        ((lum >= 140) & (chroma <= 55)) | ((lum >= 45) & (lum <= 130) & (chroma <= 40))
    )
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
            if len(blob) < 25000:
                for cx, cy in blob:
                    out[cy, cx, 3] = 0
    return out


def crop_pad(rgba: np.ndarray, pad: int = 180) -> np.ndarray:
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


def extract_neutral_panel(sheet: Path, third: int = 0) -> np.ndarray:
    rgb = np.array(Image.open(sheet).convert("RGB"))
    h, w = rgb.shape[:2]
    x0 = third * (w // 3)
    x1 = (third + 1) * (w // 3)
    panel = rgb[:, x0:x1].copy()
    plate_c = tuple(int(v) for v in np.median(panel[:50].reshape(-1, 3), axis=0))
    panel[:80, :] = plate_c
    panel[int(h * 0.87) :, :] = plate_c
    rgba = np.dstack([panel, np.full(panel.shape[:2], 255, np.uint8)])
    rgba = flood_clear_plate(rgba)
    rgba = remove_edge_labels(rgba)
    # Force intended ink/cream fully opaque where alpha survived
    keep = rgba[:, :, 3] > 8
    rgba[keep, 3] = 255
    return crop_pad(rgba, pad=200)


def hard_split(rgba: np.ndarray, joint_y: float, keep_above: bool, overlap: int = 10) -> np.ndarray:
    """
    Hard split with opaque overlap band (both sides a=255 in overlap).
    Avoids semi-transparent feather darkening. Upper drawn on top covers seam.
    """
    h, w = rgba.shape[:2]
    out = rgba.copy()
    j = int(joint_y)
    a = out[:, :, 3].astype(np.float32)
    if keep_above:
        # Keep y < j+overlap; clear below
        for y in range(h):
            if y >= j + overlap:
                a[y, :] = 0
    else:
        # Keep y > j-overlap; clear above
        for y in range(h):
            if y <= j - overlap:
                a[y, :] = 0
    out[:, :, 3] = a.astype(np.uint8)
    # Re-opaque surviving art
    keep = out[:, :, 3] > 8
    out[keep, 3] = 255
    return out


def checkerboard(size, cell=18):
    w, h = size
    img = Image.new("RGB", (w, h), (185, 185, 185))
    dr = ImageDraw.Draw(img)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 0:
                dr.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(230, 230, 230))
    return img


def fit(im: Image.Image, box_w: int, box_h: int) -> Image.Image:
    sc = min(box_w / im.width, box_h / im.height)
    nw, nh = max(1, int(im.width * sc)), max(1, int(im.height * sc))
    return im.resize((nw, nh), Image.Resampling.LANCZOS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    SEG.mkdir(parents=True, exist_ok=True)
    REVIEW.mkdir(parents=True, exist_ok=True)

    arm = extract_neutral_panel(ROOT / "review" / "CHECKPOINT_I19_arm_construction.png", 0)
    leg = extract_neutral_panel(ROOT / "review" / "CHECKPOINT_I20_leg_construction.png", 0)

    # Upscale ~1.5x for reviewability while keeping crisp nearest for ink edges then LANCZOS
    def up(rgba, scale=1.6):
        im = Image.fromarray(rgba, "RGBA")
        nw, nh = int(im.width * scale), int(im.height * scale)
        return np.array(im.resize((nw, nh), Image.Resampling.NEAREST))

    arm = up(arm, 1.75)
    leg = up(leg, 1.75)

    arm_path = OUT / "arm_restored.png"
    leg_path = OUT / "leg_restored.png"
    Image.fromarray(arm).save(arm_path)
    Image.fromarray(leg).save(leg_path)
    print("arm", arm.shape, "opq", int((arm[:, :, 3] > 8).sum()))
    print("leg", leg.shape, "opq", int((leg[:, :, 3] > 8).sum()))

    ah = arm.shape[0]
    lh = leg.shape[0]
    elbow, wrist = ah * 0.40, ah * 0.70
    knee, ankle = lh * 0.42, lh * 0.78
    overlap = 12

    parts = {
        "arm_upper.png": hard_split(arm, elbow, True, overlap),
        "arm_forearm.png": hard_split(hard_split(arm, elbow, False, overlap), wrist, True, overlap),
        "arm_hand.png": hard_split(arm, wrist, False, overlap),
        "leg_thigh.png": hard_split(leg, knee, True, overlap),
        "leg_shin.png": hard_split(hard_split(leg, knee, False, overlap), ankle, True, overlap),
        "leg_foot.png": hard_split(leg, ankle, False, overlap),
        "arm_full.png": arm,
        "leg_full.png": leg,
    }
    for name, arr in parts.items():
        Image.fromarray(arr).save(SEG / name)
        print("seg", name, arr.shape[1], arr.shape[0], "opq", int((arr[:, :, 3] > 8).sum()))

    # ----- I25 large inspection sheet vs I19–I21 -----
    try:
        font = ImageFont.truetype("arial.ttf", 36)
        font_s = ImageFont.truetype("arial.ttf", 22)
    except Exception:
        font = ImageFont.load_default()
        font_s = font

    sheet_w, sheet_h = 2400, 1600
    sheet = Image.new("RGB", (sheet_w, sheet_h), (18, 18, 16))
    dr = ImageDraw.Draw(sheet)
    dr.text((40, 24), "CHECKPOINT I25 — Restored transparent assets (large)", fill=(255, 255, 255), font=font)
    dr.text(
        (40, 72),
        "Plate keyed only (keep black ink + cream). Equal-scale compare to I19/I20. Checker = AE transparency stand-in.",
        fill=CREAM,
        font=font_s,
    )

    i19 = Image.open(ROOT / "review" / "CHECKPOINT_I19_arm_construction.png").convert("RGB")
    i20 = Image.open(ROOT / "review" / "CHECKPOINT_I20_leg_construction.png").convert("RGB")
    # Crop I19/I20 neutral thirds for equal-scale compare
    i19n = i19.crop((0, 80, i19.width // 3, int(i19.height * 0.87)))
    i20n = i20.crop((0, 80, i20.width // 3, int(i20.height * 0.87)))

    arm_im = Image.fromarray(arm, "RGBA")
    leg_im = Image.fromarray(leg, "RGBA")

    cells = [
        (40, 120, 780, 1180, "I19 NEUTRAL ref", "rgb", i19n),
        (820, 120, 1560, 1180, "I25 ARM restored @ checker", "checker", arm_im),
        (1600, 120, 2340, 1180, "I25 ARM on dark", "dark", arm_im),
        (40, 1220, 780, 1560, "I20 NEUTRAL ref", "rgb", i20n),
        (820, 1220, 1560, 1560, "I25 LEG restored @ checker", "checker", leg_im),
        (1600, 1220, 2340, 1560, "I25 LEG on cream", "cream", leg_im),
    ]
    # Fix layout: make lower row taller - rebuild as 2x3 with larger limbs
    sheet = Image.new("RGB", (2600, 2000), (18, 18, 16))
    dr = ImageDraw.Draw(sheet)
    dr.text((40, 20), "CHECKPOINT I25 — Restored transparent assets (large)", fill=(255, 255, 255), font=font)
    dr.text(
        (40, 68),
        "Equal-scale vs I19/I20 neutral. Plate keyed; black+cream preserved. No feather-key of ink.",
        fill=CREAM,
        font=font_s,
    )

    cells = [
        (40, 110, 860, 1000, "I19 NEUTRAL (ref)", "rgb", i19n),
        (900, 110, 1720, 1000, "I25 ARM @ checker (large)", "checker", arm_im),
        (1760, 110, 2560, 1000, "I25 ARM @ dark", "dark", arm_im),
        (40, 1040, 860, 1940, "I20 NEUTRAL (ref)", "rgb", i20n),
        (900, 1040, 1720, 1940, "I25 LEG @ checker (large)", "checker", leg_im),
        (1760, 1040, 2560, 1940, "I25 LEG @ cream", "cream", leg_im),
    ]
    for x0, y0, x1, y1, title, mode, asset in cells:
        cw, ch = x1 - x0, y1 - y0
        if mode == "checker":
            bg = checkerboard((cw, ch)).convert("RGBA")
            a = fit(asset.convert("RGBA"), cw - 40, ch - 50)
            bg.alpha_composite(a, ((cw - a.width) // 2, (ch - a.height) // 2 + 10))
            sheet.paste(bg.convert("RGB"), (x0, y0))
        elif mode == "dark":
            bg = Image.new("RGBA", (cw, ch), (*INK, 255))
            a = fit(asset.convert("RGBA"), cw - 40, ch - 50)
            bg.alpha_composite(a, ((cw - a.width) // 2, (ch - a.height) // 2 + 10))
            sheet.paste(bg.convert("RGB"), (x0, y0))
        elif mode == "cream":
            bg = Image.new("RGBA", (cw, ch), (*CREAM, 255))
            a = fit(asset.convert("RGBA"), cw - 40, ch - 50)
            bg.alpha_composite(a, ((cw - a.width) // 2, (ch - a.height) // 2 + 10))
            sheet.paste(bg.convert("RGB"), (x0, y0))
        else:
            bg = Image.new("RGB", (cw, ch), (28, 28, 26))
            a = fit(asset.convert("RGB"), cw - 40, ch - 50)
            bg.paste(a, ((cw - a.width) // 2, (ch - a.height) // 2 + 10))
            sheet.paste(bg, (x0, y0))
        dr = ImageDraw.Draw(sheet)
        dr.rectangle([x0, y0, x1 - 1, y1 - 1], outline=CREAM, width=2)
        dr.text((x0 + 14, y0 + 10), title, fill=(255, 255, 255), font=font_s)

    out25 = REVIEW / "CHECKPOINT_I25_restored_assets.png"
    sheet.save(out25, quality=95)
    print("wrote", out25)

    # I26 joint closeups — stack upper/fore at elbow etc on checker at large scale
    close = Image.new("RGB", (2400, 1400), (18, 18, 16))
    dr = ImageDraw.Draw(close)
    dr.text((40, 20), "CHECKPOINT I26 — Joint closeups (opaque-overlap FK segments)", fill=(255, 255, 255), font=font)
    dr.text(
        (40, 68),
        "Hard splits + opaque overlap (no semi-transparent feather bands). Upper layer covers seam.",
        fill=CREAM,
        font=font_s,
    )

    def stack_at_joint(full, upper, lower, joint_frac, zoom_box):
        """Composite upper over lower on checker, crop around joint."""
        H, W = full.shape[:2]
        jy = int(H * joint_frac)
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        canvas.alpha_composite(Image.fromarray(lower, "RGBA"))
        canvas.alpha_composite(Image.fromarray(upper, "RGBA"))
        y0 = max(0, jy - zoom_box)
        y1 = min(H, jy + zoom_box)
        # content x
        a = np.array(canvas)[:, :, 3] > 8
        xs = np.where(a[y0:y1].any(0))[0]
        if len(xs) == 0:
            return canvas.crop((0, y0, W, y1))
        x0 = max(0, int(xs.min()) - 40)
        x1 = min(W, int(xs.max()) + 40)
        return canvas.crop((x0, y0, x1, y1))

    joints = [
        ("ELBOW stack", parts["arm_upper.png"], parts["arm_forearm.png"], arm, 0.40),
        ("WRIST stack", parts["arm_forearm.png"], parts["arm_hand.png"], arm, 0.70),
        ("KNEE stack", parts["leg_thigh.png"], parts["leg_shin.png"], leg, 0.42),
        ("ANKLE stack", parts["leg_shin.png"], parts["leg_foot.png"], leg, 0.78),
    ]
    for i, (title, up_a, lo_a, full, jf) in enumerate(joints):
        col = i % 4
        x0 = 40 + col * 580
        y0 = 120
        x1 = x0 + 560
        y1 = 1320
        crop = stack_at_joint(full, up_a, lo_a, jf, zoom_box=220)
        # enlarge
        cell_w, cell_h = x1 - x0, y1 - y0 - 40
        bg = checkerboard((cell_w, cell_h)).convert("RGBA")
        sc = min((cell_w - 20) / crop.width, (cell_h - 20) / crop.height) * 0.95
        # prefer large
        sc = max(sc, 2.5) if crop.width < 200 else sc
        sc = min((cell_w - 20) / crop.width, (cell_h - 20) / crop.height)
        r = crop.resize((max(1, int(crop.width * sc)), max(1, int(crop.height * sc))), Image.Resampling.NEAREST)
        bg.alpha_composite(r, ((cell_w - r.width) // 2, (cell_h - r.height) // 2))
        close.paste(bg.convert("RGB"), (x0, y0))
        dr = ImageDraw.Draw(close)
        dr.rectangle([x0, y0, x1 - 1, y1 - 41], outline=CREAM, width=2)
        dr.text((x0 + 12, y1 - 36), title, fill=(255, 255, 255), font=font_s)

    out26 = REVIEW / "CHECKPOINT_I26_joint_closeups.png"
    close.save(out26, quality=95)
    print("wrote", out26)


if __name__ == "__main__":
    main()
