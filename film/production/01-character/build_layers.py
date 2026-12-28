"""Build solid, jointed layers from the graphic-novel turnaround.

The approved front illustration in reference/ stays the identity lock.
Layers are cut so limbs can pivot without spinning that flat drawing.
"""

import json
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
SHEET = ROOT / "turnaround" / "turnaround-sheet.jpg"
OUT = ROOT / "layers"

VIEWS = {
    "front": (90, 10, 325, 700),
    "three-quarter": (385, 10, 620, 700),
    "side": (690, 10, 870, 700),
    "back": (945, 10, 1200, 700),
}


def is_ink(rgb):
    r, g, b = rgb
    return r > 42 or g > 42 or b > 42


def ink_mask(im):
    w, h = im.size
    src = im.load()
    mask = Image.new("L", (w, h), 0)
    pix = mask.load()
    for y in range(h):
        for x in range(w):
            if is_ink(src[x, y][:3]):
                pix[x, y] = 255
    return mask


def flood_body(closed):
    w, h = closed.size
    pix = closed.load()
    ext = bytearray(w * h)
    q = deque()

    def push(x, y):
        i = y * w + x
        if pix[x, y] == 0 and ext[i] == 0:
            ext[i] = 1
            q.append((x, y))

    for x in range(w):
        push(x, 0)
        push(x, h - 1)
    for y in range(h):
        push(0, y)
        push(w - 1, y)
    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                push(nx, ny)
    body = Image.new("L", (w, h), 0)
    bp = body.load()
    for y in range(h):
        for x in range(w):
            if ext[y * w + x] == 0:
                bp[x, y] = 255
    return body


def paint(im, mask):
    w, h = im.size
    src = im.load()
    mp = mask.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pix = out.load()
    for y in range(h):
        for x in range(w):
            if not mp[x, y]:
                continue
            r, g, b = src[x, y][:3]
            if r < 36 and g < 36 and b < 36:
                pix[x, y] = (12, 12, 12, 255)
            else:
                pix[x, y] = (r, g, b, 255)
    return out


def fill_quad(mask, pts):
    draw = ImageDraw.Draw(mask)
    draw.polygon(pts, fill=255)


def solid_front(im):
    ink = ink_mask(im)
    closed = ink.filter(ImageFilter.MaxFilter(15))
    body = flood_body(closed).filter(ImageFilter.MinFilter(7))
    w, h = im.size
    bp = body.load()
    # The close seals the hoodie and arms. The pants stay open, so the legs
    # are rebuilt from the hip down to the shoes, then the original linework
    # is stamped back on.
    for y in range(390, h):
        for x in range(w):
            bp[x, y] = 0
    fill_quad(body, [(58, 368), (108, 376), (96, 520), (44, 524)])
    fill_quad(body, [(44, 512), (96, 516), (98, 615), (28, 618)])
    fill_quad(body, [(124, 368), (176, 376), (190, 524), (136, 520)])
    fill_quad(body, [(136, 512), (190, 516), (206, 618), (132, 615)])
    fill_quad(body, [(18, 600), (108, 608), (112, 676), (8, 676)])
    fill_quad(body, [(124, 600), (216, 608), (224, 676), (118, 676)])
    # Keep every original cream and red mark.
    ip = ink.load()
    for y in range(h):
        for x in range(w):
            if ip[x, y]:
                bp[x, y] = 255
    return paint(im, body), body


def solid_profile(im):
    """Side, three-quarter, and back: close the linework, then fill each row."""
    ink = ink_mask(im)
    w, h = im.size
    ip = ink.load()
    left = [None] * h
    right = [None] * h
    for y in range(h):
        xs = [x for x in range(w) if ip[x, y]]
        if xs:
            left[y] = xs[0]
            right[y] = xs[-1]
    # Fill short gaps in the outer contour so a broken line does not pinch.
    def fill_gaps(edge):
        known = [i for i, v in enumerate(edge) if v is not None]
        if not known:
            return
        for y in range(h):
            if edge[y] is not None:
                continue
            prev = max((i for i in known if i < y), default=None)
            nxt = min((i for i in known if i > y), default=None)
            if prev is None or nxt is None or nxt - prev > 36:
                continue
            t = (y - prev) / (nxt - prev)
            edge[y] = int(edge[prev] + (edge[nxt] - edge[prev]) * t)

    fill_gaps(left)
    fill_gaps(right)
    body = Image.new("L", (w, h), 0)
    bp = body.load()
    for y in range(h):
        if left[y] is None:
            continue
        span = right[y] - left[y]
        if span > w * 0.92:
            continue
        for x in range(left[y], right[y] + 1):
            bp[x, y] = 255
    for y in range(h):
        for x in range(w):
            if ip[x, y]:
                bp[x, y] = 255
    return paint(im, body), body


