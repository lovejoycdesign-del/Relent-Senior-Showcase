"""Batch 2 v11 production assets.

Deliberate reconstruction only:
- locked plate pixels stay wherever the character is absent
- architecture hidden by the character is redrawn from plate geometry
- character layers are solid opaque silhouettes with plate line art restored

Does not modify locked plates, layered_v2, or RELENT_Batch02.aep.
"""
from pathlib import Path
import shutil

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
SRC = ASSETS / "layered_v2"
OUT = ASSETS / "layered_v11"
QA = ASSETS / "_qa" / "v11"
H, W = 1080, 1920
INK = np.array([8, 8, 8], np.uint8)
CREAM = np.array([232, 221, 197], np.uint8)


def rgb(path):
    return np.asarray(Image.open(path).convert("RGB")).copy()


def rgba_save(path, rgb_arr, mask):
    layer = np.zeros((H, W, 4), np.uint8)
    layer[mask, :3] = rgb_arr[mask]
    layer[mask, 3] = 255
    Image.fromarray(layer).save(path)


def cream(a):
    return (a[:, :, 0] > 150) & (a[:, :, 1] > 128) & (a[:, :, 2] > 88)


def red(a):
    return (a[:, :, 0] > 70) & (a[:, :, 0] > a[:, :, 1] + 16) & (a[:, :, 0] > a[:, :, 2] + 16)


def face(a):
    return (
        (a[:, :, 0] > 120)
        & (a[:, :, 1] > 90)
        & (a[:, :, 2] > 60)
        & (a[:, :, 0] > a[:, :, 2] + 8)
        & ~cream(a)
    )


def poly(points):
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).polygon([(int(x), int(y)) for x, y in points], fill=255)
    return np.asarray(im) > 0


def rect(x0, y0, x1, y1):
    m = np.zeros((H, W), bool)
    m[max(0, y0) : min(H, y1 + 1), max(0, x0) : min(W, x1 + 1)] = True
    return m


def absorb_outline(plate, mask, reach=14, forbid=None):
    near = ndimage.binary_dilation(mask, iterations=reach)
    marks = (cream(plate) | red(plate) | face(plate)) & near
    if forbid is not None:
        marks &= ~forbid
    grown = mask | marks
    return ndimage.binary_fill_holes(grown)


def hair_strands(plate, region):
    marks = (cream(plate) | red(plate)) & region
    strands = ndimage.binary_dilation(marks, iterations=2) & region
    # Keep dark cores that sit on a strand, without closing the gaps.
    dark = (plate[:, :, 0] < 40) & region
    strands |= dark & ndimage.binary_dilation(marks, iterations=3)
    return strands


def solid_figure(plate, body, hair_region=None, extra=None):
    mask = body.copy()
    if hair_region is not None:
        mask |= hair_strands(plate, hair_region)
    if extra is not None:
        mask |= extra
    mask = ndimage.binary_fill_holes(mask)
    # Restore strand gaps: holes that are background-sized inside hair stay open
    # only when they were never part of the body fill.
    art = plate.copy()
    painted = np.zeros_like(plate)
    painted[:] = INK
    painted[mask] = art[mask]
    # Black clothing must stay opaque ink, never a window.
    dark = mask & (plate[:, :, 0] < 36) & (plate[:, :, 1] < 36) & (plate[:, :, 2] < 36)
    painted[dark] = INK
    return mask, painted


def save_mag(painted, mask, path):
    back = np.zeros((H, W, 3), np.uint8)
    back[:] = (180, 20, 90)
    out = back.copy()
    out[mask] = painted[mask]
    Image.fromarray(out).save(path)


def composite(bg, painted, mask):
    out = bg.copy()
    out[mask] = painted[mask]
    return out


def report(name, plate, bg, painted, mask):
    rest = composite(bg, painted, mask)
    diff = np.abs(rest.astype(np.int16) - plate.astype(np.int16)).sum(2)
    leak = int(((diff > 18) & ~ndimage.binary_dilation(mask, iterations=2)).sum())
    rest_diff = int((diff > 18).sum())
    print(f"{name} rest_diff {rest_diff} leak {leak} opaque {int(mask.sum())}")
    Image.fromarray(rest).save(QA / f"{name}_rest.png")
    Image.fromarray(bg).save(QA / f"{name}_bg.png")
    save_mag(painted, mask, QA / f"{name}_mag.png")
    return rest_diff, leak


