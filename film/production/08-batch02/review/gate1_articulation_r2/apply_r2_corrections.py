"""Gate 1 r2 local corrections for shots 08, 10, 11, 12.

Reads the layers Gate 1 actually tested. Writes new working copies only.
Does not modify locked backgrounds, plates, ZIP extract, AEP, or the first
Gate 1 review package.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
PKG = BATCH / "assets" / "layered_repaired_chatgpt" / "RELENT_Batch02_Repaired_Review"
PARTS = PKG / "02_articulation_candidates"
CLEAN = PKG / "01_clean_poses"
BG = BATCH / "assets" / "layered_approved"
GATE1 = BATCH / "review" / "gate1_articulation"
OUT = BATCH / "review" / "gate1_articulation_r2"
BEFORE = OUT / "before_layers"
CORR = OUT / "corrected_layers"
W, H = 1920, 1080
BLACK = np.array([0, 0, 0, 255], dtype=np.uint8)


def load(path: Path) -> np.ndarray:
    im = Image.open(path).convert("RGBA")
    if im.size != (W, H):
        raise SystemExit(f"{path} is {im.size}, expected {(W, H)}")
    return np.array(im)


def save(arr: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr.astype(np.uint8), "RGBA").save(path)


def copy_before(src: Path, shot: str, name: str) -> Path:
    dst = BEFORE / shot / name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return dst


def cream_mask(a: np.ndarray, thr: int = 140) -> np.ndarray:
    vis = a[..., 3] > 40
    return vis & (a[..., :3].astype(np.int16).min(axis=2) > thr)


def opaque(a: np.ndarray, thr: int = 40) -> np.ndarray:
    return a[..., 3] > thr


def paint_black(a: np.ndarray, mask: np.ndarray) -> int:
    n = int(mask.sum())
    if n:
        a[mask] = BLACK
    return n


def clear_px(a: np.ndarray, mask: np.ndarray) -> int:
    n = int(mask.sum())
    if n:
        a[mask] = 0
    return n


def over(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    out = Image.alpha_composite(
        Image.fromarray(dst, "RGBA"), Image.fromarray(src, "RGBA")
    )
    return np.array(out)


def dilate(mask: np.ndarray, n: int) -> np.ndarray:
    if n <= 0:
        return mask
    return ndimage.binary_dilation(mask, iterations=n)


def region(y0: int, y1: int, x0: int, x1: int) -> np.ndarray:
    m = np.zeros((H, W), dtype=bool)
    m[y0:y1, x0:x1] = True
    return m


def largest_component(mask: np.ndarray) -> np.ndarray:
    labeled, n = ndimage.label(mask)
    if n == 0:
        return mask
    counts = np.bincount(labeled.ravel())
    counts[0] = 0
    return labeled == int(counts.argmax())


def copy_sources() -> dict:
    sources = {
        "shot08": {
            "shot08-body.png": GATE1 / "corrected_layers" / "shot08" / "shot08-body.png",
            "shot08-forearm-hand.png": GATE1
            / "corrected_layers"
            / "shot08"
            / "shot08-forearm-hand.png",
            "shot08-raised-arm.png": PARTS / "shot08" / "shot08-raised-arm.png",
            "shot08-upper-arm.png": PARTS / "shot08" / "shot08-upper-arm.png",
            "shot08-carton.png": PARTS / "shot08" / "shot08-carton.png",
            "shot08-contact-shadow.png": PARTS / "shot08" / "shot08-contact-shadow.png",
        },
        "shot10": {
            "shot10-body.png": PARTS / "shot10" / "shot10-body.png",
            "shot10-scan-arm.png": PARTS / "shot10" / "shot10-scan-arm.png",
            "shot10-grip-scanner.png": PARTS / "shot10" / "shot10-grip-scanner.png",
            "shot10-carton.png": PARTS / "shot10" / "shot10-carton.png",
        },
        "shot11": {
            "shot11-body.png": PARTS / "shot11" / "shot11-body.png",
            "shot11-head-support.png": PARTS / "shot11" / "shot11-head-support.png",
        },
        "shot12": {
            "shot12-contact-shadow.png": PARTS / "shot12" / "shot12-contact-shadow.png",
            "shot12-leg-far.png": PARTS / "shot12" / "shot12-leg-far.png",
            "shot12-leg-crossing.png": PARTS / "shot12" / "shot12-leg-crossing.png",
            "shot12-torso.png": PARTS / "shot12" / "shot12-torso.png",
        },
    }
    for shot, files in sources.items():
        for name, src in files.items():
            if not src.exists():
                raise SystemExit(f"missing BEFORE source {src}")
            copy_before(src, shot, name)
    return sources


def cream_or_aa(a: np.ndarray) -> np.ndarray:
    """Cream strokes plus nearby anti-aliased cream, still lighter than jacket black."""
    rgb = a[..., :3].astype(np.int16)
    vis = a[..., 3] > 24
    cream = vis & (rgb.min(axis=2) > 120)
    aa = vis & (rgb.min(axis=2) > 70) & dilate(cream, 2)
    return cream | aa


def fix_shot08() -> dict:
    body = load(BEFORE / "shot08" / "shot08-body.png")
    arm = load(BEFORE / "shot08" / "shot08-raised-arm.png")
    upper = load(BEFORE / "shot08" / "shot08-upper-arm.png")
    forearm = load(BEFORE / "shot08" / "shot08-forearm-hand.png")

    # Authoritative cream stays on the moving arm. Body keeps collar cream
    # that sits outside the arm. Overlap cream on the body becomes black
    # joint backing so rotation cannot reveal a second highlight.
    arm_cover = dilate(opaque(arm, 24), 5)
    body_dup = cream_or_aa(body) & arm_cover
    # Do not eat the visible jacket collar left of the arm cut.
    collar_keep = cream_mask(body, 140) & ~dilate(opaque(arm, 24), 1) & region(200, 340, 860, 980)
    body_dup &= ~collar_keep
    n_body = paint_black(body, body_dup)

    forearm_cover = dilate(opaque(forearm, 24), 5)
    upper_dup = cream_or_aa(upper) & forearm_cover
    n_upper = paint_black(upper, upper_dup)

    save(body, CORR / "shot08" / "shot08-body.png")
    save(upper, CORR / "shot08" / "shot08-upper-arm.png")
    for name in (
        "shot08-forearm-hand.png",
        "shot08-raised-arm.png",
        "shot08-carton.png",
        "shot08-contact-shadow.png",
    ):
        shutil.copy2(BEFORE / "shot08" / name, CORR / "shot08" / name)
    return {
        "body_cream_under_arm_to_black": n_body,
        "upper_cream_under_forearm_to_black": n_upper,
        "notes": "Authoritative cream stays on the moving arm. Body and upper-arm overlap stay as black joint backing. Carton grip and arm/carton separation are unchanged.",
    }


def fix_shot10() -> dict:
    body = load(BEFORE / "shot10" / "shot10-body.png")
    arm = load(BEFORE / "shot10" / "shot10-scan-arm.png")
    pose = load(CLEAN / "shot10-pose.png")

    shoulder = region(395, 540, 460, 720)
    pose_solid = pose[..., 3] > 40
    body_clear = body[..., 3] < 24

    # Close the magenta shoulder wedge. Fill only transparent body pixels
    # that the clean pose already occupies. Black jacket mass, not new cream.
    rest = over(body, arm)
    rest_hole = (rest[..., 3] < 24) & pose_solid & shoulder
    n_gap = paint_black(body, rest_hole)

    # Shoulder-root underlap so +/-5 stays attached. Stay inside the pose.
    arm_near = dilate(opaque(arm, 24), 12) & shoulder & pose_solid
    under = (body[..., 3] < 24) & arm_near
    n_overlap = paint_black(body, under)

    # Jacket collar cream stays on the body. Leftover sleeve cream on the
    # body is the second outline revealed at -5. Leave the scanning arm intact
    # so its shoulder cap remains the moving highlight.
    collar = largest_component(cream_mask(body, 130) & region(395, 490, 430, 700))
    body_dup = cream_or_aa(body) & dilate(opaque(arm, 24), 4) & ~dilate(collar, 1)
    # Also drop isolated cream fragments below the collar that sit on the arm cut.
    fragment = cream_or_aa(body) & region(500, 640, 600, 780) & ~collar
    n_body_cream = paint_black(body, body_dup | fragment)

    # Dim leftover sleeve trace revealed at -5. Not a cream stroke.
    rgb = body[..., :3].astype(np.int16)
    sleeve_trace = (
        (body[..., 3] > 16)
        & (rgb.max(axis=2) > 36)
        & (rgb.min(axis=2) <= 140)
        & region(498, 560, 600, 624)
    )
    n_sleeve = paint_black(body, sleeve_trace)

    # Close remaining partial-alpha seam under the collar. Do not paint cream.
    cream_body = cream_or_aa(body)
    for ang in (0, 5, -5):
        arm_r = arm if ang == 0 else np.array(
            Image.fromarray(arm, "RGBA").rotate(
                ang, resample=Image.BICUBIC, center=(568, 448), expand=False
            )
        )
        assembled = over(body, arm_r)
        seam = (
            region(400, 470, 490, 640)
            & (assembled[..., 3] < 250)
            & dilate(opaque(arm_r, 16), 3)
            & dilate(opaque(body, 16), 3)
            & ~cream_body
        )
        # Body fill stays under the moving arm. Cream collar pixels stay cream.
        paint_black(body, seam & (body[..., 3] > 0))
        paint_black(body, seam & (body[..., 3] == 0))
    n_seam = int(
        (
            region(400, 470, 490, 640)
            & (body[..., 3] == 255)
            & (body[..., :3].max(axis=2) == 0)
        ).sum()
    )

    save(body, CORR / "shot10" / "shot10-body.png")
    shutil.copy2(BEFORE / "shot10" / "shot10-scan-arm.png", CORR / "shot10" / "shot10-scan-arm.png")
    for name in ("shot10-grip-scanner.png", "shot10-carton.png"):
        shutil.copy2(BEFORE / "shot10" / name, CORR / "shot10" / name)
    return {
        "shoulder_gap_filled_black": n_gap,
        "shoulder_overlap_black": n_overlap,
        "body_duplicate_cream_to_black": n_body_cream,
        "sleeve_trace_to_black": n_sleeve,
        "seam_black_collar_box": n_seam,
        "arm_changed": False,
        "notes": "Scanning arm unchanged. Carton and grip-scanner unchanged. Grip-scanner remains wrist alternative only.",
    }


def fix_shot11() -> dict:
    body = load(BEFORE / "shot11" / "shot11-body.png")
    head = load(BEFORE / "shot11" / "shot11-head-support.png")
    clean = load(CLEAN / "shot11-character.png")

    # Body still carries collar and cuff fragments. The head-support group
    # already owns those outlines. Paint the body fragments black so a neck
    # turn cannot reveal a second cream stroke. Head-support pixels stay intact.
    join = region(540, 790, 600, 980)
    body_dup = cream_or_aa(body) & join & (
        dilate(cream_mask(head, 130), 5) | dilate(opaque(head, 24), 2)
    )
    n_dup = paint_black(body, body_dup)

    # Remaining dim collar and cuff ghosts sit under the head at rest and
    # reappear as a second stroke when the neck turns. Keep the visible
    # jacket-fold stroke that is not covered by the head.
    rgb = body[..., :3].astype(np.int16)
    red = (rgb[..., 0] > 90) & (rgb[..., 0] > rgb[..., 1] + 25) & (rgb[..., 0] > rgb[..., 2] + 25)
    lit = (body[..., 3] > 16) & (rgb.max(axis=2) > 36) & ~red
    covered = dilate(opaque(head, 16), 2)
    ghost = lit & covered & region(490, 780, 620, 990)
    n_ghost = paint_black(body, ghost)

    # Black underlap under hair and shoulder, only inside the rest silhouette,
    # so +/-3 stays connected without growing a halo.
    rest = over(body, head)
    rest_m = rest[..., 3] > 24
    hair_shoulder = region(500, 700, 580, 900)
    under = (
        dilate(opaque(head, 24), 8)
        & hair_shoulder
        & (body[..., 3] < 24)
        & rest_m
        & (clean[..., 3] > 24)
    )
    n_back = paint_black(body, under)

    # Any remaining rest hole inside the clean character at the join.
    rest2 = over(body, head)
    hole = (rest2[..., 3] < 24) & (clean[..., 3] > 40) & hair_shoulder
    n_hole = paint_black(body, hole)

    save(body, CORR / "shot11" / "shot11-body.png")
    shutil.copy2(
        BEFORE / "shot11" / "shot11-head-support.png",
        CORR / "shot11" / "shot11-head-support.png",
    )
    return {
        "body_duplicate_cream_to_black": n_dup,
        "covered_ghost_to_black": n_ghost,
        "join_backing_black": n_back,
        "join_holes_black": n_hole,
        "head_support_changed": False,
        "notes": "Head-support group unchanged. Clock, door, and table stay on the approved background.",
    }


def character_protect(layer: np.ndarray) -> np.ndarray:
    """Keep Concept B ink: cream, cream edge, red hair, and near-black."""
    rgb = layer[..., :3].astype(np.int16)
    vis = layer[..., 3] > 8
    cream = rgb.min(axis=2) > 135
    cream_aa = (rgb.min(axis=2) > 110) & dilate(vis & cream, 1)
    red = (rgb[..., 0] > 80) & (rgb[..., 0] > rgb[..., 1] + 20) & (rgb[..., 0] > rgb[..., 2] + 20)
    ink = rgb.max(axis=2) <= 40
    return vis & (cream | cream_aa | red | ink)


def warehouse_contam(layer: np.ndarray, bg: np.ndarray) -> np.ndarray:
    vis = layer[..., 3] > 8
    rgb = layer[..., :3].astype(np.int16)
    protect = character_protect(layer)
    brown = (rgb[..., 0] >= rgb[..., 1] - 4) & (rgb[..., 1] >= rgb[..., 2] - 6) & (
        (rgb[..., 0] - rgb[..., 2]) >= 6
    )
    gray = (np.abs(rgb[..., 0] - rgb[..., 1]) < 30) & (np.abs(rgb[..., 1] - rgb[..., 2]) < 30)
    mid = (rgb.max(axis=2) > 40) & (rgb.max(axis=2) < 190)
    dist = np.abs(rgb - bg[..., :3].astype(np.int16)).sum(axis=2)
    match_bg = dist < 90
    contam = vis & ~protect & mid & (brown | gray | match_bg)
    return contam


def clean_shot12_layer(layer: np.ndarray, bg: np.ndarray) -> tuple[np.ndarray, dict]:
    contam = warehouse_contam(layer, bg)
    trans = layer[..., 3] <= 8
    # Outer warehouse fringe is erased. Interior contamination returns to jacket black.
    # Red hair, cream soles, and near-black artwork stay protected.
    outer = contam & dilate(trans, 6)
    inner = contam & ~outer
    n_erase = clear_px(layer, outer)
    n_black = paint_black(layer, inner)
    return layer, {
        "erased_edge_px": n_erase,
        "interior_to_black": n_black,
    }


def fix_shot12() -> dict:
    bg = load(BG / "shot12-bg.png")
    stats = {}
    for name in ("shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"):
        layer = load(BEFORE / "shot12" / name)
        layer, st = clean_shot12_layer(layer, bg)
        save(layer, CORR / "shot12" / name)
        stats[name] = st
    shutil.copy2(
        BEFORE / "shot12" / "shot12-contact-shadow.png",
        CORR / "shot12" / "shot12-contact-shadow.png",
    )
    stats["notes"] = (
        "Approved warehouse background unchanged. Contact shadow, walker, backpack, and shoes kept. "
        "Warehouse-colored pixels on trousers, wrists, and shoe edges were erased or returned to black."
    )
    return stats


def main() -> None:
    BEFORE.mkdir(parents=True, exist_ok=True)
    CORR.mkdir(parents=True, exist_ok=True)
    copy_sources()
    report = {
        "before": {
            "shot08": "Gate 1 corrected working copies for body and forearm; ZIP articulation candidates for the other Shot 08 parts",
            "shot10": "ZIP 02_articulation_candidates",
            "shot11": "ZIP 02_articulation_candidates",
            "shot12": "ZIP 02_articulation_candidates",
        },
        "shot08": fix_shot08(),
        "shot10": fix_shot10(),
        "shot11": fix_shot11(),
        "shot12": fix_shot12(),
    }
    (CORR / "CORRECTIONS.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
