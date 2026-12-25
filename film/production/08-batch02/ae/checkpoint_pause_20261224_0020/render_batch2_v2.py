"""Batch 2 v2 preview renderer.

Python compositor matching the v2 AE keyframe intent.
Scene labels are omitted from the film.
Shot 11 reuses the approved v1 animation without a title.
Does not overwrite v1 review outputs.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
LAYERS = ROOT / "assets" / "layered_v2"
REVIEW = ROOT / "review"
FRAMES = ROOT / "review" / "v2-frames"
W, H, FPS = 1920, 1080, 24


def load_rgb(name: str) -> np.ndarray:
    return np.asarray(Image.open(LAYERS / name).convert("RGB"))


def load_rgba(name: str) -> np.ndarray:
    return np.asarray(Image.open(LAYERS / name).convert("RGBA"))


def over(dst: np.ndarray, src: np.ndarray, opacity: float = 1.0) -> np.ndarray:
    if opacity <= 0:
        return dst
    a = (src[:, :, 3].astype(np.float32) / 255.0) * opacity
    a3 = a[:, :, None]
    out = dst.astype(np.float32) * (1.0 - a3) + src[:, :, :3].astype(np.float32) * a3
    return np.clip(out, 0, 255).astype(np.uint8)


def shift_rgba(src: np.ndarray, dx: float, dy: float) -> np.ndarray:
    im = Image.fromarray(src, "RGBA")
    shifted = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shifted.paste(im, (int(round(dx)), int(round(dy))), im)
    return np.asarray(shifted)


def rotate_about(src: np.ndarray, angle: float, anchor: tuple[float, float]) -> np.ndarray:
    if abs(angle) < 0.01:
        return src
    im = Image.fromarray(src, "RGBA")
    # PIL rotates around image center; compensate by translating anchor to center, rotate, translate back.
    cx, cy = W / 2.0, H / 2.0
    ax, ay = anchor
    moved = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    moved.paste(im, (int(round(cx - ax)), int(round(cy - ay))), im)
    rotated = moved.rotate(angle, resample=Image.Resampling.BICUBIC, center=(cx, cy))
    back = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    back.paste(rotated, (int(round(ax - cx)), int(round(ay - cy))), rotated)
    return np.asarray(back)


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def contact_shadow(layer: np.ndarray, strength: float = 0.45) -> np.ndarray:
    alpha = layer[:, :, 3]
    ys, xs = np.where(alpha > 20)
    if len(xs) == 0:
        return np.zeros((H, W, 4), np.uint8)
    y1 = int(ys.max())
    band = np.zeros((H, W), np.uint8)
    y0 = max(0, y1 - 18)
    band[y0 : min(H, y1 + 8), max(0, int(xs.min()) - 12) : min(W, int(xs.max()) + 12)] = (
        alpha[y0 : min(H, y1 + 8), max(0, int(xs.min()) - 12) : min(W, int(xs.max()) + 12)]
    )
    blur = np.asarray(Image.fromarray(band).filter(ImageFilter.GaussianBlur(8)))
    out = np.zeros((H, W, 4), np.uint8)
    out[:, :, 3] = (blur.astype(np.float32) * strength).astype(np.uint8)
    return out


# --- measured joints ---
J08_SHOULDER = (1010.0, 340.0)
J08_ELBOW = (1102.0, 214.0)
J09_HIP = (620.0, 640.0)
J09_SHOULDER = (700.0, 430.0)
J12_HIP_L = (520.0, 780.0)
J12_HIP_R = (640.0, 780.0)


def rotate_point(x: float, y: float, angle: float, anchor: tuple[float, float]) -> tuple[float, float]:
    rad = math.radians(angle)
    ax, ay = anchor
    dx, dy = x - ax, y - ay
    # PIL rotate is counter-clockwise for positive angles.
    rx = dx * math.cos(rad) - dy * math.sin(rad)
    ry = dx * math.sin(rad) + dy * math.cos(rad)
    return ax + rx, ay + ry


def warp_rgba(src: np.ndarray, map_x: np.ndarray, map_y: np.ndarray) -> np.ndarray:
    import cv2

    rgb = cv2.remap(src[:, :, :3], map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    alpha = cv2.remap(src[:, :, 3], map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    out = np.zeros_like(src)
    out[:, :, :3] = rgb
    out[:, :, 3] = alpha
    return out


def shot07(t: float) -> np.ndarray:
    # Preserve establishing composition. Nearest truck creeps; workers stay in the plate.
    frame = load_rgb("shot07-bg.png").copy()
    creep = -22.0 * ease(t / 6.0)
    settle = 1.5 * math.sin(t * 1.4)
    frame = over(frame, shift_rgba(load_rgba("shot07-truck.png"), creep, settle))
    frame = over(frame, load_rgba("shot07-figure.png"))
    return frame


def shot08(t: float) -> np.ndarray:
    # Plate pose is the END of placement. Arm and carton stay locked so the hand keeps contact.
    # Beginning: carton lower, elbow bent. Middle: shoulder lifts. End: plate pose.
    u = ease(min(1.0, t / 4.2))
    shoulder = -18.0 * (1.0 - u)
    elbow = 14.0 * (1.0 - u)
    frame = load_rgb("shot08-bg.png").copy()
    frame = over(frame, load_rgba("shot08-figure.png"))
    upper = load_rgba("shot08-upperarm.png")
    fore = load_rgba("shot08-forearm.png")
    box = load_rgba("shot08-box.png")
    # Elbow bend first, then the whole arm and carton swing from the shoulder.
    elbow_now = rotate_point(J08_ELBOW[0], J08_ELBOW[1], 0, J08_ELBOW)
    fore = rotate_about(fore, elbow, J08_ELBOW)
    box = rotate_about(box, elbow, J08_ELBOW)
    upper = rotate_about(upper, shoulder, J08_SHOULDER)
    fore = rotate_about(fore, shoulder, J08_SHOULDER)
    box = rotate_about(box, shoulder, J08_SHOULDER)
    frame = over(frame, upper)
    frame = over(frame, fore)
    frame = over(frame, box)
    return frame


def shot09(t: float) -> np.ndarray:
    # Plate is the loaded crouch. Feet stay planted. Knees, hips, torso, and arms rise.
    # The carton follows the hands. This is a lift, not a whole-character slide.
    if t < 1.4:
        u = 0.0
    elif t < 4.6:
        u = ease((t - 1.4) / 3.2)
    else:
        u = 1.0
    fig = load_rgba("shot09-figure.png")
    box = load_rgba("shot09-box.png")
    yy, xx = np.mgrid[0:H, 0:W]
    # Feet below the ankles stay fixed. Knees rise less than the hips and shoulders.
    knee = np.clip((1000.0 - yy) / 160.0, 0.0, 1.0)
    hip = np.clip((860.0 - yy) / 220.0, 0.0, 1.0)
    shoulder = np.clip((700.0 - yy) / 260.0, 0.0, 1.0)
    lift = u * (18.0 * knee + 28.0 * hip + 10.0 * shoulder)
    # Slight straighten: the torso eases back as the load comes up.
    straighten = u * 10.0 * hip
    src_y = yy + lift
    src_x = xx + straighten
    lifted = warp_rgba(fig, src_x.astype(np.float32), src_y.astype(np.float32))
    hand_lift = float(u * (18.0 + 28.0 + 6.0))
    frame = load_rgb("shot09-bg.png").copy()
    frame = over(frame, lifted)
    frame = over(frame, shift_rgba(box, -u * 4.0, -hand_lift))
    return frame


def shot10(t: float) -> np.ndarray:
    # Aim, scan pulse, carton nudges on the belt.
    aim = math.sin(min(t, 1.2) / 1.2 * math.pi) * -4.0
    scan = 0.0
    if 1.0 <= t <= 3.6:
        scan = 0.35 + 0.45 * abs(math.sin((t - 1.0) * 6.0))
    nudge = 22.0 * ease(max(0.0, min(1.0, (t - 3.2) / 1.2)))
    frame = load_rgb("shot10-bg.png").copy()
    frame = over(frame, load_rgba("shot10-figure.png"))
    frame = over(frame, shift_rgba(load_rgba("shot10-box.png"), nudge, 0))
    frame = over(frame, rotate_about(load_rgba("shot10-scanner.png"), aim, (980.0, 620.0)))
    frame = over(frame, load_rgba("shot10-scanlight.png"), scan)
    return frame


def shot11(t: float) -> np.ndarray:
    # Approved v1 animation, preserved. Scene label omitted.
    import render_batch2_preview as v1

    v1.LAYERED = LAYERS
    bg = load_rgb("shot11-bg.png")
    fig = load_rgba("shot11-figure.png")
    head = load_rgba("shot11-headhand.png")
    fpos = v1.sample_keys([(0.0, [960, 548]), (2.0, [960, 552]), (4.0, [960, 550]), (6.0, [960, 551])], t)
    fscale = v1.sample_keys([(0.0, [100, 100]), (3.0, [101.2, 101.2]), (6.0, [102.0, 102.0])], t)
    hpos = v1.sample_keys([(0.0, [998, 412]), (1.5, [1000, 424]), (3.2, [999, 432]), (4.8, [998, 436]), (6.0, [998, 438])], t)
    hrot = v1.sample_keys([(0.0, -1.5), (2.0, 0.8), (4.0, 2.2), (6.0, 2.6)], t)
    frame = bg.copy()
    rgb, alpha = v1.scale_about(fig, (fscale[0] / 100.0, fscale[1] / 100.0), (960, 540), fpos, 0)
    frame = v1.over(frame, rgb, alpha)
    rgb, alpha = v1.rotate_about(head, hrot, (998, 420), hpos)
    frame = v1.over(frame, rgb, alpha)
    return frame


def shot12(t: float) -> np.ndarray:
    # Walk cycle on the approved rear figure. Legs articulate; the pose is not a static slide.
    cycle = 0.68
    phase = (t / cycle) * math.tau
    step = ease(min(1.0, t / 4.6))
    advance = 28.0 * step
    bob = 4.0 * abs(math.sin(phase))
    fig = load_rgba("shot12-figure.png")
    yy, xx = np.mgrid[0:H, 0:W]
    hip = 760.0
    foot = 1030.0
    leg_w = np.clip((yy - hip) / (foot - hip), 0.0, 1.0)
    # Opposite stride on each side of the stance. Hips stay attached.
    side = np.where(xx < 590, 1.0, -1.0)
    swing = 16.0 * np.sin(phase) * side * leg_w
    lift = np.maximum(0.0, np.sin(phase) * side) * 7.0 * leg_w
    # Inverse map: destination looks back along the walk and the stride.
    src_x = xx - advance - swing
    src_y = yy + bob * (1.0 - leg_w * 0.35) + lift
    walked = warp_rgba(fig, src_x.astype(np.float32), src_y.astype(np.float32))
    frame = load_rgb("shot12-bg.png").copy()
    frame = over(frame, contact_shadow(walked, 0.55))
    frame = over(frame, walked)
    return frame


SHOTS = [
    (7, 6.0, shot07),
    (8, 5.0, shot08),
    (9, 6.0, shot09),
    (10, 5.0, shot10),
    (11, 6.0, shot11),
    (12, 5.0, shot12),
]


def write_stills() -> None:
    out = REVIEW / "v2-mids"
    out.mkdir(parents=True, exist_ok=True)
    for num, dur, fn in SHOTS:
        for label, t in (("start", 0.15), ("mid", dur * 0.5), ("end", dur - 0.15)):
            im = Image.fromarray(fn(t))
            im.save(out / f"shot{num:02d}_{label}.png")
            print("wrote", num, label)


def write_frames() -> None:
    FRAMES.mkdir(parents=True, exist_ok=True)
    i = 0
    for num, dur, fn in SHOTS:
        n = int(round(dur * FPS))
        for f in range(n):
            t = f / FPS
            Image.fromarray(fn(t)).save(FRAMES / f"frame_{i:04d}.png")
            i += 1
        print("shot", num, "frames", n)
    print("total", i)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        write_frames()
    else:
        write_stills()
