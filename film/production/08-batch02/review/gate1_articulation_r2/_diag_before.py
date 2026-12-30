"""Diagnose Gate 1 defects on shots 08, 10, 11, 12. Writes crops only."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
PKG = BATCH / "assets" / "layered_repaired_chatgpt" / "RELENT_Batch02_Repaired_Review"
PARTS = PKG / "02_articulation_candidates"
CLEAN = PKG / "01_clean_poses"
BG = BATCH / "assets" / "layered_approved"
CORR08 = BATCH / "review" / "gate1_articulation" / "corrected_layers" / "shot08"
OUT = BATCH / "review" / "gate1_articulation_r2" / "_diag"
W, H = 1920, 1080
OUT.mkdir(parents=True, exist_ok=True)


def load(path: Path) -> np.ndarray:
    im = Image.open(path).convert("RGBA")
    if im.size != (W, H):
        raise SystemExit(f"{path} is {im.size}")
    return np.array(im)


def cream_mask(a: np.ndarray, thr: int = 160) -> np.ndarray:
    vis = a[..., 3] > 40
    rgb = a[..., :3].astype(np.int16)
    return vis & (rgb.min(axis=2) > thr)


def save_crop(arr: np.ndarray, box, name: str, scale: int = 3, color=None) -> None:
    im = Image.fromarray(arr, "RGBA")
    if color is not None:
        canvas = Image.new("RGBA", im.size, (*color, 255))
        im = Image.alpha_composite(canvas, im)
    crop = im.convert("RGB").crop(box)
    if scale != 1:
        crop = crop.resize((crop.width * scale, crop.height * scale), Image.NEAREST)
    crop.save(OUT / name)


def overlay_stack(layers: list[np.ndarray]) -> np.ndarray:
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = Image.alpha_composite(canvas, Image.fromarray(layer, "RGBA"))
    return np.array(canvas)


def rotate(a: np.ndarray, pivot, angle: float) -> np.ndarray:
    im = Image.fromarray(a, "RGBA").rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False)
    return np.array(im)


def mark_overlap(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    vis = np.zeros((H, W, 3), dtype=np.uint8)
    vis[:] = (20, 20, 20)
    am = a[..., 3] > 40
    bm = b[..., 3] > 40
    vis[am] = (40, 80, 180)
    vis[bm] = (40, 180, 80)
    vis[am & bm] = (220, 40, 40)
    ac = cream_mask(a)
    bc = cream_mask(b)
    vis[ac] = (232, 221, 197)
    vis[bc & ~ac] = (255, 255, 80)
    vis[ac & bc] = (255, 0, 0)
    return vis


def cream_overlap_stats(name: str, a: np.ndarray, b: np.ndarray) -> dict:
    ac = cream_mask(a)
    bc = cream_mask(b)
    both = ac & bc
    ys, xs = np.where(both)
    bbox = None
    if len(xs):
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    stats = {
        "name": name,
        "cream_overlap_px": int(both.sum()),
        "bbox": bbox,
    }
    print(stats)
    return stats


def warehouse_like(rgb: np.ndarray) -> np.ndarray:
    r, g, b = rgb[..., 0].astype(np.int16), rgb[..., 1].astype(np.int16), rgb[..., 2].astype(np.int16)
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    grayish = (mx - mn) < 28
    mid = (mx > 35) & (mx < 175)
    warm = (r > g - 8) & (g > b - 12) & (r > 40) & (r < 190)
    return grayish & mid & warm


def analyze_12() -> None:
    far = load(PARTS / "shot12" / "shot12-leg-far.png")
    cross = load(PARTS / "shot12" / "shot12-leg-crossing.png")
    torso = load(PARTS / "shot12" / "shot12-torso.png")
    shadow = load(PARTS / "shot12" / "shot12-contact-shadow.png")
    clean = load(CLEAN / "shot12-character.png")
    bg = load(BG / "shot12-bg.png")
    plate = load(BATCH / "assets" / "shot12-plate.png")

    rest = overlay_stack([shadow, far, cross, torso])
    char = overlay_stack([far, cross, torso])

    for name, layer in (("far", far), ("cross", cross), ("torso", torso), ("clean", clean), ("rest", rest)):
        vis = layer[..., 3] > 20
        wh = warehouse_like(layer[..., :3]) & vis
        # warehouse-like pixels that match nearby bg or plate
        bg_rgb = bg[..., :3].astype(np.int16)
        ly_rgb = layer[..., :3].astype(np.int16)
        near_bg = np.abs(ly_rgb - bg_rgb).sum(axis=2) < 40
        match = wh & near_bg
        print(f"shot12 {name}: warehouse-like {int(wh.sum())} match-bg {int(match.sum())} vis {int(vis.sum())}")
        if match.any():
            ys, xs = np.where(match)
            print("  match bbox", int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))

    # edge fringe: character pixels near transparent that are not black/cream/red
    vis = char[..., 3] > 8
    edge = vis & ndimage.binary_dilation(~vis, iterations=3)
    rgb = char[..., :3].astype(np.int16)
    cream = (rgb.min(axis=2) > 160) & (char[..., 3] > 40)
    red = (rgb[..., 0] > 90) & (rgb[..., 0] > rgb[..., 1] + 30) & (rgb[..., 0] > rgb[..., 2] + 30)
    black = rgb.max(axis=2) < 40
    other = edge & ~cream & ~red & ~black
    print("shot12 edge other", int(other.sum()), "edge", int(edge.sum()))
    if other.any():
        ys, xs = np.where(other)
        print("  edge other bbox", int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
        print("  sample rgb", char[ys[0], xs[0], :3].tolist(), "alpha", int(char[ys[0], xs[0], 3]))
        # cluster by region
        for label, box in (
            ("torso wrists", (480, 480, 780, 700)),
            ("trousers", (430, 560, 780, 920)),
            ("shoes", (380, 880, 820, 1040)),
        ):
            x0, y0, x1, y1 = box
            m = other[y0:y1, x0:x1]
            print(f"  {label} other {int(m.sum())}")

    save_crop(rest, (380, 880, 820, 1040), "12_shoes_magenta.png", 3, (255, 0, 255))
    save_crop(rest, (430, 560, 780, 920), "12_trousers_magenta.png", 2, (255, 0, 255))
    save_crop(torso, (500, 500, 780, 700), "12_wrists_torso_magenta.png", 3, (255, 0, 255))
    save_crop(far, (430, 800, 700, 1040), "12_farleg_white.png", 3, (255, 255, 255))
    save_crop(cross, (380, 800, 700, 1040), "12_crossleg_white.png", 3, (255, 255, 255))
    onbg = overlay_stack([bg, rest])
    save_crop(onbg, (380, 860, 820, 1045), "12_shoes_onbg.png", 3)
    save_crop(onbg, (430, 560, 780, 920), "12_trousers_onbg.png", 2)
    save_crop(onbg, (500, 500, 780, 700), "12_wrists_onbg.png", 3)

    # highlight warehouse-like pixels in red on rest
    vis_img = rest.copy()
    mark = warehouse_like(char[..., :3]) & (char[..., 3] > 20)
    vis_img[mark] = (255, 0, 0, 255)
    save_crop(vis_img, (380, 480, 820, 1045), "12_warehouse_mark.png", 2, (255, 0, 255))


def analyze_08() -> None:
    body = load(CORR08 / "shot08-body.png")
    arm = load(PARTS / "shot08" / "shot08-raised-arm.png")
    upper = load(PARTS / "shot08" / "shot08-upper-arm.png")
    forearm = load(CORR08 / "shot08-forearm-hand.png")
    carton = load(PARTS / "shot08" / "shot08-carton.png")
    shadow = load(PARTS / "shot08" / "shot08-contact-shadow.png")
    orig_body = load(PARTS / "shot08" / "shot08-body.png")
    clean = load(CLEAN / "shot08-character.png")

    cream_overlap_stats("08 body vs raised arm", body, arm)
    cream_overlap_stats("08 orig body vs raised arm", orig_body, arm)
    cream_overlap_stats("08 body vs upper", body, upper)
    cream_overlap_stats("08 upper vs forearm", upper, forearm)
    cream_overlap_stats("08 body vs forearm", body, forearm)

    vis = mark_overlap(body, arm)
    Image.fromarray(vis, "RGB").crop((900, 140, 1240, 460)).resize((1020, 960), Image.NEAREST).save(OUT / "08_body_arm_overlap.png")
    vis2 = mark_overlap(upper, forearm)
    Image.fromarray(vis2, "RGB").crop((990, 140, 1220, 360)).resize((690, 660), Image.NEAREST).save(OUT / "08_upper_forearm_overlap.png")

    rest = overlay_stack([shadow, body, carton, arm])
    plus = overlay_stack([shadow, body, carton, rotate(arm, (1002, 292), 6)])
    minus = overlay_stack([shadow, body, carton, rotate(arm, (1002, 292), -6)])
    save_crop(rest, (940, 230, 1140, 420), "08_rest_shoulder.png", 3, (255, 0, 255))
    save_crop(plus, (940, 230, 1140, 420), "08_plus6_shoulder.png", 3, (255, 0, 255))
    save_crop(minus, (940, 230, 1140, 420), "08_minus6_shoulder.png", 3, (255, 0, 255))
    save_crop(body, (940, 220, 1100, 430), "08_body_shoulder.png", 3, (255, 0, 255))
    save_crop(arm, (940, 180, 1180, 430), "08_arm_shoulder.png", 3, (255, 0, 255))
    save_crop(orig_body, (940, 220, 1100, 430), "08_orig_body_shoulder.png", 3, (255, 0, 255))
    save_crop(clean, (940, 180, 1180, 430), "08_clean_shoulder.png", 3, (255, 0, 255))

    # cream on body inside arm silhouette
    body_cream_under_arm = cream_mask(body) & (arm[..., 3] > 200)
    print("08 body cream under arm", int(body_cream_under_arm.sum()))
    orig_under = cream_mask(orig_body) & (arm[..., 3] > 200)
    print("08 orig body cream under arm", int(orig_under.sum()))


def analyze_10() -> None:
    body = load(PARTS / "shot10" / "shot10-body.png")
    arm = load(PARTS / "shot10" / "shot10-scan-arm.png")
    grip = load(PARTS / "shot10" / "shot10-grip-scanner.png")
    carton = load(PARTS / "shot10" / "shot10-carton.png")
    pose = load(CLEAN / "shot10-pose.png")
    rest = overlay_stack([carton, body, arm])
    plus = overlay_stack([carton, body, rotate(arm, (568, 448), 5)])
    minus = overlay_stack([carton, body, rotate(arm, (568, 448), -5)])
    cream_overlap_stats("10 body vs scan arm", body, arm)
    cream_overlap_stats("10 scan arm vs grip", arm, grip)

    vis = mark_overlap(body, arm)
    Image.fromarray(vis, "RGB").crop((500, 380, 820, 680)).resize((960, 900), Image.NEAREST).save(OUT / "10_body_arm_overlap.png")
    save_crop(rest, (500, 400, 760, 640), "10_rest_shoulder_magenta.png", 3, (255, 0, 255))
    save_crop(plus, (500, 400, 760, 640), "10_plus5_shoulder_magenta.png", 3, (255, 0, 255))
    save_crop(minus, (500, 400, 760, 640), "10_minus5_shoulder_magenta.png", 3, (255, 0, 255))
    save_crop(body, (500, 380, 700, 560), "10_body_shoulder.png", 3, (255, 0, 255))
    save_crop(arm, (500, 380, 820, 680), "10_arm_shoulder.png", 2, (255, 0, 255))
    save_crop(pose, (500, 380, 760, 640), "10_pose_shoulder.png", 3, (255, 0, 255))
    save_crop(rest, (500, 400, 900, 700), "10_arm_full_rest.png", 2, (255, 0, 255))

    # gap: transparent rest inside dilated union of body and arm near shoulder
    union = (body[..., 3] > 40) | (arm[..., 3] > 40)
    rest_a = rest[..., 3] > 40
    region = np.zeros((H, W), dtype=bool)
    region[400:560, 500:700] = True
    gap = region & ~rest_a & ndimage.binary_dilation(union, iterations=8)
    # enclosed-ish: transparent pixels with body nearby and arm nearby
    near_body = ndimage.binary_dilation(body[..., 3] > 40, iterations=12)
    near_arm = ndimage.binary_dilation(arm[..., 3] > 40, iterations=12)
    join_gap = region & ~rest_a & near_body & near_arm
    print("10 join gap px", int(join_gap.sum()))
    if join_gap.any():
        ys, xs = np.where(join_gap)
        print("  gap bbox", int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    marked = rest.copy()
    marked[join_gap] = (255, 255, 0, 255)
    save_crop(marked, (500, 400, 760, 640), "10_gap_mark.png", 3, (255, 0, 255))


def analyze_11() -> None:
    body = load(PARTS / "shot11" / "shot11-body.png")
    head = load(PARTS / "shot11" / "shot11-head-support.png")
    clean = load(CLEAN / "shot11-character.png")
    rest = overlay_stack([body, head])
    plus = overlay_stack([body, rotate(head, (848, 642), 3)])
    minus = overlay_stack([body, rotate(head, (848, 642), -3)])
    cream_overlap_stats("11 body vs head", body, head)
    vis = mark_overlap(body, head)
    Image.fromarray(vis, "RGB").crop((560, 400, 1000, 780)).resize((880, 760), Image.NEAREST).save(OUT / "11_body_head_overlap.png")
    save_crop(rest, (560, 400, 1000, 780), "11_rest.png", 2, (255, 0, 255))
    save_crop(plus, (560, 400, 1000, 780), "11_plus3.png", 2, (255, 0, 255))
    save_crop(minus, (560, 400, 1000, 780), "11_minus3.png", 2, (255, 0, 255))
    save_crop(body, (560, 480, 980, 760), "11_body_neck.png", 2, (255, 0, 255))
    save_crop(head, (560, 400, 1000, 780), "11_head_support.png", 2, (255, 0, 255))
    save_crop(plus, (560, 560, 900, 760), "11_plus3_collar.png", 3, (255, 0, 255))
    save_crop(minus, (560, 560, 900, 760), "11_minus3_collar.png", 3, (255, 0, 255))
    save_crop(plus, (620, 400, 860, 620), "11_plus3_hair.png", 3, (255, 0, 255))
    save_crop(minus, (620, 400, 860, 620), "11_minus3_hair.png", 3, (255, 0, 255))

    region = np.zeros((H, W), dtype=bool)
    region[520:760, 600:980] = True
    near_body = ndimage.binary_dilation(body[..., 3] > 40, iterations=10)
    near_head = ndimage.binary_dilation(head[..., 3] > 40, iterations=10)
    for label, im in (("rest", rest), ("plus", plus), ("minus", minus)):
        gap = region & (im[..., 3] < 40) & near_body & near_head
        print(f"11 {label} join gap", int(gap.sum()))
        if gap.any():
            ys, xs = np.where(gap)
            print("  bbox", int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))


def main() -> None:
    analyze_08()
    analyze_10()
    analyze_11()
    analyze_12()


if __name__ == "__main__":
    main()
