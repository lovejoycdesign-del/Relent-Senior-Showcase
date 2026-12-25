"""I27 large contact sheet (intermediates) + MP4 previews from AE export frames."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\06-shot-06")
EXPORT = ROOT / "ae" / "I25_I27_interactive" / "export"
REVIEW = ROOT / "review" / "I25_I27_ae"
CREAM = (232, 221, 197)


def latest(stem: str) -> Path | None:
    hits = list(EXPORT.glob(stem + "*"))
    if not hits:
        return None

    def key(p: Path):
        m = re.search(r"_(\d+)\.", p.name)
        return int(m.group(1)) if m else -1

    return sorted(hits, key=key)[-1]


def load(stem: str, max_h: int = 720) -> Image.Image:
    p = latest(stem)
    if not p:
        return Image.new("RGB", (240, 400), (40, 40, 38))
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGB", im.size, (48, 46, 42))
    bg.paste(im, mask=im.split()[-1])
    # Crop to content for larger subject in sheet
    a = im.split()[-1]
    bbox = a.getbbox()
    if bbox:
        bg = bg.crop(bbox)
    sc = min(1.0, max_h / bg.height, 900 / max(bg.width, 1))
    if sc < 1:
        bg = bg.resize((max(1, int(bg.width * sc)), max(1, int(bg.height * sc))), Image.Resampling.LANCZOS)
    return bg


def contact_sheet():
    items = [
        ("ARM NEUTRAL", "arm_00_neutral"),
        ("ARM MID→FWD", "arm_01_mid_fwd"),
        ("SHOULDER FWD", "arm_02_shoulder_fwd"),
        ("SHOULDER BACK", "arm_03_shoulder_back"),
        ("ELBOW ~15", "arm_04_elbow_15"),
        ("ELBOW ~45", "arm_05_elbow_45"),
        ("ELBOW ~75", "arm_06_elbow_75"),
        ("ELBOW ~90", "arm_07_elbow_90"),
        ("WRIST", "arm_08_wrist"),
        ("LEG FLAT", "leg_00_flat"),
        ("HIP FWD", "leg_01_hip_fwd"),
        ("HIP BACK", "leg_02_hip_back"),
        ("KNEE ~25", "leg_03_knee_25"),
        ("KNEE ~55", "leg_04_knee_55"),
        ("KNEE ~90", "leg_05_knee_90"),
        ("HEEL", "leg_06_heel"),
        ("FLAT CONTACT", "leg_07_flat2"),
        ("TOE-OFF", "leg_08_toe_off"),
    ]
    thumbs = [(lab, load(stem, max_h=680)) for lab, stem in items]
    cols = 6
    tw = max(t.width for _, t in thumbs)
    th = max(t.height for _, t in thumbs)
    # Normalize cell size for large artwork
    cell_w, cell_h = max(tw, 280), max(th, 420)
    rows = (len(thumbs) + cols - 1) // cols
    pad, gap = 28, 18
    W = pad * 2 + cols * cell_w + (cols - 1) * gap
    H = 110 + pad + rows * (cell_h + 40) + (rows - 1) * gap
    canvas = Image.new("RGB", (W, H), (16, 16, 14))
    dr = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("arial.ttf", 34)
        font_s = ImageFont.truetype("arial.ttf", 18)
    except Exception:
        font = ImageFont.load_default()
        font_s = font
    dr.text((pad, 18), "CHECKPOINT I27 — Articulation contact sheet (intermediates, large)", fill=(255, 255, 255), font=font)
    dr.text(
        (pad, 62),
        "24fps continuous FK motion — not extremes-only. Arm + leg including heel / flat / toe-off.",
        fill=CREAM,
        font=font_s,
    )
    for i, (lab, thumb) in enumerate(thumbs):
        r, c = divmod(i, cols)
        x = pad + c * (cell_w + gap)
        y = 110 + r * (cell_h + 40 + gap)
        canvas.paste(thumb, (x + (cell_w - thumb.width) // 2, y + (cell_h - thumb.height) // 2))
        dr.rectangle([x, y, x + cell_w - 1, y + cell_h - 1], outline=CREAM, width=2)
        dr.text((x + 8, y + cell_h + 8), lab, fill=(255, 255, 255), font=font_s)
    out = REVIEW / "CHECKPOINT_I27_articulation_contact_sheet.png"
    REVIEW.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=95)
    print("wrote", out)


def seq_to_mp4(prefix: str, out_name: str):
    frames = sorted(EXPORT.glob(prefix + "*"))
    # Prefer ##### numbered motion sequence; exclude stills that don't match pattern
    frames = [f for f in frames if re.search(r"_\d{5}\.", f.name)]
    if not frames:
        print("no seq for", prefix)
        return
    # Convert PSD/PNG via PIL to temp PNG folder for ffmpeg
    tmp = EXPORT / ("_mp4_" + prefix)
    tmp.mkdir(exist_ok=True)
    for i, f in enumerate(frames):
        im = Image.open(f).convert("RGBA")
        bg = Image.new("RGB", im.size, (48, 46, 42))
        bg.paste(im, mask=im.split()[-1])
        bg.save(tmp / f"f_{i:05d}.png")
    out = REVIEW / out_name
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        "24",
        "-i",
        str(tmp / "f_%05d.png"),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "18",
        str(out),
    ]
    try:
        subprocess.run(cmd, check=True, capture_output=True)
        print("mp4", out)
    except Exception as e:
        # fallback gif
        print("ffmpeg failed", e)
        gifs = []
        step = max(1, len(frames) // 48)
        for i, f in enumerate(frames[::step]):
            im = Image.open(f).convert("RGBA")
            bg = Image.new("RGB", im.size, (48, 46, 42))
            bg.paste(im, mask=im.split()[-1])
            # downscale for gif
            sc = min(1.0, 720 / bg.height)
            if sc < 1:
                bg = bg.resize((int(bg.width * sc), int(bg.height * sc)), Image.Resampling.LANCZOS)
            gifs.append(bg)
        gif_out = REVIEW / out_name.replace(".mp4", ".gif")
        gifs[0].save(gif_out, save_all=True, append_images=gifs[1:], duration=int(1000 / 12), loop=0)
        print("gif", gif_out)


def main():
    contact_sheet()
    seq_to_mp4("arm_motion_", "I27_arm_motion_preview.mp4")
    seq_to_mp4("leg_motion_", "I27_leg_motion_preview.mp4")


if __name__ == "__main__":
    main()
