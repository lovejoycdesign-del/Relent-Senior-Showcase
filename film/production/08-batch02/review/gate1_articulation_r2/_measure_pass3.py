"""Measure remaining seams and Shot 12 damage before pass 3."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / "film" / "production" / "08-batch02"
OUT = BATCH / "review" / "gate1_articulation_r2"
BEFORE = OUT / "before_layers"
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
    return np.array(Image.fromarray(a, "RGBA").rotate(angle, resample=Image.BICUBIC, center=pivot, expand=False))


def magenta_show(comp, box):
    y0, y1, x0, x1 = box
    crop = comp[y0:y1, x0:x1]
    # transparent or partial over magenta
    hole = crop[..., 3] < 200
    return int(hole.sum())


def main():
    # shot 12 red colors
    t = load(BEFORE / "shot12" / "shot12-torso.png")
    rgb = t[..., :3].astype(np.int16)
    red = (t[..., 3] > 40) & (rgb[..., 0] > 80) & (rgb[..., 0] > rgb[..., 1] + 20) & (rgb[..., 0] > rgb[..., 2] + 20)
    cols = t[red]
    print("12 before red n", int(red.sum()), "mean", cols[:, :3].mean(0).tolist(), "min", cols[:, :3].min(0).tolist(), "max", cols[:, :3].max(0).tolist())
    # alpha of red
    print(" red alpha min/max", int(cols[:, 3].min()), int(cols[:, 3].max()))

    # hips gaps before vs after
    names = ["shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"]
    for label, folder in (("before", BEFORE), ("after", CORR)):
        comp = stack([load(folder / "shot12" / n) for n in names])
        # waist box from hips crop roughly
        box = comp[560:700, 500:740]
        hole = box[..., 3] < 40
        print("12", label, "transparent in hip box", int(hole.sum()))

    # shot 10 magenta flecks on plus5: composite alpha low inside shoulder
    body = load(CORR / "shot10" / "shot10-body.png")
    arm = load(CORR / "shot10" / "shot10-scan-arm.png")
    bbody = load(BEFORE / "shot10" / "shot10-body.png")
    for label, bd in (("before", bbody), ("after", body)):
        for ang in (0, 5, -5):
            ar = arm if ang == 0 else rotate(arm, (568, 448), ang)
            comp = stack([bd, ar])
            zone = comp[400:470, 490:640]
            # partial or clear
            soft = (zone[..., 3] < 240)
            print("10", label, ang, "soft/clear collar box", int(soft.sum()), "alpha0", int((zone[..., 3] < 16).sum()))

    # remaining body pixels on 10 sleeve that are not near-black
    rgb = body[..., :3].astype(np.int16)
    notblack = (body[..., 3] > 16) & (rgb.max(axis=2) > 36)
    sleeve = notblack.copy()
    sleeve[:490] = False
    sleeve[580:] = False
    sleeve[:, :590] = False
    sleeve[:, 680:] = False
    print("10 after notblack sleeve box", int(sleeve.sum()))
    if sleeve.any():
        yy, xx = np.where(sleeve)
        print(" bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        # colors of non-cream
        cream = rgb.min(axis=2) > 140
        other = sleeve & ~cream
        print("  noncream", int(other.sum()))
        if other.any():
            print("  sample", body[other][:5].tolist())

    # shot 11 body not-black in collar/cuff after, near head
    body11 = load(CORR / "shot11" / "shot11-body.png")
    head = load(CORR / "shot11" / "shot11-head-support.png")
    rgb = body11[..., :3].astype(np.int16)
    lit = (body11[..., 3] > 16) & (rgb.max(axis=2) > 40)
    near = lit & ndimage.binary_dilation(head[..., 3] > 16, iterations=4)
    # exclude red
    red = (rgb[..., 0] > 90) & (rgb[..., 0] > rgb[..., 1] + 30)
    near &= ~red
    print("11 body lit near head", int(near.sum()))
    if near.any():
        yy, xx = np.where(near)
        print(" bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        print(" creamish", int((near & (rgb.min(axis=2) > 80)).sum()), "mid", int((near & (rgb.min(axis=2) <= 80)).sum()))

    # visible jacket fold: body lit pixels NOT covered by head at rest
    rest_cover = head[..., 3] > 16
    fold = lit & ~rest_cover & ~red
    fold[:580] = False
    fold[760:] = False
    fold[:, :640] = False
    fold[:, 960:] = False
    print("11 visible body lit in collar band", int(fold.sum()))
    if fold.any():
        yy, xx = np.where(fold)
        print(" fold bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))


if __name__ == "__main__":
    main()
