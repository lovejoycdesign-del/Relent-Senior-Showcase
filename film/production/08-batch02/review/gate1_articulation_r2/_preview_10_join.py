"""Preview hardening only the Shot 10 collar-join soft pixels, not the outer silhouette."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
QA = OUT / "_qa_official"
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

def magenta(comp):
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    return over(base, comp)[..., :3]

body = load(OUT / "corrected_layers" / "shot10" / "shot10-body.png")
arm = load(OUT / "corrected_layers" / "shot10" / "shot10-scan-arm.png")
carton = load(OUT / "corrected_layers" / "shot10" / "shot10-carton.png")

region = np.zeros((H, W), dtype=bool)
region[400:470, 460:555] = True
soft = region & (body[..., 3] > 20) & (body[..., 3] < 250)

# Join side: soft body pixels that sit on or just inside the scanning arm at rest.
near_arm = ndimage.binary_dilation(arm[..., 3] > 80, iterations=3)
# Exterior silhouette: soft pixels whose rest neighborhood includes true background.
rest = stack([carton, body, arm])
exterior = ndimage.binary_dilation(rest[..., 3] < 20, iterations=1)
join = soft & near_arm & ~exterior

# Also include soft body pixels the shoulder rotation uncovers, inside the box,
# when they touch the rotated arm or sit in the collar crack.
for ang in (5, -5, 3, -3):
    ar = rot(arm, ang)
    comp = stack([carton, body, ar])
    uncovered = soft & (ar[..., 3] < 40) & (comp[..., 3] < 220)
    join |= uncovered

print("join soft px", int(join.sum()))
hard = body.copy()
hard[join, 3] = 255

for ang in (0, 5, -5):
    ar = arm if ang == 0 else rot(arm, ang)
    before = magenta(stack([carton, body, ar]))
    after = magenta(stack([carton, hard, ar]))
    pair = np.concatenate([before[390:470, 450:560], after[390:470, 450:560]], axis=1)
    Image.fromarray(pair).resize((pair.shape[1]*3, pair.shape[0]*3), Image.NEAREST).save(QA / f"10_join_preview_{ang:+d}.png")

comp0 = stack([carton, body, arm])
comp1 = stack([carton, hard, arm])
diff = np.abs(comp0.astype(int) - comp1.astype(int)).sum(axis=2) > 12
print("rest changed px", int(diff.sum()))
mark = magenta(comp0).copy()
mark[diff] = (0, 255, 0)
Image.fromarray(mark[390:470, 450:560]).resize((330, 240), Image.NEAREST).save(QA / "10_join_rest_diff.png")
mark2 = magenta(comp0).copy()
mark2[join] = (0, 255, 0)
Image.fromarray(mark2[390:470, 450:560]).resize((330, 240), Image.NEAREST).save(QA / "10_join_mask.png")
