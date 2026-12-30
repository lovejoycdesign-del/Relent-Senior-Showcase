"""Build Shot 12 articulated walk parts from R2 approved working copies.

Writes only into gate2_motion_r2. Does not modify locked originals.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\review\gate1_articulation_r2\corrected_layers\shot12"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot12-bg.png"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets\shot12_articulated"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot12"
W, H = 1920, 1080

# Plate-space joints for the approved rear stride.
JOINTS = {
    "far": {
        "hip": (652, 608),
        "knee": (670, 828),
        "ankle": (708, 900),
        "foot": (730, 955),
    },
    "cross": {
        "hip": (548, 612),
        "knee": (548, 812),
        "ankle": (500, 900),
        "foot": (470, 960),
    },
}


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def alpha_mask(im: Image.Image, thresh: int = 10) -> np.ndarray:
    arr = np.array(im)
    return arr[:, :, 3] > thresh


def save(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def band_mask(y0: int, y1: int, overlap: int = 28) -> np.ndarray:
    m = np.zeros((H, W), dtype=bool)
    a = max(0, y0 - overlap)
    b = min(H, y1 + overlap)
    m[a:b, :] = True
    return m


def apply_mask(im: Image.Image, keep: np.ndarray) -> Image.Image:
    arr = np.array(im)
    arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0)
    return Image.fromarray(arr)


def joint_disk(cx: int, cy: int, r: int, color=(8, 8, 8, 255)) -> Image.Image:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
    return im


def opaque_bbox(im: Image.Image):
    m = alpha_mask(im)
    ys, xs = np.where(m)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def split_leg(im: Image.Image, joints: dict, prefix: str) -> dict[str, Image.Image]:
    hip_y = joints["hip"][1]
    knee_y = joints["knee"][1]
    ankle_y = joints["ankle"][1]
    thigh = apply_mask(im, band_mask(hip_y - 40, knee_y, 32))
    shin = apply_mask(im, band_mask(knee_y, ankle_y, 32))
    foot = apply_mask(im, band_mask(ankle_y, H, 26))
    # Keep a little hip overlap from the original upper pixels.
    return {
        f"{prefix}-thigh.png": thigh,
        f"{prefix}-shin.png": shin,
        f"{prefix}-foot.png": foot,
        f"{prefix}-full.png": im.copy(),
    }


def extract_backpack(torso: Image.Image) -> tuple[Image.Image, Image.Image]:
    arr = np.array(torso)
    # Backpack sits on the screen-left/center back of the jacket.
    poly = [
        (468, 188),
        (618, 168),
        (668, 230),
        (676, 430),
        (640, 512),
        (500, 528),
        (452, 470),
        (438, 280),
    ]
    mask_im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask_im).polygon(poly, fill=255)
    mask_im = mask_im.filter(ImageFilter.GaussianBlur(1.2))
    mask = np.array(mask_im)
    pack = arr.copy()
    body = arr.copy()
    pack[:, :, 3] = np.minimum(pack[:, :, 3], mask)
    # Keep jacket under the pack so a small pack shift does not open a hole.
    # Body keeps the original torso; pack is an extra overlay for secondary motion.
    return Image.fromarray(body), Image.fromarray(pack)


def composite_rest(parts: dict[str, Image.Image], bg: Image.Image) -> Image.Image:
    canvas = bg.copy()
    order = [
        "shadow",
        "far-thigh",
        "far-shin",
        "far-foot",
        "cross-thigh",
        "cross-shin",
        "cross-foot",
        "torso",
        "backpack",
    ]
    for name in order:
        canvas.alpha_composite(parts[name])
    return canvas


def diff_stats(a: Image.Image, b: Image.Image) -> dict:
    aa = np.array(a.convert("RGB")).astype(np.int16)
    bb = np.array(b.convert("RGB")).astype(np.int16)
    d = np.abs(aa - bb).max(axis=2)
    return {
        "changed_px": int((d > 12).sum()),
        "max_delta": int(d.max()),
        "mean_delta": float(d.mean()),
    }


def mirror_legs_around(im: Image.Image, cx: int) -> Image.Image:
    arr = np.array(im)
    out = np.zeros_like(arr)
    # Mirror only the lower-body pixels.
    src = arr.copy()
    for x in range(W):
        mx = 2 * cx - x
        if 0 <= mx < W:
            out[:, x] = src[:, mx]
    # Clear torso-height pixels so the mirrored overlay is legs only.
    out[:560, :, 3] = 0
    return Image.fromarray(out)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)

    torso = load(SRC / "shot12-torso.png")
    far = load(SRC / "shot12-leg-far.png")
    cross = load(SRC / "shot12-leg-crossing.png")
    shadow = load(SRC / "shot12-contact-shadow.png")
    bg = load(BG)

    body, backpack = extract_backpack(torso)
    parts_imgs = {
        "shadow": shadow,
        "torso": body,
        "backpack": backpack,
    }
    parts_imgs.update({k.replace(".png", ""): v for k, v in split_leg(far, JOINTS["far"], "far").items()})
    parts_imgs.update({k.replace(".png", ""): v for k, v in split_leg(cross, JOINTS["cross"], "cross").items()})

    # Joint underlaps sit behind shin/foot so rotation stays closed.
    under = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for side in ("far", "cross"):
        for jname, radius in (("hip", 28), ("knee", 24), ("ankle", 20)):
            cx, cy = JOINTS[side][jname]
            under.alpha_composite(joint_disk(cx, cy, radius))
    parts_imgs["joint-underlap"] = under

    for name, im in parts_imgs.items():
        save(im, OUT / f"shot12-{name}.png")

    # Rest reassembly vs approved Gate 2 stack.
    approved = bg.copy()
    approved.alpha_composite(shadow)
    approved.alpha_composite(far)
    approved.alpha_composite(cross)
    approved.alpha_composite(torso)

    rebuilt = bg.copy()
    rebuilt.alpha_composite(shadow)
    rebuilt.alpha_composite(under)
    rebuilt.alpha_composite(parts_imgs["far-thigh"])
    rebuilt.alpha_composite(parts_imgs["far-shin"])
    rebuilt.alpha_composite(parts_imgs["far-foot"])
    rebuilt.alpha_composite(parts_imgs["cross-thigh"])
    rebuilt.alpha_composite(parts_imgs["cross-shin"])
    rebuilt.alpha_composite(parts_imgs["cross-foot"])
    rebuilt.alpha_composite(body)
    rebuilt.alpha_composite(backpack)

    save(approved, QA / "rest_approved.png")
    save(rebuilt, QA / "rest_rebuilt.png")
    approved.crop((380, 540, 820, 1040)).save(QA / "rest_approved_legs.png")
    rebuilt.crop((380, 540, 820, 1040)).save(QA / "rest_rebuilt_legs.png")

    # Opposite-stride construction: mirror the lower body around the hip midline.
    hip_mid = 600
    legs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    legs.alpha_composite(far)
    legs.alpha_composite(cross)
    mirrored = mirror_legs_around(legs, hip_mid)
    save(mirrored, OUT / "shot12-legs-opposite.png")
    opp = bg.copy()
    opp.alpha_composite(shadow)
    opp.alpha_composite(mirrored)
    opp.alpha_composite(torso)
    save(opp, QA / "opposite_mirror_preview.png")
    opp.crop((380, 540, 820, 1040)).save(QA / "opposite_mirror_legs.png")

    meta = {
        "joints": JOINTS,
        "hip_mid": hip_mid,
        "rest_diff": diff_stats(approved, rebuilt),
        "bboxes": {name: opaque_bbox(im) for name, im in parts_imgs.items()},
    }
    (OUT / "shot12_parts.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
