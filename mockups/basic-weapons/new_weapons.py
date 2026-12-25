"""The bows and staves of the three new woods (hickory, mahogany, ebony): the held pixels, in the letters of Tools/ArtGen/art/worn/held.py,
and the icons, with the kit of art/item_icons/weapons.py."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art.beasts.clay import ramp  # noqa: E402
from art.item_icons import weapons as W  # noqa: E402
from art.plain import CREAM, GOLD, HIDE, SEA, WHITE, plain, slant  # noqa: E402
from art.item_icons.kit import TEAL, VIOLET  # noqa: E402

SILVER = ramp("#485064", "#8c98ac", "#ccd4e0", "#f0f4fa", "#ffffff")


def r(s):
    return s.strip("\n").split("\n")


# wood: (its colour, its staff's stone)
WOOD = {"hickory": ("#b08c58", "#5a9ae8"), "mahogany": ("#8c3428", "#b088e8"), "ebony": ("#4a4452", "#eef2fa")}

BOW = {
    "hickory": (r("""
12......
.12.....
.122....
..122...
..kKk...
...1223.
...1223.
....1223
....1223
.....12.
.....KK.
.....kK.
.....Kk.
.....KK.
.....12.
....1223
....1223
...1223.
...1223.
..kKk...
..122...
.122....
.12.....
12......"""), (5, 11), {}),
    "mahogany": (r("""
.12.....
12......
12......
qq......
122.....
.122....
..122...
..1223..
...1223.
....123.
....qqq.
....kKk.
....KkK.
....QQQ.
....123.
...1223.
..1223..
..122...
.122....
122.....
qq......
12......
12......
.12....."""), (5, 11), {"q": "#48b8a8", "Q": "#2c7c74"}),
    "ebony": (r("""
o.......
.o1.....
..12....
...112..
....112.
.....122
.....122
....112.
....12..
...oO...
...kK...
...Kk...
...oO...
....12..
....112.
.....122
.....122
....112.
...112..
..12....
.o1.....
o......."""), (3, 10), {"o": "#e6ecf4", "O": "#98a4b8"}),
}
STRING = {"ebony": "#e6ecf4"}

STAFF = {
    "hickory": (r("""
....122....
..1122223..
.112oqq223.
.12oqqqQ23.
.12oqqqQ23.
.122qqQ223.
.1122222233
..1222233..
...12223...
....KkK....
....1223..."""), {}),
    "mahogany": (r("""
.....G.....
..G.121.G..
..12121123.
G.12121123G
12.121213.2
.12.oqq.23.
..1oqqqQ3..
...oqqqQ...
....qQQ....
....GGG....
....1223..."""), {}),
    "ebony": (r("""
.....o.....
....oOO....
....1.2....
...12.23...
..12.o.23..
..1.oqq.2..
.12.oqqQ23.
.12.qqqQ23.
..1..QQ.2..
..12...23..
...12.23...
....oOO....
....1223..."""), {"o": "#e6ecf4", "O": "#98a4b8"}),
}

# ---------------- Icons ----------------
WOODS = {"hickory": ramp("#3c2a14", "#7c5e34", "#b88f56", "#dcbc88", "#fcecc8"), "mahogany": ramp("#2c0a0c", "#641c1c", "#983430", "#cc6050", "#f8ac94"),
         "ebony": ramp("#16141e", "#37333f", "#5a5566", "#8e889c", "#d0cadc")}
FLAT = ((-3.6, -16, 1.1), (-.6, -12.4, 2.2), (3, -8.6, 3.3), (5.4, -5, 3), (6, -2.4, 1.6), (6, 2.4, 1.6), (5.4, 5, 3), (3, 8.6, 3.3), (-.6, 12.4, 2.2), (-3.6, 16, 1.1))
EARS = ((3.4, -17.2, 1.5), (-1, -14.4, 1.7), (-2.4, -11.4, 2), (1.4, -7.6, 2.6), (5.4, -3.6, 2.6), (6.2, 0, 2.4), (5.4, 3.6, 2.6), (1.4, 7.6, 2.6), (-2.4, 11.4, 2), (-1, 14.4, 1.7), (3.4, 17.2, 1.5))
CUPID = ((-4, -15.6, 1), (.6, -13.2, 1.9), (5.8, -9, 2.7), (6, -5.4, 2.5), (2.4, -2, 2), (1.8, 0, 2), (2.4, 2, 2), (6, 5.4, 2.5), (5.8, 9, 2.7), (.6, 13.2, 1.9), (-4, 15.6, 1))


def bow(col, arc, string=CREAM, more=None, grip=None, at=6, nock=0):
    def draw(c, strung=True):
        P = slant(1.6, 14.4)
        if strung:
            a, b = arc[nock], arc[-1 - nock]
            c.limb([P(a[0], a[1]) + (.75,), P(b[0], b[1]) + (.75,)], string)
        c.curve([P(a, b) + (q,) for a, b, q in arc], col)
        if more:
            more(c, P)
        c.limb([P(at, -2.4) + (2.7,), P(at, 2.4) + (2.7,)], grip)
    return draw


def ears(c, P):
    for s in (-1, 1):
        c.limb([P(-2.4, s * 11.2) + (2.3,), P(-2, s * 12.2) + (2.3,)], TEAL)


def points(c, P):
    for s in (-1, 1):
        c.limb([P(.2, s * 13.4) + (2.1,), P(-4.4, s * 15.8) + (1,)], SILVER)


def knot(c, P):
    c.limb([P(-5, 3) + (2.4,), P(-9.6, 4.4) + (1.1,)], WOODS["hickory"])
    c.ball(*P(0, 2), 7.8, 7.8, WOODS["hickory"])


def fan(c, P):
    for deg in (-64, 64, -33, 33, 0):
        a = math.radians(deg)
        u, v = math.sin(a), math.cos(a)
        at = lambda t, s: P(u * t + v * s, -4 + v * t - u * s)
        c.plate([at(2, -1), at(9, -2.7), at(11.8, 0), at(9, 2.7), at(2, 1)], WOODS["mahogany"], bevel=1.2)
        c.ball(*at(10.8, 0), 1.7, 1.7, GOLD)


def cage(c, P):
    for s in (-1, 1):
        c.curve([P(0, -6) + (1.8,), P(s * 6.6, -1) + (2.1,), P(s * 5.6, 5) + (2,), P(0, 12) + (1.6,)], WOODS["ebony"])
    c.plate([P(-2.6, 9.6), P(0, 15), P(2.6, 9.6), P(0, 8)], SILVER, bevel=1)


ICONS = {
    "bow_hickory": bow(WOODS["hickory"], FLAT, grip=HIDE),
    "bow_mahogany": bow(WOODS["mahogany"], EARS, more=ears, grip=TEAL, nock=2),
    "bow_ebony": bow(WOODS["ebony"], CUPID, WHITE, points, SILVER, 2),
    "staff_hickory": W.staff(WOODS["hickory"], knot, SEA, HIDE, (0, 2), 4.6),
    "staff_mahogany": W.staff(WOODS["mahogany"], fan, VIOLET, GOLD, (0, -1), 4.2),
    "staff_ebony": W.staff(WOODS["ebony"], cage, WHITE, SILVER, (0, 2.4), 3.6),
}


def icon(name):
    return plain(ICONS[name]).picture()
