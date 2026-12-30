from pathlib import Path
import subprocess

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
AVI = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_ae_png\shot12\shot12.mp4"
OUT = ROOT / r"film\production\08-batch02\review\gate2_motion_r2\_inspect_frames"
OUT.mkdir(parents=True, exist_ok=True)
FFMPEG = r"C:\Users\LJ Chirombo\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"

times = [0.00, 0.12, 0.25, 0.37, 0.50, 0.62, 0.75, 0.87, 1.00, 1.50, 2.00, 2.50, 3.00, 4.40]
for t in times:
    dest = OUT / f"shot12_t{t:04.2f}.png"
    subprocess.check_call(
        [FFMPEG, "-y", "-ss", f"{t:.2f}", "-i", str(AVI), "-frames:v", "1", str(dest)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(dest.name)
print("done")
