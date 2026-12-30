"""Pixel checks on the official r2 joint positions and Shot 12 edges."""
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
    im = Image.open(path).convert("RGBA")
    if im.size != (W, H):
        raise SystemExit(f"{path} {im.size}")
    return np.array(im)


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
    vis = arr[..., 3] > a
    return vis & (arr[..., :3].min(axis=2) > mn)


def save_crop(arr, box, name, scale=4, bg=None):
    x0, y0, x1, y1 = box
    rgb = arr[y0:y1, x0:x1, :3] if arr.shape[-1] == 3 else None
    if arr.shape[-1] == 4:
        if bg is None:
            base = np.zeros((H, W, 3), np.uint8)
            base[..., 0] = 255
            base[..., 2] = 255
            comp = over(np.dstack([base, np.full((H, W), 255, np.uint8)]), arr)
            rgb = comp[y0:y1, x0:x1, :3]
        else:
            comp = over(bg, arr)
            rgb = comp[y0:y1, x0:x1, :3]
    im = Image.fromarray(rgb, "RGB")
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    QA.mkdir(parents=True, exist_ok=True)
    im.save(QA / name)


def parts(folder, shot, names):
    loaded = {k: load(folder / shot / v) for k, v in names.items()}
    loaded["bg"] = load(BG / f"{shot}-bg.png")
    return loaded


def shot08():
    names = {
        "shadow": "shot08-contact-shadow.png",
        "body": "shot08-body.png",
        "carton": "shot08-carton.png",
        "arm": "shot08-raised-arm.png",
        "upper": "shot08-upper-arm.png",
        "forearm": "shot08-forearm-hand.png",
    }
    print("=== SHOT 08 ===")
    for label, folder in (("BEFORE", BEFORE), ("AFTER", AFTER)):
        s = parts(folder, "shot08", names)
        shoulder = (1002, 292)
        for ang in (0, 6, -6):
            arm = s["arm"] if ang == 0 else rot(s["arm"], shoulder, ang)
            comp = stack([s["shadow"], s["body"], s["carton"], arm])
            body_c = cream(s["body"])
            arm_a = arm[..., 3] > 40
            # body cream that is not covered by the arm, within 8 px of the arm
            near = ndimage.binary_dilation(arm_a, iterations=8)
            exposed = body_c & ~arm_a & near
            box = (940, 230, 1140, 420)
            x0, y0, x1, y1 = box
            n = int(exposed[y0:y1, x0:x1].sum())
            ys, xs = np.where(exposed[y0:y1, x0:x1])
            print(f"  {label} shoulder {ang:+d} exposed body cream in box: {n}")
            if n:
                pts = list(zip(xs[:8] + x0, ys[:8] + y0))
                print("    samples", pts, "rgb", [s["body"][y, x, :3].tolist() for x, y in pts[:4]])
        # elbow alt
        elbow = (1052, 250)
        for ang in (0, 8, -8):
            fa = s["forearm"] if ang == 0 else rot(s["forearm"], elbow, ang)
            upper_c = cream(s["upper"])
            fa_a = fa[..., 3] > 40
            near = ndimage.binary_dilation(fa_a, iterations=8)
            exposed = upper_c & ~fa_a & near
            box = (1000, 140, 1220, 360)
            x0, y0, x1, y1 = box
            n = int(exposed[y0:y1, x0:x1].sum())
            print(f"  {label} elbow {ang:+d} exposed upper cream in box: {n}")
            # magenta gap: transparent pixels enclosed near elbow
            comp = stack([s["shadow"], s["body"], s["carton"], s["upper"], fa])
            alpha = comp[..., 3] > 40
            filled = ndimage.binary_fill_holes(alpha)
            holes = filled & ~alpha
            print(f"  {label} elbow {ang:+d} enclosed holes: {int(holes.sum())}")
        if label == "AFTER":
            arm_m6 = rot(s["arm"], shoulder, -6)
            comp = stack([s["shadow"], s["body"], s["carton"], arm_m6])
            save_crop(comp, (960, 250, 1120, 400), "08_after_shoulder_m6_magenta.png", 4)
            fa = rot(s["forearm"], elbow, -8)
            comp = stack([s["shadow"], s["body"], s["carton"], s["upper"], fa])
            save_crop(comp, (1010, 160, 1180, 320), "08_after_elbow_m8_magenta.png", 4)
            save_crop(comp, (1010, 160, 1180, 320), "08_after_elbow_m8_bg.png", 4, bg=s["bg"])
        if label == "BEFORE":
            arm_m6 = rot(s["arm"], shoulder, -6)
            comp = stack([s["shadow"], s["body"], s["carton"], arm_m6])
            save_crop(comp, (960, 250, 1120, 400), "08_before_shoulder_m6_magenta.png", 4)
            fa = rot(s["forearm"], elbow, -8)
            comp = stack([s["shadow"], s["body"], s["carton"], s["upper"], fa])
            save_crop(comp, (1010, 160, 1180, 320), "08_before_elbow_m8_magenta.png", 4)


