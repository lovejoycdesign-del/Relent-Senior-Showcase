from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def cream(a):
    return (a[..., 3] > 40) & (a[..., :3].astype(np.int16).min(axis=2) > 140)


def rot(a, pivot, ang):
    return np.array(Image.fromarray(a).rotate(ang, resample=Image.BICUBIC, center=pivot, expand=False))


def stack(layers):
    c = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    for layer in layers:
        c = Image.alpha_composite(c, Image.fromarray(layer))
    return np.array(c)


body = load(OUT / "corrected_layers/shot11/shot11-body.png")
head = load(OUT / "corrected_layers/shot11/shot11-head-support.png")
for ang in (3, -3):
    hr = rot(head, (848, 642), ang)
    exposed = cream(body) & (hr[..., 3] < 40)
    dup = exposed & ndimage.binary_dilation(cream(hr), iterations=6)
    yy, xx = np.where(dup)
    print("11", ang, "bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()), "n", len(xx))
    # cluster by 40px
    order = np.lexsort((xx, yy))
    # print unique 8px bins
    bins = {}
    for y, x in zip(yy, xx):
        key = (int(x) // 20, int(y) // 20)
        bins[key] = bins.get(key, 0) + 1
    for key, n in sorted(bins.items(), key=lambda kv: -kv[1])[:12]:
        print("  bin", key, n)

shadow = load(OUT / "corrected_layers/shot12/shot12-contact-shadow.png")
far = load(OUT / "corrected_layers/shot12/shot12-leg-far.png")
cross = load(OUT / "corrected_layers/shot12/shot12-leg-crossing.png")
torso = load(OUT / "corrected_layers/shot12/shot12-torso.png")
before_far = load(OUT / "before_layers/shot12/shot12-leg-far.png")
before_cross = load(OUT / "before_layers/shot12/shot12-leg-crossing.png")
before_torso = load(OUT / "before_layers/shot12/shot12-torso.png")
after = stack([shadow, far, cross, torso])
before = stack([shadow, before_far, before_cross, before_torso])

zone = np.zeros(after.shape[:2], dtype=bool)
zone[530:720, 500:740] = True
mask = after[..., 3] > 20
filled = ndimage.binary_fill_holes(mask)
enclosed = zone & filled & ~mask
yy, xx = np.where(enclosed)
print("12 holes", len(xx))
bins = {}
for y, x in zip(yy, xx):
    key = (int(x) // 8, int(y) // 8)
    bins.setdefault(key, []).append((int(x), int(y)))
for key, pts in sorted(bins.items(), key=lambda kv: -len(kv[1])):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x, y = pts[0]
    print(f"  n{len(pts)} bbox {min(xs)},{min(ys)}-{max(xs)},{max(ys)} sample before a {int(before[y, x, 3])} rgb {before[y, x, :3].tolist()} after a {int(after[y, x, 3])}")

# were those hole pixels opaque warehouse in before?
lost = enclosed & (before[..., 3] > 20)
print("holes that were opaque before", int(lost.sum()))
if lost.any():
    cols = before[lost][:, :3].astype(np.int16)
    print("  mean rgb", cols.mean(axis=0).tolist(), "min", cols.min(), "max", cols.max())
