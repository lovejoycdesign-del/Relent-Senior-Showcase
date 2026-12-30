"""Map Shot 10 collar crack pixels on the after composite."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
body = np.array(Image.open(OUT / "corrected_layers/shot10/shot10-body.png").convert("RGBA"))
arm = np.array(Image.open(OUT / "corrected_layers/shot10/shot10-scan-arm.png").convert("RGBA"))
bb = np.array(Image.open(OUT / "before_layers/shot10/shot10-body.png").convert("RGBA"))
ba = np.array(Image.open(OUT / "before_layers/shot10/shot10-scan-arm.png").convert("RGBA"))


def stack(b, a):
    canvas = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    canvas = Image.alpha_composite(canvas, Image.fromarray(b))
    canvas = Image.alpha_composite(canvas, Image.fromarray(a))
    return np.array(canvas)


def rot(a, ang):
    if ang == 0:
        return a
    return np.array(Image.fromarray(a).rotate(ang, resample=Image.BICUBIC, center=(568, 448), expand=False))


def show(tag, comp):
    # collar band
    a = comp[..., 3]
    zone = np.zeros(a.shape, dtype=bool)
    zone[390:460, 470:700] = True
    hole = zone & (a < 20)
    near = ndimage.binary_dilation(a > 40, iterations=1)
    crack = hole & near
    # enclosed holes in the character
    mask = a > 20
    filled = ndimage.binary_fill_holes(mask)
    enclosed = zone & filled & ~mask
    print(tag, "near-hole", int(crack.sum()), "enclosed", int(enclosed.sum()))
    yy, xx = np.where(enclosed)
    if len(xx):
        print("  enclosed bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()), "n", len(xx))
    yy, xx = np.where(crack)
    if len(xx):
        print("  crack bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        # rows with most crack
        for y in range(int(yy.min()), int(yy.max()) + 1):
            xs = xx[yy == y]
            if len(xs) >= 2:
                print(f"  y{y} x{int(xs.min())}-{int(xs.max())} n{len(xs)}")


for ang in (0, 5, -5):
    show(f"before {ang}", stack(bb, rot(ba, ang)))
    show(f"after {ang}", stack(body, rot(arm, ang)))

# dump a small ascii of after +5 alpha in the crack band
comp = stack(body, rot(arm, 5))
print("--- after +5 alpha rows 400-430, cols 500-580 ---")
for y in range(400, 432):
    row = ""
    for x in range(500, 580):
        a = int(comp[y, x, 3])
        if a < 20:
            row += "."
        elif a < 200:
            row += "+"
        else:
            rgb = comp[y, x, :3]
            row += "C" if int(rgb.min()) > 140 else "#"
    print(f"{y} {row}")
