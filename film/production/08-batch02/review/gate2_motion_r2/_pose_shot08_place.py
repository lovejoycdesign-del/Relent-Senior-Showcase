"""Preview Shot 08 shoulder, elbow, and place poses on working copies."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\review\gate1_articulation_r2\corrected_layers\shot08"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot08-bg.png"
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets\shot08_articulated"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot08"
W, H = 1920, 1080
SHOULDER = (1002, 292)
ELBOW = (1052, 250)


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def save_work() -> None:
    ART.mkdir(parents=True, exist_ok=True)
    body = load(SRC / "shot08-body.png")
    arr = np.array(body)
    legs = arr.copy()
    torso = arr.copy()
    # Feet and stance stay on the leg plate. Torso overlaps the jacket hem.
    legs[:680, :, 3] = 0
    torso[740:, :, 3] = 0
    Image.fromarray(legs).save(ART / "shot08-legs.png")
    Image.fromarray(torso).save(ART / "shot08-torso.png")
    for name in (
        "shot08-contact-shadow.png",
        "shot08-upper-arm.png",
        "shot08-forearm-hand.png",
        "shot08-carton.png",
        "shot08-raised-arm.png",
        "shot08-body.png",
    ):
        load(SRC / name).save(ART / name)


def rot(im: Image.Image, deg: float, center) -> Image.Image:
    # Positive deg is clockwise, matching After Effects.
    if abs(deg) < 0.01:
        return im
    return im.rotate(-deg, resample=Image.Resampling.BICUBIC, center=center)


def shift(im: Image.Image, dx: float, dy: float) -> Image.Image:
    if abs(dx) < 0.01 and abs(dy) < 0.01:
        return im
    return im.transform((W, H), Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def compose(shoulder_deg, elbow_deg, torso_dx, torso_dy, carton_dx, carton_dy, follow_hand: bool) -> Image.Image:
    canvas = load(BG)
    canvas.alpha_composite(load(ART / "shot08-contact-shadow.png"))
    canvas.alpha_composite(load(ART / "shot08-legs.png"))
    canvas.alpha_composite(shift(load(ART / "shot08-torso.png"), torso_dx, torso_dy))
    upper = rot(load(ART / "shot08-upper-arm.png"), shoulder_deg, SHOULDER)
    fore = rot(load(ART / "shot08-forearm-hand.png"), elbow_deg, ELBOW)
    fore = rot(fore, shoulder_deg, SHOULDER)
    carton = load(ART / "shot08-carton.png")
    if follow_hand:
        carton = rot(carton, elbow_deg, ELBOW)
        carton = rot(carton, shoulder_deg, SHOULDER)
    carton = shift(carton, carton_dx, carton_dy)
    # Carton sits behind the gripping hand.
    canvas.alpha_composite(carton)
    canvas.alpha_composite(upper)
    canvas.alpha_composite(fore)
    return canvas


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    save_work()
    poses = {
        "rest": (0, 0, 0, 0, 0, 0, True),
        "sh_p8": (8, 0, 0, 0, 0, 0, True),
        "sh_m8": (-8, 0, 0, 0, 0, 0, True),
        "el_p10": (0, 10, 0, 0, 0, 0, True),
        "el_m10": (0, -10, 0, 0, 0, 0, True),
        "lower": (10, 8, -4, 6, 0, 0, True),
        "place": (-6, -4, 8, -4, 10, 18, False),
    }
    crops = []
    for name, args in poses.items():
        im = compose(*args)
        im.convert("RGB").save(QA / f"pose_{name}.png")
        crop = im.crop((780, 40, 1420, 620)).convert("RGB")
        crop.save(QA / f"pose_{name}_arm.png")
        crops.append(crop.resize((320, 290)))
    sheet = Image.new("RGB", (320 * 4, 290 * 2))
    for i, crop in enumerate(crops):
        sheet.paste(crop, ((i % 4) * 320, (i // 4) * 290))
    sheet.save(QA / "pose_sheet.jpg", quality=90)
    print("wrote", QA / "pose_sheet.jpg")


if __name__ == "__main__":
    main()
