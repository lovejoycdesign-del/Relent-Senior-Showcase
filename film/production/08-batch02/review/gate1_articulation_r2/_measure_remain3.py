"""Third measurement: true holes, brown fringe, Shot 12 cream/ink retention."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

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


def brown(a):
    vis = a[..., 3] > 16
    rgb = a[..., :3].astype(np.int16)
    cream = rgb.min(axis=2) > 140
    ink = rgb.max(axis=2) <= 36
    red = (rgb[..., 0] > 90) & (rgb[..., 0] > rgb[..., 1] + 30) & (rgb[..., 0] > rgb[..., 2] + 30)
    return vis & ~cream & ~ink & ~red


def main():
    pose = load(PKG / "01_clean_poses" / "shot10-pose.png")
    body = load(CORR / "shot10" / "shot10-body.png")
    arm = load(CORR / "shot10" / "shot10-scan-arm.png")
    bbody = load(BEFORE / "shot10" / "shot10-body.png")
    print("10 body brown before/after", int(brown(bbody).sum()), int(brown(body).sum()))
    if brown(body).any():
        yy, xx = np.where(brown(body))
        print("  brown bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()), "n", len(xx))

    for label, ang in (("rest", 0), ("plus5", 5), ("minus5", -5)):
        ar = arm if ang == 0 else rotate(arm, (568, 448), ang)
        rest = stack([body, ar])
        hole = (rest[..., 3] < 24) & (pose[..., 3] > 80)
        # shoulder neighborhood
        hole[:390] = False
        hole[560:] = False
        hole[:, :460] = False
        hole[:, 720:] = False
        print("10", label, "true holes vs pose shoulder", int(hole.sum()))
        if hole.any():
            yy, xx = np.where(hole)
            print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))

    # plus5: pixels where rest is darker than pose cream underside
    ar = rotate(arm, (568, 448), 5)
    plus = stack([body, ar])
    zone = np.zeros((H, W), dtype=bool)
    zone[400:460, 500:620] = True
    pose_cream = (pose[..., 3] > 80) & (pose[..., :3].astype(np.int16).min(axis=2) > 160)
    dark_where_cream = zone & pose_cream & (plus[..., :3].astype(np.int16).min(axis=2) < 80) & (plus[..., 3] > 24)
    print("10 plus5 pose-cream now dark", int(dark_where_cream.sum()))

    body11 = load(CORR / "shot11" / "shot11-body.png")
    b11 = load(BEFORE / "shot11" / "shot11-body.png")
    head = load(CORR / "shot11" / "shot11-head-support.png")
    print("11 body brown before/after", int(brown(b11).sum()), int(brown(body11).sum()))
    # cream-like remaining near head
    rgb = body11[..., :3].astype(np.int16)
    creamish = (body11[..., 3] > 16) & (rgb.min(axis=2) > 80)
    near = creamish & ndimage.binary_dilation(head[..., 3] > 8, iterations=6)
    print("11 body creamish near head", int(near.sum()))
    if near.any():
        yy, xx = np.where(near)
        print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        print("  sample", body11[yy[0], xx[0]].tolist())

    # brown near head
    br = brown(body11) & ndimage.binary_dilation(head[..., 3] > 8, iterations=8)
    print("11 body brown near head", int(br.sum()))
    if br.any():
        yy, xx = np.where(br)
        print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        print("  sample", body11[yy[len(yy)//2], xx[len(xx)//2]].tolist())

    # shot 12 retention
    names = ["shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"]
    for n in names:
        b = load(BEFORE / "shot12" / n)
        a = load(CORR / "shot12" / n)
        def cream(x):
            return (x[..., 3] > 40) & (x[..., :3].astype(np.int16).min(axis=2) > 150)
        def ink(x):
            return (x[..., 3] > 40) & (x[..., :3].astype(np.int16).max(axis=2) <= 36)
        print("12", n, "cream", int(cream(b).sum()), int(cream(a).sum()), "ink", int(ink(b).sum()), int(ink(a).sum()), "brown", int(brown(b).sum()), int(brown(a).sum()))

    # shot 08 remaining cream under arm
    body8 = load(CORR / "shot08" / "shot08-body.png")
    arm8 = load(CORR / "shot08" / "shot08-raised-arm.png")
    rgb = body8[..., :3].astype(np.int16)
    creamish = (body8[..., 3] > 16) & (rgb.min(axis=2) > 70)
    under = creamish & (arm8[..., 3] > 8)
    print("08 creamish under arm", int(under.sum()))
    near = creamish & ndimage.binary_dilation(arm8[..., 3] > 8, iterations=3)
    print("08 creamish near arm", int(near.sum()))
    if near.any():
        yy, xx = np.where(near)
        print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        # how many are outside arm (visible collar)
        vis = near & (arm8[..., 3] <= 8)
        print("  visible beside arm", int(vis.sum()))


if __name__ == "__main__":
    main()
