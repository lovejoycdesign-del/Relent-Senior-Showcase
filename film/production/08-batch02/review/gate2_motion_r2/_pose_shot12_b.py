"""Preview Shot 12 bank-B FK poses and bake corrective passing drawings."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets\shot12_articulated"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot12-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot12"
W, H = 1920, 1080

# JSX pins used by the live rig. Ankles match the raised cuts.
JOINTS = {
    "rHip": (652, 612),
    "rKnee": (660, 808),
    "rAnkle": (702, 874),
    "lHip": (548, 608),
    "lKnee": (522, 828),
    "lAnkle": (490, 862),
}


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def rotate_about(im: Image.Image, angle: float, pivot: tuple[float, float]) -> Image.Image:
    # PIL positive is counter-clockwise. Preview uses visual angles, not AE signs.
    return im.rotate(angle, resample=Image.BICUBIC, center=pivot)


def rot_point(pt: tuple[float, float], angle: float, pivot: tuple[float, float]) -> tuple[float, float]:
    rad = np.deg2rad(angle)
    # PIL rotate is CCW, same as this matrix.
    c, s = np.cos(rad), np.sin(rad)
    x, y = pt[0] - pivot[0], pt[1] - pivot[1]
    return (pivot[0] + c * x - s * y, pivot[1] + s * x + c * y)


def fk_leg(
    thigh: Image.Image,
    shin: Image.Image,
    foot: Image.Image,
    hip: tuple[float, float],
    knee: tuple[float, float],
    ankle: tuple[float, float],
    hip_a: float,
    knee_a: float,
    ankle_a: float,
) -> tuple[Image.Image, Image.Image, Image.Image]:
    thigh_r = rotate_about(thigh, hip_a, hip)
    knee2 = rot_point(knee, hip_a, hip)
    shin_r = rotate_about(shin, hip_a, hip)
    shin_r = rotate_about(shin_r, knee_a, knee2)
    ankle2 = rot_point(rot_point(ankle, hip_a, hip), knee_a, knee2)
    foot_r = rotate_about(foot, hip_a, hip)
    foot_r = rotate_about(foot_r, knee_a, knee2)
    foot_r = rotate_about(foot_r, ankle_a, ankle2)
    return thigh_r, shin_r, foot_r


def composite(bg, shadow, under, legs, torso, pack) -> Image.Image:
    canvas = bg.copy()
    canvas.alpha_composite(shadow)
    canvas.alpha_composite(under)
    for im in legs:
        canvas.alpha_composite(im)
    canvas.alpha_composite(torso)
    canvas.alpha_composite(pack)
    return canvas


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    bg = load(BG)
    shadow = load(ART / "shot12-shadow.png")
    under = load(ART / "shot12-b-underlap.png")
    torso = load(ART / "shot12-torso-body.png")
    pack = load(ART / "shot12-backpack.png")
    parts = {
        name: load(ART / f"shot12-b-{name}.png")
        for name in (
            "right-thigh",
            "right-shin",
            "right-foot",
            "left-thigh",
            "left-shin",
            "left-foot",
        )
    }

    # Candidates: plant left, swing right. Angles are PIL CCW.
    candidates = {
        "pass_r_fwd": {
            "l": (6, 8, -4),
            "r": (-22, 28, 16),
        },
        "pass_r_back": {
            "l": (4, 10, -2),
            "r": (18, 26, -14),
        },
        "pass_r_lift": {
            "l": (8, 6, 0),
            "r": (-10, 34, 20),
        },
        "pass_mild": {
            "l": (3, 6, 0),
            "r": (-12, 18, 10),
        },
        "down_r": {
            "l": (4, 12, -6),
            "r": (-6, 8, 4),
        },
        "up_r": {
            "l": (-4, 4, 8),
            "r": (-16, 14, -8),
        },
    }

    sheet_imgs = []
    for name, pose in candidates.items():
        l_th, l_sh, l_ft = fk_leg(
            parts["left-thigh"],
            parts["left-shin"],
            parts["left-foot"],
            JOINTS["lHip"],
            JOINTS["lKnee"],
            JOINTS["lAnkle"],
            *pose["l"],
        )
        r_th, r_sh, r_ft = fk_leg(
            parts["right-thigh"],
            parts["right-shin"],
            parts["right-foot"],
            JOINTS["rHip"],
            JOINTS["rKnee"],
            JOINTS["rAnkle"],
            *pose["r"],
        )
        frame = composite(
            bg,
            shadow,
            under,
            [r_th, r_sh, r_ft, l_th, l_sh, l_ft],
            torso,
            pack,
        )
        frame.save(QA / f"b_{name}.png")
        crop = frame.crop((360, 540, 900, 1060))
        crop.save(QA / f"b_{name}_legs.png")
        sheet_imgs.append(crop)
        print("wrote", name)

    w, h = sheet_imgs[0].size
    sheet = Image.new("RGB", (w * 3, h * 2), (0, 0, 0))
    for i, crop in enumerate(sheet_imgs):
        sheet.paste(crop.convert("RGB"), ((i % 3) * w, (i // 3) * h))
    sheet.save(QA / "b_pose_candidates.jpg", quality=90)
    print("sheet", QA / "b_pose_candidates.jpg")


if __name__ == "__main__":
    main()
