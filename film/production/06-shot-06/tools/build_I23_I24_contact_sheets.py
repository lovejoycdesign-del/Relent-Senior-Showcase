"""Assemble I23 arm + I24 leg contact sheets from AE export frames."""
from pathlib import Path
import re
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\film\production\06-shot-06")
EXPORT = ROOT / "ae" / "I22_I24_interactive" / "export"
REVIEW = ROOT / "review" / "I22_I24_ae"
CREAM = (232, 221, 197)


def latest_frame(stem: str) -> Path | None:
    hits = sorted(EXPORT.glob(stem + "*"))
    # Prefer highest frame number if multiple
    if not hits:
        return None
    def key(p: Path):
        m = re.search(r"_(\d+)\.", p.name)
        return int(m.group(1)) if m else -1
    return sorted(hits, key=key)[-1]


def load_rgb(stem: str, max_h: int = 520) -> Image.Image:
    p = latest_frame(stem)
    if not p:
        img = Image.new("RGB", (200, 400), (40, 40, 38))
        return img
    im = Image.open(p).convert("RGBA")
    # Drop fully empty margins lightly
    bg = Image.new("RGB", im.size, (48, 46, 42))
    bg.paste(im, mask=im.split()[-1])
    scale = min(1.0, max_h / bg.height)
    if scale < 1:
        nw = max(1, int(bg.width * scale))
        nh = max(1, int(bg.height * scale))
        bg = bg.resize((nw, nh), Image.Resampling.LANCZOS)
    return bg


def sheet(title: str, items: list[tuple[str, str]], out: Path, cols: int):
    thumbs = [(label, load_rgb(stem)) for label, stem in items]
    pad, gap = 24, 16
    tw = max(t.width for _, t in thumbs)
    th = max(t.height for _, t in thumbs)
    rows = (len(thumbs) + cols - 1) // cols
    W = pad * 2 + cols * tw + (cols - 1) * gap
    H = 90 + pad + rows * (th + 36) + (rows - 1) * gap
    canvas = Image.new("RGB", (W, H), (20, 20, 18))
    dr = ImageDraw.Draw(canvas)
    try:
        font = ImageFont.truetype("arial.ttf", 26)
        font_s = ImageFont.truetype("arial.ttf", 16)
    except Exception:
        font = ImageFont.load_default()
        font_s = font
    dr.text((pad, 18), title, fill=(255, 255, 255), font=font)
    dr.text((pad, 52), "AE keyframed null joints on soft-masked continuous I22 artwork — not static pose swaps.", fill=CREAM, font=font_s)
    for i, (label, thumb) in enumerate(thumbs):
        r, c = divmod(i, cols)
        x = pad + c * (tw + gap)
        y = 90 + r * (th + 36 + gap)
        canvas.paste(thumb, (x + (tw - thumb.width) // 2, y))
        dr.rectangle([x, y, x + tw - 1, y + th - 1], outline=CREAM, width=1)
        dr.text((x + 6, y + th + 6), label, fill=(255, 255, 255), font=font_s)
    REVIEW.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=95)
    print("wrote", out)


def main():
    sheet(
        "CHECKPOINT I23 — Arm articulation contact sheet",
        [
            ("NEUTRAL", "arm_neutral"),
            ("SHOULDER FWD", "arm_shoulder_fwd"),
            ("SHOULDER BACK", "arm_shoulder_back"),
            ("ELBOW ~30", "arm_elbow_30"),
            ("ELBOW ~60", "arm_elbow_60"),
            ("ELBOW ~90", "arm_elbow_90"),
            ("WRIST", "arm_wrist"),
        ],
        REVIEW / "CHECKPOINT_I23_arm_articulation.png",
        cols=4,
    )
    sheet(
        "CHECKPOINT I24 — Leg articulation contact sheet",
        [
            ("NEUTRAL", "leg_neutral"),
            ("HIP FWD", "leg_hip_fwd"),
            ("HIP BACK", "leg_hip_back"),
            ("KNEE ~45", "leg_knee_45"),
            ("KNEE ~90", "leg_knee_90"),
            ("HEEL LIFT", "leg_heel"),
            ("TOE", "leg_toe"),
        ],
        REVIEW / "CHECKPOINT_I24_leg_articulation.png",
        cols=4,
    )


if __name__ == "__main__":
    main()
