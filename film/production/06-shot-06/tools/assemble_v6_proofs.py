#!/usr/bin/env python3
"""Assemble Rig v6 checkpoint JPGs from aerender PSD/PNG frames."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
REV = ROOT / "review"
POSE_DIR = REV / "ae-poses-v6"


def load_frame(stem: str) -> Image.Image:
    for ext in (".psd", ".png", ".jpg"):
        p = POSE_DIR / f"{stem}{ext}"
        if p.exists():
            im = Image.open(p)
            if im.mode == "RGBA":
                bg = Image.new("RGB", im.size, (48, 46, 42))
                bg.paste(im, mask=im.split()[-1])
                return bg
            return im.convert("RGB")
    raise FileNotFoundError(stem)


def label(im: Image.Image, text: str) -> Image.Image:
    out = im.copy()
    d = ImageDraw.Draw(out)
    d.rectangle([0, 0, out.size[0], 28], fill=(8, 8, 8))
    d.text((10, 6), text, fill=(232, 221, 197))
    return out


def main() -> None:
    REV.mkdir(parents=True, exist_ok=True)

    # C3 — neutral full body from proof frame 0
    c3 = load_frame("proof_00000")
    label(c3, "CHECKPOINT C3 — Clean full-body neutral (AE CHAR_rig_PROOF)").save(
        REV / "CHECKPOINT_C3_clean_fullbody_neutral.jpg", quality=95
    )

    # D3 — eight walk poses
    keys = [
        ("proof_00006", "1 CONTACT"),
        ("proof_00012", "2 DOWN"),
        ("proof_00018", "3 PASSING"),
        ("proof_00024", "4 UP"),
        ("proof_00030", "5 CONTACT2"),
        ("proof_00036", "6 DOWN2"),
        ("proof_00042", "7 PASSING2"),
        ("proof_00048", "8 UP2"),
    ]
    tiles = []
    for stem, name in keys:
        im = load_frame(stem)
        # fit into cell
        cell_w, cell_h = 240, 400
        im.thumbnail((cell_w - 10, cell_h - 40), Image.Resampling.LANCZOS)
        cell = Image.new("RGB", (cell_w, cell_h), (48, 46, 42))
        cell.paste(im, ((cell_w - im.size[0]) // 2, 30))
        ImageDraw.Draw(cell).text((8, 8), name, fill=(232, 221, 197))
        tiles.append(cell)
    d3 = Image.new("RGB", (240 * 4, 400 * 2 + 36), (20, 20, 20))
    ImageDraw.Draw(d3).rectangle([0, 0, d3.size[0], 32], fill=(8, 8, 8))
    ImageDraw.Draw(d3).text(
        (10, 8),
        "CHECKPOINT D3 — Eight walk poses from AE CHAR_rig_PROOF",
        fill=(232, 221, 197),
    )
    for i, t in enumerate(tiles):
        r, c = divmod(i, 4)
        d3.paste(t, (c * 240, 36 + r * 400))
    d3.save(REV / "CHECKPOINT_D3_eight_walk_poses.jpg", quality=95)

    # E3 — joint close-ups from neutral (correct framing)
    neu = load_frame("proof_00000")
    # Approximate joint crops in proof space (1080x1800, character centered)
    # These boxes target anatomical regions on the proof canvas
    crops = [
        ("HIPS", (420, 900, 660, 1150)),
        ("KNEES", (400, 1150, 680, 1400)),
        ("ANKLES", (380, 1400, 700, 1680)),
        ("SHOULDER", (480, 520, 720, 760)),
        ("WRIST", (520, 780, 760, 1020)),
        ("NECK", (460, 400, 700, 640)),
    ]
    e3 = Image.new("RGB", (900, 640), (20, 20, 20))
    ImageDraw.Draw(e3).rectangle([0, 0, 900, 28], fill=(8, 8, 8))
    ImageDraw.Draw(e3).text(
        (10, 6), "CHECKPOINT E3 — Joint close-ups (AE neutral)", fill=(232, 221, 197)
    )
    for i, (name, box) in enumerate(crops):
        r, c = divmod(i, 3)
        crop = neu.crop(box).resize((280, 280), Image.Resampling.NEAREST)
        cell = Image.new("RGB", (290, 300), (48, 46, 42))
        cell.paste(crop, (5, 20))
        ImageDraw.Draw(cell).text((8, 2), name, fill=(232, 221, 197))
        e3.paste(cell, (10 + c * 295, 36 + r * 300))
    e3.save(REV / "CHECKPOINT_E3_joint_closeups.jpg", quality=95)

    # G3 — main shot still
    g = None
    for ext in (".psd", ".png", ".jpg"):
        p = POSE_DIR / f"shot_00000{ext}"
        if p.exists():
            g = Image.open(p)
            break
    if g is None:
        raise FileNotFoundError("shot_00000")
    if g.mode == "RGBA":
        bg = Image.new("RGB", g.size, (232, 221, 197))
        bg.paste(g, mask=g.split()[-1])
        g = bg
    else:
        g = g.convert("RGB")
    label(g, "CHECKPOINT G3 — Main comp still (AE RELENT_Shot06_CorktreeRd_Animated)").save(
        REV / "CHECKPOINT_G3_main_comp_still.jpg", quality=95
    )
    print("assembled C3 D3 E3 G3")


if __name__ == "__main__":
    main()
