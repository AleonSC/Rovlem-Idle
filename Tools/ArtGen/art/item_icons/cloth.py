"""Leather, the odd robe (the rest: robes.py), capes, boots, gloves and Thieving's stealth gear. Every tier keeps the shape and the mark it has on you (art/worn/leather.py,
robes.py, hunting.py, extras.py). Heads look right, as worn."""
from ..beasts.clay import ramp
from ..plain import CREAM, EMBER, GOLD, HIDE, INK, LEAF, PLUM, RED, SACK, SLATE, WHITE, WOOD, box, flat, oval, plain
from .kit import BONE, CYAN, NIGHT, PINK, TEAL, star, METALS as M
from .plate import cuirass

LEATHER = {"leather": ramp("#40240f", "#7c5028", "#b07c44", "#d8a86c", "#f6d8a4"), "hardleather": ramp("#28140e", "#4e2c1c", "#7a4a30", "#a47050", "#d0a080"),
           "frostfur": ramp("#54708c", "#94b0c8", "#cce0ec", "#f0f8fc", "#ffffff"), "rifthide": ramp("#160e2c", "#30205a", "#4c3688", "#7458b4", "#a898e0")}
ASTRAL = ramp("#0c1238", "#1e2a64", "#364690", "#5c70bc", "#a0b0e8")
LILAC = ramp("#4c3c68", "#8070a4", "#b4a4d4", "#dcd0f0", "#ffffff")
SKY = ramp("#2c5484", "#5088c0", "#88bce8", "#c0e0fc", "#ffffff")
FUR = ramp("#5c5868", "#a8a4b4", "#dcd8e0", "#f8f6f8", "#ffffff")
BROWNFUR = ramp("#241c14", "#4a3a28", "#705a40", "#98805e", "#c4ac88")
BEAR = ramp("#2c1810", "#5c3622", "#8a5636", "#b67e54", "#e0b088")
WOLF = ramp("#24262e", "#4c505e", "#787e90", "#a8aebe", "#dce0e8")
DEER = ramp("#3c1c0e", "#743c20", "#a86038", "#d08c5c", "#f4c498")
MAUVE = ramp("#2c2440", "#54467a", "#8070a8", "#a89ccc", "#d8d0f0")
DUSK = ramp("#16141e", "#322e42", "#524c68", "#7a7494", "#aca6c4")
TROLL = ramp("#26301c", "#4a5c36", "#74885a", "#a0b284", "#d0deb8")  # the hides no set takes: the troll's, the wyvern's, the drake's
WYVERN = ramp("#0e3028", "#205c4a", "#388c70", "#68b898", "#b0e4cc")
DRAKE = ramp("#3c0e0c", "#74221a", "#ac3c2c", "#d86c50", "#ffb08c")
SLABS = ramp("#2a303c", "#566070", "#8791a0", "#b6c0cc", "#e8eef4")
LICHEN = ramp("#28380f", "#4c6a20", "#80a23c", "#b0cc68", "#e0f0a4")
MAMMOTH = ramp("#341a0c", "#683a1c", "#9c6034", "#c88e5c", "#f0c498")
CROC = ramp("#16281a", "#2e5230", "#508040", "#80ac5c", "#c0dc94")
SNAKE = ramp("#2c260e", "#625622", "#9c8c38", "#c8b85c", "#f0e4a0")
PIG = ramp("#5c2a2c", "#a45c56", "#dc9084", "#f4b8ac", "#ffe0d6")
SHADOW = ramp("#16122a", "#302a4e", "#4e4676", "#7a72a6", "#b4acd8")
MIST = ramp("#1c5450", "#48a498", "#90e0d0", "#c8fcf0", "#ffffff")


# ---------------- Hoods and caps (looking right) ----------------

def hood(c, col, dark=True):
    if dark:
        flat(c, [(2, 17), (9.6, 17), (8.6, 8), (5, 4), (0, 4)], INK)
    c.plate([(-9.4, 2), (-11.6, 13), (-9, 22), (-2, 27), (5.4, 25.6), (10.6, 19), (10, 15.4), (4.4, 15), (1.4, 10), (2.6, 2)], col, bevel=2.4)


def teeth(c, pts, col=BONE, up=False):
    for x, y in pts:
        c.plate([(x - 1.4, y), (x + 1.4, y), (x, y + (3.4 if up else -3.4))], col, bevel=.6)


def eye(c, x, y, col=INK):
    flat(c, box(x - 1, y - 1, x + 1, y + 1), col, 3)


def slit(c, x, y, col=GOLD, r=1.7):
    """An eye that shines."""
    oval(c, x, y, r + .7, r + .5, INK)
    oval(c, x, y, r, r, col, 3)


def diamonds(c, pts, r=2.6, col=INK):
    for x, y in pts:
        c.plate([(x - r * .8, y), (x, y + r), (x + r * .8, y), (x, y - r)], col, bevel=.3, edge=0, lift=1)