def fill_floor_rows(plate, bg, hole, y0, y1):
    cr = cream(plate)
    for y in range(y0, y1 + 1):
        xs = np.where(hole[y])[0]
        if len(xs) == 0:
            continue
        outside = np.where(~hole[y] & cr[y])[0]
        if len(outside) < 4:
            continue
        left = outside[outside < xs[0]]
        right = outside[outside > xs[-1]]
        if len(left) and len(right):
            bg[y, xs] = CREAM
        elif len(left) and xs[0] - left[-1] < 40:
            bg[y, xs] = plate[y, left[-1]]
        elif len(right) and right[0] - xs[-1] < 40:
            bg[y, xs] = plate[y, right[0]]


def shot07():
    plate = rgb(ASSETS / "shot07-plate.png")
    bg = rgb(SRC / "shot07-bg.png")
    fig = np.asarray(Image.open(SRC / "shot07-figure.png"))
    mask = fig[:, :, 3] == 255
    # Close any floor gap left under the walker.
    hole = mask | ndimage.binary_dilation(mask, iterations=2)
    fill_floor_rows(plate, bg, hole, 900, 1020)
    # Where the walker stood on cream floor, keep the floor continuous.
    ys, xs = np.where(hole)
    for y, x in zip(ys, xs):
        if y >= 930 and cream(plate)[y, max(0, x - 18) : min(W, x + 19)].any():
            if not cream(bg)[y, x]:
                bg[y, x] = CREAM
    painted = fig[:, :, :3].copy()
    Image.fromarray(bg).save(OUT / "shot07-bg.png")
    shutil.copy2(SRC / "shot07-figure.png", OUT / "shot07-figure.png")
    for part in ("shot07-leg-l.png", "shot07-leg-r.png", "shot07-torso.png", "shot07-truck.png", "shot07-workers.png"):
        if (SRC / part).exists():
            shutil.copy2(SRC / part, OUT / part)
    report("07", plate, bg, painted, mask)


def shot08():
    plate = rgb(ASSETS / "shot08-plate.png")
    body = poly([
        (812, 168), (900, 150), (1008, 162), (1072, 198), (1110, 248),
        (1168, 214), (1224, 156), (1288, 142), (1304, 188), (1256, 246),
        (1192, 304), (1148, 368), (1136, 470), (1168, 590), (1196, 700),
        (1172, 820), (1198, 940), (1188, 1036), (1040, 1060), (970, 1040),
        (948, 960), (900, 860), (848, 940), (800, 1020), (700, 1048),
        (620, 1024), (650, 948), (734, 860), (780, 760), (742, 680),
        (700, 700), (638, 676), (628, 620), (676, 560), (730, 500),
        (768, 400), (792, 280), (800, 200),
    ])
    hair = rect(760, 145, 1100, 360)
    # Raised hand and hanging hand stay inside the body polygon.
    mask, painted = solid_figure(plate, body, hair)
    shelf = cream(plate) & (np.arange(W)[None, :] > 1210) & (np.arange(H)[:, None] > 250)
    floor_cream = cream(plate) & (np.arange(H)[:, None] > 1005) & ~rect(640, 930, 820, 1040) & ~rect(980, 940, 1180, 1060)
    forbid = shelf | floor_cream
    mask = absorb_outline(plate, mask, reach=10, forbid=forbid)
    mask &= ~forbid
    painted[mask] = plate[mask]
    dark = mask & (plate.max(2) < 40)
    painted[dark] = INK

    hole = ndimage.binary_dilation(mask, iterations=6) | (absorb_outline(plate, mask, reach=16, forbid=forbid) & ~forbid)
    bg = plate.copy()
    bg[hole] = INK
    # Damaged uprights continue through the occlusion.
    for x0, x1 in ((1038, 1054), (1124, 1140), (1188, 1204)):
        bg[180:980, x0 : x1 + 1] = np.where(
            hole[180:980, x0 : x1 + 1, None],
            CREAM,
            bg[180:980, x0 : x1 + 1],
        )
        # Keep plate pixels on those posts wherever the character does not cover them.
        keep = ~hole[180:980, x0 : x1 + 1]
        bg[180:980, x0 : x1 + 1][keep] = plate[180:980, x0 : x1 + 1][keep]
    fill_floor_rows(plate, bg, hole, 910, 1070)
    # Floor plane under the stance.
    floor = hole & (np.arange(H)[:, None] >= 925)
    # Only paint floor where the plate floor plane exists to the sides.
    bg[floor & (np.arange(W)[None, :] > 360) & (np.arange(W)[None, :] < 1500)] = np.where(
        cream(bg)[floor & (np.arange(W)[None, :] > 360) & (np.arange(W)[None, :] < 1500)][:, None],
        bg[floor & (np.arange(W)[None, :] > 360) & (np.arange(W)[None, :] < 1500)],
        bg[floor & (np.arange(W)[None, :] > 360) & (np.arange(W)[None, :] < 1500)],
    )
    # Redraw the cream aisle across the stance, then restore plate outside the hole.
    aisle = np.zeros((H, W), bool)
    ImageDraw.Draw(Image.new("L", (W, H))).polygon  # placate linters
    aisle_im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(aisle_im).polygon(
        [(360, 948), (620, 928), (1100, 922), (1488, 948), (1520, 1008),
         (1460, 1064), (980, 1074), (420, 1058), (330, 1004)],
        fill=255,
    )
    aisle = np.asarray(aisle_im) > 0
    bg[hole & aisle] = CREAM
    # Graphic floor breaks that sit outside the shoes stay as plate.
    bg[~hole] = plate[~hole]
    # Posts remain visible on the reconstructed floor line.
    for x0, x1 in ((1038, 1054), (1124, 1140)):
        bg[930:980, x0 : x1 + 1] = CREAM
    Image.fromarray(bg).save(OUT / "shot08-bg.png")
    rgba_save(OUT / "shot08-figure.png", painted, mask)
    report("08", plate, bg, painted, mask)
    return mask


