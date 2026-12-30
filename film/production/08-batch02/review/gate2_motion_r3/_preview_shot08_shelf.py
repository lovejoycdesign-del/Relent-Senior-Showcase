"""Find Shot 08 arm and carton values that seat the carton on the shelf."""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\assets\shot08_articulated"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot08-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\_qa_shot08"
W, H = 1920, 1080
SHOULDER = (1002, 292)
ELBOW = (1052, 250)
PIN = (1265.5, 128.5)


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def rot(im: Image.Image, deg: float, center) -> Image.Image:
    if abs(deg) < 0.01:
        return im
    return im.rotate(-deg, resample=Image.Resampling.BICUBIC, center=center)


def shift(im: Image.Image, dx: float, dy: float) -> Image.Image:
    if abs(dx) < 0.01 and abs(dy) < 0.01:
        return im
    return im.transform((W, H), Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def compose(shoulder, elbow, carton_dy, carton_rot, hand_over: bool) -> Image.Image:
    canvas = load(BG)
    canvas.alpha_composite(load(ART / "shot08-contact-shadow.png"))
    canvas.alpha_composite(load(ART / "shot08-legs.png"))
    canvas.alpha_composite(shift(load(ART / "shot08-torso.png"), 8, 1))
    upper = rot(load(ART / "shot08-upper-arm.png"), shoulder, SHOULDER)
    fore = rot(rot(load(ART / "shot08-forearm-hand.png"), elbow, ELBOW), shoulder, SHOULDER)
    carton = rot(load(ART / "shot08-carton.png"), carton_rot, PIN)
    carton = shift(carton, 8, carton_dy)
    canvas.alpha_composite(upper)
    if hand_over:
        canvas.alpha_composite(carton)
        canvas.alpha_composite(fore)
    else:
        canvas.alpha_composite(fore)
        canvas.alpha_composite(carton)
    return canvas


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    trials = [
        ("a", 14, 12, 42, 2, True),
        ("b", 18, 16, 48, 3, True),
        ("c", 22, 18, 52, 3, True),
        ("d", 26, 20, 56, 4, True),
        ("e", 28, 24, 56, 4, False),
        ("f", 20, 18, 50, 3, True),
    ]
    crops = []
    for name, sh, el, dy, rot_c, hand in trials:
        im = compose(sh, el, dy, rot_c, hand)
        crop = im.crop((780, 40, 1480, 520)).convert("RGB")
        crop.save(QA / f"shelf_{name}.png")
        crops.append(crop.resize((350, 240)))
        print(name, sh, el, dy)
    sheet = Image.new("RGB", (350 * 3, 240 * 2))
    for i, crop in enumerate(crops):
        sheet.paste(crop, ((i % 3) * 350, (i // 3) * 240))
    sheet.save(QA / "shelf_sheet.jpg", quality=90)
    print("wrote", QA / "shelf_sheet.jpg")


if __name__ == "__main__":
    main()