def stitches(c, pts, col=RED, r=1.5):
    """Crossed stitches."""
    for x, y in pts:
        for s in (-1, 1):
            c.limb([(x - r * s, y - r, .8), (x + r * s, y + r, .8)], col, edge=0, lift=-1)


def points(c, xs, y, h, col, w=2.6, up=False):
    """A ragged hem (or tongues of flame, up)."""
    for x in xs:
        c.plate([(x - w, y), (x + w, y), (x + (.4 if up else 0), y + (h if up else -h))], col, bevel=.9)


def slabs(c, at):
    """Slabs of a stony hide: (x, y, width, height), each its own stone."""
    for x, y, w, h in at:
        c.plate([(x - w / 2, y - h / 2), (x - w / 2 + .6, y + h / 2), (x + w / 2, y + h / 2 - .4), (x + w / 2 - .4, y - h / 2)], SLABS, bevel=1, lift=1)


def moss(c, at):
    for x, y in at:
        c.ball(x, y, 2.2, 1.5, LICHEN)
        c.ball(x + 1.6, y - 1, 1.4, 1.2, LICHEN)


def locks(c, at):
    """Locks of long fur, hanging."""
    for x, y in at:
        c.plate([(x - 2.4, y + 1.6), (x + 2.2, y + 2), (x + 1.4, y - 1), (x - .4, y - 4)], MAMMOTH, bevel=1.1, lift=1)


def leather_coif(c):
    c.plate([(-10, 14), (-9, 21), (-4, 26), (3, 26), (8.6, 21), (10, 14)], LEATHER["leather"], bevel=2.6)
    c.plate([(-9, 13), (0, 13), (-.6, 5), (-4, 3), (-8, 5)], LEATHER["leather"], bevel=1.8, lift=-1)
    c.limb([(-10.4, 14, 1.7), (12, 14, 1.7)], CREAM)


def hardleather_coif(c):
    hood(c, LEATHER["hardleather"])
    c.limb([(-11, 14.6, 1.6), (0, 16.6, 1.6), (10, 17, 1.6)], M["iron"])
    c.curve([(-4, 25.6, 1.6), (-2, 20, 1.6), (-2, 16, 1.6)], M["iron"])
    c.limb([(9, 16, 1.3), (9.4, 9, 1.2)], M["iron"])


def crocskin_coif(c):
    """A crocodile's head: the long jaw over your brow, ridges down the back."""
    for x, y in ((-11, 9), (-11, 14.6), (-9, 20), (-5, 24.4)):
        c.plate([(x - 3.4, y + 2.6), (x + 2, y + 3), (x + 2, y - 3)], CROC, bevel=1, lift=-1)
    hood(c, CROC)
    c.plate([(-1, 26), (5, 25.6), (8, 22), (14, 21), (14, 17), (2, 15.6)], CROC, bevel=1.8)
    teeth(c, ((6, 16.4), (9.4, 16.8), (12.6, 17.2)), WHITE)
    slit(c, 3.4, 24, GOLD, 1.9)
    flat(c, box(11.4, 19.4, 13, 21), INK)


def stonehide_coif(c):
    """A lizard's head in slabs of stone, moss in the cracks."""
    hood(c, SLABS)
    c.plate([(2, 25), (8, 24.4), (14, 20.4), (14, 16.4), (4, 15.4)], SLABS, bevel=1.8)
    slabs(c, ((-7.6, 20.4, 5, 4.6), (-1.6, 23.6, 5.4, 4), (-8, 14.4, 5.4, 4.6), (-3, 17.6, 4.6, 4.4), (-7.4, 8.4, 5, 4.6), (-2.4, 11.6, 4, 4.6), (-3.6, 5.4, 5, 3.4)))
    moss(c, ((-5, 20.4), (-9.4, 11.4)))
    slit(c, 8, 21, EMBER, 1.9)


def frostfur_coif(c):
    """Two ears and a thick ruff."""
    for x in (-5, 3):
        c.plate([(x - 3, 23), (x - 1.4, 30), (x + 3.4, 24)], LEATHER["frostfur"], bevel=1.2)
        c.plate([(x - 1.6, 24), (x - .8, 27.6), (x + 1.4, 24)], SKY, bevel=.6)
    hood(c, LEATHER["frostfur"])
    eye(c, 6, 19.4)
    for x, y in ((-8, 4), (-3, 3.4), (1.4, 4.4)):
        c.ball(x, y, 3, 2.8, FUR)


def mammoth_coif(c):
    """A mammoth's head: the trunk up, two tusks at your cheek, one shaggy ear."""
    c.curve([(5, 20, 3.4), (10.6, 18.6, 2.8), (13, 23, 2.3), (11.4, 28.4, 1.8)], MAMMOTH)
    hood(c, MAMMOTH)
    c.ball(-1.4, 24.6, 6.4, 4.6, MAMMOTH, lift=1)
    locks(c, ((-9.4, 12), (-9.6, 6.4), (-5.4, 4.6)))
    c.plate([(-8, 19), (-3.4, 20.6), (-.6, 16), (-2.4, 9), (-6, 7.6), (-8.6, 12)], BROWNFUR, bevel=1.8, lift=-1)
    eye(c, 4.6, 20.8)
    c.curve([(2.6, 13.6, 2.2), (8, 10, 2.1), (12.6, 11.6, 1.6), (13.6, 16, .7)], BONE)


