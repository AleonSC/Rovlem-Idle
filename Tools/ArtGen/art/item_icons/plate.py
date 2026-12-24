"""Plate armour and shields: ten metals, each with the shape it has on you (art/worn/plate.py, held.py) and one sign its whole set shares.
Heads look right, as worn; bodies, legs and shields are seen from the front."""
from ..beasts.clay import ramp
from ..plain import CREAM, GOLD, HIDE, INK, RED, SACK, SEA, SLATE, STONE, WHITE, box, flat, plain
from .kit import BONE, MAIL, MOSS, NIGHT, ORDER, PINK, TEAL, VIOLET, mirror, star, METALS as M

SKULL = [(-11, 5), (-11.4, 16), (-8.4, 23.6), (-1.6, 27), (5.4, 25.6), (9.8, 20.6), (10.6, 13), (9, 3), (0, 2), (-8, 2.6)]


# ---------------- Signs ----------------

def cross(c, x, y, r, col=GOLD):
    c.limb([(x, y - r, r * .34), (x, y + r * .8, r * .34)], col)
    c.limb([(x - r * .8, y + r * .2, r * .34), (x + r * .8, y + r * .2, r * .34)], col)


def diamond(c, x, y, r, col):
    c.plate([(x, y + r * 1.25), (x + r, y), (x, y - r * 1.25), (x - r, y)], col, bevel=1)


def sun(c, x, y, r, col=GOLD):
    star(c, x, y, r * 1.25, col, inner=.62, points=8)
    c.ball(x, y, r * .5, r * .5, CREAM)


def leaf(c, x, y, r, col=GOLD):
    c.plate([(x, y + r * 1.3), (x + r * .8, y + r * .1), (x, y - r * 1.3), (x - r * .8, y + r * .1)], col, bevel=1)
    c.carve([(x, y - r), (x, y + r)], 1)


SIGN = {"steel": cross, "duskite": lambda c, x, y, r: diamond(c, x, y, r, PINK), "starsteel": lambda c, x, y, r: diamond(c, x, y, r, WHITE),
        "starforged": sun, "aurorite": leaf, "astralite": lambda c, x, y, r: star(c, x, y, r * 1.4, CREAM)}


# ---------------- Shields ----------------

def heater(w=11.4, top=28, tip=2):
    return [(-w, top), (w, top), (w, 15), (w * .72, 8), (0, tip), (-w * .72, 8), (-w, 15)]


def shrunk(pts, k, y=16):
    return [(x * k, y + (b - y) * k) for x, b in pts]


def copper_shield(c):
    c.ball(0, 16, 11.4, 11.4, M["copper"])
    c.ball(0, 16, 8.4, 8.4, M["copper"], lift=-1)
    c.ball(0, 16, 4.4, 4.4, M["copper"], lift=1)


def bronze_shield(c):
    c.ball(0, 16, 13, 13, M["bronze"])
    c.ball(0, 16, 9.6, 9.6, RED)
    c.ball(0, 16, 4, 4, GOLD)


def iron_shield(c):
    c.plate(heater(), M["iron"], bevel=1.8)
    c.limb([(0, 27, 1.7), (0, 4, 1.4)], MAIL)
    c.limb([(-10.4, 19, 1.7), (10.4, 19, 1.7)], MAIL)
    c.ball(0, 19, 3.6, 3.6, M["iron"])


def steel_shield(c):
    c.plate(heater(), M["steel"], bevel=1.6)
    c.plate([(-8.6, 25.4), (0, 25.4), (0, 16), (-8.6, 16)], SEA, bevel=.6)
    c.plate([(0, 16), (8.6, 16), (6, 9.4), (0, 5.4)], SEA, bevel=.6)
    c.limb([(0, 26, 1.4), (0, 5, 1.2)], GOLD)
    c.limb([(-9.4, 16.4, 1.4), (9.4, 16.4, 1.4)], GOLD)


