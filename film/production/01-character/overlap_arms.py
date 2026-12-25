"""Give each sleeve and hand a shared cuff so the wrist cannot open a gap."""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent / "layers"


def load(folder, name):
    return Image.open(ROOT / folder / f"{name}.png").convert("RGBA")


def save(image, folder, name):
    image.save(ROOT / folder / f"{name}.png")


def stamp(src, dst, y0, y1, x0=0, x1=None):
    sp = src.load()
    dp = dst.load()
    width = src.size[0]
    x1 = width - 1 if x1 is None else x1
    for y in range(y0, y1 + 1):
        if y < 0 or y >= src.size[1]:
            continue
        for x in range(x0, x1 + 1):
            pixel = sp[x, y]
            if pixel[3] > 20:
                dp[x, y] = pixel


def extend_row(image, source_y, y0, y1, x0, x1):
    """Continue one solid sleeve row across a gap."""
    px = image.load()
    row = [px[x, source_y] for x in range(image.size[0])]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if row[x][3] > 20:
                px[x, y] = row[x]


def overlap_pair(upper, lower, up_from, up_to, low_from, low_to):
    stamp(upper, lower, up_from, up_to)
    stamp(lower, upper, low_from, low_to)


def side():
    upper = load("side", "arm-upper")
    lower = load("side", "arm-lower")
    hand = load("side", "hand")
    overlap_pair(upper, lower, 268, 291, 292, 318)
    # The sleeve dies out just above the hand. Continue the last solid cuff
    # row across that gap and into the top of the hand.
    extend_row(lower, 348, 349, 378, 74, 124)
    stamp(lower, hand, 332, 378, 74, 124)
    stamp(hand, lower, 360, 384, 74, 124)
    save(upper, "side", "arm-upper")
    save(lower, "side", "arm-lower")
    save(hand, "side", "hand")
    joints = json.loads((ROOT / "side" / "joints.json").read_text(encoding="utf-8"))
    joints["elbow"] = [137, 291]
    joints["wrist"] = [98, 358]
    joints["shoulder"] = [128, 170]
    (ROOT / "side" / "joints.json").write_text(json.dumps(joints, indent=2), encoding="utf-8")


def front(side_name, elbow, wrist):
    upper = load("front", f"arm-upper-{side_name}")
    lower = load("front", f"arm-lower-{side_name}")
    hand = load("front", f"hand-{side_name}")
    overlap_pair(upper, lower, 228, 249, 236, 268)
    stamp(lower, hand, 300, 334)
    stamp(hand, lower, 318, 336)
    save(upper, "front", f"arm-upper-{side_name}")
    save(lower, "front", f"arm-lower-{side_name}")
    save(hand, "front", f"hand-{side_name}")
    return elbow, wrist


def main():
    side()
    joints = json.loads((ROOT / "front" / "joints.json").read_text(encoding="utf-8"))
    front("l", [20, 244], [14, 324])
    front("r", [212, 246], [217, 326])
    joints["elbow-l"] = [20, 244]
    joints["elbow-r"] = [212, 246]
    joints["wrist-l"] = [14, 324]
    joints["wrist-r"] = [217, 326]
    (ROOT / "front" / "joints.json").write_text(json.dumps(joints, indent=2), encoding="utf-8")
    print("arm overlap updated")


if __name__ == "__main__":
    main()