def snakeskin_coif(c):
    """A snake's head, its fangs out."""
    hood(c, SNAKE)
    c.plate([(0, 26), (7, 25), (14, 20.6), (14, 17), (3, 15.6)], SNAKE, bevel=1.6)
    c.limb([(4, 16, 1.1), (13.4, 17, 1.1)], CREAM, edge=0)
    slit(c, 7.4, 21.4)
    teeth(c, ((8, 15.4), (12.4, 16)), WHITE)
    diamonds(c, ((-3, 22.4), (-7.4, 17), (-6, 10), (-3.4, 4.8)), 2.8)


def pigskin_coif(c):
    """A pig's head: ears up, snout out."""
    c.plate([(-8, 22), (-8.6, 30), (-2.6, 25.6)], PIG, bevel=1.2)
    hood(c, PIG)
    c.plate([(-1.4, 24), (1.6, 30.4), (6, 23.6)], PIG, bevel=1.2)
    c.plate([(4, 23.4), (10.6, 22), (10.6, 14.4), (4, 15)], PIG, bevel=1.6)
    c.ball(11.4, 18.2, 2.8, 4.4, PIG, lift=1)
    for y in (16.8, 19.8):
        flat(c, box(11, y - .8, 12.6, y + .8), INK)
    eye(c, 5, 21)


def shadowhide_coif(c):
    """A deep cowl coming apart at the hem, nobody in it."""
    points(c, (-8.4, -4, .4), 6, 4.4, SHADOW)
    flat(c, [(0, 21), (11, 22), (10.4, 9), (6, 4), (-2, 5)], INK)
    c.plate([(-10, 5), (-11.6, 14), (-10, 23), (-4, 28.6), (5, 29), (13, 23.6), (12.4, 20), (5, 21.6), (.4, 17), (-.6, 9), (2.6, 4)], SHADOW, bevel=2.6)
    c.curve([(12.4, 21, .9), (5, 22.4, .9), (.4, 17.4, .9), (-.4, 9.6, .9), (2.4, 4.6, .9)], MIST, edge=0)


def rifthide_coif(c):
    hood(c, LEATHER["rifthide"])
    for x in (5, 8.4):
        flat(c, box(x - 1, 11, x + 1, 13), CYAN, 3)
    c.curve([(-1, 24, .9), (-4, 19, .9), (-2, 14, .9), (-6, 9, .9), (-4, 4, .9)], CYAN, edge=0)


def burlap_hood(c):
    hood(c, SACK)
    c.limb([(-10.4, 6, 1.4), (2, 6, 1.4)], HIDE)
    c.plate(box(-7, 13, -1, 19), HIDE, bevel=1)


def beast_head(c, col, muzzle, nose=INK):
    hood(c, col)
    c.plate([(3, 23), (9, 21.6), (14, 19), (14, 14.4), (4, 15)], muzzle, bevel=1.6)
    flat(c, box(12, 17.6, 14.6, 20), nose)
    eye(c, 5, 21)
    teeth(c, ((7, 15), (11.6, 15)))


def bearhide_helmet(c):
    beast_head(c, BEAR, HIDE)
    for x in (-6.4, 1.4):
        c.ball(x, 25.4, 3.4, 3.4, BEAR)
        c.ball(x, 25, 1.5, 1.5, HIDE, lift=1, edge=0)


def wolfpelt_coif(c):
    for x in (-5, 2):
        c.plate([(x - 3, 23), (x - 2, 30.4), (x + 3.4, 24)], WOLF, bevel=1.2)
    beast_head(c, WOLF, FUR)
    for x, y in ((-8, 4), (-3, 3.4), (1.4, 4.4)):
        c.ball(x, y, 3, 2.8, FUR)


def training_coif(c):
    """A headband, its ends loose, a feather in it."""
    c.plate([(-9, 20), (-13, 30), (-6, 27), (-4, 21)], CREAM, bevel=1.1)
    c.curve([(9, 14, 2.2), (0, 20, 2.2), (-10, 15, 2.2)], CROC, lift=-1)
    c.plate([(8, 12), (12.6, 12), (14, 2.6), (9.4, 3.6)], CROC, bevel=1)
    c.plate([(6, 12), (9.6, 12), (7, 4), (3.4, 6)], CROC, bevel=1, lift=-1)
    c.curve([(-10, 15, 2.8), (0, 10.4, 3), (10, 14, 2.8)], CROC)


# ---------------- Leather bodies and chaps ----------------

