"""Fill character silhouettes from drawn marks that the approved background does not contain."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
OUT = Path(__file__).resolve().parent / "hull_probe"
OUT.mkdir(parents=True, exist_ok=True)
MAG = np.array([180, 40, 160], np.uint8)

HOLDS = {
    "07": ASSETS / "layered_approved" / "shot07-figure.png",
    "08": ASSETS / "shot08-figure.png",
    "09": ASSETS / "_rebuild" / "shot09-figure.png",
    "10": ASSETS / "layered_v1" / "shot10-figure.png",
    "11": ASSETS / "layered_v11" / "shot11-figure.png",
    "12": ASSETS / "layered_v2" / "shot12-figure.png",
}


def save_crop(vis, mask, dest):
    Image.fromarray(vis).save(dest)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return
    Image.fromarray(vis).crop(
        (
            max(0, int(xs.min()) - 20),
            max(0, int(ys.min()) - 20),
            min(vis.shape[1], int(xs.max()) + 20),
            min(vis.shape[0], int(ys.max()) + 20),
        )
    ).save(dest.with_name(dest.stem + "-crop.png"))


def fill_external(mask):
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    fill = np.zeros(mask.shape, np.uint8)
    for c in contours:
        if cv2.contourArea(c) >= 80:
            cv2.drawContours(fill, [c], -1, 1, -1)
    return fill.astype(bool)


def main():
    for shot, hold_path in HOLDS.items():
        plate = np.asarray(Image.open(ASSETS / f"shot{shot}-plate.png").convert("RGB"))
        bg = np.asarray(Image.open(ASSETS / "layered_approved" / f"shot{shot}-bg.png").convert("RGB"))
        hold = np.asarray(Image.open(hold_path).convert("RGBA"))[:, :, 3] > 20
        # Loose hold: historical solids are fat, so expand only a little for tight current mattes.
        hold = cv2.dilate(hold.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)
        diff = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
        marks = (diff > 18) & hold
        print(shot, "marks", int(marks.sum()), "hold", int(hold.sum()))
        for close_k in (7, 11, 15, 21):
            k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_k, close_k))
            closed = cv2.morphologyEx(marks.astype(np.uint8), cv2.MORPH_CLOSE, k).astype(bool)
            filled = fill_external(closed)
            # Keep only components that overlap the original marks.
            num, labels, stats, _ = cv2.connectedComponentsWithStats(filled.astype(np.uint8), 8)
            keep = np.zeros_like(filled)
            for i in range(1, num):
                comp = labels == i
                if stats[i, cv2.CC_STAT_AREA] < 80:
                    continue
                if np.any(comp & marks):
                    keep |= comp
            print(f"  close {close_k} filled {int(keep.sum())}")
            if close_k in (11, 15):
                vis = np.zeros_like(plate)
                vis[:] = MAG
                vis[keep] = plate[keep]
                save_crop(vis, keep, OUT / f"shot{shot}-k{close_k}.png")


if __name__ == "__main__":
    main()
