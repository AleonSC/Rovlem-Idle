"""Swords, bows, staves, arrows and the rare weapons, in the icon standard. Every tier keeps the shape it has in your hand (art/worn/held.py)."""
import math

from ..beasts.clay import ramp
from ..plain import CREAM, EMBER, GLASS, GOLD, GREY, HIDE, INK, LEAF, METAL, PALE, PLUM, RED, SACK, SEA, STONE, WHITE, WOOD, flat, plain, slant
from .kit import BONE, CYAN, MAIL, NIGHT, ORDER, PINK, TEAL, VIOLET, gem, star, METALS as M


# ---------------- Swords: P(a, b), a across the blade (down right), b along it (up right) ----------------

def hilt(c, P, guard, grip=HIDE, pommel=None, w=6, r=1.7, end=-15.6, sweep=0):
    c.limb([P(0, end) + (2.1,), P(0, -7) + (2,)], grip)
    c.ball(*P(0, end - .4), 2.6, 2.6, pommel or guard)
    if sweep:
        c.curve([P(-w, -6 + sweep) + (r * .7,), P(-w * .6, -6.4) + (r,), P(0, -7) + (r * 1.15,), P(w * .6, -6.4) + (r,), P(w, -6 + sweep) + (r * .7,)], guard)
    else:
        c.limb([P(-w, -6.6) + (r,), P(w, -6.6) + (r,)], guard)


def blade(c, P, pts, col, core=None, b=(-4, 13), w=1.1):
    c.plate([P(*p) for p in pts], col, bevel=1.6)
    if core:
        flat(c, [P(-w, b[0]), P(w, b[0]), P(w, b[1] - 2), P(0, b[1] + 1), P(-w, b[1] - 2)], core, 3)
    else:
        c.carve([P(0, b[0]), P(0, b[1])], 1)


def copper_sword(c):
    P = slant(-1, 15)
    blade(c, P, [(-2.6, -7), (-4.8, 3), (-4.4, 9), (0, 15), (4.4, 9), (4.8, 3), (2.6, -7)], M["copper"], b=(-4, 10))
    hilt(c, P, M["copper"], w=4.6, end=-14)


def bronze_sword(c):
    P = slant(0, 16)
    blade(c, P, [(-2.8, -6), (-3.4, 0), (-5, 8), (-3.6, 14), (0, 18), (3.6, 14), (5, 8), (3.4, 0), (2.8, -6)], M["bronze"], b=(-4, 13))
    hilt(c, P, GOLD, WOOD, RED, w=5.6, sweep=-2.6)


def iron_sword(c):
    P = slant(0, 16)
    blade(c, P, [(-3.4, -6), (-3.4, 14), (0, 18.4), (3.4, 14), (3.4, -6)], M["iron"], b=(-4, 13))
    hilt(c, P, MAIL, HIDE, w=6.4)


def steel_sword(c):
    P = slant(0, 16)
    blade(c, P, [(-3.6, -6), (-3, 13), (0, 19), (3, 13), (3.6, -6)], M["steel"], b=(-4, 12))
    hilt(c, P, GOLD, SEA, GOLD, w=7, sweep=2.4)


def titanium_sword(c):
    """A falchion: one edge, widest near its end."""
    P = slant(0, 16)
    blade(c, P, [(-2.6, -6), (-3, 8), (-2, 18), (2, 16), (6.4, 10), (5.6, 4), (3, -6)], M["titanium"], b=(-20, -20))
    c.carve([P(-.6, -4), P(-.4, 13)], 1)
    hilt(c, P, TEAL, MAIL, TEAL, w=5.4, r=2)


def duskite_sword(c):
    """Barbed, a pink light down its middle."""
    P = slant(0, 16)
    pts = [(-3, -6), (-3, -1), (-7, 3), (-3.6, 4), (-3.6, 7), (-7, 11), (-3, 12), (0, 18.6)]
    blade(c, P, pts + [(-a, b) for a, b in reversed(pts[:-1])], M["duskite"], PINK, b=(-4, 12))
    hilt(c, P, VIOLET, INK, PINK, w=6, sweep=3)


