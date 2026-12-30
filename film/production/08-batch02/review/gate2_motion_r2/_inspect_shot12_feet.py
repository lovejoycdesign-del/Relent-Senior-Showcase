from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_inspect_frames"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot12"
OUT.mkdir(parents=True, exist_ok=True)

frames = sorted(SRC.glob("shot12_t*.png"))
rows = []
for path in frames:
    im = Image.open(path).convert("RGB")
    crop = im.crop((360, 540, 980, 1060))
    crop.save(OUT / f"legs_{path.stem}.png")
    arr = np.array(im)
    # cream sole-ish pixels in the lower band
    band = arr[860:1040, 300:1100]
    cream = (band[:, :, 0] > 170) & (band[:, :, 1] > 150) & (band[:, :, 2] > 120)
    ys, xs = np.where(cream)
    if len(xs):
        rows.append(
            f"{path.name} cream n={len(xs)} x={xs.min()+300}-{xs.max()+300} y={ys.min()+860}-{ys.max()+860} cx={int(xs.mean())+300}"
        )
    else:
        rows.append(f"{path.name} no cream")

# contact sheet of leg crops
crops = [Image.open(OUT / f"legs_{p.stem}.png") for p in frames[:8]]
w, h = crops[0].size
sheet = Image.new("RGB", (w * 4, h * 2), (0, 0, 0))
for i, c in enumerate(crops):
    sheet.paste(c, ((i % 4) * w, (i // 4) * h))
sheet.save(OUT / "shot12_cycle_legs_sheet.jpg", quality=90)
(OUT / "foot_measure.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
print("\n".join(rows))