def sleeve(col, trim=None):
    def draw(c, s):
        c.plate([(s * 5, 27.4), (s * 10, 26.6), (s * 14.4, 17), (s * 9, 14)], col, bevel=1.8)
        if trim:
            c.limb([(s * 13.4, 17, 1.4), (s * 9.4, 14.8, 1.4)], trim)
    return draw


def jerkin(c, col, trim=None, belt=HIDE, buckle=GOLD, skirt=None, arm=None):
    cuirass(c, col, skirt, sleeve(arm or col, trim), belt, buckle, 9.6)


def belly(c, col, top=23):
    """Broad plates down the front, as under a drake."""
    c.plate([(-3.6, top), (3.6, top), (4, 11.4), (-4, 11.4)], col, bevel=1.2)
    for y in (14, 17, 20):
        c.carve([(-3.6, y), (3.6, y)], 1)


def leather_body(c):
    jerkin(c, LEATHER["leather"], CREAM)
    c.carve([(-1, 23), (-1, 11)], 2)
    for y in (13.4, 17, 20.6):
        c.limb([(-2.6, y, .9), (2.6, y, .9)], CREAM, edge=0)


def hardleather_body(c):
    jerkin(c, LEATHER["hardleather"], M["iron"], M["iron"], None)
    for s in (-1, 1):
        c.limb([(s * 6, 26.4, 1.4), (-s * 6.4, 12, 1.4)], M["iron"])
    c.ball(0, 19.4, 2.8, 2.8, M["iron"])


def crocskin_body(c):
    jerkin(c, CROC, None, HIDE, GOLD)
    belly(c, CREAM)
    for s in (-1, 1):
        for x, y in ((7, 22), (11.4, 21.4), (6.6, 17), (6, 6.4)):
            c.plate([(s * x - 1.8, y - 1.6), (s * x, y + 1.8), (s * x + 1.8, y - 1.6)], CROC, bevel=.8, lift=-1)


def stonehide_body(c):
    jerkin(c, SLABS, None, HIDE, GOLD)
    slabs(c, ((-4.6, 22.8, 5.6, 4.2), (2, 23, 5.6, 4.2), (-6.4, 17.6, 4.6, 4.2), (-.6, 18, 5.4, 4.2), (5.6, 17.6, 4.4, 4.2), (-5, 5.6, 5, 4.4), (1, 5, 5.4, 4.4), (6.6, 6, 4, 4.2)))
    for s in (-1, 1):
        c.plate([(s * 7.4, 23), (s * 9, 28.4), (s * 14, 24.6), (s * 13, 20.6)], SLABS, bevel=1.4, lift=1)
    moss(c, ((-8.6, 24.6), (3, 15.8), (-2, 7.6)))


def frostfur_body(c):
    jerkin(c, LEATHER["frostfur"], None, SKY, GOLD, SKY)
    for x, y in ((-9, 25), (9, 25), (-5, 23.6), (5, 23.6), (0, 22), (-12, 17.4), (12, 17.4)):
        c.ball(x, y, 3.2, 3, FUR)


def mammoth_body(c):
    """Shaggy all over, closed with two toggles of tusk."""
    points(c, (-8, -2.8, 2.8, 8), 5, 3.4, MAMMOTH, 2.8)
    jerkin(c, MAMMOTH, None, BROWNFUR, None)
    for s in (-1, 1):
        locks(c, ((s * 11.6, 21), (s * 7, 22.6), (s * 5.6, 17), (s * 4, 6), (s * 8.6, 6.4)))
    c.carve([(0, 24), (0, 14)], 2)
    for y in (21.4, 16.6):
        c.limb([(-3.4, y, 1.4), (3.4, y, 1.4)], BONE)


def snakeskin_body(c):
    jerkin(c, SNAKE, None, HIDE, GOLD)
    c.plate([(-3.2, 25), (3.2, 25), (3, 14.6), (-3, 14.6)], CREAM, bevel=1)
    for y in (17.4, 20.6):
        c.carve([(-3, y), (3, y)], 1)
    for s in (-1, 1):
        diamonds(c, ((s * 6.4, 20), (s * 11, 20.4), (s * 5.6, 6)), 2.8)


def pigskin_body(c):
    jerkin(c, PIG, None, HIDE, GOLD)
    c.carve([(0, 24), (0, 14)], 2)
    stitches(c, ((0, 21.4), (0, 16.8)), HIDE, 1.8)
    for s in (-1, 1):
        c.limb([(s * 13.4, 17, 1.6), (s * 9.4, 14.8, 1.6)], HIDE)


def shadowhide_body(c):
    points(c, (-8, -2.8, 2.8, 8), 5, 3.4, SHADOW, 2.8)
    jerkin(c, SHADOW, None, NIGHT, None)
    c.plate([(-2, 26), (2, 26), (0, 15)], INK, bevel=.5)
    for s in (-1, 1):
        c.limb([(s * 3, 26, .9), (0, 14.6, .9)], MIST, edge=0)
    c.limb([(-4, 9.4, .9), (-5.4, 4, .9)], MIST, edge=0)
    c.limb([(4, 9.4, .9), (5.4, 4, .9)], MIST, edge=0)


