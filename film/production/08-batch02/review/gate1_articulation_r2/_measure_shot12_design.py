"""Check Shot 12 design ink survived fringe cleanup."""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
OUT = ROOT / "film" / "production" / "08-batch02" / "review" / "gate1_articulation_r2"
BEFORE = OUT / "before_layers" / "shot12"
CORR = OUT / "corrected_layers" / "shot12"
W, H = 1920, 1080


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def stack(names, folder):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for n in names:
        canvas = Image.alpha_composite(canvas, Image.open(folder / n).convert("RGBA"))
    return np.array(canvas)


names = ["shot12-contact-shadow.png", "shot12-leg-far.png", "shot12-leg-crossing.png", "shot12-torso.png"]
b = stack(names, BEFORE)
a = stack(names, CORR)
bt = load(BEFORE / "shot12-torso.png")
at = load(CORR / "shot12-torso.png")


def red(x):
    rgb = x[..., :3].astype(np.int16)
    return (x[..., 3] > 40) & (rgb[..., 0] > 90) & (rgb[..., 0] > rgb[..., 1] + 25) & (rgb[..., 0] > rgb[..., 2] + 25)


def cream(x):
    return (x[..., 3] > 40) & (x[..., :3].astype(np.int16).min(axis=2) > 150)


print("torso red before/after", int(red(bt).sum()), int(red(at).sum()))
print("stack red before/after", int(red(b).sum()), int(red(a).sum()))
print("torso cream before/after", int(cream(bt).sum()), int(cream(at).sum()))
# hair box
hb = (slice(20, 140), slice(520, 720))
print("hair red before/after", int(red(bt)[hb].sum()), int(red(at)[hb].sum()))
print("hair cream before/after", int(cream(bt)[hb].sum()), int(cream(at)[hb].sum()))
# backpack emblem box rough
bb = (slice(250, 420), slice(520, 700))
print("backpack cream before/after", int(cream(bt)[bb].sum()), int(cream(at)[bb].sum()))
# pixels changed on torso that were red or cream
changed = np.any(bt != at, axis=2)
print("torso pixels changed", int(changed.sum()))
print("changed red", int((changed & red(bt)).sum()), "changed cream", int((changed & cream(bt)).sum()))
# alpha lost
lost = (bt[..., 3] > 40) & (at[..., 3] < 16)
print("torso alpha lost", int(lost.sum()))
if lost.any():
    yy, xx = np.where(lost)
    print(" lost bbox", int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max()))
    print(" lost hair", int(lost[hb].sum()), "lost backpack", int(lost[bb].sum()))
    cols = bt[lost][:, :3].mean(axis=0)
    print(" lost mean color", cols.tolist())
