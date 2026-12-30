"""Measure Shot 07 leg centers by row from the approved articulation candidates."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\assets\layered_repaired_chatgpt\RELENT_Batch02_Repaired_Review\02_articulation_candidates\shot07"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_measure"
OUT.mkdir(parents=True, exist_ok=True)


def rows(path: Path, name: str) -> list[str]:
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    alpha = arr[:, :, 3] > 20
    lines = [f"== {name} =="]
    ys, xs = np.where(alpha)
    lines.append(f"bbox {xs.min()} {ys.min()} {xs.max()} {ys.max()}")
    for y in range(int(ys.min()), int(ys.max()) + 1, 2):
        cols = np.where(alpha[y])[0]
        if cols.size == 0:
            continue
        lines.append(f"y{y:4d} x {cols.min():4d}-{cols.max():4d} mid {(cols.min()+cols.max())/2:6.1f} w {cols.max()-cols.min()+1:3d}")
    return lines


def main() -> None:
    lines = []
    for name in ("shot07-leg-far.png", "shot07-leg-crossing.png", "shot07-torso.png"):
        lines.extend(rows(SRC / name, name))
        lines.append("")
    (OUT / "shot07_joints.txt").write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT / "shot07_joints.txt")


if __name__ == "__main__":
    main()
