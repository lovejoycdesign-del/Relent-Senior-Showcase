"""Assemble Gate 2 R2 review previews. Does not touch locked folders."""
from __future__ import annotations

import hashlib
import shutil
import subprocess
from pathlib import Path

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / r"film\production\08-batch02"
REVIEW = BATCH / r"review\gate2_motion_r2"
PREV = REVIEW / "previews"
AE_PNG = REVIEW / "_ae_png"
APPROVED_11 = BATCH / r"review\gate2_motion\previews\shot11_gate2.mp4"
AEP_SRC = BATCH / r"ae\RELENT_Batch02_Gate2_R2_preview.aep"
FFMPEG = Path(
    r"C:\Users\LJ Chirombo\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe"
)
FFPROBE = FFMPEG.with_name("ffprobe.exe")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def duration(path: Path) -> str:
    out = subprocess.check_output(
        [
            str(FFPROBE),
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    )
    return out.strip()


def main() -> None:
    PREV.mkdir(parents=True, exist_ok=True)
    copies = {
        "shot07_gate2_r2.mp4": AE_PNG / "shot07" / "shot07.mp4",
        "shot08_gate2_r2.mp4": AE_PNG / "shot08" / "shot08.mp4",
        "shot09_gate2_r2.mp4": AE_PNG / "shot09" / "shot09.mp4",
        "shot10_gate2_r2.mp4": AE_PNG / "shot10" / "shot10.mp4",
        "shot11_gate2_r2.mp4": APPROVED_11,
        "shot12_gate2_r2.mp4": AE_PNG / "shot12" / "shot12.mp4",
    }
    for name, src in copies.items():
        dest = PREV / name
        shutil.copy2(src, dest)
        print(name, duration(dest), dest.stat().st_size)

    if sha(PREV / "shot11_gate2_r2.mp4") != sha(APPROVED_11):
        raise SystemExit("Shot 11 preview does not match the approved Gate 2 file")
    print("shot11 matches approved preview")

    listing = PREV / "_concat.txt"
    lines = []
    for name in (
        "shot07_gate2_r2.mp4",
        "shot08_gate2_r2.mp4",
        "shot09_gate2_r2.mp4",
        "shot10_gate2_r2.mp4",
        "shot11_gate2_r2.mp4",
        "shot12_gate2_r2.mp4",
    ):
        lines.append(f"file '{(PREV / name).as_posix()}'")
    listing.write_text("\n".join(lines) + "\n", encoding="utf-8")
    combined = PREV / "BATCH02_gate2_r2_combined.mp4"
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
        ]
    )
    listing.unlink()
    print("combined", duration(combined), combined.stat().st_size)

    shutil.copy2(AEP_SRC, REVIEW / AEP_SRC.name)
    print("project", (REVIEW / AEP_SRC.name).stat().st_size)


if __name__ == "__main__":
    main()
