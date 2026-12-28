from PIL import Image, ImageDraw
from pathlib import Path

root = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02")
out = root / "review" / "approved_layer_qa" / "sections"
out.mkdir(parents=True, exist_ok=True)

sections = {
    "08a": ("08", (700, 140, 1280, 520)),
    "08b": ("08", (560, 460, 1200, 1060)),
    "08c": ("08", (1040, 0, 1460, 320)),
    "09a": ("09", (700, 40, 1300, 520)),
    "09b": ("09", (300, 400, 1100, 1080)),
    "09c": ("09", (900, 450, 1560, 980)),
    "10a": ("10", (400, 0, 1100, 520)),
    "10b": ("10", (400, 400, 1300, 1080)),
    "11a": ("11", (600, 0, 1360, 560)),
    "11b": ("11", (380, 400, 1600, 1080)),
    "12a": ("12", (380, 40, 820, 560)),
    "12b": ("12", (360, 520, 860, 1080)),
}

for name, (shot, (x0, y0, x1, y1)) in sections.items():
    im = Image.open(root / "assets" / f"shot{shot}-plate.png").convert("RGB").crop((x0, y0, x1, y1))
    dr = ImageDraw.Draw(im)
    for x in range(0, im.width, 20):
        gx = x0 + x
        col = (255, 70, 70) if gx % 40 == 0 else (70, 160, 220)
        dr.line([(x, 0), (x, im.height)], fill=col)
        if gx % 40 == 0:
            dr.text((x + 1, 1), str(gx), fill=(255, 220, 70))
    for y in range(0, im.height, 20):
        gy = y0 + y
        col = (255, 70, 70) if gy % 40 == 0 else (70, 160, 220)
        dr.line([(0, y), (im.width, y)], fill=col)
        if gy % 40 == 0:
            dr.text((1, y + 1), str(gy), fill=(255, 220, 70))
    im.save(out / f"{name}.png")
    print(name, im.size)