def cut_rows(mask, y0, y1, x_test):
    h = len(mask)
    w = len(mask[0])
    rows = []
    for y in range(max(0, y0), min(h, y1)):
        xs = [x for x in range(w) if mask[y][x] and x_test(x, y)]
        if xs:
            rows.append((y, xs[0], xs[-1]))
    return rows


def layer_from_rows(im, mask, rows):
    w, h = im.size
    src = im.load()
    mp = mask
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pix = out.load()
    for y, x0, x1 in rows:
        for x in range(x0, x1 + 1):
            if mp[y][x]:
                pix[x, y] = src[x, y]
    return out


def mask_table(mask):
    w, h = mask.size
    pix = mask.load()
    return [[pix[x, y] > 0 for x in range(w)] for y in range(h)]


def split_front(im, body):
    table = mask_table(body)
    w = len(table[0])
    h = len(table)
    center = w // 2

    def arm_limit(y, side):
        # Sleeve thickness from the outer contour. Wider at the hand.
        t = (y - 150) / 230
        width = 34 + max(0, t) * 16
        return width

    specs = {}
    specs["head"] = cut_rows(table, 0, 158, lambda x, y: True)
    specs["torso"] = cut_rows(table, 146, 392, lambda x, y: True)

    def left_arm(x, y):
        xs = [i for i in range(w) if table[y][i]]
        if not xs:
            return False
        return x <= xs[0] + arm_limit(y, "l")

    def right_arm(x, y):
        xs = [i for i in range(w) if table[y][i]]
        if not xs:
            return False
        return x >= xs[-1] - arm_limit(y, "r")

    specs["arm-upper-l"] = cut_rows(table, 148, 250, left_arm)
    specs["arm-lower-l"] = cut_rows(table, 236, 330, left_arm)
    specs["hand-l"] = cut_rows(table, 318, 408, lambda x, y: x < center - 20)
    specs["arm-upper-r"] = cut_rows(table, 148, 250, right_arm)
    specs["arm-lower-r"] = cut_rows(table, 236, 330, right_arm)
    specs["hand-r"] = cut_rows(table, 318, 408, lambda x, y: x > center + 20)
    specs["thigh-l"] = cut_rows(table, 360, 530, lambda x, y: x < center)
    specs["shin-l"] = cut_rows(table, 512, 624, lambda x, y: x < center)
    specs["foot-l"] = cut_rows(table, 608, h, lambda x, y: x < center)
    specs["thigh-r"] = cut_rows(table, 360, 530, lambda x, y: x >= center)
    specs["shin-r"] = cut_rows(table, 512, 624, lambda x, y: x >= center)
    specs["foot-r"] = cut_rows(table, 608, h, lambda x, y: x >= center)

    # Remove the arms from the torso so they can swing clear.
    arm_rows = specs["arm-upper-l"] + specs["arm-lower-l"] + specs["arm-upper-r"] + specs["arm-lower-r"]
    blocked = set()
    for y, x0, x1 in arm_rows:
        for x in range(x0, x1 + 1):
            blocked.add((x, y))
    specs["torso"] = [row for row in specs["torso"] if (row[1], row[0]) not in blocked or row[2] - row[1] > 50]
    torso = []
    for y, x0, x1 in specs["torso"]:
        xs = [x for x in range(x0, x1 + 1) if table[y][x] and (x, y) not in blocked]
        if xs:
            torso.append((y, xs[0], xs[-1]))
    specs["torso"] = torso

    layers = {name: layer_from_rows(im, table, rows) for name, rows in specs.items()}
    joints = {
        "head": [center, 150],
        "shoulder-l": [48, 160],
        "shoulder-r": [184, 160],
        "elbow-l": [30, 246],
        "elbow-r": [202, 246],
        "wrist-l": [28, 326],
        "wrist-r": [204, 326],
        "hip-l": [78, 378],
        "hip-r": [154, 378],
        "knee-l": [68, 522],
        "knee-r": [164, 522],
        "ankle-l": [62, 616],
        "ankle-r": [170, 616],
    }
    return layers, joints


def trim(im, pad=6):
    box = im.getbbox()
    if not box:
        return im
    x0 = max(0, box[0] - pad)
    y0 = max(0, box[1] - pad)
    x1 = min(im.width, box[2] + pad)
    y1 = min(im.height, box[3] + pad)
    return im.crop((x0, y0, x1, y1))


