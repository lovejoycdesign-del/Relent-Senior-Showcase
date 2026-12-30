"""Save Shot 09 layer previews for joint placement."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets\shot09_articulated"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot09"
NAMES = [
    "shot09-leg-screen-left.png",
    "shot09-leg-screen-right.png",
    "shot09-torso.png",
    "shot09-carton.png",
    "shot09-gripping-arm.png",
]


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        im = Image.open(ART / name).convert("RGBA")
        bg = Image.new("RGBA", im.size, (20, 20, 20, 255))
        bg.alpha_composite(im)
        crop = bg.crop((340, 40, 1520, 1060)).convert("RGB")
        crop.save(QA / name.replace(".png", ".jpg"), quality=88)
    # Rest with joint guides.
    rest = Image.open(QA / "rest.png").convert("RGB")
    draw = ImageDraw.Draw(rest)
    guides = [
        (700, 640, "Lhip"),
        (560, 840, "Lknee"),
        (470, 980, "Lank"),
        (900, 660, "Rhip"),
        (1040, 880, "Rknee"),
        (1100, 990, "Rank"),
        (980, 420, "shoulder"),
        (1100, 820, "hand"),
    ]
    for x, y, label in guides:
        draw.ellipse((x - 6, y - 6, x + 6, y + 6), outline=(180, 40, 40), width=3)
        draw.text((x + 8, y - 10), label, fill=(180, 40, 40))
    rest.crop((340, 40, 1520, 1060)).save(QA / "rest_guides.jpg", quality=88)


if __name__ == "__main__":
    main()
