"""Quick after-correction QA crops for shots 08, 10, 11, 12."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
OUT = BATCH / "review" / "gate1_articulation_r2"
BEFORE = OUT / "before_layers"
CORR = OUT / "corrected_layers"
QA = OUT / "_qa_after"
BG = BATCH / "assets" / "layered_approved"
W, H = 1920, 1080
QA.mkdir(parents=True, exist_ok=True)


def load(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA"))


def stack(layers: list[np.ndarray]) -> np.ndarray:
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = Image.alpha_composite(canvas, Image.fromarray(layer, "RGBA"))
    return np.array(canvas)


def on_color(arr: np.ndarray, rgb) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), (*rgb, 255))
    return Image.alpha_composite(canvas, Image.fromarray(arr, "RGBA")).convert("RGB")


def rotate(a: np.ndarray, pivot, angle: float) -> np.ndarray:
    im = Image.fromarray(a, "RGBA").rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False)
    return np.array(im)


def save_crop(im: Image.Image, box, name: str, scale: int = 3) -> None:
    crop = im.crop(box)
    if scale != 1:
        crop = crop.resize((crop.width * scale, crop.height * scale), Image.NEAREST)
    crop.save(QA / name)


def cream(a: np.ndarray, thr: int = 150) -> np.ndarray:
    return (a[..., 3] > 40) & (a[..., :3].astype(np.int16).min(axis=2) > thr)


def main() -> None:
    # Shot 08
    b_body = load(BEFORE / "shot08" / "shot08-body.png")
    a_body = load(CORR / "shot08" / "shot08-body.png")
    arm = load(CORR / "shot08" / "shot08-raised-arm.png")
    carton = load(CORR / "shot08" / "shot08-carton.png")
    upper = load(CORR / "shot08" / "shot08-upper-arm.png")
    forearm = load(CORR / "shot08" / "shot08-forearm-hand.png")
    print(
        "08 cream overlap body-arm before/after",
        int((cream(b_body) & cream(arm)).sum()),
        int((cream(a_body) & cream(arm)).sum()),
    )
    print(
        "08 cream overlap upper-forearm after",
        int((cream(upper) & cream(forearm)).sum()),
    )
    for tag, body, arm_im, prefix in (
        ("before", b_body, load(BEFORE / "shot08" / "shot08-raised-arm.png"), "08b"),
        ("after", a_body, arm, "08a"),
    ):
        rest = stack([body, carton, arm_im])
        plus = stack([body, carton, rotate(arm_im, (1002, 292), 6)])
        minus = stack([body, carton, rotate(arm_im, (1002, 292), -6)])
        box = (900, 220, 1120, 420)
        save_crop(on_color(rest, (255, 0, 255)), box, f"{prefix}_rest.png")
        save_crop(on_color(plus, (255, 0, 255)), box, f"{prefix}_plus6.png")
        save_crop(on_color(minus, (255, 0, 255)), box, f"{prefix}_minus6.png")
    save_crop(on_color(a_body, (255, 0, 255)), (900, 220, 1120, 420), "08a_body.png")
    alt = stack([a_body, carton, upper, rotate(forearm, (1052, 250), 8)])
    save_crop(on_color(alt, (255, 0, 255)), (1000, 140, 1220, 360), "08a_elbow_plus8.png", 2)

    # Shot 10
    b10 = load(BEFORE / "shot10" / "shot10-body.png")
    a10 = load(CORR / "shot10" / "shot10-body.png")
    barm = load(BEFORE / "shot10" / "shot10-scan-arm.png")
    aarm = load(CORR / "shot10" / "shot10-scan-arm.png")
    carton10 = load(CORR / "shot10" / "shot10-carton.png")
    box = (470, 390, 700, 560)
    for prefix, body, arm_im in (("10b", b10, barm), ("10a", a10, aarm)):
        rest = stack([carton10, body, arm_im])
        plus = stack([carton10, body, rotate(arm_im, (568, 448), 5)])
        minus = stack([carton10, body, rotate(arm_im, (568, 448), -5)])
        save_crop(on_color(rest, (255, 0, 255)), box, f"{prefix}_rest.png")
        save_crop(on_color(plus, (255, 0, 255)), box, f"{prefix}_plus5.png")
        save_crop(on_color(minus, (255, 0, 255)), box, f"{prefix}_minus5.png")
        print(prefix, "rest holes empty-in-char", int(((stack([body, arm_im])[..., 3] < 24)).sum()))
    save_crop(on_color(a10, (255, 0, 255)), box, "10a_body.png")
    save_crop(on_color(aarm, (255, 0, 255)), box, "10a_arm.png")
    print(
        "10 cream overlap before/after",
        int((cream(b10) & cream(barm)).sum()),
        int((cream(a10) & cream(aarm)).sum()),
    )

    # Shot 11
    bbody = load(BEFORE / "shot11" / "shot11-body.png")
    ahead = load(CORR / "shot11" / "shot11-head-support.png")
    abody = load(CORR / "shot11" / "shot11-body.png")
    bhead = load(BEFORE / "shot11" / "shot11-head-support.png")
    box_c = (640, 560, 920, 740)
    box_h = (600, 500, 820, 700)
    for prefix, body, head in (("11b", bbody, bhead), ("11a", abody, ahead)):
        rest = stack([body, head])
        plus = stack([body, rotate(head, (848, 642), 3)])
        minus = stack([body, rotate(head, (848, 642), -3)])
        save_crop(on_color(rest, (255, 0, 255)), box_c, f"{prefix}_rest_collar.png")
        save_crop(on_color(plus, (255, 0, 255)), box_c, f"{prefix}_plus3_collar.png")
        save_crop(on_color(minus, (255, 0, 255)), box_c, f"{prefix}_minus3_collar.png")
        save_crop(on_color(plus, (255, 0, 255)), box_h, f"{prefix}_plus3_hair.png")
        save_crop(on_color(minus, (255, 0, 255)), box_h, f"{prefix}_minus3_hair.png")
        save_crop(on_color(rest, (255, 0, 255)), (560, 400, 1000, 780), f"{prefix}_rest.png", 2)
    save_crop(on_color(abody, (255, 0, 255)), box_c, "11a_body.png")
    save_crop(on_color(ahead, (255, 0, 255)), box_c, "11a_head.png")
    print(
        "11 cream overlap before/after",
        int((cream(bbody) & cream(bhead)).sum()),
        int((cream(abody) & cream(ahead)).sum()),
    )

    # Shot 12
    bg = load(BG / "shot12-bg.png")
    names = [
        "shot12-contact-shadow.png",
        "shot12-leg-far.png",
        "shot12-leg-crossing.png",
        "shot12-torso.png",
    ]
    before = [load(BEFORE / "shot12" / n) for n in names]
    after = [load(CORR / "shot12" / n) for n in names]
    rest_b = stack(before)
    rest_a = stack(after)
    onbg_b = Image.alpha_composite(Image.fromarray(bg, "RGBA"), Image.fromarray(rest_b, "RGBA")).convert("RGB")
    onbg_a = Image.alpha_composite(Image.fromarray(bg, "RGBA"), Image.fromarray(rest_a, "RGBA")).convert("RGB")
    save_crop(on_color(rest_b, (255, 0, 255)), (500, 520, 760, 760), "12b_hips.png")
    save_crop(on_color(rest_a, (255, 0, 255)), (500, 520, 760, 760), "12a_hips.png")
    save_crop(on_color(rest_b, (255, 255, 255)), (430, 860, 780, 1040), "12b_shoes.png", 2)
    save_crop(on_color(rest_a, (255, 255, 255)), (430, 860, 780, 1040), "12a_shoes.png", 2)
    save_crop(on_color(rest_b, (255, 0, 255)), (430, 860, 780, 1040), "12b_shoes_mag.png", 2)
    save_crop(on_color(rest_a, (255, 0, 255)), (430, 860, 780, 1040), "12a_shoes_mag.png", 2)
    save_crop(onbg_b, (430, 860, 780, 1040), "12b_shoes_bg.png", 2)
    save_crop(onbg_a, (430, 860, 780, 1040), "12a_shoes_bg.png", 2)
    save_crop(on_color(rest_a, (255, 0, 255)), (430, 430, 760, 620), "12a_wrists.png")
    save_crop(on_color(after[3], (255, 255, 255)), (430, 430, 760, 620), "12a_torso_wrists.png")
    save_crop(on_color(after[1], (255, 255, 255)), (500, 700, 720, 980), "12a_farleg.png", 2)
    save_crop(on_color(after[2], (255, 255, 255)), (430, 700, 700, 1000), "12a_crossleg.png", 2)
    far_plus = stack([after[0], rotate(after[1], (652, 582), 4), after[2], after[3]])
    cross_plus = stack([after[0], after[1], rotate(after[2], (548, 582), 4), after[3]])
    save_crop(on_color(far_plus, (255, 0, 255)), (500, 520, 760, 760), "12a_far_plus4.png")
    save_crop(on_color(cross_plus, (255, 0, 255)), (500, 520, 760, 760), "12a_cross_plus4.png")

    def contam_count(layer, bg_arr):
        vis = layer[..., 3] > 8
        rgb = layer[..., :3].astype(np.int16)
        cream_m = rgb.min(axis=2) > 140
        near_black = rgb.max(axis=2) < 48
        gray = (np.abs(rgb[..., 0] - rgb[..., 1]) < 28) & (np.abs(rgb[..., 1] - rgb[..., 2]) < 28)
        mid = (rgb.max(axis=2) >= 48) & (rgb.max(axis=2) < 170)
        dist = np.abs(rgb - bg_arr[..., :3].astype(np.int16)).sum(axis=2)
        return int((vis & ~cream_m & ~near_black & ((gray & mid) | (dist < 80))).sum())

    for n, b, a in zip(names[1:], before[1:], after[1:]):
        print("12", n, "contam before/after", contam_count(b, bg), contam_count(a, bg))
    print("wrote", QA)


if __name__ == "__main__":
    main()