def starsteel_sword(c):
    """Long and slim, a pair of white wings for a guard."""
    P = slant(0, 16)
    blade(c, P, [(-3, -6), (-3.4, 6), (0, 19), (3.4, 6), (3, -6)], M["starsteel"], WHITE, b=(-4, 11), w=.8)
    for s in (-1, 1):
        c.plate([P(s * 1, -8), P(s * 4, -8.4), P(s * 9.6, -2), P(s * 6, -3), P(s * 6.4, 0), P(s * 2, -4.6)], WHITE, bevel=1.1)
    c.limb([P(0, -15) + (2.1,), P(0, -8) + (2,)], GOLD)
    gem(c, *P(0, -7), 2.6, CYAN)


def starforged_sword(c):
    P = slant(0, 16)
    blade(c, P, [(-4.6, -6), (-4.6, 13), (0, 18.4), (4.6, 13), (4.6, -6)], M["starforged"], GOLD, b=(-4, 12), w=1.4)
    hilt(c, P, GOLD, WOOD, GOLD, w=6.4, r=2.2)
    c.plate([P(-3.4, -6.6), P(0, -3.2), P(3.4, -6.6), P(0, -10)], GOLD, bevel=1.1)


def aurorite_sword(c):
    """A sabre, curved like a leaf."""
    P = slant(0, 16)
    blade(c, P, [(-2.6, -6), (-4.4, 2), (-4, 9), (0, 15), (6, 18), (4.6, 12), (2.4, 4), (2.8, -6)], M["aurorite"], b=(-20, -20))
    c.curve([P(0, -4) + (.8,), P(-1, 4) + (.8,), P(2, 12) + (.6,)], GOLD, edge=0)
    hilt(c, P, GOLD, LEAF, GOLD, w=5.6, sweep=-3)


def astralite_sword(c):
    """A great blade, a star where the hilt begins."""
    P = slant(0, 16)
    blade(c, P, [(-4, -6), (-5.4, 10), (0, 18.6), (5.4, 10), (4, -6)], M["astralite"], CREAM, b=(-2, 11), w=.9)
    c.limb([P(0, -15.6) + (2.1,), P(0, -8) + (2,)], NIGHT)
    c.ball(*P(0, -16), 2.4, 2.4, CREAM)
    c.plate([P(-8, -6.6), P(-2, -4.6), P(0, 0), P(2, -4.6), P(8, -6.6), P(2, -8.6), P(0, -13), P(-2, -8.6)], CREAM, bevel=1)


def wooden_sword(c):
    P = slant(0, 16)
    blade(c, P, [(-3.6, -6), (-3.6, 14), (0, 17), (3.6, 14), (3.6, -6)], PALE, b=(-4, 13))
    hilt(c, P, WOOD, WOOD, w=5.4, r=1.9)


def training_sword(c):
    """Broad and blunt, its grip in rags."""
    P = slant(0, 16)
    blade(c, P, [(-4.6, -6), (-4.6, 16), (4.6, 16), (4.6, -6)], GREY, b=(-4, 13))
    hilt(c, P, WOOD, SACK, w=6, r=2)


def troll_club(c):
    P = slant(0, 16)
    c.limb([P(0, -17) + (2,), P(0, -4) + (2.8,), P(0, 5) + (5.2,), P(0, 10) + (5.6,)], WOOD)
    for a, b, q in ((-4.4, 3, -8.6), (4.4, 3, 8.6), (-4.6, 10, -9.4), (4.6, 10, 9.4)):
        c.plate([P(a, b - 2), P(q, b), P(a, b + 2)], BONE, bevel=.8)
    c.plate([P(-2, 14.8), P(0, 19), P(2, 14.8)], BONE, bevel=.8)
    c.limb([P(-2.4, -8) + (1.4,), P(2.4, -8) + (1.4,)], RED)


