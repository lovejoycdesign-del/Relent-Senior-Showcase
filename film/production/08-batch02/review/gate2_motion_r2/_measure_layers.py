"""Measure opaque bounds and likely joints for Gate 2 R2 working copies."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
R2 = ROOT / "film" / "production" / "08-batch02" / "review" / "gate1_articulation_r2" / "corrected_layers"
G1 = ROOT / "film" / "production" / "08-batch02" / "review" / "gate1_articulation" / "corrected_layers"
ZIP = (
    ROOT
    / "film"
    / "production"
    / "08-batch02"
    / "assets"
    / "layered_repaired_chatgpt"
    / "RELENT_Batch02_Repaired_Review"
    / "02_articulation_candidates"
)
OUT = ROOT / "film" / "production" / "08-batch02" / "review" / "gate2_motion_r2" / "_measure"


def mask(path: Path) -> np.ndarray:
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    rgb = arr[:, :, :3].astype(np.int16)
    a = arr[:, :, 3]
    opaque = (a > 12) & (rgb.max(axis=2) > 8)
    return opaque


def bbox(m: np.ndarray):
    ys, xs = np.where(m)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()), int(m.sum())


def row_span(m: np.ndarray):
    h = m.shape[0]
    rows = []
    for y in range(h):
        xs = np.where(m[y])[0]
        if len(xs):
            rows.append((y, int(xs.min()), int(xs.max()), int(xs.max() - xs.min() + 1), int(xs.mean())))
    return rows


def analyze(path: Path, name: str) -> str:
    m = mask(path)
    b = bbox(m)
    lines = [f"== {name} ==", f"path {path}", f"bbox {b}"]
    if not b:
        return "\n".join(lines)
    rows = row_span(m)
    # sample every 8 px and also local minima of width (possible joints)
    lines.append("y xmin xmax width cx")
    prev_w = None
    for y, xmin, xmax, w, cx in rows:
        if y % 8 == 0 or (prev_w is not None and w < prev_w - 4):
            lines.append(f"{y:4d} {xmin:4d} {xmax:4d} {w:4d} {cx:4d}")
        prev_w = w
    # densest cream-ish rows for shoes: high luminance
    im = np.array(Image.open(path).convert("RGBA"))
    lum = im[:, :, :3].max(axis=2)
    cream = (m) & (lum > 170)
    cb = bbox(cream)
    lines.append(f"cream_bbox {cb}")
    return "\n".join(lines)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    items = [
        (R2 / "shot12" / "shot12-torso.png", "shot12-torso"),
        (R2 / "shot12" / "shot12-leg-far.png", "shot12-leg-far"),
        (R2 / "shot12" / "shot12-leg-crossing.png", "shot12-leg-crossing"),
        (R2 / "shot12" / "shot12-contact-shadow.png", "shot12-shadow"),
        (ZIP / "shot07" / "shot07-torso.png", "shot07-torso"),
        (ZIP / "shot07" / "shot07-leg-far.png", "shot07-leg-far"),
        (ZIP / "shot07" / "shot07-leg-crossing.png", "shot07-leg-crossing"),
        (R2 / "shot08" / "shot08-body.png", "shot08-body"),
        (R2 / "shot08" / "shot08-raised-arm.png", "shot08-raised-arm"),
        (R2 / "shot08" / "shot08-upper-arm.png", "shot08-upper-arm"),
        (R2 / "shot08" / "shot08-forearm-hand.png", "shot08-forearm-hand"),
        (R2 / "shot08" / "shot08-carton.png", "shot08-carton"),
        (G1 / "shot09" / "shot09-torso.png", "shot09-torso"),
        (G1 / "shot09" / "shot09-leg-screen-left.png", "shot09-leg-l"),
        (ZIP / "shot09" / "shot09-leg-screen-right.png", "shot09-leg-r"),
        (G1 / "shot09" / "shot09-carton.png", "shot09-carton"),
        (ZIP / "shot09" / "shot09-gripping-arm.png", "shot09-grip"),
    ]
    chunks = []
    for path, name in items:
        chunks.append(analyze(path, name))
        chunks.append("")
    text = "\n".join(chunks)
    (OUT / "layer_measure.txt").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
