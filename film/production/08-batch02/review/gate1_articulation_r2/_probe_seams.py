"""Pixel probe for remaining seams after pass 3."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
OUT = ROOT / "film" / "production" / "08-batch02" / "review" / "gate1_articulation_r2"
CORR = OUT / "corrected_layers"
BEFORE = OUT / "before_layers"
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
    for ang in (0, 5, -5):
        ar = arm if ang == 0 else rotate(arm, (568, 448), ang)
        comp = stack([body, ar])
        zone = np.zeros((H, W), dtype=bool)
        zone[400:470, 490:640] = True
        soft = zone & (comp[..., 3] < 250)
        print("10", ang, "soft", int(soft.sum()))
        if soft.any():
            yy, xx = np.where(soft)
            print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
            # classify
            cream = comp[..., :3].astype(np.int16).min(axis=2) > 140
            print("  soft cream", int((soft & cream).sum()), "soft dark", int((soft & ~cream).sum()))
            # sample darkest soft
            idx = np.argsort(comp[..., 3][soft])[:8]
            ys, xs = yy[idx], xx[idx]
            for y, x in zip(ys, xs):
                print("   ", int(x), int(y), "comp", comp[y, x].tolist(), "body", body[y, x].tolist(), "arm", ar[y, x].tolist())

    # minus5 sleeve: nonblack pixels just right of the cream sleeve that are not arm cream
    ar = rotate(arm, (568, 448), -5)
    comp = stack([body, ar])
    rgb = comp[..., :3].astype(np.int16)
    zone = np.zeros((H, W), dtype=bool)
    zone[490:580, 620:700] = True
    lit = zone & (comp[..., 3] > 20) & (rgb.max(axis=2) > 40)
    cream = lit & (rgb.min(axis=2) > 140)
    other = lit & ~cream
    print("10 minus5 sleeve lit", int(lit.sum()), "cream", int(cream.sum()), "other", int(other.sum()))
    if other.any():
        yy, xx = np.where(other)
        print("  other bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        print("  sample", comp[yy[0], xx[0]].tolist(), "body", body[yy[0], xx[0]].tolist())

    # shot 11
    body11 = load(CORR / "shot11" / "shot11-body.png")
    head = load(CORR / "shot11" / "shot11-head-support.png")
    rgb = body11[..., :3].astype(np.int16)
    lit = (body11[..., 3] > 16) & (rgb.max(axis=2) > 36)
    near = lit & ndimage.binary_dilation(head[..., 3] > 16, iterations=6)
    visible = lit & (head[..., 3] < 16)
    hidden = near & ~visible
    print("11 body lit near head within 6", int(near.sum()), "visible at rest", int((near & visible).sum()), "hidden", int(hidden.sum()))
    if hidden.any():
        yy, xx = np.where(hidden)
        print("  hidden bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
        print("  hidden sample", body11[yy[len(yy)//2], xx[len(xx)//2]].tolist())
        print("  hidden creamish", int((hidden & (rgb.min(axis=2) > 80)).sum()), "mid", int((hidden & (rgb.min(axis=2) <= 80)).sum()))

    for ang in (3, -3):
        hr = rotate(head, (848, 642), ang)
        comp = stack([body11, hr])
        # body lit pixels that become uncovered
        revealed = lit & (hr[..., 3] < 16) & (head[..., 3] > 16)
        print("11", ang, "revealed body lit", int(revealed.sum()))
        if revealed.any():
            yy, xx = np.where(revealed)
            print("  bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
            print("  sample", body11[yy[0], xx[0]].tolist())

    # shot 12 remaining contam-like edge
    bg = load(ROOT / "film" / "production" / "08-batch02" / "assets" / "layered_approved" / "shot12-bg.png")
    for name in ("shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"):
        a = load(CORR / "shot12" / name)
        rgb = a[..., :3].astype(np.int16)
        vis = a[..., 3] > 8
        cream = rgb.min(axis=2) > 135
        red = (rgb[..., 0] > 80) & (rgb[..., 0] > rgb[..., 1] + 20) & (rgb[..., 0] > rgb[..., 2] + 20)
        ink = rgb.max(axis=2) <= 40
        edge = vis & ~cream & ~red & ~ink & ndimage.binary_dilation(a[..., 3] <= 8, iterations=3)
        print("12", name, "non-ink edge mid", int(edge.sum()))
        if edge.any():
            cols = a[edge][:, :3]
            print("  mean", cols.mean(0).tolist(), "max", cols.max(0).tolist())

    # hair crop save
    names = ["shot12-contact-shadow.png", "shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"]
    comp = stack([load(CORR / "shot12" / n) for n in names])
    bgc = Image.alpha_composite(Image.open(ROOT / "film/production/08-batch02/assets/layered_approved/shot12-bg.png").convert("RGBA"), Image.fromarray(comp, "RGBA"))
    bgc.crop((500, 20, 760, 220)).resize((520, 400), Image.NEAREST).save(OUT / "_qa_remain" / "12a_hair.png")
    before = stack([load(BEFORE / "shot12" / n) for n in names])
    bgb = Image.alpha_composite(Image.open(ROOT / "film/production/08-batch02/assets/layered_approved/shot12-bg.png").convert("RGBA"), Image.fromarray(before, "RGBA"))
    bgb.crop((500, 20, 760, 220)).resize((520, 400), Image.NEAREST).save(OUT / "_qa_remain" / "12b_hair.png")

    # hips after
    hip = Image.new("RGBA", (W, H), (255, 0, 255, 255))
    hip = Image.alpha_composite(hip, Image.fromarray(comp, "RGBA")).convert("RGB")
    hip.crop((500, 540, 760, 720)).resize((520, 360), Image.NEAREST).save(OUT / "_qa_remain" / "12a_hips_now.png")


if __name__ == "__main__":
    main()
