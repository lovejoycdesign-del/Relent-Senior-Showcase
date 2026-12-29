"""Locate remaining Shot 10 collar gaps and Shot 08 duplicate cream."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
OUT = ROOT / "film" / "production" / "08-batch02" / "review" / "gate1_articulation_r2"
CORR = OUT / "corrected_layers"
BEFORE = OUT / "before_layers"
W, H = 1920, 1080


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def stack(layers):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = Image.alpha_composite(canvas, Image.fromarray(layer, "RGBA"))
    return np.array(canvas)


def rotate(a, pivot, angle):
    return np.array(
        Image.fromarray(a, "RGBA").rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False)
    )


def gaps(comp):
    zone = np.zeros((H, W), dtype=bool)
    zone[400:470, 490:640] = True
    near = ndimage.binary_dilation(comp[..., 3] > 20, iterations=2)
    return zone & (comp[..., 3] < 40) & near


def main():
    body = load(CORR / "shot10" / "shot10-body.png")
    arm = load(CORR / "shot10" / "shot10-scan-arm.png")
    for ang in (0, 5, -5):
        ar = arm if ang == 0 else rotate(arm, (568, 448), ang)
        comp = stack([body, ar])
        g = gaps(comp)
        yy, xx = np.where(g)
        print("10", ang, "n", len(xx))
        if len(xx):
            # how many have opaque pixels both left and right within 8 px
            enclosed = 0
            samples = []
            for y, x in zip(yy, xx):
                left = comp[y, max(0, x - 8) : x, 3].max() > 40 if x else 0
                right = comp[y, x + 1 : min(W, x + 9), 3].max() > 40
                up = comp[max(0, y - 8) : y, x, 3].max() > 40 if y else 0
                down = comp[y + 1 : min(H, y + 9), x, 3].max() > 40
                if left and right and up and down:
                    enclosed += 1
                    if len(samples) < 8:
                        samples.append((int(x), int(y)))
            print("  enclosed", enclosed, "samples", samples)
            print("  x range", int(xx.min()), int(xx.max()), "y", int(yy.min()), int(yy.max()))

    # shot 08 cream overlap after rotation
    body8 = load(CORR / "shot08" / "shot08-body.png")
    arm8 = load(CORR / "shot08" / "shot08-raised-arm.png")
    bbody = load(BEFORE / "shot08" / "shot08-body.png")
    for label, bd in (("before", bbody), ("after", body8)):
        for ang in (0, 6, -6):
            ar = arm8 if ang == 0 else rotate(arm8, (1002, 292), ang)
            # cream on both layers at same pixel
            bc = (bd[..., 3] > 40) & (bd[..., :3].astype(np.int16).min(axis=2) > 140)
            ac = (ar[..., 3] > 40) & (ar[..., :3].astype(np.int16).min(axis=2) > 140)
            both = bc & ac
            # duplicate visible: body cream beside arm cream but not covered
            near_arm_cream = ndimage.binary_dilation(ac, iterations=4)
            exposed = bc & near_arm_cream & (ar[..., 3] < 40)
            print("08", label, ang, "stacked cream", int(both.sum()), "exposed body cream near arm", int(exposed.sum()))

    # 08 elbow alt
    upper = load(CORR / "shot08" / "shot08-upper-arm.png")
    fore = load(CORR / "shot08" / "shot08-forearm-hand.png")
    bupper = load(BEFORE / "shot08" / "shot08-upper-arm.png")
    for label, up in (("before", bupper), ("after", upper)):
        for ang in (8, -8):
            fr = rotate(fore, (1052, 250), ang)
            uc = (up[..., 3] > 40) & (up[..., :3].astype(np.int16).min(axis=2) > 140)
            fc = (fr[..., 3] > 40) & (fr[..., :3].astype(np.int16).min(axis=2) > 140)
            exposed = uc & ndimage.binary_dilation(fc, iterations=4) & (fr[..., 3] < 40)
            print("08 elbow", label, ang, "exposed upper cream", int(exposed.sum()))


if __name__ == "__main__":
    main()