def titanium_shield(c):
    """A tower."""
    c.plate([(-10, 29.4), (10, 29.4), (11.4, 27), (11.4, 4.4), (10, 2), (-10, 2), (-11.4, 4.4), (-11.4, 27)], M["titanium"], bevel=1.8)
    for y in (24.4, 7):
        c.plate(box(-11, y - 2, 11, y + 2), TEAL, bevel=1)
    c.ball(0, 15.6, 4.6, 5, TEAL)


def duskite_shield(c):
    c.plate(mirror([(0, 24), (-6, 24), (-10, 30), (-12.4, 21), (-9.4, 12), (-4, 7), (0, 2)]), M["duskite"], bevel=1.8)
    c.carve([(0, 23), (0, 4)], 1)
    diamond(c, 0, 16.4, 4.6, PINK)


def starsteel_shield(c):
    c.plate(shrunk(heater(11, 27, 2), 1), M["starsteel"], bevel=1.8)
    for s in (-1, 1):
        c.plate([(s * 5, 20), (s * 8, 29), (s * 13.6, 30), (s * 13, 23), (s * 12.4, 17), (s * 9, 14)], WHITE, bevel=1.4)
    c.limb([(-8.6, 11, 1.5), (0, 9.4, 1.5), (8.6, 11, 1.5)], GOLD)
    diamond(c, 0, 19, 3.8, WHITE)


def starforged_shield(c):
    eight = [(-5, 29), (5, 29), (12.4, 21.4), (12.4, 10.6), (5, 3), (-5, 3), (-12.4, 10.6), (-12.4, 21.4)]
    c.plate(eight, GOLD, bevel=1.6)
    c.plate(shrunk(eight, .76), M["starforged"], bevel=1.4)
    sun(c, 0, 16, 5.4)


def aurorite_shield(c):
    c.plate(mirror([(0, 30), (-6, 25), (-10.4, 18), (-9.4, 10), (-5, 5), (0, 2)]), M["aurorite"], bevel=2)
    c.limb([(0, 29, 1.2), (0, 3, 1.4)], GOLD)
    for s in (-1, 1):
        for y in (9, 15):
            c.limb([(0, y, 1.1), (s * 6.6, y + 5, .8)], GOLD, edge=0)


def astralite_shield(c):
    c.plate(mirror([(0, 30), (-4, 26), (-12.6, 27), (-10.6, 18), (-12.6, 13), (-7, 8), (0, 2)]), CREAM, bevel=1.4)
    c.plate(mirror([(0, 26.4), (-3.4, 23.6), (-9.4, 24), (-8, 17.6), (-9, 13.4), (-5, 9), (0, 5.4)]), M["astralite"], bevel=1.6)
    star(c, 0, 16.6, 7, CREAM)


def wyvern_shield(c):
    c.plate(heater(11, 26, 2), TEAL, bevel=2)
    for s in (-1, 1):
        c.curve([(s * 6, 24, 2.6), (s * 11, 26, 2.2), (s * 12.4, 30, .7)], BONE)
        for y in (20, 14.6, 9.6):
            c.carve([(0, y - 2.4), (s * (9.6 - (20 - y) * .3), y + 1.4)], 1)
    c.ball(0, 17, 4, 4, GOLD)


def starward_aegis(c):
    c.ball(0, 16, 11.6, 13.6, M["aurorite"])
    c.ball(0, 16, 8.8, 10.8, NIGHT)
    star(c, 0, 16, 7.6, GOLD)


def lantern(body, light, shut=False):
    def draw(c):
        c.curve([(-5, 23, 1.2), (-4, 28.4, 1.2), (4, 28.4, 1.2), (5, 23, 1.2)], body)
        c.plate([(-8, 20), (-4, 25), (4, 25), (8, 20)], body, bevel=1.4)
        c.plate(box(-7, 5, 7, 20), body, bevel=1, lift=-1)
        c.plate(box(-4.4, 7, 4.4, 18), light, bevel=2.4)
        if shut:
            c.plate(box(-4.6, 6.6, 1, 18.4), body, bevel=1)
        c.plate([(-9, 2), (9, 2), (8, 6), (-8, 6)], body, bevel=1.2)
    return draw