def cracks(c, *lines):
    for pts in lines:
        c.limb([p + (.9,) for p in pts], CYAN, edge=0)


def rifthide_body(c):
    jerkin(c, LEATHER["rifthide"], CYAN, CYAN, None)
    cracks(c, [(-6, 23), (-2, 19), (-4, 15), (0, 12)], [(6, 22), (2, 17), (5, 13)])
    cracks(c, [(-4, 8), (-5, 3)], [(3, 8), (5, 3)])


def wolfpelt_body(c):
    jerkin(c, BROWNFUR, None, HIDE, GOLD)
    for x, y in ((-10, 24.4), (10, 24.4), (-6, 26), (6, 26), (-3, 23), (3, 23), (0, 21)):
        c.ball(x, y, 3.4, 3.2, WOLF)
    teeth(c, ((-2, 18.6), (2, 18.6)))


def shadowweave_vest(c):
    cuirass(c, DUSK, None, lambda c, s: None, HIDE, None)
    c.plate([(-6, 28), (0, 18), (6, 28), (3.4, 28.6), (0, 23), (-3.4, 28.6)], LILAC, bevel=.8)
    for y in (12.6, 15.6):
        c.ball(0, y, 1.3, 1.3, LILAC)


def training_body(c):
    """A target on the chest."""
    cuirass(c, CROC, None, lambda c, s: None, HIDE, None)
    c.ball(0, 17, 6, 6, RED)
    c.ball(0, 17, 4, 4, CREAM)
    c.ball(0, 17, 2, 2, RED)


def chaps(c, col, belt=HIDE, buckle=GOLD, sign=None, shin=None):
    for s in (-1, 1):
        c.plate([(s * .6, 26), (s * 8.4, 27.4), (s * 10.6, 14), (s * 11, 2), (s * 2, 2), (s * 1.6, 15), (s * .6, 20)], col, bevel=2.2)
        if shin:
            c.plate([(s * 1.8, 9), (s * 10.8, 9), (s * 11, 2), (s * 2, 2)], shin, bevel=1.4)
        if sign:
            sign(c, s)
    c.limb([(-8, 26.8, 1.9), (8, 26.8, 1.9)], belt)
    if buckle:
        c.plate(box(-2, 25, 2, 29), buckle, bevel=.8)


def leather_chaps(c):
    def lace(c, s):
        c.limb([(s * 8, 23, 1), (s * 9, 4, 1)], CREAM, edge=0)
    chaps(c, LEATHER["leather"], sign=lace)


def hardleather_chaps(c):
    def straps(c, s):
        for y in (18.4, 9):
            c.limb([(s * 2, y, 1.4), (s * 9.8, y, 1.4)], M["iron"])
    chaps(c, LEATHER["hardleather"], M["iron"], GOLD, straps)


def crocskin_chaps(c):
    def sign(c, s):
        for y in (20.4, 15, 9.6):
            for x in (4, 8):
                c.plate([(s * x - 1.8, y - 1.6), (s * x, y + 1.8), (s * x + 1.8, y - 1.6)], CROC, bevel=.8, lift=-1)
        c.limb([(s * 3, 4, 1.8), (s * 10, 4, 1.8)], CREAM)
    chaps(c, CROC, sign=sign)


def stonehide_chaps(c):
    def sign(c, s):
        slabs(c, ((s * 4.6, 21, 5.4, 4.4), (s * 4.6, 15, 4.6, 4.4), (s * 8.4, 17.4, 3, 4.4), (s * 5, 9, 4.6, 4.4), (s * 9, 11, 2.8, 4.4), (s * 6.6, 4.4, 6.4, 3.2)))
        moss(c, ((s * 7.4, 13.4),))
    chaps(c, SLABS, sign=sign)


def frostfur_chaps(c):
    def sign(c, s):
        for x in (3.4, 6.8, 10):
            c.ball(s * x, 15, 2.6, 2.8, FUR)
    chaps(c, SKY, HIDE, GOLD, sign, None)


def mammoth_chaps(c):
    def sign(c, s):
        locks(c, ((s * 4.4, 21), (s * 7.6, 16.4), (s * 4.6, 12), (s * 8.4, 8.6)))
        for x in (4, 7, 10):
            c.plate([(s * x - 1.4, 5), (s * x + 1.4, 5), (s * x, 1.8)], BONE, bevel=.6)
    chaps(c, MAMMOTH, BROWNFUR, BONE, sign)


def snakeskin_chaps(c):
    def sign(c, s):
        diamonds(c, ((s * 5.4, 20), (s * 6.4, 14), (s * 6.4, 8)), 2.8)
        c.limb([(s * 3, 3.4, 1.4), (s * 10, 3.4, 1.4)], CREAM)
    chaps(c, SNAKE, sign=sign)


