from pathlib import Path
import hashlib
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

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

body = load(OUT / "corrected_layers" / "shot10" / "shot10-body.png")
arm = load(OUT / "corrected_layers" / "shot10" / "shot10-scan-arm.png")
carton = load(OUT / "corrected_layers" / "shot10" / "shot10-carton.png")
arm_b = OUT / "before_layers" / "shot10" / "shot10-scan-arm.png"
arm_a = OUT / "corrected_layers" / "shot10" / "shot10-scan-arm.png"
print("scan arm identical", sha(arm_b) == sha(arm_a))
grip_b = OUT / "before_layers" / "shot10" / "shot10-grip-scanner.png"
grip_a = OUT / "corrected_layers" / "shot10" / "shot10-grip-scanner.png"
if grip_a.exists():
    print("grip identical", sha(grip_b) == sha(grip_a))
else:
    print("grip files", list((OUT / "corrected_layers" / "shot10").glob("*.png")))

base = np.zeros((H, W, 4), np.uint8)
base[..., 0] = 255
base[..., 2] = 255
base[..., 3] = 255
for ang, name in ((0, "rest"), (5, "p5"), (-5, "m5")):
    ar = arm if ang == 0 else rot(arm, ang)
    shown = over(base, stack([carton, body, ar]))[..., :3]
    Image.fromarray(shown[390:470, 450:560]).resize((440, 320), Image.NEAREST).save(QA / f"10_final_collar_{name}.png")
    # true transparent seam inside collar, excluding exterior connected to crop border roughly
    comp = stack([carton, body, ar])
    box = comp[400:470, 460:555]
    print(name, "collar box alpha<20", int((box[..., 3] < 20).sum()), "alpha<180", int((box[..., 3] < 180).sum()))
