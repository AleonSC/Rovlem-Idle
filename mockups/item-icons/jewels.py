"""Jewellery in the icon standard (CONTENT_RULES.md "Item and gear icons"). A gem keeps the cut it has as an item. Combat rings hold one big
stone up, skilling bands are wide with a chip set in them; combat amulets are a medal of their metal, skilling pendants a bare drop.
Id -> icon."""
import math

import gamekit  # noqa: F401
from art.beasts.clay import ramp
from art.item_icons.food import CHAR
from art.item_icons.kit import BONE, CYAN, METALS, MOSS, NIGHT, VIOLET
from art.item_icons.materials import EMERALD, ICE, RUBY, SAPPHIRE, VIOLA
from art.plain import EMBER, GOLD, GREY, HIDE, INK, RED, box, flat, oval, plain, shaped

SILVER = ramp("#3c4252", "#8890a4", "#ccd2de", "#f4f6fa", "#ffffff")
CLAW = ramp("#12141c", "#2c3040", "#4c5268", "#848ca4", "#c4ccdc")
PUFF = ramp("#4c4c5c", "#8c8ea0", "#bcc0cc", "#e4e6ee", "#ffffff")
GEMS = {"amethyst": VIOLA, "sapphire": SAPPHIRE, "emerald": EMERALD, "ruby": RUBY, "diamond": ICE}
CUTS = {  # each gem's outline, clockwise from the top left, about 1 out from its middle
    "amethyst": [(-.68, .56), (0, 1.12), (.68, .56), (.68, -.56), (0, -1.12), (-.68, -.56)],
    "sapphire": [(-.52, .36), (0, 1.16), (.52, .36), (.88, -.34), (.56, -.86), (0, -1.04), (-.56, -.86), (-.88, -.34)],
    "emerald": [(-.56, 1), (.56, 1), (.86, .68), (.86, -.68), (.56, -1), (-.56, -1), (-.86, -.68), (-.86, .68)],
    "ruby": [(-.42, 1), (.42, 1), (1, .42), (1, -.42), (.42, -1), (-.42, -1), (-1, -.42), (-1, .42)],
}


def outline(gem, x, y, r):
    pts = CUTS.get(gem) or [(-.62, .78), (.62, .78), (1.1, .2), (0, -1.06), (-1.1, .2)]
    return [(x + a * r, y + b * r) for a, b in pts]


def cut(c, gem, x, y, r):
    """The gem with its own cut, r px from its middle to its rim, lit from the top left."""
    col, rim = GEMS[gem], outline(gem, x, y, r)
    c.plate(rim, col, bevel=0)
    if gem == "diamond":
        a = lambda u, v: (x + u * r, y + v * r)
        flat(c, [a(-1.1, .2), a(-.4, .2), a(0, -1.06)], col, 2)
        flat(c, [a(-.4, .2), a(.4, .2), a(0, -1.06)], col, 3)
        flat(c, [a(.4, .2), a(1.1, .2), a(0, -1.06)], col, 1)
        flat(c, [a(-1.1, .2), a(-.62, .78), a(-.4, .2)], col, 4)
        flat(c, [a(-.62, .78), a(.1, .78), a(.4, .2), a(-.4, .2)], col, 3)
        flat(c, [a(.1, .78), a(.62, .78), a(1.1, .2), a(.4, .2)], col, 1)
        return
    top = outline(gem, x, y, r * .5)
    for i, p in enumerate(rim):
        j = (i + 1) % len(rim)
        nx, ny = rim[j][1] - p[1], p[0] - rim[j][0]
        n = math.hypot(nx, ny)
        k = (nx * .55 - ny * .8) / n  # how far this side leans to the light
        flat(c, [p, rim[j], top[j], top[i]], col, 3 if k > .5 else 2 if k > -.1 else 1 if k > -.7 else 0)
    flat(c, top, col, 3)
    q = 2 if r >= 5 else 1
    u, v = round(x - r * .36), round(y + r * .2)
    flat(c, box(u, v, u + q, v + q), col, 4)


