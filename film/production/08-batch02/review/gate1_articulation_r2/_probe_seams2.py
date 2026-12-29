"""Narrow remaining-defect probe."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
OUT = ROOT / "film" / "production" / "08-batch02" / "review" / "gate1_articulation_r2"
CORR = OUT / "corrected_layers"
W, H = 1920, 1080


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def stack(layers):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = Image.alpha_composite(canvas, Image.fromarray(layer, "RGBA"))
    return np.array(canvas)


def rotate(a, pivot, angle):
    return np.array(
        Image.fromarray(a, "RGBA").rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False)
    )


def main():
    body = load(CORR / "shot10" / "shot10-body.png")
    arm = load(CORR / "shot10" / "shot10-scan-arm.png")
    bbody = load(OUT / "before_layers" / "shot10" / "shot10-body.png")
    for label, bd in (("before", bbody), ("after", body)):
        for ang in (0, 5, -5):
            ar = arm if ang == 0 else rotate(arm, (568, 448), ang)
            comp = stack([bd, ar])
            zone = np.zeros((H, W), dtype=bool)
            zone[400:470, 490:640] = True
            near = ndimage.binary_dilation(comp[..., 3] > 20, iterations=2)
            # interior gap: transparent but surrounded by character within the collar
            gap = zone & (comp[..., 3] < 40) & near
            # exclude exterior: a gap pixel must have opaque neighbors on both sides roughly
            print(label, ang, "near-gap", int(gap.sum()))
            if gap.any() and label == "after":
                yy, xx = np.where(gap)
                print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))

    # sleeve remnant search wider
    ar = rotate(arm, (568, 448), -5)
    comp = stack([body, ar])
    bcomp = stack([bbody, ar])
    for label, c in (("before", bcomp), ("after", comp)):
        rgb = c[..., :3].astype(np.int16)
        zone = np.zeros((H, W), dtype=bool)
        zone[490:620, 560:700] = True
        cream = zone & (c[..., 3] > 20) & (rgb.min(axis=2) > 120)
        # second outline: cream pixels whose left neighbor 6-18 px is also cream with a dark gap
        print(label, "sleeve cream", int(cream.sum()))

    # difference of after vs a version with body blacked in sleeve
    # count body cream in sleeve box
    rgb = body[..., :3].astype(np.int16)
    box = (slice(490, 620), slice(560, 700))
    body_cream = (body[..., 3] > 20) & (rgb.min(axis=2) > 80)
    print("after body creamish sleeve box", int(body_cream[box].sum()))
    body_lit = (body[..., 3] > 20) & (rgb.max(axis=2) > 36) & (rgb.min(axis=2) <= 120)
    print("after body mid sleeve box", int(body_lit[box].sum()))

    # shot 11 revealed inside join
    body11 = load(CORR / "shot11" / "shot11-body.png")
    head = load(CORR / "shot11" / "shot11-head-support.png")
    rgb = body11[..., :3].astype(np.int16)
    lit = (body11[..., 3] > 16) & (rgb.max(axis=2) > 36)
    join = np.zeros((H, W), dtype=bool)
    join[500:780, 600:980] = True
    for ang in (0, 3, -3):
        hr = head if ang == 0 else rotate(head, (848, 642), ang)
        revealed = join & lit & (hr[..., 3] < 20) & (head[..., 3] > 20)
        still = join & lit & (hr[..., 3] < 20) & (head[..., 3] < 20)
        print("11", ang, "revealed join lit", int(revealed.sum()), "always visible join lit", int(still.sum()))
        if revealed.any():
            yy, xx = np.where(revealed)
            print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
            print("  colors", body11[revealed][:4].tolist())

    # far leg mid edge locations
    far = load(CORR / "shot12" / "shot12-leg-far.png")
    rgb = far[..., :3].astype(np.int16)
    vis = far[..., 3] > 8
    cream = rgb.min(axis=2) > 135
    ink = rgb.max(axis=2) <= 40
    edge = vis & ~cream & ~ink & ndimage.binary_dilation(far[..., 3] <= 8, iterations=3)
    if edge.any():
        yy, xx = np.where(edge)
        print("far mid edge bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()), "n", int(edge.sum()))
        print(" samples", far[edge][:6].tolist())
        print(" min channel", far[edge][:, :3].min(axis=1).tolist())


if __name__ == "__main__":
    main()
