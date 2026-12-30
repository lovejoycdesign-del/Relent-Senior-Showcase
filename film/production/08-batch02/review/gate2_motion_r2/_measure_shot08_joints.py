"""Locate Shot 08 shelf, carton, shoulder, elbow, and hand from alpha."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\review\gate1_articulation_r2\corrected_layers\shot08"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot08-bg.png"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_measure"


def alpha(path: Path):
    return np.array(Image.open(path).convert("RGBA"))[:, :, 3] > 20


def rows(mask, y0, y1, step=4):
    lines = []
    for y in range(y0, y1, step):
        cols = np.where(mask[y])[0]
        if cols.size:
            lines.append(f"  y{y} x{cols.min()}-{cols.max()} mid{(cols.min()+cols.max())/2:.1f} w{cols.max()-cols.min()+1}")
    return lines


def main() -> None:
    lines = []
    body = alpha(SRC / "shot08-body.png")
    upper = alpha(SRC / "shot08-upper-arm.png")
    fore = alpha(SRC / "shot08-forearm-hand.png")
    carton = alpha(SRC / "shot08-carton.png")
    bg = np.array(Image.open(BG).convert("RGB"))

    lines.append("BODY rows")
    lines.extend(rows(body, 180, 1040, 20))
    lines.append("UPPER rows")
    lines.extend(rows(upper, 230, 560, 8))
    lines.append("FOREARM rows")
    lines.extend(rows(fore, 100, 390, 8))
    ys, xs = np.where(carton)
    lines.append(f"CARTON bbox {xs.min()} {ys.min()} {xs.max()} {ys.max()}")

    # Shelf search: cream horizontal on the right aisle, around carton height.
    cream = (bg[:, :, 0] > 180) & (bg[:, :, 1] > 160) & (bg[:, :, 2] > 120)
    lines.append("BG cream rows x1100-1450")
    for y in range(180, 320, 2):
        cols = np.where(cream[y, 1100:1450])[0]
        if cols.size > 20:
            lines.append(f"  y{y} cream {1100+cols.min()}-{1100+cols.max()} n{cols.size}")

    (OUT / "shot08_joints.txt").write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT / "shot08_joints.txt")


if __name__ == "__main__":
    main()
