"""Placeholder art for the Divination mockup (32x32 sprites as ArtGen's: core.render adds the dark outline). Run from the repo's
root: python3 mockups/divination/sprites.py. Writes art/*.png; scenes.py draws the big pictures."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art.core import STYLES, hexc, render, shade  # noqa: E402

OUT = os.path.join(HERE, "art")
#        dark, middle, light, core
TONES = {"verdant": ("#2f7a34", "#5cc24a", "#a8ec78", "#f0ffd0"), "tidal": ("#1f5f9e", "#3fa0e4", "#8cd8fa", "#eafcff"),
         "deep": ("#a04e18", "#e88a30", "#ffc460", "#fff2c0"), "shade": ("#4a2f86", "#8458c8", "#bd94f0", "#f0e0ff"),
         "feral": ("#8e2224", "#dc4a3e", "#ff9476", "#ffe4d0"), "astral": ("#8a7a3a", "#e4cc66", "#fff0a4", "#ffffff")}
T = {k: [hexc(c) for c in v] for k, v in TONES.items()}
STONE, STONE_D, STONE_L = hexc("#7c7a80"), hexc("#55535c"), hexc("#a5a3a8")
WOOD, WOOD_D, WOOD_L = hexc("#8a5a32"), hexc("#5a3b1f"), hexc("#b98350")
GOLD, GOLD_D = hexc("#e2b254"), hexc("#a87a2c")

EMBLEM = {
    "verdant": ["....###....", "..#######..", ".##oo#####.", ".#o######d.", "###o####dd#", ".######ddd.", "..##ttddd..", "....ttt....", ".....t.....", ".....t.....", "...ttttt..."],
    "tidal": ["...........", "....oooo...", "..oo##.oo..", ".o###...o..", ".o##....o..", "o###.......", "o###.....oo", "o####...o##", "o#########d", ".########d.", "..ddddddd.."],
    "deep": ["..ooooooo..", ".oo#####dd.", "ooo#####ddd", "ooooooooooo", ".oo#####dd.", "..o#####d..", "...o###d...", "....o#d....", ".....d.....", "...........", "..........."],
    "shade": ["o.........o", "oo.......oo", "ooo#####ooo", "o#########d", "##xx###xx##", "#xxxx#xxxx#", "##xx###xx#d", ".####d####.", "..##d.d##..", "....d.d....", "..........."],
    "feral": ["..o...o...o", ".oo..oo..oo", ".o#..o#..o#", ".##..##..##", ".##..##..##", "o#..o#..o#.", "##..##..##.", "##..##..##.", "#d..#d..#d.", "d...d...d..", "..........."],
    "astral": [".....o.....", ".....o.....", ".o..ooo..o.", "..o.ooo.o..", "...o###o...", "ooooo#ooooo", "...o###o...", "..o.ooo.o..", ".o..ooo..o.", ".....o.....", ".....o....."]}


def stamp(d, rows, x, y, t):
    c = {"o": t[2], "#": t[1], "d": t[0], "t": WOOD_L, "x": (20, 12, 30, 255)}
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in c:
                d.point((x + i, y + j), fill=c[ch])


def spark(d, x, y, c, r=1):
    d.line((x - r, y, x + r, y), fill=c)
    d.line((x, y - r, x, y + r), fill=c)


def rod(c):
    """The skill's icon: a forked hazel rod, its tip lit."""
    d, L, G = c.d, hexc("#4fd3d8"), hexc("#c8fbfa")
    for a, b in (((3, 17), (16, 15)), ((13, 29), (17, 15))):
        d.line((*a, *b), fill=WOOD_D, width=5)
    d.line((16, 16, 24, 8), fill=WOOD_D, width=5)
    for a, b in (((3, 17), (16, 15)), ((13, 29), (17, 15)), ((16, 16), (24, 8))):
        d.line((*a, *b), fill=WOOD, width=3)
    for a, b in (((3, 16), (15, 14)), ((12, 28), (15, 17)), ((16, 14), (23, 7))):
        d.line((*a, *b), fill=WOOD_L, width=1)
    for y in (24, 26):  # bound grips
        d.line((12, y, 15, y), fill=hexc("#c9566b"))
    d.line((5, 15, 5, 18), fill=hexc("#c9566b"))
    d.line((7, 15, 7, 18), fill=hexc("#c9566b"))
    d.ellipse((20, 2, 28, 10), fill=hexc("#2a8f9c"))
    d.ellipse((21, 3, 27, 9), fill=L)
    d.ellipse((22, 4, 25, 7), fill=G)
    spark(d, 17, 4, G)
    spark(d, 29, 14, G)