# ---------------- Helmets ----------------

def slit(c, y=14, x0=3, x1=11.4, h=1.5):
    flat(c, box(x0, y - h, x1, y + h), INK)


def copper_helmet(c):
    """A kettle hat."""
    c.curve([(-7.4, 12, 1.1), (-4, 4.6, 1.1), (4, 4.6, 1.1), (7.4, 12, 1.1)], HIDE)
    c.plate([(-9.4, 12), (-8.6, 19), (-5, 24.6), (0, 26.6), (5, 24.6), (8.6, 19), (9.4, 12)], M["copper"], bevel=2.6)
    c.plate([(-1.6, 27.6), (1.6, 27.6), (1.6, 15), (-1.6, 15)], M["copper"], bevel=.8, lift=1)
    c.plate([(-9.4, 16), (9.4, 16), (14, 10), (-14, 10)], M["copper"], bevel=1.8)
    for x in (-6, 0, 6):
        flat(c, box(x - 1, 12, x + 1, 14), M["copper"], 4)


def crest(c, col, r=3):
    c.curve([(8, 25, r * .7), (2, 27.4, r), (-6, 25.8, r), (-11, 18, r), (-12, 9, r * .7)], col)


def bronze_helmet(c):
    c.plate(SKULL, M["bronze"], bevel=2.6)
    flat(c, [(3, 17), (11, 17), (11, 13.4), (8, 12.4), (8, 2), (5, 2), (5, 11), (3, 13)], INK)
    c.curve([(9, 24, 2), (3, 27, 2.9), (-6, 25.6, 3), (-11, 18.6, 2.9), (-11.4, 8, 1.8)], RED)


def iron_helmet(c):
    """A pointed cap on a curtain of mail."""
    c.plate([(-10, 16), (-11.6, 4), (-7, 2), (4, 2.4), (8, 6), (9, 16)], MAIL, bevel=2)
    flat(c, [(2, 16), (9.6, 16), (9.6, 8), (6, 6), (2, 9)], INK)
    c.plate([(-10.4, 15), (-8, 22), (-1, 29.6), (6.4, 23), (9.8, 15)], M["iron"], bevel=2.4)
    c.limb([(-10.4, 15.6, 1.7), (10.4, 15.6, 1.7)], M["iron"], lift=-1)
    c.limb([(9.6, 15, 1.3), (9.8, 9, 1.2)], M["iron"])


def steel_helmet(c):
    """A great helm with a blue plume."""
    c.curve([(-1, 26, 2), (-6, 29, 2.6), (-11.4, 25, 2.4), (-13, 18, 1)], SEA)
    c.plate([(-9.6, 4), (-9.6, 20), (-5, 26), (4, 26), (9.6, 20.6), (11, 12), (8.6, 3), (0, 2)], M["steel"], bevel=2.2)
    c.limb([(4.4, 25, 1.3), (5.4, 3.6, 1.2)], GOLD)
    c.limb([(-8.6, 12.6, 1.4), (10, 12.6, 1.4)], GOLD)
    slit(c, 16.4, 1, 3.6, 1.4)
    slit(c, 16.4, 6.6, 12, 1.4)


def titanium_helmet(c):
    """A sallet: a long tail over the neck, one slit."""
    c.plate([(-14, 8), (-9.6, 17), (-7, 24), (0, 27.6), (7, 24.6), (10.4, 17), (11, 11), (4, 9), (-5, 9)], M["titanium"], bevel=2.4)
    c.plate([(1, 10), (11, 11), (9, 3), (3, 3)], M["titanium"], bevel=1.6, lift=-1)
    slit(c, 14.4, 2, 12, 1.4)
    c.limb([(-6, 22, 1.3), (0, 25.4, 1.4), (6, 23.6, 1.3)], TEAL)


