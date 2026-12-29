"""See whether a local morphological close covers the remaining Shot 10 shoulder crack."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
QA = OUT / "_qa_official"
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
x0, y0, x1, y1 = box

for ang in (0, 5, -5):
    ar = arm if ang == 0 else rot(arm, ang)
    comp = stack([carton, body, ar])
    opaque = comp[..., 3] > 180
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    shown = over(base, comp)
    for rad in (2, 3, 4, 6):
        closed = ndimage.binary_closing(opaque, structure=np.ones((rad*2+1, rad*2+1)))
        add = closed & ~opaque
        add[:y0] = False
        add[y1:] = False
        add[:, :x0] = False
        add[:, x1:] = False
        print(f"ang {ang:+d} close r{rad} add {int(add.sum())}")
        if rad == 3:
            mark = shown[..., :3].copy()
            mark[add] = (0, 255, 0)
            Image.fromarray(mark[y0:y1, x0:x1]).resize(((x1-x0)*4, (y1-y0)*4), Image.NEAREST).save(
                QA / f"10_close_r3_{ang:+d}.png"
            )
