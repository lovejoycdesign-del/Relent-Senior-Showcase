"""
RELENT Batch 2 preview renderer.

Composites layered assets with the same physical keyframe intent as
ae/Batch02_build_and_render.jsx when After Effects cannot launch on this worker.
Writes review MP4 + per-shot stills. Does not replace the editable AE project source.
"""
from __future__ import annotations

import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
LAYERED = ROOT / "assets" / "layered"
TITLES = LAYERED / "titles"
REVIEW = ROOT / "review"
EXPORT = ROOT / "ae" / "export"

W, H, FPS = 1920, 1080, 24


def load_rgba(path: Path):
    arr = np.array(Image.open(path).convert("RGBA"))
    return arr


def load_rgb(path: Path):
    return np.array(Image.open(path).convert("RGB"))


def lerp(a, b, t):
    return a + (b - a) * t


def sample_keys(keys, t):
    """keys: list of (time, value) where value is float or list/tuple."""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        t0, v0 = keys[i]
        t1, v1 = keys[i + 1]
        if t0 <= t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            # smoothstep ease similar to AE bezier soft ease
            u = u * u * (3 - 2 * u)
            if isinstance(v0, (list, tuple)):
                return [lerp(v0[j], v1[j], u) for j in range(len(v0))]
            return lerp(v0, v1, u)
    return keys[-1][1]


def rotate_about(rgba, angle_deg, anchor_xy, pos_xy):
    """Place rgba into full frame with rotation about anchor, position at pos."""
    h, w = rgba.shape[:2]
    ax, ay = anchor_xy
    px, py = pos_xy
    # Transform: move anchor to origin, rotate, move to pos
    M = cv2.getRotationMatrix2D((ax, ay), angle_deg, 1.0)
    # Adjust translation so anchor lands at pos
    # After rotation around (ax,ay), point (ax,ay) stays; we want it at (px,py)
    M[0, 2] += px - ax
    M[1, 2] += py - ay
    rgb = cv2.warpAffine(
        rgba[:, :, :3],
        M,
        (W, H),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0),
    )
    alpha = cv2.warpAffine(
        rgba[:, :, 3],
        M,
        (W, H),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=0,
    )
    return rgb, alpha


