"""Preview the distant Shot 07 walk using the Shot 12 unmirrored mechanics."""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\assets\shot07_articulated"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot07-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\_qa_shot07"
W, H = 1920, 1080
STEP = 0.45
STRIDE = 14
START_X = -48

_CACHE: dict[str, Image.Image] = {}


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def cached(path: Path) -> Image.Image:
    key = str(path)
    if key not in _CACHE:
        _CACHE[key] = load(path)
    return _CACHE[key]


def rotate_cw(im: Image.Image, deg: float, center: tuple[float, float]) -> Image.Image:
    if abs(deg) < 0.01:
        return im
    return im.rotate(-deg, resample=Image.Resampling.BICUBIC, center=center)


def translate(im: Image.Image, dx: float, dy: float) -> Image.Image:
    if abs(dx) < 0.01 and abs(dy) < 0.01:
        return im
    return im.transform(
        (W, H),
        Image.Transform.AFFINE,
        (1, 0, -dx, 0, 1, -dy),
        resample=Image.Resampling.BICUBIC,
    )


def chain(thigh, shin, foot, hip, knee, ankle, hip_rot, knee_rot, ankle_rot, dx, dy):
    foot_w = rotate_cw(foot, ankle_rot, ankle)
    foot_w = rotate_cw(foot_w, knee_rot, knee)
    foot_w = rotate_cw(foot_w, hip_rot, hip)
    foot_w = translate(foot_w, dx, dy)
    shin_w = rotate_cw(shin, knee_rot, knee)
    shin_w = rotate_cw(shin_w, hip_rot, hip)
    shin_w = translate(shin_w, dx, dy)
    thigh_w = rotate_cw(thigh, hip_rot, hip)
    thigh_w = translate(thigh_w, dx, dy)
    return thigh_w, shin_w, foot_w


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def swing_curve(local: float) -> dict[str, float]:
    if local < 0.18:
        u = smooth(local / 0.18)
        return {"lift": lerp(0.0, 0.6, u), "reach": lerp(-0.48, -0.28, u), "hip": lerp(3.0, 1.5, u), "knee": lerp(3.0, 7.0, u), "ank": lerp(-1.0, 3.0, u)}
    if local < 0.50:
        u = smooth((local - 0.18) / 0.32)
        return {"lift": lerp(0.6, 5.0, u), "reach": lerp(-0.28, 0.06, u), "hip": lerp(1.5, -5.0, u), "knee": lerp(7.0, 16.0, u), "ank": lerp(3.0, 7.0, u)}
    if local < 0.80:
        u = smooth((local - 0.50) / 0.30)
        return {"lift": lerp(5.0, 2.5, u), "reach": lerp(0.06, 0.36, u), "hip": lerp(-5.0, -8.0, u), "knee": lerp(16.0, 7.0, u), "ank": lerp(7.0, 2.0, u)}
    u = smooth((local - 0.80) / 0.20)
    return {"lift": lerp(2.5, 0.0, u), "reach": lerp(0.36, 0.50, u), "hip": lerp(-8.0, -3.0, u), "knee": lerp(7.0, 2.0, u), "ank": lerp(2.0, 0.0, u)}


def plant_curve(local: float) -> dict[str, float]:
    if local < 0.22:
        down = smooth(local / 0.22)
    elif local < 0.50:
        down = 1.0 - smooth((local - 0.22) / 0.28)
    else:
        down = 0.0
    return {"down": down, "hip": 1.6 * down, "knee": 4.5 * down, "ank": -1.2 * down}


def pose_at(t: float, joints: dict) -> Image.Image:
    bg = cached(BG)
    shadow = cached(ART / "shot07-shadow.png")
    torso = cached(ART / "shot07-torso.png")
    step = t / STEP
    whole = math.floor(step + 1e-6)
    local = step - whole
    plant_right = (whole % 2) == 0
    travel = START_X + STRIDE * (whole + local)
    if local < 0.22:
        bob = 2.0 * (local / 0.22)
    elif local < 0.55:
        bob = 2.0 - 3.5 * ((local - 0.22) / 0.33)
    else:
        bob = -1.5 + 1.5 * ((local - 0.55) / 0.45)

    canvas = bg.copy()
    canvas.alpha_composite(translate(shadow, travel - STRIDE * local, -bob))
    plant = plant_curve(local)
    swing = swing_curve(local)
    plant_dx = -STRIDE * local
    plant_dy = 1.0 * plant["down"]
    sides = {
        "right": {"hip": tuple(joints["screen_right"]["hip"]), "knee": tuple(joints["screen_right"]["knee"]), "ankle": tuple(joints["screen_right"]["ankle"]), "sign": 1.0},
        "left": {"hip": tuple(joints["screen_left"]["hip"]), "knee": tuple(joints["screen_left"]["knee"]), "ankle": tuple(joints["screen_left"]["ankle"]), "sign": -1.0},
    }
    for side, planted in (("right", plant_right), ("left", not plant_right)):
        j = sides[side]
        sign = j["sign"]
        if planted:
            dx, dy = plant_dx, plant_dy
            hip_rot, knee_rot, ank_rot = sign * plant["hip"], sign * plant["knee"], sign * plant["ank"]
        else:
            dx = plant_dx + STRIDE * swing["reach"]
            dy = -swing["lift"]
            hip_rot, knee_rot, ank_rot = sign * swing["hip"], sign * swing["knee"], sign * swing["ank"]
        thigh, shin, foot = chain(
            cached(ART / f"shot07-a-{side}-thigh.png"),
            cached(ART / f"shot07-a-{side}-shin.png"),
            cached(ART / f"shot07-a-{side}-foot.png"),
            j["hip"], j["knee"], j["ankle"], hip_rot, knee_rot, ank_rot, dx + travel, dy + bob,
        )
        canvas.alpha_composite(thigh)
        canvas.alpha_composite(shin)
        cap = rotate_cw(cached(ART / f"shot07-a-{side}-ankle-cap.png"), knee_rot, j["knee"])
        cap = rotate_cw(cap, hip_rot, j["hip"])
        cap = translate(cap, dx + travel, dy + bob)
        canvas.alpha_composite(cap)
        canvas.alpha_composite(foot)
    canvas.alpha_composite(translate(torso, travel, bob))
    return canvas


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    joints = json.loads((ART / "shot07_walk.json").read_text(encoding="utf-8"))["joints"]
    times = [0.000, 0.225, 0.450, 0.458, 0.500, 0.675, 0.900, 1.125]
    crops = []
    for t in times:
        im = pose_at(t, joints)
        tag = f"{t:.3f}".replace(".", "")
        im.convert("RGB").save(QA / f"cycle_t{tag}.png")
        crop = im.crop((680, 860, 860, 1020)).convert("RGB")
        crop.save(QA / f"cycle_t{tag}_fig.png")
        crops.append(crop.resize((180, 160)))
    sheet = Image.new("RGB", (180 * 4, 160 * 2))
    for i, crop in enumerate(crops):
        sheet.paste(crop, ((i % 4) * 180, (i // 4) * 160))
    sheet.save(QA / "cycle_sheet.jpg", quality=90)
    print("wrote", QA / "cycle_sheet.jpg")


if __name__ == "__main__":
    main()
