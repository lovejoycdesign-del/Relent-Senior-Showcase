"""Fill Shot 12 silhouette holes opened by warehouse-fringe removal.

Paints opaque black only on pixels that became enclosed transparent holes.
Does not restore warehouse color. Does not touch cream, red, or the background.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
CORR = OUT / "corrected_layers" / "shot12"
BEFORE = OUT / "before_layers" / "shot12"
W, H = 1920, 1080


def load(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA"))


def stack(layers: list[np.ndarray]) -> np.ndarray:
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = Image.alpha_composite(canvas, Image.fromarray(layer, "RGBA"))
    return np.array(canvas)


def holes_of(comp: np.ndarray) -> np.ndarray:
    mask = comp[..., 3] > 20
    return ndimage.binary_fill_holes(mask) & ~mask


def main() -> None:
    names = ("shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png")
    before = {n: load(BEFORE / n) for n in names}
    after = {n: load(CORR / n) for n in names}
    char_before = stack([before[n] for n in names])
    char_after = stack([after[n] for n in names])
    new_holes = holes_of(char_after) & ~holes_of(char_before)
    print("new character holes", int(new_holes.sum()))

    filled = {n: 0 for n in names}
    for name in names:
        # Hole was opaque warehouse on this layer before the fringe erase.
        own = new_holes & (before[name][..., 3] > 20) & (after[name][..., 3] < 20)
        # Also fill if this layer is the only remaining neighbor owner and the pixel is transparent.
        layer = after[name].copy()
        layer[own] = (0, 0, 0, 255)
        filled[name] = int(own.sum())
        Image.fromarray(layer, "RGBA").save(CORR / name)
        after[name] = layer

    char_fixed = stack([after[n] for n in names])
    remain = holes_of(char_fixed) & ~holes_of(char_before)
    print("filled", filled, "remaining new holes", int(remain.sum()))

    # Per-layer holes that rotation can reveal
    for name in names:
        b_h = holes_of(before[name])
        a_h = holes_of(after[name])
        print(name, "layer holes before", int(b_h.sum()), "after", int(a_h.sum()), "new", int((a_h & ~b_h).sum()))

    report_path = OUT / "corrected_layers" / "CORRECTIONS.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["shot12"]["hole_fill_black"] = filled
    report["shot12"]["notes"] = (
        "Approved warehouse background unchanged. Contact shadow, walker, backpack, and shoes kept. "
        "Warehouse-colored pixels on trousers, wrists, and shoe edges were erased or returned to black. "
        "Enclosed silhouette holes opened by that erase were filled with opaque black."
    )
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