def wraith_blade(c):
    """A blade of cold light in a dark claw."""
    P = slant(0, 16)
    c.plate([P(*p) for p in ((-3.4, -5), (-5, 2), (-2.6, 5), (-4.4, 11), (0, 18.6), (3, 12), (1.8, 8), (5, 3), (3.4, -5))], CYAN, bevel=1.8)
    c.limb([P(0, -16) + (2.1,), P(0, -7) + (2.1,)], VIOLET)
    for s in (-1, 1):
        c.curve([P(0, -7) + (2,), P(s * 5, -7) + (1.9,), P(s * 7, -1) + (.7,)], VIOLET)


def drakefang(c):
    """A drake's fang for a blade."""
    P = slant(0, 16)
    blade(c, P, [(-3.4, -6), (-4.8, 4), (-2.4, 12), (4, 18.6), (5.4, 10), (3.6, -6)], BONE, b=(-20, -20))
    c.curve([P(1.6, -4) + (1.1,), P(1.8, 6) + (1.1,), P(3.4, 14) + (.6,)], RED, edge=0)
    hilt(c, P, GOLD, RED, RED, w=6, sweep=-3)


def reapers_scythe(c):
    c.limb([(-11, 3.4, 1.7), (-1, 16, 1.6), (6, 28, 1.7)], VIOLET)
    c.curve([(5, 27, 2.6), (-3, 28, 3.2), (-10, 23.6, 2.6), (-13.4, 15.6, .6)], METAL["steel"])
    c.limb([(4, 24.6, 2), (7, 28.6, 2)], BONE)


def cutpurse_knife(c):
    P = slant(0, 16)
    c.plate([P(-2.8, -2), P(-3.4, 8), P(1, 14.6), P(3.4, 8), P(2.8, -2)], METAL["iron"], bevel=1.6)
    c.limb([P(0, -12) + (2.8,), P(0, -4) + (2.6,)], HIDE)
    c.limb([P(-4.6, -2.6) + (1.7,), P(4.6, -2.6) + (1.7,)], GOLD)


# ---------------- Bows: the string on the diagonal, the belly to the lower right ----------------

ARC = ((-3.4, -15.4, 1.1), (1.6, -11, 2), (5.2, -4.6, 2.4), (6, 0, 2.5), (5.2, 4.6, 2.4), (1.6, 11, 2), (-3.4, 15.4, 1.1))
RECURVE = ((2.2, -17, 1.2), (-1.6, -14.4, 1.6), (1.4, -10, 2.1), (5, -5, 2.4), (6, 0, 2.5), (5, 5, 2.4), (1.4, 10, 2.1), (-1.6, 14.4, 1.6), (2.2, 17, 1.2))


def bow(col, arc=ARC, string=CREAM, grip=None, more=None, fat=1.0, at=6, nock=None):
    """at: how far out the grip sits; nock: the arc's point the string ties to (a recurve's second)."""
    def draw(c, strung=True):
        P = slant(1.6, 14.4)
        if strung:
            k = nock if nock is not None else 1 if arc is RECURVE else 0
            a, b = arc[k], arc[-1 - k]
            c.limb([P(a[0], a[1]) + (.75,), P(b[0], b[1]) + (.75,)], string)
        c.curve([P(a, b) + (r * fat,) for a, b, r in arc], col)
        if more:
            more(c, P)
        if grip:
            c.limb([P(at, -2.6) + (2.8,), P(at, 2.6) + (2.8,)], grip)
    return draw


def bands(col, at, r=2.6):
    def more(c, P):
        for a, b in at:
            for s in (-1, 1):
                c.limb([P(a, s * b - .9) + (r,), P(a, s * b + .9) + (r,)], col)
    return more


def leafy(c, P):
    c.plate([P(4.6, 6), P(3, 12), P(7, 14), P(8, 9)], LEAF, bevel=1.1)


def tips(col, r=2):
    def more(c, P):
        for s in (-1, 1):
            c.limb([P(0, s * 12.4) + (r,), P(-3.4, s * 15.4) + (r * .6,)], col)
    return more


