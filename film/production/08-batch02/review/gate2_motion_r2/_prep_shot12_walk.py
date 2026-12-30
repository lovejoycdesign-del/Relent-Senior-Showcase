"""Prepare Shot 12 A/B walk pose banks with clean ankle cuts."""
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
HIP_MID = 600

# Joints measured on the approved rear-facing legs. Ankles sit at the shoe cuffs.
JOINTS_A = {
    "screen_right": {"hip": (652, 608), "knee": (662, 822), "ankle": (688, 908), "sole": (720, 980)},
    "screen_left": {"hip": (548, 612), "knee": (538, 818), "ankle": (492, 908), "sole": (500, 1005)},
}


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def save(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def apply_mask(im: Image.Image, keep: np.ndarray) -> Image.Image:
    arr = np.array(im)
    arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0)
    return Image.fromarray(arr)


def y_keep(y0: int, y1: int) -> np.ndarray:
    m = np.zeros((H, W), dtype=bool)
    m[max(0, y0) : min(H, y1), :] = True
    return m


def split_leg(im: Image.Image, knee_y: int, ankle_y: int) -> dict[str, Image.Image]:
    # Overlap keeps the pant cuff and shoe collar covered while the joints bend.
    thigh = apply_mask(im, y_keep(540, knee_y + 34))
    shin = apply_mask(im, y_keep(knee_y - 34, ankle_y + 22))
    foot = apply_mask(im, y_keep(ankle_y - 34, H))
    return {"thigh": thigh, "shin": shin, "foot": foot}


def disk(cx: int, cy: int, r: int) -> Image.Image:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((cx - r, cy - r, cx + r, cy + r), fill=(6, 6, 6, 255))
    return im


def underlap(joints: dict) -> Image.Image:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for side in joints.values():
        im.alpha_composite(disk(*side["hip"], 30))
        im.alpha_composite(disk(*side["knee"], 24))
        im.alpha_composite(disk(*side["ankle"], 18))
    return im


def punch_backpack(torso: Image.Image) -> tuple[Image.Image, Image.Image]:
    poly = [
        (492, 214),
        (612, 198),
        (648, 248),
        (652, 418),
        (628, 498),
        (512, 508),
        (478, 448),
        (470, 286),
    ]
    mask_im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask_im).polygon(poly, fill=255)
    mask = np.array(mask_im.filter(ImageFilter.MaxFilter(3)))
    arr = np.array(torso)
    pack = arr.copy()
    pack[:, :, 3] = np.where(mask > 20, pack[:, :, 3], 0)
    body = arr.copy()
    interior = mask > 80
    body[interior, 0] = 8
    body[interior, 1] = 8
    body[interior, 2] = 8
    body[interior, 3] = np.maximum(body[interior, 3], 255)
    return Image.fromarray(body), Image.fromarray(pack)


def mirror_x(im: Image.Image, cx: int) -> Image.Image:
    arr = np.array(im)
    out = np.zeros_like(arr)
    for x in range(W):
        mx = 2 * cx - x
        if 0 <= mx < W:
            out[:, x] = arr[:, mx]
    return Image.fromarray(out)


def composite_pose(bg, shadow, under, parts, torso, pack) -> Image.Image:
    canvas = bg.copy()
    canvas.alpha_composite(shadow)
    canvas.alpha_composite(under)
    for name in ("right-thigh", "right-shin", "right-foot", "left-thigh", "left-shin", "left-foot"):
        canvas.alpha_composite(parts[name])
    canvas.alpha_composite(torso)
    canvas.alpha_composite(pack)
    return canvas


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    bg = load(BG)
    torso_src = load(SRC / "shot12-torso.png")
    far = load(SRC / "shot12-leg-far.png")
    cross = load(SRC / "shot12-leg-crossing.png")
    shadow = load(SRC / "shot12-contact-shadow.png")
    body, pack = punch_backpack(torso_src)

    a_right = split_leg(far, JOINTS_A["screen_right"]["knee"][1], JOINTS_A["screen_right"]["ankle"][1])
    a_left = split_leg(cross, JOINTS_A["screen_left"]["knee"][1], JOINTS_A["screen_left"]["ankle"][1])
    parts_a = {
        "right-thigh": a_right["thigh"],
        "right-shin": a_right["shin"],
        "right-foot": a_right["foot"],
        "left-thigh": a_left["thigh"],
        "left-shin": a_left["shin"],
        "left-foot": a_left["foot"],
    }

    far_m = mirror_x(far, HIP_MID)
    cross_m = mirror_x(cross, HIP_MID)
    b_left = split_leg(far_m, JOINTS_A["screen_right"]["knee"][1], JOINTS_A["screen_right"]["ankle"][1])
    b_right = split_leg(cross_m, JOINTS_A["screen_left"]["knee"][1], JOINTS_A["screen_left"]["ankle"][1])
    parts_b = {
        "right-thigh": b_right["thigh"],
        "right-shin": b_right["shin"],
        "right-foot": b_right["foot"],
        "left-thigh": b_left["thigh"],
        "left-shin": b_left["shin"],
        "left-foot": b_left["foot"],
    }

    joints_b = {
        "screen_right": {
            "hip": (2 * HIP_MID - 548, 612),
            "knee": (2 * HIP_MID - 538, 818),
            "ankle": (2 * HIP_MID - 492, 908),
            "sole": (2 * HIP_MID - 500, 1005),
        },
        "screen_left": {
            "hip": (2 * HIP_MID - 652, 608),
            "knee": (2 * HIP_MID - 662, 822),
            "ankle": (2 * HIP_MID - 688, 908),
            "sole": (2 * HIP_MID - 720, 980),
        },
    }

    under_a = underlap(JOINTS_A)
    under_b = underlap(joints_b)
    for bank, parts, under in (("a", parts_a, under_a), ("b", parts_b, under_b)):
        save(under, OUT / f"shot12-{bank}-underlap.png")
        for name, im in parts.items():
            save(im, OUT / f"shot12-{bank}-{name}.png")
    save(body, OUT / "shot12-torso-body.png")
    save(pack, OUT / "shot12-backpack.png")
    save(shadow, OUT / "shot12-shadow.png")
    save(torso_src, OUT / "shot12-torso-approved.png")

    rest_a = composite_pose(bg, shadow, under_a, parts_a, body, pack)
    rest_b = composite_pose(bg, shadow, under_b, parts_b, body, pack)
    save(rest_a, QA / "pose_contact_a.png")
    save(rest_b, QA / "pose_contact_b.png")
    rest_a.crop((360, 540, 860, 1040)).save(QA / "pose_contact_a_legs.png")
    rest_b.crop((360, 540, 860, 1040)).save(QA / "pose_contact_b_legs.png")
    (OUT / "shot12_walk_banks.json").write_text(
        json.dumps({"joints_a": JOINTS_A, "joints_b": joints_b, "hip_mid": HIP_MID}, indent=2),
        encoding="utf-8",
    )
    print("rewrote clean ankle cuts")


if __name__ == "__main__":
    main()