def energy(k):
    """A wisp of one energy: a flame-like drop with its own mark in the middle and specks around it."""
    def draw(c):
        d, t = c.d, T[k]
        for g, col in ((0, t[0]), (1, t[1]), (3, t[2])):
            d.ellipse((6 + g, 10 + g, 25 - g, 29 - g), fill=col)
            d.polygon([(7 + g, 17), (12 + g / 2, 8 + g), (20 - g / 2, 1 + g * 2), (18, 8 + g), (25 - g, 17)], fill=col)
        d.ellipse((11, 15, 20, 24), fill=t[3])
        m, x, y = t[0], 15, 19
        if k == "verdant":
            d.polygon([(12, 22), (13, 18), (18, 16), (18, 20), (15, 22)], fill=m)
        elif k == "tidal":
            for q in (17, 20):
                d.line([(12, q + 1), (14, q), (16, q + 1), (18, q), (19, q + 1)], fill=m)
        elif k == "deep":
            d.polygon([(15, 16), (18, 19), (15, 23), (12, 19)], fill=m)
        elif k == "shade":
            d.ellipse((12, 17, 19, 22), fill=m)
            d.rectangle((15, 18, 16, 21), fill=t[3])
        elif k == "feral":
            for q in (12, 15, 18):
                d.line((q + 1, 17, q - 1, 22), fill=m)
        else:
            spark(d, x, y, m, 3)
            spark(d, x, y, t[1], 1)
        for px, py in ((4, 9), (27, 8), (24, 4)):
            d.rectangle((px, py, px + 1, py + 1), fill=t[2])
    return draw


def omen(k):
    """An omen card: a gold-edged card in the energy's colour with its sign."""
    def draw(c):
        d, t = c.d, T[k]
        d.rectangle((5, 1, 26, 30), fill=GOLD_D)
        d.rectangle((5, 1, 25, 29), fill=GOLD)
        t0 = hexc("#3a4a9e") if k == "astral" else t[0]  # stars on a night sky, not on brown
        back = shade(t0, 0.42)
        d.rectangle((7, 3, 24, 28), fill=back)
        for i in range(16):  # rays from the middle
            a = i * math.tau / 16
            if i % 2:
                d.line((15.5 + 6 * math.cos(a), 15.5 + 6 * math.sin(a), 15.5 + 8.4 * math.cos(a), 15.5 + 11.5 * math.sin(a)), fill=shade(t0, 0.85))
        d.ellipse((8, 8, 23, 23), fill=shade(t0, 0.6))
        stamp(d, EMBLEM[k], 10, 10, t)
        for x, y in ((8, 4), (23, 4), (8, 27), (23, 27)):
            d.point((x, y), fill=GOLD)
        for y in (5, 26):
            d.point((15, y), fill=t[2])
            d.point((16, y), fill=t[2])
    return draw


def plume(d, t, x, top, bottom, w, seed=0):
    """Light welling up out of the ground: wide and strong at the foot, breaking into motes."""
    n = bottom - top
    for y in range(top, bottom + 1):
        p = (bottom - y) / n
        q = w * (1 - p) ** 0.7
        s = 1.6 * math.sin(y * 0.55 + seed)
        for g, col in ((1.0, t[0]), (0.72, t[1]), (0.4, t[2]), (0.16, t[3])):
            h = q * g
            if h >= 0.5:
                d.line((round(x + s - h), y, round(x + s + h), y), fill=col)