# ---------------- Rings ----------------

def hoop(c, col, y=11.4, rx=11.4, ry=8.4, t=2.1, a0=0, a1=360, **k):
    """A ring seen from the front: its hole is open."""
    n = max(6, int((a1 - a0) / 12))
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((math.cos(a) * (rx - t), y + math.sin(a) * (ry - t + 1), t))
    c.limb(pts, col, **k)


def ring(gem):
    """One big stone held up by its claws."""
    def draw(c):
        hoop(c, GOLD, 11.2, 12, 8.4)
        cut(c, gem, 0, 22.6, 6.9)
        w = {"amethyst": 4.4, "sapphire": 6, "emerald": 5.6, "ruby": 5.8, "diamond": 5}[gem]
        c.plate([(-w - 1.4, 21.4), (-w + .8, 21.4), (-2.4, 17.4), (2.4, 17.4), (w - .8, 21.4), (w + 1.4, 21.4), (3.4, 14.8), (-3.4, 14.8)], GOLD, bevel=.8, lift=1)  # the claws
    return plain(draw)


def cylinder(c, col, top, low, rx, ry, lip=2.2):
    """A wide band lying down: into it over the near rim, and its front."""
    arc = lambda y, r, q, a, b: [(math.cos(math.radians(t)) * r, y + math.sin(math.radians(t)) * q) for t in range(a, b + 1, 12)]
    oval(c, 0, top, rx, ry, col, 3)
    oval(c, 0, top, rx - lip, ry - lip * .55, col, 0)
    k = [p for p in arc(top, rx - lip, ry - lip * .55, 0, 180)] + [p for p in reversed(arc(top - 2.4, rx - lip, ry - lip * .55, 0, 180))]
    flat(c, k, col, 1)
    shaped(c, arc(top, rx, ry, 180, 360) + list(reversed(arc(low, rx, ry, 180, 360))), lambda X, Y: (X / rx) * .95, 0, col, edge=1)
    c.limb([p + (.8,) for p in arc(top - .4, rx - .6, ry, 192, 348)], col, lift=1, edge=0)
    c.limb([p + (.7,) for p in arc(low + 1.6, rx - .6, ry, 192, 348)], col, lift=1, edge=0)


def band(col, gem):
    """A chip set in a wide band."""
    def draw(c):
        cylinder(c, col, 23, 9, 13.6, 6.4)
        x, y, r = 0, 10.4, 5.2
        c.plate(outline(gem, x, y, r * 1.36), col, bevel=.8, lift=1)
        cut(c, gem, x, y, r)
    return plain(draw)


def gold_ring(c):
    hoop(c, GOLD, 16, 13, 12.4, 3.2)


def rift_ring(c):
    """Snapped across by a rift, its halves pulled apart."""
    c.body(0, 2)
    hoop(c, VIOLA, 15, 13, 11.4, 2.8, 98, 262)
    c.body(0, -1.4)
    hoop(c, VIOLA, 16, 13, 11.4, 2.8, -82, 82)
    c.body()
    c.plate([(-1, 30), (4.4, 24), (1.4, 23.4), (3.6, 18.8), (-3, 23.4), (0, 24.6)], CYAN, bevel=.8)
    c.plate([(1, 2), (-4.4, 8), (-1.4, 8.6), (-3.6, 13), (3, 8.6), (0, 7.6)], CYAN, bevel=.8)


def smoke_ring(c):
    """Charred through, and the smoke has set into its stone."""
    hoop(c, CHAR, 11, 12, 8.4, 2.4)
    for a in (205, 250, 318):
        x, y = math.cos(math.radians(a)) * 9.6, 11 + math.sin(math.radians(a)) * 7
        flat(c, box(round(x) - 1, round(y) - 1, round(x) + 1, round(y) + 1), EMBER, 2)
    for x, y, r in ((2.4, 25.2, 4.6), (-4, 24, 4.2), (6.4, 20.8, 4.4), (-7, 19.6, 3.8), (0, 19.8, 4.6)):
        c.ball(x, y, r, r, PUFF)


