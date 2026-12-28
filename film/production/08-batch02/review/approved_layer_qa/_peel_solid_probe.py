"""Peel background remnants off historical solid mattes without hollowing the figure."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
OUT = Path(__file__).resolve().parent / "solid_peel"
OUT.mkdir(parents=True, exist_ok=True)
MAG = np.array([180, 40, 160], np.uint8)

SOURCES = {
    "08": [
        ASSETS / "shot08-figure.png",
        ASSETS / "_rebuild" / "shot08-figure.png",
        ASSETS / "layered_v1" / "shot08-figure.png",
        ASSETS / "layered_v2_pre_sole_install" / "shot08-figure.png",
    ],
    "09": [
        ASSETS / "_rebuild" / "shot09-figure.png",
        ASSETS / "layered_v1" / "shot09-figure.png",
        ASSETS / "layered_v2_pre_sole_install" / "shot09-figure.png",
    ],
    "10": [
        ASSETS / "layered_v1" / "shot10-figure.png",
        ASSETS / "layered_v2_pre_manual_ae_2026-12-22" / "shot10-figure.png",
        ASSETS / "_rebuild" / "shot10-figure.png",
    ],
    "11": [
        ASSETS / "_rebuild" / "shot11-figure.png",
        ASSETS / "layered_v1" / "shot11-figure.png",
        ASSETS / "layered_v11" / "shot11-figure.png",
    ],
    "12": [
        ASSETS / "layered_v2" / "shot12-figure.png",
        ASSETS / "layered_v2_pre_sole_install" / "shot12-figure.png",
        ASSETS / "_rebuild" / "shot12-figure.png",
    ],
    "07": [
        ASSETS / "layered_v2" / "shot07-figure.png",
        ASSETS / "_rebuild" / "shot07-figure.png",
        ASSETS / "layered_approved" / "shot07-figure.png",
    ],
}


def load_rgba(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGBA"))


def crop_save(vis: np.ndarray, mask: np.ndarray, dest: Path) -> None:
    Image.fromarray(vis).save(dest)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return
    Image.fromarray(vis).crop(
        (
            max(0, int(xs.min()) - 16),
            max(0, int(ys.min()) - 16),
            min(1920, int(xs.max()) + 16),
            min(1080, int(ys.max()) + 16),
        )
    ).save(dest.with_name(dest.stem + "-crop.png"))


def peel(plate, bg, solid, close_k):
    diff = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    marks = diff > 16
    region = cv2.dilate(solid.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    barrier = marks & region
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_k, close_k))
    barrier = cv2.morphologyEx(barrier.astype(np.uint8), cv2.MORPH_CLOSE, k).astype(bool)
    # Walk only inside the historical solid, starting from its boundary, through non-barrier pixels.
    walk = solid & ~barrier
    # Seed flood from pixels just outside the solid that touch the solid, plus image border if solid touches it.
    seed = np.zeros(solid.shape, np.uint8)
    outside = ~solid
    touch = cv2.dilate(outside.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & walk
    seed[touch] = 1
    # Also seed any walk pixel on the image border.
    seed[0, :] |= walk[0, :]
    seed[-1, :] |= walk[-1, :]
    seed[:, 0] |= walk[:, 0]
    seed[:, -1] |= walk[:, -1]
    # Flood walk pixels reachable from those seeds.
    reachable = np.zeros(solid.shape, np.uint8)
    reachable[walk] = 1
    # Use connected components of walk; keep a component if it touches a seed.
    num, labels = cv2.connectedComponents(walk.astype(np.uint8), 8)
    remove = np.zeros(solid.shape, bool)
    seed_labels = set(np.unique(labels[seed.astype(bool)]))
    seed_labels.discard(0)
    for lab in seed_labels:
        remove |= labels == lab
    kept = solid & ~remove
    # Restore barrier pixels that belong to the character outline and sit inside the historical solid.
    kept |= solid & barrier
    kept = kept | (cv2.morphologyEx(kept.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool) & solid)
    return kept, int(remove.sum()), int(barrier.sum())


def main():
    for shot, paths in SOURCES.items():
        plate = np.asarray(Image.open(ASSETS / f"shot{shot}-plate.png").convert("RGB"))
        bg = np.asarray(Image.open(ASSETS / "layered_approved" / f"shot{shot}-bg.png").convert("RGB"))
        for path in paths:
            if not path.exists():
                print("missing", path)
                continue
            rgba = load_rgba(path)
            solid = rgba[:, :, 3] > 20
            holes = 0
            filled = solid.copy()
            inv = (~filled).astype(np.uint8)
            flood = inv.copy()
            cv2.floodFill(flood, None, (0, 0), 2)
            holes = int((flood == 1).sum())
            print(f"{shot} {path.parent.name}/{path.name} solid {int(solid.sum())} holes {holes}")
            for close_k in (5, 9, 13):
                kept, removed, barrier_n = peel(plate, bg, solid, close_k)
                print(f"  close {close_k} kept {int(kept.sum())} removed {removed} barrier {barrier_n}")
                if close_k == 9:
                    vis = np.zeros_like(plate)
                    vis[:] = MAG
                    vis[kept] = plate[kept]
                    tag = f"shot{shot}-{path.parent.name}-{path.stem}-k{close_k}"
                    crop_save(vis, kept, OUT / f"{tag}.png")


if __name__ == "__main__":
    main()
