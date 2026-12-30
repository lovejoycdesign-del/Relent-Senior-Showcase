"""Prepare Shot 07 distant walk banks. Reads approved layers, writes working cuts only."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\assets\layered_repaired_chatgpt\RELENT_Batch02_Repaired_Review\02_articulation_candidates\shot07"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot07-bg.png"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets\shot07_articulated"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot07"
W, H = 1920, 1080
HIP_MID = 778

# Measured from the approved candidate alpha. Far leg plants screen-right.
# Crossing leg lifts screen-left. Knees are the narrowest rows; ankles sit at the shoe cuffs.
JOINTS_A = {
    "screen_right": {"hip": (780, 916), "knee": (779, 955), "ankle": (787, 976), "sole": (788, 993)},
    "screen_left": {"hip": (777, 916), "knee": (780, 947), "ankle": (767, 976), "sole": (766, 996)},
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
    # Generous overlap keeps the tiny distant limbs connected through the swing.
    thigh = apply_mask(im, y_keep(900, knee_y + 12))
    shin = apply_mask(im, y_keep(knee_y - 12, ankle_y + 8))
    foot = apply_mask(im, y_keep(ankle_y - 10, H))
    return {"thigh": thigh, "shin": shin, "foot": foot}


def mirror_x(im: Image.Image, cx: int) -> Image.Image:
    arr = np.array(im)
    out = np.zeros_like(arr)
    for x in range(W):
        mx = 2 * cx - x
        if 0 <= mx < W:
            out[:, x] = arr[:, mx]
    return Image.fromarray(out)


def composite(bg, shadow, parts, torso) -> Image.Image:
    canvas = bg.copy()
    canvas.alpha_composite(shadow)
    for name in ("right-thigh", "right-shin", "right-foot", "left-thigh", "left-shin", "left-foot"):
        canvas.alpha_composite(parts[name])
    canvas.alpha_composite(torso)
    return canvas


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    bg = load(BG)
    torso = load(SRC / "shot07-torso.png")
    far = load(SRC / "shot07-leg-far.png")
    cross = load(SRC / "shot07-leg-crossing.png")
    shadow = load(SRC / "shot07-contact-shadow.png")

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
            "hip": (2 * HIP_MID - JOINTS_A["screen_left"]["hip"][0], JOINTS_A["screen_left"]["hip"][1]),
            "knee": (2 * HIP_MID - JOINTS_A["screen_left"]["knee"][0], JOINTS_A["screen_left"]["knee"][1]),
            "ankle": (2 * HIP_MID - JOINTS_A["screen_left"]["ankle"][0], JOINTS_A["screen_left"]["ankle"][1]),
            "sole": (2 * HIP_MID - JOINTS_A["screen_left"]["sole"][0], JOINTS_A["screen_left"]["sole"][1]),
        },
        "screen_left": {
            "hip": (2 * HIP_MID - JOINTS_A["screen_right"]["hip"][0], JOINTS_A["screen_right"]["hip"][1]),
            "knee": (2 * HIP_MID - JOINTS_A["screen_right"]["knee"][0], JOINTS_A["screen_right"]["knee"][1]),
            "ankle": (2 * HIP_MID - JOINTS_A["screen_right"]["ankle"][0], JOINTS_A["screen_right"]["ankle"][1]),
            "sole": (2 * HIP_MID - JOINTS_A["screen_right"]["sole"][0], JOINTS_A["screen_right"]["sole"][1]),
        },
    }
    for bank, parts in (("a", parts_a), ("b", parts_b)):
        for name, im in parts.items():
            save(im, OUT / f"shot07-{bank}-{name}.png")
    save(torso, OUT / "shot07-torso.png")
    save(shadow, OUT / "shot07-shadow.png")

    rest_a = composite(bg, shadow, parts_a, torso)
    rest_b = composite(bg, shadow, parts_b, torso)
    save(rest_a, QA / "pose_contact_a.png")
    save(rest_b, QA / "pose_contact_b.png")
    rest_a.crop((700, 760, 860, 1020)).resize((480, 780), Image.Resampling.NEAREST).save(QA / "pose_contact_a_zoom.png")
    rest_b.crop((700, 760, 860, 1020)).resize((480, 780), Image.Resampling.NEAREST).save(QA / "pose_contact_b_zoom.png")
    (OUT / "shot07_walk_banks.json").write_text(
        json.dumps({"joints_a": JOINTS_A, "joints_b": joints_b, "hip_mid": HIP_MID}, indent=2),
        encoding="utf-8",
    )
    print("shot07 banks written", joints_b)


if __name__ == "__main__":
    main()