def shot10():
    names = {
        "body": "shot10-body.png",
        "arm": "shot10-scan-arm.png",
        "grip": "shot10-grip-scanner.png",
        "carton": "shot10-carton.png",
    }
    print("=== SHOT 10 ===")
    shoulder = (568, 448)
    wrist = (948, 618)
    for label, folder in (("BEFORE", BEFORE), ("AFTER", AFTER)):
        s = parts(folder, "shot10", names)
        for ang in (0, 5, -5):
            arm = s["arm"] if ang == 0 else rot(s["arm"], shoulder, ang)
            comp = stack([s["carton"], s["body"], arm])
            alpha = comp[..., 3] > 40
            filled = ndimage.binary_fill_holes(alpha)
            holes = filled & ~alpha
            box = (500, 400, 760, 640)
            x0, y0, x1, y1 = box
            print(f"  {label} shoulder {ang:+d} enclosed holes in box: {int(holes[y0:y1, x0:x1].sum())} total {int(holes.sum())}")
            body_c = cream(s["body"])
            arm_a = arm[..., 3] > 40
            near = ndimage.binary_dilation(arm_a, iterations=6)
            exposed = body_c & ~arm_a & near
            print(f"    exposed body cream near arm in box: {int(exposed[y0:y1, x0:x1].sum())}")
        # wrist alt gap
        arm_wo = s["arm"].copy()
        grip_a = s["grip"][..., 3] > 8
        arm_wo[grip_a, 3] = 0
        for ang in (0, -6, 6):
            grip = s["grip"] if ang == 0 else rot(s["grip"], wrist, ang)
            comp = stack([s["carton"], s["body"], arm_wo, grip])
            # gap between hand and scanner: transparent near both
            hand = arm_wo[..., 3] > 40
            g = grip[..., 3] > 40
            box = (900, 560, 1180, 780)
            x0, y0, x1, y1 = box
            region = np.zeros((H, W), bool)
            region[y0:y1, x0:x1] = True
            trans = (comp[..., 3] < 40) & region
            near_hand = ndimage.binary_dilation(hand, iterations=3)
            near_grip = ndimage.binary_dilation(g, iterations=3)
            between = trans & near_hand & near_grip
            print(f"  {label} wrist {ang:+d} transparent px near both hand and scanner: {int(between.sum())}")
        if label == "AFTER":
            arm = rot(s["arm"], shoulder, 5)
            comp = stack([s["carton"], s["body"], arm])
            save_crop(comp, (500, 400, 700, 560), "10_after_shoulder_p5_magenta.png", 3)
            arm = rot(s["arm"], shoulder, -5)
            comp = stack([s["carton"], s["body"], arm])
            save_crop(comp, (500, 400, 700, 560), "10_after_shoulder_m5_magenta.png", 3)
            grip = rot(s["grip"], wrist, -6)
            comp = stack([s["carton"], s["body"], arm_wo, grip])
            save_crop(comp, (900, 560, 1180, 760), "10_after_wrist_m6_bg.png", 3, bg=s["bg"])
        if label == "BEFORE":
            arm = rot(s["arm"], shoulder, 5)
            comp = stack([s["carton"], s["body"], arm])
            save_crop(comp, (500, 400, 700, 560), "10_before_shoulder_p5_magenta.png", 3)
            grip = rot(s["grip"], wrist, -6)
            arm_wo_b = s["arm"].copy()
            arm_wo_b[s["grip"][..., 3] > 8, 3] = 0
            comp = stack([s["carton"], s["body"], arm_wo_b, grip])
            save_crop(comp, (900, 560, 1180, 760), "10_before_wrist_m6_bg.png", 3, bg=s["bg"])


