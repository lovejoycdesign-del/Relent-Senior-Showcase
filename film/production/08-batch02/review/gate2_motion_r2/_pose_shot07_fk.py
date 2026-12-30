"""Preview Shot 07 passing poses before After Effects."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets\shot07_articulated"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot07-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot07"
W, H = 1920, 1080


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def rotate_cw(im: Image.Image, deg: float, center) -> Image.Image:
    if abs(deg) < 0.01:
        return im
    return im.rotate(-deg, resample=Image.Resampling.BICUBIC, center=center)


def translate(im: Image.Image, dx: float, dy: float) -> Image.Image:
    if abs(dx) < 0.01 and abs(dy) < 0.01:
        return im
    return im.transform(
        (W, H),
        Image.Transform.AFFINE,
        (1, 0, -dx, 0, 1, -dy),
        resample=Image.Resampling.BICUBIC,
    )


def chain(thigh, shin, foot, hip, knee, ankle, hip_rot, knee_rot, ankle_rot, dx, dy):
    foot_w = rotate_cw(rotate_cw(rotate_cw(foot, ankle_rot, ankle), knee_rot, knee), hip_rot, hip)
    shin_w = rotate_cw(rotate_cw(shin, knee_rot, knee), hip_rot, hip)
    thigh_w = rotate_cw(thigh, hip_rot, hip)
    return translate(thigh_w, dx, dy), translate(shin_w, dx, dy), translate(foot_w, dx, dy)


def pose(bank, joints, motion) -> Image.Image:
    canvas = load(BG)
    canvas.alpha_composite(load(ART / "shot07-shadow.png"))
    for side, key in (("right", "r"), ("left", "l")):
        j = joints["screen_" + side]
        thigh, shin, foot = chain(
            load(ART / f"shot07-{bank}-{side}-thigh.png"),
            load(ART / f"shot07-{bank}-{side}-shin.png"),
            load(ART / f"shot07-{bank}-{side}-foot.png"),
            j["hip"],
            j["knee"],
            j["ankle"],
            motion[key + "Hip"],
            motion[key + "Knee"],
            motion[key + "Ank"],
            motion[key + "Dx"],
            motion[key + "Dy"],
        )
        canvas.alpha_composite(thigh)
        canvas.alpha_composite(shin)
        canvas.alpha_composite(foot)
    canvas.alpha_composite(load(ART / "shot07-torso.png"))
    return canvas


def main() -> None:
    data = json.loads((ART / "shot07_walk_banks.json").read_text(encoding="utf-8"))
    poses = {
        "a_pass": (
            "a",
            data["joints_a"],
            {"rDx": 0, "rDy": 0, "rHip": 2, "rKnee": 4, "rAnk": -2, "lDx": 3, "lDy": -4, "lHip": -9, "lKnee": 16, "lAnk": 7},
        ),
        "b_pass": (
            "b",
            data["joints_b"],
            {"lDx": 0, "lDy": 0, "lHip": -2, "lKnee": -4, "lAnk": 2, "rDx": 3, "rDy": -4, "rHip": 9, "rKnee": -16, "rAnk": -7},
        ),
        "a_mild": (
            "a",
            data["joints_a"],
            {"rDx": 0, "rDy": 0, "rHip": 1, "rKnee": 3, "rAnk": -1, "lDx": 2, "lDy": -3, "lHip": -6, "lKnee": 11, "lAnk": 5},
        ),
    }
    crops = []
    for name, (bank, joints, motion) in poses.items():
        im = pose(bank, joints, motion)
        im.save(QA / f"fk_{name}.png")
        crop = im.crop((700, 760, 860, 1020)).resize((480, 780), Image.Resampling.NEAREST).convert("RGB")
        crop.save(QA / f"fk_{name}_zoom.png")
        crops.append(crop)
    sheet = Image.new("RGB", (crops[0].width * len(crops), crops[0].height))
    for i, crop in enumerate(crops):
        sheet.paste(crop, (i * crop.width, 0))
    sheet.save(QA / "fk_pass_sheet.jpg", quality=90)
    print("wrote", QA / "fk_pass_sheet.jpg")


if __name__ == "__main__":
    main()
