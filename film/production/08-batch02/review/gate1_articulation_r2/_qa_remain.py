"""Tight crops and leftover-pixel maps for remaining r2 checks."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
OUT = BATCH / "review" / "gate1_articulation_r2"
BEFORE = OUT / "before_layers"
CORR = OUT / "corrected_layers"
QA = OUT / "_qa_remain"
PKG = BATCH / "assets" / "layered_repaired_chatgpt" / "RELENT_Batch02_Repaired_Review"
BG = BATCH / "assets" / "layered_approved"
W, H = 1920, 1080
QA.mkdir(parents=True, exist_ok=True)


def load(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA"))


def stack(layers):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = Image.alpha_composite(canvas, Image.fromarray(layer, "RGBA"))
    return np.array(canvas)


def rotate(a, pivot, angle):
    return np.array(
        Image.fromarray(a, "RGBA").rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False)
    )


def on_color(arr, rgb):
    canvas = Image.new("RGBA", (W, H), (*rgb, 255))
    return Image.alpha_composite(canvas, Image.fromarray(arr, "RGBA")).convert("RGB")


def save_crop(im, box, name, scale=4):
    crop = im.crop(box)
    crop = crop.resize((crop.width * scale, crop.height * scale), Image.NEAREST)
    crop.save(QA / name)


def main():
    # Shot 10 tight collar
    body = load(CORR / "shot10" / "shot10-body.png")
    arm = load(CORR / "shot10" / "shot10-scan-arm.png")
    bbody = load(BEFORE / "shot10" / "shot10-body.png")
    barm = load(BEFORE / "shot10" / "shot10-scan-arm.png")
    carton = load(CORR / "shot10" / "shot10-carton.png")
    box = (500, 400, 640, 500)
    for prefix, bd, ar in (("10b", bbody, barm), ("10a", body, arm)):
        save_crop(on_color(stack([carton, bd, ar]), (255, 0, 255)), box, f"{prefix}_rest_tight.png", 5)
        save_crop(on_color(stack([carton, bd, rotate(ar, (568, 448), 5)]), (255, 0, 255)), box, f"{prefix}_plus5_tight.png", 5)
        save_crop(on_color(stack([carton, bd, rotate(ar, (568, 448), -5)]), (255, 0, 255)), (560, 480, 700, 620), f"{prefix}_minus5_sleeve.png", 4)

    # mark remaining body cream near arm
    cream = (body[..., 3] > 24) & (body[..., :3].astype(np.int16).min(axis=2) > 120)
    arm_m = arm[..., 3] > 20
    near = cream & arm_m
    vis = on_color(body, (255, 0, 255))
    draw = ImageDraw.Draw(vis)
    ys, xs = np.where(near)
    print("10 cream overlap px", len(xs))
    if len(xs):
        print("10 overlap bbox", int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
        save_crop(vis, (int(xs.min()) - 20, int(ys.min()) - 20, int(xs.max()) + 20, int(ys.max()) + 20), "10a_overlap_body.png", 4)

    # Shot 11 remaining body cream in collar box
    body11 = load(CORR / "shot11" / "shot11-body.png")
    head = load(CORR / "shot11" / "shot11-head-support.png")
    b11 = load(BEFORE / "shot11" / "shot11-body.png")
    cream11 = (body11[..., 3] > 24) & (body11[..., :3].astype(np.int16).min(axis=2) > 120)
    boxc = (640, 600, 920, 760)
    ys, xs = np.where(cream11[600:760, 640:920])
    print("11 after body cream collar box", len(xs))
    if len(xs):
        print("11 cream bbox", int(xs.min() + 640), int(ys.min() + 600), int(xs.max() + 640), int(ys.max() + 600))
    save_crop(on_color(body11, (255, 0, 255)), boxc, "11a_body_collar.png", 3)
    save_crop(on_color(b11, (255, 0, 255)), boxc, "11b_body_collar.png", 3)
    save_crop(on_color(stack([body11, rotate(head, (848, 642), 3)]), (255, 0, 255)), (700, 600, 900, 740), "11a_plus3_collar_tight.png", 4)
    save_crop(on_color(stack([b11, rotate(load(BEFORE / "shot11" / "shot11-head-support.png"), (848, 642), 3)]), (255, 0, 255)), (700, 600, 900, 740), "11b_plus3_collar_tight.png", 4)
    save_crop(on_color(stack([body11, rotate(head, (848, 642), -3)]), (255, 0, 255)), (700, 600, 900, 740), "11a_minus3_collar_tight.png", 4)
    save_crop(on_color(stack([body11, rotate(head, (848, 642), -3)]), (255, 0, 255)), (600, 500, 820, 680), "11a_minus3_hair_tight.png", 3)
    save_crop(on_color(stack([b11, rotate(load(BEFORE / "shot11" / "shot11-head-support.png"), (848, 642), -3)]), (255, 0, 255)), (600, 500, 820, 680), "11b_minus3_hair_tight.png", 3)

    # cuff region
    save_crop(on_color(stack([body11, head]), (255, 0, 255)), (820, 680, 980, 820), "11a_rest_cuff.png", 4)
    save_crop(on_color(stack([body11, rotate(head, (848, 642), -3)]), (255, 0, 255)), (820, 680, 980, 820), "11a_minus3_cuff.png", 4)
    bhead = load(BEFORE / "shot11" / "shot11-head-support.png")
    save_crop(on_color(stack([b11, rotate(bhead, (848, 642), -3)]), (255, 0, 255)), (820, 680, 980, 820), "11b_minus3_cuff.png", 4)

    # Shot 12 before/after white edges
    bg = load(BG / "shot12-bg.png")
    names = ["shot12-contact-shadow.png", "shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"]
    before = stack([load(BEFORE / "shot12" / n) for n in names])
    after = stack([load(CORR / "shot12" / n) for n in names])
    save_crop(on_color(before, (255, 255, 255)), (400, 900, 820, 1040), "12b_shoes_white.png", 3)
    save_crop(on_color(after, (255, 255, 255)), (400, 900, 820, 1040), "12a_shoes_white.png", 3)
    save_crop(on_color(before, (255, 255, 255)), (430, 430, 560, 620), "12b_left_wrist.png", 3)
    save_crop(on_color(after, (255, 255, 255)), (430, 430, 560, 620), "12a_left_wrist.png", 3)
    save_crop(on_color(before, (255, 255, 255)), (680, 480, 800, 640), "12b_right_wrist.png", 3)
    save_crop(on_color(after, (255, 255, 255)), (680, 480, 800, 640), "12a_right_wrist.png", 3)
    save_crop(on_color(before, (255, 255, 255)), (500, 560, 640, 760), "12b_far_edge.png", 3)
    save_crop(on_color(after, (255, 255, 255)), (500, 560, 640, 760), "12a_far_edge.png", 3)
    onbg_b = Image.alpha_composite(Image.fromarray(bg, "RGBA"), Image.fromarray(before, "RGBA")).convert("RGB")
    onbg_a = Image.alpha_composite(Image.fromarray(bg, "RGBA"), Image.fromarray(after, "RGBA")).convert("RGB")
    onbg_a.resize((960, 540), Image.LANCZOS).save(QA / "12a_rest_on_bg.jpg", quality=90)
    onbg_b.resize((960, 540), Image.LANCZOS).save(QA / "12b_rest_on_bg.jpg", quality=90)

    # compare after rest to clean character coverage
    clean = load(PKG / "01_clean_poses" / "shot12-character.png")
    missing = (clean[..., 3] > 40) & (after[..., 3] < 24)
    print("12 clean pixels missing after", int(missing.sum()), "before", int(((clean[..., 3] > 40) & (before[..., 3] < 24)).sum()))
    extra = (after[..., 3] > 40) & (clean[..., 3] < 24)
    print("12 extra vs clean after", int(extra.sum()), "before", int(((before[..., 3] > 40) & (clean[..., 3] < 24)).sum()))

    # shot 08 body leftover cream map
    body8 = load(CORR / "shot08" / "shot08-body.png")
    save_crop(on_color(body8, (255, 0, 255)), (900, 250, 1040, 430), "08a_body_tight.png", 4)
    rest8 = stack([
        load(CORR / "shot08" / "shot08-body.png"),
        load(CORR / "shot08" / "shot08-carton.png"),
        load(CORR / "shot08" / "shot08-raised-arm.png"),
    ])
    bg8 = load(BG / "shot08-bg.png")
    Image.alpha_composite(Image.fromarray(bg8, "RGBA"), Image.fromarray(rest8, "RGBA")).convert("RGB").resize((960, 540), Image.LANCZOS).save(QA / "08a_rest_on_bg.jpg", quality=90)

    print("wrote", QA)


if __name__ == "__main__":
    main()