def duskite_helmet(c):
    for q, k in ((-1, -1), (1, 0)):
        c.curve([(q * 4 - 2, 22, 2.8), (q * 8 - 3, 26, 2.4), (q * 9 - 3, 30, .7)], BONE, lift=k)
    c.plate(SKULL[:2] + [(-8, 21), (-1.6, 24), (5.4, 22.6)] + SKULL[5:], M["duskite"], bevel=2.6)
    flat(c, [(1.6, 15.6), (11, 17), (11, 11), (4, 11)], INK)
    c.limb([(5, 13.6, .9), (9.6, 14.2, .9)], PINK, edge=0)
    for x in (4, 7):
        c.carve([(x, 9), (x - .4, 4)], 1)


def starsteel_helmet(c):
    """A great white wing over the ear."""
    c.plate(SKULL[:2] + [(-8, 21), (-1.6, 24), (5.4, 22.6)] + SKULL[5:], M["starsteel"], bevel=2.6)
    slit(c, 13.6, 3, 12)
    c.limb([(1, 17, 1.4), (10, 17, 1.4)], GOLD)
    c.plate([(1, 8), (-6, 10), (-10, 16), (-13.6, 29.6), (-7, 26), (-5, 27), (-2, 21), (0, 21), (2.6, 14)], WHITE, bevel=1.5)
    c.carve([(-10, 24), (-3, 13)], 1)
    c.carve([(-5, 23), (-1, 14)], 1)


def starforged_helmet(c):
    """A gold crest and a gold face guard."""
    c.plate(SKULL, M["starforged"], bevel=2.6)
    flat(c, [(3, 17.6), (11, 17.6), (11, 13), (8, 13), (8, 3), (5, 3), (5, 13), (3, 13)], INK)
    c.limb([(2, 19, 1.3), (10.4, 19, 1.3)], GOLD)
    crest(c, GOLD, 2.8)
    c.ball(-4, 14, 3, 3, GOLD)


def aurorite_helmet(c):
    """Gold antlers and a leaf over the cheek."""
    c.plate([(x, y * .84 + .4) for x, y in SKULL], M["aurorite"], bevel=2.6)
    slit(c, 12.4, 3, 12)
    for s, x in ((-1, -4), (1, 3)):
        c.curve([(x, 21.6, 1.6), (x + s * 4, 25, 1.5), (x + s * 4, 30, .8)], GOLD)
        c.limb([(x + s * 3.6, 25, 1.4), (x + s * 8, 27.4, .7)], GOLD)
    c.plate([(1, 14), (-7, 13), (-8, 6), (-1, 4), (3, 9)], GOLD, bevel=1.4)
    c.carve([(1, 13), (-7, 6)], 1)


def astralite_helmet(c):
    """A crown on its brow, a star at its side."""
    c.plate([(x, y * .84 + .4) for x, y in SKULL], M["astralite"], bevel=2.6)
    slit(c, 12.4, 4, 12)
    c.plate([(-11, 17), (-12, 27), (-7, 22.4), (-3.6, 30), (0, 23), (4.6, 30), (6.4, 22.4), (11.4, 26), (10.4, 17)], CREAM, bevel=1.4)
    star(c, -4, 9.6, 5.4, CREAM)


def bone_helmet(c):
    """A skull."""
    c.ball(-1, 17, 11, 10.6, BONE)
    c.plate([(-4, 11), (9, 11), (8, 3), (-2, 3)], BONE, bevel=1.4)
    c.ball(6, 15.6, 3, 3.4, INK)
    c.ball(-1.4, 15.6, 3, 3.4, INK)
    for x in (1, 4, 7):
        c.carve([(x, 3), (x, 7)], 2)


