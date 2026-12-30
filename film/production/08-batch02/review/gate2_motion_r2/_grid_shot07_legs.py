"""Grid and width-profile the distant Shot 07 walker."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\assets\layered_repaired_chatgpt\RELENT_Batch02_Repaired_Review\02_articulation_candidates\shot07"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot07-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot07"
QA.mkdir(parents=True, exist_ok=True)

bg = Image.open(BG).convert("RGBA")
torso = Image.open(SRC / "shot07-torso.png").convert("RGBA")
far = Image.open(SRC / "shot07-leg-far.png").convert("RGBA")
cross = Image.open(SRC / "shot07-leg-crossing.png").convert("RGBA")
shadow = Image.open(SRC / "shot07-contact-shadow.png").convert("RGBA")
canvas = bg.copy()
canvas.alpha_composite(shadow)
canvas.alpha_composite(far)
canvas.alpha_composite(cross)
canvas.alpha_composite(torso)
canvas.convert("RGB").save(QA / "shot07_rest_full.png")
crop = canvas.crop((700, 760, 860, 1020)).resize((640, 1040), Image.Resampling.NEAREST).convert("RGB")
draw = ImageDraw.Draw(crop)
for y in range(760, 1020, 5):
    yy = (y - 760) * 4
    draw.line((0, yy, crop.width, yy), fill=(200, 40, 40), width=1)
    if y % 10 == 0:
        draw.text((4, yy + 1), str(y), fill=(255, 220, 80))
crop.save(QA / "shot07_legs_ygrid.png")

for name, im in (("far", far), ("cross", cross), ("torso", torso)):
    arr = np.array(im)
    a = arr[:, :, 3] > 20
    ys, xs = np.where(a)
    print(name, f"bbox {xs.min()}-{xs.max()} {ys.min()}-{ys.max()}")
    for y in range(int(ys.min()), int(ys.max()) + 1, 2):
        row = np.where(a[y])[0]
        if len(row):
            print(f"{name} y={y} x={row.min()}-{row.max()} w={row.max()-row.min()}")
print("wrote grid")
