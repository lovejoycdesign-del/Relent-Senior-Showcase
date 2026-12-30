"""Recut unmirrored Shot 07 distant walk parts. Writes only into gate2_motion_r3."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\assets\layered_repaired_chatgpt\RELENT_Batch02_Repaired_Review\02_articulation_candidates\shot07"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\assets\shot07_articulated"
W, H = 1920, 1080

JOINTS = {
    "screen_right": {"hip": (780, 916), "knee": (779, 955), "ankle": (787, 976), "sole": (788, 993)},
    "screen_left": {"hip": (777, 916), "knee": (780, 947), "ankle": (767, 976), "sole": (766, 996)},
}


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def apply_mask(im: Image.Image, keep: np.ndarray) -> Image.Image:
    arr = np.array(im)
    arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0)
    return Image.fromarray(arr)


def y_keep(y0: int, y1: int) -> np.ndarray:
    m = np.zeros((H, W), dtype=bool)
    m[max(0, y0) : min(H, y1), :] = True
    return m


def split_leg(im: Image.Image, knee_y: int, ankle_y: int) -> dict[str, Image.Image]:
    thigh = apply_mask(im, y_keep(900, knee_y + 16))
    shin = apply_mask(im, y_keep(knee_y - 16, ankle_y + 12))
    foot = apply_mask(im, y_keep(ankle_y - 14, H))
    return {"thigh": thigh, "shin": shin, "foot": foot}


def ankle_cap(src: Image.Image, ankle: tuple[int, int], radius: int = 8) -> Image.Image:
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse(
        (ankle[0] - radius, ankle[1] - radius, ankle[0] + radius, ankle[1] + radius),
        fill=255,
    )
    arr = np.array(src)
    cap_arr = arr.copy()
    cap_arr[:, :, 3] = np.where(np.array(mask) > 0, cap_arr[:, :, 3], 0)
    return Image.fromarray(cap_arr)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    far = load(SRC / "shot07-leg-far.png")
    cross = load(SRC / "shot07-leg-crossing.png")
    torso = load(SRC / "shot07-torso.png")
    shadow = load(SRC / "shot07-contact-shadow.png")
    right = split_leg(far, JOINTS["screen_right"]["knee"][1], JOINTS["screen_right"]["ankle"][1])
    left = split_leg(cross, JOINTS["screen_left"]["knee"][1], JOINTS["screen_left"]["ankle"][1])
    for side, parts in (("right", right), ("left", left)):
        for name, im in parts.items():
            im.save(OUT / f"shot07-a-{side}-{name}.png")
    ankle_cap(cross, JOINTS["screen_left"]["ankle"]).save(OUT / "shot07-a-left-ankle-cap.png")
    ankle_cap(far, JOINTS["screen_right"]["ankle"]).save(OUT / "shot07-a-right-ankle-cap.png")
    torso.save(OUT / "shot07-torso.png")
    shadow.save(OUT / "shot07-shadow.png")
    (OUT / "shot07_walk.json").write_text(
        json.dumps(
            {
                "joints": JOINTS,
                "source": "repaired shot07 candidates, unmirrored recut with extra overlap",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("recut unmirrored shot07 parts")


if __name__ == "__main__":
    main()
