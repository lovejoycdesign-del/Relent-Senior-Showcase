"""Measure Shot 07 approved walk layers without writing locked sources."""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\assets\layered_repaired_chatgpt\RELENT_Batch02_Repaired_Review\02_articulation_candidates\shot07"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_measure"
OUT.mkdir(parents=True, exist_ok=True)

lines = []
for name in (
    "shot07-torso.png",
    "shot07-leg-far.png",
    "shot07-leg-crossing.png",
    "shot07-contact-shadow.png",
):
    im = Image.open(SRC / name).convert("RGBA")
    arr = np.array(im)
    ys, xs = np.where(arr[:, :, 3] > 12)
    lines.append(
        f"{name} size={im.size} bbox=({xs.min()},{ys.min()},{xs.max()},{ys.max()}) "
        f"cx={int(xs.mean())} cy={int(ys.mean())}"
    )
    # column profile to suggest hip/knee/ankle bands
    if "leg" in name:
        for y in range(int(ys.min()), int(ys.max()) + 1, 4):
            row = np.where(arr[y, :, 3] > 12)[0]
            if len(row):
                lines.append(f"  y={y} x={row.min()}-{row.max()} w={row.max()-row.min()+1}")

(OUT / "shot07_measure.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines[:8]))
print("wrote", OUT / "shot07_measure.txt")
