"""Placeholder sprites for the Homestead mockup (the real ones go through Tools/ArtGen)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'Tools', 'ArtGen'))
from PIL import Image
from art.core import hexc, shade, render, STYLES

D = os.path.dirname(os.path.abspath(__file__))
oak, oakd, oakl = hexc("#8a5a32"), hexc("#5e3a1e"), hexc("#b07a48")
iron, brass = hexc("#7a7f86"), hexc("#d9ad55")


def chair(c):
    c.rect(0.30, 0.20, 0.40, 0.92, oakd)          # back leg + back post
    c.rect(0.30, 0.20, 0.62, 0.28, oak)           # top rail
    c.rect(0.30, 0.36, 0.62, 0.42, oak)
    c.rect(0.28, 0.56, 0.74, 0.64, oakl)          # seat
    c.rect(0.64, 0.64, 0.72, 0.92, oakd)          # front leg


def table(c):
    c.rect(0.06, 0.46, 0.94, 0.56, oakl)
    c.rect(0.06, 0.56, 0.94, 0.60, oakd)
    c.rect(0.12, 0.60, 0.20, 0.92, oakd)
    c.rect(0.80, 0.60, 0.88, 0.92, oakd)
    c.rect(0.40, 0.36, 0.52, 0.46, hexc("#d8d0c0"))   # a candle
    c.rect(0.44, 0.30, 0.48, 0.36, hexc("#f3cd75"))


def bookshelf(c):
    c.rect(0.16, 0.04, 0.84, 0.96, oakd)
    c.rect(0.20, 0.08, 0.80, 0.92, hexc("#3a2414"))
    cols = ["#a83a32", "#3a6aa8", "#6a8a3a", "#c2a05a", "#7a4aa0", "#3a8a8a"]
    for row, y in enumerate((0.10, 0.38, 0.66)):
        x = 0.22
        for i in range(6):
            w = 0.07 + (i * 7 + row * 3) % 3 * 0.015
            h = 0.22 - ((i + row) % 3) * 0.03
            c.rect(x, y + 0.24 - h, x + w, y + 0.24, hexc(cols[(i + row * 2) % 6]))
            x += w + 0.01
            if x > 0.74: break
        c.rect(0.20, y + 0.24, 0.80, y + 0.28, oak)


def fireplace(c):
    stone, stoned = hexc("#7a7068"), hexc("#4e4640")
    c.rect(0.08, 0.20, 0.92, 0.96, stone)
    c.rect(0.02, 0.16, 0.98, 0.24, stoned)        # mantel
    for y in (0.34, 0.52, 0.70, 0.88):
        c.line([(0.08, y), (0.92, y)], stoned, 0.02)
    c.rect(0.26, 0.42, 0.74, 0.96, hexc("#1a1410"))
    c.ellipse(0.32, 0.62, 0.68, 0.96, hexc("#e0782a"))
    c.ellipse(0.40, 0.70, 0.60, 0.96, hexc("#ffc060"))
    c.rect(0.30, 0.88, 0.70, 0.94, oakd)          # a log


def rug(c):
    c.ellipse(0.02, 0.80, 0.98, 0.98, hexc("#8a2a2a"))
    c.ellipse(0.12, 0.83, 0.88, 0.95, hexc("#c2a05a"))
    c.ellipse(0.22, 0.86, 0.78, 0.92, hexc("#8a2a2a"))


def plant(c):
    c.poly([(0.34, 0.70), (0.66, 0.70), (0.60, 0.94), (0.40, 0.94)], hexc("#b0603a"))
    for a, b in ((0.30, 0.30), (0.50, 0.18), (0.70, 0.32), (0.40, 0.42), (0.62, 0.46)):
        c.ellipse(a - 0.10, b, a + 0.10, b + 0.26, hexc("#5a8a3a"))
    c.line([(0.5, 0.70), (0.5, 0.40)], hexc("#3a5a2a"), 0.03)


def chest(c):
    c.rect(0.14, 0.56, 0.86, 0.94, oak)
    c.rect(0.14, 0.48, 0.86, 0.60, oakl)
    c.rect(0.14, 0.62, 0.86, 0.66, iron)
    c.rect(0.46, 0.60, 0.54, 0.72, brass)


def door(c):
    c.rect(0.18, 0.04, 0.82, 0.98, oakd)          # frame
    c.rect(0.24, 0.08, 0.76, 0.98, oak)
    for x in (0.37, 0.50, 0.63):
        c.line([(x, 0.10), (x, 0.96)], oakd, 0.015)
    c.rect(0.24, 0.30, 0.76, 0.34, iron)
    c.rect(0.24, 0.72, 0.76, 0.76, iron)
    c.circle(0.68, 0.56, 0.03, brass)


def window(c):
    c.rect(0.14, 0.10, 0.86, 0.80, oakd)
    c.rect(0.20, 0.16, 0.80, 0.74, hexc("#2e4a6a"))
    c.ellipse(0.52, 0.22, 0.66, 0.36, hexc("#e8e0c0"))   # moon
    c.rect(0.48, 0.16, 0.52, 0.74, oakd)
    c.rect(0.20, 0.43, 0.80, 0.47, oakd)
    c.rect(0.10, 0.78, 0.90, 0.86, oakl)


def painting(c):
    c.rect(0.16, 0.18, 0.84, 0.72, brass)
    c.rect(0.22, 0.24, 0.78, 0.66, hexc("#3a5a7a"))
    c.poly([(0.22, 0.66), (0.40, 0.40), (0.56, 0.66)], hexc("#5a7a4a"))
    c.poly([(0.44, 0.66), (0.62, 0.36), (0.78, 0.66)], hexc("#4a6a3a"))
    c.circle(0.68, 0.34, 0.05, hexc("#f3cd75"))


def ribbon_board(c):
    c.rect(0.04, 0.14, 0.96, 0.78, oakd)
    c.rect(0.08, 0.18, 0.92, 0.74, hexc("#3a2a5a"))   # felt
    for x in (0.25, 0.50, 0.75):
        c.circle(x, 0.28, 0.025, brass)                # three pegs
    c.rect(0.30, 0.04, 0.70, 0.10, brass)
    c.line([(0.32, 0.10), (0.50, 0.04), (0.68, 0.10)], brass, 0.02)


def rosette(col):
    col = hexc(col)
    def f(c):
        c.poly([(0.36, 0.50), (0.48, 0.52), (0.40, 0.96), (0.32, 0.88)], shade(col, 0.75))
        c.poly([(0.52, 0.52), (0.64, 0.50), (0.68, 0.88), (0.60, 0.96)], shade(col, 0.75))
        c.circle(0.5, 0.36, 0.30, shade(col, 0.8))
        for i in range(12):
            import math
            a = i * math.pi / 6
            c.circle(0.5 + 0.24 * math.cos(a), 0.36 + 0.24 * math.sin(a), 0.07, col)
        c.circle(0.5, 0.36, 0.16, hexc("#f3cd75"))
        c.circle(0.5, 0.36, 0.11, shade(col, 1.2))
    return f


def hammer(c):
    c.line([(0.26, 0.86), (0.62, 0.40)], oak, 0.09)
    c.poly([(0.46, 0.20), (0.62, 0.08), (0.88, 0.36), (0.74, 0.48)], iron)
    c.poly([(0.46, 0.20), (0.40, 0.12), (0.50, 0.06), (0.56, 0.14)], shade(iron, 0.7))


def house(c):
    c.poly([(0.08, 0.48), (0.50, 0.12), (0.92, 0.48)], hexc("#a83a32"))
    c.rect(0.18, 0.46, 0.82, 0.90, hexc("#c2a05a"))
    c.rect(0.42, 0.62, 0.58, 0.90, oakd)
    c.rect(0.24, 0.54, 0.36, 0.66, hexc("#2e4a6a"))
    c.rect(0.64, 0.54, 0.76, 0.66, hexc("#2e4a6a"))
    c.rect(0.68, 0.16, 0.78, 0.34, hexc("#6a5a4a"))


def planks(c):
    for i, y in enumerate((0.62, 0.46, 0.30)):
        c.poly([(0.10, y + 0.10), (0.70, y - 0.10), (0.90, y), (0.30, y + 0.20)], oakl if i % 2 else oak)
        c.line([(0.30, y + 0.20), (0.90, y)], oakd, 0.02)


def nails(c):
    for x, y in ((0.30, 0.30), (0.52, 0.22), (0.70, 0.40), (0.40, 0.55)):
        c.line([(x, y), (x + 0.16, y + 0.32)], iron, 0.04)
        c.ellipse(x - 0.06, y - 0.03, x + 0.06, y + 0.04, shade(iron, 1.3))


SPR = dict(f_chair=chair, f_table=table, f_bookshelf=bookshelf, f_fireplace=fireplace, f_rug=rug, f_plant=plant,
           f_chest=chest, f_door=door, f_window=window, f_painting=painting, f_ribbon_board=ribbon_board,
           ribbon_goblin=rosette("#5a9a3a"), ribbon_bandit=rosette("#b83a32"), ribbon_skeleton=rosette("#c8c8d8"),
           ribbon_troll=rosette("#4a7aa8"), construction=hammer, home=house, plank_oak=planks, nails_iron=nails)
for name, fn in SPR.items():
    render(fn, STYLES["pixel"]).save(os.path.join(D, name + ".png"))


def room(w=272, h=48, path="room_bg.png", tone=1.0):
    """Side-on room: plank wall, wainscot, floorboards. 16 px columns."""
    im = Image.new("RGBA", (w, h))
    px = im.load()
    wall, walld = hexc("#4a3424"), hexc("#3a281a")
    for x in range(w):
        for y in range(h):
            if y < 30:
                c = wall if (x // 8) % 2 == 0 else shade(wall, 0.92)
                if x % 8 == 0: c = walld
                if (x * 7 + y * 3) % 23 == 0: c = shade(c, 0.85)
            elif y < 38:
                c = hexc("#5e3a1e") if y not in (30, 37) else hexc("#2a1a0e")
                if x % 16 == 0: c = hexc("#2a1a0e")
            else:
                c = hexc("#6e4a2a") if ((y - 38) // 3) % 2 == 0 else hexc("#62422a")
                if (x + (y // 3) * 11) % 24 == 0: c = hexc("#3a2414")
            if y == 38: c = hexc("#2a1a0e")
            px[x, y] = shade(c, tone)
    im.save(os.path.join(D, path))


room()
room(path="room_bg2.png", tone=0.8)
