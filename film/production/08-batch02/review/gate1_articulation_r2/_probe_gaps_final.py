"""Pixel checks for remaining Gate 1 r2 defects."""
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


def magenta_comp(comp):
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    return over(base, comp)


def magenta_px(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (r > 180) & (b > 180) & (g < 80)


def save_crop(rgb, box, name, scale=3):
    x0, y0, x1, y1 = box
    im = Image.fromarray(rgb[y0:y1, x0:x1], "RGB")
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    im.save(QA / name)


def mark(rgb, mask, box, name, scale=3):
    x0, y0, x1, y1 = box
    out = rgb[y0:y1, x0:x1].copy()
    out[mask[y0:y1, x0:x1]] = (0, 255, 0)
    im = Image.fromarray(out, "RGB").resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
    im.save(QA / name)


def box_mask(box):
    x0, y0, x1, y1 = box
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = True
    return m


def shot11():
    neck = (848, 642)
    collar = (620, 560, 820, 720)
    hair = (560, 480, 860, 640)
    cuff = (640, 620, 860, 760)
    for tag, folder in (("BEFORE", BEFORE), ("AFTER", AFTER)):
        body = load(folder / "shot11" / "shot11-body.png")
        head = load(folder / "shot11" / "shot11-head-support.png")
        rest = stack([body, head])
        for ang in (0, 3, -3):
            hd = head if ang == 0 else rot(head, neck, ang)
            comp = stack([body, hd])
            rgb = magenta_comp(comp)
            mag = magenta_px(rgb)
            # interior gap: magenta enclosed by character, or magenta adjacent to both body and head
            char = comp[..., 3] > 40
            holes = ndimage.binary_fill_holes(char) & ~char
            near_body = ndimage.binary_dilation(body[..., 3] > 40, iterations=2)
            near_head = ndimage.binary_dilation(hd[..., 3] > 40, iterations=2)
            join_gap = mag & near_body & near_head
            print(
                f"SHOT11 {tag} {ang:+d} collar magenta {int((mag & box_mask(collar)).sum())}"
                f" hair magenta {int((mag & box_mask(hair)).sum())}"
                f" join-gap {int((join_gap & (box_mask(collar) | box_mask(hair))).sum())}"
                f" enclosed {int(holes.sum())}"
            )
            if tag == "AFTER":
                save_crop(rgb[..., :3], hair, f"11_after_hair_{ang:+d}.png", 2)
                save_crop(rgb[..., :3], collar, f"11_after_collarbox_{ang:+d}.png", 2)
                mark(rgb[..., :3], join_gap, (560, 480, 900, 760), f"11_after_joingap_{ang:+d}.png", 2)
            # body cream exposed near head, restricted to collar/cuff boxes
            body_c = (body[..., 3] > 40) & (body[..., :3].min(axis=2) > 150)
            exposed = body_c & ~(hd[..., 3] > 80) & ndimage.binary_dilation(hd[..., 3] > 40, iterations=4)
            for name, box in (("collar", collar), ("cuff", cuff)):
                sel = exposed & box_mask(box)
                ys, xs = np.where(sel)
                print(f"  {name} exposed body cream {len(xs)}")
                if len(xs) and tag == "AFTER" and ang != 0:
                    mark(rgb[..., :3], sel, box, f"11_after_{name}_exposed_{ang:+d}.png", 3)
                    print("   sample", list(zip(xs[:8].tolist(), ys[:8].tolist())))


def shot10():
    shoulder = (568, 448)
    collar = (430, 400, 620, 520)
    for tag, folder in (("BEFORE", BEFORE), ("AFTER", AFTER)):
        body = load(folder / "shot10" / "shot10-body.png")
        arm = load(folder / "shot10" / "shot10-scan-arm.png")
        carton = load(folder / "shot10" / "shot10-carton.png")
        for ang in (0, 5, -5):
            ar = arm if ang == 0 else rot(arm, shoulder, ang)
            comp = stack([carton, body, ar])
            rgb = magenta_comp(comp)
            mag = magenta_px(rgb)
            char = comp[..., 3] > 40
            holes = ndimage.binary_fill_holes(char) & ~char
            near_body = ndimage.binary_dilation(body[..., 3] > 40, iterations=2)
            near_arm = ndimage.binary_dilation(ar[..., 3] > 40, iterations=2)
            join = mag & near_body & near_arm & box_mask(collar)
            print(
                f"SHOT10 {tag} {ang:+d} collar magenta {int((mag & box_mask(collar)).sum())}"
                f" join-gap {int(join.sum())} enclosed-box {int((holes & box_mask(collar)).sum())}"
            )
            if tag == "AFTER" and ang == 5:
                mark(rgb[..., :3], join, collar, "10_after_p5_joingap_marked.png", 3)
                if join.any():
                    ys, xs = np.where(join)
                    print("  join samples", list(zip(xs[:12].tolist(), ys[:12].tolist())))
                    for x, y in list(zip(xs[:6].tolist(), ys[:6].tolist())):
                        print("   ", x, y, "comp", comp[y, x].tolist(), "rgb", rgb[y, x, :3].tolist())


def shot12():
    bg = load(BG / "shot12-bg.png")
    for tag, folder in (("BEFORE", BEFORE), ("AFTER", AFTER)):
        layers = [
            load(folder / "shot12" / "shot12-contact-shadow.png"),
            load(folder / "shot12" / "shot12-leg-far.png"),
            load(folder / "shot12" / "shot12-leg-crossing.png"),
            load(folder / "shot12" / "shot12-torso.png"),
        ]
        rest = stack(layers)
        onbg = over(bg, rest)
        vis = rest[..., 3] > 20
        edge = vis & ndimage.binary_dilation(~vis, iterations=3)
        rgb = rest[..., :3].astype(np.int16)
        bgr = bg[..., :3].astype(np.int16)
        dist = np.abs(rgb - bgr).sum(axis=2)
        cream = rgb.min(axis=2) > 120
        red = (rgb[..., 0] > 80) & (rgb[..., 0] > rgb[..., 1] + 20) & (rgb[..., 0] > rgb[..., 2] + 20)
        ink = rgb.max(axis=2) <= 36
        # character edge pixel whose color is closer to the warehouse bg than to ink/cream
        stuck = edge & ~cream & ~red & ~ink & (dist < 70) & (rest[..., 3] > 40)
        regions = {
            "trousers": (480, 560, 820, 980),
            "wrists": (400, 480, 860, 700),
            "shoes": (360, 880, 840, 1060),
        }
        print(f"SHOT12 {tag} bg-matched edge px {int(stuck.sum())}")
        for name, box in regions.items():
            sel = stuck & box_mask(box)
            print(f"  {name} {int(sel.sum())}")
            if tag == "AFTER" and sel.any():
                ys, xs = np.where(sel)
                print("   mean", rest[ys, xs, :3].mean(0).round(1).tolist(), "bg", bg[ys, xs, :3].mean(0).round(1).tolist())
                mark(onbg[..., :3], sel, box, f"12_after_bgmatch_{name}.png", 2)
        if tag == "AFTER":
            save_crop(onbg[..., :3], (480, 700, 700, 980), "12_after_trousers_onbg.png", 2)
            save_crop(onbg[..., :3], (380, 880, 820, 1040), "12_after_shoes_onbg.png", 2)
            save_crop(onbg[..., :3], (400, 500, 860, 680), "12_after_wrists_onbg.png", 2)


if __name__ == "__main__":
    shot11()
    shot10()
    shot12()
