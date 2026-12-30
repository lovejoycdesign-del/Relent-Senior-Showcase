"""Fill per-leg holes opened by fringe removal, using opaque black."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
CORR = OUT / "corrected_layers" / "shot12"
BEFORE = OUT / "before_layers" / "shot12"


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def holes(layer):
    mask = layer[..., 3] > 20
    return ndimage.binary_fill_holes(mask) & ~mask


def main():
    filled = {}
    for name in ("shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"):
        before = load(BEFORE / name)
        after = load(CORR / name)
        new = holes(after) & ~holes(before) & (before[..., 3] > 20)
        after = after.copy()
        after[new] = (0, 0, 0, 255)
        Image.fromarray(after, "RGBA").save(CORR / name)
        filled[name] = int(new.sum())
        print(name, "filled", int(new.sum()), "holes now", int(holes(after).sum()))
    report_path = OUT / "corrected_layers" / "CORRECTIONS.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["shot12"]["layer_hole_fill_black"] = filled
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
