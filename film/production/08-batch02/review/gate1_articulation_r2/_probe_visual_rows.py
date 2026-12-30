"""Zoom crops and scanlines for remaining visual questions."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
BG = BATCH / "assets" / "layered_approved"
OUT = BATCH / "review" / "gate1_articulation_r2"
BEFORE = OUT / "before_layers"
AFTER = OUT / "corrected_layers"
QA = OUT / "_qa_official"
W, H = 1920, 1080


def load(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA"))


def over(dst, src):
    a = src[..., 3:4].astype(np.float32) / 255.0
    out = dst.astype(np.float32).copy()
    out[..., :3] = src[..., :3] * a + out[..., :3] * (1 - a)
    out[..., 3:4] = src[..., 3:4] + out[..., 3:4] * (1 - a)
    return np.clip(out, 0, 255).astype(np.uint8)


def stack(layers):
    canvas = np.zeros((H, W, 4), np.uint8)
    for layer in layers:
        canvas = over(canvas, layer)
    return canvas


def rot(arr, pivot, angle):
    im = Image.fromarray(arr, "RGBA")
    return np.array(im.rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False))


def mag(comp):
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    return over(base, comp)[..., :3]


def save(rgb, box, name, scale=4):
    x0, y0, x1, y1 = box
    im = Image.fromarray(rgb[y0:y1, x0:x1])
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(QA / name)


def cream_runs(rgb, y, x0, x1):
    row = rgb[y, x0:x1]
    cream = (row[:, 0] > 170) & (row[:, 1] > 160) & (row[:, 2] > 140)
    runs = []
    start = None
    for i, v in enumerate(cream.tolist()):
        if v and start is None:
            start = i
        elif not v and start is not None:
            runs.append((x0 + start, x0 + i - 1, i - start))
            start = None
    if start is not None:
        runs.append((x0 + start, x1 - 1, x1 - start))
    return runs


def shot08():
    shoulder = (1002, 292)
    for tag, folder in (("before", BEFORE), ("after", AFTER)):
        body = load(folder / "shot08" / "shot08-body.png")
        arm = load(folder / "shot08" / "shot08-raised-arm.png")
        carton = load(folder / "shot08" / "shot08-carton.png")
        shadow = load(folder / "shot08" / "shot08-contact-shadow.png")
        for ang in (-6, 6):
            ar = rot(arm, shoulder, ang)
            comp = stack([shadow, body, carton, ar])
            rgb = mag(comp)
            save(rgb, (980, 250, 1120, 390), f"08_{tag}_sh_{ang:+d}_zoom.png", 4)
            print(f"SHOT08 {tag} {ang:+d} cream runs")
            for y in (300, 320, 340, 360):
                print(" ", y, cream_runs(rgb, y, 980, 1140))


def shot10():
    shoulder = (568, 448)
    for tag, folder in (("before", BEFORE), ("after", AFTER)):
        body = load(folder / "shot10" / "shot10-body.png")
        arm = load(folder / "shot10" / "shot10-scan-arm.png")
        carton = load(folder / "shot10" / "shot10-carton.png")
        ar = rot(arm, shoulder, 5)
        comp = stack([carton, body, ar])
        rgb = mag(comp)
        save(rgb, (440, 400, 560, 480), f"10_{tag}_collar_p5_zoom.png", 5)
        # print magenta seam length: transparent pixels in collar box that touch both
        trans = comp[..., 3] < 20
        near_b = ndimage.binary_dilation(body[..., 3] > 60, iterations=3)
        near_a = ndimage.binary_dilation(ar[..., 3] > 60, iterations=3)
        seam = trans & near_b & near_a
        seam[:400] = False
        seam[480:] = False
        seam[:, :440] = False
        seam[:, 560:] = False
        ys, xs = np.where(seam)
        print(f"SHOT10 {tag} +5 true-transparent seam px {len(xs)}")
        if len(xs):
            print("  x", int(xs.min()), int(xs.max()), "y", int(ys.min()), int(ys.max()))
            # connected components size
            lab, n = ndimage.label(seam)
            sizes = ndimage.sum(seam, lab, range(1, n + 1))
            print("  components", n, "largest", int(max(sizes)) if n else 0)


def shot12():
    bg = load(BG / "shot12-bg.png")
    for tag, folder in (("before", BEFORE), ("after", AFTER)):
        rest = stack([
            load(folder / "shot12" / "shot12-contact-shadow.png"),
            load(folder / "shot12" / "shot12-leg-far.png"),
            load(folder / "shot12" / "shot12-leg-crossing.png"),
            load(folder / "shot12" / "shot12-torso.png"),
        ])
        onbg = over(bg, rest)[..., :3]
        save(onbg, (500, 780, 620, 960), f"12_{tag}_trouser_edge_onbg.png", 3)
        save(onbg, (400, 920, 560, 1020), f"12_{tag}_shoe_edge_onbg.png", 3)
        save(onbg, (400, 520, 520, 640), f"12_{tag}_wrist_edge_onbg.png", 3)
        # edge pixels that are neither ink nor cream
        vis = rest[..., 3] > 30
        edge = vis & ndimage.binary_dilation(rest[..., 3] < 20, iterations=2)
        mx = rest[..., :3].max(axis=2)
        mn = rest[..., :3].min(axis=2)
        mid = edge & (mx > 45) & (mn < 140) & (rest[..., 0] < 90)
        print(f"SHOT12 {tag} mid edge px {int(mid.sum())} mean", rest[mid, :3].mean(0).round(1).tolist() if mid.any() else None)


if __name__ == "__main__":
    shot08()
    shot10()
    shot12()
