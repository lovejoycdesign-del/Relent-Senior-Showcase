from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
ZIP = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\assets\layered_repaired_chatgpt\RELENT_Batch02_Repaired_Review\02_articulation_candidates")


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def stack(layers):
    c = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    for layer in layers:
        c = Image.alpha_composite(c, Image.fromarray(layer))
    return np.array(c)


def holes(comp):
    mask = comp[..., 3] > 20
    return int((ndimage.binary_fill_holes(mask) & ~mask).sum())


# 08 official stack without shadow: body, carton, arm — carton separation may create intentional gaps
b08 = stack([
    load(OUT / "before_layers/shot08/shot08-body.png"),
    load(ZIP / "shot08/shot08-carton.png"),
    load(ZIP / "shot08/shot08-raised-arm.png"),
])
a08 = stack([
    load(OUT / "corrected_layers/shot08/shot08-body.png"),
    load(ZIP / "shot08/shot08-carton.png"),
    load(ZIP / "shot08/shot08-raised-arm.png"),
])
print("08 before holes", holes(b08), "after", holes(a08))

b10 = stack([load(OUT / "before_layers/shot10/shot10-body.png"), load(OUT / "before_layers/shot10/shot10-scan-arm.png")])
a10 = stack([load(OUT / "corrected_layers/shot10/shot10-body.png"), load(OUT / "corrected_layers/shot10/shot10-scan-arm.png")])
print("10 before holes", holes(b10), "after", holes(a10))

b11 = stack([load(OUT / "before_layers/shot11/shot11-body.png"), load(OUT / "before_layers/shot11/shot11-head-support.png")])
a11 = stack([load(OUT / "corrected_layers/shot11/shot11-body.png"), load(OUT / "corrected_layers/shot11/shot11-head-support.png")])
print("11 before holes", holes(b11), "after", holes(a11))