def scale_about(rgba, scale_xy, anchor_xy, pos_xy, angle_deg=0.0):
    sx, sy = scale_xy
    h, w = rgba.shape[:2]
    ax, ay = anchor_xy
    # Scale around anchor via affine
    M = np.array(
        [
            [sx * math.cos(math.radians(angle_deg)), sy * math.sin(math.radians(angle_deg)), 0],
            [-sx * math.sin(math.radians(angle_deg)), sy * math.cos(math.radians(angle_deg)), 0],
        ],
        dtype=np.float64,
    )
    # Proper similarity: use getRotationMatrix then scale
    M = cv2.getRotationMatrix2D((ax, ay), angle_deg, 1.0)
    M[0, 0] *= sx
    M[0, 1] *= sy
    M[1, 0] *= sx
    M[1, 1] *= sy
    # Recompute so anchor maps to pos after scaled rotation
    # getRotationMatrix2D keeps anchor fixed for rotation; scaling around anchor:
    M = np.array(
        [
            [sx * math.cos(math.radians(-angle_deg)), -sy * math.sin(math.radians(-angle_deg)), 0],
            [sx * math.sin(math.radians(-angle_deg)), sy * math.cos(math.radians(-angle_deg)), 0],
        ],
        dtype=np.float64,
    )
    # OpenCV angle is CCW for getRotationMatrix2D with positive degrees... use getRotationMatrix2D at scale
    avg = (sx + sy) / 2.0
    M = cv2.getRotationMatrix2D((ax, ay), angle_deg, avg)
    if abs(sx - sy) > 1e-6:
        # Non-uniform: build manually
        ang = math.radians(angle_deg)
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        # y-down: AE rotation clockwise positive roughly matches negative math for screen? Use AE-like clockwise.
        ang = math.radians(-angle_deg)
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        a = sx * cos_a
        b = sy * sin_a
        c = -sx * sin_a
        d = sy * cos_a
        tx = ax - a * ax - b * ay
        ty = ay - c * ax - d * ay
        M = np.array([[a, b, tx], [c, d, ty]], dtype=np.float64)
    px, py = pos_xy
    M[0, 2] += px - ax
    M[1, 2] += py - ay
    rgb = cv2.warpAffine(rgba[:, :, :3], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    alpha = cv2.warpAffine(rgba[:, :, 3], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return rgb, alpha


def over(dst, rgb, alpha):
    a = (alpha.astype(np.float32) / 255.0)[:, :, None]
    out = dst.astype(np.float32)
    out = rgb.astype(np.float32) * a + out * (1.0 - a)
    return np.clip(out, 0, 255).astype(np.uint8)


def title_opacity(t, dur):
    if t < 0.25:
        return t / 0.25
    fade_start = max(0.9, dur - 0.55)
    fade_end = max(1.15, dur - 0.2)
    if t < fade_start:
        return 1.0
    if t >= fade_end:
        return 0.0
    return 1.0 - (t - fade_start) / (fade_end - fade_start)


def composite_title(frame, title_rgba, t, dur):
    op = title_opacity(t, dur)
    if op <= 0:
        return frame
    a = (title_rgba[:, :, 3].astype(np.float32) / 255.0 * op)[:, :, None]
    rgb = title_rgba[:, :, :3].astype(np.float32)
    out = frame.astype(np.float32)
    out = rgb * a + out * (1.0 - a)
    return np.clip(out, 0, 255).astype(np.uint8)


def render_shot07(t):
    bg = load_rgb(LAYERED / "shot07-bg.png")
    fig = load_rgba(LAYERED / "shot07-figure.png")
    title = load_rgba(TITLES / "title-07.png")
    pos = sample_keys(
        [
            (0.0, [720, 1002]),
            (1.0, [742, 996]),
            (2.0, [764, 1002]),
            (3.0, [786, 995]),
            (4.2, [808, 1001]),
            (5.2, [822, 997]),
            (6.0, [830, 1000]),
        ],
        t,
    )
    rot = sample_keys(
        [(0.0, -1.2), (1.0, 1.0), (2.0, -0.8), (3.0, 1.1), (4.2, -0.6), (5.2, 0.5), (6.0, 0.2)],
        t,
    )
    rgb, a = rotate_about(fig, rot, (777, 1002), pos)
    frame = over(bg, rgb, a)
    return composite_title(frame, title, t, 6.0)


def render_shot08(t):
    bg = load_rgb(LAYERED / "shot08-bg.png")
    fig = load_rgba(LAYERED / "shot08-figure.png")
    arm = load_rgba(LAYERED / "shot08-forearm.png")
    box = load_rgba(LAYERED / "shot08-box.png")
    title = load_rgba(TITLES / "title-08.png")
    fpos = sample_keys([(0.0, [960, 548]), (1.2, [958, 552]), (2.6, [962, 546]), (4.0, [960, 550]), (5.0, [960, 548])], t)
    frot = sample_keys([(0.0, 0), (1.4, 1.4), (2.8, -0.6), (5.0, 0.3)], t)
    arot = sample_keys([(0.0, 8), (0.9, 2), (1.8, -6), (2.8, -10), (3.6, -4), (5.0, -2)], t)
    bpos = sample_keys(
        [(0.0, [960, 548]), (0.9, [968, 540]), (1.8, [986, 528]), (2.8, [1004, 518]), (3.8, [1012, 514]), (5.0, [1014, 512])],
        t,
    )
    brot = sample_keys([(0.0, -2), (1.8, 1.5), (2.8, 3.5), (5.0, 2)], t)
    frame = bg.copy()
    rgb, a = rotate_about(fig, frot, (960, 540), fpos)
    frame = over(frame, rgb, a)
    rgb, a = rotate_about(arm, arot, (1054, 296), (1054, 296))
    frame = over(frame, rgb, a)
    rgb, a = rotate_about(box, brot, (960, 540), bpos)
    frame = over(frame, rgb, a)
    return composite_title(frame, title, t, 5.0)


def render_shot09(t):
    bg = load_rgb(LAYERED / "shot09-bg.png")
    fig = load_rgba(LAYERED / "shot09-figure.png")
    box = load_rgba(LAYERED / "shot09-box.png")
    title = load_rgba(TITLES / "title-09.png")
    fpos = sample_keys(
        [(0.0, [906, 1068]), (1.2, [906, 1062]), (2.4, [908, 1040]), (3.6, [910, 1024]), (4.8, [912, 1028]), (6.0, [912, 1030])],
        t,
    )
    fscale = sample_keys(
        [(0.0, [100, 96]), (1.2, [100, 97]), (2.4, [100, 101]), (3.6, [100, 103]), (4.8, [100, 101]), (6.0, [100, 100])],
        t,
    )
    frot = sample_keys([(0.0, 4), (1.2, 3), (2.4, 0.5), (3.6, -1.2), (6.0, -0.4)], t)
    bpos = sample_keys(
        [(0.0, [1267, 930]), (1.2, [1268, 918]), (2.4, [1272, 860]), (3.6, [1276, 812]), (4.8, [1278, 820]), (6.0, [1278, 824])],
        t,
    )
    brot = sample_keys([(0.0, 6), (1.2, 4), (2.4, 1), (3.6, -2), (6.0, -1)], t)
    frame = bg.copy()
    rgb, a = scale_about(fig, (fscale[0] / 100.0, fscale[1] / 100.0), (906, 1053), fpos, frot)
    frame = over(frame, rgb, a)
    rgb, a = rotate_about(box, brot, (1267, 900), bpos)
    frame = over(frame, rgb, a)
    return composite_title(frame, title, t, 6.0)


def render_shot10(t):
    bg = load_rgb(LAYERED / "shot10-bg.png")
    fig = load_rgba(LAYERED / "shot10-figure.png")
    box = load_rgba(LAYERED / "shot10-box.png")
    scan = load_rgba(LAYERED / "shot10-scanner.png")
    title = load_rgba(TITLES / "title-10.png")
    fpos = sample_keys([(0.0, [960, 544]), (1.4, [958, 548]), (2.8, [962, 542]), (5.0, [960, 544])], t)
    bpos = sample_keys([(0.0, [960, 536]), (1.6, [962, 528]), (2.4, [964, 522]), (3.4, [964, 526]), (5.0, [964, 524])], t)
    srot = sample_keys([(0.0, 12), (0.8, 4), (1.4, -2), (1.7, -2), (2.2, 10), (3.0, 0), (3.4, -3), (5.0, 2)], t)
    spos = sample_keys(
        [(0.0, [995, 730]), (1.4, [1000, 700]), (1.7, [1002, 696]), (2.2, [996, 724]), (3.2, [1000, 702]), (5.0, [998, 708])],
        t,
    )
    frame = bg.copy()
    rgb, a = rotate_about(fig, 0, (960, 540), fpos)
    frame = over(frame, rgb, a)
    rgb, a = rotate_about(box, 0, (960, 540), bpos)
    frame = over(frame, rgb, a)
    rgb, a = rotate_about(scan, srot, (995, 720), spos)
    frame = over(frame, rgb, a)
    return composite_title(frame, title, t, 5.0)


def render_shot11(t):
    bg = load_rgb(LAYERED / "shot11-bg.png")
    fig = load_rgba(LAYERED / "shot11-figure.png")
    head = load_rgba(LAYERED / "shot11-headhand.png")
    title = load_rgba(TITLES / "title-11.png")
    fpos = sample_keys([(0.0, [960, 548]), (2.0, [960, 552]), (4.0, [960, 550]), (6.0, [960, 551])], t)
    fscale = sample_keys([(0.0, [100, 100]), (3.0, [101.2, 101.2]), (6.0, [102.0, 102.0])], t)
    hpos = sample_keys([(0.0, [998, 412]), (1.5, [1000, 424]), (3.2, [999, 432]), (4.8, [998, 436]), (6.0, [998, 438])], t)
    hrot = sample_keys([(0.0, -1.5), (2.0, 0.8), (4.0, 2.2), (6.0, 2.6)], t)
    frame = bg.copy()
    rgb, a = scale_about(fig, (fscale[0] / 100.0, fscale[1] / 100.0), (960, 540), fpos, 0)
    frame = over(frame, rgb, a)
    rgb, a = rotate_about(head, hrot, (998, 420), hpos)
    frame = over(frame, rgb, a)
    return composite_title(frame, title, t, 6.0)


def render_shot12(t):
    bg = load_rgb(LAYERED / "shot12-bg.png")
    fig = load_rgba(LAYERED / "shot12-figure.png")
    title = load_rgba(TITLES / "title-12.png")
    pos = sample_keys(
        [(0.0, [520, 1040]), (1.0, [548, 1032]), (2.0, [580, 1040]), (3.0, [614, 1031]), (4.0, [648, 1038]), (5.0, [676, 1034])],
        t,
    )
    rot = sample_keys([(0.0, -0.8), (1.0, 0.9), (2.0, -0.7), (3.0, 1.0), (4.0, -0.5), (5.0, 0.3)], t)
    rgb, a = rotate_about(fig, rot, (560, 1040), pos)
    frame = over(bg, rgb, a)
    return composite_title(frame, title, t, 5.0)


SHOTS = [
    (7, 6.0, render_shot07),
    (8, 5.0, render_shot08),
    (9, 6.0, render_shot09),
    (10, 5.0, render_shot10),
    (11, 6.0, render_shot11),
    (12, 5.0, render_shot12),
]


def main():
    REVIEW.mkdir(parents=True, exist_ok=True)
    EXPORT.mkdir(parents=True, exist_ok=True)
    mp4_path = REVIEW / "BATCH02_shots_07_12.mp4"
    # Write via OpenCV mp4v then remux with ffmpeg if available
    tmp = EXPORT / "batch02_preview_py.avi"
    fourcc = cv2.VideoWriter_fourcc(*"MJPG")
    writer = cv2.VideoWriter(str(tmp), fourcc, FPS, (W, H))
    if not writer.isOpened():
        raise RuntimeError("VideoWriter failed")

    mid_stills = {}
    frame_i = 0
    for n, dur, fn in SHOTS:
        nframes = int(round(dur * FPS))
        print(f"shot {n:02d}: {nframes} frames")
        for fi in range(nframes):
            t = fi / FPS
            frame = fn(t)
            writer.write(cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))
            if fi == nframes // 2:
                mid_stills[n] = frame
                Image.fromarray(frame).save(REVIEW / f"shot{n:02d}_mid.jpg", quality=90)
            frame_i += 1
    writer.release()
    print("wrote", tmp, "frames", frame_i)

    # Prefer ffmpeg H.264 MP4
    import shutil
    import subprocess

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        cmd = [
            ffmpeg,
            "-y",
            "-i",
            str(tmp),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "18",
            "-r",
            str(FPS),
            str(mp4_path),
        ]
        subprocess.check_call(cmd)
        print("wrote", mp4_path)
    else:
        # fallback copy avi naming
        out_avi = REVIEW / "BATCH02_shots_07_12.avi"
        out_avi.write_bytes(tmp.read_bytes())
        print("ffmpeg missing; wrote", out_avi)

    print("DONE preview render")


if __name__ == "__main__":
    main()