def pigskin_chaps(c):
    def sign(c, s):
        stitches(c, ((s * 6, 15.6),), HIDE, 2.4)
    chaps(c, PIG, sign=sign, shin=HIDE)


def shadowhide_chaps(c):
    for s in (-1, 1):
        points(c, (s * 4, s * 8.6), 5, 3.4, SHADOW, 2.5)

    def sign(c, s):
        c.limb([(s * 4, 21, .9), (s * 7.6, 16.4, .9)], MIST, edge=0)
        c.limb([(s * 4.4, 13.6, .9), (s * 8.4, 9, .9)], MIST, edge=0)
    for s in (-1, 1):
        c.plate([(s * .6, 26), (s * 8.4, 27.4), (s * 10.6, 14), (s * 11, 5), (s * 2, 5), (s * 1.6, 15), (s * .6, 20)], SHADOW, bevel=2.2)
        sign(c, s)
    c.limb([(-8, 26.8, 1.9), (8, 26.8, 1.9)], NIGHT)
    c.plate(box(-2, 25, 2, 29), MIST, bevel=.8)


def rifthide_chaps(c):
    chaps(c, LEATHER["rifthide"], CYAN, None, lambda c, s: cracks(c, [(s * 8, 22), (s * 4, 17), (s * 8, 12), (s * 5, 7), (s * 7, 3)]))


def wolfpelt_chaps(c):
    def sign(c, s):
        for x in (3.4, 6.8, 10):
            c.ball(s * x, 13, 2.6, 3, WOLF)
    chaps(c, BROWNFUR, HIDE, GOLD, sign)


def padded_breeches(c):
    def sign(c, s):
        for y in (21, 15.6, 10.2):
            c.carve([(s * 1.6, y), (s * 10, y)], 1)
        c.limb([(s * 3, 4, 1.7), (s * 10, 4, 1.7)], LILAC)
    chaps(c, DUSK, LILAC, None, sign)


def training_chaps(c):
    chaps(c, CROC, HIDE, None, lambda c, s: c.plate([(s * 3, 17), (s * 9, 17), (s * 9, 10), (s * 3, 10)], SACK, bevel=1.1))


# ---------------- Wizards' hats ----------------

def brim(c, col, y=9, w=14, h=3.2):
    c.ball(0, y, w, h, col)


def cone(c, col, tip=(-2, 30), bend=None, w=9, y=10):
    x, t = tip
    c.plate([(-w, y), (-w * .55, (y + t) / 2)] + (bend or [(x - 1, t), (x + 1.4, t - .6)]) + [(w * .55, (y + t) / 2), (w, y)], col, bevel=2.4)


def astral_hat(c):
    """A crescent moon on a tall point."""
    cone(c, ASTRAL, (0, 29), w=8.6, y=8)
    brim(c, ASTRAL, 7)
    c.curve([(-8.4, 9.6, 1.5), (0, 7.6, 1.6), (8.4, 9.6, 1.5)], PINK)
    c.curve([(2.4, 22, .6), (-1.8, 19.6, 1.5), (-1.8, 16, 1.5), (2.4, 13.6, .6)], CREAM)


def staghorn_hat(c):
    for s in (-1, 1):
        c.curve([(s * 4, 17, 1.8), (s * 9, 21, 1.6), (s * 9, 29, .8)], BONE)
        c.limb([(s * 9, 23, 1.4), (s * 13.6, 27, .7)], BONE)
    cone(c, DEER, (0, 25), w=8, y=9)
    brim(c, DEER, 8)
    c.curve([(-8, 10.4, 1.7), (0, 8.6, 1.8), (8, 10.4, 1.7)], LEAF)


def training_hat(c):
    c.curve([(3, 18, 7), (-3, 21, 6), (-9, 18, 3.4), (-12, 11, 1.4)], MAUVE)
    c.limb([(-5, 11, 2.3), (11.4, 11, 2.3)], MAUVE, lift=-1)
    c.plate(box(2, 16, 8, 22), SACK, bevel=1)


# ---------------- Robes ----------------

def robe(c, col, cuff=None, sash=None, hem=None, front=None):
    for s in (-1, 1):
        c.plate([(s * 5, 27.6), (s * 9, 26.8), (s * 15, 15), (s * 9, 11.6)], col, bevel=1.8)
        if cuff:
            c.limb([(s * 14, 15.4, 1.5), (s * 9.6, 12.6, 1.5)], cuff)
    c.plate([(-8, 27), (-4.6, 28.8), (0, 23.6), (4.6, 28.8), (8, 27), (7.6, 14), (11, 2), (-11, 2), (-7.6, 14)], col, bevel=2.2)
    if front:
        c.limb([(0, 23, 1.5), (0, 3, 1.7)], front)
    if hem:
        c.limb([(-9.6, 3.6, 1.6), (9.6, 3.6, 1.6)], hem)
    if sash:
        c.limb([(-6.8, 13.4, 1.6), (6.8, 13.4, 1.6)], sash)


