"""Finish Batch 2 source plates and overlapping character cuts.

Backgrounds are completed from measured architecture on the locked plates.
Character mattes are solid silhouettes, then recut with joint overlap.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
LAY = ASSETS / "layered_v2"
QA = ASSETS / "_qa" / "finish_pass"
INK = np.array([8, 8, 8], np.uint8)
CREAM = np.array([232, 221, 197], np.uint8)


def rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB")).copy()


def rgba(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGBA")).copy()


def save_rgb(path: Path, arr: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(path)


def save_rgba(path: Path, arr: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(path)


def cream_mask(img: np.ndarray) -> np.ndarray:
    return (img[:, :, 0] > 150) & (img[:, :, 1] > 130) & (img[:, :, 2] > 90)


def red_mask(img: np.ndarray) -> np.ndarray:
    return (img[:, :, 0] > 70) & (img[:, :, 0] > img[:, :, 1] * 1.35) & (img[:, :, 0] > img[:, :, 2] * 1.35)


def dark_mask(img: np.ndarray) -> np.ndarray:
    return img.max(axis=2) < 48


def alpha_mask(path: Path, thr: int = 12) -> np.ndarray:
    return rgba(path)[:, :, 3] > thr


def odd(size: int) -> int:
    return size if size % 2 else size + 1


def dilate(mask: np.ndarray, size: int) -> np.ndarray:
    im = Image.fromarray((mask.astype(np.uint8) * 255), "L")
    return np.asarray(im.filter(ImageFilter.MaxFilter(odd(size)))) > 0


def close(mask: np.ndarray, size: int) -> np.ndarray:
    size = odd(size)
    im = Image.fromarray((mask.astype(np.uint8) * 255), "L")
    im = im.filter(ImageFilter.MaxFilter(size)).filter(ImageFilter.MinFilter(size))
    return np.asarray(im) > 0


def poly(shape, pts) -> np.ndarray:
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def over(bg: np.ndarray, fg: np.ndarray) -> np.ndarray:
    a = fg[:, :, 3:4].astype(np.float32) / 255.0
    out = bg.astype(np.float32) * (1.0 - a) + fg[:, :, :3].astype(np.float32) * a
    return np.clip(out, 0, 255).astype(np.uint8)


def cut(plate: np.ndarray, mask: np.ndarray) -> np.ndarray:
    layer = np.zeros(plate.shape[:2] + (4,), np.uint8)
    layer[:, :, :3] = plate
    layer[:, :, 3] = np.where(mask, 255, 0)
    return layer


def largest(mask: np.ndarray, count: int = 1, min_size: int = 80) -> np.ndarray:
    labeled, n = ndimage.label(mask)
    if n == 0:
        return mask
    sizes = ndimage.sum(mask, labeled, range(1, n + 1))
    keep = np.zeros_like(mask)
    kept = 0
    for idx in np.argsort(sizes)[::-1]:
        if sizes[idx] < min_size or kept >= count:
            break
        keep |= labeled == (int(idx) + 1)
        kept += 1
    return keep


def outline_silhouette(plate, region, seeds, close_size=7):
    # Same filled-outline method that already recovered shots 09-12.
    # Seeds are unused: interior samples land on black ink before the outline closes.
    del seeds
    marks = (cream_mask(plate) | red_mask(plate)) & region
    closed = close(marks, close_size)
    filled = ndimage.binary_fill_holes(closed)
    body = filled & region
    body = ndimage.binary_dilation(body, iterations=2) & region
    body |= marks & ndimage.binary_dilation(body, iterations=3)
    body = ndimage.binary_fill_holes(body) & region
    return largest(body, 2, 400)


def continue_columns(plate, bg, hole, cream, y0, y1):
    h, w = hole.shape
    for x in range(w):
        col_hole = hole[y0:y1, x]
        if not col_hole.any():
            continue
        known = cream[y0:y1, x] & ~hole[y0:y1, x]
        if known.sum() < 8:
            continue
        # Fill a hole run only when cream continues on both sides of the gap.
        ys = np.flatnonzero(col_hole)
        start = ys[0]
        prev = ys[0]
        runs = []
        for y in ys[1:]:
            if y == prev + 1:
                prev = y
            else:
                runs.append((start, prev))
                start = prev = y
        runs.append((start, prev))
        for a, b in runs:
            above = known[max(0, a - 18) : a]
            below = known[b + 1 : min(len(known), b + 19)]
            if above.any() and below.any():
                bg[y0 + a : y0 + b + 1, x] = CREAM
    return bg


def fill_floor_rows(plate, bg, hole, cream, y0, x_limit=None):
    h, w = hole.shape
    edges = []
    for y in range(y0, h):
        known = cream[y] & ~hole[y]
        if x_limit is not None:
            known[: x_limit[0]] = False
            known[x_limit[1] :] = False
        xs = np.flatnonzero(known)
        if xs.size >= 24:
            edges.append((y, int(xs.min()), int(xs.max())))
    if not edges:
        return bg
    edge_y = np.array([e[0] for e in edges])
    edge_l = np.array([e[1] for e in edges])
    edge_r = np.array([e[2] for e in edges])
    for y in range(y0, h):
        if not hole[y].any():
            continue
        nearest = int(np.argmin(np.abs(edge_y - y)))
        left = int(edge_l[nearest])
        right = int(edge_r[nearest])
        xs = np.arange(w)
        gap = hole[y] & (xs >= left) & (xs <= right)
        bg[y, gap] = CREAM
    return bg


def paint_board(bg, hole, y0, y1, x_at, half):
    h, w = hole.shape
    for y in range(max(0, y0), min(h, y1 + 1)):
        cx = x_at(y)
        x0 = max(0, int(round(cx - half)))
        x1 = min(w - 1, int(round(cx + half)))
        sel = hole[y, x0 : x1 + 1]
        bg[y, x0 : x1 + 1][sel] = CREAM


def restore_outside(plate, bg, hole):
    out = bg.copy()
    out[~hole] = plate[~hole]
    return out


def finish_shot07():
    plate = rgb(ASSETS / "shot07-plate.png")
    bg = rgb(LAY / "shot07-bg.png")
    region = poly(plate.shape[:2], [(720, 770), (840, 770), (845, 1020), (715, 1020)])
    sil = alpha_mask(LAY / "shot07-figure.png") & region
    sil = ndimage.binary_fill_holes(close(sil, 3))
    sil = largest(sil, 1, 400)
    ys, xs = np.where(sil)
    hip = int(ys.min() + (ys.max() - ys.min()) * 0.56)
    yy = np.arange(sil.shape[0])[:, None]
    xx = np.arange(sil.shape[1])[None, :]
    mid = int(np.median(xs[ys >= hip]))
    torso = sil & (yy <= hip + 10)
    legs = sil & (yy >= hip - 12)
    leg_l = legs & (xx <= mid + 5)
    leg_r = legs & (xx >= mid - 5)
    save_rgb(LAY / "shot07-bg.png", bg)
    save_rgba(LAY / "shot07-figure.png", cut(plate, sil))
    save_rgba(LAY / "shot07-torso.png", cut(plate, torso))
    save_rgba(LAY / "shot07-leg-l.png", cut(plate, leg_l))
    save_rgba(LAY / "shot07-leg-r.png", cut(plate, leg_r))
    rest = over(bg, cut(plate, sil))
    save_rgb(QA / "bg_07.png", bg)
    save_rgb(QA / "rest_07.png", rest)
    print("07", int(sil.sum()), "hip", hip, "mid", mid)


def shot08_matte(plate):
    guide = np.zeros(plate.shape[:2], bool)
    for name in ("shot08-figure.png", "shot08-box.png", "shot08-upperarm.png", "shot08-forearm.png", "shot08-arm.png"):
        path = LAY / name
        if path.exists():
            guide |= alpha_mask(path)
    region = poly(
        plate.shape[:2],
        [(500, 1048), (520, 700), (640, 250), (860, 40), (1280, 20), (1400, 80), (1360, 280), (1240, 420), (1220, 1040)],
    )
    sil = ndimage.binary_fill_holes(close(dilate(guide & region, 5), 7)) & region
    sil = largest(sil, 2, 600)
    cream = cream_mask(plate)
    dark = dark_mask(plate)
    yy = np.arange(plate.shape[0])[:, None]
    xx = np.arange(plate.shape[1])[None, :]
    # Drop floor slab that is not part of the shoes.
    shoes = sil & (yy >= 980) & dilate(dark & sil, 9)
    floor_slab = sil & (yy >= 1005) & cream & ~dilate(shoes, 4)
    sil &= ~floor_slab
    # Drop shelf boards that continue past the hand, but keep the carton and grip.
    carton = (yy <= 250) & (xx >= 1140) & (xx <= 1400)
    hand = (yy >= 40) & (yy <= 230) & (xx >= 1120) & (xx <= 1260)
    shelf_seed = cream & (xx >= 1320) & (yy <= 400)
    shelf = cream & dilate(shelf_seed, 36)
    sil &= ~(shelf & ~carton & ~hand & (xx >= 1240) & (yy <= 360))
    sil = ndimage.binary_fill_holes(sil)
    sil |= (cream | red_mask(plate)) & dilate(sil, 3) & region & ~shelf
    sil = largest(ndimage.binary_fill_holes(sil), 2, 400)
    return sil


def finish_shot08():
    plate = rgb(ASSETS / "shot08-plate.png")
    cream = cream_mask(plate)
    sil = shot08_matte(plate)
    hole = dilate(sil, 8)
    bg = plate.copy()
    bg[hole] = INK
    bg = fill_floor_rows(plate, bg, hole, cream, 920)
    bg = continue_columns(plate, bg, hole, cream, 0, 920)
    # Diagonal board the carton rests on, fitted to the visible shelf edge.
    paint_board(bg, hole, 168, 340, lambda y: 1568 - 1.22 * y, 16)
    bg = restore_outside(plate, bg, hole)
    # Recut from plate versus the finished background so architecture stays behind.
    delta = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    matte = (delta > 18) & dilate(sil, 6)
    matte = ndimage.binary_fill_holes(close(matte, 5))
    matte = largest(matte, 2, 400)
    yy = np.arange(plate.shape[0])[:, None]
    xx = np.arange(plate.shape[1])[None, :]
    box_zone = poly(plate.shape[:2], [(1148, 8), (1408, 4), (1412, 248), (1160, 262), (1128, 180)])
    box = matte & box_zone & (cream | dark_mask(plate) | (yy < 250))
    box = ndimage.binary_fill_holes(close(box, 5)) & dilate(box_zone, 4)
    hand = matte & poly(plate.shape[:2], [(1110, 48), (1268, 36), (1276, 220), (1124, 236)])
    box |= hand
    arm = matte & poly(plate.shape[:2], [(980, 40), (1240, 20), (1260, 200), (1160, 340), (1040, 430), (970, 360)])
    arm &= ~box
    arm |= matte & dilate(hand, 8) & ~box
    body = matte & ~arm & ~box
    body |= matte & dilate(arm, 14) & ~box
    upper = arm & poly(plate.shape[:2], [(960, 250), (1100, 180), (1180, 150), (1190, 250), (1100, 390), (980, 430)])
    upper |= arm & dilate(body, 12)
    fore = (arm & ~upper) | (arm & dilate(upper, 16))
    upper |= arm & dilate(fore, 12)
    save_rgb(LAY / "shot08-bg.png", bg)
    save_rgba(LAY / "shot08-figure.png", cut(plate, body))
    save_rgba(LAY / "shot08-upperarm.png", cut(plate, upper))
    save_rgba(LAY / "shot08-forearm.png", cut(plate, fore))
    save_rgba(LAY / "shot08-box.png", cut(plate, box))
    rest = over(bg, cut(plate, body))
    rest = over(rest, cut(plate, upper))
    rest = over(rest, cut(plate, fore))
    rest = over(rest, cut(plate, box))
    save_rgb(QA / "bg_08.png", bg)
    save_rgb(QA / "rest_08.png", rest)
    print("08", int(matte.sum()), "box", int(box.sum()), "arm", int(arm.sum()))


def finish_shot09():
    plate = rgb(ASSETS / "shot09-plate.png")
    cream = cream_mask(plate)
    region = poly(
        plate.shape[:2],
        [(300, 1060), (320, 680), (500, 180), (860, 10), (1280, 20), (1520, 360), (1580, 720), (1540, 1040), (700, 1070)],
    )
    sil = outline_silhouette(plate, region, [(780, 420), (980, 700), (700, 900), (1180, 700)], 7)
    hole = dilate(sil, 8)
    bg = plate.copy()
    bg[hole] = INK
    bg = fill_floor_rows(plate, bg, hole, cream, 900)
    bg = restore_outside(plate, bg, hole)
    delta = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    matte = ndimage.binary_fill_holes(close((delta > 18) & dilate(sil, 5), 5))
    matte = largest(matte | (sil & (delta > 10)), 2, 400)
    box_zone = poly(plate.shape[:2], [(1040, 500), (1540, 490), (1560, 980), (1080, 1000), (1020, 760)])
    box = matte & box_zone & cream
    box = ndimage.binary_fill_holes(close(dilate(box, 5), 7)) & dilate(box_zone, 6)
    # Hands stay with the arms.
    hands = matte & dilate(box, 18) & ~cream & (np.arange(plate.shape[0])[:, None] >= 560)
    box &= ~dilate(hands, 2)
    body = matte & ~box
    body |= matte & dilate(box, 10) & ~box
    yy = np.arange(body.shape[0])[:, None]
    xx = np.arange(body.shape[1])[None, :]
    feet = body & (yy >= 930)
    rear = body & (xx < 860) & (yy >= 560)
    front = body & (xx >= 820) & (xx < 1180) & (yy >= 640)
    torso = body & (yy <= 820)
    arms = body & (xx >= 900) & (yy >= 430) & (yy <= 920)
    rear |= feet & (xx < 780)
    front |= feet & (xx >= 820) & (xx < 1160)
    torso |= body & (yy >= 700) & (yy <= 860)
    arms |= body & dilate(box, 16) & (yy >= 500)
    save_rgb(LAY / "shot09-bg.png", bg)
    save_rgba(LAY / "shot09-figure.png", cut(plate, body))
    save_rgba(LAY / "shot09-box.png", cut(plate, box))
    save_rgba(LAY / "shot09-part-feet.png", cut(plate, feet))
    save_rgba(LAY / "shot09-part-leg-rear.png", cut(plate, rear))
    save_rgba(LAY / "shot09-part-leg-front.png", cut(plate, front))
    save_rgba(LAY / "shot09-part-torso.png", cut(plate, torso))
    save_rgba(LAY / "shot09-part-arms.png", cut(plate, arms))
    rest = over(bg, cut(plate, feet))
    rest = over(rest, cut(plate, rear))
    rest = over(rest, cut(plate, front))
    rest = over(rest, cut(plate, torso))
    rest = over(rest, cut(plate, arms))
    rest = over(rest, cut(plate, box))
    save_rgb(QA / "bg_09.png", bg)
    save_rgb(QA / "rest_09.png", rest)
    print("09", int(matte.sum()), "box", int(box.sum()))


def finish_shot10():
    plate = rgb(ASSETS / "shot10-plate.png")
    cream = cream_mask(plate)
    fig_region = poly(plate.shape[:2], [(380, 0), (1140, 0), (1160, 520), (1120, 1070), (390, 1070)])
    fig = outline_silhouette(plate, fig_region, [(760, 360), (900, 640), (700, 900)], 7)
    # Pallet fragment is not part of the figure.
    yy = np.arange(plate.shape[0])[:, None]
    xx = np.arange(plate.shape[1])[None, :]
    fig &= ~((yy >= 990) & (xx >= 1080))
    box_region = poly(plate.shape[:2], [(1120, 620), (1600, 610), (1620, 950), (1120, 960)])
    box = cream & box_region
    box = ndimage.binary_fill_holes(close(box, 7)) & box_region
    box = largest(box, 1, 800)
    hole = dilate(fig | box, 7)
    bg = plate.copy()
    bg[hole] = INK
    bg = continue_columns(plate, bg, hole, cream, 0, 900)
    # Complete the pallet deck under the carton from the visible pallet geometry.
    paint_board(bg, hole, 938, 962, lambda y: 1260, 300)
    for x0, x1, y0, y1 in (
        (968, 1028, 962, 1054),
        (1228, 1296, 962, 1054),
        (1456, 1524, 962, 1054),
        (960, 1530, 1046, 1064),
    ):
        band = np.zeros(hole.shape, bool)
        band[y0:y1, x0:x1] = True
        bg[band & hole] = CREAM
    bg = restore_outside(plate, bg, hole)
    delta = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    fig_m = ndimage.binary_fill_holes(close((delta > 18) & dilate(fig, 5), 5))
    fig_m = largest(fig_m, 1, 800)
    box_m = ndimage.binary_fill_holes(close((delta > 16) & dilate(box, 6), 5)) & dilate(box, 8)
    scanner_guide = alpha_mask(LAY / "shot10-scanner.png")
    scanner = (fig_m | scanner_guide) & dilate(scanner_guide, 10)
    scanner = largest(scanner, 1, 80)
    figure = (fig_m & ~scanner) | (fig_m & dilate(scanner, 16))
    save_rgb(LAY / "shot10-bg.png", bg)
    save_rgba(LAY / "shot10-figure.png", cut(plate, figure))
    save_rgba(LAY / "shot10-scanner.png", cut(plate, scanner))
    save_rgba(LAY / "shot10-box.png", cut(plate, box_m if box_m.sum() > 2000 else box))
    rest = over(bg, cut(plate, figure))
    rest = over(rest, cut(plate, box_m if box_m.sum() > 2000 else box))
    rest = over(rest, cut(plate, scanner))
    save_rgb(QA / "bg_10.png", bg)
    save_rgb(QA / "rest_10.png", rest)
    print("10", int(fig_m.sum()), "box", int(box_m.sum()), "scanner", int(scanner.sum()))


def finish_shot11():
    plate = rgb(ASSETS / "shot11-plate.png")
    cream = cream_mask(plate)
    region = poly(plate.shape[:2], [(360, 0), (1500, 0), (1520, 700), (1460, 1079), (360, 1079)])
    sil = outline_silhouette(plate, region, [(980, 280), (900, 700), (700, 860)], 7)
    hole = dilate(sil, 8)
    bg = plate.copy()
    bg[hole] = INK
    # Continue the table behind the seated figure from the visible right-hand drawing.
    table = np.zeros(hole.shape, bool)
    table[768:792, 1120:1608] = True
    table[828:852, 1180:1608] = True
    table[852:1070, 1318:1366] = True
    table[852:1070, 1476:1526] = True
    bg[table & hole] = CREAM
    # Keep the door frame where the hole does not cover it; restore handles the rest.
    bg = restore_outside(plate, bg, hole)
    # Door upright can pass behind the figure. Continue cream columns on the right.
    bg = continue_columns(plate, bg, hole, cream, 680, 1070)
    bg = restore_outside(plate, bg, hole)
    delta = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    matte = ndimage.binary_fill_holes(close((delta > 16) & dilate(sil, 5), 5))
    matte = largest(matte | (sil & (delta > 10)), 1, 800)
    head_bounds = poly(
        plate.shape[:2],
        [(680, 10), (1280, 4), (1340, 220), (1280, 520), (1080, 640), (780, 650), (640, 420), (640, 140)],
    )
    head = matte & head_bounds
    head |= matte & dilate(head, 6) & head_bounds
    body = matte & ~head
    under = matte & dilate(head, 22)
    body_layer = cut(plate, body | under)
    gap = under & ~body
    known = body & ~gap
    if gap.any() and known.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~known, return_indices=True)
        body_layer[gap, 0] = plate[iy[gap], ix[gap], 0]
        body_layer[gap, 1] = plate[iy[gap], ix[gap], 1]
        body_layer[gap, 2] = plate[iy[gap], ix[gap], 2]
        body_layer[gap, 3] = 255
    save_rgb(LAY / "shot11-bg.png", bg)
    save_rgba(LAY / "shot11-figure.png", body_layer)
    save_rgba(LAY / "shot11-headhand.png", cut(plate, head))
    rest = over(bg, body_layer)
    rest = over(rest, cut(plate, head))
    save_rgb(QA / "bg_11.png", bg)
    save_rgb(QA / "rest_11.png", rest)
    print("11", int(matte.sum()), "head", int(head.sum()))


def finish_shot12():
    plate = rgb(ASSETS / "shot12-plate.png")
    bg = rgb(LAY / "shot12-bg.png")
    region = poly(plate.shape[:2], [(380, 40), (830, 40), (850, 1060), (370, 1060)])
    sil = outline_silhouette(plate, region, [(600, 400), (560, 860), (500, 1000)], 5)
    cream = cream_mask(plate)
    dark = dark_mask(plate)
    yy = np.arange(sil.shape[0])[:, None]
    shoe = sil & (yy >= 960)
    core = shoe & ~cream
    keep_cream = cream & shoe & dilate(core | (dark & shoe), 5)
    sil &= ~((shoe & cream & ~keep_cream) | (shoe & ~dilate(dark | cream_mask(plate), 2) & (yy > 1020)))
    # Drop floor grain below and beside the soles.
    grain = (yy >= 990) & cream & ~dilate(dark & region, 6)
    sil &= ~grain
    sil = largest(ndimage.binary_fill_holes(sil), 1, 800)
    # If the existing clean background still holds the figure, rebuild the hole from the plate.
    delta = np.abs(plate.astype(np.int16) - bg.astype(np.int16)).max(axis=2)
    if (delta > 20).sum() < 1000:
        hole = dilate(sil, 8)
        bg = plate.copy()
        # Inpaint floor by sampling nearby plate pixels outside the figure.
        known = ~hole
        _, (iy, ix) = ndimage.distance_transform_edt(~known, return_indices=True)
        bg[hole] = plate[iy[hole], ix[hole]]
        bg = restore_outside(plate, bg, hole)
    hip = 700
    xx = np.arange(sil.shape[1])[None, :]
    torso = sil & (yy <= hip + 28)
    legs = sil & (yy >= hip - 24)
    leg_l = legs & (xx <= 600)
    leg_r = legs & (xx >= 572)
    save_rgb(LAY / "shot12-bg.png", bg)
    save_rgba(LAY / "shot12-figure.png", cut(plate, sil))
    save_rgba(LAY / "shot12-torso.png", cut(plate, torso))
    save_rgba(LAY / "shot12-leg-l.png", cut(plate, leg_l))
    save_rgba(LAY / "shot12-leg-r.png", cut(plate, leg_r))
    rest = over(bg, cut(plate, sil))
    save_rgb(QA / "bg_12.png", bg)
    save_rgb(QA / "rest_12.png", rest)
    print("12", int(sil.sum()))


def contact():
    sheet = Image.new("RGB", (1280, 1080), (8, 8, 8))
    rest = Image.new("RGB", (1280, 1080), (8, 8, 8))
    for i, shot in enumerate(("07", "08", "09", "10", "11", "12")):
        bg = Image.open(QA / f"bg_{shot}.png").convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
        rc = Image.open(QA / f"rest_{shot}.png").convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
        sheet.paste(bg, ((i % 2) * 640, (i // 2) * 360))
        rest.paste(rc, ((i % 2) * 640, (i // 2) * 360))
    sheet.save(QA / "backgrounds_contact.jpg", quality=90)
    rest.save(QA / "rest_contact.jpg", quality=90)


def main():
    QA.mkdir(parents=True, exist_ok=True)
    finish_shot07()
    finish_shot08()
    finish_shot09()
    finish_shot10()
    finish_shot11()
    finish_shot12()
    contact()
    print("wrote", QA)


if __name__ == "__main__":
    main()
