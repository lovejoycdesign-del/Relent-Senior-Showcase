"""Extract Shot 12 review frames and leg crops from the latest render."""
from pathlib import Path
import subprocess

from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
MP4 = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_ae_png\shot12\shot12.mp4"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot12"
FFMPEG = r"C:\Users\LJ Chirombo\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
QA.mkdir(parents=True, exist_ok=True)

times = [0.0, 0.12, 0.25, 0.37, 0.50, 0.62, 0.75, 0.87, 1.00, 1.25, 1.50, 2.00]
crops = []
for t in times:
    full = QA / f"r2_full_{t:04.2f}.png"
    subprocess.check_call(
        [FFMPEG, "-y", "-ss", f"{t:.2f}", "-i", str(MP4), "-frames:v", "1", str(full)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    im = Image.open(full).convert("RGB")
    crop = im.crop((360, 540, 860, 1040))
    crop.save(QA / f"r2_legs_{t:04.2f}.png")
    if t <= 1.0:
        crops.append(crop)

sheet = Image.new("RGB", (crops[0].width * 3, crops[0].height * 3))
for i, crop in enumerate(crops[:9]):
    sheet.paste(crop, ((i % 3) * crop.width, (i // 3) * crop.height))
sheet.save(QA / "r2_cycle_sheet.jpg", quality=90)
print("wrote", QA / "r2_cycle_sheet.jpg")
