"""Placeholder art for the mockup, into art/: the three bombs (32px items, and small ones for the hand), the bandolier's strap, buckle and loop.
python3 make.py [sheet.png]"""
import os
import random
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../Tools/ArtGen"))
from art.core import STYLES, hexc, render, shade  # noqa: E402

OUT = os.path.join(HERE, "art")
os.makedirs(OUT, exist_ok=True)
save = lambda im, n: im.save(os.path.join(OUT, n + ".png"), optimize=True)
WHITE = (255, 255, 255, 215)


# ---- the bombs, drawn as the game's items are (art/core.py's pixel style) ----
def acid(c):
    """A round flask, brim full, tied over with cloth; it eats a little at its own cork."""
    glass, brew = hexc("#d4e8f0"), hexc("#8fd02c")
    c.ellipse(.22, .88, .78, .98, (0, 0, 0, 60))
    c.circle(.5, .63, .32, shade(glass, .5))
    c.circle(.5, .63, .285, brew)
    c.ellipse(.27, .70, .73, .91, shade(brew, .68))
    c.ellipse(.30, .38, .70, .50, shade(brew, 1.4))
    for x, y, r in ((.62, .60, .045), (.42, .74, .035), (.57, .80, .03), (.68, .72, .025)):
        c.circle(x, y, r, shade(brew, 1.55))
    c.circle(.36, .55, .045, WHITE)
    c.rect(.41, .20, .59, .36, shade(glass, .62))
    c.poly([(.34, .20), (.38, .06), (.62, .06), (.66, .20), (.58, .27), (.42, .27)], hexc("#c8b48c"))
    c.poly([(.38, .06), (.62, .06), (.60, .13), (.40, .13)], hexc("#e6d6b0"))
    c.rect(.36, .20, .64, .245, hexc("#7a4a2a"))


def fire(c):
    """A squat clay pot, cracked from the heat inside, its rag alight."""
    clay = hexc("#a85a36")
    c.ellipse(.20, .88, .80, .98, (0, 0, 0, 60))
    c.circle(.5, .67, .30, clay)
    c.ellipse(.24, .74, .76, .96, shade(clay, .66))
    c.ellipse(.28, .46, .56, .66, shade(clay, 1.25))
    c.line([(.34, .66), (.44, .72), (.42, .82), (.54, .86)], hexc("#ffb02e"), .035)
    c.line([(.60, .58), (.66, .68), (.74, .70)], hexc("#ff8a1e"), .03)
    c.rect(.36, .34, .64, .43, shade(clay, .8))
    c.rect(.34, .32, .66, .37, shade(clay, 1.3))
    c.poly([(.40, .34), (.33, .20), (.42, .22), (.46, .02), (.56, .14), (.62, .08), (.67, .22), (.60, .34)], hexc("#f0641e"))
    c.poly([(.44, .34), (.42, .24), (.48, .14), (.54, .22), (.58, .20), (.57, .34)], hexc("#ffb72e"))
    c.poly([(.47, .34), (.49, .25), (.54, .34)], hexc("#fff0a8"))


def flash(c):
    """A ball of silver powder in a paper shell with brass bands, its fuse spitting."""
    paper, brass = hexc("#dfe3f2"), hexc("#d9a63c")
    c.ellipse(.22, .88, .78, .98, (0, 0, 0, 60))
    c.circle(.48, .64, .31, paper)
    c.ellipse(.24, .72, .74, .95, shade(paper, .72))
    c.circle(.38, .54, .06, WHITE)
    c.rect(.17, .60, .79, .68, brass)
    c.rect(.17, .60, .79, .625, shade(brass, 1.35))
    c.rect(.44, .33, .52, .95, brass)
    c.poly([(.48, .52), (.53, .60), (.62, .64), (.53, .68), (.48, .77), (.43, .68), (.34, .64), (.43, .60)], hexc("#fff6c8"))
    c.line([(.50, .34), (.54, .22), (.66, .18)], hexc("#6a4a2e"), .05)
    c.poly([(.72, .02), (.75, .12), (.86, .10), (.79, .18), (.88, .27), (.76, .25), (.72, .36), (.68, .24), (.58, .22), (.67, .15)], hexc("#ffe27a"))
    c.circle(.72, .18, .045, (255, 255, 255, 255))


