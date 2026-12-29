"""Close the remaining Shot 10 shoulder crack with black underlap on the body only."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
BODY = OUT / "corrected_layers" / "shot10" / "shot10-body.png"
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

body = load(BODY)
arm = load(OUT / "corrected_layers" / "shot10" / "shot10-scan-arm.png")
carton = load(OUT / "corrected_layers" / "shot10" / "shot10-carton.png")
x0, y0, x1, y1 = box

need = np.zeros((H, W), dtype=bool)
for ang in (0, 5, -5, 3, -3):
    ar = arm if ang == 0 else rot(arm, ang)
    comp = stack([carton, body, ar])
    opaque = comp[..., 3] > 180
    closed = ndimage.binary_closing(opaque, structure=np.ones((7, 7)))
    add = closed & ~opaque
    add[:y0] = False
    add[y1:] = False
    add[:, :x0] = False
    add[:, x1:] = False
    need |= add
    print(f"angle {ang:+d} crack px {int(add.sum())}")

cream = (body[..., 3] > 40) & (body[..., :3].min(axis=2) > 150)
paint = need & ~cream
# Keep the arm authoritative: only write body pixels the rotated tests leave open.
body[paint] = (0, 0, 0, 255)
Image.fromarray(body, "RGBA").save(BODY)
print("painted body black", int(paint.sum()))

# verify
for ang in (0, 5, -5):
    ar = arm if ang == 0 else rot(arm, ang)
    comp = stack([carton, body, ar])
    opaque = comp[..., 3] > 180
    closed = ndimage.binary_closing(opaque, structure=np.ones((7, 7)))
    add = closed & ~opaque
    add[:y0] = False
    add[y1:] = False
    add[:, :x0] = False
    add[:, x1:] = False
    print(f"after angle {ang:+d} remaining crack px {int(add.sum())}")

corr_path = OUT / "corrected_layers" / "CORRECTIONS.json"
corr = json.loads(corr_path.read_text(encoding="utf-8"))
corr["shot10"]["crack_close_black"] = int(paint.sum())
corr_path.write_text(json.dumps(corr, indent=2), encoding="utf-8")
