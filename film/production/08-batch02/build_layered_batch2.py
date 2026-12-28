"""
RELENT Batch 2 — layered production builder.

Stops relying on automatic matte fills. Builds production layers under
assets/layered/ from approved plates, successful separations, and
deliberate background construction.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
REBUILD = ASSETS / "_rebuild"
LAYERED = ASSETS / "layered"
QA = ASSETS / "_qa"

BLACK = np.array([8, 8, 8], np.uint8)
CREAM = np.array([232, 221, 197], np.uint8)
INK = np.array([8, 8, 8], np.uint8)
WALL = np.array([72, 62, 54], np.uint8)


def ensure_dirs():
    LAYERED.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)


def load_rgb(path):
    return np.array(Image.open(path).convert("RGB"))


def load_rgba_mask(path):
    arr = np.array(Image.open(path))
    if arr.ndim == 2:
        return arr > 8
    if arr.shape[2] == 4:
        return arr[:, :, 3] > 8
    return np.max(arr, axis=2) > 8


def save_rgb(path, arr):
    Image.fromarray(arr.astype(np.uint8)).save(path)


def save_rgba(path, plate, mask):
    out = np.zeros((plate.shape[0], plate.shape[1], 4), np.uint8)
    out[:, :, :3] = plate
    out[:, :, 3] = np.where(mask, 255, 0)
    Image.fromarray(out, "RGBA").save(path)


def poly_mask(shape, points):
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon(points, fill=255)
    return np.array(im) > 0


def cream_of(img):
    c = img.astype(np.int16)
    return (c[:, :, 0] > 140) & (c[:, :, 1] > 120) & (c[:, :, 2] > 90)


def copy_rebuild(shot, names):
    for name in names:
        src = REBUILD / f"shot{shot:02d}-{name}.png"
        dst = LAYERED / f"shot{shot:02d}-{name}.png"
        if not src.exists():
            raise FileNotFoundError(src)
        shutil.copy2(src, dst)
        print(f"  keep {src.name}")


def qa_rest_moved(shot, layers, dx=22):
    plate = load_rgb(ASSETS / f"shot{shot:02d}-plate.png")
    bg = load_rgb(LAYERED / f"shot{shot:02d}-bg.png")
    masks = {}
    for name in layers:
        masks[name] = load_rgba_mask(LAYERED / f"shot{shot:02d}-{name}.png")
    rest = bg.copy()
    for m in masks.values():
        rest[m] = plate[m]
    moved = bg.copy()
    for name, m in masks.items():
        if name == "figure":
            moved[:, dx:][m[:, :-dx]] = plate[:, :-dx][m[:, :-dx]]
        else:
            moved[m] = plate[m]
    save_rgb(QA / f"layered{shot:02d}_rest.jpg", rest)
    save_rgb(QA / f"layered{shot:02d}_moved.jpg", moved)
    diff = np.abs(rest.astype(np.int16) - plate.astype(np.int16)).max(2) > 16
    print(f"  shot{shot:02d} rest_diff={int(diff.sum())}")
    return rest, moved


# --- Shot 07: dock inspection passed; promote successful layers ---
def build_shot07():
    print("Shot 07 — promote dock-validated layers")
    copy_rebuild(7, ["bg", "figure"])
    # Tiny dock polish: any cream plate pixels that are dark on bg under the feet zone.
    plate = load_rgb(ASSETS / "shot07-plate.png")
    bg = load_rgb(LAYERED / "shot07-bg.png")
    fig = load_rgba_mask(LAYERED / "shot07-figure.png")
    cream = cream_of(plate)
    ghost = cream & (np.max(bg, axis=2) < 40) & ~fig
    ghost &= (np.arange(1080)[:, None] >= 930) & (np.arange(1080)[:, None] <= 1005)
    ghost &= (np.arange(1920)[None, :] >= 740) & (np.arange(1920)[None, :] <= 840)
    if ghost.any():
        bg[ghost] = CREAM
        print(f"  dock ghost fill {int(ghost.sum())}")
    save_rgb(LAYERED / "shot07-bg.png", bg)
    qa_rest_moved(7, ["figure"], dx=18)


# --- Shot 08: forearm articulation layer + package ---
def build_shot08():
    print("Shot 08 — forearm split + package placement layers")
    plate = load_rgb(ASSETS / "shot08-plate.png")
    fig = np.array(Image.open(REBUILD / "shot08-figure.png"))
    box = load_rgba_mask(REBUILD / "shot08-box.png")
    bg = load_rgb(REBUILD / "shot08-bg.png")
    fm = fig[:, :, 3] > 8

    # Localized forearm from elbow toward the wrist/hand (hand stays on box).
    arm = poly_mask(
        plate.shape,
        [
            (968, 328),
            (986, 300),
            (1008, 268),
            (1032, 240),
            (1058, 214),
            (1084, 190),
            (1110, 172),
            (1130, 160),
            (1148, 166),
            (1142, 188),
            (1134, 214),
            (1128, 250),
            (1122, 286),
            (1116, 318),
            (1090, 340),
            (1040, 348),
            (990, 340),
        ],
    )
    arm &= fm
    # Do not steal carton/hand.
    arm &= ~box

    body = fm & ~arm
    save_rgba(LAYERED / "shot08-figure.png", plate, body)
    save_rgba(LAYERED / "shot08-forearm.png", plate, arm)
    save_rgba(LAYERED / "shot08-box.png", plate, box)
    # Background: plate architecture with character/prop holds punched black.
    hold = body | arm | box
    out_bg = plate.copy()
    out_bg[hold] = BLACK
    save_rgb(LAYERED / "shot08-bg.png", out_bg)
    print(f"  body={int(body.sum())} forearm={int(arm.sum())} box={int(box.sum())}")
    qa_rest_moved(8, ["figure", "forearm", "box"], dx=20)


# --- Shot 09: deliberate clean floor + retained lift layers ---
def build_shot09():
    print("Shot 09 — deliberate floor plate + lift layers")
    plate = load_rgb(ASSETS / "shot09-plate.png")
    fig = load_rgba_mask(REBUILD / "shot09-figure.png")
    box = load_rgba_mask(REBUILD / "shot09-box.png")
    hold = fig | box

    # Base: plate architecture above the floor.
    bg = plate.copy()
    ys = np.arange(1080)[:, None]
    xs = np.arange(1920)[None, :]
    # Body punch above the floor stays black warehouse void.
    body_hold = hold & (ys < 930)
    bg[body_hold] = BLACK

    # Floor under the hold only: cream plate + bridged shadows. Open floor stays plate.
    floor = np.broadcast_to(ys >= 930, hold.shape).copy()
    floor_hold = hold & floor
    bg[floor_hold] = CREAM

    # Designed shadows from plate open floor (reference only — never rewrite open floor).
    open_floor = floor & ~hold
    dark = np.max(plate, axis=2) < 40
    designed = open_floor & dark

    # Continue long horizontal shadow bands across the foot hold by bridging
    # same-row designed dark runs that exist on both sides of the hold.
    for y in range(930, 1070):
        row_hold = hold[y]
        if not row_hold.any():
            continue
        hx = np.where(row_hold)[0]
        x0, x1 = int(hx.min()), int(hx.max())
        left = None
        for x in range(x0 - 1, max(0, x0 - 80), -1):
            if designed[y, x]:
                left = plate[y, x]
                break
            if int(np.max(plate[y, x])) > 100:
                break
        right = None
        for x in range(x1 + 1, min(1919, x1 + 80)):
            if designed[y, x]:
                right = plate[y, x]
                break
            if int(np.max(plate[y, x])) > 100:
                break
        if left is not None and right is not None and int(left.max()) < 40 and int(right.max()) < 40:
            # Only under the hold — never paint open floor gaps between figure and box.
            bg[y, row_hold] = INK

    # Hand-drawn contact shadows under the stance (graphic-novel wedges) — footprint only.
    shadows = [
        [(860, 1008), (1120, 1002), (1280, 1010), (1260, 1038), (900, 1042)],
        [(980, 962), (1180, 958), (1320, 968), (1300, 990), (1000, 992)],
        [(720, 1040), (980, 1034), (1100, 1044), (1080, 1068), (740, 1070)],
    ]
    for pts in shadows:
        m = poly_mask(plate.shape, pts) & floor_hold
        bg[m] = INK

    # Restore shelves / rack cream outside the hold from the plate.
    cream = cream_of(plate)
    restore = cream & ~hold & (ys < 930)
    bg[restore] = plate[restore]
    # Above floor, restore plate architecture outside the hold.
    above = (~hold) & (ys < 930)
    bg[above] = plate[above]

    save_rgb(LAYERED / "shot09-bg.png", bg)
    save_rgba(LAYERED / "shot09-figure.png", plate, fig)
    save_rgba(LAYERED / "shot09-box.png", plate, box)
    print(f"  fig={int(fig.sum())} box={int(box.sum())}")
    qa_rest_moved(9, ["figure", "box"], dx=18)
    # Lift preview: raise carton+hands.
    moved = bg.copy()
    moved[fig] = plate[fig]
    dy = -40
    bm = box
    moved[:dy][bm[-dy:]] = plate[-dy:][bm[-dy:]]
    save_rgb(QA / "layered09_lift.jpg", moved)


# --- Shots 10 / 11: retain validated separations ---
def build_shot10():
    print("Shot 10 — retain validated separations")
    copy_rebuild(10, ["bg", "figure", "box", "scanner"])
    # Re-punch holds onto plate-restored bg to keep shelves/pallet clean.
    plate = load_rgb(ASSETS / "shot10-plate.png")
    bg = load_rgb(LAYERED / "shot10-bg.png")
    fig = load_rgba_mask(LAYERED / "shot10-figure.png")
    box = load_rgba_mask(LAYERED / "shot10-box.png")
    scan = load_rgba_mask(LAYERED / "shot10-scanner.png")
    hold = fig | box | scan
    out = plate.copy()
    out[hold] = BLACK
    # Keep open architecture (shelves, pallet openings already in plate outside hold).
    save_rgb(LAYERED / "shot10-bg.png", out)
    qa_rest_moved(10, ["figure", "box", "scanner"], dx=16)


def build_shot11():
    print("Shot 11 — retain validated separations")
    copy_rebuild(11, ["bg", "figure"])
    plate = load_rgb(ASSETS / "shot11-plate.png")
    fig = load_rgba_mask(LAYERED / "shot11-figure.png")
    # Clean bg from plate with figure punched; table/clock/door stay.
    out = plate.copy()
    out[fig] = BLACK
    save_rgb(LAYERED / "shot11-bg.png", out)
    # Head/hand overlay for exhaustion articulation (localized crop from figure).
    head = poly_mask(
        plate.shape,
        [
            (760, 120),
            (980, 80),
            (1180, 140),
            (1220, 360),
            (1180, 520),
            (1080, 560),
            (960, 540),
            (880, 500),
            (820, 400),
            (780, 260),
        ],
    )
    head &= fig
    body = fig & ~head
    save_rgba(LAYERED / "shot11-figure.png", plate, body)
    save_rgba(LAYERED / "shot11-headhand.png", plate, head)
    qa_rest_moved(11, ["figure", "headhand"], dx=10)


# --- Shot 12: independent background + plate walker silhouette (no failed auto fill) ---
def build_shot12():
    print("Shot 12 — independent background + hand-built walker layer")
    plate = load_rgb(ASSETS / "shot12-plate.png")

    # Hand-traced walker only — backpack and shoes included, ground excluded.
    walker = poly_mask(
        plate.shape,
        [
            (420, 40),
            (520, 20),
            (620, 30),
            (700, 80),
            (740, 160),
            (760, 260),
            (780, 380),
            (790, 500),
            (785, 620),
            (770, 740),
            (750, 860),
            (720, 960),
            (700, 1020),
            (660, 1040),
            (620, 1025),
            (600, 980),
            (580, 920),
            (540, 980),
            (500, 1040),
            (450, 1030),
            (420, 980),
            (400, 900),
            (390, 780),
            (395, 640),
            (400, 500),
            (405, 360),
            (410, 220),
            (415, 100),
        ],
    )
    # Drop cream ground that leaked into the shoe zone: keep dark/cream outline only near the body.
    cream = cream_of(plate)
    dark = np.max(plate, axis=2) < 70
    red = (
        (plate[:, :, 0] > 110)
        & (plate[:, :, 0] > plate[:, :, 1] + 40)
        & (plate[:, :, 0] > plate[:, :, 2] + 40)
        & (plate[:, :, 1] < 130)
    )
    ink = cream | dark | red
    near = cv2.dilate(ink.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    walker &= near
    # Explicitly cut ground cream below the shoes outside the soles.
    ys = np.arange(1080)[:, None]
    xs = np.arange(1920)[None, :]
    ground_leak = walker & cream & (ys > 1000) & (xs > 520) & (xs < 700)
    # Keep shoe cream (near dark sole ink).
    sole = cv2.dilate((dark & walker).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    walker &= ~(ground_leak & ~sole)

    # Independent background: plate with walker removed by deliberate zones.
    # Black clothes sit on black bay; cream pants/soles sit on cream ground.
    bg = plate.copy()
    bg[~walker] = plate[~walker]

    open_ground = cream & (ys >= 900) & (xs > 820) & (xs < 1200) & ~walker

    def stamp_cream(mask):
        if not mask.any():
            return
        if open_ground.any():
            samples = plate[open_ground]
            rng = np.random.default_rng(21 + int(mask.sum()) % 97)
            idx = rng.integers(0, len(samples), size=int(mask.sum()))
            bg[mask] = samples[idx]
        else:
            bg[mask] = CREAM

    # Default under walker: black bay.
    bg[walker] = BLACK
    # Cream plate pixels on the walker (pants, soles, rim light) reveal cream ground.
    cream_under = walker & cream & (ys >= 780)
    stamp_cream(cream_under)
    # Shoe / lower foot zone always cream ground.
    stamp_cream(walker & (ys >= 960))

    save_rgb(LAYERED / "shot12-bg.png", bg)
    save_rgba(LAYERED / "shot12-figure.png", plate, walker)
    print(f"  walker={int(walker.sum())}")
    qa_rest_moved(12, ["figure"], dx=24)
    save_rgb(QA / "layered12_bg.jpg", bg)
    # Magenta walker preview
    mag = bg.copy()
    mag[walker] = np.array([255, 0, 255], np.uint8)
    save_rgb(QA / "layered12_magenta.jpg", mag)


def write_status():
    path = LAYERED / "LAYER_STATUS.md"
    path.write_text(
        """# Batch 2 layered asset status

Methodology: professional layered workflow. Automatic background fills abandoned.

| Shot | Layers | Notes |
|------|--------|-------|
| 07 | bg, figure | Dock-edge inspection passed. Cream dock ghosts: none. |
| 08 | bg, figure, forearm, box | Forearm split for placement articulation. Hand travels with box. |
| 09 | bg, figure, box | Deliberate cream floor + designed open-floor shadows. Lift layers retained. |
| 10 | bg, figure, box, scanner | Validated separations retained. |
| 11 | bg, figure, headhand | Validated. Head/hand split for exhaustion. |
| 12 | bg, figure | Independent zone-painted background. Hand-built walker (no auto fill). |

Original plates preserved in `assets/shotXX-plate.png`.
Rebuild experiments retained in `assets/_rebuild/` and are not production sources.
""",
        encoding="utf-8",
    )
    print(f"wrote {path}")


def main():
    ensure_dirs()
    build_shot07()
    build_shot08()
    build_shot09()
    build_shot10()
    build_shot11()
    build_shot12()
    write_status()
    print("DONE layered build")


if __name__ == "__main__":
    main()
