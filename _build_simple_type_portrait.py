#!/usr/bin/env python3
"""Simple 2D Century typography portrait — Illustrator-style, flat, outline-first."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase")
FONT = ROOT / "fonts" / "Century-Regular.ttf"
OUT = ROOT / "images" / "works"
SVG = OUT / "RELENT_Century_Typography_Portrait.svg"
PNG = OUT / "RELENT_Century_Typography_Portrait.png"

# Poster board (letter-ish)
W, H = 1200, 1600
MARGIN = 48

HISTORY = (
    "The Century typeface is a family of typefaces. Originally the typeface was designed "
    "by Linn Boyd Benton in 1894 for The Century Magazine. It was commissioned by "
    "Theodore Low De Vinne and later expanded into a larger family by Benton's son "
    "Morris Fuller Benton. World renowned for its crispness and sharpness in each "
    "character, the Century typeface is a symbol of elegance in writing."
)


def build_svg() -> str:
    # Flat glyph portrait — one typeface, size play, outline-first (like the Wolverine specimen)
    cx = W / 2
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<title>RELENT — Century Typography Portrait</title>",
        "<desc>Simple 2D typographic portrait built from Century characters. Illustrator-friendly.</desc>",
        "<defs>",
        "<style><![CDATA[",
        f"@font-face {{ font-family: 'Century'; src: local('Century'), url('{FONT.as_posix()}') format('truetype'); }}",
        "text { font-family: 'Century', 'Century Regular', serif; fill: #000; }",
        "]]></style>",
        # Micro-letter pattern for RELENT header (like X-MEN fill)
        '<pattern id="fillR" width="10" height="12" patternUnits="userSpaceOnUse">',
        '<text x="0" y="10" font-size="10" font-family="Century, serif">R</text></pattern>',
        '<pattern id="fillE" width="10" height="12" patternUnits="userSpaceOnUse">',
        '<text x="0" y="10" font-size="10" font-family="Century, serif">E</text></pattern>',
        '<pattern id="fillL" width="10" height="12" patternUnits="userSpaceOnUse">',
        '<text x="0" y="10" font-size="10" font-family="Century, serif">L</text></pattern>',
        '<pattern id="fillN" width="10" height="12" patternUnits="userSpaceOnUse">',
        '<text x="0" y="10" font-size="10" font-family="Century, serif">N</text></pattern>',
        '<pattern id="fillT" width="10" height="12" patternUnits="userSpaceOnUse">',
        '<text x="0" y="10" font-size="10" font-family="Century, serif">T</text></pattern>',
        "</defs>",
        f'<rect width="{W}" height="{H}" fill="#fff"/>',
        f'<rect x="{MARGIN}" y="{MARGIN}" width="{W-2*MARGIN}" height="{H-2*MARGIN}" fill="none" stroke="#000" stroke-width="10"/>',
        f'<rect x="{MARGIN+14}" y="{MARGIN+14}" width="{W-2*MARGIN-28}" height="{H-2*MARGIN-28}" fill="none" stroke="#000" stroke-width="2"/>',
    ]

    # Alphabet columns
    left = "ABCDEFGHIJKLM"
    right = "NOPQRSTUVWXYZ"
    y0 = 210
    for i, ch in enumerate(left):
        parts.append(
            f'<text x="{MARGIN+36}" y="{y0 + i*38}" font-size="28" text-anchor="middle">{ch}</text>'
        )
    for i, ch in enumerate(right):
        parts.append(
            f'<text x="{W-MARGIN-36}" y="{y0 + i*38}" font-size="28" text-anchor="middle">{ch}</text>'
        )

    # RELENT header — big letters filled with tiny same letters
    header_y = 150
    letters = [
        ("R", cx - 320, "fillR"),
        ("E", cx - 190, "fillE"),
        ("L", cx - 70, "fillL"),
        ("E", cx + 50, "fillE"),
        ("N", cx + 170, "fillN"),
        ("T", cx + 300, "fillT"),
    ]
    for ch, x, pid in letters:
        # outline letter as text, plus a clone filled via pattern using a path approximation
        parts.append(
            f'<text x="{x}" y="{header_y}" font-size="120" font-weight="700" text-anchor="middle" '
            f'fill="url(#{pid})" stroke="#000" stroke-width="1.5">{ch}</text>'
        )

    # Double rule under header
    parts.append(f'<line x1="{MARGIN+80}" y1="190" x2="{W-MARGIN-80}" y2="190" stroke="#000" stroke-width="4"/>')
    parts.append(f'<line x1="{MARGIN+80}" y1="198" x2="{W-MARGIN-80}" y2="198" stroke="#000" stroke-width="1.5"/>')

    # ---- PORTRAIT (flat glyph construction) ----
    # Hair crown / dreadlocks: vertical stacks of characters framing a face oval
    parts.append('<g id="portrait">')

    # Hair crown
    for i, ch in enumerate(list("OOOOOOOOOO")):
        parts.append(f'<text x="{cx - 225 + i * 50}" y="305" font-size="70" text-anchor="middle">{ch}</text>')
    for i, ch in enumerate(list("CCCCCCCCCC")):
        parts.append(f'<text x="{cx - 210 + i * 47}" y="350" font-size="52" text-anchor="middle">{ch}</text>')

    # Dreadlock columns (U silhouette)
    glyphs = list("S)}C{IJS)C{SJ)C")
    for col in (cx - 250, cx - 205, cx - 165):
        for i, ch in enumerate(glyphs):
            parts.append(
                f'<text x="{col}" y="{385 + i * 38}" font-size="{58 if i % 2 == 0 else 44}" text-anchor="middle">{ch}</text>'
            )
    for col in (cx + 165, cx + 205, cx + 250):
        for i, ch in enumerate(glyphs):
            ch2 = {"(": ")", ")": "(", "{": "}", "}": "{"}.get(ch, ch)
            parts.append(
                f'<text x="{col}" y="{385 + i * 38}" font-size="{58 if i % 2 == 0 else 44}" text-anchor="middle">{ch2}</text>'
            )

    for i, ch in enumerate(list("()()()()()()")):
        parts.append(f'<text x="{cx - 155 + i * 28}" y="395" font-size="32" text-anchor="middle">{ch}</text>')

    # Face — sparse icons
    parts.append(f'<text x="{cx - 60}" y="465" font-size="44" text-anchor="middle">~</text>')
    parts.append(f'<text x="{cx + 60}" y="465" font-size="44" text-anchor="middle">~</text>')
    parts.append(f'<text x="{cx - 60}" y="520" font-size="52" text-anchor="middle">o</text>')
    parts.append(f'<text x="{cx + 60}" y="520" font-size="52" text-anchor="middle">o</text>')
    parts.append(f'<text x="{cx - 60}" y="515" font-size="20" text-anchor="middle">.</text>')
    parts.append(f'<text x="{cx + 60}" y="515" font-size="20" text-anchor="middle">.</text>')
    parts.append(f'<text x="{cx}" y="575" font-size="40" text-anchor="middle">v</text>')
    parts.append(f'<text x="{cx}" y="615" font-size="24" text-anchor="middle">=======</text>')
    parts.append(f'<text x="{cx}" y="655" font-size="84" text-anchor="middle">U</text>')
    parts.append(f'<text x="{cx}" y="720" font-size="30" text-anchor="middle">u</text>')

    # Shoulders
    parts.append(f'<text x="{cx - 170}" y="840" font-size="240" text-anchor="middle">(</text>')
    parts.append(f'<text x="{cx + 170}" y="840" font-size="240" text-anchor="middle">)</text>')
    parts.append(f'<text x="{cx}" y="900" font-size="52" text-anchor="middle">O</text>')

    parts.append("</g>")

    # Century banner
    bar_y = 1120
    parts.append(f'<rect x="{MARGIN+80}" y="{bar_y}" width="{W-2*MARGIN-160}" height="56" fill="#000"/>')
    parts.append(
        f'<text x="{cx}" y="{bar_y + 40}" font-size="36" fill="#fff" font-style="italic" text-anchor="middle">Century</text>'
    )

    # History — wrapped manually
    hist_y = bar_y + 100
    # simple wrap
    words = HISTORY.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if len(test) > 78:
            lines.append(cur)
            cur = w
        else:
            cur = test
    if cur:
        lines.append(cur)
    for i, line in enumerate(lines):
        parts.append(
            f'<text x="{cx}" y="{hist_y + i * 28}" font-size="16" text-anchor="middle">{line}</text>'
        )

    parts.append("</svg>")
    return "\n".join(parts)


def render_png():
    """Rasterize the same simple layout with real Century for a clean PNG."""
    font_path = str(FONT)
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    def f(size, italic=False):
        # Century Regular only available — italic simulated by skew not needed; use regular
        return ImageFont.truetype(font_path, size)

    # Border
    d.rectangle([MARGIN, MARGIN, W - MARGIN, H - MARGIN], outline=(0, 0, 0), width=10)
    d.rectangle([MARGIN + 14, MARGIN + 14, W - MARGIN - 14, H - MARGIN - 14], outline=(0, 0, 0), width=2)

    # Alphabet
    fl = f(28)
    for i, ch in enumerate("ABCDEFGHIJKLM"):
        d.text((MARGIN + 36, 190 + i * 38), ch, font=fl, fill=(0, 0, 0), anchor="mm")
    for i, ch in enumerate("NOPQRSTUVWXYZ"):
        d.text((W - MARGIN - 36, 190 + i * 38), ch, font=fl, fill=(0, 0, 0), anchor="mm")

    # RELENT header with micro fill look: draw big letter, then stamp tiny letters inside bbox
    big = f(120)
    tiny = f(9)
    cx = W // 2
    for ch, x in zip("RELENT", [cx - 320, cx - 190, cx - 70, cx + 50, cx + 170, cx + 300]):
        # big outline via fill black first then punch? simpler: dense tiny letters in letter-ish block
        # draw micro grid in a letter-shaped region approximated by the glyph mask
        mask = Image.new("L", (160, 160), 0)
        md = ImageDraw.Draw(mask)
        md.text((80, 90), ch, font=big, fill=255, anchor="mm")
        # stamp tiny same char where mask is solid
        for yy in range(0, 160, 10):
            for xx in range(0, 160, 9):
                if mask.getpixel((min(159, xx + 4), min(159, yy + 5))) > 128:
                    d.text((x - 80 + xx, 60 + yy), ch, font=tiny, fill=(0, 0, 0))
        # crisp outer edge
        d.text((x, 150), ch, font=big, fill=(0, 0, 0), anchor="mm")
        # white knock out interior then leave micro? keep bold solid for readability at distance
        # Actually for X-MEN look we want textured fill not solid. Re-draw: clear and micro only + stroke
    # Redo header cleaner: solid for exhibition readability at top, micro texture overlay lightly
    img2 = Image.new("RGB", (W, H), (255, 255, 255))
    d2 = ImageDraw.Draw(img2)
    d2.rectangle([MARGIN, MARGIN, W - MARGIN, H - MARGIN], outline=(0, 0, 0), width=10)
    d2.rectangle([MARGIN + 14, MARGIN + 14, W - MARGIN - 14, H - MARGIN - 14], outline=(0, 0, 0), width=2)
    for i, ch in enumerate("ABCDEFGHIJKLM"):
        d2.text((MARGIN + 36, 190 + i * 38), ch, font=fl, fill=(0, 0, 0), anchor="mm")
    for i, ch in enumerate("NOPQRSTUVWXYZ"):
        d2.text((W - MARGIN - 36, 190 + i * 38), ch, font=fl, fill=(0, 0, 0), anchor="mm")

    for ch, x in zip("RELENT", [cx - 320, cx - 190, cx - 70, cx + 50, cx + 170, cx + 300]):
        mask = Image.new("L", (180, 180), 0)
        ImageDraw.Draw(mask).text((90, 100), ch, font=big, fill=255, anchor="mm")
        for yy in range(0, 180, 11):
            for xx in range(0, 180, 9):
                if mask.getpixel((min(179, xx + 4), min(179, yy + 6))) > 100:
                    d2.text((x - 90 + xx, 40 + yy), ch, font=tiny, fill=(0, 0, 0))

    d2.line([(MARGIN + 80, 190), (W - MARGIN - 80, 190)], fill=(0, 0, 0), width=4)
    d2.line([(MARGIN + 80, 198), (W - MARGIN - 80, 198)], fill=(0, 0, 0), width=2)

    # Portrait glyphs — outline-first dreadlock crown + simple face
    def T(x, y, ch, size, anchor="mm"):
        d2.text((x, y), ch, font=f(size), fill=(0, 0, 0), anchor=anchor)

    # Hair crown (rounded top outline)
    for i, ch in enumerate("OOOOOOOOOO"):
        T(cx - 225 + i * 50, 295, ch, 70)
    for i, ch in enumerate("CCCCCCCCCC"):
        T(cx - 210 + i * 47, 340, ch, 52)

    # Dreadlock columns framing the face (U silhouette)
    cols_l = [cx - 250, cx - 205, cx - 165]
    cols_r = [cx + 165, cx + 205, cx + 250]
    glyphs = list("S)}C{IJS)C{SJ)C")
    for col in cols_l:
        for i, ch in enumerate(glyphs):
            T(col, 375 + i * 38, ch, 58 if i % 2 == 0 else 44)
    for col in cols_r:
        for i, ch in enumerate(glyphs):
            # mirror-friendly glyphs
            ch2 = {"(": ")", ")": "(", "{": "}", "}": "{"}.get(ch, ch)
            T(col, 375 + i * 38, ch2, 58 if i % 2 == 0 else 44)

    # Hairline across forehead
    for i, ch in enumerate("()()()()()()"):
        T(cx - 155 + i * 28, 385, ch, 32)

    # Face — sparse icons only
    T(cx - 60, 455, "~", 44)
    T(cx + 60, 455, "~", 44)
    T(cx - 60, 510, "o", 52)
    T(cx + 60, 510, "o", 52)
    T(cx - 60, 505, ".", 20)
    T(cx + 60, 505, ".", 20)
    T(cx, 565, "v", 40)
    T(cx, 605, "=======", 24)
    T(cx, 645, "U", 84)
    T(cx, 710, "u", 30)

    # Shoulders as large parentheses (Wolverine-specimen logic)
    T(cx - 170, 830, "(", 240)
    T(cx + 170, 830, ")", 240)
    T(cx, 890, "O", 52)

    # Banner
    bar_y = 1120
    d2.rectangle([MARGIN + 80, bar_y, W - MARGIN - 80, bar_y + 56], fill=(0, 0, 0))
    d2.text((cx, bar_y + 28), "Century", font=f(36), fill=(255, 255, 255), anchor="mm")

    # History wrap
    words = HISTORY.split()
    lines, cur = [], ""
    body = f(16)
    for w in words:
        test = (cur + " " + w).strip()
        bbox = body.getbbox(test)
        if bbox and (bbox[2] - bbox[0]) > 900:
            lines.append(cur)
            cur = w
        else:
            cur = test
    if cur:
        lines.append(cur)
    for i, line in enumerate(lines):
        d2.text((cx, bar_y + 100 + i * 28), line, font=body, fill=(0, 0, 0), anchor="mm")

    OUT.mkdir(parents=True, exist_ok=True)
    d2.text  # noqa keep
    img2.save(PNG, "PNG")
    return img2


def main():
    assert FONT.exists(), FONT
    OUT.mkdir(parents=True, exist_ok=True)
    SVG.write_text(build_svg(), encoding="utf-8")
    render_png()
    print("Wrote", SVG)
    print("Wrote", PNG)


if __name__ == "__main__":
    main()
