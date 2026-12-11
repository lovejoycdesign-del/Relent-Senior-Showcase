"""
RELENT Senior Thesis Exhibition posters
24 x 36 in portrait, 300 DPI, 0.125 in bleed, CMYK print PDFs.

Reads existing poster art. Does not modify the original files.
"""

from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FINAL = os.path.dirname(ROOT)
PREVIEWS = os.path.join(FINAL, "Previews")
PRINTS = os.path.join(FINAL, "Print")
LINKS = os.path.join(ROOT, "Links")
FONTS = os.path.join(ROOT, "Fonts")

ASSETS = r"C:\Users\LJ Chirombo\.cursor\projects\c-Users-LJ-Chirombo-Development-Built-Different-Senior-Showcase\assets"
RELENT = r"C:\Users\LJ Chirombo\Development\RELENT Senior Showcase"

M900 = r"C:\Users\LJ Chirombo\AppData\Local\Microsoft\Windows\Fonts\Montserrat-normal-900.ttf"
M700 = r"C:\Users\LJ Chirombo\AppData\Local\Microsoft\Windows\Fonts\Montserrat-normal-700.ttf"
ALGER = r"C:\Windows\Fonts\ALGER.TTF"
B700 = os.path.join(FONTS, "LibreBodoni-Bold.ttf")
B700I = os.path.join(FONTS, "LibreBodoni-BoldItalic.ttf")
B400 = os.path.join(FONTS, "LibreBodoni-Regular.ttf")
B400I = os.path.join(FONTS, "LibreBodoni-Italic.ttf")
GEORGIA = r"C:\Windows\Fonts\georgia.ttf"

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BONE = (218, 200, 184)
BLOOD = (132, 32, 26)

PRAYER = (
    "“God, grant me the serenity",
    "to accept the things I cannot change,",
    "courage to change the things I can,",
    "and wisdom to know the difference.”",
)
PRAYER_PLAIN = (
    "God, grant me the serenity to accept",
    "the things I cannot change,",
    "courage to change the things I can,",
    "and wisdom to know the difference.",
)

DPI = 300
PAGE_W_IN = 24.25
PAGE_H_IN = 36.25
TRIM_W = 24.0
TRIM_H = 36.0
BLEED = 0.125
CONTENT_BOTTOM = 33.28
MARGIN = 1.28
COL = TRIM_W - MARGIN * 2

_FONTS: dict = {}


def get_font(path: str, size_px: float) -> ImageFont.FreeTypeFont:
    key = (path, round(size_px, 2))
    font = _FONTS.get(key)
    if font is None:
        font = ImageFont.truetype(path, max(1, size_px))
        _FONTS[key] = font
    return font


def text_width(font: ImageFont.FreeTypeFont, text: str, tracking: float) -> float:
    if not text:
        return 0.0
    if tracking == 0:
        return font.getlength(text)
    width = 0.0
    for i, ch in enumerate(text):
        width += font.getlength(ch)
        if i < len(text) - 1:
            width += tracking
    return width


def crop_alpha(im: Image.Image, pad: int = 2) -> Image.Image:
    arr = np.array(im)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 10)
    if len(xs) == 0:
        return im
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(im.width, int(xs.max()) + pad + 1)
    y1 = min(im.height, int(ys.max()) + pad + 1)
    return im.crop((x0, y0, x1, y1))


def trim_bands(im: Image.Image, min_gap_ratio: float = 0.018) -> Image.Image:
    """Keep the heaviest horizontal band so captions separate from a mark."""
    arr = np.array(im)
    alpha = arr[:, :, 3]
    row = (alpha > 14).sum(axis=1)
    ink_rows = np.where(row > max(6, im.width * 0.008))[0]
    if len(ink_rows) == 0:
        return im
    gap = max(2, int(im.height * min_gap_ratio))
    bands = []
    start = prev = int(ink_rows[0])
    for y in ink_rows[1:]:
        y = int(y)
        if y > prev + gap:
            bands.append((start, prev))
            start = y
        prev = y
    bands.append((start, prev))

    def weight(band):
        return int(row[band[0] : band[1] + 1].sum())

    best = max(bands, key=weight)
    y0 = max(0, best[0] - 1)
    y1 = min(im.height, best[1] + 2)
    return crop_alpha(im.crop((0, y0, im.width, y1)))


def frac_crop(im: Image.Image, box) -> Image.Image:
    w, h = im.size
    return im.crop(
        (
            int(box[0] * w),
            int(box[1] * h),
            int(box[2] * w),
            int(box[3] * h),
        )
    )


def key_black(im: Image.Image, cutoff: float = 18, feather: float = 28) -> Image.Image:
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    lum = arr.max(axis=2)
    alpha = np.clip((lum - cutoff) / feather, 0, 1)
    out = np.zeros((arr.shape[0], arr.shape[1], 4), np.uint8)
    out[:, :, :3] = np.clip(arr, 0, 255).astype(np.uint8)
    out[:, :, 3] = (alpha * 255).astype(np.uint8)
    return crop_alpha(Image.fromarray(out, "RGBA"))


def key_reink(im: Image.Image, color, cutoff: float = 15, feather: float = 24) -> Image.Image:
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    lum = arr.max(axis=2)
    alpha = np.clip((lum - cutoff) / feather, 0, 1)
    lit = lum > cutoff + 4
    peak = float(np.percentile(lum[lit], 92)) if np.any(lit) else 210.0
    shade = np.clip(lum / max(peak, 1.0), 0, 1)
    shade = 0.62 + 0.38 * shade
    out = np.zeros((arr.shape[0], arr.shape[1], 4), np.uint8)
    out[:, :, 0] = np.clip(color[0] * shade, 0, 255).astype(np.uint8)
    out[:, :, 1] = np.clip(color[1] * shade, 0, 255).astype(np.uint8)
    out[:, :, 2] = np.clip(color[2] * shade, 0, 255).astype(np.uint8)
    out[:, :, 3] = (alpha * 255).astype(np.uint8)
    return crop_alpha(Image.fromarray(out, "RGBA"))


def key_shapes(im: Image.Image, color) -> Image.Image:
    gray = np.asarray(im.convert("L")).astype(np.float32)
    alpha = np.clip((240 - gray) / 26.0, 0, 1)
    out = np.zeros((gray.shape[0], gray.shape[1], 4), np.uint8)
    out[:, :, 0] = color[0]
    out[:, :, 1] = color[1]
    out[:, :, 2] = color[2]
    out[:, :, 3] = (alpha * 255).astype(np.uint8)
    return crop_alpha(Image.fromarray(out, "RGBA"))


