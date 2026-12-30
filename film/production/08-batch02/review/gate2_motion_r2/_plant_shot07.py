"""Compare planted-shoe position across a fixed crop during Shot 07 contact."""
from pathlib import Path

import numpy as np
from PIL import Image

QA = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate2_motion_r2\_qa_shot07")

def dark_sole(path: Path, box):
    im = Image.open(path).convert("RGB")
    crop = np.array(im.crop(box))
    # Character ink is near-black. Warehouse floor is cream.
    ink = (crop[:, :, 0] < 40) & (crop[:, :, 1] < 40) & (crop[:, :, 2] < 40)
    ys, xs = np.where(ink)
    if xs.size == 0:
        return None
    # Lowest ink band is the planted shoe.
    y_cut = ys.max() - 8
    low = ys >= y_cut
    return {
        "x": float(xs[low].mean()),
        "y": float(ys[low].mean()),
        "xmin": int(xs[low].min()),
        "xmax": int(xs[low].max()),
        "ymax": int(ys.max()),
    }

# Fixed window around the start stance. Body travels right, so a locked plant stays put.
box = (700, 960, 860, 1010)
for t in ("0.00", "0.11", "0.22", "0.34"):
    print(t, dark_sole(QA / f"r2_full_{t}.png", box))

# Opposite plant after the bank switch.
for t in ("0.45", "0.56", "0.68", "0.79"):
    print(t, dark_sole(QA / f"r2_full_{t}.png", (714, 960, 880, 1010)))
