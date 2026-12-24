"""Leather, robes, capes, boots, gloves and Thieving's stealth gear. Every tier keeps the shape and the mark it has on you (art/worn/leather.py,
robes.py, hunting.py, extras.py). Heads look right, as worn."""
from ..beasts.clay import ramp
from ..plain import CREAM, EMBER, GOLD, HIDE, INK, LEAF, PLUM, RED, SACK, SLATE, WHITE, WOOD, box, flat, oval, plain
from .kit import BONE, CYAN, MOSS, NIGHT, PINK, TEAL, star, METALS as M
from .plate import cuirass, leaf

LEATHER = {"leather": ramp("#40240f", "#7c5028", "#b07c44", "#d8a86c", "#f6d8a4"), "studded": ramp("#48180a", "#86381a", "#bc5a2c", "#e08450", "#ffbc8c"),
           "hardleather": ramp("#28140e", "#4e2c1c", "#7a4a30", "#a47050", "#d0a080"), "bogleather": ramp("#141f12", "#2e4224", "#4c683a", "#74905a", "#a8c088"),
           "trollhide": ramp("#26301c", "#4a5c36", "#74885a", "#a0b284", "#d0deb8"), "scaleleather": ramp("#142a38", "#2c5068", "#4c7c98", "#7cacc4", "#bce0ec"),
           "wyvernhide": ramp("#0e3028", "#205c4a", "#388c70", "#68b898", "#b0e4cc"), "frostfur": ramp("#54708c", "#94b0c8", "#cce0ec", "#f0f8fc", "#ffffff"),
           "drakehide": ramp("#3c0e0c", "#74221a", "#ac3c2c", "#d86c50", "#ffb08c"), "rifthide": ramp("#160e2c", "#30205a", "#4c3688", "#7458b4", "#a898e0")}
ROBES = {"apprentice": ramp("#1e2650", "#3a4888", "#6072bc", "#90a0dc", "#ccd6f8"), "initiate": ramp("#2a2010", "#54432a", "#7e6844", "#a89068", "#d8c49c"),
         "adept": ramp("#481012", "#842424", "#c04038", "#e4705c", "#ffb4a0"), "scholar": ramp("#0e2c24", "#205046", "#387c6c", "#64a894", "#ace0cc"),
         "mystic": ramp("#121a48", "#26367c", "#4058b0", "#7088d8", "#b8c8f8"), "sage": ramp("#222c0e", "#465820", "#70883a", "#9cb060", "#d0dc9c"),
         "arcane": ramp("#22103a", "#442464", "#6c4094", "#9868c0", "#d0a8ec"), "archmage": ramp("#340e1a", "#641e30", "#96344a", "#c05c70", "#eca4ac"),
         "void": ramp("#120c1e", "#2a1e40", "#443264", "#665090", "#9c88c4"), "astral": ramp("#0c1238", "#1e2a64", "#364690", "#5c70bc", "#a0b0e8")}
LILAC = ramp("#4c3c68", "#8070a4", "#b4a4d4", "#dcd0f0", "#ffffff")
SKY = ramp("#2c5484", "#5088c0", "#88bce8", "#c0e0fc", "#ffffff")
FUR = ramp("#5c5868", "#a8a4b4", "#dcd8e0", "#f8f6f8", "#ffffff")
BROWNFUR = ramp("#241c14", "#4a3a28", "#705a40", "#98805e", "#c4ac88")
BEAR = ramp("#2c1810", "#5c3622", "#8a5636", "#b67e54", "#e0b088")
WOLF = ramp("#24262e", "#4c505e", "#787e90", "#a8aebe", "#dce0e8")
DEER = ramp("#3c1c0e", "#743c20", "#a86038", "#d08c5c", "#f4c498")
MAUVE = ramp("#2c2440", "#54467a", "#8070a8", "#a89ccc", "#d8d0f0")
DUSK = ramp("#16141e", "#322e42", "#524c68", "#7a7494", "#aca6c4")
CROC = ramp("#16281a", "#2e5230", "#508040", "#80ac5c", "#c0dc94")
SCALE = LEATHER["scaleleather"]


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


