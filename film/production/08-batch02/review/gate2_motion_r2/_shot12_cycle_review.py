"""Dense Shot 12 cycle sheet and planted-foot screen positions."""
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
MP4 = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_ae_png\shot12\shot12.mp4"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot12"
FFMPEG = r"C:\Users\LJ Chirombo\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
OUT.mkdir(parents=True, exist_ok=True)

times = [round(i * 0.125, 3) for i in range(0, 17)]
crops = []
rows = []
for t in times:
    dest = OUT / f"dense_{t:05.3f}.png"
    subprocess.check_call(
        [FFMPEG, "-y", "-ss", f"{t:.3f}", "-i", str(MP4), "-frames:v", "1", str(dest)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    im = Image.open(dest).convert("RGB")
    crop = im.crop((380, 560, 860, 1040))
    crops.append(crop)
    arr = np.array(im)
    # shoe band: dark pixels sitting on the lit floor, excluding the bright floor itself
    band = arr[900:1025, 380:900]
    dark = (band[:, :, 0] < 40) & (band[:, :, 1] < 40) & (band[:, :, 2] < 40)
    ys, xs = np.where(dark)
    if len(xs):
        rows.append(f"t={t:.3f} dark_x={xs.min()+380}-{xs.max()+380} y={ys.min()+900}-{ys.max()+900}")
    else:
        rows.append(f"t={t:.3f} no dark")

w, h = crops[0].size
sheet = Image.new("RGB", (w * 4, h * 5), (0, 0, 0))
for i, crop in enumerate(crops):
    sheet.paste(crop, ((i % 4) * w, (i // 4) * h))
sheet.save(OUT / "shot12_dense_cycle.jpg", quality=88)
(OUT / "plant_dark.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
print("\n".join(rows))
print("sheet", OUT / "shot12_dense_cycle.jpg")
