"""Locate leftover light pixels and Shot 12 silhouette loss."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
OUT = BATCH / "review" / "gate1_articulation_r2"
BEFORE = OUT / "before_layers"
CORR = OUT / "corrected_layers"
PKG = BATCH / "assets" / "layered_repaired_chatgpt" / "RELENT_Batch02_Repaired_Review"
W, H = 1920, 1080


def load(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA"))


def stack(layers):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = Image.alpha_composite(canvas, Image.fromarray(layer, "RGBA"))
    return np.array(canvas)


def rotate(a, pivot, angle):
    return np.array(
        Image.fromarray(a, "RGBA").rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False)
    )


def light(a, thr=40):
    return (a[..., 3] > 16) & (a[..., :3].astype(np.int16).max(axis=2) > thr)


def main():
    body10 = load(CORR / "shot10" / "shot10-body.png")
    arm10 = load(CORR / "shot10" / "shot10-scan-arm.png")
    pose = load(PKG / "01_clean_poses" / "shot10-pose.png")
    rest = stack([body10, arm10])
    # partial alpha in collar box
    box = rest[400:470, 500:620]
    partial = (box[..., 3] > 0) & (box[..., 3] < 250)
    print("10 rest partial alpha collar", int(partial.sum()))
    hole = (rest[400:470, 500:620, 3] < 200) & (pose[400:470, 500:620, 3] > 40)
    print("10 rest alpha<200 inside pose collar", int(hole.sum()))
    if hole.any():
        yy, xx = np.where(hole)
        print("  bbox", int(xx.min() + 500), int(yy.min() + 400), int(xx.max() + 500), int(yy.max() + 400))
        for i in range(min(6, len(yy))):
            y, x = int(yy[i] + 400), int(xx[i] + 500)
            print("  rest", x, y, rest[y, x].tolist(), "body", body10[y, x].tolist(), "arm", arm10[y, x].tolist(), "pose", pose[y, x].tolist())

    plus = stack([body10, rotate(arm10, (568, 448), 5)])
    hole5 = (plus[400:470, 500:620, 3] < 200) & (pose[400:470, 500:620, 3] > 40)
    print("10 plus5 alpha<200 inside pose collar", int(hole5.sum()))

    # leftover light body pixels near sleeve, not main collar
    sleeve = light(body10, 50)[490:640, 600:760]
    print("10 body light px sleeve region", int(sleeve.sum()))
    if sleeve.any():
        yy, xx = np.where(sleeve)
        print("  sleeve light bbox", int(xx.min() + 600), int(yy.min() + 490), int(xx.max() + 600), int(yy.max() + 490))
        cols = body10[yy + 490, xx + 600, :3]
        print("  sample colors", cols[:: max(1, len(cols)//5)].tolist())

    body11 = load(CORR / "shot11" / "shot11-body.png")
    head = load(CORR / "shot11" / "shot11-head-support.png")
    region = light(body11, 45)
    region[:600] = False
    region[780:] = False
    region[:, :640] = False
    region[:, 960] = False
    print("11 body light px collar/cuff band", int(region.sum()))
    if region.any():
        yy, xx = np.where(region)
        print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        # cluster by y
        for y0 in range(int(yy.min()), int(yy.max()) + 1, 20):
            m = (yy >= y0) & (yy < y0 + 20)
            if m.any():
                print(f"  y {y0}-{y0+19} n={int(m.sum())} x {int(xx[m].min())}-{int(xx[m].max())} sample {body11[yy[m][0], xx[m][0]].tolist()}")

    # shot 12 missing vs clean
    names = ["shot12-contact-shadow.png", "shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"]
    before = stack([load(BEFORE / "shot12" / n) for n in names])
    after = stack([load(CORR / "shot12" / n) for n in names])
    clean = load(PKG / "01_clean_poses" / "shot12-character.png")
    missing = (clean[..., 3] > 40) & (after[..., 3] < 24) & (before[..., 3] > 40)
    print("12 newly missing vs clean", int(missing.sum()))
    if missing.any():
        yy, xx = np.where(missing)
        print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        cols = before[missing][:, :3]
        print("  before colors mean", cols.mean(axis=0).tolist(), "max", cols.max(axis=0).tolist(), "min", cols.min(axis=0).tolist())
        # how many were cream / dark
        cream = cols.min(axis=1) > 135
        dark = cols.max(axis=1) <= 36
        print("  missing cream", int(cream.sum()), "dark", int(dark.sum()), "other", int((~cream & ~dark).sum()))
        # y bands
        for y0, y1, name in ((0, 500, "head"), (500, 700, "torso"), (700, 900, "legs"), (900, 1080, "feet")):
            print(f"  {name}", int(((yy >= y0) & (yy < y1)).sum()))

    # shot 08 leftover light on body stub under arm
    body8 = load(CORR / "shot08" / "shot08-body.png")
    arm8 = load(CORR / "shot08" / "shot08-raised-arm.png")
    stub = light(body8, 50) & (arm8[..., 3] > 8)
    print("08 body light under arm", int(stub.sum()))
    stub2 = light(body8, 50)
    # near arm
    from scipy import ndimage
    near = stub2 & ndimage.binary_dilation(arm8[..., 3] > 8, iterations=4)
    print("08 body light within 4px of arm", int(near.sum()))
    if near.any():
        yy, xx = np.where(near)
        print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))


if __name__ == "__main__":
    main()
