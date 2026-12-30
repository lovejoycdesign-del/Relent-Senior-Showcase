"""Refresh local QA crops after the Shot 12 hole fill."""
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate1_articulation_r2")
QA = OUT / "_qa_remain"
QA.mkdir(exist_ok=True)
BG = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\assets\layered_approved\shot12-bg.png")
W, H = 1920, 1080


def load(p):
    return Image.open(p).convert("RGBA")


def stack(layers):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for layer in layers:
        canvas = Image.alpha_composite(canvas, layer)
    return canvas


def on_color(im, rgb):
    base = Image.new("RGBA", im.size, (*rgb, 255))
    return Image.alpha_composite(base, im).convert("RGB")


def save_crop(im, box, scale, name):
    c = im.crop(box)
    if scale != 1:
        c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
    c.save(QA / name)


def layers(folder):
    root = OUT / folder / "shot12"
    return [
        load(root / "shot12-contact-shadow.png"),
        load(root / "shot12-leg-far.png"),
        load(root / "shot12-leg-crossing.png"),
        load(root / "shot12-torso.png"),
    ]


def main():
    bg = load(BG)
    before = stack(layers("before_layers"))
    after = stack(layers("corrected_layers"))
    save_crop(on_color(before, (255, 0, 255)), (500, 530, 740, 720), 3, "12b_hips_final.png")
    save_crop(on_color(after, (255, 0, 255)), (500, 530, 740, 720), 3, "12a_hips_final.png")
    save_crop(on_color(before, (255, 255, 255)), (380, 900, 820, 1040), 3, "12b_shoes_final.png")
    save_crop(on_color(after, (255, 255, 255)), (380, 900, 820, 1040), 3, "12a_shoes_final.png")
    save_crop(on_color(before, (255, 255, 255)), (430, 520, 560, 680), 3, "12b_lwrist_final.png")
    save_crop(on_color(after, (255, 255, 255)), (430, 520, 560, 680), 3, "12a_lwrist_final.png")
    save_crop(on_color(before, (255, 255, 255)), (700, 500, 820, 660), 3, "12b_rwrist_final.png")
    save_crop(on_color(after, (255, 255, 255)), (700, 500, 820, 660), 3, "12a_rwrist_final.png")
    rest_b = Image.alpha_composite(bg, before)
    rest_a = Image.alpha_composite(bg, after)
    rest_b.convert("RGB").save(QA / "12b_rest_final.jpg", quality=90)
    rest_a.convert("RGB").save(QA / "12a_rest_final.jpg", quality=90)
    save_crop(on_color(after, (255, 0, 255)), (520, 560, 800, 1000), 2, "12a_farleg_final.png")
    save_crop(on_color(before, (255, 0, 255)), (520, 560, 800, 1000), 2, "12b_farleg_final.png")

    # shot 10 remaining hole
    body = load(OUT / "corrected_layers/shot10/shot10-body.png")
    arm = load(OUT / "corrected_layers/shot10/shot10-scan-arm.png")
    comp = stack([body, arm])
    a = np.array(comp)[..., 3]
    from scipy import ndimage
    mask = a > 20
    holes = ndimage.binary_fill_holes(mask) & ~mask
    ys, xs = np.where(holes)
    print("10 remaining holes", len(xs))
    if len(xs):
        print(" bbox", int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
        for y, x in zip(ys, xs):
            print(" ", int(x), int(y))


if __name__ == "__main__":
    main()
