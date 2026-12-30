"""Who owns remaining Shot 11 cream lines after head movement."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
body = np.array(Image.open(OUT / "corrected_layers/shot11/shot11-body.png").convert("RGBA"))
head = np.array(Image.open(OUT / "corrected_layers/shot11/shot11-head-support.png").convert("RGBA"))
bb = np.array(Image.open(OUT / "before_layers/shot11/shot11-body.png").convert("RGBA"))
bh = np.array(Image.open(OUT / "before_layers/shot11/shot11-head-support.png").convert("RGBA"))


def cream(a):
    return (a[..., 3] > 40) & (a[..., :3].astype(np.int16).min(axis=2) > 140)


def rot(a, ang):
    if ang == 0:
        return a
    return np.array(Image.fromarray(a).rotate(ang, resample=Image.BICUBIC, center=(848, 642), expand=False))


def report(tag, b, h, ang):
    hr = rot(h, ang)
    # body cream not covered by opaque head
    exposed = cream(b) & (hr[..., 3] < 40)
    # body cream near head cream, exposed — duplicate candidate
    near = ndimage.binary_dilation(cream(hr), iterations=6)
    dup = exposed & near
    boxes = {
        "collar": (620, 720, 560, 900),
        "cuff": (680, 820, 700, 980),
    }
    print(tag, ang)
    for name, (y0, y1, x0, x1) in boxes.items():
        m = np.zeros(b.shape[:2], dtype=bool)
        m[y0:y1, x0:x1] = True
        print(f"  {name} exposed body cream {int((exposed & m).sum())} near-head {int((dup & m).sum())}")
        yy, xx = np.where(dup & m)
        if len(xx):
            print(f"    bbox {int(xx.min())} {int(yy.min())} {int(xx.max())} {int(yy.max())}")


for ang in (0, 3, -3):
    report("before", bb, bh, ang)
    report("after", body, head, ang)

# hair gap
def stack(b, h):
    c = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    c = Image.alpha_composite(c, Image.fromarray(b))
    c = Image.alpha_composite(c, Image.fromarray(h))
    return np.array(c)

for tag, b, h in (("before", bb, bh), ("after", body, head)):
    for ang in (0, 3, -3):
        comp = stack(b, rot(h, ang))
        zone = np.zeros(comp.shape[:2], dtype=bool)
        zone[480:700, 600:820] = True
        mask = comp[..., 3] > 20
        filled = ndimage.binary_fill_holes(mask)
        enclosed = zone & filled & ~mask
        print(tag, ang, "hair/shoulder enclosed holes", int(enclosed.sum()))
