"""
Compose the complete RELENT 30-panel storyboard image.
Storyboard redesign only — does not touch animation production files.
"""
from __future__ import annotations

import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.abspath(__file__))
PANELS = os.path.join(ROOT, "panels")
OUT = os.path.join(ROOT, "output")
os.makedirs(OUT, exist_ok=True)

# Palette
BONE = (236, 228, 214)
INK = (12, 12, 12)
RED = (168, 18, 28)
MUTED = (90, 84, 76)
PANEL_BG = (20, 18, 16)

SHOTS = [
    (1, "Dream", "00:00–00:06", "panel-01-dream.jpg"),
    (2, "Realization", "00:06–00:12", "panel-02-realization.jpg"),
    (3, "Financial Struggle", "00:12–00:18", "panel-03-financial.jpg"),
    (4, "Reflection", "00:18–00:24", "panel-04-reflection.jpg"),
    (5, "Heading Out", "00:24–00:30", "panel-05-heading-out.jpg"),
    (6, "Baltimore Streets", "00:30–00:36", "panel-06-baltimore-streets.jpg"),
    (7, "The Warehouse", "00:36–00:42", "panel-07-warehouse.jpg"),
    (8, "Hard Work", "00:42–00:48", "panel-08-hard-work.jpg"),
    (9, "The Grind", "00:48–00:54", "panel-09-grind.jpg"),
    (10, "Scanning", "00:54–01:00", "panel-10-scanning.jpg"),
    (11, "Exhaustion", "01:00–01:06", "panel-11-exhaustion.jpg"),
    (12, "End of Shift", "01:06–01:12", "panel-12-end-of-shift.jpg"),
    (13, "Alone", "01:12–01:18", "panel-13-alone.jpg"),
    (14, "Bills", "01:18–01:24", "panel-14-bills.jpg"),
    (15, "Acceptance", "01:24–01:30", "panel-15-acceptance.jpg"),
    (16, "Perspective", "01:30–01:36", "panel-16-perspective.jpg"),
    (17, "Plan", "01:36–01:42", "panel-17-plan.jpg"),
    (18, "Goals", "01:42–01:48", "panel-18-goals.jpg"),
    (19, "Next Day", "01:48–01:54", "panel-19-next-day.jpg"),
    (20, "Progress", "01:54–02:00", "panel-20-progress.jpg"),
    (21, "Savings", "02:00–02:06", "panel-21-savings.jpg"),
    (22, "Studying", "02:06–02:12", "panel-22-studying.jpg"),
    (23, "Growing", "02:12–02:18", "panel-23-growing.jpg"),
    (24, "Self-Discovery", "02:18–02:24", "panel-24-self-discovery.jpg"),
    (25, "Breakthrough", "02:24–02:30", "panel-25-breakthrough.jpg"),
    (26, "Peace", "02:30–02:36", "panel-26-peace.jpg"),
    (27, "College Campus", "02:36–02:42", "panel-27-college-campus.jpg"),
    (28, "New Chapter", "02:42–02:48", "panel-28-new-chapter.jpg"),
    (29, "The Journey", "02:48–02:54", "panel-29-journey.jpg"),
    (30, "End Title", "02:54–03:00", "panel-30-end-title.jpg"),
]

SECTIONS = [
    ("I", "THE REALITY OF THE JOURNEY", "00:00 – 00:36", SHOTS[0:6]),
    ("II", "THE WEIGHT OF THE WORK", "00:36 – 01:12", SHOTS[6:12]),
    ("III", "ACCEPTANCE AND REFLECTION", "01:12 – 01:48", SHOTS[12:18]),
    ("IV", "BECOMING", "01:48 – 02:24", SHOTS[18:24]),
    ("V", "THE NEXT CHAPTER", "02:24 – 03:00", SHOTS[24:30]),
]

PRAYER = (
    "“God, grant me the serenity to accept the things I cannot change, "
    "courage to change the things I can, and wisdom to know the difference.”"
)


def load_font(names, size):
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def fit_cover(im: Image.Image, w: int, h: int) -> Image.Image:
    return ImageOps.fit(im.convert("RGB"), (w, h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))