def forged_seal(c):
    """A signet, the wax still on it: somebody else's crown."""
    hoop(c, GOLD, 10.4, 12, 8.4, 2.4)
    c.ball(0, 20.6, 11, 9.4, GOLD)
    c.ball(0, 20.8, 8.6, 7.2, RED, lift=0)
    c.plate([(-5, 17), (5, 17), (5.6, 24), (2.6, 21), (0, 25.4), (-2.6, 21), (-5.6, 24)], RED, bevel=.6, lift=2, edge=1)


# ---------------- Amulets and pendants ----------------

def chain(c, col, y=17, x=4, w=1.4):
    """Up both sides to the neck."""
    for s in (-1, 1):
        c.curve([(s * x, y, w), (s * (x * .4 + 6), y * .6 + 11.6, w), (s * 12.4, 29, w)], col)


def amulet(metal, shape, gem, r=4.4, y=11.4, cord=None, hang=(), x=0):
    def draw(c):
        col = METALS[metal]
        chain(c, cord or col, *hang)
        shape(c, col)
        cut(c, gem, x, y, r)
    return plain(draw)


def disc(c, col):
    c.ball(0, 11.4, 9.6, 9.6, col, edge=1, lift=-1)
    c.ball(0, 11.4, 7.4, 7.4, col, edge=0)


def kite(c, col):
    c.plate([(0, 22.4), (9.6, 12), (0, 1.8), (-9.6, 12)], col, bevel=1.6)


def shield(c, col):
    c.plate([(-9, 21), (0, 19.4), (9, 21), (9, 11), (5.6, 5.4), (0, 2), (-5.6, 5.4), (-9, 11)], col, bevel=1.8)


def crescent(c, col):
    """A thin moon, the stone in its arms."""
    out = [(math.cos(math.radians(a)) * 9.8, 11.6 + math.sin(math.radians(a)) * 9.8) for a in range(64, 353, 9)]
    inn = [(3.6 + math.cos(math.radians(a)) * 6.8, 13.6 + math.sin(math.radians(a)) * 6.8) for a in range(334, 75, -9)]
    c.plate(out + inn, col, bevel=1.4)


def starry(c, col):
    pts = []
    for i in range(12):
        a, q = math.pi / 2 + math.pi * i / 6, 10.8 if i % 2 == 0 else 6.4
        pts.append((math.cos(a) * q, 12.4 + math.sin(a) * q))
    c.plate(pts, col, bevel=1.2)


def winged(c, col):
    for s in (-1, 1):
        c.plate([(s * 2, 7), (s * 8, 9), (s * 13.6, 15.4), (s * 13, 20.6), (s * 7, 18), (s * 2, 17)], col, bevel=1.4)
        for q in (0, 3):
            c.carve([(s * (5 + q), 9 + q * .9), (s * (8.4 + q), 16 + q * .8)])
    c.plate([(-4, 18), (4, 18), (5.6, 11), (0, 2.4), (-5.6, 11)], col, bevel=1.2)


def pendant(col, gem):
    """The stone alone, in a thin rim."""
    def draw(c):
        chain(c, col, y=20, x=1.6)
        c.ball(0, 20.6, 2.4, 2.4, col)
        r = {"amethyst": 8.6, "sapphire": 8.6, "emerald": 8.4, "ruby": 8.2, "diamond": 9}[gem]
        c.plate(outline(gem, 0, 11.4, r * 1.2), col, bevel=.8)
        cut(c, gem, 0, 11.4, r)
    return plain(draw)


