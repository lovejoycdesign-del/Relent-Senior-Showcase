"""I29 joint correction for the retained FK overlap rig.

Rest poses stay the original clean artwork. Bent poses keep the original
sleeve and pant drawing, then replace only the broken hinge outline.
"""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\06-shot-06")
ASSET = ROOT / "layers" / "character_I28_I30"
INK = (10, 10, 10)
CREAM = (235, 219, 196)

SHOULDER = (109, 57)
ELBOW = (97, 235)
WRIST = (127, 415)
HIP = (107, 69)
KNEE = (103, 229)
ANKLE = (95, 446)


def load_rgba(path: Path) -> np.ndarray:
    return np.array(Image.open(path).convert("RGBA"))


def expand(arr: np.ndarray, pad: int) -> np.ndarray:
    canvas = np.zeros((arr.shape[0] + pad * 2, arr.shape[1] + pad * 2, 4), dtype=np.uint8)
    canvas[pad : pad + arr.shape[0], pad : pad + arr.shape[1]] = arr
    return canvas


def rotate(arr: np.ndarray, angle: float, center: tuple[float, float]) -> np.ndarray:
    if abs(angle) < 0.01:
        return arr
    im = Image.fromarray(arr).rotate(
        angle, resample=Image.Resampling.BICUBIC, center=center
    )
    return np.array(im)


def rotate_point(point, angle, center):
    if abs(angle) < 0.01:
        return point
    rad = np.deg2rad(angle)
    c, s = np.cos(rad), np.sin(rad)
    dx, dy = point[0] - center[0], point[1] - center[1]
    return (
        center[0] + dx * c + dy * s,
        center[1] - dx * s + dy * c,
    )


def split_arm(arm: np.ndarray):
    yy, xx = np.ogrid[: arm.shape[0], : arm.shape[1]]
    ex, ey = ELBOW
    wx, wy = WRIST
    src = arm[:, :, 3] > 8
    upper = np.zeros_like(arm)
    keep_u = ((yy <= ey + 8) | (((xx - ex) ** 2 + (yy - ey) ** 2) <= 60**2)) & src
    upper[keep_u] = arm[keep_u]
    forearm = np.zeros_like(arm)
    keep_f = ((yy >= ey - 8) | (((xx - ex) ** 2 + (yy - ey) ** 2) <= 60**2)) & src
    keep_f &= (yy <= wy + 14) | (((xx - wx) ** 2 + (yy - wy) ** 2) <= 38**2)
    forearm[keep_f] = arm[keep_f]
    hand = np.zeros_like(arm)
    keep_h = ((yy >= wy - 6) | (((xx - wx) ** 2 + (yy - wy) ** 2) <= 36**2)) & src
    hand[keep_h] = arm[keep_h]
    return upper, forearm, hand


def split_leg(leg: np.ndarray):
    yy, xx = np.ogrid[: leg.shape[0], : leg.shape[1]]
    kx, ky = KNEE
    ax, ay = ANKLE
    src = leg[:, :, 3] > 8
    thigh = np.zeros_like(leg)
    keep_t = ((yy <= ky + 10) | (((xx - kx) ** 2 + (yy - ky) ** 2) <= 58**2)) & src
    thigh[keep_t] = leg[keep_t]
    shin = np.zeros_like(leg)
    keep_s = ((yy >= ky - 10) | (((xx - kx) ** 2 + (yy - ky) ** 2) <= 58**2)) & src
    keep_s &= (yy <= ay + 12) | (((xx - ax) ** 2 + (yy - ay) ** 2) <= 46**2)
    shin[keep_s] = leg[keep_s]
    foot = np.zeros_like(leg)
    keep_f = ((yy >= ay - 8) | (((xx - ax) ** 2 + (yy - ay) ** 2) <= 48**2)) & src
    foot[keep_f] = leg[keep_f]
    return thigh, shin, foot


