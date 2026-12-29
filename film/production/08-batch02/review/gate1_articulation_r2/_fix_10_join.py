"""Harden Shot 10 collar-join soft body pixels so magenta cannot show through the shoulder seam."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
BODY = OUT / "corrected_layers" / "shot10" / "shot10-body.png"
W, H = 1920, 1080
shoulder = (568, 448)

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

region = np.zeros((H, W), dtype=bool)
region[400:470, 460:555] = True
soft = region & (body[..., 3] > 20) & (body[..., 3] < 250)
near_arm = ndimage.binary_dilation(arm[..., 3] > 80, iterations=3)
rest = stack([carton, body, arm])
exterior = ndimage.binary_dilation(rest[..., 3] < 20, iterations=1)
join = soft & near_arm & ~exterior
for ang in (5, -5, 3, -3):
    ar = rot(arm, ang)
    comp = stack([carton, body, ar])
    join |= soft & (ar[..., 3] < 40) & (comp[..., 3] < 220)

body[join, 3] = 255
Image.fromarray(body, "RGBA").save(BODY)
print("hardened join px", int(join.sum()))

corr_path = OUT / "corrected_layers" / "CORRECTIONS.json"
corr = json.loads(corr_path.read_text(encoding="utf-8"))
corr["shot10"]["collar_join_hardened"] = int(join.sum())
corr_path.write_text(json.dumps(corr, indent=2), encoding="utf-8")