def golem_helm(c):
    c.plate([(-11, 4), (-12.4, 14), (-10, 24), (-3, 28.4), (6, 27), (11, 21), (12, 10), (9, 2.6), (-6, 2)], STONE, bevel=2.8)
    c.plate([(-10, 22), (-4, 28), (2, 27), (-3, 23), (-5, 19)], MOSS, bevel=1.2)
    flat(c, box(2, 13, 12, 18), INK)
    c.plate(box(4, 14, 11, 17), GOLD, bevel=1)
    c.carve([(3, 8), (11, 8)], 2)


def training_helmet(c):
    """Padded cloth, a strap round it."""
    c.plate([(-10.6, 4), (-10.6, 17), (-7, 24), (0, 27), (7, 24), (10, 17), (4, 14), (1, 8), (-3, 3)], SACK, bevel=2.4)
    for a in (((-5, 25), (-6, 5)), ((2, 26), (0, 14))):
        c.carve(a, 1)
    c.limb([(-10.4, 16.4, 1.6), (9.8, 16.4, 1.6)], HIDE)


# ---------------- Bodies ----------------

def cuirass(c, col, skirt=None, shoulder=None, waist=HIDE, belt=None, flare=9):
    """shoulder(c, s): what covers each arm; None: a round plate."""
    c.plate([(-6.6, 10), (6.6, 10), (flare, 2), (-flare, 2)], skirt or col, bevel=1.6, lift=0 if skirt else -1)
    for s in (-1, 1):
        if shoulder is None:
            c.ball(s * 10, 21, 4.4, 5, col)
    flat(c, [(-5, 28), (5, 28), (4, 23), (-4, 23)], INK)
    c.plate([(-8.4, 26), (-5, 28.6), (-3, 24.6), (3, 24.6), (5, 28.6), (8.4, 26), (9, 16), (6.8, 9), (-6.8, 9), (-9, 16)], col, bevel=2.4)
    c.limb([(-6.6, 9.6, 1.4), (6.6, 9.6, 1.4)], waist)
    if belt:
        c.ball(0, 9.6, 2, 2, belt)
    if shoulder:
        for s in (-1, 1):
            shoulder(c, s)


def pauldron(col, trim=None, r=5.2, y=23):
    def draw(c, s):
        c.ball(s * 10, y - 4.6, 3.4, 3.6, col, lift=-1)
        c.ball(s * 9.8, y, r - .4, r - .6, col)
        if trim:
            c.limb([(s * 6.4, y - 3.8, 1.2), (s * 13.4, y - 3.4, 1.2)], trim)
    return draw


def spiked(col, tip):
    def draw(c, s):
        pauldron(col, None, 5, 22)(c, s)
        c.plate([(s * 7, 25), (s * 11.6, 30.4), (s * 12.6, 22.6)], tip, bevel=1)
    return draw


def copper_platebody(c):
    cuirass(c, M["copper"], HIDE, belt=GOLD)
    c.carve([(0, 23), (0, 11)], 1)


def bronze_platebody(c):
    """Shaped like a chest, a red skirt under it."""
    cuirass(c, M["bronze"], RED, pauldron(M["bronze"]), belt=GOLD)
    c.carve([(0, 23), (0, 12)], 1)
    for s in (-1, 1):
        c.carve([(s * 1, 17), (s * 6.4, 16)], 1)
        c.carve([(s * 3, 8), (s * 4, 2)], 1)


def iron_platebody(c):
    """A breastplate over mail."""
    cuirass(c, M["iron"], MAIL, lambda c, s: c.plate([(s * 6, 27), (s * 11, 25.6), (s * 14, 16), (s * 9, 14.4), (s * 7.6, 20)], MAIL, bevel=1.6), MAIL)
    c.carve([(0, 23), (0, 11)], 1)


def steel_platebody(c):
    cuirass(c, M["steel"], SEA, pauldron(M["steel"], GOLD), GOLD)
    cross(c, 0, 17, 4.6)


def titanium_platebody(c):
    """Hoops of plate."""
    cuirass(c, M["titanium"], TEAL, pauldron(M["titanium"], TEAL), TEAL)
    for y in (13.4, 17.4, 21.4):
        c.carve([(-8, y), (8, y)], 1)


