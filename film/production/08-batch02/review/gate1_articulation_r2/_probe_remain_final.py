"""Locate remaining suspect pixels after r2 corrections."""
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


def cream(arr, mn=150, a=40):
    return (arr[..., 3] > a) & (arr[..., :3].min(axis=2) > mn)


def save_mark(comp, box, mask, name, scale=4):
    x0, y0, x1, y1 = box
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    rgb = over(base, comp)[y0:y1, x0:x1, :3].copy()
    local = mask[y0:y1, x0:x1]
    rgb[local] = (0, 255, 0)
    im = Image.fromarray(rgb, "RGB").resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
    im.save(QA / name)


def shot08():
    names = {
        "shadow": "shot08-contact-shadow.png",
        "body": "shot08-body.png",
        "carton": "shot08-carton.png",
        "arm": "shot08-raised-arm.png",
    }
    s = {k: load(AFTER / "shot08" / v) for k, v in names.items()}
    shoulder = (1002, 292)
    arm = rot(s["arm"], shoulder, -6)
    body_c = cream(s["body"])
    arm_a = arm[..., 3] > 40
    near = ndimage.binary_dilation(arm_a, iterations=8)
    exposed = body_c & ~arm_a & near
    box = (940, 230, 1140, 420)
    x0, y0, x1, y1 = box
    ys, xs = np.where(exposed[y0:y1, x0:x1])
    xs = xs + x0
    ys = ys + y0
    print("SHOT 08 after -6 exposed body cream count", len(xs))
    print("  x range", int(xs.min()), int(xs.max()), "y range", int(ys.min()), int(ys.max()))
    # cluster by y bands
    for yb in range(int(ys.min()), int(ys.max()) + 1, 8):
        sel = (ys >= yb) & (ys < yb + 8)
        if sel.any():
            print(f"  y {yb}-{yb+7}: n={int(sel.sum())} x {int(xs[sel].min())}-{int(xs[sel].max())}")
    comp = stack([s["shadow"], s["body"], s["carton"], arm])
    save_mark(comp, (960, 250, 1120, 400), exposed, "08_after_m6_exposed_marked.png", 4)
    # also +6
    arm6 = rot(s["arm"], shoulder, 6)
    exposed6 = body_c & ~(arm6[..., 3] > 40) & ndimage.binary_dilation(arm6[..., 3] > 40, iterations=8)
    ys, xs = np.where(exposed6[y0:y1, x0:x1])
    print("SHOT 08 after +6 exposed", len(xs))
    if len(xs):
        xs = xs + x0
        ys = ys + y0
        print("  x", int(xs.min()), int(xs.max()), "y", int(ys.min()), int(ys.max()))
    comp6 = stack([s["shadow"], s["body"], s["carton"], arm6])
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    rgb = over(base, comp6)[250:400, 960:1120, :3]
    Image.fromarray(rgb).resize((640, 600), Image.NEAREST).save(QA / "08_after_shoulder_p6_magenta.png")


def shot10():
    s = {
        "body": load(AFTER / "shot10" / "shot10-body.png"),
        "arm": load(AFTER / "shot10" / "shot10-scan-arm.png"),
        "carton": load(AFTER / "shot10" / "shot10-carton.png"),
    }
    shoulder = (568, 448)
    for ang in (0, 5, -5):
        arm = s["arm"] if ang == 0 else rot(s["arm"], shoulder, ang)
        comp = stack([s["carton"], s["body"], arm])
        alpha = comp[..., 3] > 40
        holes = ndimage.binary_fill_holes(alpha) & ~alpha
        ys, xs = np.where(holes)
        print(f"SHOT 10 after {ang:+d} holes", list(zip(xs.tolist(), ys.tolist()))[:20], "n", len(xs))
        if len(xs):
            for x, y in zip(xs.tolist()[:8], ys.tolist()[:8]):
                print("   ", x, y, "comp", comp[y, x].tolist(), "body", s["body"][y, x].tolist(), "arm", arm[y, x].tolist())
        # near-gap: transparent within 2px of opaque, inside collar box, not exterior-only
        box = (430, 400, 620, 520)
        x0, y0, x1, y1 = box
        trans = comp[..., 3] < 40
        near_op = ndimage.binary_dilation(alpha, iterations=2)
        near_gap = trans & near_op
        # enclosed-ish: transparent pixels whose neighborhood is mostly character or cream
        region = np.zeros((H, W), bool)
        region[y0:y1, x0:x1] = True
        # magenta-looking: alpha 0 inside collar region that is surrounded
        print(f"  near-gap in collar box {int((near_gap & region).sum())}")
        if ang == 5:
            save_mark(comp, (430, 400, 620, 520), holes, "10_after_p5_holes_marked.png", 4)
            rgb = over(np.dstack([np.full((H, W, 3), 255, np.uint8) * np.array([1, 0, 1], np.uint8), np.full((H, W), 255, np.uint8)]), comp)
            # rebuild magenta properly
            base = np.zeros((H, W, 4), np.uint8)
            base[..., 0] = 255
            base[..., 2] = 255
            base[..., 3] = 255
            rgb = over(base, comp)[400:520, 430:620, :3]
            Image.fromarray(rgb).resize((760, 480), Image.NEAREST).save(QA / "10_after_p5_collar_magenta.png")
    # rest collar
    comp = stack([s["carton"], s["body"], s["arm"]])
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    rgb = over(base, comp)[400:520, 430:620, :3]
    Image.fromarray(rgb).resize((760, 480), Image.NEAREST).save(QA / "10_after_rest_collar_magenta.png")


