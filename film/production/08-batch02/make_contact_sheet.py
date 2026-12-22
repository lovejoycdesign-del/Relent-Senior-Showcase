"""Build Batch 2 contact sheet from rendered frames or still comps."""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
REVIEW = ROOT / "review"
EXPORT = ROOT / "ae" / "export"
LAYERED = ROOT / "assets" / "layered"
QA = ROOT / "assets" / "_qa"


def grab_from_video(path: Path, times):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    frames = []
    for t in times:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
        ok, frame = cap.read()
        if not ok:
            frames.append(None)
            continue
        frames.append(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    cap.release()
    return frames


def still_fallback(shot: int):
    bg = np.array(Image.open(LAYERED / f"shot{shot:02d}-bg.png").convert("RGB"))
    names = {
        7: ["figure"],
        8: ["figure", "forearm", "box"],
        9: ["figure", "box"],
        10: ["figure", "box", "scanner"],
        11: ["figure", "headhand"],
        12: ["figure"],
    }
    out = bg.copy()
    for name in names[shot]:
        layer = np.array(Image.open(LAYERED / f"shot{shot:02d}-{name}.png"))
        m = layer[:, :, 3] > 8
        out[m] = layer[:, :, :3][m]
    return out


def main():
    REVIEW.mkdir(parents=True, exist_ok=True)
    avi = EXPORT / "batch02_preview.avi"
    mp4 = REVIEW / "BATCH02_shots_07_12.mp4"
    labels = [
        (7, "THE WAREHOUSE", 1.5),
        (8, "HARD WORK", 8.0),
        (9, "THE GRIND", 13.5),
        (10, "SCANNING", 19.0),
        (11, "EXHAUSTION", 24.5),
        (12, "END OF SHIFT", 30.0),
    ]
    frames = []
    src = mp4 if mp4.exists() else avi
    if src.exists():
        grabbed = grab_from_video(src, [t for _, _, t in labels])
        for i, g in enumerate(grabbed):
            frames.append(g if g is not None else still_fallback(labels[i][0]))
    else:
        frames = [still_fallback(n) for n, _, _ in labels]

    thumb_w, thumb_h = 640, 360
    cols, rows = 3, 2
    pad = 24
    header = 72
    sheet_w = cols * thumb_w + (cols + 1) * pad
    sheet_h = header + rows * thumb_h + (rows + 1) * pad + rows * 36
    sheet = Image.new("RGB", (sheet_w, sheet_h), (8, 8, 8))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\impact.ttf", 36)
        small = ImageFont.truetype(r"C:\Windows\Fonts\impact.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
        small = font
    draw.text((pad, 18), "RELENT — BATCH 2  ·  SHOTS 07–12", fill=(232, 221, 197), font=font)

    for i, ((n, title, _), frame) in enumerate(zip(labels, frames)):
        r, c = divmod(i, cols)
        x = pad + c * (thumb_w + pad)
        y = header + pad + r * (thumb_h + pad + 36)
        im = Image.fromarray(frame).resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.text((x, y + thumb_h + 6), f"{n:02d}  {title}", fill=(232, 221, 197), font=small)

    out = REVIEW / "BATCH02_contact_sheet.jpg"
    sheet.save(out, quality=92)
    print("wrote", out)


if __name__ == "__main__":
    main()