def fill_holes(rgba: np.ndarray) -> np.ndarray:
    sil = rgba[:, :, 3] > 40
    inv = (~sil).astype(np.uint8)
    ff = inv.copy()
    mask = np.zeros((inv.shape[0] + 2, inv.shape[1] + 2), np.uint8)
    cv2.floodFill(ff, mask, (0, 0), 2)
    rgba[ff == 1] = (*INK, 255)
    return rgba


def outline_marks(rgba: np.ndarray, band: float = 13) -> np.ndarray:
    sil = rgba[:, :, 3] > 40
    if not sil.any():
        return np.zeros(sil.shape, dtype=bool)
    dist = cv2.distanceTransform(sil.astype(np.uint8), cv2.DIST_L2, 5)
    lum = rgba[:, :, :3].astype(np.float32).mean(2)
    cream = (rgba[:, :, 3] > 30) & (lum > 100)
    return cream & (dist < band)


def smooth_joint(rgba: np.ndarray, joint, radius: float) -> np.ndarray:
    sil = (rgba[:, :, 3] > 40).astype(np.uint8) * 255
    contours, _ = cv2.findContours(sil, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return rgba
    cnt = max(contours, key=cv2.contourArea)
    pts = cnt[:, 0, :].astype(np.float32)
    n = len(pts)
    if n < 24:
        return rgba
    k = 8
    sm = np.zeros_like(pts)
    for i in range(n):
        acc = np.zeros(2, np.float32)
        for d in range(-k, k + 1):
            acc += pts[(i + d) % n]
        sm[i] = acc / float(2 * k + 1)
    jx, jy = joint
    out_pts = pts.copy()
    near = (pts[:, 0] - jx) ** 2 + (pts[:, 1] - jy) ** 2 <= radius * radius
    out_pts[near] = sm[near]
    new = np.zeros_like(sil)
    cv2.drawContours(new, [np.round(out_pts).astype(np.int32)], -1, 255, thickness=cv2.FILLED)
    rgba[(new > 0) & (sil == 0)] = (*INK, 255)
    yy, xx = np.ogrid[: rgba.shape[0], : rgba.shape[1]]
    zone = (xx - jx) ** 2 + (yy - jy) ** 2 <= (radius + 4) ** 2
    rgba[(sil > 0) & (new == 0) & zone] = (0, 0, 0, 0)
    return rgba


def repair(rgba, joint, radius, stale, stroke, close=7):
    out = rgba.copy()
    h, w = out.shape[:2]
    yy, xx = np.ogrid[:h, :w]
    zone = (xx - joint[0]) ** 2 + (yy - joint[1]) ** 2 <= radius * radius
    sil = (out[:, :, 3] > 40).astype(np.uint8) * 255
    opened = cv2.morphologyEx(
        sil, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    )
    out[zone & (sil > 0) & (opened == 0)] = (0, 0, 0, 0)
    out = fill_holes(out)
    sil = out[:, :, 3] > 40
    closed = (
        cv2.morphologyEx(
            sil.astype(np.uint8) * 255,
            cv2.MORPH_CLOSE,
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close)),
        )
        > 0
    )
    out[zone & closed & ~sil] = (*INK, 255)
    sil = out[:, :, 3] > 40
    dist = cv2.distanceTransform(sil.astype(np.uint8), cv2.DIST_L2, 5)
    lum = out[:, :, :3].astype(np.float32).mean(2)
    cream = (out[:, :, 3] > 30) & (lum > 90)
    out[zone & cream & (dist < 18)] = (*INK, 255)
    out[zone & cream & ~sil] = (0, 0, 0, 0)
    if stale is not None:
        out[zone & stale & (dist > 11)] = (*INK, 255)

    def smooth(a, b, v):
        t = np.clip((v - a) / (b - a), 0.0, 1.0)
        return t * t * (3.0 - 2.0 * t)

    lo, hi = stroke
    cover = smooth(lo - 0.8, lo + 0.3, dist) * (1.0 - smooth(hi - 0.3, hi + 0.8, dist))
    paint = zone & sil & (cover > 0.02)
    src = out[paint, :3].astype(np.float32)
    a = cover[paint][:, None]
    out[paint, :3] = np.clip(
        src * (1.0 - a) + np.array(CREAM, np.float32) * a, 0, 255
    ).astype(np.uint8)
    out[paint, 3] = 255

    raw_lum = rgba[:, :, :3].astype(np.float32).mean(2)
    folds = zone & (rgba[:, :, 3] > 30) & (raw_lum > 100) & (dist >= 18) & sil
    if stale is not None:
        folds &= ~stale
    out[folds] = rgba[folds]
    return out