def main():
    sheet = Image.open(SHEET).convert("RGB")
    front_crop = sheet.crop(VIEWS["front"])
    painted, body = solid_front(front_crop)
    layers, joints = split_front(painted, body)
    front_dir = OUT / "front"
    front_dir.mkdir(parents=True, exist_ok=True)
    painted.save(front_dir / "sprite.png")
    for name, layer in layers.items():
        layer.save(front_dir / f"{name}.png")
    (front_dir / "joints.json").write_text(json.dumps(joints, indent=2), encoding="utf-8")

    colors = {
        "head": (232, 221, 197, 210),
        "torso": (30, 30, 30, 255),
        "arm-upper-l": (142, 41, 41, 230),
        "arm-lower-l": (190, 80, 70, 230),
        "hand-l": (232, 210, 170, 230),
        "arm-upper-r": (100, 24, 24, 230),
        "arm-lower-r": (160, 60, 55, 230),
        "hand-r": (210, 190, 150, 230),
        "thigh-l": (55, 52, 46, 255),
        "shin-l": (90, 84, 70, 255),
        "foot-l": (232, 221, 197, 230),
        "thigh-r": (40, 38, 34, 255),
        "shin-r": (70, 66, 56, 255),
        "foot-r": (200, 190, 165, 230),
    }
    preview = Image.new("RGBA", painted.size, (8, 8, 8, 255))
    for name, layer in layers.items():
        tint = Image.new("RGBA", layer.size, colors[name])
        part = Image.composite(tint, preview, layer.getchannel("A"))
        preview = Image.alpha_composite(preview, part)
    draw = ImageDraw.Draw(preview)
    for point in joints.values():
        x, y = point
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(220, 60, 60, 255))
    preview.convert("RGB").save(ROOT / "turnaround" / "front-layers-preview.jpg", quality=92)

    for name in ("three-quarter", "back"):
        crop = sheet.crop(VIEWS[name])
        sprite, _mask = solid_profile(crop)
        folder = OUT / name
        folder.mkdir(parents=True, exist_ok=True)
        sprite.save(folder / "sprite.png")
        print(name, sprite.size)

    side_crop = sheet.crop(VIEWS["side"])
    side_sprite, side_body = solid_profile(side_crop)
    bp = side_body.load()
    sw, sh = side_body.size
    for y in range(400, sh):
        for x in range(sw):
            bp[x, y] = 0
    fill_quad(side_body, [(52, 388), (118, 396), (108, 530), (48, 534)])
    fill_quad(side_body, [(48, 518), (108, 522), (100, 630), (46, 634)])
    fill_quad(side_body, [(70, 392), (150, 404), (158, 534), (96, 528)])
    fill_quad(side_body, [(96, 518), (158, 526), (164, 632), (92, 628)])
    fill_quad(side_body, [(40, 600), (112, 612), (118, 688), (36, 688)])
    fill_quad(side_body, [(100, 598), (168, 610), (172, 688), (96, 688)])
    ip = ink_mask(side_crop).load()
    for y in range(sh):
        for x in range(sw):
            if ip[x, y]:
                bp[x, y] = 255
    side_painted = paint(side_crop, side_body)
    side_dir = OUT / "side"
    side_dir.mkdir(parents=True, exist_ok=True)
    side_painted.save(side_dir / "sprite.png")
    table = mask_table(side_body)
    side_specs = {
        "head": cut_rows(table, 0, 150, lambda x, y: True),
        "torso": cut_rows(table, 136, 410, lambda x, y: x < 132),
        "arm-upper": cut_rows(table, 160, 290, lambda x, y: x >= 108),
        "arm-lower": cut_rows(table, 270, 370, lambda x, y: x >= 108),
        "hand": cut_rows(table, 350, 420, lambda x, y: x >= 100),
        "thigh-far": cut_rows(table, 380, 540, lambda x, y: x < 112),
        "shin-far": cut_rows(table, 520, 640, lambda x, y: x < 112),
        "foot-far": cut_rows(table, 620, sh, lambda x, y: x < 112),
        "thigh-near": cut_rows(table, 380, 540, lambda x, y: x >= 90),
        "shin-near": cut_rows(table, 520, 640, lambda x, y: x >= 90),
        "foot-near": cut_rows(table, 620, sh, lambda x, y: x >= 90),
    }
    side_joints = {
        "head": [90, 142],
        "shoulder": [118, 176],
        "elbow": [132, 284],
        "wrist": [128, 356],
        "hip-far": [80, 396],
        "hip-near": [112, 400],
        "knee-far": [74, 528],
        "knee-near": [124, 530],
        "ankle-far": [72, 628],
        "ankle-near": [128, 626],
    }
    for name, rows in side_specs.items():
        layer_from_rows(side_painted, table, rows).save(side_dir / f"{name}.png")
    (side_dir / "joints.json").write_text(json.dumps(side_joints, indent=2), encoding="utf-8")
    print("side", side_painted.size)

    print("front", painted.size)
    print(json.dumps(joints))


if __name__ == "__main__":
    main()