def fit_contain(im: Image.Image, w: int, h: int, bg=PANEL_BG) -> Image.Image:
    im = im.convert("RGB")
    canvas = Image.new("RGB", (w, h), bg)
    fitted = ImageOps.contain(im, (w, h), method=Image.Resampling.LANCZOS)
    x = (w - fitted.width) // 2
    y = (h - fitted.height) // 2
    canvas.paste(fitted, (x, y))
    return canvas


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=font) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    # Prefer corrected panel 28 if present
    p28_v2 = os.path.join(PANELS, "panel-28-new-chapter-v2.jpg")
    if os.path.exists(p28_v2):
        SHOTS[27] = (28, "New Chapter", "02:42–02:48", "panel-28-new-chapter-v2.jpg")

    # Layout — high-res printable storyboard
    margin = 72
    gap = 22
    cols = 6
    panel_w = 980
    panel_h = int(panel_w * 9 / 16)  # 551
    caption_h = 78
    section_label_h = 54
    header_h = 920

    content_w = cols * panel_w + (cols - 1) * gap
    canvas_w = content_w + margin * 2
    section_block = section_label_h + panel_h + caption_h + 28
    canvas_h = margin + header_h + 36 + len(SECTIONS) * section_block + margin

    canvas = Image.new("RGB", (canvas_w, canvas_h), BONE)
    draw = ImageDraw.Draw(canvas)

    font_title = load_font(["C:/Windows/Fonts/ALGER.TTF", "algerian.ttf"], 168)
    font_sub = load_font(["C:/Windows/Fonts/georgia.ttf", "Georgia.ttf"], 34)
    font_meta = load_font(["C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/arial.ttf"], 28)
    font_prayer = load_font(["C:/Windows/Fonts/bodoni MT italic.ttf", "C:/Windows/Fonts/BOD_I.TTF", "C:/Windows/Fonts/georgiai.ttf", "C:/Windows/Fonts/georgia.ttf"], 30)
    font_section = load_font(["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/georgia.ttf"], 28)
    font_num = load_font(["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"], 26)
    font_shot = load_font(["C:/Windows/Fonts/arial.ttf"], 22)
    font_time = load_font(["C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/arial.ttf"], 18)

    # --- Header ---
    x0 = margin
    y0 = margin

    # Left title block
    draw.text((x0, y0 + 40), "RELENT¿?", font=font_title, fill=INK)
    draw.text((x0, y0 + 230), "ANIMATED SHORT FILM  •  STORYBOARD", font=font_sub, fill=MUTED)

    # Specs top-right
    specs = ["30 SHOTS", "3 MINUTES", "24 FPS", "16:9"]
    sx = canvas_w - margin
    for i, s in enumerate(specs):
        tw = draw.textlength(s, font=font_meta)
        draw.text((sx - tw, y0 + 48 + i * 40), s, font=font_meta, fill=INK)

    # Portrait
    portrait_path = os.path.join(PANELS, "header-portrait.jpg")
    if not os.path.exists(portrait_path):
        portrait_path = os.path.join(ROOT, "refs", "animation_hero.png")
    portrait = Image.open(portrait_path)
    ph = 700
    pw = 620
    portrait = fit_cover(portrait, pw, ph)
    # red circle halo accent behind portrait area
    px = x0 + 980
    py = y0 + 160
    draw.ellipse([px - 40, py - 30, px + pw + 40, py + ph - 80], fill=RED)
    canvas.paste(portrait, (px, py))
    draw.rectangle([px, py, px + pw - 1, py + ph - 1], outline=INK, width=4)

    # Prayer to the right of portrait
    prayer_x = px + pw + 48
    prayer_w = canvas_w - margin - prayer_x
    lines = wrap_text(draw, PRAYER, font_prayer, prayer_w)
    py_text = py + 120
    for line in lines:
        draw.text((prayer_x, py_text), line, font=font_prayer, fill=INK)
        py_text += 42

    # Divider under header
    hy = y0 + header_h
    draw.line([(margin, hy), (canvas_w - margin, hy)], fill=INK, width=3)
    draw.line([(margin, hy + 8), (canvas_w - margin, hy + 8)], fill=RED, width=3)

    # --- Sections ---
    y = hy + 36
    for roman, title, span, shots in SECTIONS:
        label = f"SECTION {roman}  —  {title}  ({span})"
        draw.text((margin, y + 10), label, font=font_section, fill=INK)
        draw.line([(margin, y + section_label_h - 8), (canvas_w - margin, y + section_label_h - 8)], fill=MUTED, width=1)
        y_panels = y + section_label_h

        for i, (n, shot_title, ts, fname) in enumerate(shots):
            path = os.path.join(PANELS, fname)
            # fallback without v2
            if not os.path.exists(path) and fname.endswith("-v2.jpg"):
                path = os.path.join(PANELS, fname.replace("-v2.jpg", ".jpg"))
            if not os.path.exists(path):
                raise FileNotFoundError(path)

            img = fit_contain(Image.open(path), panel_w, panel_h)
            x = margin + i * (panel_w + gap)
            canvas.paste(img, (x, y_panels))
            draw.rectangle([x, y_panels, x + panel_w - 1, y_panels + panel_h - 1], outline=INK, width=3)

            # Caption
            cy = y_panels + panel_h + 10
            draw.text((x + 8, cy), f"{n:02d}", font=font_num, fill=RED)
            draw.text((x + 58, cy), shot_title.upper(), font=font_shot, fill=INK)
            draw.text((x + 8, cy + 34), ts, font=font_time, fill=MUTED)

        y += section_block

    # Footer
    foot = "RELENT¿?  ·  Graphic-novel stencil storyboard redesign  ·  Character locked to animation_hero  ·  Lovejoy Visuals"
    fw = draw.textlength(foot, font=font_time)
    draw.text(((canvas_w - fw) / 2, canvas_h - margin + 18), foot, font=font_time, fill=MUTED)

    out_full = os.path.join(OUT, "RELENT_STORYBOARD_REDESIGN.png")
    out_jpg = os.path.join(OUT, "RELENT_STORYBOARD_REDESIGN.jpg")
    canvas.save(out_full, "PNG", optimize=True)
    canvas.save(out_jpg, "JPEG", quality=92, optimize=True)

    # Review-scale preview (~2400 wide)
    preview_w = 2400
    scale = preview_w / canvas_w
    preview = canvas.resize((preview_w, int(canvas_h * scale)), Image.Resampling.LANCZOS)
    preview_path = os.path.join(OUT, "RELENT_STORYBOARD_REDESIGN_preview.jpg")
    preview.save(preview_path, "JPEG", quality=90, optimize=True)

    print(f"canvas {canvas.size}")
    print(f"wrote {out_full}")
    print(f"wrote {out_jpg}")
    print(f"wrote {preview_path}")


if __name__ == "__main__":
    main()
