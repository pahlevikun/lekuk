"""Render the README specimen from the built fonts.

Usage: python3 scripts/specimen.py [FONT_DIR] [OUT_PNG]   (defaults: fonts/ttf, documentation/specimen.png)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "fonts", "ttf")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "documentation", "specimen.png")

INK, MUTED, BG = (17, 17, 17), (120, 120, 120), (250, 249, 246)
W, PAD = 1300, 100
ROWS = [
    ("Bold", 200, "Lekuk"),
    ("Regular", 64, "Geometris, ramah, dibuat dari nol."),
    ("Bold", 64, "Hamburgefonstiv Rakyat"),
    ("Regular", 48, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    ("Regular", 48, "abcdefghijklmnopqrstuvwxyz"),
    ("Bold", 48, "0123456789 @&?!%$\u20ac\u00a3\u00a5 ({[\u201c\u2019\u2013\u2014\u2026]})"),
    ("Regular", 30, "I build mobile, web, and backend software, and I've done this for 10+ years."),
]


def font(style, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, f"Lekuk-{style}.ttf"), size)


heights = [int(size * 1.35) for _, size, _ in ROWS]
img = Image.new("RGB", (W, PAD * 2 + sum(heights) + 40), BG)
d = ImageDraw.Draw(img)
y = PAD
for (style, size, text), h in zip(ROWS, heights):
    d.text((PAD, y + size), text, font=font(style, size), fill=INK, anchor="ls")
    y += h
d.text((PAD, y + 30), "Lekuk Regular & Bold, v1.0.2", font=font("Regular", 24), fill=MUTED, anchor="ls")
img.save(OUT)
print(OUT, img.size)
