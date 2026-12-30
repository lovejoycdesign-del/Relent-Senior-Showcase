"""Preview hardening semi-transparent Shot 10 body collar pixels so magenta cannot bleed."""
from pathlib import Path
import numpy as np
from PIL import Image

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

# collar join only
region = np.zeros((H, W), dtype=bool)
region[390:490, 450:560] = True
soft = region & (body[..., 3] > 20) & (body[..., 3] < 250)
print("soft body px in collar box", int(soft.sum()))

hard = body.copy()
hard[soft, 3] = 255

for ang in (0, 5, -5):
    ar = arm if ang == 0 else rot(arm, ang)
    before = magenta(stack([carton, body, ar]))
    after = magenta(stack([carton, hard, ar]))
    # count magenta-tinted pixels in box: green channel pulled down by bleed, and not pure art
    def bleed(rgb):
        box = rgb[390:490, 450:560]
        # magenta present: R and B high, G low relative
        return int(((box[..., 0] > 160) & (box[..., 2] > 160) & (box[..., 1] < 120)).sum())
    print(f"ang {ang:+d} magenta-tint before {bleed(before)} after-harden {bleed(after)}")
    crop_b = before[390:470, 450:560]
    crop_a = after[390:470, 450:560]
    pair = np.concatenate([crop_b, crop_a], axis=1)
    Image.fromarray(pair).resize((pair.shape[1]*3, pair.shape[0]*3), Image.NEAREST).save(QA / f"10_harden_preview_{ang:+d}.png")

# rest difference outside the arm, so we know if the visible collar changes
ar = arm
comp0 = stack([carton, body, ar])
comp1 = stack([carton, hard, ar])
diff = np.abs(comp0.astype(int) - comp1.astype(int)).sum(axis=2) > 12
diff[:390] = False
diff[490:] = False
diff[:, :450] = False
diff[:, 560:] = False
print("rest visible changed px in box", int(diff.sum()))
mark = magenta(comp0).copy()
mark[diff] = (0, 255, 0)
Image.fromarray(mark[390:470, 450:560]).resize((330, 240), Image.NEAREST).save(QA / "10_harden_rest_diff.png")
