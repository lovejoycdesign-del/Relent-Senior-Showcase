"""Mark candidate Shot 09 joints on the rest frame."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot09"

# Full-canvas candidates, refined after the first visual pass.
JOINTS = [
    (724, 648, "Lhip"),
    (548, 846, "Lknee"),
    (468, 986, "Lank"),
    (468, 1024, "Lsole"),
    (868, 652, "Rhip"),
    (1048, 900, "Rknee"),
    (1108, 978, "Rank"),
    (1110, 1024, "Rsole"),
    (1008, 430, "shoulder"),
    (1128, 848, "hand"),
    (1180, 760, "carton"),
]


def main() -> None:
    rest = Image.open(QA / "rest.png").convert("RGB")
    draw = ImageDraw.Draw(rest)
    for x, y, label in JOINTS:
        draw.ellipse((x - 7, y - 7, x + 7, y + 7), outline=(220, 40, 40), width=3)
        draw.text((x + 10, y - 12), f"{label} {x},{y}", fill=(220, 220, 80))
    rest.save(QA / "joints_marked.png")
    rest.crop((340, 560, 1280, 1060)).save(QA / "joints_legs.jpg", quality=90)
    rest.crop((700, 240, 1400, 980)).save(QA / "joints_upper.jpg", quality=90)


if __name__ == "__main__":
    main()