# ---- the same three at the size of a hand, pixel by pixel ----
PAL = {".": None, "k": "#1a1210", "g": "#8fd02c", "G": "#c8f060", "d": "#5c8c1c", "w": "#ffffff", "c": "#e6d6b0", "b": "#a85a36", "B": "#d07a4c", "n": "#6e3820",
       "o": "#f0641e", "y": "#ffd24a", "p": "#dfe3f2", "P": "#9aa2bc", "a": "#d9a63c"}
SMALL = {
    "acid": ["...kkk...", "..kccck..", "...kck...", "..kgggk..", ".kwGGggk.", "kGwgggggk", "kggggGgdk", "kgggggddk", ".kddgddk.", "..kkkkk.."],
    "fire": ["....o....", "...oyo...", "..oywyo..", "..kbbbk..", ".kBBbbbk.", "kBBbybbnk", "kBbbyybnk", "kbbbbynnk", ".knnnnnk.", "..kkkkk.."],
    "flash": [".....y.y.", "......w..", "..kkkay..", ".kpppk...", "kwpapppk.", "kppaappPk", "kaaaaaaak", "kppaapPPk", ".kPPaPPk.", "..kkkkk.."],
}


def small(rows):
    im = Image.new("RGBA", (9, 10))
    for y, r in enumerate(rows):
        for x, k in enumerate(r):
            if PAL[k]:
                im.putpixel((x, y), hexc(PAL[k]))
    return im


# ---- the bandolier: leather, at 2x ----
LEATHER = [hexc(h) for h in ("#24140b", "#3c2314", "#5a371f", "#6f472a", "#8a5c38")]
THREAD, THREAD_D = hexc("#d8b070"), hexc("#7c5a30")
BRASS = [hexc(h) for h in ("#4f2f16", "#8a5a20", "#c98f30", "#ecc256", "#fff0a8")]
H = 32


def strap(w, seed, H=H):
    """A length of strap: dark edges, a lit upper lip, grain, a row of stitches along both edges. Tiles sideways every 48."""
    rnd = random.Random(seed)
    im = Image.new("RGBA", (w, H))
    grain = [[rnd.random() for _ in range(48)] for _ in range(H)]
    for y in range(H):
        for x in range(w):
            k = 2
            if y in (0, H - 1):
                k = 0
            elif y == 1:
                k = 4
            elif y == 2:
                k = 3
            elif y >= H - 3:
                k = 1
            else:
                g = (grain[y][x % 48] + grain[y][(x - 1) % 48] + grain[y][(x - 2) % 48]) / 3  # the grain runs along the strap
                k = 3 if g > .68 else 1 if g < .27 else 2
            im.putpixel((x, y), LEATHER[k])
    for y in (4, H - 6):
        for x in range(w):
            if x % 6 < 4:
                im.putpixel((x, y), THREAD)
                im.putpixel((x, y + 1), THREAD_D if x % 6 else LEATHER[1])
            else:
                im.putpixel((x, y), LEATHER[1])
    return im


def disc(im, cx, cy, r):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** .5
            if d <= r:
                lit = (cx - x + cy - y) / r
                im.putpixel((x, y), LEATHER[0] if d > r - 1 else BRASS[4 if lit > 1 else 3 if lit > .3 else 2 if lit > -.6 else 1])


def seam():
    """Between two loops: a strip sewn across the strap, a brass stud at its head and foot."""
    im = Image.new("RGBA", (9, H))
    for y in range(1, H - 1):
        for x in range(9):
            im.putpixel((x, y), LEATHER[0 if x in (0, 8) else 4 if x == 1 else 1 if x == 7 else 3])
    for y in range(11, H - 11):
        if y % 4 < 2:
            im.putpixel((4, y), THREAD)
    disc(im, 4, 7, 3)
    disc(im, 4, H - 8, 3)
    return im


