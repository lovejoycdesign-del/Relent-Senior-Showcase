"""Extract Shot 07 review frames and follow the distant walker."""
from pathlib import Path
import subprocess

from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
MP4 = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_ae_png\shot07\shot07.mp4"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot07"
FFMPEG = r"C:\Users\LJ Chirombo\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
QA.mkdir(parents=True, exist_ok=True)

times = [0.00, 0.11, 0.22, 0.34, 0.45, 0.56, 0.68, 0.79, 0.90, 1.35, 1.80, 2.25]
crops = []
for t in times:
    full = QA / f"r2_full_{t:04.2f}.png"
    subprocess.check_call(
        [FFMPEG, "-y", "-ss", f"{t:.2f}", "-i", str(MP4), "-frames:v", "1", str(full)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    im = Image.open(full).convert("RGB")
    # Walker starts near x 730 and advances about 14 px per 0.45 s.
    x0 = int(680 + (t / 0.45) * 14)
    crop = im.crop((x0, 760, x0 + 180, 1030)).resize((360, 540), Image.Resampling.NEAREST)
    crop.save(QA / f"r2_legs_{t:04.2f}.png")
    if t <= 0.90:
        crops.append(crop)

sheet = Image.new("RGB", (crops[0].width * 3, crops[0].height * 3))
for i, crop in enumerate(crops[:9]):
    sheet.paste(crop, ((i % 3) * crop.width, (i // 3) * crop.height))
sheet.save(QA / "r2_cycle_sheet.jpg", quality=90)
print("wrote", QA / "r2_cycle_sheet.jpg", "mp4", MP4.stat().st_size)
