"""Assemble Gate 2 R3 review previews, comparison, and hashes. Does not touch locked folders."""
from __future__ import annotations

import hashlib
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
BATCH = ROOT / r"film\production\08-batch02"
R2 = BATCH / r"review\gate2_motion_r2"
REVIEW = BATCH / r"review\gate2_motion_r3"
PREV = REVIEW / "previews"
AE_PNG = REVIEW / "_ae_png"
CMP = REVIEW / "comparison"
AEP_SRC = BATCH / r"ae\RELENT_Batch02_Gate2_R3_preview.aep"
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


def extract(mp4: Path, t: float, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.check_call(
        [str(FFMPEG), "-y", "-ss", f"{t:.3f}", "-i", str(mp4), "-frames:v", "1", str(dest)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def label(im: Image.Image, text: str) -> Image.Image:
    canvas = Image.new("RGB", (im.width, im.height + 36), (12, 12, 12))
    canvas.paste(im.convert("RGB"), (0, 36))
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 8), text, fill=(232, 221, 197))
    return canvas


def main() -> None:
    PREV.mkdir(parents=True, exist_ok=True)
    CMP.mkdir(parents=True, exist_ok=True)

    copies = {
        "shot07_gate2_r3.mp4": AE_PNG / "shot07" / "shot07.mp4",
        "shot08_gate2_r3.mp4": AE_PNG / "shot08" / "shot08.mp4",
        "shot12_gate2_r3.mp4": AE_PNG / "shot12" / "shot12.mp4",
        "shot09_gate2_r3.mp4": R2 / "previews" / "shot09_gate2_r2.mp4",
        "shot10_gate2_r3.mp4": R2 / "previews" / "shot10_gate2_r2.mp4",
        "shot11_gate2_r3.mp4": R2 / "previews" / "shot11_gate2_r2.mp4",
    }
    for name, src in copies.items():
        dest = PREV / name
        shutil.copy2(src, dest)
        print(name, duration(dest), dest.stat().st_size)

    for shot in ("09", "10", "11"):
        src = R2 / "previews" / f"shot{shot}_gate2_r2.mp4"
        dest = PREV / f"shot{shot}_gate2_r3.mp4"
        if sha(src) != sha(dest):
            raise SystemExit(f"Shot {shot} is not a byte copy of the approved R2 preview")
        print(f"shot{shot} matches R2 preview")

    listing = PREV / "_concat.txt"
    lines = []
    for name in (
        "shot07_gate2_r3.mp4",
        "shot08_gate2_r3.mp4",
        "shot09_gate2_r3.mp4",
        "shot10_gate2_r3.mp4",
        "shot11_gate2_r3.mp4",
        "shot12_gate2_r3.mp4",
    ):
        lines.append(f"file '{(PREV / name).as_posix()}'")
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
        ]
    )
    listing.unlink()
    print("combined", duration(combined), combined.stat().st_size)

    pairs = [
        ("shot12", 0.458, (360, 520, 900, 1060)),
        ("shot12", 0.500, (360, 520, 900, 1060)),
        ("shot12", 0.750, (360, 520, 900, 1060)),
        ("shot08", 2.300, (780, 40, 1480, 620)),
        ("shot08", 3.300, (780, 40, 1480, 620)),
        ("shot07", 0.500, (640, 820, 900, 1040)),
    ]
    tiles = []
    for shot, t, box in pairs:
        r2_mp4 = R2 / "previews" / f"{shot}_gate2_r2.mp4"
        r3_mp4 = PREV / f"{shot}_gate2_r3.mp4"
        r2_png = CMP / f"{shot}_r2_t{str(t).replace('.', '')}.png"
        r3_png = CMP / f"{shot}_r3_t{str(t).replace('.', '')}.png"
        extract(r2_mp4, t, r2_png)
        extract(r3_mp4, t, r3_png)
        left = label(Image.open(r2_png).crop(box).resize((420, 320)), f"R2 {shot} {t:.3f}s")
        right = label(Image.open(r3_png).crop(box).resize((420, 320)), f"R3 {shot} {t:.3f}s")
        row = Image.new("RGB", (left.width + right.width + 12, left.height), (8, 8, 8))
        row.paste(left, (0, 0))
        row.paste(right, (left.width + 12, 0))
        tiles.append(row)
        row.save(CMP / f"{shot}_before_after_t{str(t).replace('.', '')}.jpg", quality=90)

    sheet = Image.new("RGB", (tiles[0].width, sum(t.height + 8 for t in tiles)), (8, 8, 8))
    y = 0
    for tile in tiles:
        sheet.paste(tile, (0, y))
        y += tile.height + 8
    sheet.save(CMP / "GATE2_R3_before_after.jpg", quality=90)

    # Short comparison clip: Shot 12 R2 then R3, first 1.5 seconds.
    cmp_mp4 = CMP / "shot12_before_after.mp4"
    subprocess.check_call(
        [
            str(FFMPEG),
            "-y",
            "-i",
            str(R2 / "previews" / "shot12_gate2_r2.mp4"),
            "-i",
            str(PREV / "shot12_gate2_r3.mp4"),
            "-filter_complex",
            "[0:v]trim=0:1.5,setpts=PTS-STARTPTS,scale=960:540[l];"
            "[1:v]trim=0:1.5,setpts=PTS-STARTPTS,scale=960:540[r];"
            "[l][r]hstack=inputs=2[v]",
            "-map",
            "[v]",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-r",
            "24",
            "-crf",
            "18",
            str(cmp_mp4),
        ]
    )
    print("comparison", cmp_mp4.stat().st_size)

    shutil.copy2(AEP_SRC, REVIEW / AEP_SRC.name)
    print("project", (REVIEW / AEP_SRC.name).stat().st_size)


if __name__ == "__main__":
    main()
