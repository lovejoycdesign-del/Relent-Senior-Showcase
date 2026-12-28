"""Build Batch 2 production layers from approved backgrounds and locked plates.

Does not modify locked plates, layered_v2, layered_v51, or existing AEPs.
Character mattes are recovered from the plates. Backgrounds are copied, not rebuilt.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
V2 = ASSETS / "layered_v2"
APPROVED_BG = ASSETS / "backgrounds_approved_review" / "RELENT_Batch02_backgrounds_review"
OUT = ASSETS / "layered_approved"
QA = ROOT / "review" / "approved_layer_qa"
W, H = 1920, 1080


def load_rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"))


def load_rgba(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGBA"))


def alpha_mask(path: Path, thr: int = 8) -> np.ndarray:
    if not path.exists():
        return np.zeros((H, W), bool)
    return load_rgba(path)[:, :, 3] > thr


def save_rgb(path: Path, rgb: np.ndarray) -> None:
    Image.fromarray(rgb.astype(np.uint8), "RGB").save(path)


def save_rgba(path: Path, rgba: np.ndarray) -> None:
    Image.fromarray(rgba.astype(np.uint8), "RGBA").save(path)


def rgba_from_plate(plate: np.ndarray, mask: np.ndarray) -> np.ndarray:
    out = np.zeros((H, W, 4), np.uint8)
    out[:, :, :3] = plate
    out[:, :, 3] = np.where(mask, 255, 0).astype(np.uint8)
    out[mask == 0, :3] = 0
    return out


def fill_holes(mask: np.ndarray) -> np.ndarray:
    inv = (~mask).astype(np.uint8)
    flood = inv.copy()
    cv2.floodFill(flood, None, (0, 0), 2)
    holes = flood == 1
    return mask | holes


def close_mask(mask: np.ndarray, k: int = 5) -> np.ndarray:
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, kernel).astype(bool)


def dilate(mask: np.ndarray, k: int) -> np.ndarray:
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.dilate(mask.astype(np.uint8), kernel).astype(bool)


def largest_components(mask: np.ndarray, seed: np.ndarray, min_area: int = 40) -> np.ndarray:
    num, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    keep = np.zeros_like(mask)
    seed_d = dilate(seed, 21)
    for i in range(1, num):
        comp = labels == i
        if stats[i, cv2.CC_STAT_AREA] < min_area:
            continue
        if np.any(comp & seed_d):
            keep |= comp
    return keep


def solid_matte(plate: np.ndarray, bg: np.ndarray, guide: np.ndarray, close_k: int = 7) -> np.ndarray:
    diff = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2) > 14
    near = dilate(guide, 17)
    raw = (diff & near) | (guide & dilate(diff, 3))
    raw |= guide
    raw = close_mask(raw, close_k)
    raw = fill_holes(raw)
    raw = largest_components(raw, guide, 24)
    # Recover dark interior that matches a dark background but sits inside the outline.
    raw = fill_holes(close_mask(raw | (guide & near), close_k))
    return raw


def contact_shadow(plate: np.ndarray, bg: np.ndarray, figure: np.ndarray) -> np.ndarray:
    ys, xs = np.where(figure)
    if len(xs) == 0:
        return np.zeros((H, W), bool)
    y1 = int(ys.max())
    band = np.zeros((H, W), bool)
    band[max(0, y1 - 28) : min(H, y1 + 16), max(0, int(xs.min()) - 24) : min(W, int(xs.max()) + 24)] = True
    darker = plate.astype(np.int16).sum(2) + 28 < bg.astype(np.int16).sum(2)
    shadow = band & darker & ~figure
    shadow = close_mask(shadow, 5)
    return shadow


def shadow_rgba(plate: np.ndarray, bg: np.ndarray, mask: np.ndarray) -> np.ndarray:
    out = np.zeros((H, W, 4), np.uint8)
    if not mask.any():
        return out
    # Keep the plate contact darkening as a premultiplied-looking soft layer.
    delta = np.clip(bg.astype(np.int16) - plate.astype(np.int16), 0, 255).max(axis=2)
    alpha = np.zeros((H, W), np.uint8)
    alpha[mask] = np.clip(delta[mask] * 2, 40, 210).astype(np.uint8)
    out[:, :, :3] = plate
    out[:, :, 3] = alpha
    out[alpha == 0, :3] = 0
    return out


def poly_mask(points) -> np.ndarray:
    mask = np.zeros((H, W), np.uint8)
    cv2.fillPoly(mask, [np.array(points, np.int32)], 1)
    return mask.astype(bool)


def over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    canvas = Image.fromarray(dst).convert("RGBA")
    canvas = Image.alpha_composite(canvas, Image.fromarray(src, "RGBA"))
    return np.asarray(canvas.convert("RGB"))


def composite_layers(bg: np.ndarray, layers: list[np.ndarray]) -> np.ndarray:
    frame = bg.copy()
    for layer in layers:
        frame = over(frame, layer)
    return frame


def write_shot_qa(shot: str, plate: np.ndarray, bg: np.ndarray, rest: np.ndarray, figure: np.ndarray) -> dict:
    rest_vs_plate = np.abs(rest.astype(np.int16) - plate.astype(np.int16)).max(axis=2)
    rest_vs_bg = np.abs(rest.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    outside = ~dilate(figure, 3)
    holes = fill_holes(figure) & ~figure
    report = {
        "shot": shot,
        "figure_px": int(figure.sum()),
        "holes_px": int(holes.sum()),
        "rest_vs_plate_inside": int(((rest_vs_plate > 12) & figure).sum()),
        "rest_vs_bg_outside": int(((rest_vs_bg > 8) & outside).sum()),
        "rest_vs_plate_max_inside": int(rest_vs_plate[figure].max()) if figure.any() else 0,
    }
    Image.fromarray(rest).save(QA / f"shot{shot}-rest.png")
    iso = np.zeros((H, W, 3), np.uint8)
    iso[figure] = plate[figure]
    Image.fromarray(iso).save(QA / f"shot{shot}-figure-solid.png")
    return report


def build() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    QA.mkdir(parents=True, exist_ok=True)
    reports = []

    for shot in ["07", "08", "09", "10", "11", "12"]:
        shutil.copy2(APPROVED_BG / f"shot{shot}-bg.png", OUT / f"shot{shot}-bg.png")

    # ----- Shot 07 -----
    plate = load_rgb(ASSETS / "shot07-plate.png")
    bg = load_rgb(OUT / "shot07-bg.png")
    guide = alpha_mask(V2 / "shot07-figure.png")
    figure = solid_matte(plate, bg, guide, 5)
    shadow = contact_shadow(plate, bg, figure)
    yy = np.arange(H)[:, None]
    xx = np.arange(W)[None, :]
    torso = figure & (yy <= 948)
    hip = figure & (yy >= 930) & (yy <= 960)
    leg_l = figure & (yy >= 936) & (xx <= 778)
    leg_r = figure & (yy >= 936) & (xx >= 768)
    save_rgba(OUT / "shot07-figure.png", rgba_from_plate(plate, figure))
    save_rgba(OUT / "shot07-torso.png", rgba_from_plate(plate, torso | hip))
    save_rgba(OUT / "shot07-leg-l.png", rgba_from_plate(plate, leg_l | hip))
    save_rgba(OUT / "shot07-leg-r.png", rgba_from_plate(plate, leg_r | hip))
    save_rgba(OUT / "shot07-shadow.png", shadow_rgba(plate, bg, shadow))
    # Nearest truck stays in the approved background. Do not separate it.
    rest = composite_layers(bg, [shadow_rgba(plate, bg, shadow), rgba_from_plate(plate, figure)])
    reports.append(write_shot_qa("07", plate, bg, rest, figure | shadow))

    # ----- Shot 08 -----
    plate = load_rgb(ASSETS / "shot08-plate.png")
    bg = load_rgb(OUT / "shot08-bg.png")
    guide = (
        alpha_mask(V2 / "shot08-figure.png")
        | alpha_mask(V2 / "shot08-box.png")
        | alpha_mask(V2 / "shot08-arm.png")
    )
    matte = solid_matte(plate, bg, guide, 7)
    box_region = poly_mask([(1088, 8), (1410, 8), (1420, 250), (1080, 258)])
    lum = plate.astype(np.int16).sum(2)
    box = matte & box_region & ((lum > 220) | ((lum < 90) & (xx > 1260)))
    box = close_mask(box, 5) & box_region & dilate(matte, 3)
    box = fill_holes(box)
    arm_region = poly_mask(
        [(948, 400), (1004, 300), (1080, 214), (1168, 140), (1240, 168), (1196, 250), (1124, 336), (1040, 420), (970, 440)]
    )
    arm = matte & arm_region & ~box
    arm = close_mask(arm, 5) & dilate(arm_region, 3)
    body = matte & ~box & ~arm
    # Shoulder and elbow overlaps keep the joints closed.
    shoulder = matte & poly_mask([(930, 292), (1048, 276), (1068, 408), (928, 438)])
    elbow_band = arm & (yy >= 214) & (yy <= 268)
    body |= shoulder & ~box
    upper = (arm & (yy >= 228)) | (shoulder & arm) | elbow_band
    fore = (arm & (yy <= 252)) | elbow_band
    hand = arm & (yy <= 210) & (xx >= 1120)
    fore |= hand
    shadow = contact_shadow(plate, bg, body | arm)
    save_rgba(OUT / "shot08-figure.png", rgba_from_plate(plate, body))
    save_rgba(OUT / "shot08-upperarm.png", rgba_from_plate(plate, upper))
    save_rgba(OUT / "shot08-forearm.png", rgba_from_plate(plate, fore))
    save_rgba(OUT / "shot08-arm.png", rgba_from_plate(plate, arm))
    save_rgba(OUT / "shot08-box.png", rgba_from_plate(plate, box))
    save_rgba(OUT / "shot08-shadow.png", shadow_rgba(plate, bg, shadow))
    rest = composite_layers(
        bg,
        [
            shadow_rgba(plate, bg, shadow),
            rgba_from_plate(plate, body),
            rgba_from_plate(plate, upper),
            rgba_from_plate(plate, fore),
            rgba_from_plate(plate, box),
        ],
    )
    reports.append(write_shot_qa("08", plate, bg, rest, body | arm | box | shadow))

    # ----- Shot 09 -----
    plate = load_rgb(ASSETS / "shot09-plate.png")
    bg = load_rgb(OUT / "shot09-bg.png")
    guide = alpha_mask(V2 / "shot09-figure.png") | alpha_mask(V2 / "shot09-box.png")
    matte = solid_matte(plate, bg, guide, 7)
    box_region = poly_mask([(980, 470), (1460, 500), (1490, 900), (1040, 930), (960, 700)])
    lum = plate.astype(np.int16).sum(2)
    # Carton faces are cream; hands stay with the arms where they overlap the near edge.
    hands = matte & poly_mask([(900, 560), (1120, 540), (1160, 820), (900, 840)]) & (lum < 280)
    box = matte & box_region & (lum > 180) & ~hands
    box = fill_holes(close_mask(box, 7)) & box_region
    body = matte & ~box
    feet = body & (yy >= 900)
    rear = body & (xx < 760) & (yy >= 700)
    front = body & (xx >= 860) & (yy >= 760) & ~box
    torso = body & (yy <= 760) & (yy >= 280)
    arms = body & (xx >= 780) & (yy <= 820) & (yy >= 360)
    # Overlaps at ankle, hip, and shoulder.
    rear |= body & (xx < 700) & (yy >= 880)
    torso |= body & (yy >= 620) & (yy <= 760) & (xx < 980)
    arms |= hands
    shadow = contact_shadow(plate, bg, body | box)
    save_rgba(OUT / "shot09-figure.png", rgba_from_plate(plate, body))
    save_rgba(OUT / "shot09-box.png", rgba_from_plate(plate, box))
    save_rgba(OUT / "shot09-part-feet.png", rgba_from_plate(plate, feet))
    save_rgba(OUT / "shot09-part-leg-rear.png", rgba_from_plate(plate, rear | feet & (xx < 760)))
    save_rgba(OUT / "shot09-part-leg-front.png", rgba_from_plate(plate, front))
    save_rgba(OUT / "shot09-part-torso.png", rgba_from_plate(plate, torso))
    save_rgba(OUT / "shot09-part-arms.png", rgba_from_plate(plate, arms))
    save_rgba(OUT / "shot09-shadow.png", shadow_rgba(plate, bg, shadow))
    rest = composite_layers(
        bg,
        [shadow_rgba(plate, bg, shadow), rgba_from_plate(plate, body), rgba_from_plate(plate, box)],
    )
    reports.append(write_shot_qa("09", plate, bg, rest, body | box | shadow))

    # ----- Shot 10 -----
    plate = load_rgb(ASSETS / "shot10-plate.png")
    bg = load_rgb(OUT / "shot10-bg.png")
    guide = (
        alpha_mask(V2 / "shot10-figure.png")
        | alpha_mask(V2 / "shot10-scanner.png")
        | alpha_mask(V2 / "shot10-box.png")
        | alpha_mask(V2 / "shot10-scanlight.png")
    )
    matte = solid_matte(plate, bg, guide, 7)
    scanner_region = poly_mask([(860, 500), (1000, 488), (1188, 530), (1196, 760), (980, 800), (850, 700)])
    scanner = matte & scanner_region
    scanner = close_mask(scanner, 5) & dilate(scanner_region, 2)
    box_region = poly_mask([(1128, 600), (1320, 580), (1600, 600), (1610, 930), (1130, 950)])
    box = matte & box_region & ~scanner
    box = fill_holes(close_mask(box, 5)) & dilate(box_region, 2)
    beam = alpha_mask(V2 / "shot10-scanlight.png") | (
        (plate[:, :, 0] > 90) & (plate[:, :, 0] > plate[:, :, 1] + 30) & (plate[:, :, 0] > plate[:, :, 2] + 30) & scanner_region
    )
    # Keep the scan beam as its own layer, sampled from the plate.
    beam_rgba = rgba_from_plate(plate, beam & ~scanner)
    body = matte & ~scanner & ~box
    wrist = matte & poly_mask([(880, 600), (1040, 580), (1060, 780), (880, 800)])
    body |= wrist & ~box
    save_rgba(OUT / "shot10-figure.png", rgba_from_plate(plate, body))
    save_rgba(OUT / "shot10-scanner.png", rgba_from_plate(plate, scanner | (wrist & scanner_region)))
    save_rgba(OUT / "shot10-box.png", rgba_from_plate(plate, box))
    save_rgba(OUT / "shot10-scanlight.png", beam_rgba)
    rest = composite_layers(
        bg,
        [
            rgba_from_plate(plate, body),
            rgba_from_plate(plate, box),
            rgba_from_plate(plate, scanner | (wrist & scanner_region)),
            beam_rgba,
        ],
    )
    reports.append(write_shot_qa("10", plate, bg, rest, body | box | scanner | beam))

    # ----- Shot 11 -----
    plate = load_rgb(ASSETS / "shot11-plate.png")
    bg = load_rgb(OUT / "shot11-bg.png")
    guide = alpha_mask(V2 / "shot11-figure.png") | alpha_mask(V2 / "shot11-headhand.png")
    figure = solid_matte(plate, bg, guide, 9)
    # Table cream must not remain inside the silhouette.
    table = (plate[:, :, 0] > 170) & (plate[:, :, 1] > 160) & (plate[:, :, 2] > 130) & (yy > 620) & (xx > 700)
    figure &= ~table
    figure = fill_holes(close_mask(figure, 5))
    figure &= ~table
    head_region = poly_mask([(700, 20), (1280, 20), (1300, 560), (1180, 640), (740, 620), (680, 260)])
    head = figure & head_region
    body = figure & ~close_mask(head_region, 3)
    # Neck and collar stay on the body under the moving head.
    body |= figure & poly_mask([(820, 500), (1120, 500), (1140, 680), (800, 680)])
    save_rgba(OUT / "shot11-figure.png", rgba_from_plate(plate, body | (figure & ~head)))
    save_rgba(OUT / "shot11-headhand.png", rgba_from_plate(plate, head))
    # Rest uses the full solid figure so the silhouette stays closed.
    save_rgba(OUT / "shot11-figure-solid.png", rgba_from_plate(plate, figure))
    rest = composite_layers(bg, [rgba_from_plate(plate, figure)])
    reports.append(write_shot_qa("11", plate, bg, rest, figure))

    # ----- Shot 12 -----
    plate = load_rgb(ASSETS / "shot12-plate.png")
    bg = load_rgb(OUT / "shot12-bg.png")
    guide = alpha_mask(V2 / "shot12-figure.png")
    figure = solid_matte(plate, bg, guide, 7)
    shadow = contact_shadow(plate, bg, figure)
    # Existing shadow layer may hold the plate contact. Prefer recovered plate shadow.
    torso = figure & (yy <= 800)
    hip = figure & (yy >= 760) & (yy <= 820)
    leg_l = figure & (yy >= 780) & (xx <= 600)
    leg_r = figure & (yy >= 780) & (xx >= 560)
    save_rgba(OUT / "shot12-figure.png", rgba_from_plate(plate, figure))
    save_rgba(OUT / "shot12-torso.png", rgba_from_plate(plate, torso | hip))
    save_rgba(OUT / "shot12-leg-l.png", rgba_from_plate(plate, leg_l | hip))
    save_rgba(OUT / "shot12-leg-r.png", rgba_from_plate(plate, leg_r | hip))
    save_rgba(OUT / "shot12-shadow.png", shadow_rgba(plate, bg, shadow))
    rest = composite_layers(bg, [shadow_rgba(plate, bg, shadow), rgba_from_plate(plate, figure)])
    reports.append(write_shot_qa("12", plate, bg, rest, figure | shadow))

    (QA / "layer_qa.json").write_text(json.dumps(reports, indent=2), encoding="utf-8")
    for row in reports:
        print(row)


if __name__ == "__main__":
    build()
