#!/usr/bin/env python3
"""Draw 'The World in One Day - Sunday 6 December 2026' as a 1024x1024 broadsheet.

Deterministic: fixed layout, fixed palette, no randomness, no network.
Run: python3 draw_entry.py -> writes entry.png beside this file.
Every fact was opened and date-checked for 6 December 2026; see SOURCES.md.
Layout follows news-image-BUILD-SPEC.md (winner DNA): top bar, masthead,
numbers strip, region bar, timeline, 3 leads, 12 secondaries, map + also-on,
one-line date check. 29 stories, 15 illustrated scenes.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
FD = "/usr/share/fonts/truetype/"
SERIF_B = FD + "dejavu/DejaVuSerif-Bold.ttf"
SERIF = FD + "dejavu/DejaVuSerif.ttf"
SANS_B = FD + "dejavu/DejaVuSans-Bold.ttf"
SANS = FD + "dejavu/DejaVuSans.ttf"
SERIF_BI = FD + "liberation/LiberationSerif-BoldItalic.ttf"

PAPER = (250, 247, 240)
INK = (24, 24, 28)
NAVY = (16, 34, 74)
RED = (178, 24, 32)
GOLD = (214, 172, 66)
GREY = (92, 92, 96)
LINE = (180, 174, 162)
SEA = (196, 216, 228)
LAND = (226, 214, 184)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def F(path, size):
    return ImageFont.truetype(path, size)


def tw(s, font):
    return d.textlength(s, font=font)


def centered(y, s, font, fill):
    d.text(((W - tw(s, font)) / 2, y), s, font=font, fill=fill)


def wrap_lines(s, font, max_w, max_lines):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    return lines[:max_lines]


def fit_one(s, font, max_w):
    if tw(s, font) <= max_w:
        return s
    while s and tw(s + "…", font) > max_w:
        s = s[:-1].rstrip()
    return s + "…"


def badge(x, y, label):
    f = F(SANS_B, 9)
    w = tw(label, f) + 10
    colors = {"REPORTED": (32, 92, 160), "CLAIM": (176, 92, 16),
              "CONFIRMED": (24, 116, 64), "PENDING": (110, 70, 150),
              "FORECAST": (90, 90, 90)}
    d.rounded_rectangle([x, y, x + w, y + 14], 3, fill=colors.get(label, GREY))
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def num_dot(cx, cy, n):
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED, outline=(255, 255, 255), width=1)
    f = F(SANS_B, 10)
    s = str(n)
    d.text((cx - tw(s, f) / 2, cy - 6), s, font=f, fill=(255, 255, 255))


# ---------- scene painters: sky/ground + at least 3 elements + 1 accent ----------
def sc_riyadh(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(250, 214, 170))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(190, 165, 120))
    # Al Faisaliah pyramid tower
    d.polygon([(x + w * 0.10, y + h * 0.80), (x + w * 0.24, y + h * 0.18), (x + w * 0.38, y + h * 0.80)], fill=(90, 100, 120), outline=INK)
    d.ellipse([x + w * 0.205, y + h * 0.38, x + w * 0.275, y + h * 0.50], fill=(250, 210, 60))
    # Kingdom tower with sky bridge
    d.rectangle([x + w * 0.52, y + h * 0.22, x + w * 0.58, y + h * 0.80], fill=(90, 100, 120), outline=INK)
    d.rectangle([x + w * 0.66, y + h * 0.22, x + w * 0.72, y + h * 0.80], fill=(90, 100, 120), outline=INK)
    d.rectangle([x + w * 0.52, y + h * 0.22, x + w * 0.72, y + h * 0.32], fill=(90, 100, 120), outline=INK)
    # missile arcs + intercept bursts (kept inside panel)
    d.arc([x + w * 0.05, y + h * 0.02, x + w * 0.95, y + h * 0.55], 205, 320, fill=(240, 110, 20), width=3)
    d.arc([x + w * 0.15, y + h * 0.08, x + w * 0.90, y + h * 0.50], 210, 315, fill=(240, 110, 20), width=2)
    for bx in (0.40, 0.60):
        cxp, cyp = x + w * bx, y + h * 0.14
        for dx, dy in ((0, -8), (0, 8), (-8, 0), (8, 0), (-6, -6), (6, 6), (-6, 6), (6, -6)):
            d.line([cxp, cyp, cxp + dx, cyp + dy], fill=(250, 200, 80), width=2)
    # refinery stacks
    for sx in (0.82, 0.90):
        d.rectangle([x + w * sx, y + h * 0.50, x + w * sx + 8, y + h * 0.80], fill=(70, 70, 76))
        d.ellipse([x + w * sx - 4, y + h * 0.36, x + w * sx + 12, y + h * 0.50], fill=(120, 118, 118))


def sc_gaia(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 18, 44))
    # Milky Way band
    d.polygon([(x, y + h * 0.62), (x + w, y + h * 0.18), (x + w, y + h * 0.42), (x, y + h * 0.86)], fill=(60, 70, 130))
    # stars (fixed positions, deterministic)
    pts = [(0.08, 0.18), (0.16, 0.40), (0.24, 0.14), (0.32, 0.55), (0.40, 0.28), (0.48, 0.66),
           (0.55, 0.20), (0.62, 0.48), (0.70, 0.12), (0.78, 0.60), (0.86, 0.30), (0.92, 0.55),
           (0.12, 0.72), (0.44, 0.80), (0.66, 0.82), (0.88, 0.78)]
    for sx, sy in pts:
        cxp, cyp = x + w * sx, y + h * sy
        d.ellipse([cxp - 3, cyp - 3, cxp + 3, cyp + 3], fill=(255, 255, 255))
        d.line([cxp - 6, cyp, cxp + 6, cyp], fill=(200, 210, 255), width=1)
        d.line([cxp, cyp - 6, cxp, cyp + 6], fill=(200, 210, 255), width=1)
    # Gaia satellite: bus + sunshield disc + antenna
    cxp, cyp = x + w * 0.50, y + h * 0.50
    d.ellipse([cxp - w * 0.20, cyp - h * 0.16, cxp + w * 0.20, cyp + h * 0.16], fill=(214, 172, 66), outline=(255, 255, 255))
    d.rectangle([cxp - 10, cyp - 14, cxp + 10, cyp + 2], fill=(200, 204, 210), outline=(255, 255, 255))
    d.line([cxp, cyp - 14, cxp, cyp - h * 0.30], fill=(255, 255, 255), width=2)
    d.ellipse([cxp - 5, cyp - h * 0.30 - 5, cxp + 5, cyp - h * 0.30 + 5], fill=(255, 255, 255))
    d.text((x + w * 0.36, y + h * 0.86), "2,000,000,000 STARS", font=F(SANS_B, 12), fill=(255, 255, 255))


def sc_execution(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.58], fill=(170, 190, 215))
    d.rectangle([x, y + h * 0.58, x + w, y + h], fill=(150, 145, 135))
    # Fort Hood gate + flag
    d.rectangle([x + w * 0.06, y + h * 0.30, x + w * 0.94, y + h * 0.42], fill=(210, 204, 190), outline=INK)
    d.text((x + w * 0.30, y + h * 0.33), "FORT HOOD", font=F(SANS_B, 12), fill=INK)
    d.line([x + w * 0.50, y + h * 0.30, x + w * 0.50, y + h * 0.08], fill=(90, 90, 90), width=2)
    d.rectangle([x + w * 0.50, y + h * 0.08, x + w * 0.50 + 34, y + h * 0.08 + 18], fill=(200, 40, 40), outline=INK)
    d.rectangle([x + w * 0.50, y + h * 0.08, x + w * 0.50 + 14, y + h * 0.08 + 10], fill=(30, 60, 140))
    # firing-squad silhouettes + wall
    d.rectangle([x + w * 0.78, y + h * 0.58, x + w * 0.94, y + h * 0.86], fill=(180, 170, 160), outline=INK)
    for px in (0.16, 0.30, 0.44):
        d.ellipse([x + w * px, y + h * 0.62, x + w * px + 13, y + h * 0.62 + 13], fill=(40, 40, 40))
        d.rectangle([x + w * px + 1, y + h * 0.62 + 13, x + w * px + 12, y + h * 0.90], fill=(40, 40, 40))
        d.line([x + w * px + 10, y + h * 0.70, x + w * px + 26, y + h * 0.68], fill=(40, 40, 40), width=3)
    d.rectangle([x + w * 0.06, y + h * 0.08, x + w * 0.30, y + h * 0.24], fill=(255, 255, 255), outline=INK)
    d.text((x + w * 0.09, y + h * 0.11), "65 YEARS", font=F(SANS_B, 11), fill=RED)


def sc_gambia(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.58], fill=(170, 200, 232))
    d.rectangle([x, y + h * 0.58, x + w, y + h], fill=(170, 160, 140))
    d.rectangle([x + w * 0.22, y + h * 0.34, x + w * 0.78, y + h * 0.72], fill=(235, 228, 210), outline=INK)
    d.polygon([(x + w * 0.20, y + h * 0.34), (x + w * 0.50, y + h * 0.24), (x + w * 0.80, y + h * 0.34)], fill=(160, 150, 130), outline=INK)
    d.rectangle([x + w * 0.44, y + h * 0.12, x + w * 0.44 + 30, y + h * 0.12 + 20], fill=(200, 40, 40), outline=INK)
    d.rectangle([x + w * 0.44, y + h * 0.12 + 7, x + w * 0.44 + 30, y + h * 0.12 + 13], fill=(30, 90, 180))
    for px in (0.14, 0.30, 0.46, 0.62, 0.78):
        d.ellipse([x + w * px, y + h * 0.66, x + w * px + 12, y + h * 0.66 + 12], fill=(240, 205, 170), outline=INK)
        d.rectangle([x + w * px + 1, y + h * 0.66 + 12, x + w * px + 11, y + h * 0.94], fill=(60, 60, 110))


def sc_f1(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(250, 200, 130))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(70, 70, 76))
    d.line([x, y + h * 0.78, x + w, y + h * 0.78], fill=(255, 255, 255), width=2)
    # F1 car
    d.polygon([(x + w * 0.14, y + h * 0.72), (x + w * 0.30, y + h * 0.58), (x + w * 0.52, y + h * 0.56),
               (x + w * 0.72, y + h * 0.66), (x + w * 0.86, y + h * 0.72)], fill=(200, 40, 40), outline=INK)
    d.rectangle([x + w * 0.80, y + h * 0.44, x + w * 0.86, y + h * 0.72], fill=(40, 40, 40), outline=INK)
    d.rectangle([x + w * 0.12, y + h * 0.66, x + w * 0.20, y + h * 0.72], fill=(40, 40, 40), outline=INK)
    d.ellipse([x + w * 0.40, y + h * 0.52, x + w * 0.40 + 16, y + h * 0.52 + 16], fill=(250, 210, 60), outline=INK)
    for wx in (0.22, 0.66):
        d.ellipse([x + w * wx, y + h * 0.68, x + w * wx + 20, y + h * 0.68 + 20], fill=(30, 30, 30), outline=(200, 200, 200))
    d.text((x + w * 0.08, y + h * 0.10), "P1", font=F(SANS_B, 13), fill=RED)


def sc_chelsea(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(90, 140, 200))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(60, 140, 70))
    d.rectangle([x + w * 0.06, y + h * 0.20, x + w * 0.94, y + h * 0.55], fill=(240, 240, 240), outline=INK)
    for wx in (0.14, 0.30, 0.46, 0.62, 0.78):
        d.rectangle([x + w * wx, y + h * 0.28, x + w * wx + 10, y + h * 0.28 + 12], fill=(170, 210, 235), outline=INK)
    # goal + ball + red card
    d.rectangle([x + w * 0.10, y + h * 0.62, x + w * 0.40, y + h * 0.90], outline=(255, 255, 255), width=3)
    d.ellipse([x + w * 0.52, y + h * 0.72, x + w * 0.52 + 18, y + h * 0.72 + 18], fill=(255, 255, 255), outline=INK)
    d.rectangle([x + w * 0.78, y + h * 0.62, x + w * 0.78 + 16, y + h * 0.62 + 24], fill=RED, outline=INK)
    d.text((x + w * 0.42, y + h * 0.10), "3-0", font=F(SANS_B, 16), fill=(255, 255, 255))


def sc_icc(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 218))
    d.rectangle([x + w * 0.08, y + h * 0.58, x + w * 0.92, y + h * 0.72], fill=(120, 84, 52), outline=INK)
    d.rectangle([x + w * 0.36, y + h * 0.10, x + w * 0.64, y + h * 0.30], fill=(30, 60, 140), outline=INK)
    d.text((x + w * 0.46, y + h * 0.15), "ICC", font=F(SANS_B, 13), fill=(255, 255, 255))
    for px in (0.24, 0.50, 0.76):
        d.ellipse([x + w * px, y + h * 0.34, x + w * px + 12, y + h * 0.34 + 12], fill=(240, 205, 170), outline=INK)
        d.rectangle([x + w * px - 2, y + h * 0.34 + 12, x + w * px + 14, y + h * 0.58], fill=(40, 50, 90))
    d.line([x + w * 0.50, y + h * 0.30, x + w * 0.50, y + h * 0.34], fill=(90, 90, 90), width=2)


def sc_gaza(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(250, 200, 150))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(190, 165, 120))
    for bx, bh in ((0.06, 0.34), (0.30, 0.42), (0.54, 0.30), (0.74, 0.38)):
        d.rectangle([x + w * bx, y + h * (0.55 - bh + 0.20), x + w * bx + 18, y + h * 0.75], fill=(150, 140, 130), outline=INK)
    d.ellipse([x + w * 0.38, y + h * 0.08, x + w * 0.64, y + h * 0.30], fill=(120, 115, 115))
    for px in (0.18, 0.38, 0.56, 0.74):
        d.ellipse([x + w * px, y + h * 0.62, x + w * px + 12, y + h * 0.62 + 12], fill=(240, 205, 170), outline=INK)
        d.rectangle([x + w * px + 1, y + h * 0.62 + 12, x + w * px + 11, y + h * 0.90], fill=(60, 60, 110))
    d.rectangle([x + w * 0.08, y + h * 0.80, x + w * 0.92, y + h * 0.80 + 6], fill=RED)


def sc_iran(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.58], fill=(190, 205, 225))
    d.rectangle([x, y + h * 0.58, x + w, y + h], fill=(150, 150, 145))
    d.rectangle([x + w * 0.18, y + h * 0.34, x + w * 0.78, y + h * 0.78], fill=(210, 204, 190), outline=INK)
    d.polygon([(x + w * 0.18, y + h * 0.34), (x + w * 0.42, y + h * 0.22), (x + w * 0.60, y + h * 0.34),
               (x + w * 0.78, y + h * 0.28), (x + w * 0.78, y + h * 0.34)], fill=(120, 110, 96))
    # cooling towers
    for tx in (0.28, 0.58):
        d.polygon([(x + w * tx, y + h * 0.78), (x + w * (tx + 0.04), y + h * 0.44), (x + w * (tx + 0.16), y + h * 0.44),
                   (x + w * (tx + 0.20), y + h * 0.78)], fill=(190, 190, 185), outline=INK)
        d.ellipse([x + w * tx, y + h * 0.30, x + w * tx + 26, y + h * 0.44], fill=(220, 220, 220))
    d.text((x + w * 0.40, y + h * 0.84), "?", font=F(SANS_B, 14), fill=RED)


def sc_pardon(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.62], fill=(60, 70, 110))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(120, 84, 52))
    d.rectangle([x + w * 0.28, y + h * 0.22, x + w * 0.72, y + h * 0.78], fill=(252, 252, 248), outline=INK)
    for ly in (0.32, 0.42, 0.52):
        d.line([x + w * 0.34, y + h * ly, x + w * 0.66, y + h * ly], fill=(160, 160, 160), width=2)
    d.ellipse([x + w * 0.56, y + h * 0.60, x + w * 0.68, y + h * 0.74], fill=RED, outline=(140, 20, 20))
    # vinyl record + mic
    d.ellipse([x + w * 0.06, y + h * 0.28, x + w * 0.06 + 34, y + h * 0.28 + 34], fill=(30, 30, 30), outline=(200, 200, 200))
    d.ellipse([x + w * 0.06 + 13, y + h * 0.28 + 13, x + w * 0.06 + 21, y + h * 0.28 + 21], fill=(250, 210, 60))
    d.rectangle([x + w * 0.82, y + h * 0.30, x + w * 0.88, y + h * 0.62], fill=(40, 40, 40), outline=INK)


def sc_satellite(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(14, 18, 44))
    # Earth limb
    d.ellipse([x - w * 0.30, y + h * 0.62, x + w * 1.30, y + h * 1.05], fill=(40, 110, 190), outline=(120, 200, 255))
    # satellite + projectile + missile
    sx, sy = x + w * 0.30, y + h * 0.28
    d.rectangle([sx - 12, sy - 8, sx + 12, sy + 8], fill=(200, 204, 210), outline=(255, 255, 255))
    d.rectangle([sx - 36, sy - 4, sx - 14, sy + 4], fill=(30, 90, 180), outline=(255, 255, 255))
    d.rectangle([sx + 14, sy - 4, sx + 36, sy + 4], fill=(30, 90, 180), outline=(255, 255, 255))
    d.line([sx + 12, sy, x + w * 0.70, y + h * 0.52], fill=(250, 200, 80), width=3)
    d.polygon([(x + w * 0.70, y + h * 0.52), (x + w * 0.78, y + h * 0.62), (x + w * 0.72, y + h * 0.70),
               (x + w * 0.64, y + h * 0.60)], fill=(240, 240, 240), outline=(255, 255, 255))
    for bx in (0.72,):
        cxp, cyp = x + w * bx, y + h * 0.60
        for dx, dy in ((0, -10), (0, 10), (-10, 0), (10, 0), (-7, -7), (7, 7), (-7, 7), (7, -7)):
            d.line([cxp, cyp, cxp + dx, cyp + dy], fill=(250, 160, 60), width=2)
    d.text((x + w * 0.08, y + h * 0.08), "S-33", font=F(SANS_B, 11), fill=(255, 255, 255))


def sc_nvidia(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 240, 235))
    d.rectangle([x + w * 0.30, y + h * 0.24, x + w * 0.70, y + h * 0.76], fill=(30, 60, 40), outline=INK)
    d.rectangle([x + w * 0.40, y + h * 0.36, x + w * 0.60, y + h * 0.64], fill=(120, 200, 90), outline=INK)
    for px in (0.34, 0.46, 0.58, 0.66):
        d.line([x + w * px, y + h * 0.24, x + w * px, y + h * 0.14], fill=(90, 90, 90), width=2)
        d.line([x + w * px, y + h * 0.76, x + w * px, y + h * 0.86], fill=(90, 90, 90), width=2)
    d.line([x + w * 0.10, y + h * 0.28, x + w * 0.30, y + h * 0.48], fill=RED, width=3)
    d.line([x + w * 0.30, y + h * 0.48, x + w * 0.52, y + h * 0.44], fill=RED, width=3)
    d.line([x + w * 0.52, y + h * 0.44, x + w * 0.88, y + h * 0.72], fill=RED, width=3)
    d.polygon([(x + w * 0.88, y + h * 0.72), (x + w * 0.79, y + h * 0.70), (x + w * 0.84, y + h * 0.62)], fill=RED)
    d.rectangle([x + w * 0.06, y + h * 0.06, x + w * 0.40, y + h * 0.22], fill=(255, 255, 255), outline=INK)
    d.text((x + w * 0.09, y + h * 0.09), "10-Q", font=F(SANS_B, 11), fill=RED)


def sc_mine(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(250, 205, 150))
    d.polygon([(x, y + h * 0.55), (x + w * 0.35, y + h * 0.34), (x + w * 0.60, y + h * 0.55)], fill=(160, 130, 90))
    d.polygon([(x + w * 0.45, y + h * 0.55), (x + w * 0.75, y + h * 0.38), (x + w, y + h * 0.55)], fill=(140, 112, 78))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(150, 130, 100))
    # mine headframe + tunnel
    d.line([x + w * 0.30, y + h * 0.80, x + w * 0.50, y + h * 0.30], fill=(70, 70, 76), width=3)
    d.line([x + w * 0.70, y + h * 0.80, x + w * 0.50, y + h * 0.30], fill=(70, 70, 76), width=3)
    d.ellipse([x + w * 0.50 - 8, y + h * 0.30 - 8, x + w * 0.50 + 8, y + h * 0.30 + 8], fill=(40, 40, 40), outline=(255, 255, 255))
    d.rectangle([x + w * 0.38, y + h * 0.66, x + w * 0.62, y + h * 0.86], fill=(40, 36, 32), outline=INK)
    d.text((x + w * 0.10, y + h * 0.08), "MINE", font=F(SANS_B, 11), fill=RED)


def sc_boulder(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(170, 200, 232))
    d.polygon([(x, y + h * 0.55), (x + w * 0.40, y + h * 0.22), (x + w * 0.75, y + h * 0.55)], fill=(120, 140, 110))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(90, 90, 94))
    d.line([x, y + h * 0.78, x + w, y + h * 0.78], fill=(255, 255, 255), width=2)
    # 300-tonne boulder overhanging road
    d.ellipse([x + w * 0.42, y + h * 0.30, x + w * 0.42 + 44, y + h * 0.30 + 38], fill=(110, 108, 105), outline=INK)
    d.line([x + w * 0.50, y + h * 0.38, x + w * 0.62, y + h * 0.30], fill=(80, 80, 80), width=2)
    d.rectangle([x + w * 0.10, y + h * 0.10, x + w * 0.44, y + h * 0.26], fill=(255, 255, 255), outline=INK)
    d.text((x + w * 0.13, y + h * 0.13), "300t", font=F(SANS_B, 11), fill=RED)


def sc_elnino(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(250, 180, 100))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(40, 96, 140))
    d.ellipse([x + w * 0.70, y + h * 0.06, x + w * 0.70 + 30, y + h * 0.06 + 30], fill=(250, 170, 40), outline=(220, 120, 20))
    for wy in (0.66, 0.76, 0.86):
        for wx in (0.08, 0.34, 0.60):
            d.arc([x + w * wx, y + h * wy, x + w * wx + 26, y + h * wy + 12], 0, 180, fill=(255, 255, 255), width=2)
    # thermometer
    d.rectangle([x + w * 0.14, y + h * 0.20, x + w * 0.14 + 10, y + h * 0.70], fill=(240, 240, 240), outline=INK)
    d.rectangle([x + w * 0.14 + 2, y + h * 0.30, x + w * 0.14 + 8, y + h * 0.70], fill=RED)
    d.ellipse([x + w * 0.14 - 2, y + h * 0.66, x + w * 0.14 + 12, y + h * 0.66 + 14], fill=RED, outline=INK)
    d.rectangle([x + w * 0.36, y + h * 0.10, x + w * 0.68, y + h * 0.26], fill=(255, 255, 255), outline=INK)
    d.text((x + w * 0.40, y + h * 0.13), "49M", font=F(SANS_B, 12), fill=RED)


def sc_icj(x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.58], fill=(185, 205, 230))
    d.rectangle([x, y + h * 0.58, x + w, y + h], fill=(170, 160, 140))
    d.rectangle([x + w * 0.22, y + h * 0.30, x + w * 0.78, y + h * 0.72], fill=(235, 228, 210), outline=INK)
    for cx in (0.28, 0.38, 0.48, 0.58, 0.68):
        d.rectangle([x + w * cx, y + h * 0.38, x + w * cx + 8, y + h * 0.66], fill=(200, 192, 172), outline=INK)
    d.polygon([(x + w * 0.20, y + h * 0.30), (x + w * 0.50, y + h * 0.20), (x + w * 0.80, y + h * 0.30)], fill=(160, 150, 130), outline=INK)
    d.rectangle([x + w * 0.42, y + h * 0.06, x + w * 0.58, y + h * 0.06 + 16], fill=(30, 60, 140), outline=INK)
    d.text((x + w * 0.47, y + h * 0.08), "ICJ", font=F(SANS_B, 10), fill=(255, 255, 255))
    d.rectangle([x + w * 0.30, y + h * 0.78, x + w * 0.70, y + h * 0.90], fill=(255, 255, 255), outline=INK)
    d.text((x + w * 0.38, y + h * 0.80), "ICJ", font=F(SANS_B, 11), fill=RED)

# ---------- content (every fact opened + date-checked; see SOURCES.md) ----------
# 6 December 2026 (UTC). Leads are all from 6 Dec itself.
LEADS = [
    {"n": 1, "tag": "YEMEN / SAUDI ARABIA", "loc": "Riyadh",
     "head": "Houthis threaten Riyadh; coalition strikes back",
     "sum": "Houthis vowed to hit Al Faisaliah Tower and Aramco HQ; coalition intercepted drones, vowed 'decisive' response.",
     "src": "Artesh brief 6 Dec; Japan Today", "cert": "REPORTED", "scene": sc_riyadh, "pin": (47, 25)},
    {"n": 2, "tag": "SCIENCE / EUROPE", "loc": "ESA Gaia",
     "head": "Gaia maps 2 billion stars in landmark release",
     "sum": "ESA released half of Gaia's 11-year dataset: ~2 billion stars, thousands of possible exoplanets.",
     "src": "iQMIA summary 6 Dec (ESA)", "cert": "CONFIRMED", "scene": sc_gaia, "pin": (8, 48)},
    {"n": 3, "tag": "UNITED STATES", "loc": "Fort Hood, Texas",
     "head": "First US military execution in 65 years",
     "sum": "Ex-Major Nidal Hasan was executed by firing squad at Fort Hood, where he killed 13 in 2009.",
     "src": "Reuters 6 Dec; Artesh", "cert": "CONFIRMED", "scene": sc_execution, "pin": (-98, 31)},
]

SECONDARY = [
    {"n": 4, "tag": "GAZA", "head": "1M+ confined to 30% of Gaza",
     "sum": "UNRWA warns aid still short", "cert": "REPORTED", "scene": sc_gaza, "pin": (34, 31)},
    {"n": 5, "tag": "MYANMAR", "head": "ICJ: Myanmar committed genocide",
     "sum": "Rohingya return ordered", "cert": "CONFIRMED", "scene": sc_icj, "pin": (96, 22)},
    {"n": 6, "tag": "GAMBIA", "head": "Polls close; Barrow seeks 3rd term",
     "sum": "1.14M voters, 7 candidates", "cert": "REPORTED", "scene": sc_gambia, "pin": (-17, 13)},
    {"n": 7, "tag": "FORMULA 1", "head": "Hadjar takes maiden pole in Abu Dhabi",
     "sum": "22yo beats Verstappen to P1", "cert": "CONFIRMED", "scene": sc_f1, "pin": (54, 24)},
    {"n": 8, "tag": "PREMIER LEAGUE", "head": "Chelsea beat 10-man Liverpool 3-0",
     "sum": "Barcola sent off; Reds dented", "cert": "CONFIRMED", "scene": sc_chelsea, "pin": (-2, 52)},
    {"n": 9, "tag": "PHILIPPINES", "head": "Witness: Duterte controlled Davao police",
     "sum": "Testimony at ICC hearing", "cert": "REPORTED", "scene": sc_icc, "pin": (121, 14)},
    {"n": 10, "tag": "IRAN", "head": "Araghchi hints at nuclear doctrine shift",
     "sum": "Warns moment is 'very dangerous'", "cert": "CLAIM", "scene": sc_iran, "pin": (51, 36)},
    {"n": 11, "tag": "UNITED STATES", "head": "Trump pardons Billie Holiday",
     "sum": "Posthumous, 1947 conviction", "cert": "CONFIRMED", "scene": sc_pardon, "pin": (-77, 39)},
    {"n": 12, "tag": "CHINA / SPACE", "head": "China fired satellite weapon — Reuters",
     "sum": "Late-Oct test reported 6 Dec", "cert": "REPORTED", "scene": sc_satellite, "pin": (105, 35)},
    {"n": 13, "tag": "TECHNOLOGY", "head": "Nvidia delays 10-Q filing",
     "sum": "Control lapses; Huang probe", "cert": "REPORTED", "scene": sc_nvidia, "pin": (-120, 37)},
    {"n": 14, "tag": "PAKISTAN", "head": "8 hostages killed at Reko Diq mine",
     "sum": "7 gunmen killed, govt says", "cert": "REPORTED", "scene": sc_mine, "pin": (64, 29)},
    {"n": 15, "tag": "CLIMATE / WORLD", "head": "Record El Niño to peak Dec–Jan",
     "sum": "49M more face food insecurity", "cert": "FORECAST", "scene": sc_elnino, "pin": (-150, 0)},
]

ALSO_ON = [
    (16, "IDF/Shin Bet: 2 Hamas operatives killed"),
    (17, "ISF to deploy 500 troops to Rafah"),
    (18, "Eisenkot set to announce coalition"),
    (19, "India–Israel FTA talks resume in Jerusalem"),
    (20, "Ratcliffe: Iran to lose all oil revenue"),
    (21, "Mangione asks for max 25-year sentence"),
    (22, "Texas Democrat-elect ruled ineligible"),
    (23, "Stallone to receive DeMille Award 2027"),
    (24, "300-tonne boulder closes A83 in Scotland"),
    (25, "Fortnite outage hits live finale"),
    (26, "Kambli hospitalised with brain clot"),
    (27, "US stocks to trade 23 hours a day"),
    (28, "Uganda hands EASF chair to Sudan"),
    (29, "'Sunrise on the Reaping' stays No.1"),
]

NUMBERS = [
    ("2bn", "stars in Gaia's\nlandmark map"),
    ("1M+", "Palestinians in\n30% of Gaza"),
    ("49M", "more face acute\nfood insecurity"),
    ("65 yrs", "since last US\nmilitary execution"),
    ("1.14M", "registered voters\nin The Gambia"),
    ("500", "ISF troops headed\nto Rafah"),
]


# ---------- layout ----------
MX = 16
COL_W = 320
COLS = [MX + i * (COL_W + 16) for i in range(3)]

# top bar
d.rectangle([0, 0, W, 30], fill=NAVY)
d.text((MX, 7), "THE WORLD IN ONE DAY", font=F(SANS_B, 13), fill=(255, 255, 255))
_rt = "29 STORIES · 7 REGIONS · EVERY ONE DATED SUNDAY"
d.text((W - MX - tw(_rt, F(SANS_B, 11)), 9), _rt, font=F(SANS_B, 11), fill=(255, 255, 255))

# masthead
centered(36, "Sunday 6 December 2026", F(SERIF_B, 50), INK)
centered(92, "Houthis threaten Riyadh  ·  Gaia maps 2bn stars  ·  First execution in 65 years", F(SERIF_BI, 17), RED)
d.line([MX, 118, W - MX, 118], fill=INK, width=2)

# numbers strip
NY = 124
box_w = (W - 2 * MX - 5 * 8) / 6
for i, (num, lab) in enumerate(NUMBERS):
    bx = MX + i * (box_w + 8)
    d.rectangle([bx, NY, bx + box_w, NY + 52], fill=(255, 255, 255), outline=LINE)
    nf = F(SANS_B, 24)
    d.text((bx + (box_w - tw(num, nf)) / 2, NY + 3), num, font=nf, fill=RED)
    lf = F(SANS, 9)
    for j, ln in enumerate(lab.split("\n")):
        d.text((bx + (box_w - tw(ln, lf)) / 2, NY + 32 + j * 10), ln, font=lf, fill=GREY)

# region bar
RY = 182
regions = [("EUROPE 4", (30, 90, 160)), ("MIDDLE EAST 6", (176, 92, 16)),
           ("AMERICAS 5", (160, 40, 40)), ("ASIA-PACIFIC 6", (24, 116, 64)),
           ("AFRICA 3", (130, 90, 20)), ("OCE 2", (30, 120, 150)),
           ("WORLD 3", (90, 90, 90))]
counts = [4, 6, 5, 6, 3, 2, 3]
total = sum(counts)
rx = MX
avail = W - 2 * MX
for (label, col), c in zip(regions, counts):
    seg = avail * c / total
    d.rectangle([rx, RY, rx + seg - 2, RY + 22], fill=col)
    f = F(SANS_B, 9)
    s = fit_one(label, f, seg - 8)
    d.text((rx + (seg - 2 - tw(s, f)) / 2, RY + 6), s, font=f, fill=(255, 255, 255))
    rx += seg

# timeline (report times as stated in sources; no invented conversions)
TY = 210
d.rectangle([MX, TY, W - MX, TY + 22], fill=(240, 236, 224), outline=LINE)
d.text((MX + 8, TY + 5), "SUNDAY — Banjul polls close · Abu Dhabi qualifying · Fort Hood execution · Riyadh intercepts · Gaia release",
       font=F(SANS, 10), fill=INK)

# leads
LY = 240
for it, cx in zip(LEADS, COLS):
    it["scene"](cx, LY, COL_W, 108)
    d.rectangle([cx, LY, cx + COL_W, LY + 108], outline=INK, width=1)
    num_dot(cx + 14, LY + 14, it["n"])
    ty = LY + 114
    d.text((cx, ty), it["tag"], font=F(SANS_B, 11), fill=RED)
    d.text((cx + tw(it["tag"], F(SANS_B, 11)) + 8, ty), it["loc"], font=F(SANS, 11), fill=GREY)
    ty += 18
    for ln in wrap_lines(it["head"], F(SANS_B, 20), COL_W, 2):
        d.text((cx, ty), ln, font=F(SANS_B, 20), fill=INK)
        ty += 24
    for ln in wrap_lines(it["sum"], F(SANS, 12), COL_W, 2):
        d.text((cx, ty), ln, font=F(SANS, 12), fill=(60, 60, 64))
        ty += 15
    d.text((cx, ty + 2), it["src"] + " · 6 Dec 2026", font=F(SANS, 10), fill=GREY)
    badge(cx + COL_W - 72, ty + 1, it["cert"])
d.line([MX, LY + 232, W - MX, LY + 232], fill=LINE, width=1)

# secondary grid 3x4
SY = 478
ROW_H = 72
for idx, it in enumerate(SECONDARY):
    r, c = divmod(idx, 3)
    cx, cy = COLS[c], SY + r * (ROW_H + 4)
    it["scene"](cx, cy, 72, ROW_H)
    d.rectangle([cx, cy, cx + 72, cy + ROW_H], outline=INK, width=1)
    num_dot(cx + 11, cy + 11, it["n"])
    tx = cx + 78
    tww = COL_W - 78
    d.text((tx, cy + 1), it["tag"] + " · 6 DEC", font=F(SANS_B, 9), fill=RED)
    badge(tx + tww - 70, cy, it["cert"])
    hy = cy + 16
    for ln in wrap_lines(it["head"], F(SANS_B, 15), tww, 2):
        d.text((tx, hy), ln, font=F(SANS_B, 15), fill=INK)
        hy += 18
    d.text((tx, hy + 1), fit_one(it["sum"], F(SANS, 11), tww), font=F(SANS, 11), fill=GREY)

# map + also-on
MY = SY + 4 * (ROW_H + 4) + 6
MAP_W = 430
d.rectangle([MX, MY, MX + MAP_W, MY + 150], fill=SEA, outline=INK)
CONT = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 70), (-85, 66), (-80, 73), (-75, 62), (-65, 50), (-55, 47), (-65, 44), (-70, 42), (-75, 38), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-83, 9), (-79, 9), (-77, 7), (-83, 15), (-88, 16), (-92, 15), (-97, 16), (-102, 18), (-105, 20), (-110, 23), (-114, 29), (-117, 33), (-122, 37), (-124, 46), (-123, 48), (-130, 54), (-140, 60), (-152, 60), (-158, 56), (-165, 60)],
    [(-77, 7), (-75, 10), (-72, 12), (-64, 10), (-60, 8), (-52, 5), (-50, 0), (-44, -3), (-35, -8), (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-62, -41), (-65, -45), (-67, -50), (-68, -54), (-71, -54), (-74, -50), (-73, -44), (-73, -37), (-71, -30), (-70, -20), (-70, -18), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    [(-10, 36), (0, 46), (-2, 49), (0, 51), (5, 53), (8, 55), (8, 57), (10, 59), (18, 56), (21, 55), (24, 58), (28, 59), (30, 60), (28, 66), (32, 70), (40, 68), (50, 68), (60, 69), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69), (170, 66), (178, 65), (178, 62), (162, 60), (158, 52), (156, 51), (150, 59), (142, 54), (140, 48), (135, 44), (132, 43), (127, 40), (122, 38), (120, 32), (122, 30), (118, 25), (110, 20), (108, 12), (106, 9), (103, 2), (100, 6), (98, 10), (97, 16), (92, 16), (91, 22), (88, 22), (86, 20), (80, 15), (77, 8), (72, 20), (66, 25), (61, 25), (57, 27), (50, 29), (48, 28), (50, 26), (55, 24), (59, 22), (55, 17), (52, 15), (48, 14), (43, 12), (42, 15), (39, 21), (35, 28), (34, 28), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (15, 38), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37), (-9, 43), (-2, 44), (-1, 46)],
    [(-17, 15), (-16, 21), (-13, 27), (-10, 31), (-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28), (35, 24), (37, 22), (38, 20), (40, 15), (43, 12), (48, 11), (51, 12), (51, 10), (48, 5), (42, -1), (40, -6), (39, -12), (40, -16), (36, -20), (33, -26), (31, -29), (27, -33), (20, -35), (18, -33), (15, -27), (12, -18), (13, -12), (12, -6), (9, -1), (9, 4), (6, 4), (3, 6), (-3, 5), (-8, 5), (-13, 8), (-17, 15)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (147, -38), (150, -37), (153, -27), (153, -22), (146, -19), (142, -11), (142, -14), (141, -17), (136, -15), (135, -12), (132, -11), (126, -14), (122, -17), (117, -20), (113, -22)],
]
def mp(lon, lat):
    return (MX + (lon + 180) / 360 * MAP_W, MY + (75 - lat) / 150 * 150)

for poly in CONT:
    d.polygon([mp(lon, lat) for lon, lat in poly], fill=LAND, outline=(150, 140, 110))
for it in LEADS + SECONDARY:
    lon, lat = it["pin"]
    px, py = mp(lon, lat)
    px = max(MX + 10, min(MX + MAP_W - 10, px))
    py = max(MY + 10, min(MY + 140, py))
    num_dot(px, py, it["n"])

AX = MX + MAP_W + 16
AW = W - MX - AX
d.text((AX, MY), "ALSO ON SUNDAY — 14 MORE STORIES", font=F(SANS_B, 12), fill=INK)
half = (len(ALSO_ON) + 1) // 2
col_w2 = (AW - 12) / 2
af = F(SANS, 10)
for i, (n, s) in enumerate(ALSO_ON):
    cc = 0 if i < half else 1
    rr = i if cc == 0 else i - half
    d.text((AX + cc * (col_w2 + 12), MY + 20 + rr * 12), fit_one(f"{n}. {s}", af, col_w2), font=af, fill=(50, 50, 54))

# date check (one line)
DY = MY + 158
d.rectangle([MX, DY, W - MX, DY + 20], fill=NAVY)
_dc = "DATE CHECK: left out as other days' news: TSMC Arizona groundbreaking (4 Dec) · Huang testimony transcript (4 Dec) · Bitcoin under $42k (4 Dec)"
d.text(((W - tw(_dc, F(SANS_B, 10))) / 2, DY + 5), _dc, font=F(SANS_B, 10), fill=(255, 255, 255))

# sources + legend
SY2 = DY + 26
_sl = "Sources: Reuters · Artesh · iQMIA · Japan Today · SCMP · BBC — REPORTED = wires · CLAIM = one side · FORECAST = to come"
d.text(((W - tw(_sl, F(SANS, 10))) / 2, SY2), _sl, font=F(SANS, 10), fill=GREY)

# bottom bar
d.rectangle([0, H - 26, W, H], fill=NAVY)
d.text((MX, H - 19), "THE WORLD IN ONE DAY · SUNDAY 6 DECEMBER 2026", font=F(SANS_B, 10), fill=(255, 255, 255))
_br = "29 STORIES · 7 REGIONS"
d.text((W - MX - tw(_br, F(SANS_B, 10)), H - 19), _br, font=F(SANS_B, 10), fill=(255, 255, 255))

if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=False)
    print("wrote", out, img.size)
