"""Cut Shot 09 legs and preview a planted heavy lift."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / r"film\production\08-batch02"
ART = BATCH / r"review\gate2_motion_r2\assets\shot09_articulated"
QA = BATCH / r"review\gate2_motion_r2\_qa_shot09"
BG = BATCH / r"assets\layered_approved\shot09-bg.png"
W, H = 1920, 1080

# Full-canvas joints.
LHIP = (698.0, 668.0)
LKNEE = (552.0, 838.0)
LANK = (455.0, 962.0)
RHIP = (862.0, 656.0)
RKNEE = (1028.0, 868.0)
RANK = (1098.0, 964.0)
SHOULDER = (992.0, 348.0)
HAND = (1136.0, 852.0)
CARTON = (1210.0, 756.0)
HIP_MID = ((LHIP[0] + RHIP[0]) / 2, (LHIP[1] + RHIP[1]) / 2)


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def keep_y(src: Image.Image, y0: int, y1: int) -> Image.Image:
    arr = np.array(src)
    arr[:y0, :, 3] = 0
    arr[y1:, :, 3] = 0
    return Image.fromarray(arr)


def rot(im: Image.Image, deg: float, center) -> Image.Image:
    if abs(deg) < 0.01:
        return im
    # Positive deg is clockwise, matching After Effects.
    return im.rotate(-deg, resample=Image.Resampling.BICUBIC, center=center)


def shift(im: Image.Image, dx: float, dy: float) -> Image.Image:
    if abs(dx) < 0.01 and abs(dy) < 0.01:
        return im
    return im.transform(
        (W, H),
        Image.Transform.AFFINE,
        (1, 0, -dx, 0, 1, -dy),
        resample=Image.Resampling.BICUBIC,
    )


def ang(a, b) -> float:
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def dist(a, b) -> float:
    return math.hypot(b[0] - a[0], b[1] - a[1])


def solve_knee(hip, ankle, l1, l2, prefer):
    dx = ankle[0] - hip[0]
    dy = ankle[1] - hip[1]
    d = math.hypot(dx, dy)
    max_d = l1 + l2 - 0.05
    if d > max_d:
        scale = max_d / d
        ankle = (hip[0] + dx * scale, hip[1] + dy * scale)
        dx = ankle[0] - hip[0]
        dy = ankle[1] - hip[1]
        d = max_d
    d = max(d, abs(l1 - l2) + 1.0)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    ux, uy = dx / d, dy / d
    px, py = hip[0] + a * ux, hip[1] + a * uy
    c1 = (px - uy * h, py + ux * h)
    c2 = (px + uy * h, py - ux * h)
    return c1 if dist(c1, prefer) <= dist(c2, prefer) else c2


def pose_bone(im, rest_a, rest_b, new_a, new_b):
    delta = ang(new_a, new_b) - ang(rest_a, rest_b)
    posed = rot(im, delta, rest_a)
    return shift(posed, new_a[0] - rest_a[0], new_a[1] - rest_a[1]), delta


def cut_legs() -> None:
    left = load(ART / "shot09-leg-screen-left.png")
    right = load(ART / "shot09-leg-screen-right.png")
    keep_y(left, 590, 892).save(ART / "shot09-left-thigh.png")
    keep_y(left, 792, 996).save(ART / "shot09-left-shin.png")
    keep_y(left, 948, H).save(ART / "shot09-left-foot.png")
    keep_y(right, 590, 930).save(ART / "shot09-right-thigh.png")
    keep_y(right, 826, 1002).save(ART / "shot09-right-shin.png")
    keep_y(right, 948, H).save(ART / "shot09-right-foot.png")


def moved_point(point, origin, deg, dx, dy):
    rad = math.radians(deg)
    sx = point[0] - origin[0]
    sy = point[1] - origin[1]
    return (
        origin[0] + sx * math.cos(rad) - sy * math.sin(rad) + dx,
        origin[1] + sx * math.sin(rad) + sy * math.cos(rad) + dy,
    )


def compose(hip_dx, hip_dy, torso_rot, arm_rot, carton_dx, carton_dy, carton_rot):
    canvas = load(BG)
    canvas.alpha_composite(load(ART / "shot09-contact-shadow.png"))
    canvas.alpha_composite(load(ART / "shot09-left-foot.png"))
    canvas.alpha_composite(load(ART / "shot09-right-foot.png"))

    lhip = (LHIP[0] + hip_dx, LHIP[1] + hip_dy)
    rhip = (RHIP[0] + hip_dx, RHIP[1] + hip_dy)
    lk = solve_knee(lhip, LANK, dist(LHIP, LKNEE), dist(LKNEE, LANK), LKNEE)
    rk = solve_knee(rhip, RANK, dist(RHIP, RKNEE), dist(RKNEE, RANK), RKNEE)

    lshin, _ = pose_bone(load(ART / "shot09-left-shin.png"), LANK, LKNEE, LANK, lk)
    rshin, _ = pose_bone(load(ART / "shot09-right-shin.png"), RANK, RKNEE, RANK, rk)
    lthigh, _ = pose_bone(load(ART / "shot09-left-thigh.png"), LHIP, LKNEE, lhip, lk)
    rthigh, _ = pose_bone(load(ART / "shot09-right-thigh.png"), RHIP, RKNEE, rhip, rk)
    canvas.alpha_composite(lshin)
    canvas.alpha_composite(rshin)
    canvas.alpha_composite(lthigh)
    canvas.alpha_composite(rthigh)

    torso = rot(load(ART / "shot09-torso.png"), torso_rot, HIP_MID)
    torso = shift(torso, hip_dx, hip_dy)
    canvas.alpha_composite(torso)

    # Shoulder travels with the torso. Arm rotation is added at that shoulder.
    shoulder = (
        HIP_MID[0] + (SHOULDER[0] - HIP_MID[0]),
        HIP_MID[1] + (SHOULDER[1] - HIP_MID[1]),
    )
    # Apply the same torso rotation around the hip, then the hip shift.
    rad = math.radians(torso_rot)
    sx = shoulder[0] - HIP_MID[0]
    sy = shoulder[1] - HIP_MID[1]
    shoulder = (
        HIP_MID[0] + sx * math.cos(rad) - sy * math.sin(rad) + hip_dx,
        HIP_MID[1] + sx * math.sin(rad) + sy * math.cos(rad) + hip_dy,
    )
    arm_deg = torso_rot + arm_rot
    arm = rot(load(ART / "shot09-gripping-arm.png"), arm_deg, SHOULDER)
    arm = shift(arm, shoulder[0] - SHOULDER[0], shoulder[1] - SHOULDER[1])
    hand = moved_point(HAND, SHOULDER, arm_deg, shoulder[0] - SHOULDER[0], shoulder[1] - SHOULDER[1])
    # Carton stays on the hand. Extra offsets are the weight lag.
    follow_dx = hand[0] - HAND[0] + carton_dx
    follow_dy = hand[1] - HAND[1] + carton_dy
    carton = rot(load(ART / "shot09-carton.png"), carton_rot, CARTON)
    carton = shift(carton, follow_dx, follow_dy)
    canvas.alpha_composite(carton)
    canvas.alpha_composite(arm)
    return canvas, lk, rk, shoulder, hand, follow_dx, follow_dy


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    cut_legs()
    arm = np.array(load(ART / "shot09-gripping-arm.png"))[:, :, 3]
    ys, xs = np.where(arm > 12)
    print("arm top", int(xs[ys.argmin()]), int(ys.min()), "bbox", int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))

    beats = [
        ("rest", 0, 0, 0, 0, 0, 0, 0),
        ("dip", 0, 16, 2, 1, 0, 14, 1),
        ("mid", 4, -36, -3, -4, 6, -28, -2),
        ("lift", 6, -72, -6, -4, 0, 8, -2),
    ]
    frames = []
    for name, hdx, hdy, trot, arot, cdx, cdy, crot in beats:
        im, lk, rk, shoulder, hand, fdx, fdy = compose(hdx, hdy, trot, arot, cdx, cdy, crot)
        im.convert("RGB").save(QA / f"pose_{name}.png")
        im.crop((340, 200, 1500, 1060)).convert("RGB").save(QA / f"pose_{name}.jpg", quality=88)
        frames.append(im.crop((340, 180, 1500, 1060)).resize((386, 293)).convert("RGB"))
        print(name, "lk", tuple(round(v, 1) for v in lk), "rk", tuple(round(v, 1) for v in rk), "hand", tuple(round(v, 1) for v in hand), "carton", round(fdx, 1), round(fdy, 1))
    sheet = Image.new("RGB", (386 * 4, 293))
    for i, frame in enumerate(frames):
        sheet.paste(frame, (i * 386, 0))
    sheet.save(QA / "pose_sheet.jpg", quality=90)


if __name__ == "__main__":
    main()
