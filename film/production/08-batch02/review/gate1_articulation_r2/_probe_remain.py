"""Measure remaining magenta gaps on current AFTER layers."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
QA = OUT / "_qa_official"
W, H = 1920, 1080


def load(p):
    return np.array(Image.open(p).convert("RGBA"))


def over(dst, src):
    a = src[..., 3:4].astype(np.float32) / 255.0
    out = dst.astype(np.float32).copy()
    out[..., :3] = src[..., :3] * a + out[..., :3] * (1 - a)
    out[..., 3:4] = src[..., 3:4] + out[..., 3:4] * (1 - a)
    return np.clip(out, 0, 255).astype(np.uint8)


def stack(layers):
    c = np.zeros((H, W, 4), np.uint8)
    for layer in layers:
        c = over(c, layer)
    return c


def rot(arr, angle, center):
    return np.array(
        Image.fromarray(arr, "RGBA").rotate(
            angle, resample=Image.BICUBIC, center=center, expand=False
        )
    )


def magenta_view(comp):
    base = np.zeros((H, W, 4), np.uint8)
    base[..., 0] = 255
    base[..., 2] = 255
    base[..., 3] = 255
    return over(base, comp)[..., :3]


def magenta_mask(rgb):
    # pixels that still read as the QA magenta after compositing
    return (rgb[..., 0] > 180) & (rgb[..., 2] > 180) & (rgb[..., 1] < 80)


def interior_magenta(comp, box):
    """Magenta pixels whose neighborhood is mostly character, not exterior bg."""
    rgb = magenta_view(comp)
    mag = magenta_mask(rgb)
    opaque = comp[..., 3] > 40
    near = ndimage.binary_dilation(opaque, iterations=3)
    # exterior: transparent and connected to image border
    trans = ~opaque
    labeled, _ = ndimage.label(trans)
    border = np.zeros_like(trans)
    border[0, :] = border[-1, :] = border[:, 0] = border[:, -1] = True
    exterior_ids = set(np.unique(labeled[border & trans])) - {0}
    exterior = np.isin(labeled, list(exterior_ids))
    y0, y1, x0, x1 = box
    region = np.zeros_like(mag)
    region[y0:y1, x0:x1] = True
    gap = mag & region & ~exterior & near
    return gap, rgb


def report(label, comp, box):
    gap, rgb = interior_magenta(comp, box)
    ys, xs = np.where(gap)
    print(f"{label}: interior magenta gap px {int(gap.sum())}")
    if gap.any():
        print(f"  bbox y {ys.min()}-{ys.max()} x {xs.min()}-{xs.max()}")
        # alpha stats at those pixels
        a = comp[..., 3][gap]
        print(
            f"  alpha min {int(a.min())} median {int(np.median(a))} max {int(a.max())}"
        )
    y0, y1, x0, x1 = box
    crop = rgb[y0:y1, x0:x1]
    marked = crop.copy()
    g = gap[y0:y1, x0:x1]
    marked[g] = (0, 255, 0)
    Image.fromarray(crop).resize((crop.shape[1] * 4, crop.shape[0] * 4), Image.NEAREST).save(
        QA / f"probe_{label}.png"
    )
    Image.fromarray(marked).resize((crop.shape[1] * 4, crop.shape[0] * 4), Image.NEAREST).save(
        QA / f"probe_{label}_mark.png"
    )


# Shot 10
body10 = load(OUT / "corrected_layers" / "shot10" / "shot10-body.png")
arm10 = load(OUT / "corrected_layers" / "shot10" / "shot10-scan-arm.png")
cart10 = load(OUT / "corrected_layers" / "shot10" / "shot10-carton.png")
body10b = load(OUT / "before_layers" / "shot10" / "shot10-body.png")
arm10b = load(OUT / "before_layers" / "shot10" / "shot10-scan-arm.png")
cart10b = load(OUT / "before_layers" / "shot10" / "shot10-carton.png")
box10 = (390, 480, 450, 580)
for name, layers, ang in (
    ("10_before_rest", [cart10b, body10b, arm10b], 0),
    ("10_after_rest", [cart10, body10, arm10], 0),
    ("10_before_p5", [cart10b, body10b, rot(arm10b, 5, (568, 448))], 5),
    ("10_after_p5", [cart10, body10, rot(arm10, 5, (568, 448))], 5),
    ("10_before_m5", [cart10b, body10b, rot(arm10b, -5, (568, 448))], -5),
    ("10_after_m5", [cart10, body10, rot(arm10, -5, (568, 448))], -5),
):
    report(name, stack(layers), box10)

# Shot 11
body11 = load(OUT / "corrected_layers" / "shot11" / "shot11-body.png")
head11 = load(OUT / "corrected_layers" / "shot11" / "shot11-head-support.png")
body11b = load(OUT / "before_layers" / "shot11" / "shot11-body.png")
head11b = load(OUT / "before_layers" / "shot11" / "shot11-head-support.png")
# neck join / hair root
box11 = (560, 760, 620, 900)
for name, layers in (
    ("11_before_rest", [body11b, head11b]),
    ("11_after_rest", [body11, head11]),
    ("11_before_p3", [body11b, rot(head11b, 3, (848, 642))]),
    ("11_after_p3", [body11, rot(head11, 3, (848, 642))]),
    ("11_before_m3", [body11b, rot(head11b, -3, (848, 642))]),
    ("11_after_m3", [body11, rot(head11, -3, (848, 642))]),
):
    report(name, stack(layers), box11)
