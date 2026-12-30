"""Gate 1 r2 evidence for Shots 08, 10, 11, and 12.

BEFORE layers are the layers Gate 1 tested.
AFTER layers are the r2 working copies.
Does not modify locked assets, the first Gate 1 package, or Shots 07 and 09.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
BG = BATCH / "assets" / "layered_approved"
OUT = BATCH / "review" / "gate1_articulation_r2"
BEFORE = OUT / "before_layers"
AFTER = OUT / "corrected_layers"
W, H = 1920, 1080


def load(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    if im.size != (W, H):
        raise SystemExit(f"{path} is {im.size}, expected {(W, H)}")
    return im


def over(dst: Image.Image, src: Image.Image) -> Image.Image:
    return Image.alpha_composite(dst, src)


def stack(layers: list[Image.Image]) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = over(canvas, layer)
    return canvas


def on_color(layer: Image.Image, rgb: tuple[int, int, int]) -> Image.Image:
    base = Image.new("RGBA", (W, H), (*rgb, 255))
    return over(base, layer).convert("RGB")


def rotate_about(im: Image.Image, pivot: tuple[float, float], angle: float) -> Image.Image:
    return im.rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False)


def translate(im: Image.Image, dx: int, dy: int) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(im, (dx, dy), im)
    return canvas


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in ("arialbd.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def label_bar(im: Image.Image, text: str) -> Image.Image:
    rgb = im.convert("RGB")
    bar_h = 40
    out = Image.new("RGB", (rgb.width, rgb.height + bar_h), (18, 18, 18))
    out.paste(rgb, (0, bar_h))
    draw = ImageDraw.Draw(out)
    draw.text((10, 8), text, fill=(240, 230, 200), font=font(20))
    return out


def hstack(images: list[Image.Image], gap: int = 8) -> Image.Image:
    h = max(im.height for im in images)
    w = sum(im.width for im in images) + gap * (len(images) - 1)
    out = Image.new("RGB", (w, h), (12, 12, 12))
    x = 0
    for im in images:
        out.paste(im.convert("RGB"), (x, 0))
        x += im.width + gap
    return out


def vstack(images: list[Image.Image], gap: int = 8) -> Image.Image:
    w = max(im.width for im in images)
    h = sum(im.height for im in images) + gap * (len(images) - 1)
    out = Image.new("RGB", (w, h), (12, 12, 12))
    y = 0
    for im in images:
        out.paste(im.convert("RGB"), (0, y))
        y += im.height + gap
    return out


def fit_width(im: Image.Image, width: int) -> Image.Image:
    if im.width == width:
        return im
    height = max(1, round(im.height * width / im.width))
    return im.resize((width, height), Image.Resampling.LANCZOS)


def alpha_bbox(im: Image.Image, pad: int = 24) -> tuple[int, int, int, int]:
    a = np.array(im)[..., 3]
    ys, xs = np.where(a > 8)
    if len(xs) == 0:
        return (0, 0, W, H)
    return (
        max(0, int(xs.min()) - pad),
        max(0, int(ys.min()) - pad),
        min(W, int(xs.max()) + 1 + pad),
        min(H, int(ys.max()) + 1 + pad),
    )


def save_jpg(im: Image.Image, path: Path, quality: int = 90) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(path, quality=quality)


def save_png(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def joint_strip(frames: list[tuple[str, Image.Image]], box, scale: int = 1) -> Image.Image:
    tiles = []
    for name, im in frames:
        crop = im.convert("RGB").crop(box)
        if scale != 1:
            crop = crop.resize((crop.width * scale, crop.height * scale), Image.NEAREST)
        tiles.append(label_bar(crop, name))
    return hstack(tiles)


def pair(before: Image.Image, after: Image.Image, before_label: str, after_label: str) -> Image.Image:
    return hstack([label_bar(before, before_label), label_bar(after, after_label)])


def parts(folder: Path, shot: str, names: dict[str, str]) -> dict[str, Image.Image]:
    loaded = {key: load(folder / shot / filename) for key, filename in names.items()}
    loaded["bg"] = load(BG / f"{shot}-bg.png")
    return loaded


SHOT08 = {
    "shadow": "shot08-contact-shadow.png",
    "body": "shot08-body.png",
    "carton": "shot08-carton.png",
    "arm": "shot08-raised-arm.png",
    "upper": "shot08-upper-arm.png",
    "forearm": "shot08-forearm-hand.png",
}
SHOT10 = {
    "body": "shot10-body.png",
    "arm": "shot10-scan-arm.png",
    "grip": "shot10-grip-scanner.png",
    "carton": "shot10-carton.png",
}
SHOT11 = {
    "body": "shot11-body.png",
    "head": "shot11-head-support.png",
}
SHOT12 = {
    "shadow": "shot12-contact-shadow.png",
    "far": "shot12-leg-far.png",
    "cross": "shot12-leg-crossing.png",
    "torso": "shot12-torso.png",
}


def rest08(s, arm=None, carton=None):
    return stack([s["shadow"], s["body"], carton or s["carton"], arm or s["arm"]])


def rest08_alt(s, forearm=None):
    return stack([s["shadow"], s["body"], s["carton"], s["upper"], forearm or s["forearm"]])


def rest10(s, arm=None):
    return stack([s["carton"], s["body"], arm or s["arm"]])


def rest11(s, head=None):
    return stack([s["body"], head or s["head"]])


def rest12(s, far=None, cross=None):
    return stack([s["shadow"], far or s["far"], cross or s["cross"], s["torso"]])


def write_rest(shot: str, before_rest: Image.Image, after_rest: Image.Image, bg: Image.Image, title: str, crop_w: int) -> None:
    d = OUT / shot
    before_bg = over(bg, before_rest)
    after_bg = over(bg, after_rest)
    save_png(before_bg, d / "before_rest_on_bg.png")
    save_png(after_bg, d / "after_rest_on_bg.png")
    box_b = alpha_bbox(before_rest, pad=28)
    box_a = alpha_bbox(after_rest, pad=28)
    box = (
        min(box_b[0], box_a[0]),
        min(box_b[1], box_a[1]),
        max(box_b[2], box_a[2]),
        max(box_b[3], box_a[3]),
    )
    before_crop = fit_width(before_bg.convert("RGB").crop(box), crop_w)
    after_crop = fit_width(after_bg.convert("RGB").crop(box), crop_w)
    before_mag = fit_width(on_color(before_rest, (255, 0, 255)).crop(box), crop_w)
    after_mag = fit_width(on_color(after_rest, (255, 0, 255)).crop(box), crop_w)
    save_jpg(pair(before_crop, after_crop, f"{title} BEFORE rest on approved background", f"{title} AFTER rest on approved background"), d / "compare_rest_on_bg.jpg")
    save_jpg(pair(before_mag, after_mag, f"{title} BEFORE magenta reassembly", f"{title} AFTER magenta reassembly"), d / "compare_magenta.jpg")
    save_jpg(label_bar(after_crop, f"{title} AFTER rest on approved background"), d / "after_rest_on_bg_crop.jpg")
    save_jpg(label_bar(after_mag, f"{title} AFTER magenta reassembly"), d / "after_rest_reassemble_magenta.jpg")


def build_08() -> Image.Image:
    b = parts(BEFORE, "shot08", SHOT08)
    a = parts(AFTER, "shot08", SHOT08)
    write_rest("shot08", rest08(b), rest08(a), a["bg"], "Shot 08", 1100)
    shoulder = (1002, 292)
    elbow = (1052, 250)
    wrist = (1122, 188)
    d = OUT / "shot08"

    def shoulder_frames(s, prefix: str):
        return [
            (f"{prefix} rest", over(s["bg"], rest08(s))),
            (f"{prefix} shoulder -6", over(s["bg"], rest08(s, arm=rotate_about(s["arm"], shoulder, -6)))),
            (f"{prefix} shoulder +6", over(s["bg"], rest08(s, arm=rotate_about(s["arm"], shoulder, 6)))),
        ]

    def shoulder_mag(s, prefix: str):
        return [
            (f"{prefix} rest magenta", on_color(rest08(s), (255, 0, 255))),
            (f"{prefix} shoulder +6 magenta", on_color(rest08(s, arm=rotate_about(s["arm"], shoulder, 6)), (255, 0, 255))),
            (f"{prefix} shoulder -6 magenta", on_color(rest08(s, arm=rotate_about(s["arm"], shoulder, -6)), (255, 0, 255))),
        ]

    save_jpg(joint_strip(shoulder_frames(b, "BEFORE"), (940, 230, 1140, 420), 3), d / "before_joint_shoulder_strip.jpg")
    save_jpg(joint_strip(shoulder_frames(a, "AFTER"), (940, 230, 1140, 420), 3), d / "joint_shoulder_strip.jpg")
    save_jpg(joint_strip(shoulder_mag(b, "BEFORE"), (940, 230, 1140, 420), 3), d / "before_joint_shoulder_magenta.jpg")
    save_jpg(joint_strip(shoulder_mag(a, "AFTER"), (940, 230, 1140, 420), 3), d / "joint_shoulder_magenta.jpg")

    alt = [
        ("AFTER elbow rest", over(a["bg"], rest08_alt(a))),
        ("AFTER elbow -8", over(a["bg"], rest08_alt(a, forearm=rotate_about(a["forearm"], elbow, -8)))),
        ("AFTER elbow +8", over(a["bg"], rest08_alt(a, forearm=rotate_about(a["forearm"], elbow, 8)))),
    ]
    save_jpg(joint_strip(alt, (1000, 140, 1220, 360), 2), d / "joint_elbow_alt_strip.jpg")
    save_jpg(joint_strip([
        ("AFTER elbow rest magenta", on_color(rest08_alt(a), (255, 0, 255))),
        ("AFTER elbow -8 magenta", on_color(rest08_alt(a, forearm=rotate_about(a["forearm"], elbow, -8)), (255, 0, 255))),
        ("AFTER elbow +8 magenta", on_color(rest08_alt(a, forearm=rotate_about(a["forearm"], elbow, 8)), (255, 0, 255))),
    ], (1018, 214, 1110, 306), 4), d / "joint_elbow_alt_magenta.jpg")
    save_jpg(joint_strip([
        ("AFTER wrist rest", over(a["bg"], rest08_alt(a))),
        ("AFTER wrist -8", over(a["bg"], rest08_alt(a, forearm=rotate_about(a["forearm"], wrist, -8)))),
        ("AFTER wrist +8", over(a["bg"], rest08_alt(a, forearm=rotate_about(a["forearm"], wrist, 8)))),
    ], (1060, 90, 1240, 280), 3), d / "joint_wrist_strip.jpg")
    save_jpg(joint_strip([
        ("AFTER rest reach", over(a["bg"], rest08(a))),
        ("AFTER arm+carton nudge", over(a["bg"], rest08(a, arm=translate(a["arm"], 10, -8), carton=translate(a["carton"], 10, -8)))),
    ], (1080, 20, 1400, 280), 2), d / "joint_prop_reach_strip.jpg")
    return fit_width(Image.open(d / "after_rest_on_bg_crop.jpg").convert("RGB"), 640)


def build_10() -> Image.Image:
    b = parts(BEFORE, "shot10", SHOT10)
    a = parts(AFTER, "shot10", SHOT10)
    write_rest("shot10", rest10(b), rest10(a), a["bg"], "Shot 10", 1200)
    shoulder = (568, 448)
    wrist = (948, 618)
    d = OUT / "shot10"

    def shoulder_frames(s, prefix: str):
        return [
            (f"{prefix} rest", over(s["bg"], rest10(s))),
            (f"{prefix} shoulder -5", over(s["bg"], rest10(s, arm=rotate_about(s["arm"], shoulder, -5)))),
            (f"{prefix} shoulder +5", over(s["bg"], rest10(s, arm=rotate_about(s["arm"], shoulder, 5)))),
        ]

    def shoulder_mag(s, prefix: str):
        return [
            (f"{prefix} rest magenta", on_color(rest10(s), (255, 0, 255))),
            (f"{prefix} shoulder +5 magenta", on_color(rest10(s, arm=rotate_about(s["arm"], shoulder, 5)), (255, 0, 255))),
            (f"{prefix} shoulder -5 magenta", on_color(rest10(s, arm=rotate_about(s["arm"], shoulder, -5)), (255, 0, 255))),
        ]

    save_jpg(joint_strip(shoulder_frames(b, "BEFORE"), (500, 400, 760, 640), 2), d / "before_joint_shoulder_strip.jpg")
    save_jpg(joint_strip(shoulder_frames(a, "AFTER"), (500, 400, 760, 640), 2), d / "joint_shoulder_strip.jpg")
    save_jpg(joint_strip(shoulder_mag(b, "BEFORE"), (500, 400, 760, 640), 2), d / "before_joint_shoulder_magenta.jpg")
    save_jpg(joint_strip(shoulder_mag(a, "AFTER"), (500, 400, 760, 640), 2), d / "joint_shoulder_magenta.jpg")

    arm_wo = np.array(a["arm"]).copy()
    grip_a = np.array(a["grip"])[..., 3] > 8
    arm_wo[grip_a, 3] = 0
    arm_wo_im = Image.fromarray(arm_wo, "RGBA")
    save_jpg(joint_strip([
        ("AFTER wrist rest alt", over(a["bg"], stack([a["carton"], a["body"], arm_wo_im, a["grip"]]))),
        ("AFTER wrist -6", over(a["bg"], stack([a["carton"], a["body"], arm_wo_im, rotate_about(a["grip"], wrist, -6)]))),
        ("AFTER wrist +6", over(a["bg"], stack([a["carton"], a["body"], arm_wo_im, rotate_about(a["grip"], wrist, 6)]))),
    ], (900, 560, 1180, 780), 2), d / "joint_wrist_alt_strip.jpg")
    save_jpg(joint_strip([
        ("AFTER carton static, arm rest", over(a["bg"], rest10(a))),
        ("AFTER carton static, arm +5", over(a["bg"], rest10(a, arm=rotate_about(a["arm"], shoulder, 5)))),
    ], (700, 520, 1500, 900)), d / "joint_prop_scan_strip.jpg")
    return fit_width(Image.open(d / "after_rest_on_bg_crop.jpg").convert("RGB"), 640)


def build_11() -> Image.Image:
    b = parts(BEFORE, "shot11", SHOT11)
    a = parts(AFTER, "shot11", SHOT11)
    write_rest("shot11", rest11(b), rest11(a), a["bg"], "Shot 11", 1100)
    neck = (848, 642)
    d = OUT / "shot11"

    def head_frames(s, prefix: str):
        return [
            (f"{prefix} rest", over(s["bg"], rest11(s))),
            (f"{prefix} head -3", over(s["bg"], rest11(s, head=rotate_about(s["head"], neck, -3)))),
            (f"{prefix} head +3", over(s["bg"], rest11(s, head=rotate_about(s["head"], neck, 3)))),
        ]

    def head_mag(s, prefix: str):
        return [
            (f"{prefix} rest magenta", on_color(rest11(s), (255, 0, 255))),
            (f"{prefix} head +3 magenta", on_color(rest11(s, head=rotate_about(s["head"], neck, 3)), (255, 0, 255))),
            (f"{prefix} head -3 magenta", on_color(rest11(s, head=rotate_about(s["head"], neck, -3)), (255, 0, 255))),
        ]

    save_jpg(joint_strip(head_frames(b, "BEFORE"), (560, 400, 1000, 780), 2), d / "before_joint_head_strip.jpg")
    save_jpg(joint_strip(head_frames(a, "AFTER"), (560, 400, 1000, 780), 2), d / "joint_head_strip.jpg")
    save_jpg(joint_strip(head_mag(b, "BEFORE"), (560, 480, 980, 760), 2), d / "before_joint_head_magenta.jpg")
    save_jpg(joint_strip(head_mag(a, "AFTER"), (560, 480, 980, 760), 2), d / "joint_head_magenta.jpg")
    return fit_width(Image.open(d / "after_rest_on_bg_crop.jpg").convert("RGB"), 640)


def build_12() -> Image.Image:
    b = parts(BEFORE, "shot12", SHOT12)
    a = parts(AFTER, "shot12", SHOT12)
    write_rest("shot12", rest12(b), rest12(a), a["bg"], "Shot 12", 900)
    hip_far = (652, 582)
    hip_cross = (548, 582)
    d = OUT / "shot12"

    def leg_frames(s, prefix: str):
        return [
            (f"{prefix} rest", over(s["bg"], rest12(s))),
            (f"{prefix} far -4", over(s["bg"], rest12(s, far=rotate_about(s["far"], hip_far, -4)))),
            (f"{prefix} far +4", over(s["bg"], rest12(s, far=rotate_about(s["far"], hip_far, 4)))),
            (f"{prefix} cross -4", over(s["bg"], rest12(s, cross=rotate_about(s["cross"], hip_cross, -4)))),
            (f"{prefix} cross +4", over(s["bg"], rest12(s, cross=rotate_about(s["cross"], hip_cross, 4)))),
        ]

    def leg_mag(s, prefix: str):
        return [
            (f"{prefix} rest magenta", on_color(rest12(s), (255, 0, 255))),
            (f"{prefix} far +4 magenta", on_color(rest12(s, far=rotate_about(s["far"], hip_far, 4)), (255, 0, 255))),
            (f"{prefix} cross +4 magenta", on_color(rest12(s, cross=rotate_about(s["cross"], hip_cross, 4)), (255, 0, 255))),
        ]

    save_jpg(joint_strip(leg_frames(b, "BEFORE"), (500, 530, 740, 720), 3), d / "before_joint_legs_strip.jpg")
    save_jpg(joint_strip(leg_frames(a, "AFTER"), (500, 530, 740, 720), 3), d / "joint_legs_strip.jpg")
    save_jpg(joint_strip(leg_mag(b, "BEFORE"), (500, 530, 740, 720), 3), d / "before_joint_legs_magenta.jpg")
    save_jpg(joint_strip(leg_mag(a, "AFTER"), (500, 530, 740, 720), 3), d / "joint_legs_magenta.jpg")
    save_jpg(joint_strip([
        ("BEFORE rest feet/shadow", over(b["bg"], rest12(b))),
        ("BEFORE legs step, shadow hold", over(b["bg"], rest12(b, far=rotate_about(b["far"], hip_far, 3), cross=rotate_about(b["cross"], hip_cross, -3)))),
    ], (380, 900, 820, 1040), 3), d / "before_joint_feet_shadow_strip.jpg")
    save_jpg(joint_strip([
        ("AFTER rest feet/shadow", over(a["bg"], rest12(a))),
        ("AFTER legs step, shadow hold", over(a["bg"], rest12(a, far=rotate_about(a["far"], hip_far, 3), cross=rotate_about(a["cross"], hip_cross, -3)))),
    ], (380, 900, 820, 1040), 3), d / "joint_feet_shadow_strip.jpg")
    # Edge close-ups: trousers, wrists, shoes on magenta and white.
    save_jpg(hstack([
        label_bar(on_color(rest12(b), (255, 0, 255)).crop((500, 560, 800, 980)).resize((600, 840), Image.NEAREST), "BEFORE trousers magenta"),
        label_bar(on_color(rest12(a), (255, 0, 255)).crop((500, 560, 800, 980)).resize((600, 840), Image.NEAREST), "AFTER trousers magenta"),
    ]), d / "compare_trouser_edges.jpg")
    save_jpg(hstack([
        label_bar(on_color(rest12(b), (255, 255, 255)).crop((430, 500, 820, 680)).resize((780, 360), Image.NEAREST), "BEFORE wrists white"),
        label_bar(on_color(rest12(a), (255, 255, 255)).crop((430, 500, 820, 680)).resize((780, 360), Image.NEAREST), "AFTER wrists white"),
    ]), d / "compare_wrist_edges.jpg")
    save_jpg(hstack([
        label_bar(on_color(rest12(b), (255, 255, 255)).crop((380, 900, 820, 1040)).resize((880, 280), Image.NEAREST), "BEFORE shoes white"),
        label_bar(on_color(rest12(a), (255, 255, 255)).crop((380, 900, 820, 1040)).resize((880, 280), Image.NEAREST), "AFTER shoes white"),
    ]), d / "compare_shoe_edges.jpg")
    return fit_width(Image.open(d / "after_rest_on_bg_crop.jpg").convert("RGB"), 640)


def main() -> None:
    tiles = [build_08(), build_10(), build_11(), build_12()]
    row1 = hstack(tiles[:2])
    row2 = hstack(tiles[2:])
    save_jpg(vstack([row1, row2]), OUT / "GATE1_R2_after_rest_contact_sheet.jpg", quality=88)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
