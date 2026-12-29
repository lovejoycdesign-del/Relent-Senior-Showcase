from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def stack(layers):
    c = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    for layer in layers:
        c = Image.alpha_composite(c, Image.fromarray(layer))
    return np.array(c)


def holes_of(comp):
    mask = comp[..., 3] > 20
    return ndimage.binary_fill_holes(mask) & ~mask


before = stack([
    load(OUT / "before_layers/shot12/shot12-contact-shadow.png"),
    load(OUT / "before_layers/shot12/shot12-leg-far.png"),
    load(OUT / "before_layers/shot12/shot12-leg-crossing.png"),
    load(OUT / "before_layers/shot12/shot12-torso.png"),
])
after = stack([
    load(OUT / "corrected_layers/shot12/shot12-contact-shadow.png"),
    load(OUT / "corrected_layers/shot12/shot12-leg-far.png"),
    load(OUT / "corrected_layers/shot12/shot12-leg-crossing.png"),
    load(OUT / "corrected_layers/shot12/shot12-torso.png"),
])
hb, ha = holes_of(before), holes_of(after)
print("before holes", int(hb.sum()), "after", int(ha.sum()), "new", int((ha & ~hb).sum()))
new = ha & ~hb
yy, xx = np.where(new)
if len(xx):
    print("new bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
    bins = {}
    for y, x in zip(yy, xx):
        bins.setdefault((int(x) // 40, int(y) // 40), 0)
        bins[(int(x) // 40, int(y) // 40)] += 1
    for k, n in sorted(bins.items(), key=lambda kv: -kv[1]):
        print(" ", k, n)

# also character-only without shadow, because shadow can close holes
before_c = stack([
    load(OUT / "before_layers/shot12/shot12-leg-far.png"),
    load(OUT / "before_layers/shot12/shot12-leg-crossing.png"),
    load(OUT / "before_layers/shot12/shot12-torso.png"),
])
after_c = stack([
    load(OUT / "corrected_layers/shot12/shot12-leg-far.png"),
    load(OUT / "corrected_layers/shot12/shot12-leg-crossing.png"),
    load(OUT / "corrected_layers/shot12/shot12-torso.png"),
])
print("char before holes", int(holes_of(before_c).sum()), "after", int(holes_of(after_c).sum()))
print("new char holes", int((holes_of(after_c) & ~holes_of(before_c)).sum()))
