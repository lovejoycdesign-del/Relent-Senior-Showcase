from PIL import Image
import numpy as np
from pathlib import Path

root = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02")

# Sample known interior points vs nearby background from the locked plate and approved bg.
samples = {
    "08": {
        "jacket": [(900, 450), (860, 520), (980, 400)],
        "leg": [(780, 780), (1000, 820)],
        "bg": [(700, 450), (1100, 500), (640, 700)],
        "face": [(960, 280)],
    },
    "09": {
        "jacket": [(620, 420), (700, 500)],
        "leg": [(480, 900), (1100, 980)],
        "bg": [(400, 400), (800, 200)],
        "face": [(980, 280)],
    },
    "10": {
        "jacket": [(560, 420), (620, 520)],
        "bg": [(480, 300), (900, 200)],
        "face": [(820, 280)],
    },
    "11": {
        "face": [(980, 280)],
        "hair": [(700, 200)],
        "bg": [(500, 200), (1400, 200)],
        "shoulder": [(1200, 620)],
    },
    "12": {
        "jacket": [(560, 400), (620, 560)],
        "leg": [(500, 860), (700, 860)],
        "bg": [(400, 400), (820, 400)],
    },
    "07": {
        "body": [(778, 900)],
        "bg": [(700, 900), (860, 900)],
    },
}

for shot, groups in samples.items():
    plate = np.asarray(Image.open(root / "assets" / f"shot{shot}-plate.png").convert("RGB"))
    bg = np.asarray(Image.open(root / "assets" / "layered_approved" / f"shot{shot}-bg.png").convert("RGB"))
    print("===", shot, "===")
    for name, pts in groups.items():
        for x, y in pts:
            p = plate[y, x]
            b = bg[y, x]
            d = int(np.abs(p.astype(int) - b.astype(int)).max())
            print(f"  {name:8} ({x:4},{y:4}) plate {tuple(int(v) for v in p)} bg {tuple(int(v) for v in b)} diff {d}")
