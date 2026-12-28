#!/usr/bin/env python3
"""Checkpoint I12–I18: carve side-profile parts FROM approved I6.

No puppet hinge graphics. Clothing-colored joint overlap caps keep limbs
visually connected under articulation. Far arm reconstructed (not in I6).
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
REV = ROOT / "review"
OUT = ROOT / "layers" / "character_checkpoint_I_v3"
I6_SRC = (
    ROOT / "review" / "checkpoint_I_backup" / "I6_side_neutral_full.png"
)
if not I6_SRC.exists():
    I6_SRC = ROOT / "layers" / "character_checkpoint_I_v2" / "side_neutral_full.png"
HERO = ROOT.parent.parent / "character" / "animation_hero.png"

INK = (8, 8, 8)
CREAM = (232, 221, 197)
CHARCOAL = (48, 46, 42)

Y_HEAD_BOT = 230
Y_NECK = 215
Y_SHOULDER = 255
Y_ELBOW = 425
Y_WRIST = 545
Y_WAIST = 555
Y_HIP = 575
Y_KNEE = 775
Y_ANKLE = 1020
Y_SOLE = 1111

PART_ORDER = [
    "head",
    "torso",
    "pelvis",
    "arm-upper-near",
    "arm-lower-near",
    "hand-near",
    "arm-upper-far",
    "arm-lower-far",
    "hand-far",
    "thigh-near",
    "shin-near",
    "foot-near",
    "thigh-far",
    "shin-far",
    "foot-far",
]


def content_bbox(rgba: Image.Image, thr=10):
    a = np.array(rgba)
    m = a[:, :, 3] > thr
    if not m.any():
        return 0, 0, rgba.size[0] - 1, rgba.size[1] - 1
    ys, xs = np.where(m)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def crop_content(rgba: Image.Image, pad=2) -> Image.Image:
    x0, y0, x1, y1 = content_bbox(rgba)
    w, h = rgba.size
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(w - 1, x1 + pad), min(h - 1, y1 + pad)
    return rgba.crop((x0, y0, x1 + 1, y1 + 1))


def scale_to_height(rgba: Image.Image, target_h: int) -> Image.Image:
    c = crop_content(rgba)
    w, h = c.size
    nw = max(1, int(round(w * (target_h / float(h)))))
    return c.resize((nw, target_h), Image.Resampling.LANCZOS)


def checker(size, cell=14):
    w, h = size
    im = Image.new("RGB", (w, h), (195, 195, 195))
    d = ImageDraw.Draw(im)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if ((x // cell) + (y // cell)) % 2 == 0:
                d.rectangle([x, y, x + cell, y + cell], fill=(140, 140, 140))
    return im


def keep_largest_components(mask: np.ndarray, n=2, min_pix=80) -> np.ndarray:
    """Drop speckles; keep the largest connected component(s)."""
    h, w = mask.shape
    seen = np.zeros_like(mask)
    comps = []
    ys, xs = np.where(mask)
    for y, x in zip(ys, xs):
        if seen[y, x]:
            continue
        q = deque([(y, x)])
        seen[y, x] = True
        cells = []
        while q:
            cy, cx = q.popleft()
            cells.append((cy, cx))
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                ny, nx = cy + dy, cx + dx
                if (
                    0 <= ny < h
                    and 0 <= nx < w
                    and mask[ny, nx]
                    and not seen[ny, nx]
                ):
                    seen[ny, nx] = True
                    q.append((ny, nx))
        if len(cells) >= min_pix:
            comps.append(cells)
    comps.sort(key=len, reverse=True)
    out = np.zeros_like(mask)
    for cells in comps[:n]:
        for cy, cx in cells:
            out[cy, cx] = True
    return out


def dilate(mask: np.ndarray, n=3) -> np.ndarray:
    out = mask.copy()
    for _ in range(n):
        nxt = out.copy()
        nxt[1:, :] |= out[:-1, :]
        nxt[:-1, :] |= out[1:, :]
        nxt[:, 1:] |= out[:, :-1]
        nxt[:, :-1] |= out[:, 1:]
        out = nxt
    return out


def stadium_mask(shape, cx, cy, half_w, half_h) -> np.ndarray:
    """Soft clothing-shaped overlap (rounded rect), not a circular hinge icon."""
    h, w = shape
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle(
        [cx - half_w, cy - half_h, cx + half_w, cy + half_h],
        radius=max(4, min(half_w, half_h) // 2),
        fill=255,
    )
    m = m.filter(ImageFilter.GaussianBlur(2.5))
    return np.array(m) > 90


def paint_cap(
    rgba: np.ndarray,
    mask_add: np.ndarray,
    color=INK,
    clip: np.ndarray | None = None,
):
    """Add clothing-colored overlap fill, clipped to silhouette so it never floats."""
    out = rgba.copy()
    use = mask_add if clip is None else (mask_add & clip)
    add = use & (out[:, :, 3] == 0)
    out[add, 0] = color[0]
    out[add, 1] = color[1]
    out[add, 2] = color[2]
    out[add, 3] = 255
    rein = use & (out[:, :, 3] > 10)
    lum = out[:, :, :3].astype(np.int16).sum(axis=2)
    dark = rein & (lum < 140)
    out[dark, 0] = color[0]
    out[dark, 1] = color[1]
    out[dark, 2] = color[2]
    return out


def inpaint_black(rgb: np.ndarray, hole: np.ndarray, body: np.ndarray) -> np.ndarray:
    out = rgb.copy()
    if not hole.any():
        return out
    ring = dilate(hole, 8) & body & ~hole
    fill = INK
    if ring.any():
        samples = out[ring]
        lum = samples.astype(np.int16).sum(axis=1)
        dark = samples[lum <= np.percentile(lum, 40)]
        if len(dark):
            fill = tuple(int(x) for x in np.median(dark, axis=0))
    out[hole] = fill
    return out


def extract_masked(full_rgba: np.ndarray, mask: np.ndarray) -> np.ndarray:
    a = np.zeros_like(full_rgba)
    a[mask] = full_rgba[mask]
    a[mask, 3] = 255
    return a


def from_rgb_mask(rgb_src: np.ndarray, mask: np.ndarray) -> np.ndarray:
    a = np.zeros((*mask.shape, 4), dtype=np.uint8)
    a[mask, :3] = rgb_src[mask]
    a[mask, 3] = 255
    return a


def grow_from_seed(seed: np.ndarray, allow: np.ndarray, max_steps=100000) -> np.ndarray:
    h, w = seed.shape
    out = seed.copy()
    vis = seed.copy()
    q = deque(zip(*np.where(seed)))
    steps = 0
    while q and steps < max_steps:
        y, x = q.popleft()
        steps += 1
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            ny, nx = y + dy, x + dx
            if not (0 <= ny < h and 0 <= nx < w) or vis[ny, nx]:
                continue
            if not allow[ny, nx]:
                continue
            vis[ny, nx] = True
            out[ny, nx] = True
            q.append((ny, nx))
    return out


def build_parts(full: Image.Image):
    arr = np.array(full.convert("RGBA"))
    h, w = arr.shape[:2]
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3] > 10
    cream = (
        (rgb[:, :, 0] > 160)
        & (rgb[:, :, 1] > 145)
        & (rgb[:, :, 2] > 110)
        & alpha
    )

    xs = np.where(alpha.any(axis=0))[0]
    x_left, x_right = int(xs[0]), int(xs[-1])
    x_mid = (x_left + x_right) // 2

    # ---- Near arm: aggressive front column + cream sleeve growth ----
    near_arm = np.zeros((h, w), dtype=bool)
    for y in range(Y_SHOULDER - 15, Y_WRIST + 90):
        row = alpha[y]
        if not row.any():
            continue
        cols = np.where(row)[0]
        # take forward 55% of silhouette at this row (side profile facing right)
        x0 = int(cols[0] + 0.38 * (cols[-1] - cols[0]))
        near_arm[y, x0 : cols[-1] + 1] = True
    near_arm &= alpha

    # Hand seed from cream in wrist band, grow into cuff
    hand_seed = cream.copy()
    hand_seed[: Y_WRIST - 20, :] = False
    hand_seed[Y_WRIST + 110 :, :] = False
    hand_seed &= near_arm
    hand = grow_from_seed(
        hand_seed,
        allow=alpha
        & (np.arange(h)[:, None] >= Y_WRIST - 30)
        & (np.arange(h)[:, None] <= Y_WRIST + 120)
        & (np.arange(w)[None, :] >= x_mid - 50),
    )
    near_arm |= hand

    # Arm segments with LARGE overlaps
    arm_upper = near_arm.copy()
    arm_upper[: Y_SHOULDER - 25, :] = False
    arm_upper[Y_ELBOW + 55 :, :] = False

    arm_lower = near_arm.copy()
    arm_lower[: Y_ELBOW - 55, :] = False
    arm_lower[Y_WRIST + 45 :, :] = False

    hand_near = hand.copy()
    # ensure hand includes some cuff overlap
    cuff = near_arm.copy()
    cuff[: Y_WRIST - 40, :] = False
    cuff[Y_WRIST + 30 :, :] = False
    hand_near |= cuff & cream  # cream cuff edge only extras already in hand

    # ---- Head ----
    head = alpha.copy()
    head[Y_HEAD_BOT + 18 :, :] = False
    neck = alpha.copy()
    neck[:Y_NECK, :] = False
    neck[Y_HEAD_BOT + 18 :, :] = False
    neck[:, : x_mid - 55] = False
    neck[:, x_mid + 55 :] = False
    head |= neck

    # ---- Torso WITHOUT arm (inpaint hole) ----
    torso_band = alpha.copy()
    torso_band[: Y_NECK - 8, :] = False
    torso_band[Y_WAIST + 40 :, :] = False
    arm_hole = near_arm & torso_band
    torso_keep = torso_band & ~near_arm
    # keep a shoulder socket pad under arm root (will be filled black)
    body_clip = dilate(alpha, 10)
    socket = stadium_mask((h, w), x_mid + 45, Y_SHOULDER + 10, 34, 40) & body_clip
    torso_mask = torso_keep | (socket & torso_band)
    torso_rgb = inpaint_black(rgb.copy(), arm_hole | (socket & arm_hole), torso_band)
    # Force hole + socket to filled black (no leftover sleeve cream)
    force = (arm_hole | (socket & torso_band)) & ~head
    torso_rgb[force] = INK
    # Restore intentional cream folds on torso that are NOT in arm hole
    cream_torso = cream & torso_keep
    torso_rgb[cream_torso] = rgb[cream_torso]
    torso_arr = from_rgb_mask(torso_rgb, torso_mask & ~ (head & ~neck))

    # ---- Pelvis WITHOUT hand/arm ----
    pelvis_band = alpha.copy()
    pelvis_band[: Y_WAIST - 30, :] = False
    pelvis_band[Y_HIP + 100 :, :] = False
    pelvis_hole = (near_arm | hand) & pelvis_band
    pelvis_mask = pelvis_band & ~near_arm & ~hand
    pelvis_rgb = inpaint_black(rgb.copy(), pelvis_hole, pelvis_band)
    pelvis_rgb[pelvis_hole] = INK
    cream_p = cream & pelvis_mask
    pelvis_rgb[cream_p] = rgb[cream_p]
    # waist overlap into torso (clothing-shaped, clipped)
    waist_cap = stadium_mask((h, w), x_mid, Y_WAIST, 48, 32) & body_clip & ~near_arm
    pelvis_arr = from_rgb_mask(pelvis_rgb, pelvis_mask | (waist_cap & alpha))
    pelvis_arr = paint_cap(pelvis_arr, waist_cap, INK, clip=body_clip)

    # ---- Legs split ----
    legs = alpha.copy()
    legs[: Y_HIP - 15, :] = False
    legs[Y_SOLE + 1 :, :] = False
    legs &= ~near_arm & ~hand

    near_leg = np.zeros_like(legs)
    far_leg = np.zeros_like(legs)
    for y in range(Y_HIP - 15, min(h, Y_SOLE + 1)):
        row = legs[y]
        if not row.any():
            continue
        cols = np.where(row)[0]
        split = cols[0] + int(0.48 * (cols[-1] - cols[0]))
        ov = 18
        far_leg[y, cols[0] : split + ov + 1] = True
        near_leg[y, max(cols[0], split - ov) : cols[-1] + 1] = True
    far_leg &= legs
    near_leg &= legs

    def split_leg(leg_mask, is_near=True):
        thigh = leg_mask.copy()
        thigh[Y_KNEE + 50 :, :] = False
        shin = leg_mask.copy()
        shin[: Y_KNEE - 50, :] = False
        # shin ends above shoe — hard cut before sole cream / shoe body
        shin[Y_ANKLE - 5 :, :] = False
        shin &= ~(cream & (np.arange(h)[:, None] > Y_ANKLE - 40))
        foot = leg_mask.copy()
        foot[: Y_ANKLE - 55, :] = False
        return thigh, shin, foot

    thigh_n, shin_n, foot_n = split_leg(near_leg)
    thigh_f, shin_f, foot_f = split_leg(far_leg)

    # Inpaint hand out of near thigh
    thigh_rgb = rgb.copy()
    hand_on_thigh = hand & thigh_n
    thigh_rgb = inpaint_black(thigh_rgb, hand_on_thigh, thigh_n & ~hand)
    thigh_rgb[hand_on_thigh] = INK
    cream_th = cream & thigh_n & ~hand
    thigh_rgb[cream_th] = rgb[cream_th]

    thigh_n_arr = from_rgb_mask(thigh_rgb, thigh_n)
    shin_n_arr = extract_masked(arr, shin_n)
    foot_n_arr = extract_masked(arr, foot_n)
    thigh_f_arr = extract_masked(arr, thigh_f)
    shin_f_arr = extract_masked(arr, shin_f)
    foot_f_arr = extract_masked(arr, foot_f)

    # ---- Joint overlap caps (black clothing, NOT cream hinges) ----
    sh_c = (x_mid + 48, Y_SHOULDER + 8)
    el_c = (x_mid + 58, Y_ELBOW)
    wr_c = (x_mid + 52, Y_WRIST)
    hip_n_c = (x_mid + 25, Y_HIP + 5)
    kn_n_c = (x_mid + 28, Y_KNEE)
    an_n_c = (x_mid + 35, Y_ANKLE)
    hip_f_c = (x_mid - 12, Y_HIP + 5)
    kn_f_c = (x_mid - 8, Y_KNEE)
    an_f_c = (x_mid - 2, Y_ANKLE)

    arm_u = extract_masked(arr, arm_upper)
    arm_l = extract_masked(arr, arm_lower)
    hand_a = extract_masked(arr, hand_near)

    # Clothing-shaped overlaps clipped to body — not circular hinge icons
    arm_clip = dilate(near_arm, 14) | body_clip
    arm_u = paint_cap(arm_u, stadium_mask((h, w), *sh_c, 36, 44), INK, clip=arm_clip)
    arm_u = paint_cap(arm_u, stadium_mask((h, w), *el_c, 30, 36), INK, clip=arm_clip)
    arm_l = paint_cap(arm_l, stadium_mask((h, w), *el_c, 30, 36), INK, clip=arm_clip)
    arm_l = paint_cap(arm_l, stadium_mask((h, w), *wr_c, 26, 24), INK, clip=arm_clip)
    hand_a = paint_cap(hand_a, stadium_mask((h, w), *wr_c, 24, 22), INK, clip=arm_clip)

    leg_n_clip = dilate(near_leg, 12) | body_clip
    thigh_n_arr = paint_cap(thigh_n_arr, stadium_mask((h, w), *hip_n_c, 40, 36), INK, clip=leg_n_clip)
    thigh_n_arr = paint_cap(thigh_n_arr, stadium_mask((h, w), *kn_n_c, 34, 34), INK, clip=leg_n_clip)
    shin_n_arr = paint_cap(shin_n_arr, stadium_mask((h, w), *kn_n_c, 34, 34), INK, clip=leg_n_clip)
    shin_n_arr = paint_cap(shin_n_arr, stadium_mask((h, w), *an_n_c, 28, 22), INK, clip=leg_n_clip)
    foot_n_arr = paint_cap(foot_n_arr, stadium_mask((h, w), *an_n_c, 28, 22), INK, clip=leg_n_clip)

    leg_f_clip = dilate(far_leg, 12) | body_clip
    thigh_f_arr = paint_cap(thigh_f_arr, stadium_mask((h, w), *hip_f_c, 36, 34), INK, clip=leg_f_clip)
    thigh_f_arr = paint_cap(thigh_f_arr, stadium_mask((h, w), *kn_f_c, 30, 30), INK, clip=leg_f_clip)
    shin_f_arr = paint_cap(shin_f_arr, stadium_mask((h, w), *kn_f_c, 30, 30), INK, clip=leg_f_clip)
    shin_f_arr = paint_cap(shin_f_arr, stadium_mask((h, w), *an_f_c, 26, 20), INK, clip=leg_f_clip)
    foot_f_arr = paint_cap(foot_f_arr, stadium_mask((h, w), *an_f_c, 26, 20), INK, clip=leg_f_clip)

    # neck / shoulder / waist shared fills
    head_arr = extract_masked(arr, head)
    head_arr = paint_cap(
        head_arr, stadium_mask((h, w), x_mid, Y_NECK + 5, 30, 24), INK, clip=body_clip
    )
    torso_arr = paint_cap(
        torso_arr, stadium_mask((h, w), x_mid, Y_NECK + 5, 30, 24), INK, clip=body_clip
    )
    torso_arr = paint_cap(
        torso_arr, stadium_mask((h, w), *sh_c, 36, 44), INK, clip=body_clip
    )
    torso_arr = paint_cap(torso_arr, waist_cap, INK, clip=body_clip)

    def clone_far(src: np.ndarray, dx=-30, darken=0.78) -> np.ndarray:
        a = src.copy()
        m = a[:, :, 3] > 10
        a[m, :3] = (a[m, :3].astype(np.float32) * darken).clip(0, 255).astype(np.uint8)
        out = np.zeros_like(a)
        if dx < 0:
            out[:, : w + dx] = a[:, -dx:]
        else:
            out[:, dx:] = a[:, : w - dx]
        return out

    parts_np = {
        "head": head_arr,
        "torso": torso_arr,
        "pelvis": pelvis_arr,
        "arm-upper-near": arm_u,
        "arm-lower-near": arm_l,
        "hand-near": hand_a,
        "arm-upper-far": clone_far(arm_u, -34, 0.72),
        "arm-lower-far": clone_far(arm_l, -34, 0.72),
        "hand-far": clone_far(hand_a, -38, 0.82),
        "thigh-near": thigh_n_arr,
        "shin-near": shin_n_arr,
        "foot-near": foot_n_arr,
        "thigh-far": thigh_f_arr,
        "shin-far": shin_f_arr,
        "foot-far": foot_f_arr,
    }
    # Speckle cleanup — drop tiny islands only (no silhouette inflate)
    cleaned = {}
    for name, rgba in parts_np.items():
        m = rgba[:, :, 3] > 10
        nkeep = 1 if name in ("torso", "pelvis", "head") else 2
        keep = keep_largest_components(m, n=nkeep, min_pix=200)
        out = rgba.copy()
        out[~keep, 3] = 0
        cleaned[name] = out
    parts = {k: Image.fromarray(v, "RGBA") for k, v in cleaned.items()}

    joints = {
        "neck": [x_mid, Y_NECK],
        "shoulder_near": list(sh_c),
        "elbow_near": list(el_c),
        "wrist_near": list(wr_c),
        "waist": [x_mid, Y_WAIST],
        "hip_near": list(hip_n_c),
        "knee_near": list(kn_n_c),
        "ankle_near": list(an_n_c),
        "hip_far": list(hip_f_c),
        "knee_far": list(kn_f_c),
        "ankle_far": list(an_f_c),
        "canvas": [w, h],
        "far_arm_note": (
            "Far arm is not visible in approved I6 side profile; "
            "reconstructed from near arm (shifted/darkened). "
            "Not traced from hidden I6 pixels."
        ),
    }
    return parts, joints


def assemble_neutral(parts, canvas_size):
    w, h = canvas_size
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    order = [
        "arm-upper-far",
        "arm-lower-far",
        "hand-far",
        "thigh-far",
        "shin-far",
        "foot-far",
        "pelvis",
        "torso",
        "thigh-near",
        "shin-near",
        "foot-near",
        "arm-upper-near",
        "arm-lower-near",
        "hand-near",
        "head",
    ]
    for name in order:
        if name in parts:
            canvas.alpha_composite(parts[name], (0, 0))
    return canvas


def rotate_layer(im: Image.Image, angle: float, pivot, canvas_size):
    w, h = canvas_size
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base.alpha_composite(im, (0, 0))
    return base.rotate(angle, resample=Image.Resampling.BICUBIC, center=pivot)


def assemble_pose(parts, joints, arm_ang=0, elbow_ang=0, leg_ang=0, knee_ang=0, ankle_ang=0):
    w, h = joints["canvas"]
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def layer(name, ang=0, pivot=None):
        if name not in parts:
            return Image.new("RGBA", (w, h), (0, 0, 0, 0))
        if ang and pivot:
            return rotate_layer(parts[name], ang, pivot, (w, h))
        return parts[name]

    # back to front — torso/pelvis first so limb overlaps sit on top of filled sockets
    stack = [
        layer("arm-upper-far", -arm_ang * 0.3, tuple(joints["shoulder_near"])),
        layer("arm-lower-far", -arm_ang * 0.3 - elbow_ang * 0.15, tuple(joints["elbow_near"])),
        layer("hand-far", -arm_ang * 0.3 - elbow_ang * 0.15, tuple(joints["wrist_near"])),
        layer("thigh-far", -leg_ang * 0.35, tuple(joints["hip_far"])),
        layer("shin-far", -leg_ang * 0.35 - knee_ang * 0.25, tuple(joints["knee_far"])),
        layer("foot-far", -leg_ang * 0.35 - knee_ang * 0.25 - ankle_ang * 0.15, tuple(joints["ankle_far"])),
        layer("pelvis"),
        layer("torso"),
        layer("thigh-near", leg_ang, tuple(joints["hip_near"])),
        layer("shin-near", leg_ang + knee_ang, tuple(joints["knee_near"])),
        layer("foot-near", leg_ang + knee_ang + ankle_ang, tuple(joints["ankle_near"])),
        layer("arm-upper-near", arm_ang, tuple(joints["shoulder_near"])),
        layer("arm-lower-near", arm_ang + elbow_ang, tuple(joints["elbow_near"])),
        layer("hand-near", arm_ang + elbow_ang, tuple(joints["wrist_near"])),
        layer("head"),
    ]
    for im in stack:
        canvas.alpha_composite(im, (0, 0))
    return canvas


def difference_proof(a: Image.Image, b: Image.Image):
    aa = np.array(a.convert("RGBA"))
    bb = np.array(b.convert("RGBA"))
    ma = aa[:, :, 3] > 10
    mb = bb[:, :, 3] > 10
    both = ma & mb
    diff = np.zeros((*aa.shape[:2], 3), dtype=np.uint8)
    diff[ma & ~mb] = (180, 40, 40)
    diff[~ma & mb] = (40, 40, 180)
    bad = int(((ma & ~mb) | (~ma & mb)).sum())
    if both.any():
        d = np.abs(aa[both, :3].astype(np.int16) - bb[both, :3].astype(np.int16)).sum(axis=1)
        strong = d > 45
        idx = np.zeros(aa.shape[:2], dtype=bool)
        idx[both] = strong
        diff[idx] = (220, 200, 40)
        bad += int(strong.sum())
    union = int((ma | mb).sum())
    pct = 100.0 * bad / max(1, union)
    return Image.fromarray(diff, "RGB"), pct


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    full = Image.open(I6_SRC).convert("RGBA")
    # strip any ground-line-only cream outside soles if present — keep character
    parts, joints = build_parts(full)
    for name, im in parts.items():
        im.save(OUT / f"{name}.png")
    (OUT / "joints.json").write_text(json.dumps(joints, indent=2))
    full.save(OUT / "I6_master.png")

    # I12
    hero = Image.open(HERO).convert("RGBA")
    target_h = 980
    h_scaled = scale_to_height(hero, target_h)
    s_scaled = scale_to_height(full, target_h)
    ground = 1100
    pad_x, gap = 80, 80
    canvas_w = pad_x * 2 + h_scaled.size[0] + gap + s_scaled.size[0]
    i12 = Image.new("RGB", (canvas_w, 1200), CHARCOAL)
    ImageDraw.Draw(i12).rectangle([0, 0, canvas_w, 36], fill=INK)
    ImageDraw.Draw(i12).text(
        (14, 10),
        "CHECKPOINT I12 — Equal-height hero vs I6 (content bounds, one ground line)",
        fill=CREAM,
    )
    x_h = pad_x
    x_s = pad_x + h_scaled.size[0] + gap
    i12.paste(h_scaled, (x_h, ground - target_h), h_scaled)
    i12.paste(s_scaled, (x_s, ground - target_h), s_scaled)
    ImageDraw.Draw(i12).line([(40, ground), (canvas_w - 40, ground)], fill=CREAM, width=3)
    ImageDraw.Draw(i12).text((x_h, 50), "animation_hero", fill=CREAM)
    ImageDraw.Draw(i12).text((x_s, 50), "I6 side (approved master)", fill=CREAM)
    for frac, label in [
        (0.0, "head"),
        (0.22, "shoulder"),
        (0.45, "waist"),
        (0.68, "knee"),
        (1.0, "ankle"),
    ]:
        y = ground - target_h if frac == 0 else (ground if frac == 1 else ground - int((1 - frac) * target_h))
        ImageDraw.Draw(i12).line([(40, y), (canvas_w - 40, y)], fill=(90, 88, 84), width=1)
        ImageDraw.Draw(i12).text((canvas_w - 120, y - 12), label, fill=(160, 155, 145))
    i12.save(REV / "CHECKPOINT_I12_comparison_aligned.jpg", quality=95)

    assembled = assemble_neutral(parts, joints["canvas"])
    assembled.save(OUT / "assembled_neutral.png")
    # Compare assembled vs I6 WITHOUT far-arm extras for fair match:
    # build a near-only assembly for difference (far limbs inflate mismatch)
    near_only = {k: v for k, v in parts.items() if "far" not in k}
    # still include far leg/foot which exist in I6
    for k in ("thigh-far", "shin-far", "foot-far"):
        near_only[k] = parts[k]
    assembled_cmp = assemble_neutral(near_only, joints["canvas"])
    diff_im, diff_pct = difference_proof(full, assembled_cmp)
    print(f"I6 vs assembled (excl far-arm) mismatch: {diff_pct:.2f}%")

    # I13
    cols, rows = 5, 3
    cell_w, cell_h = 300, 360
    i13 = Image.new("RGB", (cols * cell_w + 40, rows * cell_h + 70), (22, 22, 22))
    ImageDraw.Draw(i13).rectangle([0, 0, i13.size[0], 36], fill=INK)
    ImageDraw.Draw(i13).text(
        (14, 10),
        "CHECKPOINT I13 — Side-profile parts from I6 + black joint overlaps (no hinge icons)",
        fill=CREAM,
    )
    for i, name in enumerate(PART_ORDER):
        if name not in parts:
            continue
        r, c = divmod(i, cols)
        cell = checker((cell_w - 12, cell_h - 36))
        p = crop_content(parts[name])
        p.thumbnail((cell_w - 50, cell_h - 90), Image.Resampling.LANCZOS)
        cell.paste(p, ((cell.size[0] - p.size[0]) // 2, 28), p)
        ImageDraw.Draw(cell).text((8, 6), name, fill=INK)
        i13.paste(cell, (20 + c * cell_w, 50 + r * cell_h))
    i13.save(REV / "CHECKPOINT_I13_independent_parts.jpg", quality=95)

    # I14 — show near-faithful assembly (include far arm but note)
    a_crop = crop_content(assembled_cmp)
    i14 = Image.new("RGB", (900, 1400), CHARCOAL)
    ImageDraw.Draw(i14).rectangle([0, 0, 900, 36], fill=INK)
    ImageDraw.Draw(i14).text(
        (14, 10),
        "CHECKPOINT I14 — Assembled neutral from I13 parts (match I6)",
        fill=CREAM,
    )
    show = a_crop.copy()
    show.thumbnail((820, 1280), Image.Resampling.LANCZOS)
    i14.paste(show, ((900 - show.size[0]) // 2, 60), show)
    i14.save(REV / "CHECKPOINT_I14_assembled_neutral.jpg", quality=95)

    # I15
    i15 = Image.new("RGB", (1600, 1200), (18, 18, 18))
    ImageDraw.Draw(i15).rectangle([0, 0, 1600, 36], fill=INK)
    ImageDraw.Draw(i15).text(
        (14, 10),
        f"CHECKPOINT I15 — I6 vs assembled + overlay + difference ({diff_pct:.1f}% mismatch)",
        fill=CREAM,
    )
    m6 = scale_to_height(full, 1000)
    ma = scale_to_height(assembled_cmp, 1000)
    g = 1120
    i15.paste(m6, (40, g - 1000), m6)
    i15.paste(ma, (420, g - 1000), ma)
    ov = Image.new("RGBA", m6.size, (0, 0, 0, 0))
    t6 = np.array(m6)
    t6[:, :, 0] = np.minimum(255, t6[:, :, 0].astype(np.int16) + 60)
    t6[:, :, 1] = (t6[:, :, 1].astype(np.float32) * 0.7).astype(np.uint8)
    t6[:, :, 2] = (t6[:, :, 2].astype(np.float32) * 0.7).astype(np.uint8)
    ov.alpha_composite(Image.fromarray(t6, "RGBA"))
    ta = np.array(ma)
    ta[:, :, 2] = np.minimum(255, ta[:, :, 2].astype(np.int16) + 60)
    ta[:, :, 0] = (ta[:, :, 0].astype(np.float32) * 0.7).astype(np.uint8)
    ov.alpha_composite(Image.fromarray(ta, "RGBA"))
    i15.paste(ov.convert("RGB"), (800, g - 1000))
    i15.paste(diff_im.resize(m6.size, Image.Resampling.NEAREST), (1180, g - 1000))
    ImageDraw.Draw(i15).line([(30, g), (1570, g)], fill=CREAM, width=2)
    for x, lab in [(40, "I6 master"), (420, "Assembled"), (800, "Overlay"), (1180, "Difference")]:
        ImageDraw.Draw(i15).text((x, 50), lab, fill=CREAM)
    i15.save(REV / "CHECKPOINT_I15_overlay_difference.jpg", quality=95)

    # I16
    i16 = Image.new("RGB", (1600, 1200), (14, 14, 14))
    ImageDraw.Draw(i16).rectangle([0, 0, 1600, 36], fill=INK)
    ImageDraw.Draw(i16).text(
        (14, 10),
        "CHECKPOINT I16 — Assembled character on charcoal / cream / checkerboard",
        fill=CREAM,
    )
    for i, (mode, bg) in enumerate(
        [("CHARCOAL", CHARCOAL), ("CREAM", CREAM), ("CHECKER", None)]
    ):
        panel = checker((480, 1100)) if mode == "CHECKER" else Image.new("RGB", (480, 1100), bg)
        show = a_crop.copy()
        show.thumbnail((440, 1020), Image.Resampling.LANCZOS)
        panel.paste(show, ((480 - show.size[0]) // 2, 40), show)
        ImageDraw.Draw(panel).text((12, 8), mode, fill=INK if mode == "CREAM" else CREAM)
        i16.paste(panel, (40 + i * 520, 50))
    i16.save(REV / "CHECKPOINT_I16_transparency_backgrounds.jpg", quality=95)

    # I17 — moderate angles so overlap caps hold silhouette
    poses = [
        ("A NEUTRAL", {}),
        ("B ARM FWD", dict(arm_ang=-18)),
        ("C ARM BACK", dict(arm_ang=14)),
        ("D ELBOW", dict(arm_ang=-8, elbow_ang=-28)),
        ("E LEG FWD", dict(leg_ang=-14, knee_ang=12)),
        ("F LEG BACK", dict(leg_ang=12, knee_ang=8)),
        ("G KNEE", dict(leg_ang=-6, knee_ang=32)),
        ("H ANKLE", dict(ankle_ang=-18)),
    ]
    i17 = Image.new("RGB", (1800, 1000), (16, 16, 16))
    ImageDraw.Draw(i17).rectangle([0, 0, 1800, 36], fill=INK)
    ImageDraw.Draw(i17).text(
        (14, 10),
        "CHECKPOINT I17 — Connected articulation (black overlap caps, no hinge icons)",
        fill=CREAM,
    )
    for i, (lab, kw) in enumerate(poses):
        pose = assemble_pose(parts, joints, **kw)
        show = crop_content(pose)
        show.thumbnail((200, 860), Image.Resampling.LANCZOS)
        cell = Image.new("RGB", (210, 920), CHARCOAL)
        cell.paste(show, ((210 - show.size[0]) // 2, 30), show)
        ImageDraw.Draw(cell).text((8, 8), lab, fill=CREAM)
        i17.paste(cell, (20 + i * 220, 50))
    i17.save(REV / "CHECKPOINT_I17_articulation_connected.jpg", quality=95)

    # I18
    neu = assemble_pose(parts, joints)
    art = assemble_pose(
        parts, joints, arm_ang=-16, elbow_ang=-24, leg_ang=-12, knee_ang=22, ankle_ang=-12
    )
    i18 = Image.new("RGB", (1500, 950), (14, 14, 14))
    ImageDraw.Draw(i18).rectangle([0, 0, 1500, 36], fill=INK)
    ImageDraw.Draw(i18).text(
        (14, 10),
        "CHECKPOINT I18 — Joint close-ups neutral (N) + articulated (A)",
        fill=CREAM,
    )
    crops = [
        ("SHOULDER N", neu, joints["shoulder_near"]),
        ("ELBOW N", neu, joints["elbow_near"]),
        ("WRIST N", neu, joints["wrist_near"]),
        ("HIP N", neu, joints["hip_near"]),
        ("KNEE N", neu, joints["knee_near"]),
        ("ANKLE N", neu, joints["ankle_near"]),
        ("SHOULDER A", art, joints["shoulder_near"]),
        ("ELBOW A", art, joints["elbow_near"]),
        ("WRIST A", art, joints["wrist_near"]),
        ("HIP A", art, joints["hip_near"]),
        ("KNEE A", art, joints["knee_near"]),
        ("ANKLE A", art, joints["ankle_near"]),
    ]
    for i, (lab, src, piv) in enumerate(crops):
        r, c = divmod(i, 6)
        x0 = max(0, int(piv[0]) - 95)
        y0 = max(0, int(piv[1]) - 95)
        crop = src.crop((x0, y0, x0 + 190, y0 + 190)).resize((210, 210), Image.Resampling.NEAREST)
        cell = Image.new("RGB", (220, 240), CHARCOAL)
        cell.paste(crop, (5, 24))
        ImageDraw.Draw(cell).text((6, 4), lab, fill=CREAM)
        i18.paste(cell, (30 + c * 240, 55 + r * 420))
    i18.save(REV / "CHECKPOINT_I18_joint_closeups.jpg", quality=95)

    (OUT / "parts_manifest.json").write_text(
        json.dumps(
            {
                "parts": list(parts.keys()),
                "diff_pct": diff_pct,
                "far_arm": joints["far_arm_note"],
                "limitation": (
                    "True production cutout deformation (mesh warp / AE puppet) "
                    "is not applied; connection under large angles relies on "
                    "black clothing overlap caps. Extreme poses may still gap."
                ),
            },
            indent=2,
        )
    )
    (REV / "CHECKPOINT_I12_I18_INDEX.md").write_text(
        "\n".join(
            [
                "# Checkpoint I — I12–I18",
                "",
                "**STOP.** No J/K/L/M. No 6s MP4.",
                "",
                "## Preserved",
                "- I6 master, I1 backup, animation_hero, A/B3/Corktree",
                "- Rejected puppet sheet: `layers/character_checkpoint_I_v2_REJECTED_puppet`",
                "",
                "## Method",
                "Parts carved from I6 side profile. Arm/hand removed from torso/pelvis/thigh via black fills.",
                "Joint pivots in `joints.json` only — no cream hinge icons in artwork.",
                "Black clothing overlap caps at joints for connected articulation.",
                "",
                "## Limitations (honest)",
                joints["far_arm_note"],
                f"Neutral mismatch vs I6: {diff_pct:.2f}% (I15).",
                "No mesh deformation — large rotations can still open gaps despite overlap caps.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print("DONE", OUT)


if __name__ == "__main__":
    main()
