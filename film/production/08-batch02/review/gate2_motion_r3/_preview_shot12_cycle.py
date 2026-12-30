"""Preview a continuous unmirrored Shot 12 walk cycle before After Effects."""
from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
ART = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\assets\shot12_articulated"
BG = ROOT / r"film\production\08-batch02\assets\layered_approved\shot12-bg.png"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\_qa_shot12"
W, H = 1920, 1080
STEP = 0.50
STRIDE = 38
FPS = 24


def load(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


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
    """Contact, down, passing, up for the swinging leg. local is 0..1."""
    if local < 0.18:
        u = smooth(local / 0.18)
        return {
            "lift": lerp(0.0, 2.0, u),
            "reach": lerp(-0.48, -0.28, u),
            "hip": lerp(4.0, 2.0, u),
            "knee": lerp(4.0, 10.0, u),
            "ank": lerp(-1.0, 4.0, u),
        }
    if local < 0.50:
        u = smooth((local - 0.18) / 0.32)
        return {
            "lift": lerp(2.0, 15.0, u),
            "reach": lerp(-0.28, 0.06, u),
            "hip": lerp(2.0, -7.0, u),
            "knee": lerp(10.0, 24.0, u),
            "ank": lerp(4.0, 10.0, u),
        }
    if local < 0.80:
        u = smooth((local - 0.50) / 0.30)
        return {
            "lift": lerp(15.0, 8.0, u),
            "reach": lerp(0.06, 0.36, u),
            "hip": lerp(-7.0, -12.0, u),
            "knee": lerp(24.0, 10.0, u),
            "ank": lerp(10.0, 3.0, u),
        }
    u = smooth((local - 0.80) / 0.20)
    return {
        "lift": lerp(8.0, 0.0, u),
        "reach": lerp(0.36, 0.50, u),
        "hip": lerp(-12.0, -4.0, u),
        "knee": lerp(10.0, 3.0, u),
        "ank": lerp(3.0, 0.0, u),
    }


def plant_curve(local: float) -> dict[str, float]:
    if local < 0.22:
        u = smooth(local / 0.22)
        down = u
    elif local < 0.50:
        u = smooth((local - 0.22) / 0.28)
        down = 1.0 - u
    else:
        down = 0.0
    return {
        "down": down,
        "hip": 2.4 * down,
        "knee": 7.0 * down,
        "ank": -2.0 * down,
    }


_CACHE: dict[str, Image.Image] = {}


def cached(path: Path) -> Image.Image:
    key = str(path)
    if key not in _CACHE:
        _CACHE[key] = load(path)
    return _CACHE[key]


def pose_at(t: float, joints: dict) -> Image.Image:
    bg = cached(BG)
    shadow = cached(ART / "shot12-shadow.png")
    torso = cached(ART / "shot12-torso-body.png")
    pack = cached(ART / "shot12-backpack.png")

    step = t / STEP
    whole = math.floor(step + 1e-6)
    local = step - whole
    plant_right = (whole % 2) == 0
    travel = STRIDE * (whole + local)
    bob = 0.0
    if local < 0.22:
        bob = 6.0 * (local / 0.22)
    elif local < 0.55:
        bob = 6.0 - 10.0 * ((local - 0.22) / 0.33)
    else:
        bob = -4.0 + 4.0 * ((local - 0.55) / 0.45)

    canvas = bg.copy()
    canvas.alpha_composite(translate(shadow, travel - STRIDE * local, -bob))

    plant = plant_curve(local)
    swing = swing_curve(local)
    # After the first contact, the planted thigh cancels body travel so the sole stays.
    plant_dx = -STRIDE * local
    plant_dy = 2.0 * plant["down"]

    sides = {
        "right": {
            "hip": tuple(joints["screen_right"]["hip"]),
            "knee": tuple(joints["screen_right"]["knee"]),
            "ankle": tuple(joints["screen_right"]["ankle"]),
            "sign": 1.0,
        },
        "left": {
            "hip": tuple(joints["screen_left"]["hip"]),
            "knee": tuple(joints["screen_left"]["knee"]),
            "ankle": tuple(joints["screen_left"]["ankle"]),
            "sign": -1.0,
        },
    }

    for side, planted in (("right", plant_right), ("left", not plant_right)):
        j = sides[side]
        sign = j["sign"]
        if planted:
            dx = plant_dx
            dy = plant_dy
            hip_rot = sign * plant["hip"]
            knee_rot = sign * plant["knee"]
            ank_rot = sign * plant["ank"]
        else:
            dx = plant_dx + STRIDE * swing["reach"]
            dy = -swing["lift"]
            hip_rot = sign * swing["hip"]
            knee_rot = sign * swing["knee"]
            ank_rot = sign * swing["ank"]
        thigh, shin, foot = chain(
            cached(ART / f"shot12-a-{side}-thigh.png"),
            cached(ART / f"shot12-a-{side}-shin.png"),
            cached(ART / f"shot12-a-{side}-foot.png"),
            j["hip"],
            j["knee"],
            j["ankle"],
            hip_rot,
            knee_rot,
            ank_rot,
            dx + travel,
            dy + bob,
        )
        canvas.alpha_composite(thigh)
        canvas.alpha_composite(shin)
        cap = rotate_cw(cached(ART / f"shot12-a-{side}-ankle-cap.png"), knee_rot, j["knee"])
        cap = rotate_cw(cap, hip_rot, j["hip"])
        cap = translate(cap, dx + travel, dy + bob)
        canvas.alpha_composite(cap)
        canvas.alpha_composite(foot)

    torso_shift = translate(torso, travel, bob)
    pack_shift = translate(pack, travel, bob + (2.0 if 0.35 < local < 0.70 else 0.0))
    canvas.alpha_composite(torso_shift)
    canvas.alpha_composite(pack_shift)
    return canvas


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    joints = json.loads((ART / "shot12_walk.json").read_text(encoding="utf-8"))["joints"]
    times = [0.000, 0.125, 0.250, 0.375, 0.458, 0.500, 0.625, 0.750, 0.875, 1.000]
    crops = []
    for t in times:
        im = pose_at(t, joints)
        tag = f"{t:.3f}".replace(".", "")
        im.convert("RGB").save(QA / f"cycle_t{tag}.png")
        crop = im.crop((360, 520, 900, 1060)).convert("RGB")
        crop.save(QA / f"cycle_t{tag}_legs.png")
        crops.append(crop.resize((270, 270)))
    sheet = Image.new("RGB", (270 * 5, 270 * 2))
    for i, crop in enumerate(crops):
        sheet.paste(crop, ((i % 5) * 270, (i // 5) * 270))
    sheet.save(QA / "cycle_sheet.jpg", quality=90)
    print("wrote", QA / "cycle_sheet.jpg")


if __name__ == "__main__":
    main()
