"""Bake Shot 08 carton follow keys and preview the place beats."""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\assets\shot08_articulated"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot08-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot08"
W, H = 1920, 1080
SHOULDER = (1002.0, 292.0)
ELBOW = (1052.0, 250.0)
# Carton visual center, used as the follow point.
CARTON = (1265.5, 128.5)

# time, shoulder, elbow, torso dx, torso dy, carton extra dx, carton extra dy, follow
BEATS = [
    (0.00, 12, 10, -6, 8, 0, 0, True),
    (0.35, 15, 12, -6, 11, 0, 0, True),
    (1.10, 6, 5, 2, 2, 0, 0, True),
    (1.80, 0, 0, 8, -2, 0, 0, True),
    (2.30, 1, 2, 8, 1, 0, 10, True),
    (2.70, 1, 2, 7, 1, 0, 10, False),
    (3.30, 5, 8, 4, 2, 0, 10, False),
    (4.00, 4, 6, 4, 2, 0, 10, False),
]


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def rot_point(px, py, deg, cx, cy):
    rad = math.radians(deg)
    # Clockwise, matching After Effects positive rotation.
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    dx = px - cx
    dy = py - cy
    return cx + dx * cos_a - dy * sin_a, cy + dx * sin_a + dy * cos_a


def follow_carton(shoulder, elbow, torso_dx, torso_dy, extra_dx, extra_dy):
    # Shoulder and elbow are drawn on the torso, so they travel with the weight shift.
    sx, sy = SHOULDER[0] + torso_dx, SHOULDER[1] + torso_dy
    ex, ey = ELBOW[0] + torso_dx, ELBOW[1] + torso_dy
    # Elbow itself rotates around the moved shoulder.
    ex, ey = rot_point(ex, ey, shoulder, sx, sy)
    px, py = CARTON
    px, py = px + torso_dx, py + torso_dy
    px, py = rot_point(px, py, elbow, ex, ey)
    px, py = rot_point(px, py, shoulder, sx, sy)
    return px + extra_dx, py + extra_dy, shoulder + elbow


def rot(im, deg, center):
    if abs(deg) < 0.01:
        return im
    return im.rotate(-deg, resample=Image.Resampling.BICUBIC, center=center)


def shift(im, dx, dy):
    if abs(dx) < 0.01 and abs(dy) < 0.01:
        return im
    return im.transform((W, H), Image.Transform.AFFINE, (1, 0, -dx, 0, 1, -dy), resample=Image.Resampling.BICUBIC)


def compose(beat, settled):
    _, shoulder, elbow, tdx, tdy, edx, edy, follow = beat
    canvas = load(BG)
    canvas.alpha_composite(load(ART / "shot08-contact-shadow.png"))
    canvas.alpha_composite(load(ART / "shot08-legs.png"))
    canvas.alpha_composite(shift(load(ART / "shot08-torso.png"), tdx, tdy))
    sx, sy = SHOULDER[0] + tdx, SHOULDER[1] + tdy
    ex, ey = ELBOW[0] + tdx, ELBOW[1] + tdy
    upper = shift(rot(load(ART / "shot08-upper-arm.png"), shoulder, SHOULDER), tdx, tdy)
    fore = rot(load(ART / "shot08-forearm-hand.png"), elbow, ELBOW)
    fore = rot(fore, shoulder, SHOULDER)
    fore = shift(fore, tdx, tdy)
    carton = load(ART / "shot08-carton.png")
    if follow:
        carton = shift(carton, tdx, tdy)
        # Elbow rotation is around the elbow after the torso shift, then shoulder.
        moved_elbow = (ex, ey)
        carton = rot(carton, elbow, moved_elbow)
        # After elbow rotation, shoulder rotation uses the moved shoulder.
        carton = rot(carton, shoulder, (sx, sy))
        carton = shift(carton, edx, edy)
    else:
        carton = shift(settled, edx, edy)
    canvas.alpha_composite(carton)
    canvas.alpha_composite(upper)
    canvas.alpha_composite(fore)
    return canvas


def main() -> None:
    keys = []
    settled = None
    frames = []
    for beat in BEATS:
        t, shoulder, elbow, tdx, tdy, edx, edy, follow = beat
        if follow:
            cx, cy, rot_deg = follow_carton(shoulder, elbow, tdx, tdy, edx, edy)
            # Capture the settled carton drawing at the last follow beat.
            if abs(t - 2.30) < 1e-6:
                settled_canvas = Image.new("RGBA", (W, H))
                carton = load(ART / "shot08-carton.png")
                carton = shift(carton, tdx, tdy)
                carton = rot(carton, elbow, (ELBOW[0] + tdx, ELBOW[1] + tdy))
                carton = rot(carton, shoulder, (SHOULDER[0] + tdx, SHOULDER[1] + tdy))
                settled = carton
        else:
            cx, cy, rot_deg = CARTON[0] + edx, CARTON[1] + edy, 0
            # Settled carton stays where the follow left it, plus the settle offset.
            cx, cy, rot_deg = follow_carton(1, 2, 8, 1, 0, 10)
        keys.append({"t": t, "shoulder": shoulder, "elbow": elbow, "tdx": tdx, "tdy": tdy, "carton": [round(cx, 2), round(cy, 2), round(rot_deg, 2)], "follow": follow})
        im = compose(beat, settled)
        im.convert("RGB").save(QA / f"beat_{t:04.2f}.png")
        frames.append(im.crop((700, 40, 1460, 1040)).resize((380, 500)).convert("RGB"))
    sheet = Image.new("RGB", (380 * 4, 500 * 2))
    for i, frame in enumerate(frames):
        sheet.paste(frame, ((i % 4) * 380, (i // 4) * 500))
    sheet.save(QA / "beat_sheet.jpg", quality=90)
    (ART / "shot08_place_keys.json").write_text(json.dumps(keys, indent=2), encoding="utf-8")
    print(json.dumps(keys, indent=2))


if __name__ == "__main__":
    main()