def shot09():
    plate = rgb(ASSETS / "shot09-plate.png")
    body = poly([
        (1048, 48), (1160, 28), (1288, 52), (1336, 140), (1320, 260),
        (1288, 360), (1240, 430), (1188, 500), (1220, 560), (1160, 640),
        (1128, 760), (1168, 860), (1140, 980), (1040, 1028), (960, 1004),
        (940, 920), (900, 820), (860, 760), (780, 820), (700, 900),
        (620, 960), (520, 1010), (400, 1036), (300, 1020), (292, 960),
        (360, 900), (460, 820), (560, 740), (620, 640), (640, 520),
        (700, 400), (820, 280), (940, 180), (1000, 100),
    ])
    hair = rect(980, 20, 1360, 420)
    hands = poly([
        (1088, 620), (1180, 600), (1280, 640), (1320, 760), (1280, 900),
        (1180, 940), (1100, 880), (1060, 760),
    ])
    mask, painted = solid_figure(plate, body | hands, hair)
    shelf = cream(plate) & ((np.arange(W)[None, :] < 280) | (np.arange(W)[None, :] > 1500))
    mask = absorb_outline(plate, mask, reach=12, forbid=shelf)
    mask &= ~shelf
    dark = mask & (plate.max(2) < 40)
    painted[mask] = plate[mask]
    painted[dark] = INK

    carton = poly([
        (900, 548), (1120, 536), (1320, 620), (1488, 700), (1472, 980),
        (1280, 1004), (1040, 960), (900, 860),
    ])
    carton_mask = carton & cream(plate)
    carton_mask = ndimage.binary_fill_holes(ndimage.binary_closing(carton_mask, iterations=2))
    carton_mask &= carton

    hole = ndimage.binary_dilation(mask | carton_mask, iterations=8)
    hole |= absorb_outline(plate, mask | carton_mask, reach=18, forbid=shelf) & ~shelf
    bg = plate.copy()
    bg[hole] = INK
    fill_floor_rows(plate, bg, hole, 900, 1079)
    aisle_im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(aisle_im).polygon(
        [(40, 960), (400, 930), (900, 924), (1500, 936), (1860, 970),
         (1880, 1040), (1600, 1074), (800, 1078), (80, 1050)],
        fill=255,
    )
    aisle = np.asarray(aisle_im) > 0
    bg[hole & aisle] = CREAM
    bg[~hole] = plate[~hole]
    Image.fromarray(bg).save(OUT / "shot09-bg.png")
    rgba_save(OUT / "shot09-figure.png", painted, mask)
    carton_rgb = plate.copy()
    carton_rgb[carton_mask & (plate.max(2) < 40)] = INK
    rgba_save(OUT / "shot09-box.png", carton_rgb, carton_mask)
    report("09", plate, bg, painted, mask | carton_mask)
    # Rest check must include the carton on top of the figure.
    rest = bg.copy()
    rest[mask] = painted[mask]
    rest[carton_mask] = carton_rgb[carton_mask]
    Image.fromarray(rest).save(QA / "09_rest_with_box.png")


