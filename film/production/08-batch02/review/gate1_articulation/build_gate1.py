"""Gate 1 articulation proofs for RELENT Batch 02, Shots 07-12.

Reads the ChatGPT repaired package and locked approved backgrounds.
Writes review proofs only. Does not modify locked assets, plates, or the AEP.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
PKG = BATCH / "assets" / "layered_repaired_chatgpt" / "RELENT_Batch02_Repaired_Review"
BG = BATCH / "assets" / "layered_approved"
OUT = BATCH / "review" / "gate1_articulation"
CORR = OUT / "corrected_layers"
W, H = 1920, 1080

CLEAN = PKG / "01_clean_poses"
PARTS = PKG / "02_articulation_candidates"


def load_part(shot: str, name: str) -> Image.Image:
    corrected = CORR / shot / name
    if corrected.exists():
        return load_rgba(corrected)
    return load_rgba(PARTS / shot / name)


def load_rgba(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    if im.size != (W, H):
        raise SystemExit(f"{path} is {im.size}, expected {(W, H)}")
    return im


def arr(im: Image.Image) -> np.ndarray:
    return np.array(im)


def over(dst: Image.Image, src: Image.Image) -> Image.Image:
    return Image.alpha_composite(dst, src)


def solid(color: tuple[int, int, int, int]) -> Image.Image:
    return Image.new("RGBA", (W, H), color)


def on_color(layer: Image.Image, rgb: tuple[int, int, int]) -> Image.Image:
    return over(solid((*rgb, 255)), layer).convert("RGB")


def alpha_bbox(im: Image.Image, thr: int = 8, pad: int = 24) -> tuple[int, int, int, int]:
    a = arr(im)[..., 3]
    ys, xs = np.where(a > thr)
    if len(xs) == 0:
        return (0, 0, W, H)
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(W, int(xs.max()) + 1 + pad)
    y1 = min(H, int(ys.max()) + 1 + pad)
    return (x0, y0, x1, y1)


def crop_rgb(im: Image.Image, box, scale: int = 1) -> Image.Image:
    c = im.crop(box)
    if scale != 1:
        c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
    return c.convert("RGB") if c.mode != "RGB" else c


def enclosed_holes(im: Image.Image, thr: int = 8) -> int:
    mask = arr(im)[..., 3] > thr
    if not mask.any():
        return 0
    filled = ndimage.binary_fill_holes(mask)
    return int((filled & ~mask).sum())


def fringe_stats(im: Image.Image) -> dict:
    a = arr(im)
    alpha = a[..., 3]
    rgb = a[..., :3].astype(np.int16)
    edge = (alpha > 8) & (alpha < 250)
    semi = int(edge.sum())
    # pale fringe: semi-transparent near-white pixels
    pale = edge & (rgb.min(axis=2) > 210)
    # dark fringe on semi pixels is normal for black line art; count very light fringe
    return {"semi_px": semi, "pale_fringe_px": int(pale.sum())}


def stack(layers: list[Image.Image]) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = over(canvas, layer)
    return canvas


def rotate_about(im: Image.Image, pivot: tuple[float, float], angle: float) -> Image.Image:
    return im.rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False)


def translate(im: Image.Image, dx: int, dy: int) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(im, (dx, dy), im)
    return canvas


def label_bar(im: Image.Image, text: str) -> Image.Image:
    rgb = im.convert("RGB")
    bar_h = 36
    out = Image.new("RGB", (rgb.width, rgb.height + bar_h), (18, 18, 18))
    out.paste(rgb, (0, bar_h))
    draw = ImageDraw.Draw(out)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    draw.text((10, 8), text, fill=(240, 230, 200), font=font)
    return out


def hstack(images: list[Image.Image], gap: int = 8, bg=(12, 12, 12)) -> Image.Image:
    h = max(im.height for im in images)
    w = sum(im.width for im in images) + gap * (len(images) - 1)
    out = Image.new("RGB", (w, h), bg)
    x = 0
    for im in images:
        out.paste(im.convert("RGB"), (x, 0))
        x += im.width + gap
    return out


def vstack(images: list[Image.Image], gap: int = 8, bg=(12, 12, 12)) -> Image.Image:
    w = max(im.width for im in images)
    h = sum(im.height for im in images) + gap * (len(images) - 1)
    out = Image.new("RGB", (w, h), bg)
    y = 0
    for im in images:
        out.paste(im.convert("RGB"), (0, y))
        y += im.height + gap
    return out


def fit_width(im: Image.Image, width: int) -> Image.Image:
    if im.width == width:
        return im
    h = max(1, int(round(im.height * width / im.width)))
    return im.resize((width, h), Image.LANCZOS)


def overlap_pivot(parent: Image.Image, child: Image.Image, dilate: int = 10, y_max: int | None = None) -> tuple[int, int]:
    pa = arr(parent)[..., 3] > 8
    ca = arr(child)[..., 3] > 8
    d = ndimage.binary_dilation(ca, iterations=dilate)
    ov = d & pa
    if y_max is not None:
        ov[y_max:, :] = False
    if ov.sum() < 8:
        ys, xs = np.where(ca)
        return int(xs.mean()), int(ys.min() + 8)
    ys, xs = np.where(ov)
    return int(round(xs.mean())), int(round(ys.mean()))


def draw_pivots(
    base: Image.Image,
    pivots: dict[str, tuple[int, int]],
    box,
    label_shift: dict[str, tuple[int, int]] | None = None,
) -> Image.Image:
    crop = base.crop(box).convert("RGBA")
    draw = ImageDraw.Draw(crop)
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    shifts = label_shift or {}
    for name, (x, y) in pivots.items():
        cx, cy = x - box[0], y - box[1]
        r = 7
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(220, 40, 40), width=2)
        draw.line((cx - 12, cy, cx + 12, cy), fill=(220, 40, 40), width=1)
        draw.line((cx, cy - 12, cx, cy + 12), fill=(220, 40, 40), width=1)
        dx, dy = shifts.get(name, (10, -16))
        draw.text((cx + dx, cy + dy), name, fill=(220, 40, 40), font=font)
    return crop.convert("RGB")


def diff_overlay(a: Image.Image, b: Image.Image) -> tuple[Image.Image, dict]:
    aa = arr(a).astype(np.int16)
    bb = arr(b).astype(np.int16)
    a_vis = aa[..., 3] > 8
    b_vis = bb[..., 3] > 8
    both = a_vis & b_vis
    only_a = a_vis & ~b_vis
    only_b = b_vis & ~a_vis
    rgb_delta = np.abs(aa[..., :3] - bb[..., :3]).sum(axis=2)
    mismatch = both & (rgb_delta > 40)
    vis = np.zeros((H, W, 3), dtype=np.uint8)
    vis[both] = (40, 40, 40)
    vis[mismatch] = (220, 40, 40)
    vis[only_a] = (40, 180, 220)
    vis[only_b] = (220, 180, 40)
    stats = {
        "only_stack_px": int(only_a.sum()),
        "only_clean_px": int(only_b.sum()),
        "rgb_mismatch_px": int(mismatch.sum()),
        "both_px": int(both.sum()),
    }
    return Image.fromarray(vis, "RGB"), stats


def save_jpg(im: Image.Image, path: Path, quality: int = 90) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(path, quality=quality)


def save_png(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def layer_qa_sheet(items: list[tuple[str, Image.Image]], color: tuple[int, int, int], scale_small: bool) -> Image.Image:
    tiles = []
    for name, layer in items:
        box = alpha_bbox(layer, pad=16)
        painted = on_color(layer, color)
        crop = painted.crop(box)
        if scale_small:
            crop = crop.resize((crop.width * 4, crop.height * 4), Image.NEAREST)
        tiles.append(label_bar(crop, name))
    # wrap into rows of 4
    rows = []
    for i in range(0, len(tiles), 4):
        rows.append(hstack(tiles[i : i + 4]))
    return vstack(rows)


def joint_strip(frames: list[tuple[str, Image.Image]], box, scale: int = 1) -> Image.Image:
    tiles = []
    for name, im in frames:
        crop = im.convert("RGB").crop(box)
        if scale != 1:
            crop = crop.resize((crop.width * scale, crop.height * scale), Image.NEAREST)
        tiles.append(label_bar(crop, name))
    return hstack(tiles)


# ---------------------------------------------------------------------------
# Shot definitions
# ---------------------------------------------------------------------------

def paths_07():
    p = PARTS / "shot07"
    return {
        "shadow": load_rgba(p / "shot07-contact-shadow.png"),
        "far": load_rgba(p / "shot07-leg-far.png"),
        "cross": load_rgba(p / "shot07-leg-crossing.png"),
        "torso": load_rgba(p / "shot07-torso.png"),
        "clean": load_rgba(CLEAN / "shot07-character.png"),
        "bg": load_rgba(BG / "shot07-bg.png"),
    }


def paths_08():
    p = PARTS / "shot08"
    return {
        "shadow": load_rgba(p / "shot08-contact-shadow.png"),
        "body": load_part("shot08", "shot08-body.png"),
        "carton": load_rgba(p / "shot08-carton.png"),
        "arm": load_rgba(p / "shot08-raised-arm.png"),
        "upper": load_rgba(p / "shot08-upper-arm.png"),
        "forearm": load_part("shot08", "shot08-forearm-hand.png"),
        "clean": load_rgba(CLEAN / "shot08-character.png"),
        "clean_carton": load_rgba(CLEAN / "shot08-carton.png"),
        "bg": load_rgba(BG / "shot08-bg.png"),
    }


def paths_09():
    p = PARTS / "shot09"
    return {
        "shadow": load_rgba(p / "shot09-contact-shadow.png"),
        "leg_l": load_part("shot09", "shot09-leg-screen-left.png"),
        "leg_r": load_rgba(p / "shot09-leg-screen-right.png"),
        "torso": load_part("shot09", "shot09-torso.png"),
        "carton": load_part("shot09", "shot09-carton.png"),
        "grip": load_rgba(p / "shot09-gripping-arm.png"),
        "pose": load_rgba(CLEAN / "shot09-pose.png"),
        "character": load_rgba(CLEAN / "shot09-character.png"),
        "clean_carton": load_rgba(CLEAN / "shot09-carton.png"),
        "bg": load_rgba(BG / "shot09-bg.png"),
    }


def paths_10():
    p = PARTS / "shot10"
    return {
        "body": load_rgba(p / "shot10-body.png"),
        "arm": load_rgba(p / "shot10-scan-arm.png"),
        "grip": load_rgba(p / "shot10-grip-scanner.png"),
        "carton": load_rgba(p / "shot10-carton.png"),
        "pose": load_rgba(CLEAN / "shot10-pose.png"),
        "clean_carton": load_rgba(CLEAN / "shot10-carton.png"),
        "bg": load_rgba(BG / "shot10-bg.png"),
    }


def paths_11():
    p = PARTS / "shot11"
    return {
        "body": load_rgba(p / "shot11-body.png"),
        "head": load_rgba(p / "shot11-head-support.png"),
        "clean": load_rgba(CLEAN / "shot11-character.png"),
        "bg": load_rgba(BG / "shot11-bg.png"),
    }


def paths_12():
    p = PARTS / "shot12"
    return {
        "shadow": load_rgba(p / "shot12-contact-shadow.png"),
        "far": load_rgba(p / "shot12-leg-far.png"),
        "cross": load_rgba(p / "shot12-leg-crossing.png"),
        "torso": load_rgba(p / "shot12-torso.png"),
        "clean": load_rgba(CLEAN / "shot12-character.png"),
        "bg": load_rgba(BG / "shot12-bg.png"),
    }


def main() -> None:
    metrics: dict = {}

    # ----- Shot 07 -----
    s = paths_07()
    d = OUT / "shot07"
    qa_items = [
        ("clean character", s["clean"]),
        ("contact shadow", s["shadow"]),
        ("far leg", s["far"]),
        ("crossing leg", s["cross"]),
        ("torso", s["torso"]),
    ]
    for color_name, color in (("magenta", (255, 0, 255)), ("white", (255, 255, 255)), ("black", (0, 0, 0))):
        save_jpg(layer_qa_sheet(qa_items, color, True), d / f"layers_qa_{color_name}.jpg")
    rest = stack([s["shadow"], s["far"], s["cross"], s["torso"]])
    save_png(rest, d / "rest_reassemble.png")
    onbg = over(s["bg"], rest)
    save_png(onbg, d / "rest_on_bg.png")
    box = alpha_bbox(rest, pad=28)
    save_jpg(label_bar(crop_rgb(onbg, box, 4), "Shot 07 rest on approved background (4x)"), d / "rest_on_bg_crop.jpg")
    save_jpg(label_bar(crop_rgb(on_color(rest, (255, 0, 255)), box, 4), "Shot 07 rest reassemble on magenta (4x)"), d / "rest_reassemble_magenta.jpg")
    diff, st = diff_overlay(rest, s["clean"])
    save_jpg(label_bar(diff.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.NEAREST), "Shot 07 stack vs clean (cyan=stack only, gold=clean only, red=RGB)"), d / "rest_vs_clean.jpg")
    hip_far = (794, 916)
    hip_cross = (768, 916)
    pivots = {"hip far": hip_far, "hip cross": hip_cross}
    hip_box = (730, 880, 840, 1010)
    hip_view = on_color(rest, (255, 0, 255)).crop(hip_box).resize(
        ((hip_box[2] - hip_box[0]) * 5, (hip_box[3] - hip_box[1]) * 5), Image.NEAREST
    )
    hip_draw = ImageDraw.Draw(hip_view)
    try:
        hip_font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        hip_font = ImageFont.load_default()
    for name, (px, py), text_xy in (
        ("hip cross", hip_cross, (18, 18)),
        ("hip far", hip_far, (hip_view.width - 210, 78)),
    ):
        cx = (px - hip_box[0]) * 5 + 2
        cy = (py - hip_box[1]) * 5 + 2
        hip_draw.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), outline=(220, 40, 40), width=3)
        hip_draw.line((cx - 16, cy, cx + 16, cy), fill=(220, 40, 40), width=2)
        hip_draw.line((cx, cy - 16, cx, cy + 16), fill=(220, 40, 40), width=2)
        hip_draw.line((cx, cy, text_xy[0] + 8, text_xy[1] + 12), fill=(220, 40, 40), width=2)
        hip_draw.text(text_xy, name, fill=(220, 40, 40), font=hip_font)
    save_jpg(label_bar(hip_view, "Shot 07 hip pivots"), d / "pivot_map.jpg")

    def rest07(far=None, cross=None, torso=None, shadow=None):
        return stack([shadow or s["shadow"], far or s["far"], cross or s["cross"], torso or s["torso"]])

    frames = [
        ("rest", over(s["bg"], rest07())),
        ("far -5", over(s["bg"], rest07(far=rotate_about(s["far"], hip_far, -5)))),
        ("far +5", over(s["bg"], rest07(far=rotate_about(s["far"], hip_far, 5)))),
        ("cross -5", over(s["bg"], rest07(cross=rotate_about(s["cross"], hip_cross, -5)))),
        ("cross +5", over(s["bg"], rest07(cross=rotate_about(s["cross"], hip_cross, 5)))),
    ]
    save_jpg(joint_strip(frames, hip_box, 5), d / "joint_legs_strip.jpg")
    mag_frames = [
        ("rest magenta", on_color(rest07(), (255, 0, 255))),
        ("far +5 magenta", on_color(rest07(far=rotate_about(s["far"], hip_far, 5)), (255, 0, 255))),
        ("cross +5 magenta", on_color(rest07(cross=rotate_about(s["cross"], hip_cross, 5)), (255, 0, 255))),
    ]
    save_jpg(joint_strip(mag_frames, hip_box, 5), d / "joint_legs_magenta.jpg")
    feet = [
        ("rest feet/shadow", over(s["bg"], rest)),
        ("legs +4 / shadow hold", over(s["bg"], rest07(far=rotate_about(s["far"], hip_far, 4), cross=rotate_about(s["cross"], hip_cross, -4)))),
    ]
    save_jpg(joint_strip(feet, (700, 950, 850, 1020), 5), d / "joint_feet_shadow_strip.jpg")
    metrics["shot07"] = {
        "diff": st,
        "holes": {n: enclosed_holes(im) for n, im in qa_items},
        "fringe": {n: fringe_stats(im) for n, im in qa_items},
        "pivots": pivots,
        "rest_holes": enclosed_holes(rest),
    }

    # ----- Shot 08 -----
    s = paths_08()
    d = OUT / "shot08"
    qa_items = [
        ("clean character", s["clean"]),
        ("shadow", s["shadow"]),
        ("body", s["body"]),
        ("carton", s["carton"]),
        ("raised arm", s["arm"]),
        ("upper arm ALT", s["upper"]),
        ("forearm-hand ALT", s["forearm"]),
    ]
    for color_name, color in (("magenta", (255, 0, 255)), ("white", (255, 255, 255)), ("black", (0, 0, 0))):
        save_jpg(layer_qa_sheet(qa_items, color, False), d / f"layers_qa_{color_name}.jpg")
    rest = stack([s["shadow"], s["body"], s["carton"], s["arm"]])
    rest_alt = stack([s["shadow"], s["body"], s["carton"], s["upper"], s["forearm"]])
    save_png(rest, d / "rest_reassemble.png")
    save_png(rest_alt, d / "rest_reassemble_elbow_alt.png")
    onbg = over(s["bg"], rest)
    save_png(onbg, d / "rest_on_bg.png")
    box = alpha_bbox(over(rest, s["carton"]), pad=30)
    # include carton in crop
    box = alpha_bbox(stack([rest, s["carton"]]), pad=30)
    save_jpg(label_bar(fit_width(onbg.convert("RGB").crop(box), 1100), "Shot 08 rest on approved background"), d / "rest_on_bg_crop.jpg")
    save_jpg(label_bar(fit_width(on_color(rest, (255, 0, 255)).crop(box), 1100), "Shot 08 rest reassemble on magenta"), d / "rest_reassemble_magenta.jpg")
    clean_full = stack([s["clean"], s["clean_carton"]])
    # clean character already includes reaching arm; carton separate. Rest includes shadow.
    char_stack = stack([s["body"], s["carton"], s["arm"]])
    diff, st = diff_overlay(char_stack, stack([s["clean"], s["clean_carton"]]))
    save_jpg(label_bar(fit_width(diff.crop(box), 1100), "Shot 08 stack vs clean+carton"), d / "rest_vs_clean.jpg")
    diff_alt, st_alt = diff_overlay(stack([s["body"], s["carton"], s["upper"], s["forearm"]]), stack([s["clean"], s["clean_carton"]]))
    save_jpg(label_bar(fit_width(diff_alt.crop(box), 1100), "Shot 08 elbow-alt stack vs clean+carton"), d / "rest_alt_vs_clean.jpg")
    shoulder = (1002, 292)
    elbow = (1052, 250)
    wrist = (1122, 188)
    pivots = {"shoulder": shoulder, "elbow alt": elbow, "wrist": wrist}
    save_jpg(label_bar(draw_pivots(onbg, pivots, (900, 140, 1240, 420)).resize((1020, 840), Image.NEAREST), "Shot 08 pivots"), d / "pivot_map.jpg")

    def rest08(arm=None, carton=None, body=None):
        return stack([s["shadow"], body or s["body"], carton or s["carton"], arm or s["arm"]])

    frames = [
        ("rest", over(s["bg"], rest08())),
        ("shoulder -6", over(s["bg"], rest08(arm=rotate_about(s["arm"], shoulder, -6)))),
        ("shoulder +6", over(s["bg"], rest08(arm=rotate_about(s["arm"], shoulder, 6)))),
    ]
    save_jpg(joint_strip([(n, im) for n, im in frames], (940, 230, 1140, 420), 3), d / "joint_shoulder_strip.jpg")
    save_jpg(joint_strip([
        ("rest magenta", on_color(rest08(), (255, 0, 255))),
        ("shoulder +6 magenta", on_color(rest08(arm=rotate_about(s["arm"], shoulder, 6)), (255, 0, 255))),
        ("shoulder -6 magenta", on_color(rest08(arm=rotate_about(s["arm"], shoulder, -6)), (255, 0, 255))),
    ], (940, 230, 1140, 420), 3), d / "joint_shoulder_magenta.jpg")
    alt_frames = [
        ("elbow rest", over(s["bg"], stack([s["shadow"], s["body"], s["carton"], s["upper"], s["forearm"]]))),
        ("elbow -8", over(s["bg"], stack([s["shadow"], s["body"], s["carton"], s["upper"], rotate_about(s["forearm"], elbow, -8)]))),
        ("elbow +8", over(s["bg"], stack([s["shadow"], s["body"], s["carton"], s["upper"], rotate_about(s["forearm"], elbow, 8)]))),
    ]
    save_jpg(joint_strip(alt_frames, (1000, 140, 1220, 360), 2), d / "joint_elbow_alt_strip.jpg")
    save_jpg(joint_strip([
        ("elbow rest magenta", on_color(stack([s["shadow"], s["body"], s["carton"], s["upper"], s["forearm"]]), (255, 0, 255))),
        ("elbow -8 magenta", on_color(stack([s["shadow"], s["body"], s["carton"], s["upper"], rotate_about(s["forearm"], elbow, -8)]), (255, 0, 255))),
        ("elbow +8 magenta", on_color(stack([s["shadow"], s["body"], s["carton"], s["upper"], rotate_about(s["forearm"], elbow, 8)]), (255, 0, 255))),
    ], (1018, 214, 1110, 306), 4), d / "joint_elbow_alt_magenta.jpg")
    wrist_frames = [
        ("wrist rest", over(s["bg"], stack([s["shadow"], s["body"], s["carton"], s["upper"], s["forearm"]]))),
        ("wrist -8", over(s["bg"], stack([s["shadow"], s["body"], s["carton"], s["upper"], rotate_about(s["forearm"], wrist, -8)]))),
        ("wrist +8", over(s["bg"], stack([s["shadow"], s["body"], s["carton"], s["upper"], rotate_about(s["forearm"], wrist, 8)]))),
    ]
    save_jpg(joint_strip(wrist_frames, (1060, 90, 1240, 280), 3), d / "joint_wrist_strip.jpg")
    save_jpg(joint_strip([
        ("wrist rest magenta", on_color(stack([s["shadow"], s["body"], s["carton"], s["upper"], s["forearm"]]), (255, 0, 255))),
        ("wrist -8 magenta", on_color(stack([s["shadow"], s["body"], s["carton"], s["upper"], rotate_about(s["forearm"], wrist, -8)]), (255, 0, 255))),
        ("wrist +8 magenta", on_color(stack([s["shadow"], s["body"], s["carton"], s["upper"], rotate_about(s["forearm"], wrist, 8)]), (255, 0, 255))),
    ], (1088, 140, 1188, 250), 3), d / "joint_wrist_magenta.jpg")
    prop_frames = [
        ("rest reach", over(s["bg"], rest08())),
        ("arm+carton nudge", over(s["bg"], rest08(arm=translate(s["arm"], 10, -8), carton=translate(s["carton"], 10, -8)))),
    ]
    save_jpg(joint_strip(prop_frames, (1080, 20, 1400, 280), 2), d / "joint_prop_reach_strip.jpg")
    metrics["shot08"] = {
        "diff": st,
        "diff_alt": st_alt,
        "holes": {n: enclosed_holes(im) for n, im in qa_items},
        "fringe": {n: fringe_stats(im) for n, im in qa_items},
        "pivots": {k: list(v) for k, v in pivots.items()},
        "rest_holes": enclosed_holes(rest),
        "rest_alt_holes": enclosed_holes(rest_alt),
    }

    # ----- Shot 09 -----
    s = paths_09()
    d = OUT / "shot09"
    qa_items = [
        ("clean pose", s["pose"]),
        ("isolated character", s["character"]),
        ("shadow", s["shadow"]),
        ("leg screen-left", s["leg_l"]),
        ("leg screen-right", s["leg_r"]),
        ("torso", s["torso"]),
        ("carton", s["carton"]),
        ("gripping arm", s["grip"]),
    ]
    for color_name, color in (("magenta", (255, 0, 255)), ("white", (255, 255, 255)), ("black", (0, 0, 0))):
        save_jpg(layer_qa_sheet(qa_items, color, False), d / f"layers_qa_{color_name}.jpg")
    rest = stack([s["shadow"], s["leg_l"], s["leg_r"], s["torso"], s["carton"], s["grip"]])
    save_png(rest, d / "rest_reassemble.png")
    onbg = over(s["bg"], rest)
    save_png(onbg, d / "rest_on_bg.png")
    box = alpha_bbox(rest, pad=28)
    save_jpg(label_bar(fit_width(onbg.convert("RGB").crop(box), 1200), "Shot 09 rest on approved background"), d / "rest_on_bg_crop.jpg")
    save_jpg(label_bar(fit_width(on_color(rest, (255, 0, 255)).crop(box), 1200), "Shot 09 rest reassemble on magenta"), d / "rest_reassemble_magenta.jpg")
    diff, st = diff_overlay(stack([s["leg_l"], s["leg_r"], s["torso"], s["carton"], s["grip"]]), s["pose"])
    save_jpg(label_bar(fit_width(diff.crop(box), 1200), "Shot 09 stack vs clean pose"), d / "rest_vs_clean.jpg")
    hip_l = (728, 628)
    hip_r = (902, 652)
    shoulder = (905, 275)
    pivots = {"hip L": hip_l, "hip R": hip_r, "grip shoulder": shoulder}
    save_jpg(label_bar(draw_pivots(onbg, pivots, (640, 230, 1040, 760)).resize((800, 1060), Image.NEAREST), "Shot 09 pivots"), d / "pivot_map.jpg")

    def rest09(leg_l=None, leg_r=None, torso=None, carton=None, grip=None):
        return stack([s["shadow"], leg_l or s["leg_l"], leg_r or s["leg_r"], torso or s["torso"], carton or s["carton"], grip or s["grip"]])

    frames = [
        ("rest", over(s["bg"], rest09())),
        ("grip -4", over(s["bg"], rest09(grip=rotate_about(s["grip"], shoulder, -4)))),
        ("grip +4", over(s["bg"], rest09(grip=rotate_about(s["grip"], shoulder, 4)))),
        ("hip L -4", over(s["bg"], rest09(leg_l=rotate_about(s["leg_l"], hip_l, -4)))),
        ("hip R +4", over(s["bg"], rest09(leg_r=rotate_about(s["leg_r"], hip_r, 4)))),
    ]
    save_jpg(joint_strip(frames, (640, 230, 1240, 780), 1), d / "joint_movement_strip.jpg")
    save_jpg(joint_strip([
        ("hip L rest", over(s["bg"], rest09())),
        ("hip L -6", over(s["bg"], rest09(leg_l=rotate_about(s["leg_l"], hip_l, -6)))),
        ("hip L +6", over(s["bg"], rest09(leg_l=rotate_about(s["leg_l"], hip_l, 6)))),
        ("hip R -6", over(s["bg"], rest09(leg_r=rotate_about(s["leg_r"], hip_r, -6)))),
        ("hip R +6", over(s["bg"], rest09(leg_r=rotate_about(s["leg_r"], hip_r, 6)))),
    ], (640, 560, 1000, 820), 2), d / "joint_hips_closeup.jpg")
    save_jpg(joint_strip([
        ("rest magenta", on_color(rest09(), (255, 0, 255))),
        ("hip L +6 magenta", on_color(rest09(leg_l=rotate_about(s["leg_l"], hip_l, 6)), (255, 0, 255))),
        ("grip +4 magenta", on_color(rest09(grip=rotate_about(s["grip"], shoulder, 4)), (255, 0, 255))),
    ], (700, 240, 1100, 760), 2), d / "joint_movement_magenta.jpg")
    prop_frames = [
        ("rest grip", over(s["bg"], rest09())),
        ("carton+grip lift 14px", over(s["bg"], rest09(carton=translate(s["carton"], 0, -14), grip=translate(s["grip"], 0, -14)))),
    ]
    save_jpg(joint_strip(prop_frames, (840, 480, 1400, 900), 1), d / "joint_prop_lift_strip.jpg")
    save_jpg(joint_strip([
        ("rest join", over(s["bg"], rest09())),
        ("lift 14px", over(s["bg"], rest09(carton=translate(s["carton"], 0, -14), grip=translate(s["grip"], 0, -14)))),
        ("rest join magenta", on_color(rest09(), (255, 0, 255))),
    ], (1040, 500, 1340, 640), 3), d / "joint_carton_join_closeup.jpg")
    join_mag = on_color(rest09(), (255, 0, 255))
    save_jpg(label_bar(crop_rgb(join_mag, (1085, 520, 1185, 565), 6), "Shot 09 jacket-carton join, left, magenta 6x"), d / "joint_carton_join_left_magenta.jpg")
    save_jpg(label_bar(crop_rgb(join_mag, (1160, 515, 1290, 575), 6), "Shot 09 jacket-carton join, right, magenta 6x"), d / "joint_carton_join_right_magenta.jpg")
    lift_mag = on_color(rest09(carton=translate(s["carton"], 0, -14), grip=translate(s["grip"], 0, -14)), (255, 0, 255))
    save_jpg(label_bar(crop_rgb(lift_mag, (1085, 500, 1280, 575), 4), "Shot 09 jacket-carton join after 14px lift, magenta 4x"), d / "joint_carton_lift_magenta.jpg")
    feet_box = (360, 880, 1260, 1060)
    save_jpg(joint_strip([("rest feet/shadow", over(s["bg"], rest09()))], feet_box), d / "joint_feet_shadow_strip.jpg")
    metrics["shot09"] = {
        "diff": st,
        "holes": {n: enclosed_holes(im) for n, im in qa_items},
        "fringe": {n: fringe_stats(im) for n, im in qa_items},
        "pivots": {k: list(v) for k, v in pivots.items()},
        "rest_holes": enclosed_holes(rest),
    }

    # ----- Shot 10 -----
    s = paths_10()
    d = OUT / "shot10"
    qa_items = [
        ("clean pose", s["pose"]),
        ("body", s["body"]),
        ("scan arm", s["arm"]),
        ("grip-scanner ALT", s["grip"]),
        ("carton static", s["carton"]),
    ]
    for color_name, color in (("magenta", (255, 0, 255)), ("white", (255, 255, 255)), ("black", (0, 0, 0))):
        save_jpg(layer_qa_sheet(qa_items, color, False), d / f"layers_qa_{color_name}.jpg")
    # Carton is absent from the approved background, so rest includes it as a static prop.
    rest_char = stack([s["body"], s["arm"]])
    rest = stack([s["carton"], s["body"], s["arm"]])
    save_png(rest, d / "rest_reassemble.png")
    onbg = over(s["bg"], rest)
    save_png(onbg, d / "rest_on_bg.png")
    box = alpha_bbox(rest, pad=28)
    save_jpg(label_bar(fit_width(onbg.convert("RGB").crop(box), 1200), "Shot 10 rest on approved background (static carton)"), d / "rest_on_bg_crop.jpg")
    save_jpg(label_bar(fit_width(on_color(rest, (255, 0, 255)).crop(box), 1200), "Shot 10 rest reassemble on magenta"), d / "rest_reassemble_magenta.jpg")
    diff, st = diff_overlay(rest_char, s["pose"])
    save_jpg(label_bar(fit_width(diff.crop(alpha_bbox(s["pose"], pad=24)), 1100), "Shot 10 body+scan-arm vs clean pose"), d / "rest_vs_clean.jpg")
    shoulder = (568, 448)
    wrist = (948, 618)
    pivots = {"shoulder": shoulder, "wrist": wrist}
    save_jpg(label_bar(draw_pivots(onbg, pivots, (460, 430, 1160, 780)).resize((1050, 525), Image.NEAREST), "Shot 10 pivots"), d / "pivot_map.jpg")

    frames = [
        ("rest", over(s["bg"], rest)),
        ("shoulder -5", over(s["bg"], stack([s["carton"], s["body"], rotate_about(s["arm"], shoulder, -5)]))),
        ("shoulder +5", over(s["bg"], stack([s["carton"], s["body"], rotate_about(s["arm"], shoulder, 5)]))),
    ]
    save_jpg(joint_strip(frames, (500, 400, 760, 640), 2), d / "joint_shoulder_strip.jpg")
    save_jpg(joint_strip([
        ("rest magenta", on_color(rest, (255, 0, 255))),
        ("shoulder +5 magenta", on_color(stack([s["carton"], s["body"], rotate_about(s["arm"], shoulder, 5)]), (255, 0, 255))),
        ("shoulder -5 magenta", on_color(stack([s["carton"], s["body"], rotate_about(s["arm"], shoulder, -5)]), (255, 0, 255))),
    ], (500, 400, 760, 640), 2), d / "joint_shoulder_magenta.jpg")

    # Wrist alternative: punch grip-scanner alpha out of scan-arm, then rotate grip-scanner only.
    arm_wo = arr(s["arm"]).copy()
    grip_a = arr(s["grip"])[..., 3] > 8
    arm_wo[grip_a, 3] = 0
    arm_wo_im = Image.fromarray(arm_wo, "RGBA")
    wrist_frames = [
        ("wrist rest alt", over(s["bg"], stack([s["carton"], s["body"], arm_wo_im, s["grip"]]))),
        ("wrist -6", over(s["bg"], stack([s["carton"], s["body"], arm_wo_im, rotate_about(s["grip"], wrist, -6)]))),
        ("wrist +6", over(s["bg"], stack([s["carton"], s["body"], arm_wo_im, rotate_about(s["grip"], wrist, 6)]))),
    ]
    save_jpg(joint_strip(wrist_frames, (900, 560, 1180, 780), 2), d / "joint_wrist_alt_strip.jpg")
    # Prop: carton stays while arm scans slightly
    save_jpg(joint_strip([
        ("carton static, arm rest", over(s["bg"], rest)),
        ("carton static, arm +5", over(s["bg"], stack([s["carton"], s["body"], rotate_about(s["arm"], shoulder, 5)]))),
    ], (700, 520, 1500, 900)), d / "joint_prop_scan_strip.jpg")
    metrics["shot10"] = {
        "diff": st,
        "holes": {n: enclosed_holes(im) for n, im in qa_items},
        "fringe": {n: fringe_stats(im) for n, im in qa_items},
        "pivots": {k: list(v) for k, v in pivots.items()},
        "rest_holes": enclosed_holes(rest),
        "carton_in_bg": False,
    }

    # ----- Shot 11 -----
    s = paths_11()
    d = OUT / "shot11"
    qa_items = [
        ("clean character", s["clean"]),
        ("body", s["body"]),
        ("head-support", s["head"]),
    ]
    for color_name, color in (("magenta", (255, 0, 255)), ("white", (255, 255, 255)), ("black", (0, 0, 0))):
        save_jpg(layer_qa_sheet(qa_items, color, False), d / f"layers_qa_{color_name}.jpg")
    rest = stack([s["body"], s["head"]])
    save_png(rest, d / "rest_reassemble.png")
    onbg = over(s["bg"], rest)
    save_png(onbg, d / "rest_on_bg.png")
    box = alpha_bbox(rest, pad=24)
    save_jpg(label_bar(fit_width(onbg.convert("RGB").crop(box), 1100), "Shot 11 rest on approved background"), d / "rest_on_bg_crop.jpg")
    save_jpg(label_bar(fit_width(on_color(rest, (255, 0, 255)).crop(box), 1100), "Shot 11 rest reassemble on magenta"), d / "rest_reassemble_magenta.jpg")
    diff, st = diff_overlay(rest, s["clean"])
    save_jpg(label_bar(fit_width(diff.crop(box), 1100), "Shot 11 stack vs clean character"), d / "rest_vs_clean.jpg")
    neck = (848, 642)
    pivots = {"neck": neck}
    save_jpg(label_bar(draw_pivots(onbg, pivots, (600, 480, 980, 760)).resize((760, 560), Image.NEAREST), "Shot 11 neck pivot"), d / "pivot_map.jpg")
    frames = [
        ("rest", over(s["bg"], rest)),
        ("head -3", over(s["bg"], stack([s["body"], rotate_about(s["head"], neck, -3)]))),
        ("head +3", over(s["bg"], stack([s["body"], rotate_about(s["head"], neck, 3)]))),
    ]
    save_jpg(joint_strip(frames, (560, 400, 1000, 780), 2), d / "joint_head_strip.jpg")
    save_jpg(joint_strip([
        ("rest magenta", on_color(rest, (255, 0, 255))),
        ("head +3 magenta", on_color(stack([s["body"], rotate_about(s["head"], neck, 3)]), (255, 0, 255))),
        ("head -3 magenta", on_color(stack([s["body"], rotate_about(s["head"], neck, -3)]), (255, 0, 255))),
    ], (560, 480, 980, 760), 2), d / "joint_head_magenta.jpg")
    metrics["shot11"] = {
        "diff": st,
        "holes": {n: enclosed_holes(im) for n, im in qa_items},
        "fringe": {n: fringe_stats(im) for n, im in qa_items},
        "pivots": {k: list(v) for k, v in pivots.items()},
        "rest_holes": enclosed_holes(rest),
    }

    # ----- Shot 12 -----
    s = paths_12()
    d = OUT / "shot12"
    qa_items = [
        ("clean character", s["clean"]),
        ("shadow", s["shadow"]),
        ("far leg", s["far"]),
        ("crossing leg", s["cross"]),
        ("torso", s["torso"]),
    ]
    for color_name, color in (("magenta", (255, 0, 255)), ("white", (255, 255, 255)), ("black", (0, 0, 0))):
        save_jpg(layer_qa_sheet(qa_items, color, False), d / f"layers_qa_{color_name}.jpg")
    rest = stack([s["shadow"], s["far"], s["cross"], s["torso"]])
    save_png(rest, d / "rest_reassemble.png")
    onbg = over(s["bg"], rest)
    save_png(onbg, d / "rest_on_bg.png")
    box = alpha_bbox(rest, pad=28)
    save_jpg(label_bar(fit_width(onbg.convert("RGB").crop(box), 900), "Shot 12 rest on approved background"), d / "rest_on_bg_crop.jpg")
    save_jpg(label_bar(fit_width(on_color(rest, (255, 0, 255)).crop(box), 900), "Shot 12 rest reassemble on magenta"), d / "rest_reassemble_magenta.jpg")
    diff, st = diff_overlay(stack([s["far"], s["cross"], s["torso"]]), s["clean"])
    save_jpg(label_bar(fit_width(diff.crop(box), 900), "Shot 12 stack vs clean character"), d / "rest_vs_clean.jpg")
    hip_far = (652, 582)
    hip_cross = (548, 582)
    pivots = {"hip far": hip_far, "hip cross": hip_cross}
    save_jpg(label_bar(draw_pivots(onbg, pivots, (500, 530, 720, 700)).resize((880, 680), Image.NEAREST), "Shot 12 hip pivots"), d / "pivot_map.jpg")

    def rest12(far=None, cross=None):
        return stack([s["shadow"], far or s["far"], cross or s["cross"], s["torso"]])

    frames = [
        ("rest", over(s["bg"], rest12())),
        ("far -4", over(s["bg"], rest12(far=rotate_about(s["far"], hip_far, -4)))),
        ("far +4", over(s["bg"], rest12(far=rotate_about(s["far"], hip_far, 4)))),
        ("cross -4", over(s["bg"], rest12(cross=rotate_about(s["cross"], hip_cross, -4)))),
        ("cross +4", over(s["bg"], rest12(cross=rotate_about(s["cross"], hip_cross, 4)))),
    ]
    save_jpg(joint_strip(frames, (500, 530, 740, 720), 3), d / "joint_legs_strip.jpg")
    save_jpg(joint_strip([
        ("rest magenta", on_color(rest12(), (255, 0, 255))),
        ("far +4 magenta", on_color(rest12(far=rotate_about(s["far"], hip_far, 4)), (255, 0, 255))),
        ("cross +4 magenta", on_color(rest12(cross=rotate_about(s["cross"], hip_cross, 4)), (255, 0, 255))),
    ], (500, 530, 740, 720), 3), d / "joint_legs_magenta.jpg")
    save_jpg(joint_strip([
        ("rest feet/shadow", over(s["bg"], rest12())),
        ("legs step, shadow hold", over(s["bg"], rest12(far=rotate_about(s["far"], hip_far, 3), cross=rotate_about(s["cross"], hip_cross, -3)))),
    ], (380, 900, 820, 1040), 3), d / "joint_feet_shadow_strip.jpg")
    metrics["shot12"] = {
        "diff": st,
        "holes": {n: enclosed_holes(im) for n, im in qa_items},
        "fringe": {n: fringe_stats(im) for n, im in qa_items},
        "pivots": {k: list(v) for k, v in pivots.items()},
        "rest_holes": enclosed_holes(rest),
    }

    # Contact sheet of rest-on-bg crops
    sheet_tiles = []
    for shot in ("shot07", "shot08", "shot09", "shot10", "shot11", "shot12"):
        crop = Image.open(OUT / shot / "rest_on_bg_crop.jpg").convert("RGB")
        sheet_tiles.append(fit_width(crop, 640))
    row1 = hstack(sheet_tiles[:3])
    row2 = hstack(sheet_tiles[3:])
    save_jpg(vstack([row1, row2]), OUT / "GATE1_rest_contact_sheet.jpg", quality=88)

    (OUT / "gate1_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps({k: {"diff": v["diff"], "rest_holes": v["rest_holes"], "pivots": v["pivots"]} for k, v in metrics.items()}, indent=2))


if __name__ == "__main__":
    main()