def leather_coif(c):
    c.plate([(-10, 14), (-9, 21), (-4, 26), (3, 26), (8.6, 21), (10, 14)], LEATHER["leather"], bevel=2.6)
    c.plate([(-9, 13), (0, 13), (-.6, 5), (-4, 3), (-8, 5)], LEATHER["leather"], bevel=1.8, lift=-1)
    c.limb([(-10.4, 14, 1.7), (12, 14, 1.7)], CREAM)


def studded_coif(c):
    hood(c, LEATHER["studded"])
    c.limb([(-10.4, 15.6, 1.4), (10, 17, 1.4)], GOLD)
    for x, y in ((-6, 20), (0, 22), (5, 21.4), (-7, 10), (-2, 10), (-5, 5)):
        c.ball(x, y, 1.5, 1.5, GOLD)


def hardleather_coif(c):
    hood(c, LEATHER["hardleather"])
    c.limb([(-11, 14.6, 1.6), (0, 16.6, 1.6), (10, 17, 1.6)], M["iron"])
    c.curve([(-4, 25.6, 1.6), (-2, 20, 1.6), (-2, 16, 1.6)], M["iron"])
    c.limb([(9, 16, 1.3), (9.4, 9, 1.2)], M["iron"])


def bogleather_coif(c):
    """Leaves down its back and over the brow."""
    for x, y, q, w in ((-9, 7, -14, 9), (-10, 15, -14.4, 19), (-7, 22, -11, 28), (0, 26, 0, 31)):
        c.plate([(x - 1.6, y - 2), (q, w), (x + 3, y + 2)], MOSS, bevel=1)
    hood(c, LEATHER["bogleather"])
    c.plate([(2, 23), (8, 22), (13.4, 15), (7, 16)], MOSS, bevel=1.2)


def trollhide_coif(c):
    """A mane, and two tusks up from the jaw."""
    for x, y in ((-10, 6), (-11, 12), (-10, 18), (-6, 23), (0, 26), (5, 25)):
        c.ball(x, y, 3.6, 3.4, BROWNFUR)
    hood(c, LEATHER["trollhide"])
    eye(c, 5, 19)
    teeth(c, ((10, 14.4),))
    c.curve([(3, 4, 1.8), (7, 4.6, 1.6), (8.4, 9, .7)], BONE)


def scaleleather_coif(c):
    """A fish's fins."""
    c.plate([(-6, 22), (-13, 28), (-3, 30), (3, 25)], SKY, bevel=1.4)
    c.plate([(-8, 14), (-14.4, 15), (-13.4, 6), (-7, 7)], SKY, bevel=1.4)
    hood(c, SCALE)
    eye(c, 5, 19.4, GOLD)
    for x, y in ((-7, 11), (-2, 11), (-4.6, 6.6), (-5, 16), (0, 16)):
        c.carve([(x - 2, y + 1), (x, y - .6), (x + 2, y + 1)], 1)


def wyvernhide_coif(c):
    c.curve([(-3, 23, 2.6), (-9, 26, 2.2), (-12, 30, .7)], GOLD)
    c.plate([(-8, 11), (-14, 9), (-8, 5)], GOLD, bevel=1)
    hood(c, LEATHER["wyvernhide"])
    c.plate([(6, 23), (13.4, 17), (9, 14.6), (5, 16)], LEATHER["wyvernhide"], bevel=1.4)
    c.limb([(3, 20.6, 1.4), (9, 18.4, 1.2)], GOLD)


def frostfur_coif(c):
    """Two ears and a thick ruff."""
    for x in (-5, 3):
        c.plate([(x - 3, 23), (x - 1.4, 30), (x + 3.4, 24)], LEATHER["frostfur"], bevel=1.2)
        c.plate([(x - 1.6, 24), (x - .8, 27.6), (x + 1.4, 24)], SKY, bevel=.6)
    hood(c, LEATHER["frostfur"])
    eye(c, 6, 19.4)
    for x, y in ((-8, 4), (-3, 3.4), (1.4, 4.4)):
        c.ball(x, y, 3, 2.8, FUR)


def drakehide_coif(c):
    """A drake's head, its horns back."""
    for y, q in ((22, 0), (17, -3)):
        c.curve([(-4, y, 2.4), (-9, y + 3.4, 2), (-13.4, y + 8, .7)], GOLD)
    hood(c, LEATHER["drakehide"])
    c.plate([(3, 24), (9, 22.6), (14, 18), (13.4, 14.6), (4, 15)], LEATHER["drakehide"], bevel=1.6)
    eye(c, 6, 20, GOLD)
    teeth(c, ((6.4, 15), (9.6, 15), (12.4, 15.4)))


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


