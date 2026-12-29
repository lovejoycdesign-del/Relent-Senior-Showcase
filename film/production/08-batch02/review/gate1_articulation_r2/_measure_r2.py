"""Measure remaining defects and Shot 11 cream geography."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
R2 = ROOT / "film" / "production" / "08-batch02" / "review" / "gate1_articulation_r2"
BEFORE = R2 / "before_layers"
CORR = R2 / "corrected_layers"
BG = ROOT / "film" / "production" / "08-batch02" / "assets" / "layered_approved" / "shot12-bg.png"
CLEAN11 = (
    ROOT
    / "film"
    / "production"
    / "08-batch02"
    / "assets"
    / "layered_repaired_chatgpt"
    / "RELENT_Batch02_Repaired_Review"
    / "01_clean_poses"
    / "shot11-character.png"
)


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def cream(a, thr=140):
    return (a[..., 3] > 40) & (a[..., :3].astype(np.int16).min(2) > thr)


def bbox(mask):
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()), int(mask.sum())]


def main():
    body08 = load(CORR / "shot08" / "shot08-body.png")
    arm08 = load(CORR / "shot08" / "shot08-raised-arm.png")
    print("08 after body cream near arm", bbox(cream(body08) & ndimage.binary_dilation(arm08[..., 3] > 20, iterations=8)))
    print("08 after body cream bbox", bbox(cream(body08) & (np.arange(1080)[:, None] > 220) & (np.arange(1080)[:, None] < 430) & (np.arange(1920)[None, :] > 900) & (np.arange(1920)[None, :] < 1120)))

    body10 = load(CORR / "shot10" / "shot10-body.png")
    arm10 = load(CORR / "shot10" / "shot10-scan-arm.png")
    print("10 after body cream near arm", bbox(cream(body10) & ndimage.binary_dilation(arm10[..., 3] > 20, iterations=6) & (np.arange(1080)[:, None] > 430)))
    rest10 = np.array(Image.alpha_composite(Image.fromarray(body10, "RGBA"), Image.fromarray(arm10, "RGBA")))
    empty = rest10[..., 3] < 24
    print("10 rest empty bbox in shoulder", bbox(empty & (np.arange(1080)[:, None] >= 400) & (np.arange(1080)[:, None] <= 520) & (np.arange(1920)[None, :] >= 480) & (np.arange(1920)[None, :] <= 680)))

    b11 = load(BEFORE / "shot11" / "shot11-body.png")
    h11 = load(BEFORE / "shot11" / "shot11-head-support.png")
    c11 = load(CLEAN11)
    print("11 before body cream", bbox(cream(b11)))
    print("11 before head cream", bbox(cream(h11)))
    print("11 before body cream collar band", bbox(cream(b11) & (np.arange(1080)[:, None] > 600) & (np.arange(1080)[:, None] < 740)))
    print("11 before head cream collar band", bbox(cream(h11) & (np.arange(1080)[:, None] > 600) & (np.arange(1080)[:, None] < 740)))
    print("11 cream overlap", bbox(cream(b11) & cream(h11)))
    print("11 body cream AND head opaque", bbox(cream(b11) & (h11[..., 3] > 40)))
    print("11 head cream AND body opaque", bbox(cream(h11) & (b11[..., 3] > 40)))
    print("11 clean cream collar band", bbox(cream(c11) & (np.arange(1080)[:, None] > 600) & (np.arange(1080)[:, None] < 740) & (np.arange(1920)[None, :] > 600) & (np.arange(1920)[None, :] < 950)))

    bg = load(BG)
    for name in ("shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"):
        layer = load(CORR / "shot12" / name)
        vis = layer[..., 3] > 8
        rgb = layer[..., :3].astype(np.int16)
        cream_m = rgb.min(2) > 140
        near_black = rgb.max(2) < 48
        leftover = vis & ~cream_m & ~near_black
        print("12 after leftover mid", name, int(leftover.sum()), bbox(leftover))
        if leftover.any():
            print("  sample", rgb[leftover][:8].tolist(), "alpha", layer[..., 3][leftover][:8].tolist())


if __name__ == "__main__":
    main()
