"""Print horizontal runs of pixels that differ from the approved background."""
from pathlib import Path
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
shot = sys.argv[1]
y0 = int(sys.argv[2])
y1 = int(sys.argv[3])
x0 = int(sys.argv[4])
x1 = int(sys.argv[5])
step = int(sys.argv[6]) if len(sys.argv) > 6 else 8

plate = np.asarray(Image.open(ROOT / "assets" / f"shot{shot}-plate.png").convert("RGB"))
bg = np.asarray(Image.open(ROOT / "assets" / "layered_approved" / f"shot{shot}-bg.png").convert("RGB"))
diff = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2) > 18

for y in range(y0, y1, step):
    row = diff[y, x0:x1]
    runs = []
    in_run = False
    start = 0
    for i, v in enumerate(row):
        if v and not in_run:
            in_run = True
            start = i
        elif not v and in_run:
            in_run = False
            runs.append((x0 + start, x0 + i - 1))
    if in_run:
        runs.append((x0 + start, x1 - 1))
    # Keep runs that are not tiny noise.
    runs = [r for r in runs if r[1] - r[0] >= 1]
    text = " ".join(f"{a}-{b}" if a != b else str(a) for a, b in runs)
    print(f"y{y}: {text}")