def clip_joint_spikes(rgba: np.ndarray, joint, radius: float = 120) -> np.ndarray:
    """Remove sharp outward cusps near a bent joint and restroke only that edge."""
    out = rgba.copy()
    sil = (out[:, :, 3] > 40).astype(np.uint8) * 255
    contours, _ = cv2.findContours(sil, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return out
    cnt = max(contours, key=cv2.contourArea)
    pts = cnt[:, 0, :].astype(np.float32)
    n = len(pts)
    if n < 40:
        return out
    moments = cv2.moments(cnt)
    if moments["m00"] == 0:
        return out
    cx = moments["m10"] / moments["m00"]
    cy = moments["m01"] / moments["m00"]
    jx, jy = float(joint[0]), float(joint[1])
    span = 12
    kill = np.zeros(n, dtype=bool)
    for i in range(n):
        if (pts[i, 0] - jx) ** 2 + (pts[i, 1] - jy) ** 2 > radius * radius:
            continue
        a = pts[(i - span) % n]
        c = pts[(i + span) % n]
        b = pts[i]
        v1 = b - a
        v2 = c - b
        n1 = float(np.linalg.norm(v1))
        n2 = float(np.linalg.norm(v2))
        if n1 < 1 or n2 < 1:
            continue
        turn = float(np.degrees(np.arccos(np.clip(np.dot(v1, v2) / (n1 * n2), -1, 1))))
        if turn < 32:
            continue
        mid = 0.5 * (a + c)
        dist_b = np.hypot(b[0] - cx, b[1] - cy)
        dist_m = np.hypot(mid[0] - cx, mid[1] - cy)
        near_joint = (pts[i, 0] - jx) ** 2 + (pts[i, 1] - jy) ** 2 <= 108 * 108
        outward = dist_b > dist_m + 0.8
        inward_cusp = near_joint and dist_b < dist_m - 0.4 and turn >= 30
        if outward or inward_cusp:
            kill[i] = True
    if not kill.any():
        return out
    kill2 = kill.copy()
    for i in range(n):
        if kill[i]:
            for d in range(-4, 5):
                kill2[(i + d) % n] = True
    new = pts.copy()
    i = 0
    while i < n:
        if not kill2[i]:
            i += 1
            continue
        j = i
        while j < n and kill2[j]:
            j += 1
        left = (i - 1) % n
        right = j % n
        steps = max(1, j - i + 1)
        for k, idx in enumerate(range(i, min(j, n)), start=1):
            t = k / float(steps)
            new[idx] = (1.0 - t) * pts[left] + t * pts[right]
        i = max(j, i + 1)
    filled = np.zeros_like(sil)
    cv2.drawContours(filled, [np.round(new).astype(np.int32)], -1, 255, thickness=cv2.FILLED)
    yy, xx = np.ogrid[: out.shape[0], : out.shape[1]]
    zone = (xx - jx) ** 2 + (yy - jy) ** 2 <= (radius + 6) ** 2
    removed = (sil > 0) & (filled == 0) & zone
    added = (sil == 0) & (filled > 0) & zone
    out[removed] = (0, 0, 0, 0)
    out[added] = (*INK, 255)
    changed = removed | added
    if not changed.any():
        return out
    band = cv2.dilate(changed.astype(np.uint8), np.ones((19, 19), np.uint8)) > 0
    sil2 = out[:, :, 3] > 40
    dist = cv2.distanceTransform(sil2.astype(np.uint8), cv2.DIST_L2, 5)
    lum = out[:, :, :3].astype(np.float32).mean(2)
    cream = (out[:, :, 3] > 30) & (lum > 110)
    out[band & cream & (dist < 12)] = (*INK, 255)
    stroke = band & sil2 & (dist >= 4.2) & (dist <= 9.5)
    out[stroke, :3] = CREAM
    out[stroke, 3] = 255
    return out


def deepest_inner_defect(rgba: np.ndarray, joint, max_dist: float = 150, min_depth: float = 16):
    sil = (rgba[:, :, 3] > 40).astype(np.uint8) * 255
    contours, _ = cv2.findContours(sil, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return None
    cnt = max(contours, key=cv2.contourArea)
    hull = cv2.convexHull(cnt, returnPoints=False)
    if hull is None or len(hull) < 3:
        return None
    defects = cv2.convexityDefects(cnt, hull)
    if defects is None:
        return None
    best = None
    jx, jy = float(joint[0]), float(joint[1])
    for start, end, far, depth_raw in defects.reshape(-1, 4):
        fx = int(cnt[int(far), 0, 0])
        fy = int(cnt[int(far), 0, 1])
        depth = int(depth_raw) / 256.0
        dist = ((fx - jx) ** 2 + (fy - jy) ** 2) ** 0.5
        if dist < max_dist and depth >= min_depth and (best is None or depth > best[0]):
            best = (depth, fx, fy, int(far), cnt)
    return best


def erase_inner_spike(rgba: np.ndarray, joint) -> np.ndarray:
    """Drop the dangling cream spike left inside a bent elbow."""
    found = deepest_inner_defect(rgba, joint, 150, 16)
    if found is None:
        return rgba
    _depth, fx, fy, _far, _cnt = found
    out = rgba.copy()
    sil = out[:, :, 3] > 40
    dist = cv2.distanceTransform(sil.astype(np.uint8), cv2.DIST_L2, 5)
    lum = out[:, :, :3].astype(np.float32).mean(2)
    cream = (out[:, :, 3] > 20) & (lum > 70)
    interior = cream & (dist > 7)
    count, labels, stats, cents = cv2.connectedComponentsWithStats(interior.astype(np.uint8), 8)
    yy, xx = np.ogrid[: out.shape[0], : out.shape[1]]
    near = (xx - fx) ** 2 + (yy - fy) ** 2 <= 78 * 78
    kill = np.zeros(sil.shape, dtype=np.uint8)
    for i in range(1, count):
        comp = labels == i
        if not (comp & near).any():
            continue
        cx, cy = cents[i]
        far_fold = stats[i, cv2.CC_STAT_HEIGHT] > 48 and (cx - fx) ** 2 + (cy - fy) ** 2 > 55 * 55
        if far_fold:
            continue
        kill[comp] = 1
    kill = cv2.dilate(kill, np.ones((3, 3), np.uint8)) > 0
    out[kill & sil & (dist > 6.5)] = (*INK, 255)
    return out


def round_inner_corner(rgba: np.ndarray, joint, reach: float = 52, stroke=(3.6, 7.8)) -> np.ndarray:
    """Round a sharp inner knee crease without redrawing the calf outline."""
    found = deepest_inner_defect(rgba, joint, 140, 18)
    if found is None:
        return rgba
    _depth, fx, fy, _far, cnt = found
    pts = cnt[:, 0, :].astype(np.float32)
    n = len(pts)
    sm = pts.copy()
    for _ in range(10):
        nxt = sm.copy()
        for i in range(n):
            if (sm[i, 0] - fx) ** 2 + (sm[i, 1] - fy) ** 2 > reach * reach:
                continue
            acc = np.zeros(2, np.float32)
            for d in range(-22, 23):
                acc += sm[(i + d) % n]
            nxt[i] = acc / 45.0
        sm = nxt
    filled = np.zeros(rgba.shape[:2], np.uint8)
    cv2.drawContours(filled, [np.round(sm).astype(np.int32)], -1, 255, thickness=cv2.FILLED)
    out = rgba.copy()
    sil = out[:, :, 3] > 40
    yy, xx = np.ogrid[: out.shape[0], : out.shape[1]]
    zone = (xx - fx) ** 2 + (yy - fy) ** 2 <= (reach + 8) ** 2
    out[zone & (filled > 0) & ~sil] = (*INK, 255)
    out[zone & (filled == 0) & sil] = (0, 0, 0, 0)
    sil2 = out[:, :, 3] > 40
    dist = cv2.distanceTransform(sil2.astype(np.uint8), cv2.DIST_L2, 5)
    lum = out[:, :, :3].astype(np.float32).mean(2)
    out[zone & sil2 & (dist < 12) & (lum > 60)] = (*INK, 255)
    lo, hi = stroke
    stroke_mask = zone & sil2 & (dist >= lo) & (dist <= hi)
    out[stroke_mask, :3] = CREAM
    out[stroke_mask, 3] = 255
    return out


def clean_knee_marks(rgba: np.ndarray, joint, radius: float = 100) -> np.ndarray:
    """Remove the doubled inner-knee stroke and the dashed hinge seam."""
    out = rgba.copy()
    sil = out[:, :, 3] > 40
    dist = cv2.distanceTransform(sil.astype(np.uint8), cv2.DIST_L2, 5)
    lum = out[:, :, :3].astype(np.float32).mean(2)
    cream = (out[:, :, 3] > 25) & (lum > 80)
    yy, xx = np.ogrid[: out.shape[0], : out.shape[1]]
    zone = (xx - joint[0]) ** 2 + (yy - joint[1]) ** 2 <= radius * radius
    out[zone & cream & (dist >= 11)] = (*INK, 255)
    seam = zone & sil & (dist > 11) & (lum > 18) & (lum < 110)
    out[seam] = (*INK, 255)
    return out


def round_sharp_turns(rgba: np.ndarray, joint, radius: float, min_turn: float, stroke) -> np.ndarray:
    """Round sharp inner-joint turns that sit on the bent crease."""
    found = deepest_inner_defect(rgba, joint, radius + 20, 14)
    if found is None:
        return rgba
    _depth, fx, fy, _far, cnt = found
    pts = cnt[:, 0, :].astype(np.float32)
    n = len(pts)
    if n < 40:
        return rgba
    span = 10
    sharp = np.zeros(n, dtype=bool)
    for i in range(n):
        if (pts[i, 0] - fx) ** 2 + (pts[i, 1] - fy) ** 2 > 96 * 96:
            continue
        a = pts[(i - span) % n]
        c = pts[(i + span) % n]
        v1 = pts[i] - a
        v2 = c - pts[i]
        n1 = float(np.linalg.norm(v1))
        n2 = float(np.linalg.norm(v2))
        if n1 < 1 or n2 < 1:
            continue
        turn = float(np.degrees(np.arccos(np.clip(np.dot(v1, v2) / (n1 * n2), -1, 1))))
        if turn >= min_turn:
            sharp[i] = True
    if not sharp.any():
        return rgba
    mask = sharp.copy()
    for i in range(n):
        if sharp[i]:
            for d in range(-18, 19):
                mask[(i + d) % n] = True
    sm = pts.copy()
    for _ in range(8):
        nxt = sm.copy()
        for i in range(n):
            if not mask[i]:
                continue
            acc = np.zeros(2, np.float32)
            for d in range(-12, 13):
                acc += sm[(i + d) % n]
            nxt[i] = acc / 25.0
        sm = nxt
    filled = np.zeros(rgba.shape[:2], np.uint8)
    cv2.drawContours(filled, [np.round(sm).astype(np.int32)], -1, 255, thickness=cv2.FILLED)
    out = rgba.copy()
    sil = out[:, :, 3] > 40
    yy, xx = np.ogrid[: out.shape[0], : out.shape[1]]
    zone = (xx - fx) ** 2 + (yy - fy) ** 2 <= 120 * 120
    out[zone & (filled > 0) & ~sil] = (*INK, 255)
    out[zone & (filled == 0) & sil] = (0, 0, 0, 0)
    sil2 = out[:, :, 3] > 40
    dist = cv2.distanceTransform(sil2.astype(np.uint8), cv2.DIST_L2, 5)
    lum = out[:, :, :3].astype(np.float32).mean(2)
    # Restroke only where the contour actually moved.
    moved = zone & ((filled > 0) != sil)
    band = cv2.dilate(moved.astype(np.uint8), np.ones((17, 17), np.uint8)) > 0
    out[band & sil2 & (dist < 12) & (lum > 60)] = (*INK, 255)
    lo, hi = stroke
    stroke_mask = band & sil2 & (dist >= lo) & (dist <= hi)
    out[stroke_mask, :3] = CREAM
    out[stroke_mask, 3] = 255
    return out


def erase_stale_edge(rgba: np.ndarray, joint) -> np.ndarray:
    """Remove a leftover outline stroke just inside the bent crease."""
    found = deepest_inner_defect(rgba, joint, 160, 12)
    if found is None:
        return rgba
    _depth, fx, fy, _far, _cnt = found
    out = rgba.copy()
    sil = out[:, :, 3] > 40
    dist = cv2.distanceTransform(sil.astype(np.uint8), cv2.DIST_L2, 5)
    lum = out[:, :, :3].astype(np.float32).mean(2)
    cream = (out[:, :, 3] > 25) & (lum > 80)
    yy, xx = np.ogrid[: out.shape[0], : out.shape[1]]
    near = (xx - fx) ** 2 + (yy - fy) ** 2 <= 72 * 72
    out[near & cream & (dist >= 11) & (dist <= 20)] = (*INK, 255)
    return out


def composite(parts) -> np.ndarray:
    canvas = Image.new("RGBA", (parts[0].shape[1], parts[0].shape[0]), (0, 0, 0, 0))
    for part in parts:
        canvas.alpha_composite(Image.fromarray(part))
    return np.array(canvas)


def pose_arm(shoulder: float, elbow: float, wrist: float, pad: int = 220) -> np.ndarray:
    arm = load_rgba(ASSET / "arm_clean.png")
    if abs(shoulder) < 0.01 and abs(elbow) < 0.01 and abs(wrist) < 0.01:
        return expand(arm, pad)
    upper, forearm, hand = split_arm(arm)
    U, F, H = expand(upper, pad), expand(forearm, pad), expand(hand, pad)
    ex, ey = ELBOW[0] + pad, ELBOW[1] + pad
    wx, wy = WRIST[0] + pad, WRIST[1] + pad
    Hr = rotate(H, wrist, (wx, wy))
    Fr = rotate(F, elbow, (ex, ey))
    Hr = rotate(Hr, elbow, (ex, ey))
    raw = composite((Hr, Fr, U))
    if abs(elbow) > 0.4:
        marks = outline_marks(Fr) | outline_marks(U)
        raw = smooth_joint(raw, (ex, ey), 90)
        raw = repair(raw, (ex, ey), 90, marks, (4.3, 9.6), close=7)
        raw = clip_joint_spikes(raw, (ex, ey), 125)
        raw = erase_inner_spike(raw, (ex, ey))
        raw = round_sharp_turns(raw, (ex, ey), 150, 30, (4.3, 9.6))
        raw = erase_stale_edge(raw, (ex, ey))
        raw = round_sharp_turns(raw, (ex, ey), 150, 30, (4.3, 9.6))
        raw = erase_stale_edge(raw, (ex, ey))
    if abs(wrist) > 0.4:
        raw = fill_holes(raw)
    sx, sy = SHOULDER[0] + pad, SHOULDER[1] + pad
    if abs(shoulder) > 0.01:
        raw = rotate(raw, shoulder, (sx, sy))
    return raw


def pose_leg(hip: float, knee: float, ankle: float, pad: int = 240) -> np.ndarray:
    leg = load_rgba(ASSET / "leg_clean.png")
    if abs(hip) < 0.01 and abs(knee) < 0.01 and abs(ankle) < 0.01:
        return expand(leg, pad)
    thigh, shin, foot = split_leg(leg)
    T, S, F = expand(thigh, pad), expand(shin, pad), expand(foot, pad)
    kx, ky = KNEE[0] + pad, KNEE[1] + pad
    ax, ay = ANKLE[0] + pad, ANKLE[1] + pad
    ankle_now = rotate_point((ax, ay), knee, (kx, ky))
    Fr = rotate(rotate(F, ankle, (ax, ay)), knee, (kx, ky))
    Sr = rotate(S, knee, (kx, ky))
    raw = composite((Fr, Sr, T))
    if abs(knee) > 0.4:
        marks = outline_marks(Sr, 12) | outline_marks(T, 12)
        raw = smooth_joint(raw, (kx, ky), 96)
        raw = repair(raw, (kx, ky), 96, marks, (3.6, 7.8), close=15)
        raw = clip_joint_spikes(raw, (kx, ky), 120)
        raw = round_inner_corner(raw, (kx, ky), 64, (3.6, 7.8))
        raw = clean_knee_marks(raw, (kx, ky), 108)
        raw = round_sharp_turns(raw, (kx, ky), 140, 32, (3.6, 7.8))
        raw = clean_knee_marks(raw, (kx, ky), 108)
    if abs(ankle) > 0.4:
        marks = outline_marks(Fr, 12) | outline_marks(Sr, 12)
        raw = repair(raw, ankle_now, 58, marks, (4.2, 9.5), close=7)
    hx, hy = HIP[0] + pad, HIP[1] + pad
    if abs(hip) > 0.01:
        raw = rotate(raw, hip, (hx, hy))
    return raw


def shoe_mask(rgba: np.ndarray) -> np.ndarray:
    lum = rgba[:, :, :3].astype(np.float32).mean(2)
    cream = (rgba[:, :, 3] > 40) & (lum > 150)
    if not cream.any():
        return np.zeros(rgba.shape[:2], dtype=bool)
    ys, _xs = np.where(cream)
    y0 = max(0, int(ys.min()) - 8)
    region = np.zeros(rgba.shape[:2], dtype=bool)
    region[y0:, :] = (rgba[y0:, :, 3] > 40) & cream[y0:, :]
    # Include the sole band even where the cream edge is antialiased.
    region[y0:, :] |= (rgba[y0:, :, 3] > 40) & (lum[y0:, :] > 120)
    return region


def contact_shift(rgba: np.ndarray, ground_y: int, mode: str, lock_x: int | None):
    mask = shoe_mask(rgba)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return 0, 0, lock_x
    sole_y = int(ys.max())
    band = mask.copy()
    band[: max(0, sole_y - 3)] = False
    sole_xs = np.where(band.any(0))[0]
    if len(sole_xs) == 0:
        sole_xs = xs
    if mode == "heel":
        cx = int(sole_xs.min())
    elif mode == "toe":
        cx = int(sole_xs.max())
    else:
        cx = int(np.median(sole_xs))
    if lock_x is None:
        lock_x = cx
    return int(lock_x - cx), int(ground_y - sole_y), lock_x


def translate(rgba: np.ndarray, dx: int, dy: int) -> np.ndarray:
    out = np.zeros_like(rgba)
    h, w = rgba.shape[:2]
    x0, y0 = max(0, dx), max(0, dy)
    x1, y1 = min(w, w + dx), min(h, h + dy)
    sx0, sy0 = max(0, -dx), max(0, -dy)
    if x1 > x0 and y1 > y0:
        out[y0:y1, x0:x1] = rgba[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
    return out
