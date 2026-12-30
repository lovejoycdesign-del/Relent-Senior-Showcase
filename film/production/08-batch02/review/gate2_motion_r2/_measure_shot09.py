"""Copy Shot 09 working layers and measure alpha bounds and row widths."""
from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / r"film\production\08-batch02"
G1 = BATCH / r"review\gate1_articulation\corrected_layers\shot09"
ZIP = BATCH / r"assets\layered_repaired_chatgpt\RELENT_Batch02_Repaired_Review\02_articulation_candidates\shot09"
ART = BATCH / r"review\gate2_motion_r2\assets\shot09_articulated"
QA = BATCH / r"review\gate2_motion_r2\_qa_shot09"
BG = BATCH / r"assets\layered_approved\shot09-bg.png"
OUT = BATCH / r"review\gate2_motion_r2\_measure\shot09_joints.txt"

SOURCES = {
    "shot09-contact-shadow.png": ZIP / "shot09-contact-shadow.png",
    "shot09-leg-screen-left.png": G1 / "shot09-leg-screen-left.png",
    "shot09-leg-screen-right.png": ZIP / "shot09-leg-screen-right.png",
    "shot09-torso.png": G1 / "shot09-torso.png",
    "shot09-carton.png": G1 / "shot09-carton.png",
    "shot09-gripping-arm.png": ZIP / "shot09-gripping-arm.png",
}


def bbox(alpha: np.ndarray):
    ys, xs = np.where(alpha > 12)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def row_span(alpha: np.ndarray, y: int):
    xs = np.where(alpha[y] > 12)[0]
    if len(xs) == 0:
        return None
    return int(xs.min()), int(xs.max()), int((xs.min() + xs.max()) / 2), int(xs.max() - xs.min())


def main() -> None:
    ART.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    lines = []
    canvas = Image.open(BG).convert("RGBA")
    order = [
        "shot09-contact-shadow.png",
        "shot09-leg-screen-left.png",
        "shot09-leg-screen-right.png",
        "shot09-torso.png",
        "shot09-carton.png",
        "shot09-gripping-arm.png",
    ]
    for name in order:
        src = SOURCES[name]
        dest = ART / name
        shutil.copy2(src, dest)
        im = Image.open(dest).convert("RGBA")
        alpha = np.array(im)[:, :, 3]
        box = bbox(alpha)
        lines.append(f"{name} size {im.size} bbox {box}")
        if box and "leg" in name:
            y0, y1 = box[1], box[3]
            for y in range(y0, y1 + 1, 8):
                span = row_span(alpha, y)
                lines.append(f"  y{y} {span}")
        canvas.alpha_composite(im)
    rest = QA / "rest.png"
    canvas.convert("RGB").save(rest)
    canvas.crop((500, 200, 1400, 1080)).convert("RGB").save(QA / "rest_crop.jpg", quality=90)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(OUT)
    print("\n".join(lines[:20]))


if __name__ == "__main__":
    main()
