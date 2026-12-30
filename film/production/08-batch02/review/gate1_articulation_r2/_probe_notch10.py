"""Count magenta notch pixels in the Shot 10 collar, excluding the exterior arm edge."""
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

def mag_rgb(comp):
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    return over(base, comp)

shoulder = (568, 448)
# collar notch interior, right of the outer arm edge
box = (468, 408, 530, 450)

for tag, sub in (("before", "before_layers"), ("after", "corrected_layers")):
    body = load(OUT / sub / "shot10" / "shot10-body.png")
    arm = load(OUT / sub / "shot10" / "shot10-scan-arm.png")
    carton = load(OUT / sub / "shot10" / "shot10-carton.png")
    for ang in (0, 5, -5):
        ar = arm if ang == 0 else rot(arm, shoulder, ang)
        comp = stack([carton, body, ar])
        shown = mag_rgb(comp)
        x0, y0, x1, y1 = box
        region = shown[y0:y1, x0:x1]
        # magenta shows through when composite alpha is low
        mag = (region[..., 0] > 180) & (region[..., 2] > 180) & (region[..., 1] < 80) & (comp[y0:y1, x0:x1, 3] < 200)
        n = int(mag.sum())
        print(f"{tag} {ang:+d} collar-notch magenta px {n}")
        if tag == "after" and ang == 0:
            mark = shown[..., :3].copy()
            mark[y0:y1, x0:x1][mag] = (0, 255, 0)
            Image.fromarray(mark[400:460, 450:540]).resize((360, 240), Image.NEAREST).save(QA / "10_after_rest_notch_marked.png")
            ys, xs = np.where(mag)
            if len(xs):
                print("  bbox", int(xs.min()+x0), int(ys.min()+y0), int(xs.max()+x0), int(ys.max()+y0))
                for x, y in list(zip((xs+x0).tolist(), (ys+y0).tolist()))[:12]:
                    print("  ", x, y, "comp", comp[y, x].tolist(), "shown", shown[y, x].tolist())
