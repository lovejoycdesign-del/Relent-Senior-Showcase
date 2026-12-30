from pathlib import Path
from PIL import Image

QA = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\08-batch02\review\gate2_motion_r2\_qa_shot07")
box = (690, 860, 860, 1020)
frames = []
for t in ("0.00", "0.22", "0.45", "0.68"):
    im = Image.open(QA / f"r2_full_{t}.png").convert("RGB").crop(box).resize((340, 320), Image.Resampling.NEAREST)
    im.save(QA / f"r2_fixed_{t}.png")
    frames.append(im)
sheet = Image.new("RGB", (340 * 4, 320))
for i, im in enumerate(frames):
    sheet.paste(im, (i * 340, 0))
sheet.save(QA / "r2_fixed_plant.jpg", quality=90)
print("wrote fixed plant sheet")
