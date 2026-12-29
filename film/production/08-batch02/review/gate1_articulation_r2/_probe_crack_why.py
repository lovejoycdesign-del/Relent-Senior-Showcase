from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
W, H = 1920, 1080
shoulder = (568, 448)
box = (450, 390, 560, 490)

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

def rot(arr, angle):
    return np.array(Image.fromarray(arr, "RGBA").rotate(angle, resample=Image.BICUBIC, center=shoulder, expand=False))

body = load(OUT / "corrected_layers" / "shot10" / "shot10-body.png")
arm = load(OUT / "corrected_layers" / "shot10" / "shot10-scan-arm.png")
carton = load(OUT / "corrected_layers" / "shot10" / "shot10-carton.png")
# body already has the 11 px paint; reload before? current is after 11. Use current.
x0, y0, x1, y1 = box
ar = rot(arm, 5)
comp = stack([carton, body, ar])
opaque = comp[..., 3] > 180
closed = ndimage.binary_closing(opaque, structure=np.ones((7, 7)))
add = closed & ~opaque
add[:y0] = False
add[y1:] = False
add[:, :x0] = False
add[:, x1:] = False
ys, xs = np.where(add)
print("remaining +5", len(xs))
cream = 0
for x, y in zip(xs.tolist(), ys.tolist()):
    b = body[y, x]
    a = ar[y, x]
    c = comp[y, x]
    is_cream = b[3] > 40 and min(b[:3]) > 150
    cream += int(is_cream)
    print(f"  {x},{y} body {b.tolist()} arm {a.tolist()} comp {c.tolist()} cream {is_cream}")
print("cream skipped", cream)
print("body alpha>180", int((body[..., 3][add] > 180).sum()), "body alpha 1-180", int(((body[..., 3][add] > 0) & (body[..., 3][add] <= 180)).sum()), "body 0", int((body[..., 3][add] == 0).sum()))
