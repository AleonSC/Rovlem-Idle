"""Placeholder art for the mockup, into art/: beasts, alphas, trophies, materials, the skill's icon and trap, places. python3 make.py [sheet.png]"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance

import beasts as b
import places
from art.beasts.clay import CX, GROUND, Clay, ramp

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "art")
os.makedirs(OUT, exist_ok=True)
save = lambda im, n: im.save(os.path.join(OUT, n + ".png"), optimize=True)
BONE = b.BONE
IRON = ramp("#20222c", "#434856", "#747c8c", "#aab2bc", "#e8ecf0")
GOLD = ramp("#4f2f16", "#8a5a20", "#c98f30", "#ecc256", "#fff0a8")
ROPE = ramp("#3c2a1a", "#6c4e30", "#a07c4c", "#ccaa74", "#ecd4a4")
FACE = {"pigeon": (-6, 18), "hare": (-8, 21), "fox": (-15, 22), "boar": (-16, 15), "ram": (-12, 25), "croc": (-24, 9), "beaver": (-6, 17), "deer": (-12, 32),
        "wolf": (-18, 25), "bear": (-20, 25), "leopard": (-14, 21), "sabre": (-19, 25), "stag": (-14, 42)}
BIG = {"stag": .92, "croc": 1.1, "deer": 1.2}


def icon(draw, seed=3, rim="#ffe8b0"):
    """A 32 x 32 item: drawn round (0, 16)."""
    c = Clay(seed=seed)
    draw(c)
    im = c.finish(rim=rim, rim_amount=.35, under=False)
    return im.crop((CX - 16, GROUND - 32, CX + 16, GROUND))


def horn(c):
    c.curve([(-9, 6, 4.6), (-6, 13, 4.6), (1, 19, 3.8), (7, 23, 2.4), (11, 28, .8)], BONE, tex=.1, cell=2)
    for p in (((-12, 11), (-3, 8)), ((-9, 16), (-1, 12)), ((-5, 20), (2, 15)), ((0, 23), (5, 18))):
        c.carve(p, 1)
    c.ball(-9.6, 5.4, 4.8, 2.6, ramp("#3a2a26", "#6c5044", "#94745c", "#bc9c7c", "#dcc4a0"), deg=-20)


def fur(c):
    f = ramp("#2a1812", "#5a3a28", "#8c6040", "#b88858", "#e0b888")
    c.plate([(-12, 24), (-8, 28), (-4, 25), (0, 29), (4, 25), (8, 28), (12, 24), (10, 17), (13, 12), (9, 8), (8, 3), (3, 6), (0, 2), (-3, 6), (-8, 3), (-9, 8), (-13, 12), (-10, 17)], f, bevel=2.6, tex=.46, cell=2)
    for x, y in ((-6, 21), (0, 23), (6, 20), (-7, 13), (1, 15), (7, 12), (-2, 8), (4, 9)):
        c.carve([(x - 1, y + 2), (x, y), (x + 1.6, y + 1.6)], 1)


def fang(c):
    c.curve([(-4, 27, 4.8), (-3, 19, 4.4), (1, 11, 3), (7, 4, .6)], BONE)
    c.limb([(-8, 27, 2.4), (1, 28, 2.4)], ramp("#5a2226", "#8c3a3a", "#b85a50", "#d88470", "#f0b498"))
    c.curve([(7, 24, 3), (8, 18, 2.6), (9, 12, .5)], BONE, lift=0)
    c.limb([(4.6, 24.6, 1.6), (9.6, 25, 1.6)], ramp("#5a2226", "#8c3a3a", "#b85a50", "#d88470", "#f0b498"))


def musk(c):
    p = ramp("#3a2016", "#6c3c22", "#a06030", "#cc8c48", "#ecbc78")
    c.ball(0, 12, 9.6, 9, p, tex=.16, cell=2)
    c.limb([(-4, 21, 3), (4, 21, 3)], p)
    c.plate([(-6, 22), (-8, 28), (-2, 25), (0, 29), (3, 25), (8, 28), (6, 22)], p, bevel=1)
    c.limb([(-5, 21, 1.4), (5, 21, 1.4)], ROPE)
    c.plate([(-3, 14), (0, 18), (3, 14), (0, 7)], ramp("#6a2a5c", "#9c4a88", "#cc78b0", "#eca8d0", "#ffe0f0"), bevel=1, edge=1)
    for x, y in ((-10, 25), (11, 24), (12, 18)):
        c.spark(x, y, "#f0a8d0", .8)


def paw(c, col, y=0, s=1.0):
    c.ball(0, 9 * s + y, 7.6 * s, 6 * s, col)
    c.plate([(-6 * s, 8 * s + y), (0, 16 * s + y), (6 * s, 8 * s + y)], col, bevel=2, edge=0)
    for x, q, r in ((-9.4, 15, 2.9), (-3.8, 20.6, 3.2), (3.8, 20.6, 3.2), (9.4, 15, 2.9)):
        c.ball(x * s, q * s + y, r * s, r * 1.28 * s, col, deg=-x * 1.4)


def skill(c):
    """Hunter: a paw print in a rope snare."""
    n = 26
    ring = [(13.4 * math.sin(i / n * math.tau), 17.4 + 12.8 * math.cos(i / n * math.tau), 1.5) for i in range(n + 1)]
    c.limb(ring, ROPE)
    for i in range(0, n, 2):
        x, y, _ = ring[i]
        c.carve([(x - 1, y - 1), (x + 1, y + 1)], 1)
    c.limb([(4, 4.4, 1.4), (12, 1.8, 1.4), (15, 3, 1.2)], ROPE)
    c.ball(4, 4.8, 2.4, 2.2, ROPE)
    paw(c, ramp("#402418", "#7c4a2a", "#b87c40", "#e0ac60", "#ffdc9c"), 6.4, .78)


def trap(c, metal=IRON, open_=True):
    """A jaw trap from the side, set."""
    c.limb([(-13, 2.4, 1.7), (13, 2.4, 1.7)], metal, lift=-1)
    for s in (-1, 1):
        c.curve([(0, 3, 1.6), (s * 9, 4, 1.6), (s * 14, 11, 1.4)] if open_ else [(s * 11, 3, 1.6), (s * 10, 14, 1.6), (s * 1.6, 21, 1.4)], metal)
        for x, y in (((5, 5.4), (8.6, 7), (11.4, 10)) if open_ else ((8, 8), (7, 13), (4, 17))):
            c.limb([(s * x, y - .6, 1), (s * (x - (1.4 if open_ else 3)), y + (3.4 if open_ else .4), .35)], metal, lift=1, edge=0)
    c.ball(0, 4.4, 3.4, 1.3, GOLD)


def bush():
    """What you hide behind."""
    from art import forage_strip as f
    im = Image.new("RGBA", (46, 34))
    f.shrub(ImageDraw.Draw(im), 23, 32, 22, [(30, 58, 34), (48, 88, 44), (76, 122, 56), (120, 164, 78)], [(206, 66, 72), (240, 200, 120)], 5, 0, 5)
    return im


def plaque(head):
    """A trophy: the head on a small shield."""
    s = Image.open(os.path.join(HERE, "../../Assets/Resources/Art/Ui/trophy_shield_done.png")).convert("RGBA").resize((30, 32), Image.BOX)
    a = s.getchannel("A").point(lambda v: 255 if v > 110 else 0)
    s.putalpha(a)
    o = Image.new("RGBA", (32, 32))
    o.alpha_composite(s, (1, 0))
    o.alpha_composite(head, ((32 - head.width) // 2, 30 - head.height - 3))
    return o


def head(bid, s, n=32):
    c = Clay(seed=len(bid) + ord(bid[0]), scale=s)
    b.BEASTS[bid](c, True)
    x, y = FACE[bid]
    im = c.finish(rim="#ff9a4a", rim_amount=.35, crop=(x * s - 15, y * s - 15))
    if n != 32:
        q = (32 - n) // 2
        im = im.crop((q, q, 32 - q, 32 - q))
    return im


def dark(im, c=(18, 15, 14)):
    a = Image.new("RGBA", im.size, c + (0,))
    a.putalpha(im.getchannel("A").point(lambda v: 255 if v > 200 else 0))
    return a


def print_(on):
    """One paw print on the trail, 13 px."""
    col, o = ((243, 205, 117), (138, 106, 44)) if on else ((74, 64, 54), (46, 39, 33))
    im = Image.new("RGBA", (13, 13))
    d = ImageDraw.Draw(im)
    d.ellipse((3, 6, 9, 11), fill=col)
    d.line((4, 11, 8, 11), fill=o)
    for x, y in ((1, 4), (4, 1), (7, 1), (10, 4)):
        d.rectangle((x, y, x + 1, y + 2), fill=col)
        d.point((x, y + 2), fill=o)
    return im


def main():
    for bid in b.BEASTS:
        one = b.beast(bid)
        save(one, "beast_" + bid)
        save(b.beast(bid, scale=min(1.2, 31 / (one.height - 5), 52 / one.width)), "node_" + bid)  # the card's: 3x in a 112 px well
        if bid == "pigeon":
            continue
        big = b.beast(bid, True)
        save(big, "alpha_" + bid)
        h = head(bid, BIG.get(bid, 1.3))
        save(h, "head_" + bid)
        save(dark(h), "shade_" + bid)
        save(plaque(head(bid, BIG.get(bid, 1.3) * .62, 24)), "trophy_" + bid)
    for n, f in (("horn", horn), ("fur", fur), ("fang", fang), ("musk", musk), ("skill", skill), ("trap", trap)):
        save(icon(f), n)
    save(icon(lambda c: trap(c, open_=False)), "trap_shut")
    save(bush(), "bush")
    save(print_(True), "print_on")
    save(print_(False), "print_off")
    for p in places.NEW:
        s = places.scene(p)
        save(s.crop((places.CX - 240, 0, places.CX + 240, 72)).convert("RGB"), p.replace("hunt", "place"))


main()
if len(sys.argv) > 1:
    names = [n for n in sorted(os.listdir(OUT)) if not n.startswith(("place", "beast", "alpha"))]
    o = Image.new("RGBA", (12 * 104, (len(names) + 11) // 12 * 104), (54, 48, 43, 255))
    for k, n in enumerate(names):
        i = Image.open(os.path.join(OUT, n)).convert("RGBA")
        i = i.resize((i.width * 3 if i.width < 34 else i.width * 2, i.height * 3 if i.width < 34 else i.height * 2), 0)
        o.alpha_composite(i, (k % 12 * 104 + 4, k // 12 * 104 + 4))
    o.save(sys.argv[1])
