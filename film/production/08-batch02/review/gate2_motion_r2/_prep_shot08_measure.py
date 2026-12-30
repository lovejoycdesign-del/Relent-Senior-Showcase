"""Measure Shot 08 R2 layers and write rest composites for placement planning."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\review\gate1_articulation_r2\corrected_layers\shot08"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot08-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot08"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_measure"
QA.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)


def load(name: str) -> Image.Image:
    return Image.open(SRC / name).convert("RGBA")


def bbox(im: Image.Image):
    arr = np.array(im)
    ys, xs = np.where(arr[:, :, 3] > 20)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def main() -> None:
    names = [
        "shot08-contact-shadow.png",
        "shot08-body.png",
        "shot08-raised-arm.png",
        "shot08-upper-arm.png",
        "shot08-forearm-hand.png",
        "shot08-carton.png",
    ]
    lines = []
    layers = {}
    for name in names:
        im = load(name)
        layers[name] = im
        lines.append(f"{name} {bbox(im)}")

    bg = Image.open(BG).convert("RGBA")
    official = bg.copy()
    official.alpha_composite(layers["shot08-contact-shadow.png"])
    official.alpha_composite(layers["shot08-body.png"])
    official.alpha_composite(layers["shot08-carton.png"])
    official.alpha_composite(layers["shot08-raised-arm.png"])
    official.convert("RGB").save(QA / "rest_official.png")
    official.crop((620, 80, 1400, 1080)).convert("RGB").save(QA / "rest_official_crop.png")

    elbow = bg.copy()
    elbow.alpha_composite(layers["shot08-contact-shadow.png"])
    elbow.alpha_composite(layers["shot08-body.png"])
    elbow.alpha_composite(layers["shot08-carton.png"])
    elbow.alpha_composite(layers["shot08-upper-arm.png"])
    elbow.alpha_composite(layers["shot08-forearm-hand.png"])
    elbow.convert("RGB").save(QA / "rest_elbow.png")
    elbow.crop((620, 80, 1400, 1080)).convert("RGB").save(QA / "rest_elbow_crop.png")

    # Difference between official raised-arm stack and split-arm stack.
    a = np.array(official.convert("RGB")).astype(np.int16)
    b = np.array(elbow.convert("RGB")).astype(np.int16)
    diff = np.abs(a - b).sum(axis=2)
    lines.append(f"official_vs_elbow_diff_px {(diff > 12).sum()}")

    (OUT / "shot08_measure.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
