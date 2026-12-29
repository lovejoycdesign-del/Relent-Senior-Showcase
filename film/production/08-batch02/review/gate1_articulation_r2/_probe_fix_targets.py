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
    if ang == 0:
        return a
    return np.array(Image.fromarray(a).rotate(ang, resample=Image.BICUBIC, center=pivot, expand=False))


body = load(OUT / "corrected_layers/shot11/shot11-body.png")
head = load(OUT / "corrected_layers/shot11/shot11-head-support.png")
rest_head = head
for ang in (3, -3):
    hr = rot(head, (848, 642), ang)
    exposed = cream(body) & (hr[..., 3] < 40)
    dup = exposed & ndimage.binary_dilation(cream(hr), iterations=6)
    # also covered at rest by head?
    covered_rest = cream(body) & (rest_head[..., 3] > 40)
    revealed = dup & (rest_head[..., 3] < 40)
    hidden_rest = dup & (rest_head[..., 3] >= 40)
    print("11", ang, "dup", int(dup.sum()), "covered at rest", int(hidden_rest.sum()), "already visible at rest", int((dup & (rest_head[..., 3] < 40)).sum()))
    yy, xx = np.where(dup & (rest_head[..., 3] >= 40))
    print("  hidden-rest coords:")
    for y, x in list(zip(yy, xx))[:40]:
        print("   ", int(x), int(y), "rest head a", int(rest_head[y, x, 3]))
    yy, xx = np.where(revealed)
    # print collar-band only
    collar = revealed.copy()
    collar[:600] = False
    collar[740:] = False
    collar[:, :640] = False
    collar[:, 980] = False
    print("  revealed in collar band", int(collar.sum()))
    yy, xx = np.where(collar)
    for y, x in zip(yy, xx):
        print("   ", int(x), int(y))

# shot 12 hole owners
shadow = load(OUT / "corrected_layers/shot12/shot12-contact-shadow.png")
far = load(OUT / "corrected_layers/shot12/shot12-leg-far.png")
cross = load(OUT / "corrected_layers/shot12/shot12-leg-crossing.png")
torso = load(OUT / "corrected_layers/shot12/shot12-torso.png")
bf = load(OUT / "before_layers/shot12/shot12-leg-far.png")
bc = load(OUT / "before_layers/shot12/shot12-leg-crossing.png")
bt = load(OUT / "before_layers/shot12/shot12-torso.png")

def stack(layers):
    c = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    for layer in layers:
        c = Image.alpha_composite(c, Image.fromarray(layer))
    return np.array(c)

after = stack([shadow, far, cross, torso])
mask = after[..., 3] > 20
holes = ndimage.binary_fill_holes(mask) & ~mask
zone = np.zeros(mask.shape, dtype=bool)
zone[530:720, 500:740] = True
holes &= zone
yy, xx = np.where(holes)
print("holes", len(xx))
for y, x in zip(yy, xx):
    owners = []
    for name, layer, before in (("far", far, bf), ("cross", cross, bc), ("torso", torso, bt)):
        if before[y, x, 3] > 8:
            owners.append(f"{name} before {before[y, x].tolist()} after a {int(layer[y, x, 3])}")
    print(int(x), int(y), owners)