def thorns(c, P):
    for b in (-9, -4.6, 4.6, 9):
        a = 6.6 if abs(b) < 6 else 3
        c.plate([P(a, b - 1.8), P(a + 5, b + (2 if b > 0 else -2)), P(a, b + 1.8)], PLUM, bevel=.8)


def stars(c, P):
    star(c, *P(6, 0), 5.4, GOLD, inner=.5)


def curls(col, band=None):
    """Horn tips rolled outwards."""
    def more(c, P):
        for s in (-1, 1):
            c.curve([P(1.4, s * 9) + (2.1,), P(-2, s * 11.4) + (2.1,), P(-3.4, s * 14.6) + (1.8,), P(-.6, s * 16.4) + (1.5,), P(1.6, s * 14) + (1,)], col)
            if band:
                c.limb([P(3.6, s * 6.2) + (2.7,), P(2.8, s * 7.6) + (2.7,)], band)
    return more


def ears(c, P):
    for s in (-1, 1):
        c.limb([P(-2.4, s * 11.2) + (2.3,), P(-2, s * 12.2) + (2.3,)], TEAL)


def points(c, P):
    for s in (-1, 1):
        c.limb([P(.2, s * 13.4) + (2.1,), P(-4.4, s * 15.8) + (1,)], SILVER)


# Hickory: flat limbs and a narrow grip; mahogany: long tips curled away; ebony: a cupid's bow.
FLAT = ((-3.6, -16, 1.1), (-.6, -12.4, 2.2), (3, -8.6, 3.3), (5.4, -5, 3), (6, -2.4, 1.6), (6, 2.4, 1.6), (5.4, 5, 3), (3, 8.6, 3.3), (-.6, 12.4, 2.2), (-3.6, 16, 1.1))
EARS = ((3.4, -17.2, 1.5), (-1, -14.4, 1.7), (-2.4, -11.4, 2), (1.4, -7.6, 2.6), (5.4, -3.6, 2.6), (6.2, 0, 2.4), (5.4, 3.6, 2.6), (1.4, 7.6, 2.6), (-2.4, 11.4, 2), (-1, 14.4, 1.7), (3.4, 17.2, 1.5))
CUPID = ((-4, -15.6, 1), (.6, -13.2, 1.9), (5.8, -9, 2.7), (6, -5.4, 2.5), (2.4, -2, 2), (1.8, 0, 2), (2.4, 2, 2), (6, 5.4, 2.5), (5.8, 9, 2.7), (.6, 13.2, 1.9), (-4, 15.6, 1))
SHORT = ((-1.4, -11, 1.8), (3.4, -6.6, 2.2), (5.6, 0, 2.6), (3.4, 6.6, 2.2), (-1.4, 11, 1.8))
SILVER = ramp("#485064", "#8c98ac", "#ccd4e0", "#f0f4fa", "#ffffff")
WOODS = {"normal": WOOD, "oak": ramp("#2c180e", "#5c3820", "#8c5c38", "#b48458", "#dcb48c"), "willow": ramp("#2a2c10", "#5a5c24", "#8c8c40", "#b8b868", "#e4e4a4"),
         "maple": ramp("#401808", "#84381c", "#bc5c30", "#e08c58", "#ffc49c"), "yew": ramp("#24100c", "#54281c", "#844834", "#b07458", "#dcac90"),
         "ironwood": ramp("#1c2430", "#445064", "#6c7c94", "#9cacc0", "#d4dce8"), "elderwood": ramp("#1c1034", "#442c64", "#6c4c98", "#9c7ccc", "#d4bcf4"),
         "hickory": ramp("#3c2a14", "#7c5e34", "#b88f56", "#dcbc88", "#fcecc8"), "mahogany": ramp("#2c0a0c", "#641c1c", "#983430", "#cc6050", "#f8ac94"),
         "ebony": ramp("#16141e", "#37333f", "#5a5566", "#8e889c", "#d0cadc")}
