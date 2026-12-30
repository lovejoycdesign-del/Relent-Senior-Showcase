"""Locate the remaining Shot 11 +3 cream thread and Shot 10 rest seam pixels."""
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

def rot(arr, pivot, angle):
    return np.array(Image.fromarray(arr, "RGBA").rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False))

def mag(comp):
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    return over(base, comp)[..., :3]

body = load(OUT / "corrected_layers" / "shot11" / "shot11-body.png")
head = load(OUT / "corrected_layers" / "shot11" / "shot11-head-support.png")
body_b = load(OUT / "before_layers" / "shot11" / "shot11-body.png")
head_b = load(OUT / "before_layers" / "shot11" / "shot11-head-support.png")
neck = (848, 642)
hd = rot(head, neck, 3)
hd_b = rot(head_b, neck, 3)
comp = stack([body, hd])
comp_b = stack([body_b, hd_b])
# cream pixels in cuff box that sit outside the rotated head
box = (680, 600, 780, 680)
x0, y0, x1, y1 = box
cream = (comp[..., 0] > 170) & (comp[..., 1] > 160) & (comp[..., 2] > 140) & (comp[..., 3] > 40)
outside = hd[..., 3] < 40
thread = cream & outside
thread[:y0] = False
thread[y1:] = False
thread[:, :x0] = False
thread[:, x1:] = False
ys, xs = np.where(thread)
print("after +3 cream outside head in cuff box", len(xs))
for x, y in list(zip(xs.tolist(), ys.tolist()))[:30]:
    print(" ", x, y, "comp", comp[y, x].tolist(), "body", body[y, x].tolist(), "head", hd[y, x].tolist())
mark = mag(comp).copy()
mark[thread] = (0, 255, 0)
im = Image.fromarray(mark[y0:y1, x0:x1]).resize(((x1-x0)*4, (y1-y0)*4), Image.NEAREST)
im.save(QA / "11_after_p3_cream_outside_head.png")

cream_b = (comp_b[..., 0] > 170) & (comp_b[..., 1] > 160) & (comp_b[..., 2] > 140) & (comp_b[..., 3] > 40)
outside_b = hd_b[..., 3] < 40
thread_b = cream_b & outside_b
thread_b[:y0] = False
thread_b[y1:] = False
thread_b[:, :x0] = False
thread_b[:, x1:] = False
print("before +3 cream outside head in cuff box", int(thread_b.sum()))

# rest -3 same
for ang in (0, -3):
    h = head if ang == 0 else rot(head, neck, ang)
    c = stack([body, h])
    cream = (c[..., 0] > 170) & (c[..., 1] > 160) & (c[..., 2] > 140) & (c[..., 3] > 40)
    outside = h[..., 3] < 40
    t = cream & outside
    t[:y0] = False
    t[y1:] = False
    t[:, :x0] = False
    t[:, x1:] = False
    print(f"after {ang:+d} cream outside head", int(t.sum()))

# shot 10 rest seam location
body10 = load(OUT / "corrected_layers" / "shot10" / "shot10-body.png")
arm10 = load(OUT / "corrected_layers" / "shot10" / "shot10-scan-arm.png")
carton = load(OUT / "corrected_layers" / "shot10" / "shot10-carton.png")
comp10 = stack([carton, body10, arm10])
trans = comp10[..., 3] < 20
near = ndimage.binary_dilation(body10[..., 3] > 60, iterations=3) & ndimage.binary_dilation(arm10[..., 3] > 60, iterations=3)
seam = trans & near
seam[:400] = False
seam[500:] = False
seam[:, :440] = False
seam[:, 560:] = False
ys, xs = np.where(seam)
print("shot10 after rest seam", len(xs), "bbox", int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()) if len(xs) else None)
lab, n = ndimage.label(seam)
if n:
    sizes = ndimage.sum(seam, lab, range(1, n+1))
    print(" components", n, "largest", int(max(sizes)))
mark = mag(comp10).copy()
mark[seam] = (0, 255, 0)
Image.fromarray(mark[400:500, 440:560]).resize((480, 400), Image.NEAREST).save(QA / "10_after_rest_seam_marked.png")
