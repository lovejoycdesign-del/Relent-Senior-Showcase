"""Bake Shot 09 lift keys for After Effects."""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets\shot09_articulated"

LHIP = (698.0, 668.0)
LKNEE = (552.0, 838.0)
LANK = (455.0, 962.0)
RHIP = (862.0, 656.0)
RKNEE = (1028.0, 868.0)
RANK = (1098.0, 964.0)
SHOULDER = (992.0, 348.0)
HAND = (1136.0, 852.0)
CARTON = (1210.0, 756.0)
HIP_MID = ((LHIP[0] + RHIP[0]) / 2.0, (LHIP[1] + RHIP[1]) / 2.0)
FPS = 24
DURATION = 4.5


def dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def ang(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def solve_knee(hip, ankle, l1, l2, prefer):
    dx = ankle[0] - hip[0]
    dy = ankle[1] - hip[1]
    d = math.hypot(dx, dy)
    max_d = l1 + l2 - 0.05
    if d > max_d:
        scale = max_d / d
        dx *= scale
        dy *= scale
        d = max_d
        ankle = (hip[0] + dx, hip[1] + dy)
    d = max(d, abs(l1 - l2) + 1.0)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    ux, uy = dx / d, dy / d
    px, py = hip[0] + a * ux, hip[1] + a * uy
    c1 = (px - uy * h, py + ux * h)
    c2 = (px + uy * h, py - ux * h)
    return c1 if dist(c1, prefer) <= dist(c2, prefer) else c2


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def pose_at(t):
    # Anticipation, weighted drive, settle, hold.
    if t <= 0.55:
        u = smooth(t / 0.55)
        hip_dx, hip_dy = 0.0, 14.0 * u
        torso_rot, arm_rot = 2.0 * u, 1.0 * u
        lag = 6.0 * u
        carton_rot = 0.8 * u
    elif t <= 2.40:
        u = smooth((t - 0.55) / 1.85)
        # Slow start so the carton resists, then the body drives through.
        drive = smooth(max(0.0, (u - 0.12) / 0.88))
        hip_dx = 6.0 * drive
        hip_dy = 14.0 + (-72.0 - 14.0) * drive
        torso_rot = 2.0 + (-6.0 - 2.0) * drive
        arm_rot = 1.0 + (-4.0 - 1.0) * drive
        lag = 6.0 * (1.0 - drive) + 10.0 * math.sin(drive * math.pi)
        carton_rot = 0.8 + (-2.4 - 0.8) * drive
    elif t <= 2.85:
        u = smooth((t - 2.40) / 0.45)
        hip_dx = 6.0
        hip_dy = -72.0 + 6.0 * u
        torso_rot = -6.0 + 0.6 * u
        arm_rot = -4.0 + 0.4 * u
        lag = 0.0
        carton_rot = -2.4 + 0.3 * u
    else:
        breath = math.sin((t - 2.85) * math.pi * 1.2) * 1.2
        hip_dx = 6.0
        hip_dy = -66.0 + breath
        torso_rot = -5.4
        arm_rot = -3.6
        lag = 0.0
        carton_rot = -2.1

    lhip = (LHIP[0] + hip_dx, LHIP[1] + hip_dy)
    rhip = (RHIP[0] + hip_dx, RHIP[1] + hip_dy)
    lk = solve_knee(lhip, LANK, dist(LHIP, LKNEE), dist(LKNEE, LANK), LKNEE)
    rk = solve_knee(rhip, RANK, dist(RHIP, RKNEE), dist(RKNEE, RANK), RKNEE)

    def bone(rest_a, rest_b, new_a, new_b):
        return {
            "pos": [round(new_a[0], 2), round(new_a[1], 2)],
            "rot": round(ang(new_a, new_b) - ang(rest_a, rest_b), 3),
        }

    rad = math.radians(torso_rot)
    sx = SHOULDER[0] - HIP_MID[0]
    sy = SHOULDER[1] - HIP_MID[1]
    shoulder = (
        HIP_MID[0] + sx * math.cos(rad) - sy * math.sin(rad) + hip_dx,
        HIP_MID[1] + sx * math.sin(rad) + sy * math.cos(rad) + hip_dy,
    )
    arm_deg = torso_rot + arm_rot
    hx = HAND[0] - SHOULDER[0]
    hy = HAND[1] - SHOULDER[1]
    ar = math.radians(arm_deg)
    hand = (
        shoulder[0] + hx * math.cos(ar) - hy * math.sin(ar),
        shoulder[1] + hx * math.sin(ar) + hy * math.cos(ar),
    )
    return {
        "t": round(t, 4),
        "leftThigh": bone(LHIP, LKNEE, lhip, lk),
        "leftShin": bone(LANK, LKNEE, LANK, lk),
        "rightThigh": bone(RHIP, RKNEE, rhip, rk),
        "rightShin": bone(RANK, RKNEE, RANK, rk),
        "torso": {"pos": [round(HIP_MID[0] + hip_dx, 2), round(HIP_MID[1] + hip_dy, 2)], "rot": round(torso_rot, 3)},
        "arm": {"pos": [round(shoulder[0], 2), round(shoulder[1], 2)], "rot": round(arm_deg, 3)},
        "carton": {
            "pos": [round(CARTON[0] + hand[0] - HAND[0], 2), round(CARTON[1] + hand[1] - HAND[1] + lag, 2)],
            "rot": round(carton_rot, 3),
        },
    }


def main() -> None:
    frames = []
    count = int(round(DURATION * FPS))
    for i in range(count + 1):
        t = min(DURATION, i / FPS)
        frames.append(pose_at(t))
    out = ART / "shot09_lift_keys.json"
    out.write_text(json.dumps({"fps": FPS, "duration": DURATION, "frames": frames}), encoding="utf-8")
    print(out, "frames", len(frames))
    print("rest", frames[0]["carton"], frames[0]["leftThigh"])
    print("lift", frames[int(2.40 * FPS)]["carton"], frames[int(2.40 * FPS)]["torso"])


if __name__ == "__main__":
    main()