def studded_body(c):
    jerkin(c, LEATHER["studded"], GOLD, GOLD, None)
    for x, y in ((-4.6, 21.4), (4.6, 21.4), (0, 18), (-4.6, 14.4), (4.6, 14.4), (-5, 5.6), (0, 5.6), (5, 5.6)):
        c.ball(x, y, 1.6, 1.6, GOLD)


def hardleather_body(c):
    jerkin(c, LEATHER["hardleather"], M["iron"], M["iron"], None)
    for s in (-1, 1):
        c.limb([(s * 6, 26.4, 1.4), (-s * 6.4, 12, 1.4)], M["iron"])
    c.ball(0, 19.4, 2.8, 2.8, M["iron"])


def bogleather_body(c):
    jerkin(c, LEATHER["bogleather"], None, MOSS, None)
    for s in (-1, 1):
        for x, y, q, w in ((5, 26, 13.4, 28), (8, 23, 15, 21), (3, 9, 5, 2)):
            c.plate([(s * x, y - 2.6), (s * q, w), (s * x, y + 2.4)], MOSS, bevel=1)
    leaf(c, 0, 17, 4.6, LEAF)


def trollhide_body(c):
    jerkin(c, LEATHER["trollhide"], None, BROWNFUR, BONE, BROWNFUR)
    for s in (-1, 1):
        for x, y in ((6, 26), (10, 24.4), (12, 20.6)):
            c.ball(s * x, y, 3.2, 3, BROWNFUR)
    teeth(c, ((-3, 22), (0, 21), (3, 22)))


def scaleleather_body(c):
    jerkin(c, SCALE, SKY, SKY, None)
    for j, y in enumerate((21, 17.4, 13.8)):
        for x in ((-5, 0, 5) if j % 2 else (-7, -2.5, 2.5, 7)):
            c.carve([(x - 2, y + 1), (x, y - .6), (x + 2, y + 1)], 1)
    for x in (-5, 0, 5):
        c.carve([(x - 2, 6), (x, 4.4), (x + 2, 6)], 1)


def wyvernhide_body(c):
    jerkin(c, LEATHER["wyvernhide"], None, HIDE)
    for s in (-1, 1):
        c.plate([(s * 7, 26), (s * 14, 30), (s * 11.4, 22)], GOLD, bevel=1)
        c.plate([(s * 11, 20), (s * 15.4, 19), (s * 11, 15)], GOLD, bevel=1)
    belly(c, GOLD)


def frostfur_body(c):
    jerkin(c, LEATHER["frostfur"], None, SKY, GOLD, SKY)
    for x, y in ((-9, 25), (9, 25), (-5, 23.6), (5, 23.6), (0, 22), (-12, 17.4), (12, 17.4)):
        c.ball(x, y, 3.2, 3, FUR)


def drakehide_body(c):
    jerkin(c, LEATHER["drakehide"], None, GOLD, None)
    for s in (-1, 1):
        c.curve([(s * 9, 24, 2.4), (s * 12, 26.4, 2), (s * 12.6, 30, .7)], GOLD)
    belly(c, GOLD)
    teeth(c, ((-6, 5), (-2, 5), (2, 5), (6, 5)))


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


def studded_chaps(c):
    def studs(c, s):
        for x, y in ((3.4, 21), (7.4, 19), (4.4, 14), (8.4, 11.4), (5, 6)):
            c.ball(s * x, y, 1.6, 1.6, GOLD)
    chaps(c, LEATHER["studded"], GOLD, LEATHER["studded"], studs)


def hardleather_chaps(c):
    def straps(c, s):
        for y in (18.4, 9):
            c.limb([(s * 2, y, 1.4), (s * 9.8, y, 1.4)], M["iron"])
    chaps(c, LEATHER["hardleather"], M["iron"], GOLD, straps)


def bogleather_chaps(c):
    def sign(c, s):
        leaf(c, s * 6, 14, 4.8, MOSS)
        c.limb([(s * 3, 3.6, 1.4), (s * 10, 3.6, 1.4)], MOSS)
    chaps(c, LEATHER["bogleather"], MOSS, HIDE, sign)


