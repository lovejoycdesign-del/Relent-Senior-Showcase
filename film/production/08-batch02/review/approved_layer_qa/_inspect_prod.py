from PIL import Image
import numpy as np
from pathlib import Path

root = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02")
out = root / "review" / "approved_layer_qa" / "current_prod"
out.mkdir(parents=True, exist_ok=True)
MAG = np.array([180, 40, 160, 255], np.uint8)

layers = {
    "07": ["shot07-figure.png", "shot07-torso.png", "shot07-leg-l.png", "shot07-leg-r.png", "shot07-shadow.png"],
    "08": ["shot08-figure.png", "shot08-arm.png", "shot08-forearm.png", "shot08-upperarm.png", "shot08-box.png", "shot08-shadow.png"],
    "09": [
        "shot09-figure.png",
        "shot09-box.png",
        "shot09-part-torso.png",
        "shot09-part-arms.png",
        "shot09-part-leg-front.png",
        "shot09-part-leg-rear.png",
        "shot09-part-feet.png",
        "shot09-shadow.png",
    ],
    "10": ["shot10-figure.png", "shot10-scanner.png", "shot10-box.png", "shot10-scanlight.png"],
    "11": ["shot11-figure.png", "shot11-figure-solid.png", "shot11-headhand.png"],
    "12": ["shot12-figure.png", "shot12-torso.png", "shot12-leg-l.png", "shot12-leg-r.png", "shot12-shadow.png"],
}

for shot, names in layers.items():
    bg = np.asarray(Image.open(root / "assets" / "layered_approved" / f"shot{shot}-bg.png").convert("RGB"))
    plate = np.asarray(Image.open(root / "assets" / f"shot{shot}-plate.png").convert("RGB"))
    union = np.zeros((1080, 1920), np.uint8)
    rgb_over = np.zeros((1080, 1920, 3), np.uint8)
    for n in names:
        p = root / "assets" / "layered_approved" / n
        im = np.asarray(Image.open(p).convert("RGBA"))
        a = im[:, :, 3]
        vis = np.zeros_like(im)
        vis[:] = MAG
        m = a > 8
        vis[m, :3] = im[m, :3]
        vis[m, 3] = 255
        ys, xs = np.where(m)
        stem = n.replace(".png", "")
        Image.fromarray(vis).save(out / f"{stem}-mag.png")
        if len(xs):
            Image.fromarray(vis).crop(
                (
                    max(0, int(xs.min()) - 16),
                    max(0, int(ys.min()) - 16),
                    min(1920, int(xs.max()) + 16),
                    min(1080, int(ys.max()) + 16),
                )
            ).save(out / f"{stem}-crop.png")
        bbox = None if len(xs) == 0 else (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
        print(
            f"{n}: opaque {int((a > 250).sum())} semi {int(((a > 8) & (a <= 250)).sum())} bbox {bbox}"
        )
        if "shadow" in n or "scanlight" in n:
            continue
        aa = a.astype(np.float32) / 255.0
        for c in range(3):
            rgb_over[:, :, c] = (rgb_over[:, :, c] * (1 - aa) + im[:, :, c] * aa).astype(np.uint8)
        union = np.maximum(union, a)
    rest = bg.copy()
    aa = union.astype(np.float32) / 255.0
    for c in range(3):
        rest[:, :, c] = (bg[:, :, c] * (1 - aa) + rgb_over[:, :, c] * aa).astype(np.uint8)
    diff = np.abs(rest.astype(np.int16) - plate.astype(np.int16)).max(2)
    print(
        f"SHOT{shot} rest maxdiff {int(diff.max())} pixels>12 {int((diff > 12).sum())} "
        f"pixels>30 {int((diff > 30).sum())} opaque_union {int((union > 250).sum())}"
    )
    Image.fromarray(rest).save(out / f"shot{shot}-rest.png")
    dvis = rest.copy()
    dvis[diff > 12] = (255, 40, 40)
    Image.fromarray(dvis).save(out / f"shot{shot}-rest-diff.png")