def steep(im: Image.Image, bias: float = 24, gain: float = 2.2) -> Image.Image:
    arr = np.array(im)
    alpha = arr[:, :, 3].astype(np.float32)
    alpha = np.clip((alpha - bias) * gain, 0, 255)
    arr[:, :, 3] = alpha.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def choke(im: Image.Image, minimum: int = 32) -> Image.Image:
    arr = np.array(im)
    alpha = arr[:, :, 3]
    alpha[alpha < minimum] = 0
    arr[:, :, 3] = alpha
    return crop_alpha(Image.fromarray(arr, "RGBA"))


def unsharp(im: Image.Image, radius: float, percent: int, threshold: int) -> Image.Image:
    rgb = im.convert("RGB").filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=threshold))
    out = rgb.convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def grit(im: Image.Image, amount: int, seed: int) -> Image.Image:
    rng = np.random.default_rng(seed)
    arr = np.array(im)
    rgb = arr[:, :, :3].astype(np.int16)
    noise = rng.integers(-amount, amount + 1, size=rgb.shape, dtype=np.int16)
    mask = arr[:, :, 3] > 24
    rgb[mask] = np.clip(rgb[mask] + noise[mask], 0, 255)
    arr[:, :, :3] = rgb.astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def upscale(im: Image.Image, width: int | None = None, height: int | None = None) -> Image.Image:
    if width is not None:
        scale = width / im.width
    else:
        scale = height / im.height
    if scale <= 1.02:
        return im
    cur = im
    remain = scale
    while remain > 2.05:
        cur = cur.resize((cur.width * 2, cur.height * 2), Image.Resampling.LANCZOS)
        remain /= 2
    nw = max(1, round(im.width * scale))
    nh = max(1, round(im.height * scale))
    return cur.resize((nw, nh), Image.Resampling.LANCZOS)


def recolor(im: Image.Image, color) -> Image.Image:
    arr = np.array(im)
    arr[:, :, 0] = color[0]
    arr[:, :, 1] = color[1]
    arr[:, :, 2] = color[2]
    return Image.fromarray(arr, "RGBA")


def load_rgb(path: str) -> Image.Image:
    return Image.open(path).convert("RGB")


def prepare_marks(preview: bool) -> dict:
    os.makedirs(LINKS, exist_ok=True)
    cap = 1500 if preview else 10_000

    def cached(name, full_w, full_h, builder, sharpen=None):
        suffix = "prev" if preview else "print"
        path = os.path.join(LINKS, f"{name}-{suffix}.png")
        if os.path.exists(path):
            return Image.open(path).convert("RGBA")
        im = builder()
        tw = min(full_w, cap) if full_w else None
        th = min(full_h, cap) if full_h else None
        if tw:
            im = upscale(im, width=tw)
        elif th:
            im = upscale(im, height=th)
        if sharpen:
            im = sharpen(im)
        im.save(path, "PNG")
        print(f"  mark {name} {im.size}")
        return im

    journey = load_rgb(os.path.join(ASSETS, "the-journey-2027.jpg"))
    standard = load_rgb(os.path.join(ASSETS, "relent-2027.jpg"))
    eclipse = load_rgb(os.path.join(ASSETS, "never-settling-eclipse.jpg"))
    century = load_rgb(os.path.join(RELENT, "images", "relent-type-poster.png"))
    graffiti_q = load_rgb(os.path.join(LINKS, "graffiti-question.jpg"))
    graffiti_f = load_rgb(os.path.join(LINKS, "graffiti-fist.jpg"))
    graffiti_w = load_rgb(os.path.join(LINKS, "graffiti-wall.jpg"))
    graffiti_src = load_rgb(os.path.join(LINKS, "graffiti-relent-source.jpg"))
    graffiti_qq_path = os.path.join(LINKS, "graffiti-qq.png")

    def photo(im, box, amount=7, seed=1):
        keyed = key_black(frac_crop(im, box), cutoff=14, feather=22)
        return grit(keyed, amount, seed)

    def graffiti_mark(name, src, width):
        return cached(
            name,
            width,
            None,
            lambda s=src: unsharp(s.convert("RGBA"), 1.2, 55, 2),
        )

    def load_qq():
        if os.path.exists(graffiti_qq_path):
            return Image.open(graffiti_qq_path).convert("RGBA")
        # Fallback: soft key from the question plate right side.
        return key_black(frac_crop(graffiti_q, (0.775, 0.385, 0.942, 0.575)), cutoff=28, feather=10)

    marks = {
        "graffiti_question": graffiti_mark("graffiti_question", graffiti_q, 2800 if preview else 5400),
        "graffiti_fist": graffiti_mark("graffiti_fist", graffiti_f, 2800 if preview else 5400),
        "graffiti_wall": graffiti_mark("graffiti_wall", graffiti_w, 2800 if preview else 5400),
        "graffiti_source": graffiti_mark("graffiti_source", graffiti_src, 2800 if preview else 5400),
        "graffiti_qq": cached(
            "graffiti_qq",
            1100 if preview else 2200,
            None,
            load_qq,
        ),
        "globe": cached(
            "globe",
            4800,
            None,
            lambda: key_reink(frac_crop(journey, (0.565, 0.02, 0.995, 0.99)), BONE),
            lambda im: choke(steep(im, bias=12, gain=1.5), 28),
        ),
        "ring": cached(
            "ring",
            4200,
            None,
            lambda: trim_bands(key_reink(frac_crop(standard, (0.55, 0.05, 0.995, 0.78)), BONE)),
            lambda im: choke(steep(im, bias=10, gain=1.35), 24),
        ),
        "eclipse": cached(
            "eclipse",
            5600,
            None,
            # Wider crop recovers more of the left wing; soft edges hide the hard cut.
            lambda: feather_edges(
                strip_red_line(photo(eclipse, (0.50, 0.0, 0.885, 1.0), 5, 6)),
                left=0.045,
                right=0.03,
                top=0.03,
                bottom=0.025,
            ),
            lambda im: unsharp(im, 1.5, 80, 2),
        ),
        "face": cached(
            "face",
            5200,
            None,
            lambda: key_black(
                frac_crop(
                    load_rgb(
                        r"C:\Users\LJ Chirombo\.cursor\projects\c-Users-LJ-Chirombo-Development-Built-Different-Senior-Showcase\assets\relent-face-serenity.jpg"
                    ),
                    (0.48, 0.0, 1.0, 1.0),
                ),
                cutoff=12,
                feather=18,
            ),
            lambda im: unsharp(im, 1.4, 70, 2),
        ),
        "skyline": cached(
            "skyline",
            5400,
            None,
            lambda: key_shapes(frac_crop(century, (0.118, 0.438, 0.890, 0.688)), BLACK),
            lambda im: choke(steep(im, bias=30, gain=2.8), 48),
        ),
    }
    return marks


