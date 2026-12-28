"""Rebuild solid Batch 2 character layers on the approved warehouse backgrounds.

Uses historical hand-cleaned silhouettes as the opaque cores. Architecture that
still matches the approved background is removed without punching holes in dark
clothing. Locked plates, layered_v2, _prev_polish, layered_v51, and After Effects
checkpoints are not modified.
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
HOLD_DIR = ASSETS / "backgrounds_approved_review" / "RELENT_Batch02_backgrounds_review" / "QA_masks"
POLISH = ASSETS / "_prev_polish"
V2 = ASSETS / "layered_v2"
OUT = ASSETS / "layered_approved"
QA = ROOT / "review" / "approved_layer_qa"
W, H = 1920, 1080
MAG = np.array([180, 40, 160], np.uint8)


def load_rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"))


def load_alpha(path: Path) -> np.ndarray:
    if not path.exists():
        return np.zeros((H, W), bool)
    return np.asarray(Image.open(path).convert("RGBA"))[:, :, 3] > 20


def load_hold(shot: str) -> np.ndarray:
    raw = np.asarray(Image.open(HOLD_DIR / f"shot{shot}-reconstruction-hold.png"))
    return raw.astype(bool) if raw.ndim == 2 else raw[:, :, 0] > 0


def save_rgba(path: Path, rgba: np.ndarray) -> None:
    Image.fromarray(rgba.astype(np.uint8), "RGBA").save(path)


def rgba_from_plate(plate: np.ndarray, mask: np.ndarray) -> np.ndarray:
    out = np.zeros((H, W, 4), np.uint8)
    out[:, :, :3] = plate
    out[:, :, 3] = np.where(mask, 255, 0).astype(np.uint8)
    out[~mask, :3] = 0
    return out


def close(mask: np.ndarray, k: int) -> np.ndarray:
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, ker).astype(bool)


def dilate(mask: np.ndarray, k: int) -> np.ndarray:
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.dilate(mask.astype(np.uint8), ker).astype(bool)


def erode(mask: np.ndarray, k: int) -> np.ndarray:
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.erode(mask.astype(np.uint8), ker).astype(bool)


def fill_holes(mask: np.ndarray) -> np.ndarray:
    inv = (~mask).astype(np.uint8)
    flood = inv.copy()
    cv2.floodFill(flood, None, (0, 0), 2)
    return mask | (flood == 1)


def keep_largest(mask: np.ndarray, count: int = 1, min_area: int = 40) -> np.ndarray:
    num, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    if num <= 1:
        return mask
    order = np.argsort(stats[1:, cv2.CC_STAT_AREA])[::-1]
    keep = np.zeros_like(mask)
    kept = 0
    for idx in order:
        area = int(stats[idx + 1, cv2.CC_STAT_AREA])
        if area < min_area:
            continue
        keep |= labels == (idx + 1)
        kept += 1
        if kept >= count:
            break
    return keep


def poly(points) -> np.ndarray:
    mask = np.zeros((H, W), np.uint8)
    cv2.fillPoly(mask, [np.array(points, np.int32)], 1)
    return mask.astype(bool)


def over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    canvas = Image.fromarray(dst).convert("RGBA")
    canvas = Image.alpha_composite(canvas, Image.fromarray(src, "RGBA"))
    return np.asarray(canvas.convert("RGB"))


def plate_diff(plate: np.ndarray, bg: np.ndarray) -> np.ndarray:
    return np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2)


def cream_mask(plate: np.ndarray) -> np.ndarray:
    return (plate[:, :, 0] > 148) & (plate[:, :, 1] > 128) & (plate[:, :, 2] > 96)


def red_mask(plate: np.ndarray) -> np.ndarray:
    return (
        (plate[:, :, 0] > 80)
        & (plate[:, :, 0] > plate[:, :, 1] + 22)
        & (plate[:, :, 0] > plate[:, :, 2] + 22)
    )


def skin_mask(plate: np.ndarray) -> np.ndarray:
    lum = plate.astype(np.int16).sum(axis=2)
    return (plate[:, :, 0] > 130) & (plate[:, :, 1] > 100) & (plate[:, :, 2] > 72) & (lum > 340)


def historical_solid(paths: list[Path]) -> np.ndarray:
    mask = np.zeros((H, W), bool)
    for path in paths:
        mask |= load_alpha(path)
    return fill_holes(close(mask, 5))


def character_marks(plate: np.ndarray, diff: np.ndarray) -> np.ndarray:
    cream = cream_mask(plate)
    red = red_mask(plate)
    skin = skin_mask(plate)
    return (cream | red | skin) & (diff > 14)


def solidify_character(
    seed: np.ndarray,
    plate: np.ndarray,
    bg: np.ndarray,
    hold: np.ndarray,
    recover: int = 14,
) -> np.ndarray:
    """Keep the historical opaque core, drop matching architecture, fill the body."""
    diff = plate_diff(plate, bg)
    cream = cream_mask(plate)
    solid = fill_holes(close(seed, 5))
    solid &= dilate(hold, 18)

    marks = character_marks(plate, diff) & dilate(solid, 8)
    # Cream architecture that still matches the approved background is not character drawing.
    arch_cream = solid & cream & (diff <= 18) & ~dilate(marks, 2)
    solid = solid & ~arch_cream

    # Recover character ink the historical matte missed, only next to the core.
    recovered = dilate(hold, 6) & (diff > 16) & dilate(solid | marks, recover) & ~cream_mask(bg)
    # Do not recover shelf/table cream that belongs to the approved background.
    recovered &= ~((cream) & (diff <= 16))
    solid |= recovered | marks

    envelope = fill_holes(close(dilate(marks, 5) | erode(solid, 2), 9))
    envelope &= dilate(solid, 6)
    body = fill_holes(close(solid | envelope, 5))
    body &= dilate(hold, 18)

    # Drop leftover matching-bg fringe that sits outside the filled character body.
    interior = erode(body, 2)
    fringe = body & (diff <= 12) & ~interior & ~marks & ~dilate(marks, 3)
    body &= ~fringe
    body = fill_holes(close(body, 5))
    body = keep_largest(body, 1, 80)
    return fill_holes(body)


def solid_prop(seed: np.ndarray, region: np.ndarray, plate: np.ndarray, bg: np.ndarray) -> np.ndarray:
    diff = plate_diff(plate, bg)
    cream = cream_mask(plate)
    lum = plate.astype(np.int16).sum(axis=2)
    ink = lum < 95
    raw = region & (dilate(seed, 4) | ((diff > 16) & (cream | ink | (lum > 220))))
    raw = fill_holes(close(raw, 7))
    raw &= dilate(region, 8)
    raw = keep_largest(raw, 1, 60)
    # Drop matching architecture cream that leaked into the prop hold.
    raw &= ~((cream) & (diff <= 14) & ~dilate(seed, 2))
    return fill_holes(close(raw, 5))


def contact_shadow(plate: np.ndarray, bg: np.ndarray, figure: np.ndarray) -> np.ndarray:
    ys, xs = np.where(figure)
    if len(xs) == 0:
        return np.zeros((H, W), bool)
    y1 = int(ys.max())
    band = np.zeros((H, W), bool)
    band[max(0, y1 - 46) : min(H, y1 + 18), max(0, int(xs.min()) - 40) : min(W, int(xs.max()) + 40)] = True
    darker = plate.astype(np.int16).sum(2) + 16 < bg.astype(np.int16).sum(2)
    shadow = band & darker & ~figure
    return close(shadow, 5)


def shadow_rgba(plate: np.ndarray, bg: np.ndarray, mask: np.ndarray) -> np.ndarray:
    out = np.zeros((H, W, 4), np.uint8)
    if not mask.any():
        return out
    delta = np.clip(bg.astype(np.int16) - plate.astype(np.int16), 0, 255).max(axis=2)
    alpha = np.zeros((H, W), np.uint8)
    alpha[mask] = np.clip(delta[mask] * 2, 36, 190).astype(np.uint8)
    out[:, :, :3] = plate
    out[:, :, 3] = alpha
    out[alpha == 0, :3] = 0
    return out


def write_magenta(path: Path, plate: np.ndarray, mask: np.ndarray) -> None:
    vis = np.zeros((H, W, 3), np.uint8)
    vis[:] = MAG
    vis[mask] = plate[mask]
    Image.fromarray(vis).save(path)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return
    Image.fromarray(vis).crop(
        (
            max(0, int(xs.min()) - 24),
            max(0, int(ys.min()) - 24),
            min(W, int(xs.max()) + 24),
            min(H, int(ys.max()) + 24),
        )
    ).save(path.with_name(path.stem + "-crop.png"))


def open_cavities(mask: np.ndarray) -> int:
    filled = fill_holes(close(mask, 9))
    return int((filled & ~mask).sum())


def write_qa(shot: str, plate: np.ndarray, bg: np.ndarray, rest: np.ndarray, figure: np.ndarray) -> dict:
    rest_vs_plate = np.abs(rest.astype(np.int16) - plate.astype(np.int16)).max(axis=2)
    rest_vs_bg = np.abs(rest.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    diff = plate_diff(plate, bg)
    hold = load_hold(shot)
    outside = ~dilate(figure, 8)
    uncovered = hold & (diff > 18) & (rest_vs_plate > 14)
    report = {
        "shot": shot,
        "figure_px": int(figure.sum()),
        "holes_px": int((fill_holes(figure) & ~figure).sum()),
        "open_cavities_px": open_cavities(figure),
        "rest_vs_plate_inside": int(((rest_vs_plate > 12) & figure).sum()),
        "rest_vs_bg_outside": int(((rest_vs_bg > 8) & outside).sum()),
        "rest_vs_plate_full": int((rest_vs_plate > 14).sum()),
        "uncovered_hold_px": int(uncovered.sum()),
        "rest_vs_plate_max_inside": int(rest_vs_plate[figure].max()) if figure.any() else 0,
    }
    Image.fromarray(rest).save(QA / f"shot{shot}-rest.png")
    write_magenta(QA / "solid" / f"shot{shot}-figure.png", plate, figure)
    Image.fromarray(np.where(figure, 255, 0).astype(np.uint8)).save(QA / "alpha" / f"shot{shot}-figure-alpha.png")
    heat = np.zeros((H, W, 3), np.uint8)
    heat[rest_vs_plate > 12] = (220, 32, 32)
    Image.fromarray(heat).save(QA / f"shot{shot}-rest-diff.png")
    return report


def build_shot(shot: str) -> dict:
    plate = load_rgb(ASSETS / f"shot{shot}-plate.png")
    bg = load_rgb(OUT / f"shot{shot}-bg.png")
    hold = load_hold(shot)
    yy = np.arange(H)[:, None]
    xx = np.arange(W)[None, :]
    layers: list[np.ndarray] = []

    if shot == "07":
        figure = solidify_character(
            historical_solid([V2 / "shot07-figure.png", POLISH / "shot07-figure.png"]),
            plate,
            bg,
            hold,
            recover=8,
        )
        shadow = contact_shadow(plate, bg, figure)
        torso = figure & (yy <= 948)
        hip = figure & (yy >= 928) & (yy <= 962)
        leg_l = figure & (yy >= 934) & (xx <= 778)
        leg_r = figure & (yy >= 934) & (xx >= 766)
        save_rgba(OUT / "shot07-figure.png", rgba_from_plate(plate, figure))
        save_rgba(OUT / "shot07-torso.png", rgba_from_plate(plate, torso | hip))
        save_rgba(OUT / "shot07-leg-l.png", rgba_from_plate(plate, leg_l | hip))
        save_rgba(OUT / "shot07-leg-r.png", rgba_from_plate(plate, leg_r | hip))
        save_rgba(OUT / "shot07-shadow.png", shadow_rgba(plate, bg, shadow))
        truck_src = V2 / "shot07-truck.png"
        if truck_src.exists():
            shutil.copy2(truck_src, OUT / "shot07-truck.png")
        union = figure | shadow
        layers = [shadow_rgba(plate, bg, shadow), rgba_from_plate(plate, figure)]

    elif shot == "08":
        figure = solidify_character(
            historical_solid([POLISH / "shot08-figure.png"]),
            plate,
            bg,
            hold,
            recover=16,
        )
        box_region = poly([(1110, 4), (1450, 2), (1464, 280), (1096, 304)])
        box = solid_prop(
            load_alpha(POLISH / "shot08-box.png") | load_alpha(V2 / "shot08-box.png"),
            box_region,
            plate,
            bg,
        )
        hand = figure & poly([(1120, 54), (1296, 42), (1312, 222), (1124, 244)])
        box = fill_holes(close(box | hand, 5))
        arm_region = poly(
            [(928, 436), (990, 292), (1088, 182), (1204, 88), (1284, 128), (1216, 248), (1118, 352), (1020, 450), (942, 462)]
        )
        arm = fill_holes(close((figure | hand) & arm_region, 5))
        shoulder = figure & poly([(914, 270), (1078, 252), (1094, 436), (906, 462)])
        elbow = arm & (yy >= 184) & (yy <= 274)
        body = fill_holes(close((figure & ~arm & ~erode(box, 1)) | (shoulder & ~box), 5))
        upper = fill_holes(close((arm & (yy >= 210)) | (shoulder & arm) | elbow, 5))
        fore = fill_holes(close((arm & (yy <= 254)) | elbow | (hand & arm), 5))
        shadow = contact_shadow(plate, bg, body | arm)
        save_rgba(OUT / "shot08-figure.png", rgba_from_plate(plate, body))
        save_rgba(OUT / "shot08-upperarm.png", rgba_from_plate(plate, upper))
        save_rgba(OUT / "shot08-forearm.png", rgba_from_plate(plate, fore))
        save_rgba(OUT / "shot08-arm.png", rgba_from_plate(plate, arm | (shoulder & arm)))
        save_rgba(OUT / "shot08-box.png", rgba_from_plate(plate, box))
        save_rgba(OUT / "shot08-shadow.png", shadow_rgba(plate, bg, shadow))
        union = body | arm | box | shadow
        layers = [
            shadow_rgba(plate, bg, shadow),
            rgba_from_plate(plate, body),
            rgba_from_plate(plate, upper),
            rgba_from_plate(plate, fore),
            rgba_from_plate(plate, box),
        ]

    elif shot == "09":
        figure = solidify_character(
            historical_solid([POLISH / "shot09-figure.png"]),
            plate,
            bg,
            hold,
            recover=16,
        )
        box_region = poly([(960, 470), (1470, 500), (1504, 930), (1016, 956), (936, 700)])
        box = solid_prop(load_alpha(POLISH / "shot09-box.png"), box_region, plate, bg)
        hands = figure & poly([(860, 540), (1164, 508), (1194, 868), (846, 886)])
        box = fill_holes(close(box | (hands & dilate(box, 10)), 5))
        body = fill_holes(close(figure & ~erode(box, 2), 5))
        body |= figure & poly([(816, 556), (984, 536), (1004, 826), (796, 846)])
        body = fill_holes(close(body, 5))
        feet = body & (yy >= 900)
        rear = body & (xx < 780) & (yy >= 690)
        front = body & (xx >= 840) & (yy >= 740)
        torso = body & (yy <= 780) & (yy >= 220)
        arms = body & (xx >= 760) & (yy <= 860) & (yy >= 320)
        shadow = contact_shadow(plate, bg, body | box)
        save_rgba(OUT / "shot09-figure.png", rgba_from_plate(plate, body))
        save_rgba(OUT / "shot09-box.png", rgba_from_plate(plate, box))
        save_rgba(OUT / "shot09-part-feet.png", rgba_from_plate(plate, feet))
        save_rgba(OUT / "shot09-part-leg-rear.png", rgba_from_plate(plate, rear | (feet & (xx < 780))))
        save_rgba(OUT / "shot09-part-leg-front.png", rgba_from_plate(plate, front))
        save_rgba(OUT / "shot09-part-torso.png", rgba_from_plate(plate, torso))
        save_rgba(OUT / "shot09-part-arms.png", rgba_from_plate(plate, arms))
        save_rgba(OUT / "shot09-shadow.png", shadow_rgba(plate, bg, shadow))
        union = body | box | shadow
        layers = [shadow_rgba(plate, bg, shadow), rgba_from_plate(plate, body), rgba_from_plate(plate, box)]

    elif shot == "10":
        figure = solidify_character(
            historical_solid([POLISH / "shot10-figure.png"]),
            plate,
            bg,
            hold,
            recover=14,
        )
        scanner_region = poly([(848, 468), (1044, 456), (1224, 506), (1234, 786), (976, 826), (826, 704)])
        scanner = solid_prop(
            load_alpha(V2 / "shot10-scanner.png") | load_alpha(POLISH / "shot10-scanner.png"),
            scanner_region,
            plate,
            bg,
        )
        wrist = figure & poly([(848, 576), (1084, 556), (1104, 806), (836, 826)])
        scanner = fill_holes(close(scanner | (wrist & dilate(scanner, 12)), 5))
        box_region = poly([(1176, 556), (1690, 536), (1710, 968), (1154, 986)])
        box = solid_prop(
            load_alpha(V2 / "shot10-box.png") | load_alpha(POLISH / "shot10-box.png"),
            box_region,
            plate,
            bg,
        )
        body = fill_holes(close(figure & ~erode(scanner, 2) & ~erode(box, 2), 5))
        body |= wrist & ~box
        body = fill_holes(close(body, 5))
        red = red_mask(plate)
        beam = red & scanner_region & ~scanner
        if (V2 / "shot10-scanlight.png").exists():
            beam |= load_alpha(V2 / "shot10-scanlight.png") & red
        beam = close(beam, 3)
        shadow = np.zeros((H, W), bool)
        save_rgba(OUT / "shot10-figure.png", rgba_from_plate(plate, body))
        save_rgba(OUT / "shot10-scanner.png", rgba_from_plate(plate, scanner))
        save_rgba(OUT / "shot10-box.png", rgba_from_plate(plate, box))
        save_rgba(OUT / "shot10-scanlight.png", rgba_from_plate(plate, beam))
        union = body | scanner | box | beam
        layers = [
            rgba_from_plate(plate, body),
            rgba_from_plate(plate, box),
            rgba_from_plate(plate, scanner),
            rgba_from_plate(plate, beam),
        ]

    elif shot == "11":
        figure = solidify_character(
            historical_solid([POLISH / "shot11-figure.png"]),
            plate,
            bg,
            hold,
            recover=16,
        )
        table = poly([(1296, 628), (1700, 628), (1700, 1000), (1268, 1000)])
        cream = cream_mask(plate)
        figure &= ~(table & cream & (plate_diff(plate, bg) <= 18))
        figure = fill_holes(close(figure, 5))
        figure = keep_largest(figure, 1, 200)
        head_region = poly([(640, 0), (1320, 0), (1340, 560), (1200, 670), (700, 660), (620, 240)])
        head = fill_holes(close(figure & head_region, 5))
        body = fill_holes(close((figure & ~erode(head_region, 1)) | (figure & poly([(780, 480), (1160, 480), (1180, 720), (760, 720)])), 5))
        save_rgba(OUT / "shot11-figure.png", rgba_from_plate(plate, body))
        save_rgba(OUT / "shot11-headhand.png", rgba_from_plate(plate, head))
        save_rgba(OUT / "shot11-figure-solid.png", rgba_from_plate(plate, figure))
        union = figure
        layers = [rgba_from_plate(plate, body), rgba_from_plate(plate, head)]

    else:
        figure = solidify_character(
            historical_solid([V2 / "shot12-figure.png"]),
            plate,
            bg,
            hold,
            recover=12,
        )
        # Floor cream under the shoes belongs to the approved pavement.
        feet = figure & (yy >= 960)
        figure &= ~(feet & cream_mask(plate) & (plate_diff(plate, bg) <= 16) & ~dilate(character_marks(plate, plate_diff(plate, bg)), 2))
        figure = fill_holes(close(figure, 5))
        figure = keep_largest(figure, 1, 200)
        shadow = contact_shadow(plate, bg, figure)
        torso = figure & (yy <= 800)
        hip = figure & (yy >= 752) & (yy <= 828)
        leg_l = figure & (yy >= 772) & (xx <= 610)
        leg_r = figure & (yy >= 772) & (xx >= 548)
        save_rgba(OUT / "shot12-figure.png", rgba_from_plate(plate, figure))
        save_rgba(OUT / "shot12-torso.png", rgba_from_plate(plate, torso | hip))
        save_rgba(OUT / "shot12-leg-l.png", rgba_from_plate(plate, leg_l | hip))
        save_rgba(OUT / "shot12-leg-r.png", rgba_from_plate(plate, leg_r | hip))
        save_rgba(OUT / "shot12-shadow.png", shadow_rgba(plate, bg, shadow))
        union = figure | shadow
        layers = [shadow_rgba(plate, bg, shadow), rgba_from_plate(plate, figure)]

    rest = bg.copy()
    for layer in layers:
        rest = over(rest, layer)
    return write_qa(shot, plate, bg, rest, union)


def build() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (QA / "alpha").mkdir(parents=True, exist_ok=True)
    (QA / "solid").mkdir(parents=True, exist_ok=True)
    approved = ASSETS / "backgrounds_approved_review" / "RELENT_Batch02_backgrounds_review"
    for shot in ["07", "08", "09", "10", "11", "12"]:
        shutil.copy2(approved / f"shot{shot}-bg.png", OUT / f"shot{shot}-bg.png")
    reports = []
    for shot in ["07", "08", "09", "10", "11", "12"]:
        report = build_shot(shot)
        reports.append(report)
        print(report)
    (QA / "layer_qa.json").write_text(json.dumps(reports, indent=2), encoding="utf-8")


if __name__ == "__main__":
    build()