HORN = ramp("#4c3420", "#957248", "#d4ac74", "#f4d8a8", "#fff4dc")
TITAN = ramp("#2c241e", "#665648", "#9c8874", "#c8b8a4", "#f0e6d8")
STARHORN = ramp("#1a1236", "#40306c", "#6854a0", "#9888d0", "#d4ccf8")
BOWS = {"bow_normal": bow(WOOD), "bow_oak": bow(WOODS["oak"], more=leafy, fat=1.2), "bow_willow": bow(WOODS["willow"], RECURVE, grip=HIDE),
        "bow_maple": bow(WOODS["maple"], RECURVE, grip=GOLD, more=bands(RED, ((2.6, 8),))), "bow_yew": bow(WOODS["yew"], more=tips(BONE), grip=GOLD),
        "bow_ironwood": bow(WOODS["ironwood"], fat=1.1, more=bands(METAL["steel"], ((3.6, 8), (-1.4, 13.4)), 2.5), grip=SEA),
        "bow_elderwood": bow(WOODS["elderwood"], RECURVE, PLUM, GOLD, thorns), "bow_astral": bow(CREAM, more=stars, string=GOLD, fat=1.05),
        "bow_horn": bow(HORN, SHORT, more=curls(HORN), grip=HIDE), "bow_titanhorn": bow(TITAN, SHORT, more=curls(TITAN, BONE), grip=GOLD, fat=1.15),
        "bow_starhorn": bow(STARHORN, SHORT, CYAN, GOLD, curls(STARHORN, CYAN), 1.1),
        "bow_hickory": bow(WOODS["hickory"], FLAT, grip=HIDE), "bow_mahogany": bow(WOODS["mahogany"], EARS, more=ears, grip=TEAL, nock=2),
        "bow_ebony": bow(WOODS["ebony"], CUPID, WHITE, SILVER, points, at=2, nock=0),
        "crude_bow": bow(PALE, ((-2.4, -14.4, 1.4), (3, -7, 2.4), (3.4, 0, 1.9), (4, 7, 2.5), (-2, 14.4, 1.3)), SACK, SACK)}


def slingshot(c):
    c.limb([(0, 3, 2.7), (0, 15, 2.7)], WOOD)
    for s in (-1, 1):
        c.curve([(0, 13, 2.7), (s * 6, 18, 2.6), (s * 8.4, 26, 2.4)], WOOD)
    c.curve([(-8.4, 26, 1.2), (0, 18.6, 1.3), (8.4, 26, 1.2)], RED)
    c.ball(0, 20, 3.4, 3, STONE)


# ---------------- Staves: a thick pole to the lower left, the head at the top right ----------------

CROOK = ((-1.2, -4, 2), (-5.6, 1.4, 2.1), (-5, 7.6, 2.2), (.6, 10.4, 2.1), (5.4, 7, 2), (5.4, 2.6, 1.4))


def staff(wood, head, stone=None, collar=None, at=(0, 3), r=4.6):
    """head(c, P) draws what holds the stone, behind it; at: the stone's place."""
    def draw(c, finished=True):
        P = slant(4.6, 20.6)
        c.limb([(-11.6, 4.4, 2), P(0, -5) + (2,)], wood)
        head(c, P)
        if collar:
            c.limb([P(-2.2, -6) + (1.7,), P(2.2, -6) + (1.7,)], collar)
        if stone and finished:
            gem(c, *P(*at), r, stone)
    return draw


def fork(col, w=6, up=6, r=2):
    def head(c, P):
        for s in (-1, 1):
            c.curve([P(0, -6) + (r,), P(s * w, -1) + (r,), P(s * w, up) + (r * .55,)], col)
    return head


def crook(col, pts=CROOK, k=1.0):
    return lambda c, P: c.curve([P(a, b) + (q * k,) for a, b, q in pts], col)


