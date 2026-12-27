"""Draw the site icons (icons/*.png). Usage: python3 build_icons.py <Noto Sans CJK bold .ttc> <Padauk bold .ttf>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

CJK, MY = sys.argv[1:3]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "icons")


def icon(size, scale, rounded, name):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    art = Image.new("RGBA", (S, S), "#0e6b5c")
    d = ImageDraw.Draw(art)
    d.polygon([(S, 0), (S, S), (0, S)], fill="#1f5fbf")
    for ch, path, k, at in (("汉", CJK, .43, -.19), ("က", MY, .60, .19)):
        f = ImageFont.truetype(path, int(S * scale * k), index=2 if path.endswith(".ttc") else 0)
        l, t, r, b = d.textbbox((0, 0), ch, font=f)
        c = S / 2 + S * scale * at
        d.text((c - (l + r) / 2, c - (t + b) / 2), ch, font=f, fill="white")
    mask = Image.new("L", (S, S), 0 if rounded else 255)
    if rounded:
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * .22), fill=255)
    im.paste(art, (0, 0), mask)
    im.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, name))


icon(192, 1, True, "icon-192.png")
icon(512, 1, True, "icon-512.png")
icon(512, .78, False, "maskable-512.png")
icon(180, 1, False, "apple-touch-icon.png")