def rock(d, x0, y0, x1, y1, c=STONE):
    d.polygon([(x0, y1), (x0 + 1, y0 + 2), ((x0 + x1) // 2, y0), (x1 - 1, y0 + 3), (x1, y1)], fill=shade(c, 0.72))
    d.polygon([(x0 + 1, y1 - 1), (x0 + 2, y0 + 3), ((x0 + x1) // 2, y0 + 1), (x1 - 3, y0 + 4), (x1 - 3, y1 - 1)], fill=c)
    d.line((x0 + 2, y0 + 3, (x0 + x1) // 2, y0 + 1), fill=shade(c, 1.3))


def pool(d, t, box):
    x0, y0, x1, y1 = box
    d.ellipse((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=shade(t[0], 0.6))
    d.ellipse(box, fill=t[0])
    d.ellipse((x0 + 2, y0 + 1, x1 - 2, y1 - 1), fill=t[1])


def spring(k):
    def draw(c):
        d, t = c.d, T[k]
        if k == "verdant":  # a ring of mossy stones in the grass
            d.ellipse((1, 22, 30, 30), fill=hexc("#3f6b32"))
            pool(d, t, (8, 22, 23, 28))
            plume(d, t, 15, 4, 25, 6)
            for b in ((1, 17, 7, 27), (24, 16, 30, 27), (5, 25, 11, 30), (20, 25, 26, 30)):
                rock(d, *b)
                d.line((b[0] + 2, b[1] + 1, b[2] - 2, b[1] + 1), fill=hexc("#6aa04a"))
            for x, y in ((8, 9), (22, 6), (24, 12), (6, 13)):
                d.rectangle((x, y, x + 1, y), fill=t[2])
                d.point((x + 1, y - 1), fill=t[1])
        elif k == "tidal":  # a spout between river stones
            pool(d, t, (3, 21, 28, 30))
            d.arc((6, 23, 25, 28), 0, 360, fill=t[2])
            plume(d, t, 15, 7, 25, 4)
            for s in (-1, 1):
                d.line([(15 + s, 8), (15 + s * 5, 6), (15 + s * 8, 10), (15 + s * 9, 16)], fill=t[2], width=2)
                d.line([(15 + s * 3, 8), (15 + s * 6, 9), (15 + s * 7, 14)], fill=t[3])
                d.rectangle((15 + s * 10, 19, 16 + s * 10, 20), fill=t[2])
            rock(d, 0, 22, 7, 30, hexc("#66788a"))
            rock(d, 24, 23, 31, 30, hexc("#66788a"))
        elif k == "deep":  # a copper rock split open
            d.polygon([(1, 29), (3, 17), (10, 9), (20, 7), (28, 15), (30, 29)], fill=hexc("#6b4430"))
            d.polygon([(3, 28), (5, 18), (11, 11), (19, 9), (21, 14), (16, 28)], fill=hexc("#8c5b3e"))
            d.line([(5, 18), (11, 11), (19, 9)], fill=hexc("#b98058"))
            crack = [(17, 6), (14, 12), (18, 16), (13, 21), (16, 29)]
            for w, col in ((7, t[0]), (5, t[1]), (3, t[2]), (1, t[3])):
                d.line(crack, fill=col, width=w)
            for x, y, h in ((6, 27, 6), (25, 27, 8), (22, 28, 4)):
                d.polygon([(x - 2, y), (x, y - h), (x + 2, y)], fill=t[1])
                d.line((x, y - h, x - 1, y), fill=t[3])
            for x, y in ((15, 2), (20, 3), (11, 4)):
                d.rectangle((x, y, x + 1, y + 1), fill=t[2])
        elif k == "shade":  # a dead marsh tree with a light in its hollow
            d.ellipse((1, 24, 30, 30), fill=hexc("#26383a"))
            d.line((4, 27, 12, 27), fill=hexc("#4a6a66"))
            for pts in ([(11, 28), (12, 14), (6, 7), (4, 2)], [(20, 28), (19, 13), (25, 7), (28, 8)], [(16, 14), (17, 6), (15, 1)], [(24, 8), (25, 2)], [(7, 8), (2, 9)]):
                d.line(pts, fill=hexc("#4a4048"), width=3)
            d.polygon([(9, 28), (11, 12), (20, 12), (23, 28)], fill=hexc("#4a4048"))
            d.line((12, 13, 11, 27), fill=hexc("#6e6068"))
            d.ellipse((11, 15, 20, 26), fill=t[0])
            d.ellipse((12, 16, 19, 25), fill=t[1])
            d.ellipse((14, 18, 18, 24), fill=t[2])
            d.ellipse((15, 20, 16, 22), fill=t[3])
            for x, y in ((3, 18), (27, 15), (25, 21)):
                d.rectangle((x, y, x + 1, y + 1), fill=t[2])
                d.point((x, y - 1), fill=t[1])
            for x in (27, 29):
                d.line((x, 29, x, 23), fill=hexc("#5e7a4a"))
        elif k == "feral":  # a standing stone clawed open, bones at its foot
            d.ellipse((1, 24, 30, 30), fill=hexc("#5a4a34"))
            d.polygon([(7, 28), (8, 6), (13, 2), (21, 3), (25, 9), (25, 28)], fill=STONE_D)
            d.polygon([(8, 27), (9, 7), (13, 3), (20, 4), (21, 27)], fill=STONE)
            d.line([(9, 7), (13, 3), (20, 4)], fill=STONE_L)
            for i in (0, 5, 10):
                a, b = (13 + i, 7 + i // 5), (10 + i, 20 + i // 5)
                d.line((a[0] + 1, a[1], b[0] + 1, b[1]), fill=t[0], width=2)
                d.line((*a, *b), fill=t[1])
                d.line((a[0], a[1] + 1, a[0] - 1, a[1] + 6), fill=t[3])
            d.rectangle((2, 24, 7, 27), fill=hexc("#e4dcc4"))
            d.rectangle((3, 28, 6, 28), fill=hexc("#b8ae92"))
            d.point((3, 25), fill=(30, 20, 16, 255))
            d.point((6, 25), fill=(30, 20, 16, 255))
            d.line((25, 27, 30, 25), fill=hexc("#e4dcc4"), width=2)
        else:  # a crater with a sliver of star over it
            d.ellipse((0, 20, 31, 31), fill=hexc("#4e4a5c"))
            d.ellipse((1, 20, 30, 28), fill=hexc("#7a7488"))
            pool(d, t, (6, 22, 25, 27))
            d.polygon([(10, 24), (21, 24), (18, 12), (13, 12)], fill=t[1])
            d.polygon([(13, 24), (18, 24), (17, 12), (14, 12)], fill=t[2])
            d.polygon([(15, 0), (20, 8), (16, 17), (11, 8)], fill=t[1])
            d.polygon([(15, 1), (16, 8), (15, 16), (12, 8)], fill=t[3])
            for x, y in ((5, 8), (26, 6), (24, 15), (7, 16)):
                spark(d, x, y, t[2])
    return draw


def main():
    os.makedirs(OUT, exist_ok=True)
    px = STYLES["pixel"]
    render(rod, px).save(os.path.join(OUT, "rod.png"))
    for k in T:
        for name, f in (("energy", energy), ("spring", spring), ("omen", omen)):
            render(f(k), px).save(os.path.join(OUT, "%s_%s.png" % (name, k)))


if __name__ == "__main__":
    main()