def leaves(c, P):
    fork(WOODS["oak"], 5.4, 6)(c, P)
    for a, b, x, y in ((-5, -1, -10, 5), (5, -1, 10, 5), (-4.6, 5, -3, 12), (4.6, 5, 3, 12)):
        mx, my = (a + x) / 2, (b + y) / 2
        dx, dy = (y - b) * .42, (a - x) * .42
        c.plate([P(a, b), P(mx + dx, my + dy), P(x, y), P(mx - dx, my - dy)], LEAF, bevel=1.1)


def flame(c, P):
    for pts in (((-2, -5), (-7.6, 0), (-7, 9), (-3.6, 5)), ((2, -5), (7.6, 0), (7, 9), (3.6, 5)), ((-4, 2), (0, 13), (4, 2))):
        c.plate([P(*p) for p in pts], GOLD, bevel=1.1)


def wings(c, P):
    for s in (-1, 1):
        c.plate([P(s * 1, -6), P(s * 5, -5), P(s * 10, 3), P(s * 6.6, 2), P(s * 6.6, 7), P(s * 2.6, 2)], BONE, bevel=1.2)


def crystal(c, P):
    fork(METAL["steel"], 5, 0, 2.2)(c, P)


def halo(c, P):
    c.curve([P(0, -6) + (1.6,), P(-7, -2) + (1.8,), P(-7, 6) + (1.8,), P(0, 11) + (1.8,), P(7, 6) + (1.8,), P(7, -2) + (1.8,), P(0, -6) + (1.6,)], GOLD)


def antlers(col, tip=None):
    def head(c, P):
        for s in (-1, 1):
            c.curve([P(0, -6) + (2.2,), P(s * 6.4, -2) + (2.2,), P(s * 7, 4) + (1.7,), P(s * 4.6, 10) + (.6,)], col)
            c.limb([P(s * 6.6, -1) + (1.7,), P(s * 10.4, 1.6) + (.6,)], tip or col)
    return head


def tuft(c, P):
    c.limb([P(-3, -3) + (1.5,), P(3, -3) + (1.5,)], SACK)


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


STAVES = {"staff_normal": staff(WOOD, fork(WOOD), CYAN), "staff_oak": staff(WOODS["oak"], leaves, LEAF, at=(0, 2)),
          "staff_willow": staff(WOODS["willow"], crook(WOODS["willow"]), GOLD, GOLD, (.2, 3.2), 3.6), "staff_maple": staff(WOODS["maple"], flame, EMBER, GOLD, (0, 2), 4.4),
          "staff_yew": staff(WOODS["yew"], wings, RED, GOLD, (0, 2), 4.4), "staff_ironwood": staff(WOODS["ironwood"], crystal, None, METAL["steel"]),
          "staff_elderwood": staff(WOODS["elderwood"], fork(WOODS["elderwood"], 6.6, 7.6, 2.3), PLUM, GOLD, (0, 3), 4.8), "staff_astral": staff(NIGHT, halo, None, GOLD),
          "staff_horn": staff(HORN, crook(HORN), EMBER, HIDE, (.2, 3.2), 3.6), "staff_titanhorn": staff(TITAN, antlers(TITAN, BONE), GLASS, BONE, (0, 2.6)),
          "staff_hickory": staff(WOODS["hickory"], knot, SEA, HIDE, (0, 2), 4.6), "staff_mahogany": staff(WOODS["mahogany"], fan, VIOLET, GOLD, (0, -1), 4.2),
          "staff_ebony": staff(WOODS["ebony"], cage, WHITE, SILVER, (0, 2.4), 3.6),
          "staff_starhorn": staff(STARHORN, antlers(STARHORN, CYAN), EMBER, GOLD, (0, 2.6)), "crude_staff": staff(PALE, tuft, STONE, None, (0, 3), 5)}


def ironwood_staff(c, finished=True):
    STAVES["staff_ironwood"](c)
    if finished:
        P = slant(4.6, 20.6)
        c.plate([P(-4.6, 2), P(0, 12.4), P(4.6, 2), P(0, -4)], GLASS, bevel=1.6)


