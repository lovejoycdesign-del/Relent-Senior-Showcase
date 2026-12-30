"""Preview Shot 08 shelf contact, settle, hand release, and arm withdrawal."""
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


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def rot(im: Image.Image, deg: float, center) -> Image.Image:
    if abs(deg) < 0.01:
        return im
    return im.rotate(-deg, resample=Image.Resampling.BICUBIC, center=center)


def shift(im: Image.Image, dx: float, dy: float) -> Image.Image:
    if abs(dx) < 0.01 and abs(dy) < 0.01:
        return im
    return im.transform(
        (W, H),
        Image.Transform.AFFINE,
        (1, 0, -dx, 0, 1, -dy),
        resample=Image.Resampling.BICUBIC,
    )


def compose(shoulder, elbow, torso_dx, torso_dy, carton_pos, carton_rot, hand_on_carton: bool) -> Image.Image:
    canvas = load(BG)
    canvas.alpha_composite(load(ART / "shot08-contact-shadow.png"))
    canvas.alpha_composite(load(ART / "shot08-legs.png"))
    canvas.alpha_composite(shift(load(ART / "shot08-torso.png"), torso_dx, torso_dy))
    upper = rot(load(ART / "shot08-upper-arm.png"), shoulder, SHOULDER)
    fore = rot(load(ART / "shot08-forearm-hand.png"), elbow, ELBOW)
    fore = rot(fore, shoulder, SHOULDER)
    carton = load(ART / "shot08-carton.png")
    # Carton plate is full-frame. AE rest pin is (1265.5, 128.5).
    carton = rot(carton, carton_rot, (1265.5, 128.5))
    carton = shift(carton, carton_pos[0] - 1265.5, carton_pos[1] - 128.5)
    if hand_on_carton:
        canvas.alpha_composite(upper)
        canvas.alpha_composite(carton)
        canvas.alpha_composite(fore)
    else:
        canvas.alpha_composite(upper)
        canvas.alpha_composite(fore)
        canvas.alpha_composite(carton)
    return canvas


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    poses = {
        "t000": (12, 10, -6, 8, (1299.38, 235.94), 22, True),
        "t180": (0, 0, 8, -2, (1273.50, 126.50), 0, True),
        "t230": (1, 2, 8, 1, (1280.32, 151.70), 3, True),
        "t270": (8, 14, 6, 2, (1280.32, 151.70), 3, False),
        "t320": (16, 22, 4, 3, (1280.32, 151.70), 3, False),
        "t390": (14, 18, 4, 3, (1280.32, 151.70), 3, False),
    }
    crops = []
    for name, args in poses.items():
        im = compose(*args)
        im.convert("RGB").save(QA / f"place_{name}.png")
        crop = im.crop((780, 40, 1480, 620)).convert("RGB")
        crop.save(QA / f"place_{name}_arm.png")
        crops.append(crop.resize((350, 290)))
    sheet = Image.new("RGB", (350 * 3, 290 * 2))
    for i, crop in enumerate(crops):
        sheet.paste(crop, ((i % 3) * 350, (i // 3) * 290))
    sheet.save(QA / "place_sheet.jpg", quality=90)
    print("wrote", QA / "place_sheet.jpg")


if __name__ == "__main__":
    main()
