from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
for shot in ["07", "08", "09", "10", "11", "12"]:
    plate = np.asarray(Image.open(ROOT / "assets" / f"shot{shot}-plate.png").convert("RGB"))
    bg = np.asarray(Image.open(ROOT / "assets" / "layered_approved" / f"shot{shot}-bg.png").convert("RGB"))
    diff = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    print(
        shot,
        "size",
        plate.shape,
        bg.shape,
        "diff>8",
        int((diff > 8).sum()),
        "diff>18",
        int((diff > 18).sum()),
        "diff>40",
        int((diff > 40).sum()),
        "max",
        int(diff.max()),
        "mean",
        round(float(diff.mean()), 2),
    )
    # Save a difference map.
    vis = np.zeros_like(plate)
    vis[diff > 18] = (255, 220, 80)
    vis[diff <= 18] = plate[diff <= 18] // 3
    Image.fromarray(vis).save(Path(__file__).resolve().parent / f"shot{shot}-plate-vs-bg.png")
