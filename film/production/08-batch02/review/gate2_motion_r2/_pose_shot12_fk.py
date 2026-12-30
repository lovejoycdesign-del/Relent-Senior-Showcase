"""Preview Shot 12 FK poses with the recut ankle joints before After Effects."""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets\shot12_articulated"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot12-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot12"
W, H = 1920, 1080


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def rotate_cw(im: Image.Image, deg: float, center: tuple[float, float]) -> Image.Image:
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
    foot_w = rotate_cw(foot, ankle_rot, ankle)
    foot_w = rotate_cw(foot_w, knee_rot, knee)
    foot_w = rotate_cw(foot_w, hip_rot, hip)
    foot_w = translate(foot_w, dx, dy)

    shin_w = rotate_cw(shin, knee_rot, knee)
    shin_w = rotate_cw(shin_w, hip_rot, hip)
    shin_w = translate(shin_w, dx, dy)

    thigh_w = rotate_cw(thigh, hip_rot, hip)
    thigh_w = translate(thigh_w, dx, dy)
    return thigh_w, shin_w, foot_w


def pose(bank: str, joints: dict, motion: dict) -> Image.Image:
    bg = load(BG).convert("RGBA")
    shadow = load(ART / "shot12-shadow.png")
    torso = load(ART / "shot12-torso-body.png")
    pack = load(ART / "shot12-backpack.png")
    canvas = bg.copy()
    canvas.alpha_composite(shadow)
    for side, key in (("right", "r"), ("left", "l")):
        j = joints["screen_" + side]
        thigh, shin, foot = chain(
            load(ART / f"shot12-{bank}-{side}-thigh.png"),
            load(ART / f"shot12-{bank}-{side}-shin.png"),
            load(ART / f"shot12-{bank}-{side}-foot.png"),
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
    canvas.alpha_composite(torso)
    canvas.alpha_composite(pack)
    return canvas


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    data = json.loads((ART / "shot12_walk_banks.json").read_text(encoding="utf-8"))
    # AE clockwise signs used by the current walk, at peak passing.
    poses = {
        "a_pass": (
            "a",
            data["joints_a"],
            {
                "rDx": 0, "rDy": 0, "rHip": 3, "rKnee": 6, "rAnk": -3,
                "lDx": 4, "lDy": -6, "lHip": -10, "lKnee": 16, "lAnk": 10,
            },
        ),
        "a_pass_strong": (
            "a",
            data["joints_a"],
            {
                "rDx": 0, "rDy": 1, "rHip": 4, "rKnee": 8, "rAnk": -4,
                "lDx": 10, "lDy": -14, "lHip": -16, "lKnee": 28, "lAnk": 14,
            },
        ),
        "b_pass": (
            "b",
            data["joints_b"],
            {
                "lDx": 0, "lDy": 0, "lHip": -5, "lKnee": -8, "lAnk": 2,
                "rDx": 4, "rDy": -7, "rHip": 10, "rKnee": -18, "rAnk": -10,
            },
        ),
        "b_pass_strong": (
            "b",
            data["joints_b"],
            {
                "lDx": 0, "lDy": 1, "lHip": -4, "lKnee": -8, "lAnk": 3,
                "rDx": 8, "rDy": -14, "rHip": 16, "rKnee": -28, "rAnk": -14,
            },
        ),
    }
    crops = []
    for name, (bank, joints, motion) in poses.items():
        im = pose(bank, joints, motion)
        im.save(QA / f"fk_{name}.png")
        crop = im.crop((380, 540, 860, 1040)).convert("RGB")
        crop.save(QA / f"fk_{name}_legs.png")
        crops.append(crop)
    sheet = Image.new("RGB", (crops[0].width * 2, crops[0].height * 2))
    for i, crop in enumerate(crops):
        sheet.paste(crop, ((i % 2) * crop.width, (i // 2) * crop.height))
    sheet.save(QA / "fk_recut_sheet.jpg", quality=90)
    print("wrote", QA / "fk_recut_sheet.jpg")


if __name__ == "__main__":
    main()
