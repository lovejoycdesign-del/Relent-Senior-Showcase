"""Measure opaque bounds of Shot 12 walk parts and shoe attachment."""
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(
    r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase"
    r"\film\production\08-batch02\review\gate2_motion_r2\assets\shot12_articulated"
)
QA = Path(
    r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase"
    r"\film\production\08-batch02\review\gate2_motion_r2\_qa_shot12"
)
QA.mkdir(parents=True, exist_ok=True)


def bounds(path: Path):
    arr = np.array(Image.open(path).convert("RGBA"))
    a = arr[:, :, 3] > 20
    ys, xs = np.where(a)
    if len(xs) == 0:
        return "empty"
    return f"x={xs.min()}-{xs.max()} y={ys.min()}-{ys.max()} px={len(xs)}"


lines = []
for path in sorted(OUT.glob("shot12-*.png")):
    lines.append(f"{path.name}: {bounds(path)}")

# cream sole pixels on A left foot
foot = np.array(Image.open(OUT / "shot12-a-left-foot.png").convert("RGBA"))
cream = (
    (foot[:, :, 3] > 20)
    & (foot[:, :, 0] > 180)
    & (foot[:, :, 1] > 160)
    & (foot[:, :, 2] > 120)
    & (foot[:, :, 0] < 240)
)
ys, xs = np.where(cream)
lines.append(f"A left cream: x={xs.min()}-{xs.max()} y={ys.min()}-{ys.max()}" if len(xs) else "A left cream none")

shin = np.array(Image.open(OUT / "shot12-a-left-shin.png").convert("RGBA"))
a = shin[:, :, 3] > 20
# lowest 12 rows of shin artwork
ys, xs = np.where(a)
if len(ys):
    y_cut = ys.max() - 12
    band = a.copy()
    band[:y_cut] = False
    by, bx = np.where(band)
    lines.append(f"A left shin bottom band: x={bx.min()}-{bx.max()} y={by.min()}-{by.max()}")

# foot top band
fa = foot[:, :, 3] > 20
fys, fxs = np.where(fa)
if len(fys):
    top = fa.copy()
    top[fys.min() + 16 :] = False
    ty, tx = np.where(top)
    lines.append(f"A left foot top band: x={tx.min()}-{tx.max()} y={ty.min()}-{ty.max()}")

text = "\n".join(lines) + "\n"
(QA / "part_bounds.txt").write_text(text, encoding="utf-8")
print(text)