def collar(c, col):
    for s in (-1, 1):
        c.plate([(s * 3, 29), (s * 8.4, 27.4), (s * 7, 22), (0, 18), (0, 22.6)], col, bevel=1.1)


def astral_robe_top(c):
    robe(c, ASTRAL, PINK, PINK, PINK)
    star(c, 0, 19.6, 4.8, CREAM)
    for x in (-5, 5):
        star(c, x, 8.6, 2.8, CREAM)


def staghorn_robe_top(c):
    robe(c, DEER, LEAF, GOLD, LEAF)
    collar(c, LEAF)
    for x, y in ((-4, 9.6), (3.4, 10), (0, 7)):
        flat(c, box(x - 1, y - 1, x + 1, y + 1), CREAM)


def training_robe_top(c):
    robe(c, MAUVE, None, HIDE)
    c.plate(box(-5, 16, 0, 22), SACK, bevel=1)
    c.plate(box(2, 5, 7, 10), SACK, bevel=1)


def skirt(c, col, belt=HIDE, hem=None, buckle=GOLD):
    c.plate([(-7, 26), (7, 26), (9.6, 14), (13, 2), (-13, 2), (-9.6, 14)], col, bevel=2.4)
    for s in (-1, 1):
        c.carve([(s * 2.6, 22), (s * 5, 3)], 1)
    if hem:
        c.limb([(-11.4, 4, 1.8), (11.4, 4, 1.8)], hem)
    c.limb([(-7, 26, 2.1), (7, 26, 2.1)], belt)
    if buckle:
        c.plate(box(-2, 24, 2, 28.4), buckle, bevel=.8)


def astral_robe_bottom(c):
    skirt(c, ASTRAL, CREAM, PINK, None)
    star(c, 0, 15, 5.4, CREAM)
    for x in (-6.4, 6.4):
        star(c, x, 9.6, 2.8, CREAM)


def staghorn_robe_bottom(c):
    skirt(c, DEER, GOLD, LEAF, None)
    for x, y in ((-5, 18), (4, 19), (0, 14), (-7, 10), (6.6, 11), (0, 8.6)):
        flat(c, box(x - 1, y - 1, x + 1, y + 1), CREAM)


def training_robe_bottom(c):
    skirt(c, MAUVE, HIDE, None, None)
    c.plate(box(-8, 6, -2, 12), SACK, bevel=1)
    c.plate(box(3, 13, 8, 18), SACK, bevel=1)


# ---------------- Capes, boots, gloves, the mask ----------------

def cape(c, col, hem=None, ruff=None, clasp=GOLD):
    c.plate([(-6, 27), (6, 27), (10, 16), (13.4, 3), (4, 2), (-4, 2), (-13.4, 3), (-10, 16)], col, bevel=2.6)
    for s in (-1, 1):
        c.carve([(s * 2.6, 23), (s * 4.6, 4)], 1)
    if hem:
        for x in (-11, -6.6, -2.2, 2.2, 6.6, 11):
            c.ball(x, 4.8, 3, 3, hem)
    if ruff:
        for x, y in ((-7, 25), (7, 25), (-3.4, 23.4), (3.4, 23.4), (0, 27.4)):
            c.ball(x, y, 3.6, 3.2, ruff)
    if clasp:
        c.ball(0, 23, 2.7, 2.7, clasp)


def foxtail_cape(c):
    cape(c, EMBER, FUR, FUR)


def golden_mantle(c):
    cape(c, GOLD, CREAM, GOLD, RED)


def whitestag_cloak(c):
    cape(c, WHITE, None, FUR, None)
    c.limb([(-11.6, 3.8, 1.7), (11.6, 3.8, 1.7)], GOLD)
    for s in (-1, 1):
        c.curve([(0, 22, 1.6), (s * 6, 24, 1.6), (s * 9, 29.4, .8)], GOLD)
        c.limb([(s * 5.4, 24, 1.3), (s * 11.6, 25, .7)], GOLD)


def midnight_cloak(c):
    cape(c, NIGHT, None, None, None)
    c.plate([(-8, 21), (-8, 27), (-3, 30.4), (3, 30.4), (8, 27), (8, 21), (0, 17)], NIGHT, bevel=2)
    oval(c, 0, 24, 4.4, 4.2, INK)
    star(c, 0, 16.6, 3.6, WHITE)


def boot(c, col, cuff, toe=None, claws=None):
    c.plate([(-9, 26), (3, 26), (3.4, 12), (12, 9.4), (13.4, 3), (-8.4, 3)], col, bevel=2.6)
    c.limb([(-8, 3, 1.6), (12.4, 3, 1.6)], WOOD, lift=-1)
    if toe:
        c.ball(10.4, 7, 3.8, 3.8, toe)
    if claws:
        for x in (7, 10, 13):
            c.plate([(x - 1.4, 7), (x + 1.4, 6.4), (x + 1, 2.4)], claws, bevel=.6)
    if isinstance(cuff, tuple):
        for x in (-8.4, -4.6, -.8, 3):
            c.ball(x, 25.4, 3.4, 3.4, cuff[0])


