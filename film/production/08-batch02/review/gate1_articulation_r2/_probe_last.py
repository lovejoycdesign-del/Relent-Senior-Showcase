"""Last checks: shot 12 leftover mid edges, shot 10 wrist gap, shot 11 hair root."""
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
    return np.array(Image.fromarray(arr, "RGBA").rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False))


def mag(comp):
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    return over(base, comp)[..., :3]


def save(rgb, box, name, scale=4):
    x0, y0, x1, y1 = box
    im = Image.fromarray(rgb[y0:y1, x0:x1]).resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
    im.save(QA / name)


def main():
    # shot 12 leftover mid edges
    rest = stack([
        load(AFTER / "shot12" / "shot12-contact-shadow.png"),
        load(AFTER / "shot12" / "shot12-leg-far.png"),
        load(AFTER / "shot12" / "shot12-leg-crossing.png"),
        load(AFTER / "shot12" / "shot12-torso.png"),
    ])
    bg = load(BG / "shot12-bg.png")
    vis = rest[..., 3] > 30
    edge = vis & ndimage.binary_dilation(rest[..., 3] < 20, iterations=2)
    mx = rest[..., :3].max(axis=2)
    mn = rest[..., :3].min(axis=2)
    mid = edge & (mx > 45) & (mn < 140) & (rest[..., 0] < 90)
    ys, xs = np.where(mid)
    print("shot12 leftover mid edge", len(xs))
    for x, y in list(zip(xs.tolist(), ys.tolist()))[:20]:
        print(" ", x, y, "rest", rest[y, x].tolist(), "bg", bg[y, x, :3].tolist())
    onbg = over(bg, rest)[..., :3]
    mark = onbg.copy()
    mark[mid] = (0, 255, 0)
    save(mark, (400, 500, 860, 1060), "12_after_mid_marked.png", 1)

    # shot 10 wrist alt gap before vs after
    wrist = (948, 618)
    for tag, folder in (("before", BEFORE), ("after", AFTER)):
        arm = load(folder / "shot10" / "shot10-scan-arm.png")
        grip = load(folder / "shot10" / "shot10-grip-scanner.png")
        body = load(folder / "shot10" / "shot10-body.png")
        carton = load(folder / "shot10" / "shot10-carton.png")
        arm_wo = arm.copy()
        arm_wo[grip[..., 3] > 8, 3] = 0
        for ang in (0, -6, 6):
            g = grip if ang == 0 else rot(grip, wrist, ang)
            comp = stack([carton, body, arm_wo, g])
            # transparent pixels near both hand and scanner in wrist box
            box = (900, 560, 1180, 780)
            hand = arm_wo[..., 3] > 40
            scan = g[..., 3] > 40
            trans = comp[..., 3] < 20
            near = ndimage.binary_dilation(hand, iterations=4) & ndimage.binary_dilation(scan, iterations=4)
            gap = trans & near
            x0, y0, x1, y1 = box
            n = int(gap[y0:y1, x0:x1].sum())
            print(f"shot10 wrist {tag} {ang:+d} gap {n}")
        # confirm arm and grip unchanged
        if tag == "after":
            b_arm = load(BEFORE / "shot10" / "shot10-scan-arm.png")
            b_grip = load(BEFORE / "shot10" / "shot10-grip-scanner.png")
            print("shot10 arm identical", np.array_equal(arm, b_arm), "grip identical", np.array_equal(grip, b_grip))

    # shot 08 moving parts unchanged
    for name in ("shot08-raised-arm.png", "shot08-carton.png", "shot08-contact-shadow.png", "shot08-forearm-hand.png"):
        a = load(AFTER / "shot08" / name)
        b = load(BEFORE / "shot08" / name)
        print(name, "identical", np.array_equal(a, b))
    print("shot11 head identical", np.array_equal(
        load(AFTER / "shot11" / "shot11-head-support.png"),
        load(BEFORE / "shot11" / "shot11-head-support.png"),
    ))
    print("shot12 shadow identical", np.array_equal(
        load(AFTER / "shot12" / "shot12-contact-shadow.png"),
        load(BEFORE / "shot12" / "shot12-contact-shadow.png"),
    ))

    # shot 11 hair root magenta
    body = load(AFTER / "shot11" / "shot11-body.png")
    head = load(AFTER / "shot11" / "shot11-head-support.png")
    neck = (848, 642)
    for ang in (0, 3, -3):
        hd = head if ang == 0 else rot(head, neck, ang)
        comp = stack([body, hd])
        save(mag(comp), (620, 560, 760, 680), f"11_after_neckroot_{ang:+d}.png", 3)
        # body before
    body_b = load(BEFORE / "shot11" / "shot11-body.png")
    head_b = load(BEFORE / "shot11" / "shot11-head-support.png")
    for ang in (3, -3):
        save(mag(stack([body_b, rot(head_b, neck, ang)])), (620, 560, 760, 680), f"11_before_neckroot_{ang:+d}.png", 3)

    # shot 10 -5 sleeve zoom
    shoulder = (568, 448)
    for tag, folder in (("before", BEFORE), ("after", AFTER)):
        body = load(folder / "shot10" / "shot10-body.png")
        arm = load(folder / "shot10" / "shot10-scan-arm.png")
        carton = load(folder / "shot10" / "shot10-carton.png")
        save(mag(stack([carton, body, rot(arm, shoulder, -5)])), (500, 430, 640, 560), f"10_{tag}_sleeve_m5.png", 3)


if __name__ == "__main__":
    main()
