"""Recut unmirrored Shot 12 walk parts with extra joint overlap.

Reads Gate 1 R2 working layers. Writes only into gate2_motion_r3.
Does not mirror a leg bank.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\review\gate1_articulation_r2\corrected_layers\shot12"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\assets\shot12_articulated"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\_qa_shot12"
W, H = 1920, 1080

JOINTS = {
    "screen_right": {"hip": (652, 608), "knee": (662, 822), "ankle": (688, 908), "sole": (720, 980)},
    "screen_left": {"hip": (548, 612), "knee": (538, 818), "ankle": (492, 908), "sole": (500, 1005)},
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
    # Extra overlap keeps the pant cuff and shoe collar closed while the joints bend.
    thigh = apply_mask(im, y_keep(530, knee_y + 46))
    shin = apply_mask(im, y_keep(knee_y - 46, ankle_y + 40))
    foot = apply_mask(im, y_keep(ankle_y - 46, H))
    return {"thigh": thigh, "shin": shin, "foot": foot}


def punch_backpack(torso: Image.Image) -> tuple[Image.Image, Image.Image]:
    poly = [
        (492, 214),
        (612, 198),
        (648, 248),
        (652, 418),
        (628, 498),
        (512, 508),
        (478, 448),
        (470, 286),
    ]
    mask_im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask_im).polygon(poly, fill=255)
    mask = np.array(mask_im.filter(ImageFilter.MaxFilter(3)))
    arr = np.array(torso)
    pack = arr.copy()
    pack[:, :, 3] = np.where(mask > 20, pack[:, :, 3], 0)
    body = arr.copy()
    interior = mask > 80
    body[interior, 0] = 8
    body[interior, 1] = 8
    body[interior, 2] = 8
    body[interior, 3] = np.maximum(body[interior, 3], 255)
    return Image.fromarray(body), Image.fromarray(pack)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    far = load(SRC / "shot12-leg-far.png")
    cross = load(SRC / "shot12-leg-crossing.png")
    torso_src = load(SRC / "shot12-torso.png")
    shadow = load(SRC / "shot12-contact-shadow.png")
    body, pack = punch_backpack(torso_src)

    right = split_leg(far, JOINTS["screen_right"]["knee"][1], JOINTS["screen_right"]["ankle"][1])
    left = split_leg(cross, JOINTS["screen_left"]["knee"][1], JOINTS["screen_left"]["ankle"][1])
    for side, parts in (("right", right), ("left", left)):
        for name, im in parts.items():
            im.save(OUT / f"shot12-a-{side}-{name}.png")
    body.save(OUT / "shot12-torso-body.png")
    pack.save(OUT / "shot12-backpack.png")
    shadow.save(OUT / "shot12-shadow.png")

    def ankle_cap(src: Image.Image, ankle: tuple[int, int], radius: int = 22) -> Image.Image:
        cap = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).ellipse(
            (ankle[0] - radius, ankle[1] - radius, ankle[0] + radius, ankle[1] + radius),
            fill=255,
        )
        arr = np.array(src)
        cap_arr = arr.copy()
        keep = np.array(mask) > 0
        cap_arr[:, :, 3] = np.where(keep, cap_arr[:, :, 3], 0)
        return Image.fromarray(cap_arr)

    ankle_cap(cross, JOINTS["screen_left"]["ankle"]).save(OUT / "shot12-a-left-ankle-cap.png")
    ankle_cap(far, JOINTS["screen_right"]["ankle"]).save(OUT / "shot12-a-right-ankle-cap.png")
    (OUT / "shot12_walk.json").write_text(
        json.dumps(
            {
                "joints": JOINTS,
                "source": "gate1_articulation_r2 shot12 layers, unmirrored recut with extra overlap",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("recut unmirrored shot12 parts")


if __name__ == "__main__":
    main()
