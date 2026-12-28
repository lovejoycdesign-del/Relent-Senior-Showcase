"""Recut Shot 09 from the intact figure so every figure pixel belongs to a part."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
LAYERS = ROOT / "assets" / "layered_v2"
QA = ROOT / "assets" / "_qa"


def load_rgba(name: str) -> np.ndarray:
    return np.asarray(Image.open(LAYERS / name).convert("RGBA"))


def save_rgba(name: str, arr: np.ndarray) -> None:
    Image.fromarray(arr, "RGBA").save(LAYERS / name)


def cut(src: np.ndarray, mask: np.ndarray) -> np.ndarray:
    out = src.copy()
    out[:, :, 3] = np.where(mask, src[:, :, 3], 0)
    return out


def over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    a = src[:, :, 3:4].astype(np.float32) / 255.0
    rgb = dst.astype(np.float32) * (1.0 - a) + src[:, :, :3].astype(np.float32) * a
    return np.clip(rgb, 0, 255).astype(np.uint8)


def main() -> None:
    fig = load_rgba("shot09-figure.png")
    body = fig[:, :, 3] > 12
    h, w = body.shape
    yy, xx = np.mgrid[0:h, 0:w]

    feet = body & (yy >= 930)
    legs = body & (yy >= 680) & (yy < 960)
    # Reaching arm and hands sit on the box side of the torso.
    arms = body & (xx >= 980) & (yy >= 300) & (yy < 900)
    torso = body & ~feet & ~legs & ~arms
    # Keep joint overlap so a small rotation does not open a gap.
    legs = legs | (body & (yy >= 900) & (yy < 980))
    torso = torso | (body & (yy >= 620) & (yy < 760) & (xx < 1040))
    arms = arms | (body & (xx >= 940) & (yy >= 280) & (yy < 420))

    assigned = feet | legs | torso | arms
    leftover = body & ~assigned
    torso = torso | leftover
    print("leftover assigned to torso", int(leftover.sum()))

    save_rgba("shot09-part-feet.png", cut(fig, feet))
    save_rgba("shot09-part-legs.png", cut(fig, legs))
    save_rgba("shot09-part-torso.png", cut(fig, torso))
    save_rgba("shot09-part-arms.png", cut(fig, arms))

    bg = np.asarray(Image.open(LAYERS / "shot09-bg.png").convert("RGB"))
    box = load_rgba("shot09-box.png")
    rest = bg.copy()
    for name in (
        "shot09-part-feet.png",
        "shot09-part-legs.png",
        "shot09-part-torso.png",
        "shot09-part-arms.png",
    ):
        rest = over(rest, load_rgba(name))
    rest = over(rest, box)
    Image.fromarray(rest).save(QA / "v2_09_parts_rest.png")
    plate = np.asarray(Image.open(ROOT / "assets" / "shot09-plate.png").convert("RGB"))
    diff = np.abs(rest.astype(np.int16) - plate.astype(np.int16)).sum(axis=2)
    print("09 parts rest diff", int((diff > 18).sum()))
    covered = feet | legs | torso | arms
    print("missing", int((body & ~covered).sum()))


if __name__ == "__main__":
    main()
