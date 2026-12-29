"""Measure remaining r2 defects after the second correction pass."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
OUT = BATCH / "review" / "gate1_articulation_r2"
BEFORE = OUT / "before_layers"
CORR = OUT / "corrected_layers"
BG = BATCH / "assets" / "layered_approved"
W, H = 1920, 1080


def load(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA"))


def stack(layers: list[np.ndarray]) -> np.ndarray:
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = Image.alpha_composite(canvas, Image.fromarray(layer, "RGBA"))
    return np.array(canvas)


def rotate(a: np.ndarray, pivot, angle: float) -> np.ndarray:
    im = Image.fromarray(a, "RGBA").rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False)
    return np.array(im)


def box_slice(box):
    x0, y0, x1, y1 = box
    return slice(y0, y1), slice(x0, x1)


def magenta_show(arr: np.ndarray, box) -> int:
    ys, xs = box_slice(box)
    a = arr[ys, xs]
    return int((a[..., 3] < 24).sum())


def cream(a: np.ndarray, thr: int = 120) -> np.ndarray:
    return (a[..., 3] > 24) & (a[..., :3].astype(np.int16).min(axis=2) > thr)


def main() -> None:
    # Shot 10
    body = load(CORR / "shot10" / "shot10-body.png")
    arm = load(CORR / "shot10" / "shot10-scan-arm.png")
    carton = load(CORR / "shot10" / "shot10-carton.png")
    pose = load(
        BATCH
        / "assets"
        / "layered_repaired_chatgpt"
        / "RELENT_Batch02_Repaired_Review"
        / "01_clean_poses"
        / "shot10-pose.png"
    )
    box = (470, 390, 700, 560)
    ys, xs = box_slice(box)
    for label, ang in (("rest", 0), ("plus5", 5), ("minus5", -5)):
        arm_r = arm if ang == 0 else rotate(arm, (568, 448), ang)
        rest = stack([carton, body, arm_r])
        hole = (rest[..., 3] < 24) & (pose[..., 3] > 40)
        print("10", label, "pose holes in box", int(hole[ys, xs].sum()), "transparent in box", magenta_show(rest, box))
        if hole[ys, xs].any():
            yy, xx = np.where(hole[ys, xs])
            print("  hole y/x range", int(yy.min() + 390), int(yy.max() + 390), int(xx.min() + 470), int(xx.max() + 470))

    bbody = load(BEFORE / "shot10" / "shot10-body.png")
    print("10 body cream outside collar near arm, after", int((cream(body) & (arm[..., 3] > 20)).sum()))
    print("10 body cream px before/after", int(cream(bbody).sum()), int(cream(body).sum()))

    # remaining body cream in shoulder box
    c = cream(body)[ys, xs]
    print("10 after body cream in shoulder box", int(c.sum()))

    # Shot 11 remaining body cream near head
    body11 = load(CORR / "shot11" / "shot11-body.png")
    head = load(CORR / "shot11" / "shot11-head-support.png")
    b11 = load(BEFORE / "shot11" / "shot11-body.png")
    boxc = (640, 560, 920, 740)
    ys, xs = box_slice(boxc)
    near = cream(body11) & (head[..., 3] > 8)
    print("11 body cream under head before/after", int((cream(b11) & (head[..., 3] > 8)).sum()), int(near.sum()))
    print("11 body cream in collar box after", int(cream(body11)[ys, xs].sum()))
    if cream(body11)[ys, xs].any():
        yy, xx = np.where(cream(body11)[ys, xs])
        print("  cream y/x", int(yy.min() + 560), int(yy.max() + 560), int(xx.min() + 640), int(xx.max() + 640))
        # sample a few
        for i in range(0, min(8, len(yy))):
            y, x = int(yy[i] + 560), int(xx[i] + 640)
            print("  sample", x, y, body11[y, x].tolist(), "head_a", int(head[y, x, 3]))

    clean = load(
        BATCH
        / "assets"
        / "layered_repaired_chatgpt"
        / "RELENT_Batch02_Repaired_Review"
        / "01_clean_poses"
        / "shot11-character.png"
    )
    for label, ang in (("rest", 0), ("plus3", 3), ("minus3", -3)):
        h = head if ang == 0 else rotate(head, (848, 642), ang)
        rest = stack([body11, h])
        hole = (rest[..., 3] < 40) & (clean[..., 3] > 40)
        # only report holes that were covered at rest before rotation? print box hair
        hair = (slice(500, 700), slice(600, 820))
        print("11", label, "clean holes hair box", int(hole[hair].sum()), "collar box", int(hole[ys, xs].sum()))

    # Shot 12 remaining non-ink non-cream edge pixels
    bg = load(BG / "shot12-bg.png")
    for name in ("shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"):
        layer = load(CORR / "shot12" / name)
        vis = layer[..., 3] > 8
        rgb = layer[..., :3].astype(np.int16)
        cream_m = rgb.min(axis=2) > 135
        ink = rgb.max(axis=2) <= 36
        other = vis & ~cream_m & ~ink
        print("12", name, "noncream nonink", int(other.sum()), "vis", int(vis.sum()))
        if other.any():
            cols = rgb[other]
            # unique-ish samples
            idx = np.linspace(0, len(cols) - 1, num=min(6, len(cols)), dtype=int)
            for i in idx:
                print("  color", cols[i].tolist())
            # bbox
            yy, xx = np.where(other)
            print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))

    # holes opened vs before rest
    names = [
        "shot12-contact-shadow.png",
        "shot12-leg-far.png",
        "shot12-leg-crossing.png",
        "shot12-torso.png",
    ]
    before = stack([load(BEFORE / "shot12" / n) for n in names])
    after = stack([load(CORR / "shot12" / n) for n in names])
    opened = (before[..., 3] > 40) & (after[..., 3] < 24)
    print("12 rest pixels erased", int(opened.sum()))
    if opened.any():
        yy, xx = np.where(opened)
        print("  erase bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        # cream among erased?
        cream_erased = opened & cream(before, 135)
        print("  cream erased", int(cream_erased.sum()))

    # shot 08 body leftover cream near arm
    body8 = load(CORR / "shot08" / "shot08-body.png")
    arm8 = load(CORR / "shot08" / "shot08-raised-arm.png")
    b8 = load(BEFORE / "shot08" / "shot08-body.png")
    print("08 body cream before/after", int(cream(b8).sum()), int(cream(body8).sum()))
    near_arm = cream(body8) & (np.pad(arm8[..., 3] > 20, 0) )
    # dilate roughly via shifts
    arm_m = arm8[..., 3] > 20
    dil = arm_m.copy()
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            dil |= np.roll(np.roll(arm_m, dy, 0), dx, 1)
    left = cream(body8) & dil
    print("08 body cream within 6px of arm after", int(left.sum()))
    if left.any():
        yy, xx = np.where(left)
        print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))


if __name__ == "__main__":
    main()