def trollhide_chaps(c):
    def sign(c, s):
        for x in (3.6, 6.8, 10):
            c.ball(s * x, 10, 2.4, 2.6, BROWNFUR)
        teeth(c, ((s * 4.4, 5), (s * 8.6, 5)))
    chaps(c, LEATHER["trollhide"], BROWNFUR, BONE, sign)


def scaleleather_chaps(c):
    def sign(c, s):
        for x, y in ((4, 20), (8, 20), (6, 16.4), (4, 12.8), (8.4, 12.8), (6.4, 9)):
            c.carve([(s * x - 2, y + 1), (s * x, y - .6), (s * x + 2, y + 1)], 1)
        c.limb([(s * 3, 4, 1.7), (s * 10, 4, 1.7)], SKY)
    chaps(c, SCALE, SKY, GOLD, sign)


def wyvernhide_chaps(c):
    def sign(c, s):
        c.plate([(s * 9, 19), (s * 15, 18), (s * 10, 13)], GOLD, bevel=1)
        c.plate([(s * 3, 18), (s * 8.4, 18), (s * 7.4, 11), (s * 5.6, 9), (s * 4, 11)], GOLD, bevel=1.2)
    chaps(c, LEATHER["wyvernhide"], HIDE, GOLD, sign)


def frostfur_chaps(c):
    def sign(c, s):
        for x in (3.4, 6.8, 10):
            c.ball(s * x, 15, 2.6, 2.8, FUR)
    chaps(c, SKY, HIDE, GOLD, sign, None)


def drakehide_chaps(c):
    def sign(c, s):
        c.plate([(s * 3.4, 21), (s * 8, 21), (s * 8.4, 10), (s * 4, 10)], GOLD, bevel=1.2)
        for y in (13, 17):
            c.carve([(s * 3.4, y), (s * 8.2, y)], 1)
        teeth(c, ((s * 4, 5), (s * 8.6, 5)))
    chaps(c, LEATHER["drakehide"], GOLD, None, sign)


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


def apprentice_hat(c):
    """A soft cap, its point hanging."""
    c.curve([(3, 18, 7), (-3, 21, 6), (-9, 18, 3.4), (-12, 10, 1.6)], ROBES["apprentice"])
    c.ball(-12, 7.4, 2.5, 2.5, SKY)
    c.limb([(-5, 11, 2.3), (11.4, 11, 2.3)], SKY)


def initiate_hat(c):
    c.ball(0, 13, 8.4, 10, ROBES["initiate"])
    brim(c, ROBES["initiate"], 10)
    c.curve([(-8, 12.6, 1.6), (0, 11, 1.7), (8, 12.6, 1.6)], LEAF)
    c.plate([(4, 13), (5, 20), (10, 22), (9.4, 15)], LEAF, bevel=1.1)


def adept_hat(c):
    """Bent at the tip, flames on the band."""
    c.curve([(0, 9, 8.6), (-1, 17, 6), (-1, 23, 3.8), (-6, 28, 1.4)], ROBES["adept"])
    brim(c, ROBES["adept"], 7)
    for x, h in ((-6, 14), (0, 16.6), (6, 14)):
        c.plate([(x - 3, 8.4), (x, h), (x + 3, 8.4)], EMBER, bevel=1)
    c.curve([(-8.4, 9.6, 1.3), (0, 7.6, 1.4), (8.4, 9.6, 1.3)], GOLD)


def scholar_hat(c):
    """A mortarboard."""
    c.plate([(-8, 17), (8, 17), (7.4, 9), (0, 7), (-7.4, 9)], ROBES["scholar"], bevel=2, lift=-1)
    c.plate([(0, 26), (14, 20), (0, 13.6), (-14, 20)], ROBES["scholar"], bevel=1.4)
    c.curve([(0, 20, 1), (-7, 17.4, 1), (-10, 12, 1)], GOLD, edge=0)
    c.plate([(-12, 12), (-8, 12), (-7.4, 4), (-12.6, 4)], GOLD, bevel=1)


def bolt(c, x, y, k=1.0, col=GOLD):
    c.plate([(x + a * k, y + b * k) for a, b in ((1, 7), (-4, -1), (-.6, -1), (-2, -7), (4, 1.4), (.8, 1.4), (3.4, 7))], col, bevel=.8)


