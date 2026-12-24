"""Hunter's pet and skill icon (ContentDb.Hunter; mockups/hunter), 32 x 32, drawn with the enemies' kit
(art/beasts/clay.py) as the beasts are; the node cards' beasts are wild_beasts.py's pictures."""
import math

from PIL import Image

from . import wild_beasts
from .beasts.clay import CX, GROUND, Clay, ramp

BONE = ramp("#4a3a3c", "#857061", "#bfa988", "#e4d5b2", "#fbf4dc")
GOLD = ramp("#4f2f16", "#8a5a20", "#c98f30", "#ecc256", "#fff0a8")
ROPE = ramp("#3c2a1a", "#6c4e30", "#a07c4c", "#ccaa74", "#ecd4a4")


class Icon(object):
    """A subject whose picture is finished as it comes (core.render)."""

    def __init__(self, make, sized=None):
        """sized(px): the picture drawn afresh that big, where it can be (plain.plain)."""
        self.make, self.done, self.sized = make, None, sized or (lambda px: self.picture().resize((px, px), Image.NEAREST))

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
    "hunter": ("Skills", icon(skill)), "pet_hunter": ("Pets", icon(lynx)),
    **{"beast_" + b: ("Nodes", card(b)) for b in wild_beasts.BEASTS},
}
