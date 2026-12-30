"""Draw a y-grid on Shot 12 source legs so ankle cuts can be placed."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\review\gate1_articulation_r2\corrected_layers\shot12"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot12-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot12"
QA.mkdir(parents=True, exist_ok=True)

bg = Image.open(BG).convert("RGBA")
cross = Image.open(SRC / "shot12-leg-crossing.png").convert("RGBA")
far = Image.open(SRC / "shot12-leg-far.png").convert("RGBA")
canvas = bg.copy()
canvas.alpha_composite(far)
canvas.alpha_composite(cross)
crop = canvas.crop((380, 560, 820, 1040)).convert("RGB")
draw = ImageDraw.Draw(crop)
for y in range(560, 1040, 20):
    yy = y - 560
    draw.line((0, yy, crop.width, yy), fill=(220, 40, 40), width=1)
    draw.text((4, yy + 1), str(y), fill=(255, 220, 80))
crop.save(QA / "source_legs_ygrid.png")

# stricter cream: warm sole, not pale line art
for name, im in (("cross", cross), ("far", far)):
    arr = np.array(im)
    cream = (
        (arr[:, :, 3] > 40)
        & (arr[:, :, 0] > 190)
        & (arr[:, :, 1] > 170)
        & (arr[:, :, 2] > 130)
        & (arr[:, :, 0] - arr[:, :, 2] > 20)
    )
    ys, xs = np.where(cream)
    print(name, "cream", (int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())) if len(xs) else None)
    a = arr[:, :, 3] > 20
    # width profile every 10 px in the lower leg
    for y in range(760, 1030, 10):
        xs = np.where(a[y])[0]
        if len(xs):
            print(f"{name} y={y} x={xs.min()}-{xs.max()} w={xs.max()-xs.min()}")
print("wrote", QA / "source_legs_ygrid.png")
