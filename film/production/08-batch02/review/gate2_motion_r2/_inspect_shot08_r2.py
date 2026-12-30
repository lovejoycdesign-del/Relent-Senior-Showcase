"""Extract Shot 08 AE frames and a contact sheet."""
from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
MP4 = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_ae_png\shot08\shot08.mp4"
QA = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_qa_shot08"
FFMPEG = Path(
    r"C:\Users\LJ Chirombo\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
)
TIMES = [0.00, 0.35, 1.10, 1.80, 2.30, 2.70, 3.30, 3.90]


def main() -> None:
    QA.mkdir(parents=True, exist_ok=True)
    frames = []
    for t in TIMES:
        dest = QA / f"ae_{t:04.2f}.png"
        subprocess.check_call(
            [
                str(FFMPEG),
                "-y",
                "-ss",
                f"{t:.2f}",
                "-i",
                str(MP4),
                "-frames:v",
                "1",
                str(dest),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        im = Image.open(dest).convert("RGB")
        frames.append(im.crop((520, 20, 1460, 1060)).resize((376, 416)))
        im.crop((480, 860, 1180, 1060)).save(QA / f"ae_feet_{t:04.2f}.png")
        im.crop((980, 20, 1420, 420)).save(QA / f"ae_grip_{t:04.2f}.png")
    sheet = Image.new("RGB", (376 * 4, 416 * 2))
    for i, frame in enumerate(frames):
        sheet.paste(frame, ((i % 4) * 376, (i // 4) * 416))
    sheet.save(QA / "ae_sheet.jpg", quality=90)
    print("wrote", QA / "ae_sheet.jpg")


if __name__ == "__main__":
    main()