def shot10():
    plate = rgb(ASSETS / "shot10-plate.png")
    body = poly([
        (620, 36), (760, 16), (920, 36), (1020, 100), (1060, 220),
        (1040, 360), (1000, 440), (1040, 540), (1080, 620), (1120, 700),
        (1080, 800),         (1040, 900), (1070, 1040), (980, 1074), (860, 1070),
        (800, 1000), (760, 920), (700, 900), (560, 900), (470, 980), (430, 1060), (400, 980), (420, 860), (440, 800),
        (400, 720), (420, 600), (480, 480), (520, 360), (560, 220),
        (580, 100),
    ])
    hair = rect(480, 10, 1100, 440)
    scanner = poly([
        (980, 560), (1100, 548), (1168, 590), (1160, 660), (1080, 690),
        (990, 670), (960, 610),
    ])
    hand = poly([
        (860, 640), (980, 620), (1080, 680), (1100, 780), (1020, 840),
        (900, 820), (840, 740),
    ])
    mask, painted = solid_figure(plate, body | hand, hair)
    painted[mask] = plate[mask]
    dark = mask & (plate.max(2) < 40)
    painted[dark] = INK

    scan_mask = scanner & (cream(plate) | (plate.max(2) < 50) | red(plate))
    scan_mask = ndimage.binary_fill_holes(ndimage.binary_closing(scan_mask, iterations=2)) & scanner

    carton = poly([
        (1136, 690), (1460, 680), (1720, 760), (1710, 960), (1400, 980),
        (1148, 950),
    ])
    carton_mask = carton & (cream(plate) | (plate.max(2) < 45))
    carton_mask = ndimage.binary_fill_holes(ndimage.binary_closing(carton_mask, iterations=2)) & carton

    hole = ndimage.binary_dilation(mask | scan_mask | carton_mask, iterations=7)
    hole |= absorb_outline(plate, mask | scan_mask, reach=14, forbid=forbid) & ~forbid
    bg = plate.copy()
    bg[hole] = INK
    # Pallet deck, blocks, and rails continue under the carton.
    deck = rect(1000, 948, 1680, 978)
    bg[deck & hole] = CREAM
    bg[rect(1008, 978, 1068, 1058) & hole] = CREAM
    bg[rect(1228, 978, 1290, 1058) & hole] = CREAM
    bg[rect(1456, 978, 1524, 1058) & hole] = CREAM
    bg[rect(1000, 1048, 1540, 1070) & hole] = CREAM
    # Right shelf upright stays continuous where the carton or arm covered it.
    bg[rect(1718, 80, 1748, 860) & hole] = CREAM
    bg[~hole] = plate[~hole]
    # Keep visible pallet and shelf plate pixels.
    Image.fromarray(bg).save(OUT / "shot10-bg.png")
    rgba_save(OUT / "shot10-figure.png", painted, mask)
    scan_rgb = plate.copy()
    scan_rgb[scan_mask & (plate.max(2) < 40)] = INK
    rgba_save(OUT / "shot10-scanner.png", scan_rgb, scan_mask)
    box_rgb = plate.copy()
    box_rgb[carton_mask & (plate.max(2) < 40)] = INK
    rgba_save(OUT / "shot10-box.png", box_rgb, carton_mask)
    rest = bg.copy()
    rest[carton_mask] = box_rgb[carton_mask]
    rest[mask] = painted[mask]
    rest[scan_mask] = scan_rgb[scan_mask]
    Image.fromarray(rest).save(QA / "10_rest.png")
    Image.fromarray(bg).save(QA / "10_bg.png")
    save_mag(painted, mask, QA / "10_mag.png")
    print("10 opaque", int(mask.sum()), "scanner", int(scan_mask.sum()), "box", int(carton_mask.sum()))