def star_image(size: int, color, points: int = 8) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    cx = cy = size / 2
    outer = size * 0.48
    inner = size * 0.18
    coords = []
    for i in range(points * 2):
        ang = -np.pi / 2 + i * np.pi / points
        radius = outer if i % 2 == 0 else inner
        coords.append((cx + radius * np.cos(ang), cy + radius * np.sin(ang)))
    draw.polygon(coords, fill=color + (255,))
    return im


def globe_icon(size: int, color, stroke: int) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    m = stroke + 1
    draw.ellipse([m, m, size - m, size - m], outline=color + (255,), width=stroke)
    draw.ellipse([size * 0.30, m, size * 0.70, size - m], outline=color + (255,), width=stroke)
    draw.arc([m, size * 0.20, size - m, size * 0.46], 0, 360, fill=color + (255,), width=stroke)
    draw.arc([m, size * 0.54, size - m, size * 0.80], 0, 360, fill=color + (255,), width=stroke)
    draw.line([(size / 2, m), (size / 2, size - m)], fill=color + (255,), width=stroke)
    return im


def brush(length: int, thick: int, color) -> Image.Image:
    h = thick * 3
    im = Image.new("RGBA", (length, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    mid = h / 2
    pts = [
        (0, mid),
        (length * 0.06, mid - thick * 0.25),
        (length * 0.45, mid - thick * 0.55),
        (length * 0.78, mid - thick * 0.15),
        (length * 0.98, mid + thick * 0.05),
        (length, mid + thick * 0.15),
        (length * 0.82, mid + thick * 0.48),
        (length * 0.40, mid + thick * 0.42),
        (length * 0.08, mid + thick * 0.2),
    ]
    draw.polygon(pts, fill=color + (255,))
    return im


class Board:
    def __init__(self, scale: float, bg):
        self.scale = scale
        self.dpi = DPI * scale
        self.bleed = BLEED * self.dpi
        self.w = int(round(PAGE_W_IN * self.dpi))
        self.h = int(round(PAGE_H_IN * self.dpi))
        self.bg = bg
        self.im = Image.new("RGBA", (self.w, self.h), bg + (255,))
        self.draw = ImageDraw.Draw(self.im)
        self.star = star_image(900, BONE)
        self.star_black = star_image(900, BLACK)
        self.star_white = star_image(900, WHITE)

    def X(self, inches: float) -> float:
        return self.bleed + inches * self.dpi

    def Y(self, inches: float) -> float:
        return self.bleed + inches * self.dpi

    def P(self, inches: float) -> float:
        return inches * self.dpi

    def pt(self, points: float) -> float:
        return points * self.dpi / 72.0

    def fit_pt(self, font_path, text, max_width_in, max_pt, tracking_em) -> float:
        max_w = self.P(max_width_in)
        lo, hi = 6.0, max_pt
        best = lo
        for _ in range(22):
            mid = (lo + hi) / 2
            font = get_font(font_path, self.pt(mid))
            tracking = self.pt(mid) * tracking_em
            if text_width(font, text, tracking) <= max_w:
                best = mid
                lo = mid
            else:
                hi = mid
        return best

    def text(self, y, content, font_path, points, fill, tracking=0.0, align="left", left=MARGIN, width=COL, fit=None):
        if fit:
            points = self.fit_pt(font_path, content, fit, points, tracking)
        size = self.pt(points)
        font = get_font(font_path, size)
        track = size * tracking
        sample = content if content.strip() else "H"
        _l, top, _r, bottom = font.getbbox(sample, anchor="ls")
        baseline = y + (-top) / self.dpi
        tw = text_width(font, content, track)
        if align == "center":
            x = self.X(left) + (self.P(width) - tw) / 2
        elif align == "right":
            x = self.X(left + width) - tw
        else:
            x = self.X(left)
        cursor = x
        ypx = self.Y(baseline)
        if track == 0:
            self.draw.text((cursor, ypx), content, font=font, fill=fill + (255,), anchor="ls")
        else:
            for ch in content:
                self.draw.text((cursor, ypx), ch, font=font, fill=fill + (255,), anchor="ls")
                cursor += font.getlength(ch) + track
        return y + (bottom - top) / self.dpi

    def lines(self, y, rows, font_path, points, fill, tracking=0.0, align="left", left=MARGIN, width=COL, gap=0.08, fit=None, fit_all=False):
        if fit_all:
            points = min(self.fit_pt(font_path, row, fit or width, points, tracking) for row in rows)
        for row in rows:
            y = self.text(y, row, font_path, points, fill, tracking, align, left, width, None if fit_all else fit)
            y += gap
        return y

    def rule(self, y, x_in, w_in, fill, weight=1.5):
        thick = max(1, self.pt(weight))
        self.draw.rectangle(
            [self.X(x_in), self.Y(y), self.X(x_in + w_in), self.Y(y) + thick],
            fill=fill + (255,),
        )
        return y + thick / self.dpi

    def year_lockup(self, y, fill, year="2027", rule_w=1.7, points=16, tracking=0.22, align="center", left=MARGIN):
        size = self.pt(points)
        font = get_font(M700, size)
        track = size * tracking
        tw = text_width(font, year, track)
        gap = self.P(0.22)
        rules = self.P(rule_w)
        total = rules + gap + tw + gap + rules
        if align == "left":
            x = self.X(left)
        else:
            x = self.X(TRIM_W / 2) - total / 2
        _l, top, _r, bottom = font.getbbox(year, anchor="ls")
        ink_h = bottom - top
        baseline = y + (-top) / self.dpi
        mid = self.Y(y) + ink_h / 2
        thick = max(1, self.pt(1.35))
        self.draw.rectangle([x, mid - thick / 2, x + rules, mid + thick / 2], fill=fill + (255,))
        self.draw.rectangle(
            [x + rules + gap + tw + gap, mid - thick / 2, x + total, mid + thick / 2],
            fill=fill + (255,),
        )
        cursor = x + rules + gap
        for ch in year:
            self.draw.text((cursor, self.Y(baseline)), ch, font=font, fill=fill + (255,), anchor="ls")
            cursor += font.getlength(ch) + track
        return y + ink_h / self.dpi

    def paste(self, im, x_in, y_in, w_in=None, h_in=None):
        aspect = im.height / im.width
        if w_in is None:
            w_in = h_in / aspect
        if h_in is None:
            h_in = w_in * aspect
        pw = max(1, int(round(self.P(w_in))))
        ph = max(1, int(round(self.P(h_in))))
        resized = im.resize((pw, ph), Image.Resampling.LANCZOS)
        self.im.alpha_composite(resized, (int(round(self.X(x_in))), int(round(self.Y(y_in)))))
        return w_in, h_in

    def cover(self, im, x_in=-BLEED, y_in=-BLEED, w_in=None, h_in=None):
        """Fill a rectangle, cropping the image to cover without stretch."""
        if w_in is None:
            w_in = PAGE_W_IN
        if h_in is None:
            h_in = PAGE_H_IN
        pw = max(1, int(round(self.P(w_in))))
        ph = max(1, int(round(self.P(h_in))))
        src = im.convert("RGBA")
        scale = max(pw / src.width, ph / src.height)
        nw = max(1, int(round(src.width * scale)))
        nh = max(1, int(round(src.height * scale)))
        scaled = src.resize((nw, nh), Image.Resampling.LANCZOS)
        x0 = max(0, (nw - pw) // 2)
        y0 = max(0, (nh - ph) // 2)
        cropped = scaled.crop((x0, y0, x0 + pw, y0 + ph))
        self.im.alpha_composite(cropped, (int(round(self.X(x_in))), int(round(self.Y(y_in)))))

    def veil(self, y_in, h_in, top_alpha=210, bottom_alpha=40, reverse=False):
        """Dark gradient band so type stays readable over graffiti."""
        ph = max(1, int(round(self.P(h_in))))
        pw = self.w
        band = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        px = band.load()
        for row in range(ph):
            t = row / max(1, ph - 1)
            if reverse:
                a = int(bottom_alpha + (top_alpha - bottom_alpha) * t)
            else:
                a = int(top_alpha + (bottom_alpha - top_alpha) * t)
            for col in range(pw):
                px[col, row] = (0, 0, 0, a)
        self.im.alpha_composite(band, (0, int(round(self.Y(y_in)))))

    def facts_block(self, y, fill=BONE, accent=BLOOD):
        for label, value in (
            ("DATE", "Spring 2027"),
            ("TIME", "5:00 PM"),
            ("LOCATION", "14000 Jericho Park Rd, Bowie, MD 20715"),
        ):
            y = self.text(y, label, M700, 16, accent, tracking=0.22, align="left")
            y += 0.03
            y = self.text(y, value, M700, 28, fill, tracking=0.03, align="left", fit=COL)
            y += 0.12
        return y

    def place(self, im, y, bottom, max_w, align="center", left=MARGIN, col=COL, v_bias=0.42, x_bias=0.0):
        aspect = im.height / im.width
        avail = max(0.2, bottom - y)
        w = min(max_w, col)
        h = w * aspect
        if h > avail:
            h = avail
            w = h / aspect
        extra = avail - h
        y = y + extra * v_bias
        if align == "center":
            x = left + (col - w) / 2
        elif align == "right":
            x = left + col - w
        else:
            x = left
        x += x_bias
        self.paste(im, x, y, w, h)
        return y + h

    def icon(self, im, y, size_in, align="center", left=MARGIN, col=COL, fill_gap=0.0):
        if align == "center":
            x = left + (col - size_in) / 2
        elif align == "right":
            x = left + col - size_in
        else:
            x = left
        self.paste(im, x, y, size_in, size_in * im.height / im.width)
        return y + size_in * im.height / im.width + fill_gap

    def footer(self, fill, credit=True):
        y = 33.22
        self.rule(y, (TRIM_W - 5.4) / 2, 5.4, fill, weight=2.0)
        y = 33.52
        y = self.text(y, "Created by: Lovejoy Visuals", M700, 26, fill, tracking=0.04, align="center")
        y += 0.16
        self.text(
            y,
            "BOWIE STATE UNIVERSITY  ·  SPRING 2027",
            M700,
            24,
            fill,
            tracking=0.08,
            align="center",
        )

    def year_star(self, y, fill, star, align="left", left=MARGIN, col=COL, points=18, label="2027"):
        size = self.pt(points)
        font = get_font(M700, size)
        track = size * 0.14
        tw = text_width(font, label, track)
        star_in = max(0.48, points / 56)
        star_s = self.P(star_in)
        gap = self.P(0.18)
        total = tw + gap + star_s
        if align == "center":
            x = self.X(left) + (self.P(col) - total) / 2
        elif align == "right":
            x = self.X(left + col) - total
        else:
            x = self.X(left)
        _l, top, _r, bottom = font.getbbox(label, anchor="ls")
        baseline = y + (-top) / self.dpi
        cursor = x
        for ch in label:
            self.draw.text((cursor, self.Y(baseline)), ch, font=font, fill=fill + (255,), anchor="ls")
            cursor += font.getlength(ch) + track
        ink_h = (bottom - top) / self.dpi
        self.paste(star, (cursor + gap - self.bleed) / self.dpi, y + ink_h / 2 - star_in / 2, star_in)
        return y + ink_h

    def vertical(self, text, x_right, y_top, y_bot, font_path, points, fill, tracking=0.18):
        size = self.pt(points)
        font = get_font(font_path, size)
        track = size * tracking
        tw = text_width(font, text, track)
        _l, top, _r, bottom = font.getbbox(text, anchor="ls")
        th = bottom - top + 4
        plate = Image.new("RGBA", (int(tw) + 8, int(th) + 8), (0, 0, 0, 0))
        draw = ImageDraw.Draw(plate)
        cursor = 4
        for ch in text:
            draw.text((cursor, 4 - top), ch, font=font, fill=fill + (255,), anchor="ls")
            cursor += font.getlength(ch) + track
        rot = plate.rotate(-90, expand=True, resample=Image.Resampling.BICUBIC)
        avail = y_bot - y_top
        h_in = rot.height / self.dpi
        w_in = rot.width / self.dpi
        if h_in > avail:
            scale = avail / h_in
            h_in *= scale
            w_in *= scale
        y = y_top + (avail - h_in) / 2
        x = x_right - w_in
        self.paste(rot, x, y, w_in, h_in)


def poster_century(marks, negative: bool, scale: float) -> Board:
    bg = BLACK if negative else WHITE
    ink = WHITE if negative else BLACK
    sky = recolor(marks["skyline"], ink)
    b = Board(scale, bg)
    y = 1.05
    y = b.text(y, "RELENT", B700, 200, ink, tracking=0.0, align="center", fit=18.6)
    word_w = 18.6
    size = b.pt(b.fit_pt(B700, "RELENT", 18.6, 200, 0.0))
    font = get_font(B700, size)
    word_w = text_width(font, "RELENT", 0) / b.dpi
    y += 0.22
    x = (TRIM_W - word_w) / 2
    b.rule(y, x, word_w, ink, 3.2)
    b.rule(y + 0.11, x, word_w, ink, 3.2)
    y += 0.36
    century_pt = 46
    # Track CENTURY out to the rule width.
    base = get_font(B400, b.pt(century_pt))
    natural = text_width(base, "CENTURY", 0)
    gaps = len("CENTURY") - 1
    target = b.P(word_w * 0.78)
    tracking_px = max(0, (target - natural) / gaps)
    tracking_em = tracking_px / b.pt(century_pt)
    y = b.text(y, "CENTURY", B400, century_pt, ink, tracking=tracking_em, align="center")
    y += 0.15

    y0, y1 = 7.15, 30.4
    letters_l = list("ABCDEFGHIJKLM")
    letters_r = list("NOPQRSTUVWXYZ")
    letter_pt = 54
    lf = get_font(B400, b.pt(letter_pt))
    for i, ch in enumerate(letters_l):
        ly = y0 + (y1 - y0) * i / 12
        b.text(ly, ch, B400, letter_pt, ink, align="left", left=0.55, width=1.7)
    for i, ch in enumerate(letters_r):
        ly = y0 + (y1 - y0) * i / 12
        b.text(ly, ch, B400, letter_pt, ink, align="right", left=TRIM_W - 2.25, width=1.7)

    # Letter I sits at index 8. Park the skyline baseline there.
    y_i = y0 + (y1 - y0) * 8 / 12
    sky_w = min(14.4, 5400 / DPI)
    sky_h = sky_w * sky.height / sky.width
    sky_top = y_i - sky_h
    b.paste(sky, (TRIM_W - sky_w) / 2, sky_top, sky_w, sky_h)

    prayer_top = y_i + 0.42
    prayer_y = b.lines(
        prayer_top,
        PRAYER_PLAIN,
        B400,
        40,
        ink,
        align="center",
        gap=0.16,
        left=4.6,
        width=14.8,
    )
    b.text(prayer_y + 0.18, "Amen", B400I, 32, ink, align="center")
    b.footer(ink, credit=True)
    return b


def poster_face(marks, scale: float) -> Board:
    b = Board(scale, BLACK)
    y = 1.18
    y = b.text(y, "Created by: Lovejoy Visuals", M700, 16, BONE, tracking=0.06, align="left")
    y += 0.28
    word = marks["word"]
    max_w = min(20.6, 5600 / DPI)
    max_h = 6.9
    w = max_w
    h = w * word.height / word.width
    if h > max_h:
        h = max_h
        w = h * word.width / word.height
    b.paste(word, MARGIN, y, w, h)
    y += h + 0.28
    y = b.rule(y, MARGIN, 3.1, BONE, 1.2)
    y += 0.28
    y = b.lines(y, PRAYER, GEORGIA, 23, BONE, align="left", gap=0.09, width=16.5)
    y += 0.15
    b.year_star(y, BONE, b.star, align="left", points=16, label="MMXXIV")
    y += 0.62
    b.place(marks["face"], y, CONTENT_BOTTOM, max_w=18.4, v_bias=0.42)
    b.footer(BONE, credit=False)
    return b


def poster_standard(marks, scale: float) -> Board:
    b = Board(scale, BLACK)
    y = 1.05
    y = b.text(y, "Created by: Lovejoy Visuals", M700, 28, BONE, tracking=0.06, align="center")
    y += 0.32
    y = b.text(y, "RELENT", M900, 230, BONE, tracking=-0.02, align="center", fit=20.4)
    y += 0.32
    y = b.year_lockup(y, BONE, rule_w=2.15, points=36)
    y += 0.32
    y = b.text(y, "MORE THAN CLOTHES", M700, 44, BONE, tracking=0.08, align="center")
    y += 0.16
    y = b.text(y, "ITS A MOVEMENT", M700, 44, BONE, tracking=0.06, align="center")
    y += 0.32
    ring_bottom = b.place(marks["ring"], y, 30.55, max_w=11.4, v_bias=0.18)
    y = ring_bottom + 0.28
    y = b.text(y, "RELENT", M700, 36, BONE, tracking=0.28, align="center")
    y += 0.22
    b.icon(b.star, y, 0.62, align="center")
    b.footer(BONE, credit=False)
    return b


def poster_globe(marks, scale: float) -> Board:
    b = Board(scale, BLACK)
    y = 1.15
    y = b.text(y, "RELENT", M700, 64, BONE, tracking=0.2, align="center")
    y += 0.42
    y = b.lines(y, PRAYER, GEORGIA, 52, BONE, align="center", gap=0.22, left=1.7, width=20.6)
    y += 0.22
    y = b.text(y, "Created by: Lovejoy Visuals", M700, 28, BONE, tracking=0.04, align="center")
    y += 0.36
    globe_bottom = b.place(marks["globe"], y, 31.55, max_w=14.2, v_bias=0.35)
    b.year_star(globe_bottom + 0.22, BONE, b.star, align="center", points=32)
    b.footer(BONE, credit=False)
    return b


def poster_built(marks, scale: float) -> Board:
    b = Board(scale, BLACK)
    y = 1.20
    y = b.text(y, "RELENT", M700, 16, BONE, tracking=0.42, align="left")
    y += 0.22
    y = b.lines(
        y,
        ("BUILT", "DIFFERENT"),
        M900,
        210,
        BONE,
        tracking=-0.02,
        align="left",
        gap=0.04,
        fit=COL,
        fit_all=True,
    )
    y += 0.16
    y = b.year_lockup(y, BONE, rule_w=1.15, points=15, align="left")
    y += 0.22
    y = b.text(y, "MORE THAN CLOTHES.", M700, 16, BONE, tracking=0.16, align="left")
    y += 0.06
    y = b.text(y, "IT’S A STANDARD.", M700, 16, BONE, tracking=0.14, align="left")
    y += 0.28
    b.place(marks["bd"], y, CONTENT_BOTTOM, max_w=15.2, v_bias=0.5)
    b.footer(BONE, credit=True)
    return b


def poster_standard_line(marks, scale: float) -> Board:
    b = Board(scale, BLACK)
    y = 1.20
    y = b.text(y, "RELENT", M700, 15, BONE, tracking=0.42, align="left")
    y += 0.12
    y = b.text(y, "BUILT DIFFERENT", M700, 18, BONE, tracking=0.28, align="left")
    y += 0.24
    y = b.lines(
        y,
        ("IT’S A", "STANDARD."),
        M900,
        220,
        BONE,
        tracking=-0.025,
        align="left",
        gap=0.03,
        fit=COL,
        fit_all=True,
    )
    y += 0.18
    y = b.year_lockup(y, BONE, rule_w=1.15, points=15, align="left")
    y += 0.22
    y = b.text(y, "MORE THAN CLOTHES.", M700, 16, BONE, tracking=0.16, align="left")
    y += 0.30
    b.place(marks["bd"], y, CONTENT_BOTTOM, max_w=15.2, v_bias=0.5)
    b.footer(BONE, credit=True)
    return b


def poster_journey(marks, scale: float) -> Board:
    b = Board(scale, BLACK)
    y = 1.18
    y = b.text(y, "RELENT", M700, 15, BONE, tracking=0.42, align="left")
    y += 0.12
    y = b.text(y, "FOREVER SEARCHING.", M700, 18, BONE, tracking=0.16, align="left")
    y += 0.22
    y = b.lines(
        y,
        ("THE JOURNEY", "IS", "ENDLESS."),
        M900,
        168,
        BONE,
        tracking=-0.02,
        align="left",
        gap=0.03,
        fit=COL,
        fit_all=True,
    )
    y += 0.16
    y = b.rule(y, MARGIN, 2.4, BONE, 1.35)
    y += 0.18
    y = b.text(y, "BUT SO IS THE POTENTIAL.", M700, 16, BONE, tracking=0.08, align="left")
    y += 0.28
    b.place(marks["globe"], y, CONTENT_BOTTOM, max_w=16.0, v_bias=0.32)
    b.footer(BONE, credit=True)
    return b


def poster_legacy(marks, scale: float) -> Board:
    b = Board(scale, BLACK)
    y = 1.16
    y = b.text(y, "RELENT", M700, 15, BONE, tracking=0.42, align="left")
    y += 0.10
    y = b.text(y, "FOREVER SEARCHING.", M700, 18, BONE, tracking=0.14, align="left")
    y += 0.18
    y = b.lines(
        y,
        ("DISCIPLINE", "PURPOSE", "GROWTH", "LEGACY"),
        M900,
        132,
        BONE,
        tracking=-0.02,
        align="left",
        gap=0.045,
        fit=COL,
        fit_all=True,
    )
    y += 0.12
    stroke = brush(1400, 70, BLOOD)
    b.paste(stroke, MARGIN, y - 0.02, 2.7)
    y += 0.38
    y = b.lines(
        y,
        ("THE JOURNEY IS ENDLESS,", "BUT SO IS THE POTENTIAL."),
        M700,
        15,
        BONE,
        tracking=0.06,
        align="left",
        gap=0.06,
    )
    y += 0.22
    b.place(marks["legacy"], y, CONTENT_BOTTOM, max_w=14.6, v_bias=0.4)
    b.footer(BONE, credit=True)
    return b


def poster_discipline(marks, scale: float) -> Board:
    b = Board(scale, BLACK)
    y = 1.16
    y = b.text(y, "RELENT", M700, 15, BONE, tracking=0.42, align="left")
    y += 0.10
    y = b.text(y, "FOREVER SEARCHING.", M700, 18, BONE, tracking=0.14, align="left")
    y += 0.16
    y = b.lines(
        y,
        ("NEVER", "SETTLING."),
        M900,
        168,
        BONE,
        tracking=-0.02,
        align="left",
        gap=0.02,
        fit=COL,
        fit_all=True,
    )
    y += 0.10
    y = b.lines(
        y,
        ("DISCIPLINE", "PURPOSE", "GROWTH", "LEGACY"),
        M900,
        92,
        BONE,
        tracking=-0.015,
        align="left",
        gap=0.04,
        fit=COL,
        fit_all=True,
    )
    y += 0.10
    stroke = brush(1200, 64, BLOOD)
    b.paste(stroke, MARGIN, y, 2.45)
    y += 0.36
    y = b.lines(
        y,
        ("THE JOURNEY IS ENDLESS,", "BUT SO IS THE POTENTIAL."),
        M700,
        16,
        BONE,
        tracking=0.05,
        align="left",
        gap=0.06,
    )
    y += 0.18
    b.year_star(y, BONE, b.star, align="left", points=16)
    y += 0.55
    b.place(marks["column"], y, 32.45, max_w=6.2, v_bias=0.22)
    b.footer(BONE, credit=True)
    return b


def poster_never(marks, scale: float) -> Board:
    b = Board(scale, BLACK)
    y = 1.16
    y = b.text(y, "RELENT", M700, 15, BONE, tracking=0.42, align="left")
    y += 0.10
    y = b.text(y, "FOREVER SEARCHING.", M700, 18, BONE, tracking=0.14, align="left")
    y += 0.18
    y = b.lines(
        y,
        ("NEVER", "SETTLING."),
        M900,
        188,
        BONE,
        tracking=-0.02,
        align="left",
        gap=0.02,
        fit=COL,
        fit_all=True,
    )
    y += 0.14
    y = b.rule(y, MARGIN, 2.5, BONE, 1.3)
    y += 0.18
    y = b.lines(
        y,
        ("THE JOURNEY IS ENDLESS,", "BUT SO IS THE POTENTIAL."),
        M700,
        16,
        BONE,
        tracking=0.05,
        align="left",
        gap=0.06,
    )
    y += 0.20
    b.year_star(y, BONE, b.star, align="left", points=16)
    y += 0.58
    b.place(marks["nsface"], y, CONTENT_BOTTOM, max_w=17.2, v_bias=0.38)
    b.footer(BONE, credit=True)
    return b


def feather_edges(im: Image.Image, left=0.07, right=0.04, top=0.05, bottom=0.03) -> Image.Image:
    """Soften hard crop edges so clipped wing tips dissolve into the black field."""
    arr = np.array(im.convert("RGBA")).astype(np.float32)
    h, w = arr.shape[:2]
    fx = np.ones(w, np.float32)
    fy = np.ones(h, np.float32)
    lw = max(2, int(round(w * left)))
    rw = max(2, int(round(w * right)))
    tw = max(2, int(round(h * top)))
    bw = max(2, int(round(h * bottom)))
    fx[:lw] = np.linspace(0.0, 1.0, lw)
    if rw > 0:
        fx[-rw:] = np.linspace(1.0, 0.0, rw)
    fy[:tw] = np.linspace(0.0, 1.0, tw)
    if bw > 0:
        fy[-bw:] = np.linspace(1.0, 0.0, bw)
    fade = np.outer(fy, fx)
    arr[:, :, 3] *= fade
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def strip_red_line(im: Image.Image) -> Image.Image:
    """Lift only the thin red stroke. Do not heal the eclipse glitch art around it."""
    arr = np.array(im.convert("RGBA"))
    rgb = arr[:, :, :3].astype(np.int16)
    alpha = arr[:, :, 3].astype(np.int16)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    # True red ink only — leave bone glitch strips alone.
    red = (r > g + 28) & (r > b + 28) & (alpha > 20) & (g < 90) & (b < 90) & (r > 55)
    cols = red.sum(axis=0)
    if int(cols.max()) < 20:
        return im
    peak = int(np.argmax(cols))
    thresh = max(8, int(cols[peak] * 0.08))
    x0 = x1 = peak
    while x0 > 0 and cols[x0 - 1] > thresh:
        x0 -= 1
    while x1 < cols.size - 1 and cols[x1 + 1] > thresh:
        x1 += 1
    x0 = max(0, x0 - 2)
    x1 = min(cols.size - 1, x1 + 2)
    clear = np.zeros(red.shape, dtype=bool)
    clear[:, x0 : x1 + 1] = red[:, x0 : x1 + 1]
    out = arr.copy()
    height, width = clear.shape
    ys, xs = np.where(clear)
    for y, x in zip(ys.tolist(), xs.tolist()):
        left = x - 1
        while left >= 0 and clear[y, left]:
            left -= 1
        right = x + 1
        while right < width and clear[y, right]:
            right += 1
        if left >= 0 and right < width:
            choose = left if (x - left) <= (right - x) else right
        elif left >= 0:
            choose = left
        elif right < width:
            choose = right
        else:
            continue
        out[y, x] = arr[y, choose]
    return Image.fromarray(out, "RGBA")


def poster_eclipse(marks, scale: float) -> Board:
    b = Board(scale, BLACK)
    # Compact centered masthead so the eclipse piece can own the sheet.
    y = 0.92
    y = b.text(y, "RELENT", ALGER, 132, BONE, align="center", fit=COL)
    y += 0.18
    y = b.lines(
        y,
        PRAYER,
        B700I,
        30,
        BONE,
        align="center",
        gap=0.08,
        left=MARGIN,
        width=COL,
        fit=COL,
        fit_all=True,
    )
    y += 0.12
    rule_w = 3.4
    b.rule(y, (TRIM_W - rule_w) / 2, rule_w, BONE, 1.8)
    y += 0.16
    y = b.text(
        y,
        "THE JOURNEY IS ENDLESS, BUT SO IS THE POTENTIAL.",
        M700,
        22,
        BONE,
        tracking=0.06,
        align="center",
        fit=COL,
    )
    y += 0.28
    art_bottom = 32.35
    # Full-width piece: wings reach the poster field instead of sitting in a cut box.
    b.place(marks["eclipse"], y, art_bottom, max_w=21.4, align="center", v_bias=0.08, x_bias=0.35)
    b.footer(BONE, credit=True)
    return b


def poster_face_gallery(marks, scale: float) -> Board:
    """Face_Poster. The hoodie chest print, lifted the way Eclipse lifts the back graphic."""
    b = Board(scale, BLACK)
    y = 1.08
    y = b.text(y, "RELENT", ALGER, 156, BONE, align="left", fit=COL)
    y += 0.20
    y = b.rule(y, MARGIN, 3.4, BLOOD, 2.6)
    y += 0.34
    y = b.lines(
        y,
        PRAYER,
        B700I,
        34,
        BONE,
        align="left",
        gap=0.10,
        width=15.2,
    )
    y += 0.28
    face_bottom = 28.55
    b.place(marks["face"], y, face_bottom, max_w=21.2, align="center", v_bias=0.35)
    y = 30.05
    for label, value in (
        ("DATE", "Spring 2027"),
        ("TIME", "5:00 PM"),
        ("LOCATION", "14000 Jericho Park Rd, Bowie, MD 20715"),
    ):
        y = b.text(y, label, M700, 12, BLOOD, tracking=0.22, align="left")
        y += 0.02
        y = b.text(y, value, M700, 18, BONE, tracking=0.03, align="left", fit=COL)
        y += 0.08
    b.footer(BONE, credit=True)
    return b


def poster_graffiti_question(marks, scale: float) -> Board:
    """Graffiti RELENT? wall piece as a full-bleed exhibition poster."""
    b = Board(scale, BLACK)
    b.cover(marks["graffiti_question"])
    b.veil(28.4, 8.0, top_alpha=20, bottom_alpha=235, reverse=True)
    y = 29.15
    y = b.text(y, "NEVER SETTLING.", M900, 42, BONE, tracking=0.04, align="center", fit=COL)
    y += 0.18
    b.facts_block(y)
    b.footer(BONE, credit=True)
    return b


def _paste_graffiti_qq(b: Board, marks):
    """Pin double ¿? after cover so cover-crop cannot hide them."""
    qq = marks.get("graffiti_qq")
    if qq is None:
        return
    # Just past the T, in open drip space above the prayer veil.
    b.paste(qq, 16.55, 12.35, w_in=5.35)


def poster_graffiti_fist(marks, scale: float) -> Board:
    """Fist + ¿? on the wall plate, matching Graffiti Wall type style."""
    b = Board(scale, BLACK)
    b.cover(marks["graffiti_fist"])
    _paste_graffiti_qq(b, marks)
    b.veil(24.6, 12.0, top_alpha=10, bottom_alpha=240, reverse=True)
    y = 25.15
    y = b.lines(y, PRAYER, B700I, 30, BONE, align="center", gap=0.12, left=2.2, width=19.6)
    y += 0.22
    b.rule(y, (TRIM_W - 3.0) / 2, 3.0, BLOOD, 2.0)
    y += 0.22
    b.facts_block(y)
    b.footer(BONE, credit=True)
    return b


def poster_graffiti_wall(marks, scale: float) -> Board:
    """Wall tag with the Serenity Prayer and exhibition line."""
    b = Board(scale, BLACK)
    b.cover(marks["graffiti_wall"])
    _paste_graffiti_qq(b, marks)
    b.veil(24.6, 12.0, top_alpha=10, bottom_alpha=240, reverse=True)
    y = 25.15
    y = b.lines(y, PRAYER, B700I, 30, BONE, align="center", gap=0.12, left=2.2, width=19.6)
    y += 0.22
    b.rule(y, (TRIM_W - 3.0) / 2, 3.0, BLOOD, 2.0)
    y += 0.22
    b.facts_block(y)
    b.footer(BONE, credit=True)
    return b


def poster_graffiti_source(marks, scale: float) -> Board:
    """Lovejoy's original graffiti piece, shown complete on the tall sheet."""
    b = Board(scale, BLACK)
    art = marks["graffiti_source"]
    # Keep the full landscape tag intact; do not crop the fist or globe away.
    art_w = 21.4
    art_h = art_w * art.height / art.width
    art_y = 2.4
    b.paste(art, (TRIM_W - art_w) / 2, art_y, art_w, art_h)
    y = art_y + art_h + 0.42
    y = b.text(y, "MORE THAN CLOTHES.  IT’S A STANDARD.", M700, 28, BONE, tracking=0.05, align="center", fit=COL)
    y += 0.22
    b.facts_block(y)
    b.footer(BONE, credit=True)
    return b


POSTERS = [
    ("01_Century_Negative", "RELENT Century — Negative", lambda m, s: poster_century(m, True, s)),
    ("02_Century_Positive", "RELENT Century — Positive", lambda m, s: poster_century(m, False, s)),
    ("04_The_Standard", "RELENT — The Standard", poster_standard),
    ("05_Serenity_Globe", "RELENT Serenity — Globe", poster_globe),
    ("12_Eclipse", "RELENT — Eclipse", poster_eclipse),
    ("Face_Poster", "RELENT — Face Poster", poster_face_gallery),
    ("13_Graffiti_Question", "RELENT — Graffiti Question", poster_graffiti_question),
    ("14_Graffiti_Fist", "RELENT — Graffiti Fist", poster_graffiti_fist),
    ("15_Graffiti_Wall", "RELENT — Graffiti Wall", poster_graffiti_wall),
    ("16_Graffiti_Source", "RELENT — Graffiti Source", poster_graffiti_source),
]


def save_preview(board: Board, name: str):
    os.makedirs(PREVIEWS, exist_ok=True)
    rgb = board.im.convert("RGB")
    path = os.path.join(PREVIEWS, f"{name}.jpg")
    rgb.save(path, "JPEG", quality=88, subsampling=0)
    return path


def to_cmyk(im: Image.Image) -> Image.Image:
    rgb = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    k = 1.0 - np.max(rgb, axis=2)
    c = np.zeros_like(k)
    m = np.zeros_like(k)
    y = np.zeros_like(k)
    safe = k < 0.999
    denom = np.maximum(1.0 - k, 1e-6)
    c[safe] = (1.0 - rgb[:, :, 0][safe] - k[safe]) / denom[safe]
    m[safe] = (1.0 - rgb[:, :, 1][safe] - k[safe]) / denom[safe]
    y[safe] = (1.0 - rgb[:, :, 2][safe] - k[safe]) / denom[safe]
    out = np.clip(np.stack([c, m, y, k], axis=2), 0, 1)
    return Image.fromarray((out * 255.0 + 0.5).astype(np.uint8), "CMYK")


def save_pdf(board: Board, name: str, title: str):
    from reportlab.pdfgen import canvas as pdfcanvas
    from reportlab.lib.units import inch
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import RectangleObject, NameObject, NumberObject

    os.makedirs(PRINTS, exist_ok=True)
    cmyk = to_cmyk(board.im)
    jpg = os.path.join(PRINTS, f"{name}._cmyk.jpg")
    pdf_path = os.path.join(PRINTS, f"{name}.pdf")
    cmyk.save(jpg, "JPEG", quality=88, subsampling=0, optimize=True)
    width = PAGE_W_IN * inch
    height = PAGE_H_IN * inch
    c = pdfcanvas.Canvas(pdf_path, pagesize=(width, height))
    c.setTitle(title)
    c.setAuthor("Lovejoy Visuals")
    c.setSubject("RELENT Senior Thesis Exhibition, 24 × 36 in portrait, 300 DPI, CMYK, 0.125 in bleed")
    c.drawImage(jpg, 0, 0, width, height, preserveAspectRatio=False, mask="auto")
    c.showPage()
    c.save()
    os.remove(jpg)

    bleed = BLEED * inch
    try:
        reader = PdfReader(pdf_path, strict=False)
        page = reader.pages[0]
        media = page.mediabox
        trim = RectangleObject([bleed, bleed, float(media.width) - bleed, float(media.height) - bleed])
        page.trimbox = trim
        page.artbox = trim
        page.bleedbox = media
        page.cropbox = media
        writer = PdfWriter()
        writer.add_page(page)
        writer.add_metadata(
            {
                "/Title": title,
                "/Author": "Lovejoy Visuals",
                "/Subject": "24 x 36 in portrait, 300 DPI, CMYK, 0.125 in bleed",
            }
        )
        with open(pdf_path, "wb") as handle:
            writer.write(handle)
    except Exception as err:
        # ReportLab page already includes the 0.125 in bleed. TrimBox rewrite is best-effort.
        print(f"  trimbox skipped ({type(err).__name__})")
    # Downscale a review JPEG from the print raster.
    review = board.im.convert("RGB")
    review.thumbnail((1600, 2400), Image.Resampling.LANCZOS)
    os.makedirs(PREVIEWS, exist_ok=True)
    review.save(os.path.join(PREVIEWS, f"{name}.jpg"), "JPEG", quality=90, subsampling=0)
    return pdf_path


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    preview = mode != "final"
    only = sys.argv[2] if len(sys.argv) > 2 else None
    scale = 0.20 if preview else 1.0
    print(f"mode={mode} scale={scale}")
    marks = prepare_marks(preview)
    for name, title, builder in POSTERS:
        if only and only not in name:
            continue
        print("poster", name)
        board = builder(marks, scale)
        if preview:
            path = save_preview(board, name)
            print("  ", path, board.im.size)
        else:
            path = save_pdf(board, name, title)
            print("  ", path, board.im.size)
        del board


if __name__ == "__main__":
    main()