def mystic_hat(c):
    c.plate([(-10, 10), (-9, 20), (-3, 26), (3, 26), (9, 20), (10, 10)], ROBES["mystic"], bevel=2.6)
    c.limb([(-11, 9.6, 2.3), (11, 9.6, 2.3)], ROBES["mystic"], lift=1)
    bolt(c, 0, 18, 1.4)


def sage_hat(c):
    """A folded cap, a white band."""
    c.plate([(-13, 9), (-7, 20), (1, 25), (7, 18), (14, 9)], ROBES["sage"], bevel=2.4)
    c.carve([(1, 24), (-3, 12)], 1)
    c.limb([(-10.4, 9, 2.2), (10.4, 9, 2.2)], WHITE)
    c.ball(0, 9, 2.7, 2.7, GOLD)


def arcane_hat(c):
    c.curve([(0, 9, 8.6), (1, 17, 6), (3, 23, 3.8), (-3, 28.4, 1.6)], ROBES["arcane"])
    brim(c, ROBES["arcane"], 7)
    c.curve([(-8.4, 10, 1.7), (0, 8, 1.8), (8.4, 10, 1.7)], EMBER)
    c.plate(box(-3, 6, 3, 12), GOLD, bevel=1)


def archmage_hat(c):
    """A mitre."""
    c.plate([(-10, 7), (-10.6, 17), (0, 29.6), (10.6, 17), (10, 7)], ROBES["archmage"], bevel=2.2)
    c.limb([(0, 26, 1.7), (0, 9, 1.7)], GOLD)
    c.limb([(-10, 7, 2.4), (10, 7, 2.4)], GOLD)
    c.ball(0, 17, 3, 3, RED)


def void_hat(c):
    """A hood with one eye in the dark."""
    c.plate([(-10, 3), (-11.6, 14), (-8, 24), (0, 28.6), (8, 24), (11.6, 14), (10, 3)], ROBES["void"], bevel=2.4)
    oval(c, 0, 14, 7.4, 8.4, INK)
    c.ball(0, 14.6, 3.6, 3.6, PLUM)
    flat(c, box(-1, 13, 1, 17), PLUM, 4)


def astral_hat(c):
    """A crescent moon on a tall point."""
    cone(c, ROBES["astral"], (0, 29), w=8.6, y=8)
    brim(c, ROBES["astral"], 7)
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


def flames(c, xs, y=2, h=6, col=EMBER):
    for x in xs:
        c.plate([(x - 2.6, y), (x + .4, y + h), (x + 2.6, y)], col, bevel=1)


def torn(c, col, xs):
    for x in xs:
        c.plate([(x - 2, 5), (x + 2, 5), (x, 1)], col, bevel=.8)


def apprentice_robe_top(c):
    robe(c, ROBES["apprentice"], SKY, HIDE, SKY, SKY)


def initiate_robe_top(c):
    robe(c, ROBES["initiate"], None, HIDE)
    collar(c, LEAF)
    leaf(c, 0, 7.6, 3.6, LEAF)


def adept_robe_top(c):
    robe(c, ROBES["adept"], GOLD, GOLD)
    flames(c, (-7, 0, 7))
    c.plate([(-2.6, 16), (0, 22.6), (2.6, 16)], EMBER, bevel=1)


def scholar_robe_top(c):
    robe(c, ROBES["scholar"], LILAC, HIDE, LILAC)
    collar(c, WHITE)


def mystic_robe_top(c):
    robe(c, ROBES["mystic"], GOLD, None, GOLD)
    bolt(c, 0, 14, 1.25)


def sage_robe_top(c):
    robe(c, ROBES["sage"], WHITE, HIDE, WHITE)
    collar(c, WHITE)
    c.ball(0, 17, 2.8, 2.8, GOLD)


def arcane_robe_top(c):
    robe(c, ROBES["arcane"], EMBER, GOLD, EMBER)
    for s in (-1, 1):
        c.curve([(s * 7, 25, 1.1), (s * 2, 20, 1.1), (s * 1.4, 15, 1.1)], EMBER, edge=0)
        c.limb([(s * 3, 11, 1.1), (s * 5, 5, 1.1)], EMBER, edge=0)


