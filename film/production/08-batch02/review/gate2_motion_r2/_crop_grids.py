from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
SRC = ROOT / r"film\production\08-batch02\review\gate1_articulation_r2\corrected_layers\shot12"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_measure"
OUT.mkdir(parents=True, exist_ok=True)


def crop_annot(name: str, box: tuple[int, int, int, int]) -> None:
    im = Image.open(SRC / name).convert("RGBA")
    bg = Image.new("RGBA", im.size, (40, 40, 40, 255))
    bg.alpha_composite(im)
    crop = bg.crop(box)
    crop = crop.resize((crop.width * 2, crop.height * 2), Image.NEAREST)
    draw = ImageDraw.Draw(crop)
    x0, y0, x1, y1 = box
    for y in range(y0, y1, 20):
        yy = (y - y0) * 2
        draw.line([(0, yy), (crop.width, yy)], fill=(80, 80, 80, 255))
        draw.text((2, yy), str(y), fill=(232, 221, 197, 255))
    for x in range(x0, x1, 40):
        xx = (x - x0) * 2
        draw.line([(xx, 0), (xx, crop.height)], fill=(80, 80, 80, 255))
        draw.text((xx + 1, 2), str(x), fill=(142, 41, 41, 255))
    dest = OUT / (Path(name).stem + "_grid.png")
    crop.save(dest)
    print(dest)


def main() -> None:
    crop_annot("shot12-leg-far.png", (500, 560, 820, 1020))
    crop_annot("shot12-leg-crossing.png", (380, 560, 720, 1040))
    crop_annot("shot12-torso.png", (420, 520, 780, 640))
    bg = Image.open(ROOT / r"film\production\08-batch02\assets\layered_approved\shot12-bg.png").convert("RGBA")
    for name in (
        "shot12-contact-shadow.png",
        "shot12-leg-far.png",
        "shot12-leg-crossing.png",
        "shot12-torso.png",
    ):
        bg.alpha_composite(Image.open(SRC / name).convert("RGBA"))
    bg.crop((380, 540, 820, 1040)).resize((880, 1000), Image.NEAREST).save(OUT / "shot12_rest_legs.png")
    print("rest saved")


if __name__ == "__main__":
    main()