def duskite_platebody(c):
    cuirass(c, M["duskite"], None, spiked(M["duskite"], M["duskite"]), VIOLET)
    SIGN["duskite"](c, 0, 17, 3.8)


def starsteel_platebody(c):
    cuirass(c, M["starsteel"], WHITE, pauldron(WHITE), GOLD)
    SIGN["starsteel"](c, 0, 17, 3.6)


def starforged_platebody(c):
    cuirass(c, M["starforged"], None, pauldron(M["starforged"], GOLD, 5.4), GOLD)
    sun(c, 0, 17, 4.4)


def aurorite_platebody(c):
    """Shoulders and skirt cut like leaves."""
    def shoulder(c, s):
        c.plate([(s * 5, 27), (s * 10, 27.4), (s * 15, 20), (s * 12, 14.6), (s * 7.6, 19)], M["aurorite"], bevel=1.6)
        c.limb([(s * 7, 25, 1), (s * 12.4, 18, .7)], GOLD, edge=0)
    cuirass(c, M["aurorite"], None, shoulder, GOLD)
    for s in (-1, 1):
        c.plate([(s * .6, 9), (s * 6, 9), (s * 8.4, 5), (s * 5, 2)], M["aurorite"], bevel=1.2)
    leaf(c, 0, 17, 4.6)


def astralite_platebody(c):
    cuirass(c, M["astralite"], NIGHT, pauldron(M["astralite"], CREAM, 5.4), CREAM)
    star(c, 0, 17, 6.4, CREAM)


def frostplate(c):
    ice = ramp("#1c4468", "#4c8cbc", "#8ccaec", "#ccf0ff", "#ffffff")

    def shoulder(c, s):
        c.plate([(s * 6, 27), (s * 13, 30), (s * 13.6, 22), (s * 11, 13.6), (s * 8, 19)], WHITE, bevel=1.3)
    cuirass(c, ice, None, shoulder, WHITE)
    for x in (-6, 0, 6):
        c.plate([(x - 3, 9), (x + 3, 9), (x, 2)], ice, bevel=1)
    diamond(c, 0, 17, 3.4, WHITE)


def bearhide_coat(c):
    fur = ramp("#2c1810", "#5c3622", "#8a5636", "#b67e54", "#e0b088")
    cuirass(c, fur, None, pauldron(fur), GOLD)
    for x, y in ((-9, 25), (9, 25), (-5, 24.6), (5, 24.6), (0, 23)):
        c.ball(x, y, 3.2, 3, HIDE, lift=1)
    for s in (-1, 1):
        c.plate([(s * 1, 21), (s * 4, 21), (s * 2.4, 14.6)], BONE, bevel=.8)


def training_platebody(c):
    """Quilted cloth."""
    cuirass(c, SACK, None, pauldron(SACK), HIDE)
    for x in (-4.4, 0, 4.4):
        c.carve([(x, 23), (x, 11)], 1)


# ---------------- Legs ----------------

def greaves(c, col, knee=None, belt=HIDE, shin=None, buckle=GOLD, sign=None):
    """shin: the colour under the knee; sign(c, s): what else each leg wears."""
    for s in (-1, 1):
        c.plate([(s * .6, 26), (s * 8.4, 27.4), (s * 10, 15), (s * 2, 14), (s * .6, 20)], col, bevel=2)
        c.plate([(s * 2, 14), (s * 9.6, 14), (s * 9.4, 2), (s * 2, 2)], shin or col, bevel=1.8)
        c.ball(s * 5.8, 14.4, 4.2, 3.2, knee or col, lift=0 if knee else 1)
        if sign:
            sign(c, s)
    c.limb([(-8, 26.8, 1.9), (8, 26.8, 1.9)], belt)
    if buckle:
        c.plate(box(-2, 25, 2, 29), buckle, bevel=.8)


def cuffs(col, y=4):
    return lambda c, s: c.limb([(s * 3, y, 1.4), (s * 8.6, y, 1.4)], col)


