from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
QA = OUT / "_qa_official"
W, H = 1920, 1080

def load(p):
    return np.array(Image.open(p).convert("RGBA"))

def over(dst, src):
    a = src[..., 3:4].astype(np.float32) / 255.0
    out = dst.astype(np.float32).copy()
    out[..., :3] = src[..., :3] * a + out[..., :3] * (1 - a)
    out[..., 3:4] = src[..., 3:4] + out[..., 3:4] * (1 - a)
    return np.clip(out, 0, 255).astype(np.uint8)

def stack(layers):
    c = np.zeros((H, W, 4), np.uint8)
    for L in layers:
        c = over(c, L)
    return c

def mag(comp):
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    return over(base, comp)[..., :3]

for tag, sub in (("before", "before_layers"), ("after", "corrected_layers")):
    folder = OUT / sub / "shot10"
    body = load(folder / "shot10-body.png")
    arm = load(folder / "shot10-scan-arm.png")
    carton = load(folder / "shot10-carton.png")
    comp = stack([carton, body, arm])
    rgb = mag(comp)
    box = (440, 400, 560, 500)
    x0, y0, x1, y1 = box
    im = Image.fromarray(rgb[y0:y1, x0:x1]).resize(((x1-x0)*4, (y1-y0)*4), Image.NEAREST)
    im.save(QA / f"10_{tag}_collar_rest_zoom.png")
    trans = comp[..., 3] < 20
    near = ndimage.binary_dilation(body[..., 3] > 60, iterations=3) & ndimage.binary_dilation(arm[..., 3] > 60, iterations=3)
    seam = trans & near
    seam[:400] = False
    seam[500:] = False
    seam[:, :440] = False
    seam[:, 560:] = False
    print(tag, "rest true-transparent seam", int(seam.sum()))
    # enclosed holes in shoulder box 500,400,760,640
    op = comp[..., 3] > 40
    filled = ndimage.binary_fill_holes(op)
    holes = filled & ~op
    holes[:400] = False
    holes[640:] = False
    holes[:, :500] = False
    holes[:, 760:] = False
    print(tag, "rest enclosed shoulder holes", int(holes.sum()))
print("wrote rest zooms")