def astral_staff(c, finished=True):
    STAVES["staff_astral"](c)
    if finished:
        P = slant(4.6, 20.6)
        star(c, *P(0, 2.4), 6.4, WHITE, inner=.4)


def simple_wand(c):
    c.curve([(-9, 5, 2.6), (-3, 12, 2), (2, 18, 2.1), (9, 26, 1.4)], WOOD)
    c.limb([(-2, 13, 1.7), (-6.4, 18, 1)], WOOD)
    c.plate([(2, 17), (4, 12.4), (8.6, 10.6), (13.4, 11), (11.6, 15.6), (7.4, 18.4)], LEAF, bevel=1.2)
    c.carve([(4, 16.4), (11.6, 12)], 1)


# ---------------- Arrows: one fat arrow, point up ----------------

def arrow(wood, head, feather, barbed=False):
    def draw(c):
        P = slant(0, 16)
        for s in (-1, 1):
            c.plate([P(s * .6, -6), P(s * 5.4, -10), P(s * 5.4, -18), P(s * .6, -14)], feather, bevel=1.1)
        c.limb([P(0, -17) + (1.5,), P(0, 8) + (1.5,)], wood)
        if barbed:
            c.plate([P(0, 19), P(3.6, 9), P(7.4, 3), P(2, 6), P(-2, 6), P(-7.4, 3), P(-3.6, 9)], head, bevel=1.3)
            c.limb([P(-1.8, 4.6) + (1.2,), P(1.8, 4.6) + (1.2,)], RED)
        elif head:
            c.plate([P(0, 18.6), P(5.8, 6), P(0, 8), P(-5.8, 6)], head, bevel=1.3)
        else:
            c.plate([P(0, 17), P(2.6, 7), P(-2.6, 7)], PALE, bevel=1)
    return draw


def training_arrow(c):
    """A cork for a head."""
    P = slant(0, 16)
    arrow(PALE, None, SACK)(c)
    c.ball(*P(0, 11), 5, 5, SACK)


ARROWS = {"arrow_wooden": arrow(WOOD, None, WHITE), "arrow_bronze": arrow(WOOD, M["bronze"], WHITE), "arrow_iron": arrow(WOODS["oak"], M["iron"], WHITE),
          "arrow_steel": arrow(WOODS["willow"], M["steel"], SEA), "arrow_duskite": arrow(WOODS["maple"], M["duskite"], VIOLET),
          "arrow_starsteel": arrow(WOODS["yew"], M["starsteel"], RED), "arrow_ironwood": arrow(WOODS["ironwood"], M["starsteel"], SEA),
          "arrow_elderwood": arrow(WOODS["elderwood"], M["starsteel"], GOLD), "arrow_barbed_yew": arrow(WOODS["yew"], BONE, LEAF, True),
          "arrow_barbed_ironwood": arrow(WOODS["ironwood"], BONE, SEA, True), "arrow_barbed_elderwood": arrow(WOODS["elderwood"], BONE, PLUM, True), "arrow_training": training_arrow}

SWORDS = {m + "_sword": globals()[m + "_sword"] for m in ORDER}
RARE = {k: globals()[k] for k in ("troll_club", "wraith_blade", "drakefang", "reapers_scythe", "cutpurse_knife", "wooden_sword", "training_sword", "slingshot", "simple_wand")}
FULL = dict(STAVES, staff_ironwood=ironwood_staff, staff_astral=astral_staff)
WEAPONS = dict(SWORDS, **RARE, **BOWS, **FULL, **ARROWS)
UNFINISHED = dict({"unstrung_" + k: (lambda f: lambda c: f(c, False))(f) for k, f in BOWS.items()},
                  **{"blank_" + k: (lambda f: lambda c: f(c, False))(f) for k, f in FULL.items() if k != "crude_staff"})
ICONS = {k: plain(f) for k, f in dict(WEAPONS, **UNFINISHED).items()}