def titan_heart(c):
    """Starstone, cracked, and alive inside."""
    chain(c, GOLD, y=20, x=3)
    c.plate([(0, 2), (-7, 7), (-11.6, 13), (-11.6, 18.4), (-8, 22), (-3.4, 21.8), (0, 18.6), (3.4, 21.8), (8, 22), (11.6, 18.4), (11.6, 13), (7, 7)], NIGHT, bevel=2.6, lift=0)
    c.plate([(-6, 21.6), (2.4, 16), (-.6, 12.4), (3.6, 8), (0, 2.6), (-.6, 7), (-4.4, 11.4), (-2, 15), (-8.6, 19)], EMBER, bevel=.6, lift=0)


def hushstone(c):
    """A pebble with its mouth sewn shut."""
    chain(c, HIDE, y=20, x=2, w=1.3)
    c.ball(0, 11.4, 11.6, 9.4, GREY)
    c.limb([(0, 18.4, 1.2), (0, 22, 1.2)], HIDE)
    flat(c, box(-8, 9, 8, 11), INK)
    for x in (-6, -1, 4):
        flat(c, box(x, 7, x + 2, 13), VIOLET, 1)


def grubbs_tooth(c):
    """A back tooth, one gold filling."""
    chain(c, HIDE, y=20, x=2, w=1.3)
    c.plate([(-9, 19), (-4.4, 21), (0, 19.4), (4.4, 21), (9, 19), (10, 13.4), (7.6, 9), (6.6, 2.4), (3.4, 2), (1.6, 8), (-1.6, 8), (-3.4, 2), (-6.6, 2.4), (-7.6, 9), (-10, 13.4)], BONE, bevel=2)
    c.plate([(1, 20.4), (4.4, 21.6), (9.4, 19.4), (9.6, 15.6), (6, 14), (2, 16)], GOLD, bevel=1)


def slayers_charm(c):
    """A black claw in a gold cap."""
    chain(c, HIDE, y=21, x=3, w=1.3)
    c.plate([(-7, 19), (7, 19), (7.6, 13), (5, 7), (-1, 2), (-6, 2), (-1.4, 6.4), (-1.6, 10.4), (-5.4, 14)], CLAW, bevel=2, lift=1)
    c.plate([(-8, 17), (8, 17), (7, 23), (-7, 23)], GOLD, bevel=1.4)
    c.ball(0, 20, 2.6, 2.6, RED, lift=1)


def mossback_tusk(c):
    """As long as your arm, moss and all."""
    c.curve([(-8, 8, 6), (0, 9, 6), (7.4, 14.6, 4.8), (10.4, 22, 3), (8.6, 29.6, .8)], BONE)
    for x, y, r in ((-4.4, 5, 3), (-5, 13, 3.4), (-9.6, 13, 4), (-10, 5.8, 3.8), (-1, 14, 2.4), (-7.4, 9, 3.6)):
        c.ball(x, y, r, r, MOSS)
    c.ball(-6.4, 10.4, 2.4, 2.4, RED, lift=1)


ICONS = dict(
    {"bronze_amulet": amulet("bronze", disc, "amethyst", cord=HIDE), "iron_amulet": amulet("iron", kite, "amethyst", 4.6, 12), "steel_amulet": amulet("steel", shield, "sapphire", 5.2, 12),
     "duskite_amulet": amulet("duskite", crescent, "emerald", 4.4, 11.6, hang=(20, 2.4), x=3), "starsteel_amulet": amulet("starsteel", starry, "ruby", 4.6, 12.4),
     "aurorite_amulet": amulet("aurorite", winged, "diamond", 5, 12.4)},
    **{g + "_ring": ring(g) for g in GEMS},
    **{"%s_%s_band" % (m, g): band(col, g) for m, col in (("silver", SILVER), ("gold", GOLD)) for g in GEMS},
    **{"%s_%s_pendant" % (m, g): pendant(col, g) for m, col in (("silver", SILVER), ("gold", GOLD)) for g in GEMS},
    **{f.__name__: plain(f) for f in (gold_ring, rift_ring, smoke_ring, forged_seal, titan_heart, hushstone, grubbs_tooth, slayers_charm, mossback_tusk)})
