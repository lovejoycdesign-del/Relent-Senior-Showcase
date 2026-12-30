"""Rebuild the combined Batch 2 preview at 26.00 seconds."""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
PREV = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\previews"
TMP = ROOT / r"film\production\08-batch02\review\gate2_motion_r3\_concat_norm"
FFMPEG = Path(
    r"C:\Users\LJ Chirombo\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
)
FFPROBE = FFMPEG.with_name("ffprobe.exe")
NAMES = [
    "shot07_gate2_r3.mp4",
    "shot08_gate2_r3.mp4",
    "shot09_gate2_r3.mp4",
    "shot10_gate2_r3.mp4",
    "shot11_gate2_r3.mp4",
    "shot12_gate2_r3.mp4",
]


def main() -> None:
    TMP.mkdir(parents=True, exist_ok=True)
    lines = []
    for name in NAMES:
        dest = TMP / name
        subprocess.check_call(
            [
                str(FFMPEG),
                "-y",
                "-i",
                str(PREV / name),
                "-vf",
                "fps=24,scale=1920:1080,format=yuv420p",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-r",
                "24",
                "-crf",
                "18",
                "-an",
                str(dest),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        lines.append(f"file '{dest.as_posix()}'")
    listing = TMP / "_concat.txt"
    listing.write_text("\n".join(lines) + "\n", encoding="utf-8")
    combined = PREV / "BATCH02_gate2_r3_combined.mp4"
    subprocess.check_call(
        [
            str(FFMPEG),
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(listing),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-r",
            "24",
            "-crf",
            "18",
            str(combined),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    duration = subprocess.check_output(
        [
            str(FFPROBE),
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(combined),
        ],
        text=True,
    ).strip()
    frames = subprocess.check_output(
        [
            str(FFPROBE),
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=nb_frames",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(combined),
        ],
        text=True,
    ).strip()
    print("combined", duration, "frames", frames, "bytes", combined.stat().st_size)


if __name__ == "__main__":
    main()