def shot11():
    body = load(AFTER / "shot11" / "shot11-body.png")
    head = load(AFTER / "shot11" / "shot11-head-support.png")
    neck = (848, 642)
    for ang in (3, -3):
        hd = rot(head, neck, ang)
        body_c = cream(body)
        exposed = body_c & ~(hd[..., 3] > 40) & ndimage.binary_dilation(hd[..., 3] > 40, iterations=6)
        ys, xs = np.where(exposed)
        print(f"SHOT 11 after {ang:+d} exposed body cream", len(xs))
        if len(xs):
            print("  x", int(xs.min()), int(xs.max()), "y", int(ys.min()), int(ys.max()))
            for x, y in list(zip(xs.tolist(), ys.tolist()))[:12]:
                print("   ", x, y, body[y, x, :3].tolist())
        comp = stack([body, hd])
        holes = ndimage.binary_fill_holes(comp[..., 3] > 40) & ~(comp[..., 3] > 40)
        ys, xs = np.where(holes)
        print(f"  holes", list(zip(xs.tolist(), ys.tolist())))


def warehouse_like(arr):
    rgb = arr[..., :3].astype(np.int16)
    vis = arr[..., 3] > 20
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    creamish = mn > 110
    red = (rgb[..., 0] > 80) & (rgb[..., 0] > rgb[..., 1] + 20) & (rgb[..., 0] > rgb[..., 2] + 20)
    ink = mx <= 40
    mid = (mx >= 40) & (mx <= 190)
    brown = (rgb[..., 0] > rgb[..., 2] + 6) & (rgb[..., 1] > rgb[..., 2])
    gray = (np.abs(rgb[..., 0] - rgb[..., 1]) < 18) & (np.abs(rgb[..., 1] - rgb[..., 2]) < 18)
    return vis & ~creamish & ~red & ~ink & mid & (brown | gray)


def shot12():
    parts = {
        "shadow": load(AFTER / "shot12" / "shot12-contact-shadow.png"),
        "far": load(AFTER / "shot12" / "shot12-leg-far.png"),
        "cross": load(AFTER / "shot12" / "shot12-leg-crossing.png"),
        "torso": load(AFTER / "shot12" / "shot12-torso.png"),
    }
    rest = stack([parts["shadow"], parts["far"], parts["cross"], parts["torso"]])
    vis = rest[..., 3] > 20
    edge = vis & ndimage.binary_dilation(~vis, iterations=4)
    wh = warehouse_like(rest) & edge
    regions = {
        "trousers": (480, 560, 820, 980),
        "wrists": (400, 480, 860, 700),
        "shoes": (360, 880, 840, 1060),
    }
    for name, box in regions.items():
        x0, y0, x1, y1 = box
        sel = wh.copy()
        sel[:y0] = False
        sel[y1:] = False
        sel[:, :x0] = False
        sel[:, x1:] = False
        ys, xs = np.where(sel)
        print(f"SHOT 12 remain {name}", len(xs))
        if len(xs) == 0:
            continue
        colors = rest[ys, xs, :3]
        print("  mean rgb", colors.mean(axis=0).round(1).tolist(), "min", colors.min(axis=0).tolist(), "max", colors.max(axis=0).tolist())
        # unique-ish sample
        step = max(1, len(xs) // 8)
        for i in range(0, len(xs), step):
            x, y = int(xs[i]), int(ys[i])
            print("   ", x, y, rest[y, x].tolist())
        save_mark(rest, box, sel, f"12_remain_{name}_marked.png", 2)


if __name__ == "__main__":
    shot08()
    shot10()
    shot11()
    shot12()