def shot11():
    names = {"body": "shot11-body.png", "head": "shot11-head-support.png"}
    print("=== SHOT 11 ===")
    neck = (848, 642)
    for label, folder in (("BEFORE", BEFORE), ("AFTER", AFTER)):
        s = parts(folder, "shot11", names)
        for ang in (0, 3, -3):
            head = s["head"] if ang == 0 else rot(s["head"], neck, ang)
            comp = stack([s["body"], head])
            alpha = comp[..., 3] > 40
            filled = ndimage.binary_fill_holes(alpha)
            holes = filled & ~alpha
            print(f"  {label} head {ang:+d} enclosed holes: {int(holes.sum())}")
            body_c = cream(s["body"])
            head_a = head[..., 3] > 40
            near = ndimage.binary_dilation(head_a, iterations=6)
            exposed = body_c & ~head_a & near
            # collar/cuff regions
            collar = np.zeros((H, W), bool)
            collar[560:700, 700:920] = True
            cuff = np.zeros((H, W), bool)
            cuff[620:760, 640:860] = True
            print(f"    exposed body cream near head collar box: {int((exposed & collar).sum())} cuff box: {int((exposed & cuff).sum())}")
        if label == "AFTER":
            head = rot(s["head"], neck, -3)
            comp = stack([s["body"], head])
            save_crop(comp, (620, 560, 860, 760), "11_after_head_m3_magenta.png", 3)
            save_crop(comp, (700, 540, 920, 700), "11_after_collar_m3_magenta.png", 3)
            head = rot(s["head"], neck, 3)
            comp = stack([s["body"], head])
            save_crop(comp, (700, 540, 920, 700), "11_after_collar_p3_magenta.png", 3)
        if label == "BEFORE":
            head = rot(s["head"], neck, -3)
            comp = stack([s["body"], head])
            save_crop(comp, (620, 560, 860, 760), "11_before_head_m3_magenta.png", 3)
            save_crop(comp, (700, 540, 920, 700), "11_before_collar_m3_magenta.png", 3)
            head = rot(s["head"], neck, 3)
            comp = stack([s["body"], head])
            save_crop(comp, (700, 540, 920, 700), "11_before_collar_p3_magenta.png", 3)


def warehouse(arr):
    rgb = arr[..., :3].astype(np.int16)
    vis = arr[..., 3] > 20
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    creamish = mn > 110
    red = (rgb[..., 0] > 80) & (rgb[..., 0] > rgb[..., 1] + 20) & (rgb[..., 0] > rgb[..., 2] + 20)
    ink = mx <= 40
    mid = (mx >= 40) & (mx <= 190)
    brown = (rgb[..., 0] > rgb[..., 2] + 6) & (rgb[..., 1] > rgb[..., 2])
    gray = np.abs(rgb[..., 0] - rgb[..., 1]) < 18
    gray = gray & (np.abs(rgb[..., 1] - rgb[..., 2]) < 18)
    return vis & ~creamish & ~red & ~ink & mid & (brown | gray)


def edge_mask(arr, dist=4):
    vis = arr[..., 3] > 20
    dil = ndimage.binary_dilation(~vis, iterations=dist)
    return vis & dil


