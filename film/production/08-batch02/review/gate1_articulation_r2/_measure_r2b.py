"""Second measure pass for Shot 10 gap and Shot 11 under-head cream."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
R2 = ROOT / "film" / "production" / "08-batch02" / "review" / "gate1_articulation_r2"
PKG = (
    ROOT
    / "film"
    / "production"
    / "08-batch02"
    / "assets"
    / "layered_repaired_chatgpt"
    / "RELENT_Batch02_Repaired_Review"
)


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def cream(a, thr=140):
    return (a[..., 3] > 40) & (a[..., :3].astype(np.int16).min(2) > thr)


def bbox(mask):
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()), int(mask.sum())]


def main():
    body = load(R2 / "before_layers" / "shot10" / "shot10-body.png")
    arm = load(R2 / "before_layers" / "shot10" / "shot10-scan-arm.png")
    pose = load(PKG / "01_clean_poses" / "shot10-pose.png")
    rest = np.array(Image.alpha_composite(Image.fromarray(body, "RGBA"), Image.fromarray(arm, "RGBA")))
    empty = rest[..., 3] < 24
    pose_on = pose[..., 3] > 40
    hole = empty & pose_on
    print("10 before hole vs pose", bbox(hole))
    print("10 before hole shoulder", bbox(hole & (np.arange(1080)[:, None] < 540) & (np.arange(1920)[None, :] < 720)))

    after_body = load(R2 / "corrected_layers" / "shot10" / "shot10-body.png")
    after_arm = load(R2 / "corrected_layers" / "shot10" / "shot10-scan-arm.png")
    rest_a = np.array(
        Image.alpha_composite(Image.fromarray(after_body, "RGBA"), Image.fromarray(after_arm, "RGBA"))
    )
    hole_a = (rest_a[..., 3] < 24) & pose_on
    print("10 after hole vs pose", bbox(hole_a))
    plus = np.array(
        Image.fromarray(after_arm, "RGBA").rotate(5, resample=Image.BICUBIC, center=(568, 448), expand=False)
    )
    rest_p = np.array(
        Image.alpha_composite(Image.fromarray(after_body, "RGBA"), Image.fromarray(plus, "RGBA"))
    )
    print("10 after +5 hole vs pose", bbox((rest_p[..., 3] < 24) & pose_on))
    minus = np.array(
        Image.fromarray(after_arm, "RGBA").rotate(-5, resample=Image.BICUBIC, center=(568, 448), expand=False)
    )
    rest_m = np.array(
        Image.alpha_composite(Image.fromarray(after_body, "RGBA"), Image.fromarray(minus, "RGBA"))
    )
    print("10 after -5 hole vs pose", bbox((rest_m[..., 3] < 24) & pose_on))

    b11 = load(R2 / "before_layers" / "shot11" / "shot11-body.png")
    h11 = load(R2 / "before_layers" / "shot11" / "shot11-head-support.png")
    under = cream(b11) & (h11[..., 3] > 80)
    print("11 body cream under head", bbox(under))
    near = cream(b11) & ndimage.binary_dilation(cream(h11), iterations=3)
    print("11 body cream near head cream", bbox(near))
    print("11 body cream near head cream collar", bbox(near & (np.arange(1080)[:, None] > 600) & (np.arange(1080)[:, None] < 760)))

    rest11 = np.array(Image.alpha_composite(Image.fromarray(b11, "RGBA"), Image.fromarray(h11, "RGBA")))
    clean = load(PKG / "01_clean_poses" / "shot11-character.png")
    print("11 rest hole vs clean", bbox((rest11[..., 3] < 24) & (clean[..., 3] > 40)))
    for ang in (3, -3):
        rot = np.array(
            Image.fromarray(h11, "RGBA").rotate(ang, resample=Image.BICUBIC, center=(848, 642), expand=False)
        )
        st = np.array(Image.alpha_composite(Image.fromarray(b11, "RGBA"), Image.fromarray(rot, "RGBA")))
        print(f"11 before {ang} hole vs clean", bbox((st[..., 3] < 24) & (clean[..., 3] > 40)))


if __name__ == "__main__":
    main()
