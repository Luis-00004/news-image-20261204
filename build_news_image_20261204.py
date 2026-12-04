#!/usr/bin/env python3
"""Build the 4 December 2026 front page for news-image-20261204 (v1).

Layout: the canonical v23 one-page newspaper (1024x1024, 45 stories:
3 lead, 12 medium, 30 list), map with pins 1-15, date-check box, footer
source line. Theme: 4 Dec is even -> NAVY, varied from the 24 Nov navy
(30,58,95): a deeper midnight navy (18,38,66) with a steel-blue accent
and a steel-blue-grey zebra.
All story data is 4 Dec 2026, verified in news-20261204-research.md.
Three parent leads re-verified and one corrected: the Houthi strike
killing Syria's navy chief was 3 Dec, so Sarov (5 killed, first
reported 4 Dec) is lead 3. The evening US market close is NOT yet in
at build time — known v2 gap, do not invent closes.
Deterministic: PIL only, fixed fonts, no randomness, no network.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

S = 3
W, H = 1024, 1024
BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")
OUT = os.path.join(BASE, "news-image-20261204-entry-v1.png")

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

INK = (38, 32, 28)
PAPER = (252, 247, 238)
CARD = (250, 242, 230)
BEIGE = (214, 190, 158)
GRID = (198, 180, 150)
GREY = (104, 96, 90)
LIGHT = (214, 205, 192)
FAINT = (238, 230, 216)
RED = (201, 32, 31)
THEME = (18, 38, 66)       # deeper midnight navy (4 Dec navy, v1)
ZEBRA = (222, 228, 236)    # steel-blue-grey zebra tint
TINT = (232, 238, 246)     # steel-blue numbers-bar tint
STEEL = (70, 110, 150)     # steel-blue masthead accent

REGION = {
    "EUROPE": (40, 90, 160),
    "AMERICAS": (200, 110, 30),
    "ASIA": (120, 60, 140),
    "AFRICA": (40, 130, 60),
    "MIDDLE EAST": (185, 28, 28),
    "OCEANIA": (13, 102, 102),
    "WORLD": (90, 90, 90),
}


def font(path, size):
    return ImageFont.truetype(path, int(round(size * S)))


class _ScaledDraw:
    """Draw in 1024x1024 logical coordinates onto a 3x canvas."""

    def __init__(self, im):
        self._d = ImageDraw.Draw(im)

    def _sc(self, xy):
        return [(int(round(x * S)), int(round(y * S))) for x, y in xy]

    def line(self, xy, fill, width=1):
        self._d.line(self._sc(xy), fill=fill, width=max(1, int(round(width * S))))

    def rectangle(self, xy, fill=None, outline=None, width=1):
        self._d.rectangle(
            [xy[0] * S, xy[1] * S, xy[2] * S, xy[3] * S],
            fill=fill, outline=outline,
            width=max(1, int(round(width * S))),
        )

    def ellipse(self, xy, fill=None, outline=None, width=1):
        self._d.ellipse(
            [xy[0] * S, xy[1] * S, xy[2] * S, xy[3] * S],
            fill=fill, outline=outline,
            width=max(1, int(round(width * S))),
        )

    def polygon(self, xy, fill=None, outline=None, width=None):
        # PIL polygon takes no width; ignore it (callers use it for
        # outline emphasis only)
        self._d.polygon(self._sc(xy), fill=fill, outline=outline)

    def arc(self, xy, start, end, fill, width=1):
        self._d.arc(
            [xy[0] * S, xy[1] * S, xy[2] * S, xy[3] * S],
            start, end, fill=fill, width=max(1, int(round(width * S))),
        )

    def chord(self, xy, start, end, fill=None, outline=None):
        self._d.chord(
            [xy[0] * S, xy[1] * S, xy[2] * S, xy[3] * S],
            start, end, fill=fill, outline=outline,
        )

    def pieslice(self, xy, start, end, fill=None, outline=None):
        self._d.pieslice(
            [xy[0] * S, xy[1] * S, xy[2] * S, xy[3] * S],
            start, end, fill=fill, outline=outline,
        )

    def text(self, xy, text, fnt, fill, anchor="la"):
        self._d.text((xy[0] * S, xy[1] * S), text, font=fnt, fill=fill,
                     anchor=anchor)

    def textlength(self, text, fnt):
        return self._d.textlength(text, font=fnt) / S


def wrap(d, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    words = text.split()
    if not words:
        return [""]
    lines, cur = [], words[0]
    for w in words[1:]:
        trial = cur + " " + w
        if d.textlength(trial, fnt) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def headline(d, x, y, text, fnt, width, fill, leading):
    """Draw a wrapped headline; returns the y just below the last line."""
    for i, line in enumerate(wrap(d, text, fnt, width)):
        d.text((x, y + i * leading), line, fnt, fill)
    return y + len(wrap(d, text, fnt, width)) * leading


def paragraph(d, x, y, text, fnt, width, fill, leading, max_lines=99):
    lines = wrap(d, text, fnt, width)[:max_lines]
    for i, line in enumerate(lines):
        d.text((x, y + i * leading), line, fnt, fill)
    return y + len(lines) * leading


def _star(d, cx, cy, r, fill):
    """Five-point star centred at (cx, cy), outer radius r."""
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)

# ---------------------------------------------------------------- flags
def flag(d, x, y, code):
    """Draw a 16x11 flag at (x, y)."""
    d.rectangle([x, y, x + 16, y + 11], outline=(120, 110, 100), width=0.6)
    if code == "SS":  # South Sudan: black/red/green + blue triangle, star
        d.rectangle([x, y, x + 16, y + 4], fill=(0, 0, 0))
        d.rectangle([x, y + 4, x + 16, y + 5], fill=(255, 255, 255))
        d.rectangle([x, y + 5, x + 16, y + 8], fill=(200, 30, 30))
        d.rectangle([x, y + 8, x + 16, y + 9], fill=(255, 255, 255))
        d.rectangle([x, y + 9, x + 16, y + 11], fill=(0, 130, 60))
        d.polygon([(x, y), (x, y + 11), (x + 7, y + 5.5)], fill=(0, 60, 140))
        _star(d, x + 2.5, y + 5.5, 1.6, (255, 210, 0))
    elif code == "PS":  # Palestine: black/white/green + red triangle
        d.rectangle([x, y, x + 16, y + 4], fill=(0, 0, 0))
        d.rectangle([x, y + 4, x + 16, y + 8], fill=(255, 255, 255))
        d.rectangle([x, y + 8, x + 16, y + 11], fill=(0, 130, 60))
        d.polygon([(x, y), (x, y + 11), (x + 6, y + 5.5)], fill=(200, 30, 40))
    elif code == "YE":  # Yemen: red/white/black
        d.rectangle([x, y, x + 16, y + 4], fill=(200, 30, 40))
        d.rectangle([x, y + 4, x + 16, y + 8], fill=(255, 255, 255))
        d.rectangle([x, y + 8, x + 16, y + 11], fill=(0, 0, 0))
    elif code == "KW":  # Kuwait: green/white/red + black hoist trapezoid
        d.rectangle([x, y, x + 16, y + 4], fill=(0, 130, 60))
        d.rectangle([x, y + 4, x + 16, y + 8], fill=(255, 255, 255))
        d.rectangle([x, y + 8, x + 16, y + 11], fill=(200, 30, 40))
        d.polygon([(x, y), (x + 6, y + 2.5), (x + 6, y + 8.5), (x, y + 11)],
                  fill=(0, 0, 0))
    elif code == "RW":  # Rwanda: blue/yellow/green + sun top right
        d.rectangle([x, y, x + 16, y + 6], fill=(40, 110, 200))
        d.rectangle([x, y + 6, x + 16, y + 8], fill=(255, 210, 0))
        d.rectangle([x, y + 8, x + 16, y + 11], fill=(0, 130, 60))
        d.ellipse([x + 11, y + 1, x + 15, y + 5], fill=(255, 210, 0))
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            d.line([(x + 13 + 2.6 * math.cos(a), y + 3 + 2.6 * math.sin(a)),
                    (x + 13 + 3.6 * math.cos(a), y + 3 + 3.6 * math.sin(a))],
                   fill=(255, 210, 0), width=0.5)
    elif code == "BI":  # Burundi: white, red/green diagonal cross + disc
        d.rectangle([x, y, x + 16, y + 11], fill=(255, 255, 255))
        d.polygon([(x, y), (x + 3, y), (x + 16, y + 11), (x + 13, y + 11)],
                  fill=(200, 30, 40))
        d.polygon([(x + 16, y), (x + 13, y), (x, y + 11), (x + 3, y + 11)],
                  fill=(0, 130, 60))
        d.ellipse([x + 5.5, y + 3, x + 10.5, y + 8], fill=(255, 255, 255),
                  outline=(0, 130, 60), width=0.7)
        _star(d, x + 8, y + 5.5, 1.4, (200, 30, 40))
    elif code == "UG":  # Uganda: black/yellow/red stripes + white disc
        for i, col in enumerate([(0, 0, 0), (255, 210, 0), (200, 30, 40),
                                 (0, 0, 0), (255, 210, 0), (200, 30, 40)]):
            d.rectangle([x, y + i * 1.83, x + 16, y + (i + 1) * 1.83],
                        fill=col)
        d.ellipse([x + 6, y + 3.5, x + 10, y + 7.5], fill=(255, 255, 255))
    elif code == "DE":  # Germany: black/red/gold
        d.rectangle([x, y, x + 16, y + 4], fill=(0, 0, 0))
        d.rectangle([x, y + 4, x + 16, y + 8], fill=(200, 30, 40))
        d.rectangle([x, y + 8, x + 16, y + 11], fill=(255, 200, 0))
    elif code == "PL":  # Poland: white over red
        d.rectangle([x, y, x + 16, y + 5.5], fill=(255, 255, 255))
        d.rectangle([x, y + 5.5, x + 16, y + 11], fill=(200, 30, 40))
    elif code == "US":  # United States: stripes + blue canton
        for i in range(7):
            col = (180, 30, 40) if i % 2 == 0 else (255, 255, 255)
            d.rectangle([x, y + i * 1.57, x + 16, y + (i + 1) * 1.57], fill=col)
        d.rectangle([x, y, x + 6.5, y + 5.5], fill=(30, 50, 130))
        for r in range(3):
            for c in range(3):
                d.ellipse([x + 1 + c * 2, y + 1 + r * 1.7,
                           x + 1.8 + c * 2, y + 1.8 + r * 1.7],
                          fill=(255, 255, 255))
    elif code == "AU":  # Australia: blue, canton cross, stars
        d.rectangle([x, y, x + 16, y + 11], fill=(20, 60, 150))
        d.rectangle([x, y, x + 8, y + 5.5], fill=(200, 30, 40))
        d.rectangle([x + 1, y + 2, x + 7, y + 3.5], fill=(255, 255, 255))
        d.rectangle([x + 3.5, y, x + 4.5, y + 5.5], fill=(255, 255, 255))
        d.ellipse([x + 11, y + 7, x + 13, y + 9], fill=(255, 255, 255))
        d.ellipse([x + 13.5, y + 3, x + 14.5, y + 4], fill=(255, 255, 255))
        d.ellipse([x + 10, y + 2, x + 11, y + 3], fill=(255, 255, 255))
    elif code == "UA":  # Ukraine: blue over yellow
        d.rectangle([x, y, x + 16, y + 5.5], fill=(40, 110, 200))
        d.rectangle([x, y + 5.5, x + 16, y + 11], fill=(255, 210, 0))
    elif code == "ZA":  # South Africa: red/white/blue + green Y
        d.rectangle([x, y, x + 16, y + 4], fill=(200, 30, 40))
        d.rectangle([x, y + 4, x + 16, y + 7], fill=(255, 255, 255))
        d.rectangle([x, y + 7, x + 16, y + 11], fill=(40, 90, 160))
        d.polygon([(x, y), (x, y + 11), (x + 8, y + 5.5)], fill=(0, 130, 60))
        d.polygon([(x, y), (x + 2, y), (x + 8, y + 5.5), (x + 6, y + 5.5)],
                  fill=(255, 210, 0))
        d.polygon([(x, y + 11), (x + 2, y + 11), (x + 8, y + 5.5),
                   (x + 6, y + 5.5)], fill=(255, 210, 0))
    elif code == "SV":  # El Salvador: blue/white/blue + emblem dot
        d.rectangle([x, y, x + 16, y + 4], fill=(40, 90, 200))
        d.rectangle([x, y + 4, x + 16, y + 7], fill=(255, 255, 255))
        d.rectangle([x, y + 7, x + 16, y + 11], fill=(40, 90, 200))
        d.ellipse([x + 7, y + 4.5, x + 9, y + 6.5], fill=(255, 210, 0))
    elif code == "GB":  # United Kingdom: blue, white/red saltires + cross
        d.rectangle([x, y, x + 16, y + 11], fill=(30, 50, 130))
        d.line([(x, y), (x + 16, y + 11)], fill=(255, 255, 255), width=2)
        d.line([(x + 16, y), (x, y + 11)], fill=(255, 255, 255), width=2)
        d.line([(x, y), (x + 16, y + 11)], fill=(200, 30, 40), width=1)
        d.line([(x + 16, y), (x, y + 11)], fill=(200, 30, 40), width=1)
        d.rectangle([x + 7, y, x + 9, y + 11], fill=(255, 255, 255))
        d.rectangle([x, y + 4.5, x + 16, y + 6.5], fill=(255, 255, 255))
        d.rectangle([x + 7.5, y, x + 8.5, y + 11], fill=(200, 30, 40))
        d.rectangle([x, y + 5, x + 16, y + 6], fill=(200, 30, 40))
    elif code == "IN":  # India: saffron/white/green + navy wheel
        d.rectangle([x, y, x + 16, y + 4], fill=(255, 140, 0))
        d.rectangle([x, y + 4, x + 16, y + 7], fill=(255, 255, 255))
        d.rectangle([x, y + 7, x + 16, y + 11], fill=(0, 130, 60))
        d.ellipse([x + 6.5, y + 4, x + 9.5, y + 7], outline=(30, 50, 130),
                  width=0.7)
        d.line([(x + 8, y + 4), (x + 8, y + 7)], fill=(30, 50, 130), width=0.5)
    elif code == "FR":  # France: blue/white/red vertical
        d.rectangle([x, y, x + 5.33, y + 11], fill=(0, 60, 160))
        d.rectangle([x + 5.33, y, x + 10.67, y + 11], fill=(255, 255, 255))
        d.rectangle([x + 10.67, y, x + 16, y + 11], fill=(200, 30, 40))
    elif code == "CH":  # Switzerland: red field, white cross
        d.rectangle([x, y, x + 16, y + 11], fill=(220, 20, 30))
        d.rectangle([x + 7, y + 1.5, x + 9, y + 9.5], fill=(255, 255, 255))
        d.rectangle([x + 3.5, y + 4.5, x + 12.5, y + 6.5],
                    fill=(255, 255, 255))
    elif code == "IT":  # Italy: green/white/red vertical
        d.rectangle([x, y, x + 5.33, y + 11], fill=(0, 140, 60))
        d.rectangle([x + 5.33, y, x + 10.67, y + 11], fill=(255, 255, 255))
        d.rectangle([x + 10.67, y, x + 16, y + 11], fill=(200, 30, 40))
    elif code == "BE":  # Belgium: black/yellow/red vertical
        d.rectangle([x, y, x + 5.33, y + 11], fill=(0, 0, 0))
        d.rectangle([x + 5.33, y, x + 10.67, y + 11], fill=(255, 210, 0))
        d.rectangle([x + 10.67, y, x + 16, y + 11], fill=(200, 30, 40))
    elif code == "CN":  # China: red field, yellow star top left
        d.rectangle([x, y, x + 16, y + 11], fill=(220, 30, 30))
        _star(d, x + 3.5, y + 3, 2, (255, 220, 0))
    elif code == "TH":  # Thailand: red/white/blue/white/red
        d.rectangle([x, y, x + 16, y + 2], fill=(200, 30, 40))
        d.rectangle([x, y + 2, x + 16, y + 3.7], fill=(255, 255, 255))
        d.rectangle([x, y + 3.7, x + 16, y + 7.3], fill=(30, 50, 130))
        d.rectangle([x, y + 7.3, x + 16, y + 9], fill=(255, 255, 255))
        d.rectangle([x, y + 9, x + 16, y + 11], fill=(200, 30, 40))
    elif code == "KE":  # Kenya: black/red/green, white separators
        d.rectangle([x, y, x + 16, y + 3.3], fill=(0, 0, 0))
        d.rectangle([x, y + 3.3, x + 16, y + 4], fill=(255, 255, 255))
        d.rectangle([x, y + 4, x + 16, y + 7], fill=(200, 30, 30))
        d.rectangle([x, y + 7, x + 16, y + 7.7], fill=(255, 255, 255))
        d.rectangle([x, y + 7.7, x + 16, y + 11], fill=(0, 130, 60))
        d.ellipse([x + 6.5, y + 4, x + 9.5, y + 7], fill=(255, 255, 255))
    elif code == "AE":  # UAE: red hoist band + green/white/black
        d.rectangle([x, y, x + 4, y + 11], fill=(200, 30, 40))
        d.rectangle([x + 4, y, x + 16, y + 3.7], fill=(0, 130, 60))
        d.rectangle([x + 4, y + 3.7, x + 16, y + 7.3], fill=(255, 255, 255))
        d.rectangle([x + 4, y + 7.3, x + 16, y + 11], fill=(0, 0, 0))
    elif code == "JP":  # Japan: white field, red disc
        d.rectangle([x, y, x + 16, y + 11], fill=(255, 255, 255))
        d.ellipse([x + 5.5, y + 2.5, x + 10.5, y + 8.5], fill=(200, 30, 40))
    else:  # fallback: grey field, white disc
        d.rectangle([x, y, x + 16, y + 11], fill=(140, 140, 140))
        d.ellipse([x + 5, y + 2.5, x + 11, y + 8.5], fill=(255, 255, 255))

# 4 Dec medium illustrations: each draws a flat scene into a 142x36
# strip at (x, y). Fresh for 4 Dec: 2-3 elements that together name
# the story, never one generic icon. Same supersampled style as v23.

def _art_wamena(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(235, 222, 195))
    # two houses, one smoking; hills behind
    d.pieslice([x + 8, y + 22, x + 60, y + 40], 180, 360, fill=(170, 190, 140))
    d.rectangle([x + 14, y + 18, x + 40, y + 32], fill=(190, 150, 110))
    d.polygon([(x + 12, y + 18), (x + 27, y + 10), (x + 42, y + 18)],
              fill=(140, 90, 60))
    d.rectangle([x + 52, y + 20, x + 78, y + 32], fill=(175, 140, 100))
    d.polygon([(x + 50, y + 20), (x + 65, y + 12), (x + 80, y + 20)],
              fill=(120, 80, 55))
    d.ellipse([x + 60, y + 2, x + 76, y + 12], fill=(120, 115, 110))
    d.ellipse([x + 70, y + 6, x + 82, y + 14], fill=(140, 135, 130))
    # three people walking away with bundles on their heads
    for px in (92, 106, 120):
        d.ellipse([x + px, y + 18, x + px + 4, y + 22], fill=(90, 70, 55))
        d.rectangle([x + px - 1, y + 22, x + px + 5, y + 32],
                    fill=(60, 90, 140) if px != 106 else (178, 30, 22))
        d.rectangle([x + px - 2, y + 15, x + px + 6, y + 18],
                    fill=(220, 170, 40))
    # palm tree, left
    d.line([(x + 96, y + 8), (x + 96, y + 32)], fill=(90, 80, 60), width=1.5)
    for a in (200, 250, 290, 340):
        aa = math.radians(a)
        d.line([(x + 96, y + 8),
                (x + 96 + 9 * math.cos(aa), y + 8 + 5 * math.sin(aa))],
               fill=(60, 110, 60), width=1.5)
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(150, 130, 95))


def _art_caracas(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(225, 230, 240))
    # arriving plane with contrail
    d.polygon([(x + 8, y + 10), (x + 40, y + 12), (x + 40, y + 16),
               (x + 8, y + 18)], fill=(240, 240, 235))
    d.polygon([(x + 22, y + 8), (x + 30, y + 8), (x + 28, y + 12),
               (x + 20, y + 12)], fill=(200, 60, 40))
    d.polygon([(x + 36, y + 12), (x + 48, y + 8), (x + 48, y + 12)],
              fill=(200, 60, 40))
    d.line([(x + 2, y + 14), (x + 8, y + 14)], fill=(255, 255, 255), width=1.5)
    # Venezuelan flag on a pole
    d.line([(x + 62, y + 6), (x + 62, y + 32)], fill=(90, 80, 70), width=1.5)
    d.rectangle([x + 62, y + 6, x + 88, y + 10], fill=(255, 210, 0))
    d.rectangle([x + 62, y + 10, x + 88, y + 14], fill=(40, 90, 200))
    d.rectangle([x + 62, y + 14, x + 88, y + 18], fill=(200, 30, 40))
    for sx in (68, 74, 80):
        _star(d, x + sx, y + 12, 1.4, (255, 255, 255))
    # crowd waving small flags
    for px, col in ((96, (200, 110, 30)), (110, (40, 90, 160)),
                    (124, (178, 30, 22))):
        d.ellipse([x + px, y + 18, x + px + 5, y + 23], fill=(90, 70, 55))
        d.rectangle([x + px - 1, y + 23, x + px + 6, y + 33], fill=col)
        d.line([(x + px + 4, y + 20), (x + px + 10, y + 12)],
               fill=(90, 80, 70), width=1)
        d.rectangle([x + px + 10, y + 12, x + px + 16, y + 16],
                    fill=(255, 210, 0))
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(140, 125, 90))


def _art_dzerzhinsk(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(220, 225, 230))
    # explosives plant: long shed + chimney
    d.rectangle([x + 8, y + 18, x + 66, y + 32], fill=(150, 145, 135))
    d.rectangle([x + 8, y + 14, x + 66, y + 18], fill=(110, 105, 95))
    for wx in range(14, 60, 10):
        d.rectangle([x + wx, y + 21, x + wx + 5, y + 26], fill=(230, 220, 190))
    d.rectangle([x + 72, y + 8, x + 78, y + 32], fill=(120, 115, 110))
    # explosion burst above the plant
    _star(d, x + 40, y + 8, 8, (250, 180, 40))
    _star(d, x + 40, y + 8, 4, (200, 30, 30))
    for ex, ey in ((28, 2), (52, 4), (32, 14)):
        d.line([(x + ex, y + ey), (x + ex + 3, y + ey + 3)],
               fill=(90, 80, 70), width=1)
    d.ellipse([x + 84, y + 2, x + 98, y + 10], fill=(120, 115, 110))
    # missile silhouette, diagonal, nose up right
    d.polygon([(x + 96, y + 28), (x + 128, y + 10), (x + 132, y + 14),
               (x + 102, y + 32)], fill=(70, 65, 60))
    d.polygon([(x + 128, y + 10), (x + 138, y + 8), (x + 132, y + 14)],
              fill=(200, 30, 30))
    d.line([(x + 96, y + 28), (x + 90, y + 32)], fill=(250, 180, 40), width=2)
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(140, 125, 90))


def _art_gaza(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(200, 220, 235))
    # storm cloud + rain
    for cx, cy, cr in ((24, 4, 12), (40, 2, 14), (58, 6, 11)):
        d.ellipse([x + cx - cr, y + cy, x + cx + cr, y + cy + 9],
                  fill=(90, 95, 105))
    for rx in (14, 24, 34, 44, 54, 120, 130):
        d.line([(x + rx, y + 14), (x + rx - 3, y + 22)], fill=(120, 150, 190),
               width=1.5)
    # two tents half-submerged in flood water
    d.polygon([(x + 70, y + 16), (x + 84, y + 26), (x + 98, y + 16)],
              fill=(220, 210, 180))
    d.polygon([(x + 70, y + 16), (x + 84, y + 26), (x + 98, y + 16)],
              outline=(120, 110, 100), width=1)
    d.polygon([(x + 104, y + 18), (x + 116, y + 27), (x + 128, y + 18)],
              fill=(200, 190, 160))
    d.rectangle([x, y + 26, x + w, y + h], fill=(90, 130, 170))
    for wy in (28, 31):
        d.arc([x + 8, y + wy - 3, x + 34, y + wy + 3], 200, 340,
              fill=(200, 225, 240), width=1.5)
        d.arc([x + 104, y + wy - 3, x + 130, y + wy + 3], 200, 340,
              fill=(200, 225, 240), width=1.5)
    # small figure wading, bundle on head
    d.ellipse([x + 10, y + 18, x + 14, y + 22], fill=(90, 70, 55))
    d.rectangle([x + 9, y + 22, x + 15, y + 30], fill=(178, 30, 22))
    d.rectangle([x + 8, y + 15, x + 16, y + 18], fill=(220, 170, 40))
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(120, 150, 170))


def _art_paris_oecd(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(225, 230, 240))
    # globe with meridians
    d.ellipse([x + 8, y + 6, x + 40, y + 32], fill=(140, 180, 205))
    d.ellipse([x + 8, y + 6, x + 40, y + 32], outline=(40, 90, 160), width=1.5)
    d.ellipse([x + 18, y + 6, x + 30, y + 32], outline=(40, 90, 160), width=1)
    d.line([(x + 8, y + 19), (x + 40, y + 19)], fill=(40, 90, 160), width=1)
    d.pieslice([x + 14, y + 10, x + 34, y + 26], 180, 360, fill=(60, 130, 90))
    # rising arrow chart
    d.line([(x + 50, y + 28), (x + 50, y + 10)], fill=(90, 80, 70), width=1)
    d.line([(x + 50, y + 28), (x + 84, y + 28)], fill=(90, 80, 70), width=1)
    d.line([(x + 52, y + 26), (x + 62, y + 18), (x + 70, y + 20),
            (x + 82, y + 8)], fill=(40, 130, 60), width=2)
    d.polygon([(x + 82, y + 8), (x + 74, y + 8), (x + 82, y + 16)],
              fill=(40, 130, 60))
    # Eiffel hint + flag
    d.polygon([(x + 96, y + 32), (x + 106, y + 6), (x + 116, y + 32)],
              fill=(90, 85, 80))
    d.rectangle([x + 100, y + 22, x + 112, y + 25], fill=(70, 65, 60))
    d.line([(x + 126, y + 8), (x + 126, y + 32)], fill=(90, 80, 70), width=1)
    d.rectangle([x + 126, y + 8, x + 138, y + 12], fill=(40, 90, 200))
    d.rectangle([x + 126, y + 12, x + 138, y + 16], fill=(255, 255, 255))
    d.rectangle([x + 126, y + 16, x + 138, y + 20], fill=(200, 30, 40))
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(140, 125, 90))


def _art_seoul(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 200))
    # courthouse with dome + columns
    d.rectangle([x + 8, y + 16, x + 58, y + 32], fill=(215, 200, 160))
    d.pieslice([x + 24, y + 6, x + 44, y + 18], 180, 360, fill=(180, 160, 120))
    for cx in (12, 20, 28, 36, 44, 50):
        d.rectangle([x + cx, y + 18, x + cx + 3, y + 32], fill=(238, 228, 198))
    # gavel on a block
    d.rectangle([x + 70, y + 26, x + 92, y + 30], fill=(120, 95, 70))
    d.line([(x + 76, y + 14), (x + 88, y + 24)], fill=(90, 70, 50), width=2)
    d.rectangle([x + 72, y + 10, x + 84, y + 16], fill=(90, 70, 50))
    # scales of justice
    d.line([(x + 112, y + 8), (x + 112, y + 28)], fill=(90, 80, 70), width=1.5)
    d.line([(x + 100, y + 12), (x + 124, y + 12)], fill=(90, 80, 70), width=1.5)
    d.line([(x + 100, y + 12), (x + 98, y + 20)], fill=(90, 80, 70), width=1)
    d.line([(x + 100, y + 12), (x + 102, y + 20)], fill=(90, 80, 70), width=1)
    d.line([(x + 124, y + 12), (x + 122, y + 20)], fill=(90, 80, 70), width=1)
    d.line([(x + 124, y + 12), (x + 126, y + 20)], fill=(90, 80, 70), width=1)
    d.pieslice([x + 94, y + 18, x + 106, y + 26], 0, 180, fill=(220, 170, 40))
    d.pieslice([x + 118, y + 18, x + 130, y + 26], 0, 180, fill=(220, 170, 40))
    # Korean taegeuk hint: red/blue disc
    d.ellipse([x + 132, y + 4, x + 140, y + 12], fill=(200, 30, 40))
    d.pieslice([x + 132, y + 4, x + 140, y + 12], 0, 180, fill=(40, 90, 200))
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(140, 125, 90))


def _art_hongkong(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(225, 228, 238))
    # harbour skyline with lit windows
    for bx, bh, col in ((8, 26, (90, 95, 110)), (26, 32, (70, 75, 95)),
                        (46, 22, (100, 105, 120)), (62, 30, (80, 85, 100))):
        d.rectangle([x + bx, y + 32 - bh, x + bx + 16, y + 32], fill=col)
        for wy in range(32 - bh + 3, 30, 6):
            d.rectangle([x + bx + 3, y + wy, x + bx + 6, y + wy + 2],
                        fill=(255, 210, 0))
            d.rectangle([x + bx + 10, y + wy, x + bx + 13, y + wy + 2],
                        fill=(255, 210, 0))
    d.rectangle([x, y + 30, x + 80, y + 33], fill=(90, 130, 170))
    # gavel + verdict slip
    d.line([(x + 92, y + 12), (x + 104, y + 22)], fill=(90, 70, 50), width=2)
    d.rectangle([x + 88, y + 8, x + 100, y + 14], fill=(90, 70, 50))
    d.rectangle([x + 86, y + 24, x + 108, y + 28], fill=(120, 95, 70))
    d.rectangle([x + 114, y + 8, x + 136, y + 26], fill=(255, 255, 255))
    d.rectangle([x + 114, y + 8, x + 136, y + 26], outline=(150, 130, 100),
                width=1)
    d.line([(x + 118, y + 13), (x + 132, y + 13)], fill=(40, 90, 160), width=1.5)
    d.line([(x + 118, y + 18), (x + 132, y + 18)], fill=(40, 90, 160), width=1.5)
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(140, 125, 90))


def _art_brussels(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(215, 225, 240))
    # EU flag disc with circle of stars
    d.ellipse([x + 8, y + 4, x + 40, y + 32], fill=(40, 70, 160))
    for i in range(8):
        a = -math.pi / 2 + i * math.pi / 4
        sx = 24 + 11 * math.cos(a)
        sy = 18 + 11 * math.sin(a)
        _star(d, x + sx, y + sy, 1.8, (255, 210, 0))
    # shield with check mark
    d.polygon([(x + 52, y + 8), (x + 76, y + 8), (x + 76, y + 22),
               (x + 64, y + 32), (x + 52, y + 22)], fill=(200, 30, 40))
    d.line([(x + 58, y + 18), (x + 62, y + 22), (x + 72, y + 12)],
           fill=(255, 255, 255), width=2)
    # air-defence missile launching upward
    d.polygon([(x + 92, y + 26), (x + 104, y + 6), (x + 108, y + 26)],
              fill=(70, 65, 60))
    d.polygon([(x + 104, y + 6), (x + 108, y + 2), (x + 110, y + 8)],
              fill=(200, 30, 30))
    d.line([(x + 96, y + 26), (x + 92, y + 32)], fill=(250, 180, 40), width=2)
    d.line([(x + 106, y + 26), (x + 110, y + 32)], fill=(250, 180, 40),
           width=2)
    # small radar dish
    d.pieslice([x + 120, y + 18, x + 136, y + 30], 270, 90,
               fill=(120, 125, 130))
    d.line([(x + 128, y + 24), (x + 128, y + 32)], fill=(90, 80, 70), width=1.5)
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(140, 125, 90))


def _art_bitcoin(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(30, 34, 48))
    # stars
    for sx, sy in ((10, 6), (30, 12), (128, 6), (118, 18)):
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2],
                  fill=(255, 255, 255))
    # gold coin, tilted, with inner ring (no letter)
    d.ellipse([x + 14, y + 6, x + 44, y + 30], fill=(220, 170, 40))
    d.ellipse([x + 14, y + 6, x + 44, y + 30], outline=(150, 110, 20), width=1.5)
    d.ellipse([x + 20, y + 12, x + 38, y + 24], outline=(150, 110, 20),
              width=1.5)
    d.line([(x + 29, y + 8), (x + 29, y + 28)], fill=(150, 110, 20), width=1.5)
    # plunging red arrow
    d.line([(x + 56, y + 6), (x + 76, y + 16), (x + 88, y + 12),
            (x + 104, y + 26)], fill=(220, 60, 50), width=2.5)
    d.polygon([(x + 104, y + 26), (x + 94, y + 24), (x + 102, y + 16)],
              fill=(220, 60, 50))
    # skyscraper silhouette + chart bars falling
    d.rectangle([x + 116, y + 10, x + 128, y + 32], fill=(70, 75, 95))
    d.rectangle([x + 130, y + 18, x + 138, y + 32], fill=(60, 65, 85))
    for wy in range(14, 30, 5):
        d.rectangle([x + 119, y + wy, x + 122, y + wy + 2],
                    fill=(255, 210, 0))
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(90, 100, 110))


def _art_tokyo_def(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(210, 225, 238))
    # fighter jet with contrail
    d.polygon([(x + 8, y + 10), (x + 36, y + 14), (x + 8, y + 18),
               (x + 16, y + 14)], fill=(70, 65, 60))
    d.polygon([(x + 20, y + 8), (x + 28, y + 12), (x + 20, y + 16)],
              fill=(90, 85, 80))
    d.line([(x + 2, y + 14), (x + 8, y + 14)], fill=(255, 255, 255), width=1.5)
    # rising sun disc
    d.ellipse([x + 52, y + 4, x + 66, y + 18], fill=(200, 30, 40))
    for a in range(0, 360, 30):
        aa = math.radians(a)
        d.line([(x + 59 + 9 * math.cos(aa), y + 11 + 9 * math.sin(aa)),
                (x + 59 + 12 * math.cos(aa), y + 11 + 12 * math.sin(aa))],
               fill=(200, 30, 40), width=1)
    # radar screen with sweep + blip
    d.ellipse([x + 78, y + 6, x + 110, y + 30], fill=(20, 60, 40))
    d.ellipse([x + 78, y + 6, x + 110, y + 30], outline=(90, 200, 120),
              width=1)
    d.pieslice([x + 78, y + 6, x + 110, y + 30], 270, 330, fill=(90, 200, 120))
    d.ellipse([x + 90, y + 14, x + 94, y + 18], fill=(120, 230, 150))
    # torii gate hint
    d.rectangle([x + 120, y + 20, x + 122, y + 32], fill=(178, 30, 22))
    d.rectangle([x + 132, y + 20, x + 134, y + 32], fill=(178, 30, 22))
    d.rectangle([x + 118, y + 18, x + 136, y + 20], fill=(178, 30, 22))
    d.rectangle([x + 120, y + 14, x + 134, y + 16], fill=(178, 30, 22))
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(120, 150, 170))


def _art_sydney_breach(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(238, 230, 200))
    # shopping cart
    d.polygon([(x + 8, y + 12), (x + 52, y + 12), (x + 48, y + 26),
               (x + 12, y + 26)], fill=(200, 210, 220))
    d.polygon([(x + 8, y + 12), (x + 52, y + 12), (x + 48, y + 26),
               (x + 12, y + 26)], outline=(120, 120, 120), width=1)
    d.line([(x + 8, y + 12), (x + 2, y + 8)], fill=(120, 120, 120), width=1.5)
    d.ellipse([x + 14, y + 28, x + 19, y + 33], fill=(40, 40, 40))
    d.ellipse([x + 40, y + 28, x + 45, y + 33], fill=(40, 40, 40))
    # groceries in the cart
    d.rectangle([x + 16, y + 6, x + 24, y + 12], fill=(200, 60, 40))
    d.rectangle([x + 28, y + 8, x + 36, y + 12], fill=(60, 130, 90))
    # cracked screen / database panel with crack + padlock
    d.rectangle([x + 66, y + 8, x + 100, y + 30], fill=(40, 50, 60))
    d.line([(x + 78, y + 8), (x + 74, y + 16), (x + 82, y + 20),
            (x + 78, y + 30)], fill=(255, 255, 255), width=1.5)
    d.line([(x + 74, y + 16), (x + 66, y + 14)], fill=(255, 255, 255), width=1)
    d.line([(x + 82, y + 20), (x + 92, y + 24)], fill=(255, 255, 255), width=1)
    d.ellipse([x + 112, y + 12, x + 130, y + 28], fill=(220, 170, 40))
    d.ellipse([x + 112, y + 12, x + 130, y + 28], outline=(150, 110, 20),
              width=1)
    d.rectangle([x + 116, y + 8, x + 126, y + 13], outline=(150, 110, 20),
                width=1.5)
    d.ellipse([x + 119, y + 18, x + 123, y + 22], fill=(40, 40, 40))
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(150, 130, 95))


def _art_banjul(d, x, y, w, h, reg):
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 198))
    # ballot box with a slip going in
    d.rectangle([x + 10, y + 18, x + 44, y + 32], fill=(120, 95, 70))
    d.rectangle([x + 10, y + 16, x + 44, y + 19], fill=(90, 70, 50))
    d.polygon([(x + 22, y + 6), (x + 28, y + 6), (x + 26, y + 16),
               (x + 20, y + 16)], fill=(255, 255, 255))
    d.line([(x + 23, y + 10), (x + 27, y + 10)], fill=(40, 90, 160), width=1)
    # sun + savanna tree
    d.ellipse([x + 56, y + 4, x + 70, y + 16], fill=(230, 120, 40))
    for a in range(0, 360, 45):
        aa = math.radians(a)
        d.line([(x + 63 + 9 * math.cos(aa), y + 10 + 9 * math.sin(aa)),
                (x + 63 + 12 * math.cos(aa), y + 10 + 12 * math.sin(aa))],
               fill=(230, 120, 40), width=1)
    d.line([(x + 86, y + 12), (x + 86, y + 32)], fill=(90, 80, 60), width=1.5)
    d.ellipse([x + 78, y + 6, x + 94, y + 12], fill=(60, 110, 60))
    # Gambian flag on a pole
    d.line([(x + 106, y + 6), (x + 106, y + 32)], fill=(90, 80, 70), width=1.5)
    d.rectangle([x + 106, y + 6, x + 132, y + 11], fill=(200, 30, 40))
    d.rectangle([x + 106, y + 11, x + 132, y + 14], fill=(255, 255, 255))
    d.rectangle([x + 106, y + 14, x + 132, y + 17], fill=(40, 90, 200))
    d.rectangle([x + 106, y + 17, x + 132, y + 20], fill=(255, 255, 255))
    d.rectangle([x + 106, y + 20, x + 132, y + 25], fill=(0, 130, 60))
    d.rectangle([x, y + h - 3, x + w, y + h], fill=(150, 130, 95))


ART = {
    "wamena": _art_wamena,
    "caracas": _art_caracas,
    "dzerzhinsk": _art_dzerzhinsk,
    "gaza": _art_gaza,
    "paris_oecd": _art_paris_oecd,
    "seoul": _art_seoul,
    "hongkong": _art_hongkong,
    "brussels": _art_brussels,
    "bitcoin": _art_bitcoin,
    "tokyo_def": _art_tokyo_def,
    "sydney_breach": _art_sydney_breach,
    "banjul": _art_banjul,
}

# -------------------------------------------------------------------- data
TOP3 = [
    dict(kicker="AMERICAS · WASHINGTON",
         title="US jobs shock: payrolls fall 6,000",
         body="Payrolls fall 6,000 in November, the first drop in four "
              "months, as unemployment dips to 4.0%. Revisions cut "
              "78,000 more.",
         source="BLS · WSJ · REUTERS", art="jobs",
         chip1="WASHINGTON", chip2="-6,000 JOBS"),
    dict(kicker="ASIA · MUMBAI",
         title="RBI hikes repo rate to 6.00%",
         body="India's central bank surprises with a 50-point hike to "
              "6.00%, a 5-1 vote, as inflation tops its 6% band.",
         source="REUTERS · WSJ", art="rbi",
         chip1="MUMBAI", chip2="RATE 6.00%"),
    dict(kicker="EUROPE · SAROV",
         title="Blast kills five at Sarov nuclear site",
         body="A gunpowder charge detonates at Russia's Sarov "
              "nuclear-weapons centre, killing five staff. Radiation "
              "is normal.",
         source="CNN · REUTERS · BBC", art="sarov",
         chip1="SAROV", chip2="5 KILLED"),
]

# big: "NUM WORD" (number 20pt + word 11pt) or a lone word auto-sized
# to fit the 142px figure column.
MEDIUM = [
    dict(n=4, region="ASIA", big="62 KILLED",
         title="Papua toll rises to 62",
         body="Papua toll now 62.", tag="CONFIRMED",
         art="wamena"),
    dict(n=5, region="AMERICAS", big="2-YEAR EXILE",
         title="Gonzalez back after exile",
         body="Gonzalez back in Caracas.", tag="CONFIRMED",
         art="caracas"),
    dict(n=6, region="EUROPE", big="SVERDLOV",
         title="Ukraine hits Sverdlov plant",
         body="Sverdlov plant hit.", tag="CONFIRMED",
         art="dzerzhinsk"),
    dict(n=7, region="MIDDLE EAST", big="1.4M IN TENTS",
         title="Gaza floods, UN aid plea",
         body="Gaza floods, aid plea.", tag="CONFIRMED",
         art="gaza"),
    dict(n=8, region="WORLD", big="3.2% GROWTH",
         title="OECD lifts growth to 3.2%",
         body="OECD lifts growth to 3.2%.", tag="CONFIRMED",
         art="paris_oecd"),
    dict(n=9, region="ASIA", big="23 YEARS",
         title="Yoon term cut to 23 years",
         body="Yoon term cut to 23 years.", tag="CONFIRMED",
         art="seoul"),
    dict(n=10, region="ASIA", big="LIFE TERMS",
         title="Choi killers get life terms",
         body="Choi killers get life.", tag="CONFIRMED",
         art="hongkong"),
    dict(n=11, region="EUROPE", big="1.79BN EUROS",
         title="EU sends 1.79bn euros",
         body="EU sends 1.79bn euros.", tag="CONFIRMED",
         art="brussels"),
    dict(n=12, region="WORLD", big="$50,001",
         title="Bitcoin below $50,000",
         body="Bitcoin below $50,000.", tag="CONFIRMED",
         art="bitcoin"),
    dict(n=13, region="ASIA", big="70TN YEN",
         title="Japan plans defence hike",
         body="Japan plans defence hike.", tag="REPORTED",
         art="tokyo_def"),
    dict(n=14, region="OCEANIA", big="14M RECORDS",
         title="Woolworths breach hits 14m",
         body="Woolworths breach, 14m.", tag="CONFIRMED",
         art="sydney_breach"),
    dict(n=15, region="AFRICA", big="SATURDAY",
         title="Gambia votes on Saturday",
         body="Gambia votes Saturday.", tag="CONFIRMED",
         art="banjul"),
]

# (n, place, text, flag code)
# #16-27 confirmed by list research; #28-45 filled by the second
# list round (TODO placeholders replaced before build).
LIST = [
    (16, "Gqeberha", "Bavuma back for England Tests", "ZA"),
    (17, "Sydney", "NSW ends native forest logging", "AU"),
    (18, "San Salvador", "economy booms after crackdown", "SV"),
    (19, "London", "OECD lifts UK growth outlook", "GB"),
    (20, "London", "US warns UK over BBC levy", "GB"),
    (21, "Nagpur", "Baroda reach domestic T20 final", "IN"),
    (22, "Canberra", "dietary guidelines cap red meat", "AU"),
    (23, "Melbourne", "Monash IVF breach exposes data", "AU"),
    (24, "Derby", "Alstom wins 1.7bn train deal", "GB"),
    (25, "London", "Wegovy backed for liver disease", "GB"),
    (26, "Washington", "Fed hike odds hit 88%", "US"),
    (27, "Portland", "Blazers rally past Jazz", "US"),
    (28, "San Francisco", "DoorDash data hit in AI attack", "US"),
    (29, "Las Vegas", "driverless Uber robotaxis start", "US"),
    (30, "New York", "Anthropic joins Nasdaq-100", "US"),
    (31, "Paris", "Mistral unveils crash-sim AI", "FR"),
    (32, "Zurich", "Swiss Re outlook disappoints", "CH"),
    (33, "Rome", "UN food prices ease", "IT"),
    (34, "Brussels", "eurozone retail sales rebound", "BE"),
    (35, "Beijing", "DeepSeek may curb top models", "CN"),
    (36, "Bengaluru", "Flipkart names Bhagat CEO", "IN"),
    (37, "Mumbai", "Tata Sons plans 2027 listing", "IN"),
    (38, "New Delhi", "Anthropic plans India AI lab", "IN"),
    (39, "London", "bond yields fall on crypto fears", "GB"),
    (40, "Munich", "Olivaw wins robot seed round", "DE"),
    (41, "Gelephu", "Thailand beat Maldives in T20I", "TH"),
    (42, "Nairobi", "Warriors win Super 90 opener", "KE"),
    (43, "Abu Dhabi", "F1 finale practice begins", "AE"),
    (44, "San Francisco", "OpenAI sales trail targets", "US"),
    (45, "Tokyo", "yen faces intervention risk", "JP"),
]

DATE_CHECK = [
    ("Kyiv mall missile strike kills four", "3 DEC"),
    ("Tanker hits mine in Strait of Hormuz", "3 DEC"),
    ("Bitcoin $52k, NSA quantum warning", "3 DEC"),
    ("Jensen Huang grilled by Senate", "3 DEC"),
    ("Kremlin bogus Burnham-Macron transcript", "3 DEC"),
    ("EU asylum relocation pool 30,000", "3 DEC"),
    ("Serbia SNS presidential boycott", "3 DEC"),
    ("Germany summons Russian envoy", "3 DEC"),
]

NUMBERS = [
    ("-6,000", "jobs lost in November"),
    ("6.00%", "RBI repo rate after hike"),
    ("62", "killed in Papua unrest"),
    ("$50,001", "Bitcoin's fresh Friday low"),
]

TIMELINE = [
    ("EARLY HOURS", "Gonzalez lands in Venezuela"),
    ("MORNING", "RBI hikes to 6.00%; Sarov disclosed"),
    ("AFTERNOON", "US jobs: -6,000; OECD lifts growth"),
    ("EVENING", "Bitcoin sinks below $50,000"),
]

# pins: (n, lon, lat). Projection: lon -100..150 -> x 0..300 (1.2 px/deg),
# lat -27..90 -> y 140..0.
PINS = [
    (1, -77.04, 38.90),   # Washington
    (2, 72.88, 19.08),    # Mumbai
    (3, 43.32, 54.93),    # Sarov
    (4, 138.95, -4.10),   # Wamena
    (5, -66.99, 10.60),   # Maiquetia
    (6, 43.45, 56.24),    # Dzerzhinsk
    (7, 34.47, 31.50),    # Gaza City
    (8, 2.35, 48.85),     # Paris
    (9, 126.98, 37.57),   # Seoul
    (10, 114.17, 22.32),  # Hong Kong
    (11, 4.35, 50.85),    # Brussels
    (12, -74.01, 40.71),  # New York
    (13, 139.69, 35.68),  # Tokyo
    (14, 151.21, -33.87), # Sydney (off-frame south-east)
    (15, -16.58, 13.45),  # Banjul
]
# Parked pin centres; PIN_EDGE is the true spot (small dot + leader line).
# Collisions solved: Dzerzhinsk vs Sarov, Seoul vs Tokyo, Brussels vs
# Paris, New York vs Washington, Sydney off-frame (parked at edge).
PIN_OFF = {6: (196, 26), 9: (256, 46), 11: (140, 32), 12: (48, 76),
           14: (284, 126)}
PIN_EDGE = {6: (172.1, 40.5), 9: (272.4, 62.9), 11: (125.2, 47.0),
            12: (31.2, 59.1), 14: (297, 139)}


def project(lon, lat):
    return ((lon + 100) * 1.2, (90 - lat) * 1.2)


def load_map():
    """Render the Natural Earth 110m land layer into a 300x140 image."""
    geo_path = os.path.expanduser(
        "~/workspace/makefun/luis/assets/ne_110m_land.geojson")
    with open(geo_path, "r", encoding="utf-8") as fh:
        geo = json.load(fh)
    layer = Image.new("RGBA", (300 * S, 140 * S), (233, 223, 201, 255))
    md = _ScaledDraw(layer)
    for feat in geo["features"]:
        geom = feat["geometry"]
        polys = []
        if geom["type"] == "Polygon":
            polys = [geom["coordinates"]]
        elif geom["type"] == "MultiPolygon":
            polys = geom["coordinates"]
        for poly in polys:
            for ring in poly:
                pts = [project(lon, lat) for lon, lat in ring]
                if len(pts) >= 3:
                    md.polygon(pts, fill=(206, 189, 152),
                               outline=(160, 140, 105))
    return layer


def draw_pins(d, ox, oy):
    """Draw pins 1-15 on the map at (ox, oy)."""
    for n, lon, lat in PINS:
        tx, ty = project(lon, lat)
        if n in PIN_OFF:
            px, py = PIN_OFF[n]
            ex, ey = PIN_EDGE[n]
            d.line([(ox + px, oy + py), (ox + ex, oy + ey)],
                   fill=(120, 110, 100), width=1)
            d.ellipse([ox + ex - 2, oy + ey - 2, ox + ex + 2, oy + ey + 2],
                      fill=THEME)
        else:
            px, py = tx, ty
        cx, cy = ox + px, oy + py
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=THEME,
                  outline=(255, 255, 255), width=1)
        d.text((cx, cy), str(n), font(SANS_B, 9), (255, 255, 255),
               anchor="mm")

# ------------------------------------------------------------------- layout

# ------------------------------------------------------------------- layout
def _panel(kind):
    """Load a top-3 panel, centre-crop to 306x72 aspect, resize 3x."""
    path = os.path.join(ASSETS, "media-generation-panel-%s-20261204-v1.webp"
                        % kind)
    if not os.path.exists(path):
        raise SystemExit("missing panel: %s" % path)
    im = Image.open(path).convert("RGB")
    w, h = im.size
    ch = int(w * 72 / 306)
    top = (h - ch) // 2
    im = im.crop((0, top, w, top + ch))
    return im.resize((306 * S, 72 * S), Image.LANCZOS)


def _tint(region):
    r, g, b = REGION[region]
    return (int(0.6 * BEIGE[0] + 0.4 * r),
            int(0.6 * BEIGE[1] + 0.4 * g),
            int(0.6 * BEIGE[2] + 0.4 * b))


def _date_size(d):
    """Largest date size (52 down) keeping a >=15px gap to the stats."""
    for size in (52, 50, 48, 46, 44):
        f = font(SERIF_B, size)
        w = d.textlength("Friday 4 December 2026", f)
        if 520 + w / 2 + 15 <= 926:
            return size, f
    return 44, font(SERIF_B, 44)


def draw_masthead(d):
    d.text((520, 16), "THE WORLD'S NEWS OF ONE DAY", font(SANS_B, 13), INK,
           anchor="ma")
    # date block
    d.rectangle([18, 22, 108, 96], fill=THEME)
    d.text((63, 26), "DEC", font(SANS_B, 13), (255, 255, 255), anchor="ma")
    d.text((63, 40), "4", font(SERIF_B, 44), (255, 255, 255), anchor="ma")
    d.text((63, 82), "FRI · 2026", font(SANS_B, 11), (255, 255, 255),
           anchor="ma")
    d.rectangle([18, 96, 108, 99], fill=STEEL)  # steel accent strip
    # date + stats
    size, f_date = _date_size(d)
    d.text((520, 38), "Friday 4 December 2026", f_date, INK, anchor="ma")
    d.line([(926, 30), (926, 92)], fill=LIGHT, width=1)
    d.text((1006, 32), "45 STORIES", font(SANS_B, 13), INK, anchor="ra")
    d.text((1006, 52), "7 REGIONS", font(SANS_B, 13), INK, anchor="ra")
    d.text((1006, 72), "ALL FROM TODAY", font(SANS_B, 11), GREY, anchor="ra")
    d.line([(18, 104), (1006, 104)], fill=INK, width=2)


def draw_numbers(d):
    d.rectangle([18, 108, 1006, 164], fill=TINT, outline=GRID, width=1)
    d.text((30, 128), "THE DAY IN NUMBERS:", font(SANS_B, 13), THEME)
    for i, (num, label) in enumerate(NUMBERS):
        sx = 240 + i * 190
        if i:
            d.line([(sx - 14, 116), (sx - 14, 158)], fill=LIGHT, width=1)
        d.text((sx, 116), num, font(SERIF_B, 26), INK)
        d.text((sx, 148), label, font(SANS, 11), GREY)


def draw_timeline(d):
    f_time = font(SANS_B, 10)
    f_txt = font(SANS, 10)
    sep = "    ·    "
    total = sum(d.textlength(t, f_time) + d.textlength(" " + txt, f_txt)
                for t, txt in TIMELINE)
    total += (len(TIMELINE) - 1) * d.textlength(sep, f_txt)
    x = (W - total) / 2
    for i, (t, txt) in enumerate(TIMELINE):
        d.text((x, 168), t, f_time, THEME)
        x += d.textlength(t, f_time)
        d.text((x, 168), " " + txt, f_txt, INK)
        x += d.textlength(" " + txt, f_txt)
        if i < len(TIMELINE) - 1:
            d.text((x, 168), sep, f_txt, GREY)
            x += d.textlength(sep, f_txt)


def draw_top3(d, im, idx, story):
    x = 18 + idx * 334
    y = 182
    d.rectangle([x, y, x + 318, y + 192], fill=CARD, outline=GRID, width=1)
    panel = _panel(story["art"])
    im.paste(panel, (int((x + 6) * S), int((y + 6) * S)))
    # chips on the art
    for cx, cy, txt in ((x + 12, y + 12, story["chip1"]),
                        (x + 12, y + 56, story["chip2"])):
        f = font(SANS_B, 9)
        w = d.textlength(txt, f) + 10
        d.rectangle([cx, cy, cx + w, cy + 14], fill=THEME)
        d.text((cx + 5, cy + 2), txt, f, (255, 255, 255))
    d.text((x + 6, y + 82), story["kicker"], font(SANS_B, 11), THEME)
    headline(d, x + 6, y + 96, story["title"], font(SERIF_B, 18), 306, INK, 19)
    paragraph(d, x + 6, y + 136, story["body"], font(SERIF, 12), 306, INK,
              14, max_lines=3)
    d.text((x + 6, y + 182), story["source"], font(SANS_B, 9), GREY)


def _big_figure(d, x, y, big):
    """Draw the big figure, auto-shrinking a lone word to fit 142px."""
    parts = big.split(" ", 1)
    if len(parts) == 2 and parts[0][0].isdigit():
        f_num = font(SERIF_B, 20)
        f_wd = font(SANS_B, 11)
        nw = d.textlength(parts[0], f_num)
        d.text((x, y), parts[0], f_num, THEME)
        d.text((x + nw + 5, y + 7), parts[1], f_wd, INK)
    else:
        for size in (20, 19, 18, 17, 16, 15, 14, 13, 12):
            f = font(SERIF_B, size)
            if d.textlength(big, f) <= 142:
                break
        d.text((x, y), big, f, THEME)


def draw_medium(d, im, idx, story):
    col, row = idx % 6, idx // 6
    x = 18 + col * 166
    y = 380 + row * 159
    w = 158
    d.rectangle([x, y, x + w, y + 153], fill=CARD, outline=GRID, width=1)
    # illustration strip + region tint (proper alpha composite, so the
    # art stays visible under the wash)
    ART[story["art"]](d, x + 8, y + 8, 142, 36, story["region"])
    strip = Image.new("RGBA", (142 * S, 36 * S),
                      _tint(story["region"]) + (72,))
    im.alpha_composite(strip, ((x + 8) * S, (y + 8) * S))
    d.rectangle([x + 8, y + 8, x + 150, y + 44], outline=GRID, width=0.7)
    # big figure, then headline, one-line body, tag
    _big_figure(d, x + 8, y + 50, story["big"])
    headline(d, x + 8, y + 74, story["title"], font(SERIF_B, 14), 142, INK, 17)
    d.text((x + 8, y + 110), story["body"], font(SANS, 11), INK)
    d.line([(x + 8, y + 128), (x + 150, y + 128)], fill=LIGHT, width=1)
    d.text((x + 8, y + 132), story["tag"], font(SANS_B, 9),
           REGION[story["region"]])


def draw_map_box(d, im):
    d.rectangle([18, 722, 318, 862], fill=(233, 223, 201), outline=GRID,
                width=1)
    im.paste(load_map(), (18 * S, 722 * S))
    d.text((28, 730), "WHERE IT HAPPENED", font(SANS_B, 13), THEME)
    draw_pins(d, 18, 722)
    d.rectangle([18, 722, 318, 862], outline=GRID, width=1)


def draw_date_check(d):
    d.rectangle([18, 882, 318, 994], fill=CARD, outline=GRID, width=1)
    d.text((28, 889), "DATE CHECK — LEFT OUT AS OLDER NEWS",
           font(SANS_B, 11), THEME)
    for i, (txt, when) in enumerate(DATE_CHECK):
        y = 904 + i * 11
        d.rectangle([28, y + 3, 32, y + 7], fill=THEME)
        d.text((36, y), txt, font(SANS, 10), INK)
        d.text((308, y), when, font(SANS_B, 10), THEME, anchor="ra")


def draw_list(d):
    d.rectangle([330, 700, 1006, 994], fill=CARD, outline=GRID, width=1)
    d.text((340, 708), "ALSO ON", font(SANS_B, 13), THEME)
    d.line([(340, 726), (996, 726)], fill=LIGHT, width=1)
    d.text((340, 732), "AMERICAS · AFRICA · MIDDLE EAST · OCEANIA",
           font(SANS_B, 10), GREY)
    d.text((668, 732), "EUROPE · ASIA · WORLD", font(SANS_B, 10), GREY)
    for i, (n, place, text, code) in enumerate(LIST):
        col = 0 if i < 15 else 1
        cx = 340 if col == 0 else 668
        cw = 316 if col == 0 else 328
        y = 750 + (i % 15) * 16
        if i % 2 == 1:
            d.rectangle([cx, y - 2, cx + cw, y + 14], fill=ZEBRA)
        d.text((cx, y), "%d." % n, font(SANS_B, 11), THEME)
        flag(d, cx + 24, y + 1, code)
        d.text((cx + 44, y), "%s: %s" % (place, text), font(SANS_B, 11), INK)


def draw_footer(d):
    d.line([(18, 998), (1006, 998)], fill=INK, width=1.5)
    src1 = ("Every story here happened, or was first reported, on "
            "Friday 4 December 2026.")
    src2 = (" Sources: Reuters, AP, BBC, CNN, Al Jazeera, "
            "Guardian, UN News and others.")
    f1 = font(SERIF_B, 12)
    f2 = font(SERIF, 12)
    d.text((18, 1004), src1, f1, INK)
    d.text((18 + d.textlength(src1, f1), 1004), src2, f2, INK)

# ---------------------------------------------------------------- validation
def validate():
    """Measure every text block; return a list of overflow warnings."""
    warns = []
    probe = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    d = _ScaledDraw(probe)

    # masthead date vs stats gap
    size, f_date = _date_size(d)
    gap = 926 - (520 + d.textlength("Friday 4 December 2026", f_date) / 2)
    if gap < 15:
        warns.append("masthead date gap %.0fpx < 15px at size %d" % (gap, size))

    for i, s in enumerate(TOP3):
        n = len(wrap(d, s["title"], font(SERIF_B, 18), 306))
        if n > 2:
            warns.append("top3 %d headline wraps to %d lines" % (i + 1, n))
        n = len(wrap(d, s["body"], font(SERIF, 12), 306))
        if n > 3:
            warns.append("top3 %d body wraps to %d lines" % (i + 1, n))
    for s in MEDIUM:
        n = len(wrap(d, s["title"], font(SERIF_B, 14), 142))
        if n > 2:
            warns.append("medium %d headline wraps to %d lines: %r"
                         % (s["n"], n, s["title"]))
        bw = d.textlength(s["body"], font(SANS, 11))
        if bw > 142:
            warns.append("medium %d body %.0fpx > 142px: %r"
                         % (s["n"], bw, s["body"]))
        parts = s["big"].split(" ", 1)
        if len(parts) == 2 and parts[0][0].isdigit():
            fw = (d.textlength(parts[0], font(SERIF_B, 20)) + 5
                  + d.textlength(parts[1], font(SANS_B, 11)))
        else:
            fw = min(d.textlength(s["big"], font(SERIF_B, sz))
                     for sz in (20, 19, 18, 17, 16, 15, 14, 13, 12)
                     if d.textlength(s["big"], font(SERIF_B, sz)) <= 142)
        if fw > 142:
            warns.append("medium %d big figure %.0fpx > 142px: %r"
                         % (s["n"], fw, s["big"]))
        tw = d.textlength(s["tag"], font(SANS_B, 9))
        if tw > 142:
            warns.append("medium %d tag %.0fpx > 142px: %r"
                         % (s["n"], tw, s["tag"]))
    for i, (n, place, text, code) in enumerate(LIST):
        w = d.textlength("%s: %s" % (place, text), font(SANS_B, 11))
        lim = 272 if i < 15 else 284
        if w > lim:
            warns.append("list %d row %.0fpx > %dpx: %r"
                         % (n, w, lim, "%s: %s" % (place, text)))
    for txt, when in DATE_CHECK:
        w = d.textlength(txt, font(SANS, 10)) + 8 + d.textlength(
            when, font(SANS_B, 10))
        if w > 272:
            warns.append("date-check %.0fpx > 272px: %r" % (w, txt))
    f1, f2 = font(SERIF_B, 12), font(SERIF, 12)
    src1 = ("Every story here happened, or was first reported, on "
            "Friday 4 December 2026.")
    src2 = (" Sources: Reuters, AP, BBC, CNN, Al Jazeera, "
            "Guardian, UN News and others.")
    if d.textlength(src1, f1) + d.textlength(src2, f2) > 988:
        warns.append("footer source line too wide")
    for num, label in NUMBERS:
        if d.textlength(label, font(SANS, 11)) > 180:
            warns.append("numbers label too wide: %r" % label)
    # timeline strip must fit the page width
    f_time, f_txt = font(SANS_B, 10), font(SANS, 10)
    total = sum(d.textlength(t, f_time) + d.textlength(" " + txt, f_txt)
                for t, txt in TIMELINE)
    total += (len(TIMELINE) - 1) * d.textlength("    ·    ", f_txt)
    if total > 988:
        warns.append("timeline strip %.0fpx > 988px" % total)
    return warns


def build():
    im = Image.new("RGBA", (W * S, H * S), PAPER + (255,))
    d = _ScaledDraw(im)
    draw_masthead(d)
    draw_numbers(d)
    draw_timeline(d)
    for i, s in enumerate(TOP3):
        draw_top3(d, im, i, s)
    for i, s in enumerate(MEDIUM):
        draw_medium(d, im, i, s)
    d.line([(18, 694), (1006, 694)], fill=INK, width=1)
    draw_map_box(d, im)
    draw_date_check(d)
    draw_list(d)
    draw_footer(d)
    # downscale the 3x supersampled canvas to the final 1024x1024
    return im.convert("RGB").resize((W, H), Image.LANCZOS)


if __name__ == "__main__":
    import hashlib
    warns = validate()
    for w in warns:
        print("WARN:", w)
    if not warns:
        print("validation: no overflow warnings")
    img = build()
    img.save(OUT, optimize=True)
    size = os.path.getsize(OUT)
    with open(OUT, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    print("wrote %s  %dx%d  %d bytes  sha256 %s"
          % (OUT, img.size[0], img.size[1], size, digest))
    if size >= 1024 * 1024:
        print("WARN: PNG >= 1 MiB")
        sys.exit(2)