def shot12():
    names = {
        "shadow": "shot12-contact-shadow.png",
        "far": "shot12-leg-far.png",
        "cross": "shot12-leg-crossing.png",
        "torso": "shot12-torso.png",
    }
    print("=== SHOT 12 ===")
    regions = {
        "trousers": (480, 560, 820, 980),
        "wrists": (400, 480, 860, 700),
        "shoes": (360, 880, 840, 1060),
    }
    for label, folder in (("BEFORE", BEFORE), ("AFTER", AFTER)):
        s = parts(folder, "shot12", names)
        for part in ("far", "cross", "torso"):
            wh = warehouse(s[part]) & edge_mask(s[part], 5)
            print(f"  {label} {part} warehouse-like edge px: {int(wh.sum())}")
        char = stack([s["far"], s["cross"], s["torso"]])
        alpha = char[..., 3] > 40
        holes = ndimage.binary_fill_holes(alpha) & ~alpha
        print(f"  {label} character enclosed holes: {int(holes.sum())}")
        red = (char[..., 0] > 80) & (char[..., 0] > char[..., 1] + 20) & (char[..., 0] > char[..., 2] + 20) & (char[..., 3] > 200)
        cream_n = (char[..., :3].min(axis=2) > 135) & (char[..., 3] > 40)
        print(f"  {label} red px: {int(red.sum())} cream px: {int(cream_n.sum())}")
        shadow_same = True
        if label == "AFTER":
            bshadow = load(BEFORE / "shot12" / "shot12-contact-shadow.png")
            shadow_same = np.array_equal(s["shadow"], bshadow)
            print(f"  AFTER shadow unchanged vs before: {shadow_same}")
            bg_now = load(BG / "shot12-bg.png")
            print(f"  bg loaded size ok")
        rest = stack([s["shadow"], s["far"], s["cross"], s["torso"]])
        for rname, box in regions.items():
            x0, y0, x1, y1 = box
            wh = warehouse(rest) & edge_mask(rest, 4)
            print(f"  {label} rest {rname} warehouse-like edge: {int(wh[y0:y1, x0:x1].sum())}")
        hip_far = (652, 582)
        hip_cross = (548, 582)
        for name, far, cross in (
            ("rest", s["far"], s["cross"]),
            ("far+4", rot(s["far"], hip_far, 4), s["cross"]),
            ("cross+4", s["far"], rot(s["cross"], hip_cross, 4)),
        ):
            comp = stack([s["shadow"], far, cross, s["torso"]])
            # hip overlap: both leg and torso opaque near hips
            box = (500, 530, 740, 720)
            x0, y0, x1, y1 = box
            legs = (far[..., 3] > 40) | (cross[..., 3] > 40)
            torso = s["torso"][..., 3] > 40
            print(f"  {label} {name} hip-box leg/torso overlap: {int((legs & torso)[y0:y1, x0:x1].sum())}")
        if label == "AFTER":
            save_crop(rest, (500, 700, 760, 980), "12_after_trousers_magenta.png", 3)
            save_crop(rest, (380, 900, 820, 1040), "12_after_shoes_white.png", 3, bg=np.dstack([np.full((H, W, 3), 255, np.uint8), np.full((H, W), 255, np.uint8)]))
            save_crop(rest, (430, 500, 820, 680), "12_after_wrists_white.png", 3, bg=np.dstack([np.full((H, W, 3), 255, np.uint8), np.full((H, W), 255, np.uint8)]))
        if label == "BEFORE":
            save_crop(rest, (500, 700, 760, 980), "12_before_trousers_magenta.png", 3)
            save_crop(rest, (380, 900, 820, 1040), "12_before_shoes_white.png", 3, bg=np.dstack([np.full((H, W, 3), 255, np.uint8), np.full((H, W), 255, np.uint8)]))


if __name__ == "__main__":
    shot08()
    shot10()
    shot11()
    shot12()
    print("crops", QA)
