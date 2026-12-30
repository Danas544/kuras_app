#!/usr/bin/env python3
"""Draws the signs of the station chains for qml/logos (needs Pillow). They are drawn here, after the colours and the shape of
the real signs, so that one knows the station from afar; no file of a chain is used. The names and signs belong to their owners."""
import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "qml", "logos")
N, K = 112, 8                                             # pixels in the file, and how much larger it is drawn


def disc(colour):
    im = Image.new("RGBA", (N * K, N * K))
    ImageDraw.Draw(im).ellipse((0, 0, N * K - 1, N * K - 1), fill=colour)
    return im, ImageDraw.Draw(im), lambda *p: [(x * N * K / 100, y * N * K / 100) for x, y in p]


def curve(*p, n=24):
    """a Bezier curve through control points"""
    out = []
    for i in range(n + 1):
        q, t = list(p), i / n
        while len(q) > 1: q = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(q, q[1:])]
        out.append(q[0])
    return out


def letter(d, text, size, colour, dy=0, font="segoeuib.ttf"):
    d.text((N * K / 2, N * K * (50 + dy) / 100), text, font=ImageFont.truetype(font, int(size * N * K / 100)), fill=colour, anchor="mm")


def circlek():
    im, d, u = disc("#e1251b")
    d.polygon(u((27, 21), (44, 21), (44, 79), (27, 79)), fill="white"); d.polygon(u((44, 47), (60, 21), (80, 21), (60, 50), (84, 86), (66, 86), (44, 56)), fill="white"); return im


def neste():
    im, d, u = disc("#003c96"); d.polygon(u((27, 26), (42, 26), (60, 56), (60, 26), (73, 26), (73, 70), (59, 70), (40, 40), (40, 70), (27, 70)), fill="white"); d.polygon(u((27, 77), (73, 77), (73, 83), (27, 83)), fill="#6fd3a6"); return im


def viada():
    im, d, u = disc("#d3203a")
    head = curve((6, 72), (24, 44), (42, 42)) + [(50, 36), (55, 42)] + curve((55, 42), (70, 48), (88, 52)) + [(84, 60)] + curve((84, 60), (68, 62), (60, 66)) + curve((60, 66), (50, 78), (54, 99)) + [(34, 97), (14, 84)]
    d.polygon(u(*head), fill="white")
    for a in (((44, 40), (34, 22), (12, 26)), ((52, 40), (48, 16), (26, 10))): d.line(u(*curve(*a)), fill="white", width=int(5.5 * N * K / 100), joint="curve")
    return masked(im)


def baltic():
    im, d, u = disc("#00499c")
    d.polygon(u(*(curve((12, 36), (34, 34), (46, 50)) + curve((46, 50), (62, 40), (90, 46)) + curve((90, 46), (68, 50), (58, 64)) + curve((58, 64), (44, 70), (24, 66)) + curve((24, 66), (38, 62), (40, 54)) + curve((40, 54), (30, 42), (12, 36)))), fill="#f7941d"); return im


def emsi():
    im, d, u = disc("white")
    for y, c in ((22, "#ffdd00"), (42, "#00a551"), (62, "#ed1c24")): d.polygon(u(*(curve((28, y + 2), (44, y + 5), (56, y - 4), (74, y)) + curve((74, y + 15), (56, y + 11), (44, y + 20), (28, y + 17)))), fill=c)
    return im


def jozita():
    im, d, u = disc("#00543c")
    d.polygon(u(*(curve((34, 16), (18, 40), (54, 50), (46, 84)) + curve((46, 84), (12, 60), (18, 34), (34, 16)))), fill="#ffcb3d"); d.polygon(u(*(curve((78, 22), (50, 34), (58, 60), (48, 88)) + curve((48, 88), (86, 68), (64, 44), (78, 22)))), fill="#ffcb3d"); return im


def alausa():
    im, d, u = disc("#84cfd5"); d.polygon(u((50, 17), (82, 74), (50, 62)), fill="#dcdad8"); d.polygon(u((50, 17), (18, 74), (50, 62)), fill="white"); return im


def stateta():
    im, d, u = disc("white")
    d.polygon(u((50, 14), (50, 52), (38, 46)), fill="#f58220"); d.polygon(u((50, 14), (50, 52), (62, 46)), fill="#ed1c24")
    d.polygon(u((16, 76), (50, 54), (50, 68)), fill="#ed1c24"); d.polygon(u((16, 76), (50, 54), (36, 48)), fill="#f58220")
    d.polygon(u((84, 76), (50, 54), (50, 68)), fill="#f58220"); d.polygon(u((84, 76), (50, 54), (64, 48)), fill="#ed1c24"); return im


def ignitis():
    im, d, u = disc("white"); w = int(13 * N * K / 100)
    for a, b, c in (((26, 34), (40, 46), "#00d3b7"), ((74, 34), (60, 46), "#00c4d8"), ((26, 76), (40, 63), "#928df2"), ((74, 76), (60, 63), "#4057e3")): d.line(u(a, b), fill=c, width=w)
    d.polygon(u((44, 16), (56, 16), (56, 28), (44, 28)), fill="#24345f"); return im


def plain(colour, text, ink="white", size=60, **more):
    im, d, u = disc(colour); letter(d, text, size, ink, **more); return im


def masked(im):
    m = Image.new("L", im.size); ImageDraw.Draw(m).ellipse((0, 0, im.width - 1, im.height - 1), fill=255); im.putalpha(m); return im


ALL = dict(circlek=circlek, neste=neste, viada=viada, baltic=baltic, emsi=emsi, jozita=jozita, alausa=alausa, stateta=stateta, ignitis=ignitis,
           orlen=lambda: plain("#e30613", "ORLEN", size=25), saurida=lambda: plain("#0b2f57", "S", size=66, font="georgiab.ttf", dy=-3), trevena=lambda: plain("#5b2a86", "T", "#f6c445", dy=-4))
os.makedirs(OUT, exist_ok=True)
for name, make in ALL.items():
    make().resize((N, N), Image.LANCZOS).save(os.path.join(OUT, name + ".png"), optimize=True)
