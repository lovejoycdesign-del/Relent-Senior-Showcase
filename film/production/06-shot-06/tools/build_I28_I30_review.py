"""Build I28–I30 review stills, corrected motion frames, and frame inspection."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import i29_correct as rig

ROOT = rig.ROOT
REVIEW = ROOT / "review" / "I28_I30_ae"
AE = ROOT / "ae" / "I28_I30_interactive"
SEG = rig.ASSET / "segments"
CHARCOAL = (48, 46, 42)
BLACK = (8, 8, 8)
CREAM = (232, 221, 197)
INK = (8, 8, 8)

ARM_KEYS = [
    (0.00, 0, 0, 0),
    (0.55, -22, 0, 0),
    (1.15, 18, 0, 0),
    (1.70, 0, 0, 0),
    (2.20, 0, 45, 0),
    (2.70, 0, 75, 0),
    (3.20, 0, 90, 0),
    (3.70, 0, 90, 28),
    (4.25, 0, 40, -22),
    (4.85, 0, 0, 0),
]
# hip, knee, ankle, contact mode, planted
LEG_KEYS = [
    (0.00, 0, 0, 0, "flat", True),
    (0.70, -16, 0, 0, "flat", True),
    (1.40, 14, 0, 0, "flat", True),
    (2.05, 0, 0, 0, "flat", True),
    (2.55, -4, 40, 0, "flat", True),
    (3.05, -6, 70, 0, "flat", True),
    (3.55, 0, 8, 18, "heel", True),
    (4.05, 0, 0, 0, "flat", True),
    (4.55, 0, 4, -16, "toe", True),
    (5.05, 0, 10, -22, "toe", True),
    (5.35, 0, 16, -20, "toe", False),
    (5.70, 0, 0, 0, "flat", True),
]
ARM_DUR = 5.0
LEG_DUR = 6.0
FPS = 24
W, H = 1280, 720


def font(size):
    for name in ("arialbd.ttf", "arial.ttf"):
        path = Path(r"C:\Windows\Fonts") / name
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def lerp(a, b, t):
    return a + (b - a) * t


def sample_keys(keys, t, n):
    if t <= keys[0][0]:
        return keys[0][1 : 1 + n]
    if t >= keys[-1][0]:
        return keys[-1][1 : 1 + n]
    for i in range(len(keys) - 1):
        t0, t1 = keys[i][0], keys[i + 1][0]
        if t0 <= t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return tuple(lerp(keys[i][1 + k], keys[i + 1][1 + k], u) for k in range(n))
    return keys[-1][1 : 1 + n]


def sample_leg(t):
    if t <= LEG_KEYS[0][0]:
        row = LEG_KEYS[0]
        return row[1], row[2], row[3], row[4], row[5], 0
    for i in range(len(LEG_KEYS) - 1):
        t0, t1 = LEG_KEYS[i][0], LEG_KEYS[i + 1][0]
        if t0 <= t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            hip = lerp(LEG_KEYS[i][1], LEG_KEYS[i + 1][1], u)
            knee = lerp(LEG_KEYS[i][2], LEG_KEYS[i + 1][2], u)
            a0 = -(LEG_KEYS[i][1] + LEG_KEYS[i][2]) if LEG_KEYS[i][4] == "flat" else LEG_KEYS[i][3]
            a1 = -(LEG_KEYS[i + 1][1] + LEG_KEYS[i + 1][2]) if LEG_KEYS[i + 1][4] == "flat" else LEG_KEYS[i + 1][3]
            ankle = lerp(a0, a1, u)
            mode = LEG_KEYS[i][4] if u < 0.5 else LEG_KEYS[i + 1][4]
            planted = LEG_KEYS[i][5] and LEG_KEYS[i + 1][5]
            lift = 0
            if not planted and LEG_KEYS[i + 1][5]:
                lift = int(round(18 * (1.0 - u)))
                planted = lift == 0
            elif not planted:
                lift = 18
            return hip, knee, ankle, mode, planted, lift
    row = LEG_KEYS[-1]
    return row[1], row[2], row[3], row[4], row[5], 0


def on_bg(rgba, color):
    bg = Image.new("RGBA", (rgba.shape[1], rgba.shape[0]), color + (255,))
    bg.alpha_composite(Image.fromarray(rgba))
    return bg.convert("RGB")


def checker(size, cell=16):
    im = Image.new("RGB", size, (210, 210, 210))
    draw = ImageDraw.Draw(im)
    for y in range(0, size[1], cell):
        for x in range(0, size[0], cell):
            if (x // cell + y // cell) % 2 == 0:
                draw.rectangle((x, y, x + cell - 1, y + cell - 1), fill=(245, 245, 245))
    return im


def paste_rgba(base, rgba, xy):
    layer = Image.fromarray(rgba)
    base.paste(layer, xy, layer)


def limb_height(rgba):
    ys = np.where(rgba[:, :, 3] > 20)[0]
    return int(ys.max() - ys.min() + 1)


def build_i28():
    i19 = Image.open(ROOT / "review" / "CHECKPOINT_I19_arm_construction.png").convert("RGB")
    i20 = Image.open(ROOT / "review" / "CHECKPOINT_I20_leg_construction.png").convert("RGB")
    src_arm = i19.crop((40, 78, 390, 628))
    src_leg = i20.crop((140, 90, 460, 640))
    arm = rig.load_rgba(rig.ASSET / "arm_clean.png")
    leg = rig.load_rgba(rig.ASSET / "leg_clean.png")

    def fit_h(im, target_h):
        scale = target_h / im.height
        return im.resize((max(1, int(im.width * scale)), target_h), Image.Resampling.LANCZOS), scale

    def source_limb_box(im):
        import cv2

        arr = np.array(im)
        plate = np.median(
            np.stack([arr[2, 2], arr[2, -3], arr[-3, 2], arr[-3, -3]]).astype(np.float32),
            axis=0,
        )
        dist = np.linalg.norm(arr.astype(np.float32) - plate, axis=2)
        limb = (dist > 22).astype(np.uint8)
        n, lab, stats, _ = cv2.connectedComponentsWithStats(limb, 8)
        best = 1 + int(np.argmax(stats[1:, 4]))
        ys, xs = np.where(lab == best)
        return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())

    def crop_box(im, box, margin=8):
        x0, y0, x1, y1 = box
        return im.crop(
            (
                max(0, x0 - margin),
                max(0, y0 - margin),
                min(im.width, x1 + margin + 1),
                min(im.height, y1 + margin + 1),
            )
        )

    target = 500
    arm_box = source_limb_box(src_arm)
    leg_box = source_limb_box(src_leg)
    src_arm_limb_h = arm_box[3] - arm_box[1] + 1
    src_leg_limb_h = leg_box[3] - leg_box[1] + 1
    arm_scale = target / src_arm_limb_h
    leg_scale = target / src_leg_limb_h
    src_arm_c = crop_box(src_arm, arm_box)
    src_leg_c = crop_box(src_leg, leg_box)
    src_arm_f = src_arm_c.resize(
        (max(1, int(src_arm_c.width * arm_scale)), max(1, int(src_arm_c.height * arm_scale))),
        Image.Resampling.LANCZOS,
    )
    src_leg_f = src_leg_c.resize(
        (max(1, int(src_leg_c.width * leg_scale)), max(1, int(src_leg_c.height * leg_scale))),
        Image.Resampling.LANCZOS,
    )
    arm_asset_scale = target / limb_height(arm)
    leg_asset_scale = target / limb_height(leg)
    arm_im = Image.fromarray(arm)
    leg_im = Image.fromarray(leg)
    arm_f = arm_im.resize(
        (max(1, int(arm_im.width * arm_asset_scale)), max(1, int(arm_im.height * arm_asset_scale))),
        Image.Resampling.LANCZOS,
    )
    leg_f = leg_im.resize(
        (max(1, int(leg_im.width * leg_asset_scale)), max(1, int(leg_im.height * leg_asset_scale))),
        Image.Resampling.LANCZOS,
    )
    arm_h = target
    leg_h = target

    sheet = Image.new("RGB", (3200, 1760), (18, 18, 18))
    draw = ImageDraw.Draw(sheet)
    draw.text((28, 18), "CHECKPOINT I28 — Clean asset extraction", fill=CREAM, font=font(36))
    draw.text(
        (28, 64),
        "Source and extract limbs share one display height. Checker, black, charcoal, and cream.",
        fill=(190, 180, 160),
        font=font(20),
    )

    def place_row(y, src, asset, title_src, title_asset):
        panels = [
            (src, title_src, CHARCOAL, False),
            (asset, title_asset + " checker", None, True),
            (asset, title_asset + " black", BLACK, False),
            (asset, title_asset + " charcoal", CHARCOAL, False),
            (asset, title_asset + " cream", CREAM, False),
        ]
        x = 24
        for im, label, bg, is_checker in panels:
            box_w, box_h = 610, 740
            panel = checker((box_w, box_h)) if is_checker else Image.new("RGB", (box_w, box_h), bg)
            px = (box_w - im.width) // 2
            py = (box_h - im.height) // 2
            if im.mode == "RGBA":
                panel.paste(im, (px, py), im)
            else:
                panel.paste(im, (px, py))
            sheet.paste(panel, (x, y))
            draw.text((x, y + box_h + 8), label, fill=CREAM, font=font(18))
            x += box_w + 18

    place_row(110, src_arm_f, arm_f, f"I19 source  scale {arm_scale:.2f}", "Arm")
    place_row(920, src_leg_f, leg_f, f"I20 source  scale {leg_scale:.2f}", "Leg")
    sheet.save(REVIEW / "CHECKPOINT_I28_clean_assets.png")
    return {
        "arm_display_h": arm_h,
        "leg_display_h": leg_h,
        "arm_src_scale": round(arm_scale, 3),
        "leg_src_scale": round(leg_scale, 3),
        "arm_native_h": limb_height(arm),
        "leg_native_h": limb_height(leg),
        "arm_source_limb_h": src_arm_limb_h,
        "leg_source_limb_h": src_leg_limb_h,
        "arm_display_limb_h": target,
        "leg_display_limb_h": target,
    }


def crop_joint(rgba, joint, box):
    view = on_bg(rgba, CHARCOAL)
    x, y = int(joint[0]), int(joint[1])
    l, t, r, b = box
    return view.crop((x + l, y + t, x + r, y + b))


def limb_crop(rgba, margin=18):
    ys, xs = np.where(rgba[:, :, 3] > 20)
    view = on_bg(rgba, CHARCOAL)
    return view.crop(
        (
            max(0, int(xs.min()) - margin),
            max(0, int(ys.min()) - margin),
            min(view.width, int(xs.max()) + margin),
            min(view.height, int(ys.max()) + margin),
        )
    )


def build_i29():
    pad_a, pad_l = 220, 240
    cells = []
    cells.append(("ARM REST", limb_crop(rig.pose_arm(0, 0, 0, pad_a))))
    for ang in (45, 75, 90):
        pose = rig.pose_arm(0, ang, 0, pad_a)
        cells.append((f"ELBOW {ang}", crop_joint(pose, (rig.ELBOW[0] + pad_a, rig.ELBOW[1] + pad_a), (-170, -190, 330, 200))))

    def hand_crop(pose):
        lum = pose[:, :, :3].astype(np.float32).mean(2)
        cream = (pose[:, :, 3] > 40) & (lum > 140)
        ys, xs = np.where(cream)
        cut = np.percentile(xs, 62)
        sel = xs >= cut
        view = on_bg(pose, CHARCOAL)
        return view.crop(
            (
                max(0, int(xs[sel].min()) - 70),
                max(0, int(ys[sel].min()) - 36),
                min(view.width, int(xs[sel].max()) + 24),
                min(view.height, int(ys[sel].max()) + 24),
            )
        )

    cells.append(("WRIST -24", hand_crop(rig.pose_arm(0, 20, -24, pad_a))))
    cells.append(("WRIST 28", hand_crop(rig.pose_arm(0, 70, 28, pad_a))))
    cells.append(("LEG REST", limb_crop(rig.pose_leg(0, 0, 0, pad_l))))
    for ang in (45, 75, 90):
        pose = rig.pose_leg(0, ang, 0, pad_l)
        cells.append((f"KNEE {ang}", limb_crop(pose, 16)))
    for ang, label in ((18, "ANKLE HEEL"), (-18, "ANKLE TOE"), (-28, "ANKLE LIFT")):
        pose = rig.pose_leg(0, 0, ang, pad_l)
        cells.append((label, limb_crop(pose, 12).crop((0, max(0, limb_crop(pose, 12).height - 280), limb_crop(pose, 12).width, limb_crop(pose, 12).height))))

    cols = 4
    cw, ch = 460, 420
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw + 40, rows * ch + 110), (18, 18, 18))
    draw = ImageDraw.Draw(sheet)
    draw.text((24, 16), "CHECKPOINT I29 — Joint close-ups", fill=CREAM, font=font(34))
    draw.text(
        (24, 60),
        "Elbow, wrist, knee, and ankle. Rest artwork is unchanged. Bent poses use the hinge correction.",
        fill=(190, 180, 160),
        font=font(18),
    )
    for i, (label, im) in enumerate(cells):
        r, c = divmod(i, cols)
        x, y = 20 + c * cw, 100 + r * ch
        panel = Image.new("RGB", (cw - 16, ch - 48), CHARCOAL)
        scale = min((panel.width - 12) / im.width, (panel.height - 12) / im.height)
        fitted = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.Resampling.LANCZOS)
        panel.paste(fitted, ((panel.width - fitted.width) // 2, (panel.height - fitted.height) // 2))
        sheet.paste(panel, (x, y))
        draw.text((x, y + panel.height + 6), label, fill=CREAM, font=font(18))
    sheet.save(REVIEW / "CHECKPOINT_I29_joint_closeups.png")


def export_segments():
    SEG.mkdir(parents=True, exist_ok=True)
    arm = rig.load_rgba(rig.ASSET / "arm_clean.png")
    leg = rig.load_rgba(rig.ASSET / "leg_clean.png")
    Image.fromarray(arm).save(SEG / "arm_full.png")
    Image.fromarray(leg).save(SEG / "leg_full.png")
    upper, forearm, hand = rig.split_arm(arm)
    thigh, shin, foot = rig.split_leg(leg)
    Image.fromarray(upper).save(SEG / "arm_upper.png")
    Image.fromarray(forearm).save(SEG / "arm_forearm.png")
    Image.fromarray(hand).save(SEG / "arm_hand.png")
    Image.fromarray(thigh).save(SEG / "leg_thigh.png")
    Image.fromarray(shin).save(SEG / "leg_shin.png")
    Image.fromarray(foot).save(SEG / "leg_foot.png")


def place_on_canvas(rgba, ground=False):
    canvas = Image.new("RGB", (W, H), CHARCOAL)
    x = (W - rgba.shape[1]) // 2
    y = (H - rgba.shape[0]) // 2
    if ground:
        y = 648 - (240 + 530)
    paste_rgba(canvas, rgba, (x, y))
    return canvas, x, y


def draw_ground(frame):
    draw = ImageDraw.Draw(frame)
    draw.rectangle((80, 650, W - 81, 653), fill=CREAM)
    return frame


def canvas_contact(frame, mode):
    arr = np.array(frame)
    shoe = np.abs(arr[:, :, 0].astype(int) - 48) > 12
    shoe[650:, :] = False
    shoe[:480, :] = False
    rows = np.where(shoe.any(1))[0]
    if len(rows) == 0:
        return None
    sole = int(rows.max())
    band = shoe[max(0, sole - 3) : sole + 1]
    xs = np.where(band.any(0))[0]
    if len(xs) == 0:
        return None
    if mode == "heel":
        return int(xs.min())
    if mode == "toe":
        return int(xs.max())
    return int(np.median(xs))


def sole_cream(frame):
    """Cream sole pixels only. Pant highlights sit above this band."""
    arr = np.array(frame)
    lum = arr.mean(2)
    cream = (lum > 150) & (arr[:, :, 0] > 140)
    cream[650:, :] = False
    cream[:610, :] = False
    return cream


def contact_point(frame):
    """Return the planted contact from the cream sole: heel, toe, or flat."""
    cream = sole_cream(frame)
    cols = np.where(cream.any(0))[0]
    rows = np.where(cream.any(1))[0]
    if len(cols) == 0 or len(rows) == 0:
        return None
    left, right = int(cols.min()), int(cols.max())
    width = max(1, right - left)
    heel_zone = cream[:, left : left + max(8, width // 4)]
    toe_zone = cream[:, right - max(8, width // 4) : right + 1]
    heel_rows = np.where(heel_zone.any(1))[0]
    toe_rows = np.where(toe_zone.any(1))[0]
    if len(heel_rows) == 0 or len(toe_rows) == 0:
        return None
    heel_low = int(heel_rows.max())
    toe_low = int(toe_rows.max())
    sole = int(rows.max())
    center = int(round((left + right) / 2))
    if abs(heel_low - toe_low) <= 8:
        return "flat", center, sole
    if heel_low > toe_low:
        return "heel", left, sole
    return "toe", right, sole


def shift_frame_y(frame, dy):
    if not dy:
        return frame
    shifted = Image.new("RGB", frame.size, CHARCOAL)
    shifted.paste(frame, (0, int(dy)))
    return shifted


def shift_frame(frame, dx):
    if not dx:
        return frame
    shifted = Image.new("RGB", frame.size, CHARCOAL)
    shifted.paste(frame, (int(dx), 0))
    return shifted


def shoe_bottom(frame):
    arr = np.array(frame)
    shoe = np.abs(arr[:, :, 0].astype(int) - 48) > 12
    shoe[:420, :] = False
    rows = np.where(shoe.any(1))[0]
    if len(rows) == 0:
        return None
    return int(rows.max())


def seat_shoe(frame, planted):
    """Seat the shoe, then draw the stationary guide once."""
    sole = shoe_bottom(frame)
    if sole is None:
        return draw_ground(frame)
    # Planted soles sit one pixel above the guide. Unplanted soles keep the lift.
    target = 649 if planted else min(sole, 648)
    dy = target - sole
    if dy:
        shifted = Image.new("RGB", frame.size, CHARCOAL)
        shifted.paste(frame, (0, dy))
        frame = shifted
    return draw_ground(frame)


def rest_contact_targets():
    """Ground marks taken from the planted rest shoe, before any roll."""
    pose = rig.pose_leg(0, 0, 0)
    frame, _, _ = place_on_canvas(pose, ground=True)
    sole = shoe_bottom(frame)
    if sole is not None:
        frame = shift_frame_y(frame, 649 - sole)
    cream = sole_cream(frame)
    cols = np.where(cream.any(0))[0]
    if len(cols) == 0:
        return None
    left, right = int(cols.min()), int(cols.max())
    return {
        "flat": int(round((left + right) / 2)),
        "heel": left,
        "toe": right,
    }


def render_motion():
    arm_dir = AE / "corrected" / "arm"
    leg_dir = AE / "corrected" / "leg"
    arm_dir.mkdir(parents=True, exist_ok=True)
    leg_dir.mkdir(parents=True, exist_ok=True)
    arm_n = int(ARM_DUR * FPS)
    leg_n = int(LEG_DUR * FPS)
    rest_targets = rest_contact_targets()
    held_dx = 0
    ground_pose = 240 + 532
    for i in range(arm_n):
        t = i / FPS
        sh, el, wr = sample_keys(ARM_KEYS, t, 3)
        frame, _, _ = place_on_canvas(rig.pose_arm(sh, el, wr))
        frame.save(arm_dir / f"arm_{i:04d}.png")
    for i in range(leg_n):
        t = i / FPS
        hip, knee, ankle, mode, planted, lift = sample_leg(t)
        pose = rig.pose_leg(hip, knee, ankle)
        contact_mode = mode if planted else "toe"
        target_y = ground_pose if planted else ground_pose - lift
        # Vertical seat only. Horizontal lock is applied on the canvas so a
        # mode change cannot drop the previous shift and jump the shoe.
        _dx, dy, _cx = rig.contact_shift(pose, target_y, contact_mode, 0)
        pose = rig.translate(pose, 0, dy)
        frame, _, _ = place_on_canvas(pose, ground=True)
        # Seat vertically before measuring contact. The guide is drawn after the lock.
        sole = shoe_bottom(frame)
        if sole is not None:
            target = 649 if planted else min(sole, 648)
            frame = shift_frame_y(frame, target - sole)
        found = contact_point(frame)
        if planted and found is not None and rest_targets is not None:
            kind, contact, _sole = found
            # Hold each contact on the rest-pose ground mark so rolls do not slide.
            target = rest_targets[kind]
            frame = shift_frame(frame, target - contact)
            held_dx = target - contact
        else:
            frame = shift_frame(frame, held_dx)
        frame = draw_ground(frame)
        frame.save(leg_dir / f"leg_{i:04d}.png")
    return arm_n, leg_n


def inspect_frames():
    report = {"arm": [], "leg": []}
    arm_dir = AE / "corrected" / "arm"
    leg_dir = AE / "corrected" / "leg"
    for path in sorted(arm_dir.glob("arm_*.png")):
        im = np.array(Image.open(path).convert("RGB"))
        lum = im.mean(2)
        limb = lum < 40
        # charcoal is ~46, limb ink is ~10, cream is high. Count components of non-charcoal.
        content = np.abs(im[:, :, 0].astype(int) - 48) > 10
        n, _lab, stats, _ = __import__("cv2").connectedComponentsWithStats(content.astype(np.uint8), 8)
        big = [int(stats[i, 4]) for i in range(1, n) if stats[i, 4] > 80]
        report["arm"].append({"frame": path.name, "parts": len(big), "cream": int((lum > 150).sum())})
    for path in sorted(leg_dir.glob("leg_*.png")):
        im = np.array(Image.open(path).convert("RGB"))
        lum = im.mean(2)
        content = np.abs(im[:, :, 0].astype(int) - 48) > 10
        # ignore the ground guide band
        content[650:654, :] = False
        n, _lab, stats, _ = __import__("cv2").connectedComponentsWithStats(content.astype(np.uint8), 8)
        big = [int(stats[i, 4]) for i in range(1, n) if stats[i, 4] > 80]
        shoe = np.abs(im[:, :, 0].astype(int) - 48) > 12
        shoe[650:, :] = False
        shoe[:480, :] = False
        sole_rows = np.where(shoe.any(1))[0]
        sole_y = int(sole_rows.max()) if len(sole_rows) else -1
        ground_gap = 650 - sole_y if sole_y >= 0 else None
        below = im[650:, :, :]
        guide = (
            (below[:, :, 0] == 232)
            & (below[:, :, 1] == 221)
            & (below[:, :, 2] == 197)
        )
        charcoal = (
            (np.abs(below[:, :, 0].astype(int) - 48) <= 10)
            & (np.abs(below[:, :, 1].astype(int) - 46) <= 10)
        )
        penetrated = int((~(guide | charcoal)).sum())
        contact_x = None
        if sole_y >= 0:
            band = shoe[max(0, sole_y - 2) : sole_y + 1]
            bx = np.where(band.any(0))[0]
            if len(bx):
                contact_x = int(np.median(bx))
        report["leg"].append(
            {
                "frame": path.name,
                "parts": len(big),
                "sole_y": sole_y,
                "ground_gap": ground_gap,
                "contact_x": contact_x,
                "cream_sole": int(((lum > 150) & (np.arange(im.shape[0])[:, None] < 650) & (np.arange(im.shape[0])[:, None] > 480)).sum()),
                "penetrated": penetrated,
            }
        )
    (REVIEW / "I30_frame_inspection.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    arm_bad = [r for r in report["arm"] if r["parts"] != 1 or r["cream"] < 200]
    leg_bad = [r for r in report["leg"] if r["parts"] != 1 or r["cream_sole"] < 200 or r.get("penetrated", 0) > 0]
    gaps = [r["ground_gap"] for r in report["leg"] if r["ground_gap"] is not None]
    planted_gaps = []
    contact_xs = []
    for i, row in enumerate(report["leg"]):
        t = i / FPS
        _h, _k, _a, _mode, planted, _lift = sample_leg(t)
        if planted and row["ground_gap"] is not None:
            planted_gaps.append(row["ground_gap"])
            if row.get("contact_x") is not None:
                contact_xs.append(row["contact_x"])
    return {
        "arm_frames": len(report["arm"]),
        "leg_frames": len(report["leg"]),
        "arm_flagged": len(arm_bad),
        "leg_flagged": len(leg_bad),
        "leg_gap_min": min(gaps) if gaps else None,
        "leg_gap_max": max(gaps) if gaps else None,
        "planted_gap_min": min(planted_gaps) if planted_gaps else None,
        "planted_gap_max": max(planted_gaps) if planted_gaps else None,
        "planted_contact_x_min": min(contact_xs) if contact_xs else None,
        "planted_contact_x_max": max(contact_xs) if contact_xs else None,
        "arm_flags": arm_bad[:8],
        "leg_flags": leg_bad[:8],
    }


def contact_sheet():
    arm_dir = AE / "corrected" / "arm"
    leg_dir = AE / "corrected" / "leg"
    arm_ids = [0, 13, 28, 41, 53, 65, 77, 89, 102, 116]
    leg_ids = [0, 17, 34, 49, 61, 73, 85, 97, 109, 121, 128, 137]
    sheet = Image.new("RGB", (2520, 1680), (18, 18, 18))
    draw = ImageDraw.Draw(sheet)
    draw.text((24, 12), "CHECKPOINT I30 — Articulation contact sheet", fill=CREAM, font=font(32))
    draw.text((24, 52), "Arm motion samples, then leg motion samples with the stationary ground guide.", fill=(190, 180, 160), font=font(18))

    def row(ids, folder, prefix, y, label):
        draw.text((24, y), label, fill=CREAM, font=font(18))
        x = 24
        for i in ids:
            im = Image.open(folder / f"{prefix}_{i:04d}.png").convert("RGB")
            im = im.resize((188, 106), Image.Resampling.LANCZOS)
            sheet.paste(im, (x, y + 24))
            draw.text((x, y + 132), f"{i:03d}", fill=(190, 180, 160), font=font(14))
            x += 204

    row(arm_ids, arm_dir, "arm", 88, "ARM")
    row(leg_ids, leg_dir, "leg", 250, "LEG")
    keys = [
        (arm_dir / "arm_0000.png", "ARM NEUTRAL", False),
        (arm_dir / "arm_0053.png", "ELBOW 45", False),
        (arm_dir / "arm_0077.png", "ELBOW 90", False),
        (arm_dir / "arm_0089.png", "WRIST", False),
        (leg_dir / "leg_0000.png", "FLAT", True),
        (leg_dir / "leg_0085.png", "HEEL", True),
        (leg_dir / "leg_0109.png", "HEEL LIFT", True),
        (leg_dir / "leg_0121.png", "TOE CONTACT", True),
        (leg_dir / "leg_0128.png", "TOE-OFF", True),
    ]
    x = 24
    y = 430
    for path, label, is_leg in keys:
        im = Image.open(path).convert("RGB")
        arr = np.array(im)
        content = np.abs(arr[:, :, 0].astype(int) - 48) > 12
        if is_leg:
            content[654:, :] = False
        ys, xs = np.where(content)
        pad = 28
        crop = im.crop(
            (
                max(0, int(xs.min()) - pad),
                max(0, int(ys.min()) - pad),
                min(im.width, int(xs.max()) + pad),
                min(im.height, (670 if is_leg else int(ys.max()) + pad)),
            )
        )
        scale = min(260 / crop.width, 520 / crop.height)
        fitted = crop.resize(
            (max(1, int(crop.width * scale)), max(1, int(crop.height * scale))),
            Image.Resampling.LANCZOS,
        )
        panel = Image.new("RGB", (268, 540), CHARCOAL)
        panel.paste(fitted, ((268 - fitted.width) // 2, 540 - fitted.height - 8))
        sheet.paste(panel, (x, y))
        draw.text((x, y + 548), label, fill=CREAM, font=font(16))
        x += 276
    sheet.save(REVIEW / "CHECKPOINT_I30_articulation_contact_sheet.png")


def main():
    REVIEW.mkdir(parents=True, exist_ok=True)
    AE.mkdir(parents=True, exist_ok=True)
    export_segments()
    i28 = build_i28()
    build_i29()
    arm_n, leg_n = render_motion()
    contact_sheet()
    stats = inspect_frames()
    stats["i28"] = i28
    stats["arm_frames_written"] = arm_n
    stats["leg_frames_written"] = leg_n
    (REVIEW / "I30_inspection_summary.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