def copper_platelegs(c):
    greaves(c, HIDE, M["copper"], shin=M["copper"])


def bronze_platelegs(c):
    greaves(c, M["bronze"], None, RED, sign=lambda c, s: c.plate([(s * .4, 25), (s * 8.4, 25), (s * 9, 19), (s * .8, 19)], RED, bevel=1.2))


def iron_platelegs(c):
    greaves(c, MAIL, M["iron"], shin=M["iron"], buckle=M["iron"])


def steel_platelegs(c):
    greaves(c, M["steel"], GOLD, SEA, sign=cuffs(GOLD))


def titanium_platelegs(c):
    def hoops(c, s):
        for y in (21.6, 9.6, 6):
            c.carve([(s * 1, y), (s * 9.4, y)], 1)
    greaves(c, M["titanium"], TEAL, TEAL, sign=hoops)


def duskite_platelegs(c):
    def spikes(c, s):
        c.plate([(s * 7, 17), (s * 13.4, 20), (s * 9.6, 12.4)], M["duskite"], bevel=1)
        diamond(c, s * 5.8, 14.6, 2.2, PINK)
    greaves(c, M["duskite"], M["duskite"], VIOLET, sign=spikes, buckle=PINK)


def starsteel_platelegs(c):
    def wing(c, s):
        c.plate([(s * 4, 11), (s * 9, 11.4), (s * 13.6, 20), (s * 8, 17.6), (s * 4, 17)], WHITE, bevel=1.2)
    greaves(c, M["starsteel"], WHITE, GOLD, sign=wing)


def starforged_platelegs(c):
    greaves(c, M["starforged"], GOLD, GOLD, sign=lambda c, s: c.limb([(s * 5.8, 10, 1.2), (s * 5.8, 3, 1.2)], GOLD))


def aurorite_platelegs(c):
    greaves(c, M["aurorite"], M["aurorite"], GOLD, sign=lambda c, s: leaf(c, s * 5.8, 13, 4.2))


def astralite_platelegs(c):
    def sign(c, s):
        star(c, s * 5.8, 14.4, 5.6, CREAM)
        cuffs(CREAM)(c, s)
    greaves(c, M["astralite"], NIGHT, CREAM, sign=sign, buckle=NIGHT)


def bearhide_leggings(c):
    fur = ramp("#2c1810", "#5c3622", "#8a5636", "#b67e54", "#e0b088")

    def claws(c, s):
        for x in (3, 5.8, 8.6):
            c.plate([(s * x - 1.2, 5), (s * x + 1.2, 5), (s * x, 1.6)], BONE, bevel=.6)
    greaves(c, fur, HIDE, HIDE, sign=claws)


def training_platelegs(c):
    def quilt(c, s):
        c.carve([(s * 5.4, 25), (s * 5.4, 18)], 1)
        c.carve([(s * 5.6, 11), (s * 5.6, 3)], 1)
    greaves(c, SACK, HIDE, HIDE, sign=quilt, buckle=M["iron"])


SLOTS = ("shield", "helmet", "platebody", "platelegs")
SMITHED = {"%s_%s" % (m, p): globals()["%s_%s" % (m, p)] for p in SLOTS for m in ORDER}
RARE = dict(wyvern_shield=wyvern_shield, starward_aegis=starward_aegis, lamplighter_lantern=lantern(MAIL, ramp("#2c5c10", "#64a824", "#a8ec4c", "#e0ff9c", "#ffffff")),
            shuttered_lantern=lantern(SLATE, GOLD, True), bone_helmet=bone_helmet, golem_helm=golem_helm, frostplate=frostplate, bearhide_coat=bearhide_coat,
            bearhide_leggings=bearhide_leggings, training_helmet=training_helmet, training_platebody=training_platebody, training_platelegs=training_platelegs)
ICONS = {k: plain(f) for k, f in dict(SMITHED, **RARE).items()}