def buckle(w=40, H=H):
    """The brass buckle, its prong through the strap."""
    im = strap(w, 5, H)
    side = 5 if w > 30 else 2
    for y in range(H):
        for x in range(w):
            ox, oy = min(x - side, w - 1 - side - x), min(y - 2, H - 3 - y)
            o = min(ox, oy)
            if ox < 0 or oy < 0 or (ox + oy < 2):
                continue
            if o < 5:
                k = 0 if o in (0, 4) else 4 if (y < H / 2) == (oy <= ox) and o == 1 and (oy <= ox or x < w / 2) else 3 if o == 1 else 2 if o == 2 else 1
                im.putpixel((x, y), BRASS[k] if k or o == 4 else LEATHER[0])
            elif o == 5:
                im.putpixel((x, y), LEATHER[0])
    mid = H // 2
    for x in range(side + 3, w - side - 3):  # the prong
        for y, k in ((mid - 2, 0), (mid - 1, 4), (mid, 2), (mid + 1, 0)):
            im.putpixel((x, y), BRASS[k] if k else LEATHER[0])
    disc(im, side + 4, mid - .5, 3)
    return im


def tail():
    """The strap's tongue: punched holes and a pointed end."""
    im = strap(44, 9)
    for i in range(3):
        for y in range(14, 18):
            for x in range(7 + i * 10, 11 + i * 10):
                if (x - 7 - i * 10 in (0, 3)) and y in (14, 17):
                    continue
                im.putpixel((x, y), LEATHER[0] if y < 17 else LEATHER[3])
    for y in range(H):
        cut = 44 - int(max(0, abs(y - (H - 1) / 2) - 5) * 1.1)
        for x in range(44):
            if x >= cut:
                im.putpixel((x, y), (0, 0, 0, 0))
            elif x == cut - 1:
                im.putpixel((x, y), LEATHER[0])
    return im


def loop_back():
    """The hollow a bomb sits in."""
    im = Image.new("RGBA", (28, 28))
    for y in range(28):
        for x in range(28):
            e = min(x, y, 27 - x, 27 - y)
            if e == 0 and (x in (0, 27)) and (y in (0, 27)):
                continue
            im.putpixel((x, y), LEATHER[0] if e == 0 else hexc("#160c07") if e == 1 or y < 5 else hexc("#22130a") if y < 20 else hexc("#2c190e"))
    return im


def loop_front():
    """The band across it that holds the bomb: over the bomb, a stud at each end."""
    im = Image.new("RGBA", (28, 28))
    for x in range(28):
        sag = 1 if 7 < x < 20 else 0
        for y in range(18 + sag, 25 + sag):
            i = y - 18 - sag
            k = 0 if i in (0, 6) else 4 if i == 1 else 3 if i < 4 else 2
            im.putpixel((x, y), LEATHER[k])
        if 4 < x < 23 and x % 4 < 2:
            im.putpixel((x, 21 + sag), THREAD)
    disc(im, 2.5, 21, 2.5)
    disc(im, 24.5, 21, 2.5)
    return im


ART = {"bomb_acid": render(acid, STYLES["pixel"]), "bomb_fire": render(fire, STYLES["pixel"]), "bomb_flash": render(flash, STYLES["pixel"]),
       "strap": strap(48, 3), "strap_tall": strap(48, 3, 46), "seam": seam(), "buckle": buckle(), "buckle_tall": buckle(24, 46), "tail": tail(), "loop_back": loop_back(), "loop_front": loop_front()}
ART.update({"small_" + k: small(v) for k, v in SMALL.items()})
for n, im in ART.items():
    save(im, n)
if len(sys.argv) > 1:
    sheet = Image.new("RGBA", (190 * 6, 150 * 6), (44, 40, 38, 255))
    x = y = 4
    for n, im in ART.items():
        if x + im.width > 186:
            x, y = 4, y + 36
        sheet.alpha_composite(im.resize((im.width * 6, im.height * 6), 0), (x * 6, y * 6))
        x += im.width + 4
    sheet.save(sys.argv[1])