def archmage_robe_top(c):
    robe(c, ROBES["archmage"], GOLD, None, GOLD, GOLD)
    for x, y in ((-9, 25), (9, 25), (-5, 23.4), (5, 23.4), (0, 21.6)):
        c.ball(x, y, 3.2, 3, FUR)


def void_robe_top(c):
    robe(c, ROBES["void"], PLUM, None, None, PLUM)
    torn(c, ROBES["void"], (-9, -4.6, 4.6, 9))
    c.ball(0, 19, 2.8, 2.8, PLUM)


def astral_robe_top(c):
    robe(c, ROBES["astral"], PINK, PINK, PINK)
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


def apprentice_robe_bottom(c):
    skirt(c, ROBES["apprentice"], HIDE, SKY)


def initiate_robe_bottom(c):
    skirt(c, ROBES["initiate"], HIDE, LEAF, LEAF)
    leaf(c, 0, 14, 4.8, LEAF)


def adept_robe_bottom(c):
    skirt(c, ROBES["adept"], GOLD, None, None)
    flames(c, (-9.6, -3.2, 3.2, 9.6), 2, 8)


def scholar_robe_bottom(c):
    skirt(c, ROBES["scholar"], HIDE, LILAC)
    c.limb([(-9.4, 11, 1.4), (9.4, 11, 1.4)], LILAC)


def mystic_robe_bottom(c):
    skirt(c, ROBES["mystic"], GOLD, GOLD, None)
    bolt(c, 0, 14.6, 1.15)


def sage_robe_bottom(c):
    skirt(c, ROBES["sage"], HIDE, WHITE)
    c.plate([(-3, 23), (3, 23), (4, 7), (-4, 7)], WHITE, bevel=1.2)


def arcane_robe_bottom(c):
    skirt(c, ROBES["arcane"], GOLD, EMBER, None)
    c.curve([(-7, 5, 1.2), (-5, 14, 1.2), (0, 19, 1.2), (5, 14, 1.2), (7, 5, 1.2)], EMBER, edge=0)


def archmage_robe_bottom(c):
    skirt(c, ROBES["archmage"], GOLD, None, None)
    c.limb([(0, 23, 1.7), (0, 5, 1.9)], GOLD)
    for x in (-11, -6.6, -2.2, 2.2, 6.6, 11):
        c.ball(x, 4.6, 2.7, 2.7, FUR)


def void_robe_bottom(c):
    skirt(c, ROBES["void"], PLUM, None, None)
    torn(c, ROBES["void"], (-11, -6, -1, 4, 9.6))
    c.limb([(0, 22, 1.4), (0, 8, 1.2)], PLUM)


def astral_robe_bottom(c):
    skirt(c, ROBES["astral"], CREAM, PINK, None)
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


def crocskin_boots(c):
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


TIERS = dict(LEATHER=("coif", "body", "chaps"), ROBES=("hat", "robe_top", "robe_bottom"))
LEATHERS = {"%s_%s" % (t, p): globals()["%s_%s" % (t, p)] for p in TIERS["LEATHER"] for t in LEATHER}
ROBED = {"%s_%s" % (t, p): globals()["%s_%s" % (t, p)] for p in TIERS["ROBES"] for t in ROBES}
REST = {k: globals()[k] for k in ("bearhide_helmet wolfpelt_coif wolfpelt_body wolfpelt_chaps staghorn_hat staghorn_robe_top staghorn_robe_bottom training_coif training_body training_chaps "
                                  "training_hat training_robe_top training_robe_bottom burlap_hood shadowweave_vest padded_breeches felt_slippers midnight_cloak masquerade_mask harefoot_boots "
                                  "crocskin_boots frostpaw_boots foxtail_cape golden_mantle whitestag_cloak").split()}
REST.update(boartusk_gloves=claw_gloves(BEAR, HIDE, "tusk"), ramhorn_gloves=claw_gloves(SLATE, HIDE, "horn"), sabreclaw_gloves=claw_gloves(LEATHER["drakehide"], GOLD, "claw"),
            eelskin_gloves=claw_gloves(TEAL, NIGHT, "fin"))
ICONS = {k: plain(f) for k, f in dict(LEATHERS, **ROBED, **REST).items()}
