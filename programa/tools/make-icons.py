#!/usr/bin/env python3
"""Makes the app's pictures (needs Pillow). The results are in the repository, so this is only needed to change them.

The unit scales the whole canvas, so what is drawn in assets/ takes up only 68 % of it, as in Homebrew and Weather: SIZES."""
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = {"app_pane": (84, 56), "icon": (84, 56), "mini": (80, 54), "tile_icon": (176, 120)}      # canvas, drawing


def pump(n, colour=(255, 255, 255, 255)):
    im = Image.new("RGBA", (n * 4, n * 4))
    d, u = ImageDraw.Draw(im), n * 4 / 24
    box = lambda a, b, c, e, r, f: d.rounded_rectangle((a * u, b * u, c * u, e * u), r * u, fill=f)
    box(5, 3, 14, 20, 1.4, colour); box(3.6, 19, 15.4, 21, .6, colour); box(7, 5.2, 12, 10, .5, (0, 0, 0, 0))
    d.line([(14 * u, 12.5 * u), (16.4 * u, 12.5 * u), (16.4 * u, 17 * u), (19.6 * u, 17 * u), (19.6 * u, 8 * u), (16.8 * u, 5 * u)], fill=colour, width=int(1.5 * u), joint="curve")
    return im.resize((n, n), Image.LANCZOS)


def app_icon(canvas, size):
    s = size * 4
    im = Image.new("RGBA", (s, s))
    for y in range(s):
        k = y / s
        ImageDraw.Draw(im).line((0, y, s, y), fill=tuple(int(a + (b - a) * k) for a, b in zip((58, 134, 224), (20, 62, 130))) + (255,))
    p = pump(int(s * .74)); im.alpha_composite(p, (int(s * .13), int(s * .13)))
    m = Image.new("L", (s, s)); ImageDraw.Draw(m).rounded_rectangle((0, 0, s - 1, s - 1), s * .22, fill=255); im.putalpha(m)
    out = Image.new("RGBA", (canvas, canvas))
    out.alpha_composite(im.resize((size, size), Image.LANCZOS), ((canvas - size) // 2,) * 2)
    return out


def drawn(what, n=64):
    """the icons that the set of the others does not have, white, in a grid of 24"""
    import math
    im = Image.new("RGBA", (n * 8, n * 8)); d, u = ImageDraw.Draw(im), n * 8 / 24
    w, W, none = int(2 * u), (255, 255, 255, 255), (0, 0, 0, 0)
    at = lambda *p: [(x * u, y * u) for x, y in p]
    ring = lambda r, f=None: d.ellipse(at((12 - r, 12 - r), (12 + r, 12 + r)), outline=W, width=w, fill=f)
    star = lambda r: at(*[(12 + (r if k % 2 == 0 else r * .43) * math.sin(k * math.pi / 5), 12.8 - (r if k % 2 == 0 else r * .43) * math.cos(k * math.pi / 5)) for k in range(10)])
    if what == "star": d.polygon(star(10.4), fill=W)
    if what == "star_outline": d.polygon(star(10.4), fill=W); d.polygon(star(6.6), fill=none)
    if what == "list":
        for y in (6, 12, 18): d.rounded_rectangle(at((8, y - 1.1), (21, y + 1.1)), u, fill=W); d.ellipse(at((3, y - 1.5), (6, y + 1.5)), fill=W)
    if what == "around": ring(9.6); ring(4.6); d.ellipse(at((10.4, 10.4), (13.6, 13.6)), fill=W); d.ellipse(at((16, 3), (21, 8)), fill=W)
    if what == "percent":
        d.line(at((6, 18.5), (18, 5.5)), fill=W, width=w)
        for x, y in ((7.2, 7.4), (16.8, 16.6)): d.ellipse(at((x - 3.4, y - 3.4), (x + 3.4, y + 3.4)), outline=W, width=w)
    if what == "navigation": d.polygon(at((12, 2.5), (19.5, 20.8), (12, 17.2), (4.5, 20.8)), fill=W)
    if what == "star_on": d.polygon(star(10.4), fill=(243, 194, 91, 255))
    return im.resize((n, n), Image.LANCZOS)


for name in ("star", "star_on", "star_outline", "list", "around", "percent", "navigation"):
    drawn(name).save(os.path.join(HERE, "qml", "icons", name + ".png"), optimize=True)
pump(160).save(os.path.join(HERE, "qml", "icons", "pump.png"), optimize=True)
for name, (canvas, size) in SIZES.items():
    app_icon(canvas, size).save(os.path.join(HERE, "assets", name + ".png"), optimize=True)
