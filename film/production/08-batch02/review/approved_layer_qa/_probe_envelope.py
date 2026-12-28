"""Probe a stroke-envelope matte that keeps black fills solid."""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
POLISH = ASSETS / "_prev_polish"
V2 = ASSETS / "layered_v2"
OUT = ASSETS / "layered_approved"
QA = Path(__file__).resolve().parent / "envelope_probe"
W, H = 1920, 1080
MAG = np.array([180, 40, 160], np.uint8)

SOURCES = {
    "07": [POLISH / "shot07-figure.png", V2 / "shot07-figure.png"],
    "08": [POLISH / "shot08-figure.png"],
    "09": [POLISH / "shot09-figure.png"],
    "10": [POLISH / "shot10-figure.png"],
    "11": [POLISH / "shot11-figure.png"],
    "12": [POLISH / "shot12-figure.png", V2 / "shot12-figure.png"],
}


def load_rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"))


def alpha(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGBA"))[:, :, 3] > 20


def close(mask, k):
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, ker).astype(bool)


def dilate(mask, k):
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.dilate(mask.astype(np.uint8), ker).astype(bool)


def fill_holes(mask):
    inv = (~mask).astype(np.uint8)
    flood = inv.copy()
    cv2.floodFill(flood, None, (0, 0), 2)
    return mask | (flood == 1)


def keep_largest(mask, count=1, min_area=80):
    num, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    if num <= 1:
        return mask
    order = np.argsort(stats[1:, cv2.CC_STAT_AREA])[::-1]
    keep = np.zeros_like(mask)
    kept = 0
    for idx in order:
        if int(stats[idx + 1, cv2.CC_STAT_AREA]) < min_area:
            continue
        keep |= labels == idx + 1
        kept += 1
        if kept >= count:
            break
    return keep


def strokes(plate, bg, solid):
    diff = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    lum = plate.astype(np.int16).sum(axis=2)
    cream = (plate[:, :, 0] > 150) & (plate[:, :, 1] > 135) & (plate[:, :, 2] > 100)
    red = (plate[:, :, 0] > 70) & (plate[:, :, 0] > plate[:, :, 1] + 18) & (plate[:, :, 0] > plate[:, :, 2] + 18)
    skin = (plate[:, :, 0] > 130) & (plate[:, :, 1] > 100) & (plate[:, :, 2] > 75) & (lum > 340)
    dark_edge = (lum < 80) & (diff > 18)
    return solid & (diff > 14) & (cream | red | skin | dark_edge | (lum > 200))


def envelope(solid, plate, bg):
    marks = strokes(plate, bg, dilate(solid, 2))
    barrier = close(marks, 9)
    body = fill_holes(barrier)
    # Keep the solid fill wherever it sits inside the stroke envelope.
    kept = solid & dilate(body, 2)
    kept = fill_holes(close(kept, 5))
    return keep_largest(kept, 1, 200), marks, body


def save_mag(path, plate, mask):
    vis = np.zeros((H, W, 3), np.uint8)
    vis[:] = MAG
    vis[mask] = plate[mask]
    Image.fromarray(vis).save(path)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return
    Image.fromarray(vis).crop(
        (max(0, int(xs.min()) - 24), max(0, int(ys.min()) - 24), min(W, int(xs.max()) + 24), min(H, int(ys.max()) + 24))
    ).save(path.with_name(path.stem + "-crop.png"))


def main():
    QA.mkdir(parents=True, exist_ok=True)
    for shot, paths in SOURCES.items():
        plate = load_rgb(ASSETS / f"shot{shot}-plate.png")
        bg = load_rgb(OUT / f"shot{shot}-bg.png")
        solid = np.zeros((H, W), bool)
        for path in paths:
            solid |= alpha(path)
        solid = fill_holes(close(solid, 5))
        kept, marks, body = envelope(solid, plate, bg)
        holes = int((fill_holes(kept) & ~kept).sum())
        print(
            shot,
            "solid",
            int(solid.sum()),
            "kept",
            int(kept.sum()),
            "holes",
            holes,
            "bbox",
            None
            if not kept.any()
            else (
                int(np.where(kept)[1].min()),
                int(np.where(kept)[0].min()),
                int(np.where(kept)[1].max()),
                int(np.where(kept)[0].max()),
            ),
        )
        save_mag(QA / f"shot{shot}-kept.png", plate, kept)
        save_mag(QA / f"shot{shot}-marks.png", plate, marks)
        Image.fromarray(np.where(body, 255, 0).astype(np.uint8)).save(QA / f"shot{shot}-body.png")


if __name__ == "__main__":
    main()