def harefoot_boots(c):
    boot(c, LEATHER["leather"], (FUR,), FUR)


def mirecroc_boots(c):
    boot(c, CROC, (HIDE,), None, BONE)
    for x, y in ((-5, 18), (0, 18), (-2.6, 14), (-5, 10), (1, 9.6)):
        c.carve([(x - 2, y + 1), (x, y - .6), (x + 2, y + 1)], 1)


def frostpaw_boots(c):
    boot(c, SKY, (FUR,), None, SLATE)


def felt_slippers(c):
    c.plate([(-13, 12), (-11, 18), (-5, 16), (1, 15), (9, 14.6), (13.4, 10), (13, 5), (-12, 5)], DUSK, bevel=2.6)
    oval(c, -7, 15, 4.8, 2, INK)
    c.limb([(-12, 5, 1.5), (12.4, 5, 1.5)], DUSK, lift=-1)
    c.ball(5.4, 14.4, 2.6, 2.6, RED)


def claw_gloves(col, cuff, tip):
    """A mitt in the trade gloves' cut; what makes it special on its knuckles or fingers."""
    def draw(c):
        for i, h in ((-6.4, 22), (-2, 25), (2.4, 24.4), (6.4, 21)) if tip == "claw" else ():
            c.limb([(i - 2, 14, 2.4), (i - 2, h - 2, 2.3)], col)
            c.plate([(i - 4, h - 2), (i, h - 2), (i - 1.6, h + 5)], BONE, bevel=.9)
        if tip != "claw":
            c.plate([(-10, 12), (-10.4, 23), (-7, 28.6), (-1, 30), (4, 28), (6, 22), (6, 12)], col, bevel=2.6)
        c.limb([(5, 12, 3), (10, 19, 2.4)], col, edge=0)
        c.plate([(-10.8, 17), (6.8, 17), (6.4, 9), (-10.4, 9)], col, bevel=2.4, edge=0)
        c.plate([(-10, 10), (6, 10), (8, 2), (-12, 2)], cuff, bevel=1.4)
        if tip == "tusk":
            for x in (-6.4, 1.6):
                c.curve([(x, 15, 2), (x - .6, 21, 1.8), (x + 2, 26, .7)], BONE)
        if tip == "horn":
            c.curve([(3.4, 15, 2.4), (-3, 13.6, 2.4), (-6.4, 19, 2.3), (-2, 24, 2), (2.4, 21, 1.6), (0, 18.4, 1)], BONE)
        if tip == "fin":
            for x in (-6.4, -1.8, 2.8):
                c.limb([(x, 15.6, 1), (x + 1.4, 23.6, 1)], CYAN, edge=0)
    return draw


def masquerade_mask(c):
    c.limb([(10.4, 12, 1.4), (11.6, 3, 1.4)], GOLD)
    c.plate([(4, 20), (9, 29.6), (12.4, 28), (10, 18)], RED, bevel=1.2)
    for s in (-1, 1):
        c.plate([(0, 19), (s * 5, 21.6), (s * 13.4, 22), (s * 12, 13), (s * 7, 8), (s * 2, 9.6), (0, 13)], GOLD, bevel=1.4)
        c.plate([(0, 17.6), (s * 5, 19.6), (s * 11.6, 20), (s * 10.4, 13.6), (s * 6.6, 10), (s * 2.6, 11), (0, 14)], PLUM, bevel=1.4)
        oval(c, s * 6.2, 15.4, 3, 2, INK)


SETS = ["%s_%s" % (t, p) for p in ("coif", "body", "chaps") for t in "leather hardleather snakeskin pigskin crocskin frostfur stonehide shadowhide mammoth rifthide".split()] + ["astral_hat", "astral_robe_top", "astral_robe_bottom"]
REST = {k: globals()[k] for k in ("bearhide_helmet wolfpelt_coif wolfpelt_body wolfpelt_chaps staghorn_hat staghorn_robe_top staghorn_robe_bottom training_coif training_body training_chaps "
                                  "training_hat training_robe_top training_robe_bottom burlap_hood shadowweave_vest padded_breeches felt_slippers midnight_cloak masquerade_mask harefoot_boots "
                                  "mirecroc_boots frostpaw_boots foxtail_cape golden_mantle whitestag_cloak").split()}
REST.update(boartusk_gloves=claw_gloves(BEAR, HIDE, "tusk"), ramhorn_gloves=claw_gloves(SLATE, HIDE, "horn"), sabreclaw_gloves=claw_gloves(DRAKE, GOLD, "claw"),
            eelskin_gloves=claw_gloves(TEAL, NIGHT, "fin"))
ICONS = {k: plain(f) for k, f in dict({k: globals()[k] for k in SETS}, **REST).items()}
