"""
Build soft-masked continuous limb segments for AE joint rotation.
Same artwork as arm_clean/leg_clean — feathered alpha splits so overlaps stay continuous.
NOT hard rectangular cutouts / black pads.
"""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\06-shot-06")
CLEAN = ROOT / "layers" / "character_I22_I24" / "clean"
OUT = CLEAN / "segments"
OUT.mkdir(parents=True, exist_ok=True)


def soft_split_vertical(rgba: np.ndarray, joint_y: float, feather: int, keep_above: bool) -> np.ndarray:
    """Feathered horizontal split. keep_above=True keeps upper portion."""
    h, w = rgba.shape[:2]
    out = rgba.copy().astype(np.float32)
    y0 = max(0, int(joint_y - feather))
    y1 = min(h, int(joint_y + feather))
    for y in range(h):
        if keep_above:
            if y < y0:
                m = 1.0
            elif y > y1:
                m = 0.0
            else:
                m = 1.0 - (y - y0) / max(1, (y1 - y0))
        else:
            if y > y1:
                m = 1.0
            elif y < y0:
                m = 0.0
            else:
                m = (y - y0) / max(1, (y1 - y0))
        out[y, :, 3] *= m
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    arm = np.array(Image.open(CLEAN / "arm_clean.png").convert("RGBA"))
    leg = np.array(Image.open(CLEAN / "leg_clean.png").convert("RGBA"))
    ah = arm.shape[0]
    lh = leg.shape[0]

    # Arm joints (fraction of height)
    elbow = ah * 0.40
    wrist = ah * 0.70
    arm_upper = soft_split_vertical(arm, elbow, 28, True)
    arm_fore = soft_split_vertical(arm, elbow, 28, False)
    # Further soft-split hand from forearm for wrist
    arm_fore_only = soft_split_vertical(arm_fore, wrist, 22, True)
    arm_hand = soft_split_vertical(arm_fore, wrist, 22, False)

    Image.fromarray(arm_upper).save(OUT / "arm_upper.png")
    Image.fromarray(arm_fore_only).save(OUT / "arm_forearm.png")
    Image.fromarray(arm_hand).save(OUT / "arm_hand.png")
    Image.fromarray(arm).save(OUT / "arm_full.png")

    knee = lh * 0.42
    ankle = lh * 0.78
    thigh = soft_split_vertical(leg, knee, 32, True)
    shin = soft_split_vertical(leg, knee, 32, False)
    shin_only = soft_split_vertical(shin, ankle, 24, True)
    foot = soft_split_vertical(shin, ankle, 24, False)

    Image.fromarray(thigh).save(OUT / "leg_thigh.png")
    Image.fromarray(shin_only).save(OUT / "leg_shin.png")
    Image.fromarray(foot).save(OUT / "leg_foot.png")
    Image.fromarray(leg).save(OUT / "leg_full.png")

    print("segments written to", OUT)
    for p in sorted(OUT.glob("*.png")):
        a = np.array(Image.open(p))
        print(p.name, p.stat().st_size, "opq", int((a[:, :, 3] > 8).sum()))


if __name__ == "__main__":
    main()
