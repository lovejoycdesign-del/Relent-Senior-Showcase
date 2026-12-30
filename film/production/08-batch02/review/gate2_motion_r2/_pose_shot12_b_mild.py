"""Mild bank-B walk poses without underlap disks."""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets\shot12_articulated"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot12-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot12"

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
    return im.rotate(angle, resample=Image.BICUBIC, center=pivot)


def rot_point(pt, angle, pivot):
    import math

    rad = math.radians(angle)
    c, s = math.cos(rad), math.sin(rad)
    x, y = pt[0] - pivot[0], pt[1] - pivot[1]
    return (pivot[0] + c * x - s * y, pivot[1] + s * x + c * y)


def fk_leg(thigh, shin, foot, hip, knee, ankle, hip_a, knee_a, ankle_a):
    thigh_r = rotate_about(thigh, hip_a, hip)
    knee2 = rot_point(knee, hip_a, hip)
    shin_r = rotate_about(rotate_about(shin, hip_a, hip), knee_a, knee2)
    ankle2 = rot_point(rot_point(ankle, hip_a, hip), knee_a, knee2)
    foot_r = rotate_about(rotate_about(rotate_about(foot, hip_a, hip), knee_a, knee2), ankle_a, ankle2)
    return thigh_r, shin_r, foot_r


def main() -> None:
    bg = load(BG)
    shadow = load(ART / "shot12-shadow.png")
    torso = load(ART / "shot12-torso-body.png")
    pack = load(ART / "shot12-backpack.png")
    parts = {name: load(ART / f"shot12-b-{name}.png") for name in (
        "right-thigh", "right-shin", "right-foot", "left-thigh", "left-shin", "left-foot"
    )}
    poses = {
        "contact": {"l": (0, 0, 0), "r": (0, 0, 0)},
        "down": {"l": (3, 8, -4), "r": (-4, 6, 2)},
        "pass_a": {"l": (4, 6, 0), "r": (-8, 14, 8)},
        "pass_b": {"l": (5, 8, -2), "r": (-10, 18, 10)},
        "pass_c": {"l": (2, 4, 0), "r": (-6, 12, 6)},
        "up": {"l": (-3, 4, 6), "r": (-8, 8, -4)},
    }
    crops = []
    for name, pose in poses.items():
        l = fk_leg(parts["left-thigh"], parts["left-shin"], parts["left-foot"], JOINTS["lHip"], JOINTS["lKnee"], JOINTS["lAnkle"], *pose["l"])
        r = fk_leg(parts["right-thigh"], parts["right-shin"], parts["right-foot"], JOINTS["rHip"], JOINTS["rKnee"], JOINTS["rAnkle"], *pose["r"])
        canvas = bg.copy()
        canvas.alpha_composite(shadow)
        for im in (*r, *l):
            canvas.alpha_composite(im)
        canvas.alpha_composite(torso)
        canvas.alpha_composite(pack)
        canvas.save(QA / f"bmild_{name}.png")
        crop = canvas.crop((360, 540, 900, 1060))
        crop.save(QA / f"bmild_{name}_legs.png")
        crops.append(crop.convert("RGB"))
        print(name)
    sheet = Image.new("RGB", (crops[0].width * 3, crops[0].height * 2), (0, 0, 0))
    for i, crop in enumerate(crops):
        sheet.paste(crop, ((i % 3) * crops[0].width, (i // 3) * crops[0].height))
    sheet.save(QA / "bmild_sheet.jpg", quality=90)


if __name__ == "__main__":
    main()
