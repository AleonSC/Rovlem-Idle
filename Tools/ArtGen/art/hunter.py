"""Hunter's items, tools, pet and skill icon (ContentDb.Hunter; mockups/hunter), 32 x 32, drawn with the enemies' kit
(art/beasts/clay.py) as the beasts are; the node cards' beasts are wild_beasts.py's pictures."""
import math

from . import wild_beasts
from .beasts.clay import CX, GROUND, Clay, ramp
from .shop import METALS

BONE = ramp("#4a3a3c", "#857061", "#bfa988", "#e4d5b2", "#fbf4dc")
GOLD = ramp("#4f2f16", "#8a5a20", "#c98f30", "#ecc256", "#fff0a8")
ROPE = ramp("#3c2a1a", "#6c4e30", "#a07c4c", "#ccaa74", "#ecd4a4")


class Icon(object):
    """A subject whose picture is finished as it comes (core.render)."""

    def __init__(self, make):
        self.make, self.done = make, None

    def picture(self):
        if self.done is None:
            self.done = self.make()
        return self.done


def icon(draw, rim="#ffe8b0"):
    """32 x 32, drawn round (0, 16)."""
    def make():
        c = Clay(seed=3)
        draw(c)
        return c.finish(rim=rim, rim_amount=.35, under=False).crop((CX - 16, GROUND - 32, CX + 16, GROUND))
    return Icon(make)


def horn(c):
    c.curve([(-9, 6, 4.6), (-6, 13, 4.6), (1, 19, 3.8), (7, 23, 2.4), (11, 28, .8)], BONE, tex=.1, cell=2)
    for p in (((-12, 11), (-3, 8)), ((-9, 16), (-1, 12)), ((-5, 20), (2, 15)), ((0, 23), (5, 18))):
        c.carve(p, 1)
    c.ball(-9.6, 5.4, 4.8, 2.6, ramp("#3a2a26", "#6c5044", "#94745c", "#bc9c7c", "#dcc4a0"), deg=-20)


def fur(c, f=ramp("#2a1812", "#5a3a28", "#8c6040", "#b88858", "#e0b888")):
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
    """The skill: a paw print in a rope snare."""
    n = 26
    ring = [(13.4 * math.sin(i / n * math.tau), 17.4 + 12.8 * math.cos(i / n * math.tau), 1.5) for i in range(n + 1)]
    c.limb(ring, ROPE)
    for i in range(0, n, 2):
        x, y, _ = ring[i]
        c.carve([(x - 1, y - 1), (x + 1, y + 1)], 1)
    c.limb([(4, 4.4, 1.4), (12, 1.8, 1.4), (15, 3, 1.2)], ROPE)
    c.ball(4, 4.8, 2.4, 2.2, ROPE)
    paw(c, ramp("#402418", "#7c4a2a", "#b87c40", "#e0ac60", "#ffdc9c"), 6.4, .78)


def trap(metal):
    """The shop's tool: a jaw trap, set, on its chain."""
    m = ramp(metal)

    def draw(c):
        c.limb([(9, 5, 1), (13, 3, 1), (15, 1.4, 1)], ROPE)
        c.limb([(-13, 6.4, 1.9), (13, 6.4, 1.9)], m, lift=-1)
        for s in (-1, 1):
            c.curve([(s * 2, 7, 1.8), (s * 9, 9, 1.8), (s * 13.6, 20, 1.7)], m)
            for x, y in ((6.6, 9), (9.6, 12), (11.8, 16), (13.4, 20)):
                c.limb([(s * x, y - .4, 1.3), (s * (x - 3.2), y + 3.6, .4)], m, lift=1, edge=0)
        c.ball(0, 9, 4.4, 1.9, GOLD)
        c.spark(-12, 22, "#ffffff", .7)
    return icon(draw)


def lynx(c):
    """Tuft: a lynx kit, sitting."""
    f = ramp("#4a2e1c", "#8a5c36", "#c48e58", "#e8bc88", "#fce4bc")
    w, k = ramp("#8a7a68", "#c4b49c", "#ece0cc", "#fcf6ea", "#ffffff"), ramp("#120e0e", "#221a18", "#382c28", "#54443c", "#7a6658")
    c.limb([(9, 4, 2.6), (13, 7, 2.2)], f, lift=-1)
    c.ball(13.6, 8, 2, 2, k)
    c.ball(4, 8, 8.4, 8, f, tex=.12, cell=2)
    c.limb([(-3, 10, 3), (-4, 2, 2.4)], f)
    c.limb([(2, 9, 3), (1.4, 2, 2.4)], f)
    c.ball(-1.6, 9, 3, 4, w, edge=0)
    for s in (-1, 1):
        x = -3 + s * 6
        c.plate([(x - 2.6, 23), (x + s * 1.6, 29.6), (x + 2.8, 22)], f, bevel=1)
        c.limb([(x + s * 1.4, 28.6, .9), (x + s * 2, 32, .4)], k, edge=0)
    c.ball(-3, 19, 8, 6.8, f)
    for s in (-1, 1):  # its ruff
        c.plate([(-3 + s * 6, 19), (-3 + s * 10.4, 14), (-3 + s * 4, 12.6)], w, bevel=1.4)
    c.ball(-3, 16, 3.8, 2.8, w, edge=0)
    for s in (-1, 1):
        c.dots([(-3 + s * 4, 20), (-3 + s * 4, 19)], "#ffd24a")
        c.dot(-3 + s * 3.4, 19.6, "#1c130d")
    c.dots([(-3, 17), (-2.4, 17)], "#5a2a26")
    c.carve([(-3, 25), (-3, 22)], 1)
    c.carve([(-6, 25), (-5.4, 23)], 1)
    c.carve([(0, 25), (-.6, 23)], 1)
    for x, y in ((7, 12), (9, 9), (5, 8), (8, 5), (4, 13)):
        c.dots([(x, y), (x + 1, y)], "#8a5c36")


def card(beast):
    """A node card's beast: up to 52 x 31 px, as wide as it is (the card shows it at 3x in a 112 px well)."""
    return Icon(lambda: wild_beasts.picture(beast, min(1.2, wild_beasts.fit(beast, 52, 27))))


SUBJECTS = {
    "horn": ("Items", icon(horn)), "fur": ("Items", icon(fur)), "fang": ("Items", icon(fang)), "musk": ("Items", icon(musk)),
    "hunter": ("Skills", icon(skill)), "pet_hunter": ("Pets", icon(lynx)),
    **{"hunter_tool_" + m: ("Upgrades", trap(col)) for m, col in METALS.items()},
    **{"beast_" + b: ("Nodes", card(b)) for b in wild_beasts.BEASTS},
}