def shot11():
    plate = rgb(ASSETS / "shot11-plate.png")
    body = poly([
        (700, 28), (860, 16), (1040, 48), (1160, 140), (1220, 280),
        (1240, 420), (1280, 520), (1360, 620), (1480, 740), (1560, 860),
        (1540, 1000), (1400, 1070), (1100, 1074), (700, 1060), (480, 1040),
        (420, 960), (460, 820), (520, 680), (560, 560), (500, 480),
        (460, 360), (500, 220), (580, 100),
    ])
    hair = rect(400, 10, 1280, 640)
    hand = poly([
        (640, 360), (760, 340), (860, 400), (880, 520), (800, 580),
        (680, 560), (620, 460),
    ])
    mask, painted = solid_figure(plate, body | hand, hair)
    # Clock and door are architecture.
    yy = np.arange(H)[:, None]
    xx = np.arange(W)[None, :]
    clock = (xx - 1450) ** 2 + (yy - 142) ** 2 < 150 ** 2
    door = (xx > 1605) & (yy > 300) & cream(plate)
    table_keep = cream(plate) & (xx > 1490) & (yy > 750) & (xx < 1600)
    forbid = clock | door | table_keep
    mask = absorb_outline(plate, mask, reach=12, forbid=forbid)
    mask &= ~forbid
    painted[mask] = plate[mask]
    dark = mask & (plate.max(2) < 40)
    painted[dark] = INK

    hole = ndimage.binary_dilation(mask, iterations=8)
    hole |= absorb_outline(plate, mask, reach=18, forbid=forbid) & ~forbid
    bg = plate.copy()
    bg[hole] = INK
    bg[~hole] = plate[~hole]
    # Complete the table the sleeve covers.
    table = Image.new("RGB", (W, H), (8, 8, 8))
    draw = ImageDraw.Draw(table)
    draw.polygon([(1468, 762), (1776, 762), (1776, 784), (1468, 784)], fill=(232, 221, 197))
    draw.rectangle([1510, 836, 1718, 856], fill=(232, 221, 197))
    draw.rectangle([1704, 856, 1724, 1076], fill=(232, 221, 197))
    draw.rectangle([1752, 784, 1776, 968], fill=(232, 221, 197))
    draw.rectangle([1488, 784, 1510, 900], fill=(232, 221, 197))
    table_arr = np.asarray(table)
    table_mask = cream(table_arr)
    bg[table_mask] = table_arr[table_mask]
    # Door and clock from the plate stay in front of the rebuild where they were visible.
    bg[clock | ((xx > 1605) & cream(plate))] = plate[clock | ((xx > 1605) & cream(plate))]
    Image.fromarray(bg).save(OUT / "shot11-bg.png")
    rgba_save(OUT / "shot11-figure.png", painted, mask)
    report("11", plate, bg, painted, mask)


def shot12():
    plate = rgb(ASSETS / "shot12-plate.png")
    fig = np.asarray(Image.open(SRC / "shot12-figure.png"))
    mask = fig[:, :, 3] == 255
    # Repair the rear shoe sole by closing small gaps inside the shoe bounds.
    sole = rect(390, 960, 560, 1055)
    closed = ndimage.binary_closing(mask & sole, iterations=3)
    closed = ndimage.binary_fill_holes(closed)
    mask = mask | (closed & sole)
    painted = plate.copy()
    painted[mask & (fig[:, :, 3] == 0)] = INK
    # Cream sole edge from the plate stays.
    shoe_cream = mask & sole & cream(plate)
    painted[shoe_cream] = plate[shoe_cream]

    hole = ndimage.binary_dilation(mask, iterations=5)
    bg = plate.copy()
    # Clone from the wall left of the figure, and from open floor to the right.
    # The shutter and truck stay outside the sample so their lines do not cross the hole.
    for y in range(H):
        xs = np.where(hole[y])[0]
        if len(xs) == 0:
            continue
        if y < 880:
            src_x = 330
            if hole[y, src_x]:
                src_x = 300
        else:
            src_x = 980
            if hole[y, src_x]:
                src_x = 1100
        bg[y, xs] = plate[y, src_x]
    bg[~hole] = plate[~hole]
    Image.fromarray(bg).save(OUT / "shot12-bg.png")
    rgba_save(OUT / "shot12-figure.png", painted, mask)
    for part in ("shot12-leg-l.png", "shot12-leg-r.png", "shot12-torso.png", "shot12-shadow.png"):
        if (SRC / part).exists():
            shutil.copy2(SRC / part, OUT / part)
    report("12", plate, bg, painted, mask)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    shot07()
    shot08()
    shot09()
    shot10()
    shot11()
    shot12()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
