"""Fish, meat, dishes and drinks in the icon standard. A cooked fish or cut is the raw one browned, with the grill's bars on it, and no plate behind it (the owner)."""
import math

from ..beasts.clay import mix, ramp
from ..plain import CREAM, EMBER, GOLD, INK, RED, WHITE, box, flat, oval, plain
from .kit import BONE, star

BROWN = ramp("#38180c", "#74381a", "#b06830", "#dc9c54", "#f8d494")
CHAR = ramp("#160e0c", "#2c1a14", "#48281c", "#6c4430", "#a07858")
CHINA = ramp("#545870", "#9498b0", "#d4d8e4", "#f2f4f8", "#ffffff")


def toast(col, much=.7):
    """The same colour browned in the pan."""
    return [mix(a, b, much) for a, b in zip(col, BROWN)]


# ---------------- Fish ----------------

F = lambda u, v: (.67 * (u - v), 16 + .67 * (u + v))  # u along the fish, tail to snout (-18..18); v from its belly to its back


def at(*pts):
    return [F(*p) for p in pts]


def eye(c, u, v, r=2.1, col=WHITE):
    x, y = (round(q) for q in F(u, v))
    oval(c, x, y, r, r, col, 3)
    flat(c, box(x - 1, y - 1, x + 1, y + 1), INK)


def fish(top, low, tail, back, belly, fins=(), fin=None, marks=None, look=(12, 1), gill=8.6, line=-.5, size=2.1, wide=3, more=None, bars=(-6, -1, 4)):
    """top, low: the back and the belly from tail to snout; tail and fins: shapes in the fin colour; marks(c): its own pattern."""
    def make(cooked):
        def draw(c):
            b, w, f = (toast(back), toast(belly, .5), toast(fin or back, .3)) if cooked else (back, belly, fin or back)
            c.plate(at(*tail), f, bevel=1.2)
            for q in fins:
                c.plate(at(*q), f, bevel=1)
            body = at(*top) + at(*low)[::-1]
            c.plate(body, b, bevel=2.4)
            m = [(u, min(v + wide, line)) for u, v in low]
            c.plate(at(*m) + at(*low)[::-1], w, bevel=1.2, edge=0)
            if cooked:
                for u in bars:
                    hi = max(v for q, v in top if abs(q - u) < 7) - 1.6
                    c.limb([F(u + 1.4, hi) + (1,), F(u - 1.4, -hi * .7) + (1,)], CHAR, edge=0)
            elif marks:
                marks(c)
            if gill:
                c.carve(at((gill, 3.2), (gill - 1.4, 0), (gill, -3)), 2)
            if more:
                more(c, f)
            if size:
                eye(c, *look, r=size)
        return draw
    return plain(make(False)), plain(make(True))


def spots(col, pts, r=1.1):
    def marks(c):
        for u, v in pts:
            x, y = F(u, v)
            oval(c, x, y, r, r, col, 2)
    return marks


def stripes(col, us, hi, lo, w=1.1, lean=1.2):
    def marks(c):
        for u in us:
            c.limb([F(u + lean, hi) + (w,), F(u - lean, lo) + (w * .7,)], col, edge=0)
    return marks


OLIVE = ramp("#1c2c10", "#46601c", "#7c9a34", "#b0c85c", "#e0eca4")
DKOLIVE = ramp("#101c0c", "#20340f", "#32501a", "#4c7028", "#6c9040")
ORANGE = ramp("#5c1c08", "#b0441a", "#ec7430", "#ffa868", "#ffd8b0")
PALEY = ramp("#6c6428", "#b0a854", "#e4dc90", "#f8f4c4", "#ffffe8")
STREAM = ramp("#2a3420", "#5c6c40", "#94a468", "#c0cc98", "#e8f0d0")
ROSE = ramp("#6c2c38", "#b05c60", "#e8948c", "#fcc0b4", "#ffe8e0")
BLUE = ramp("#0e2440", "#1e4c78", "#347cb0", "#64b0dc", "#b4e0f8")
DKBLUE = ramp("#081428", "#0e2444", "#183a64", "#28547f", "#407098")
SILVER = ramp("#4c586c", "#8c9cb0", "#ccd8e4", "#eef4f8", "#ffffff")
STEEL = ramp("#28303c", "#505f70", "#8498ac", "#b4c4d4", "#e4ecf4")
CORAL = ramp("#702418", "#bc4c38", "#f48468", "#ffb49c", "#ffe0d4")
REED = ramp("#142c18", "#2c5428", "#50843c", "#88b45c", "#c8e09c")
MUD = ramp("#2c2014", "#5c4630", "#907454", "#bca080", "#e4d0b4")
CLAYEY = ramp("#584834", "#9c8464", "#d4bc98", "#f0dfc4", "#fff8e8")
LEADEN = ramp("#24262c", "#4c505a", "#7c8290", "#a8b0bc", "#dce0e8")
AQUA = ramp("#0c4054", "#1c84a0", "#40c4dc", "#94ecf4", "#e0ffff")
RAY = ramp("#201c50", "#443c90", "#7870cc", "#aca8f0", "#e4e4ff")
DEEP = ramp("#0c1c24", "#1c3c44", "#34646a", "#5c9494", "#9cc8c0")
GAPE = ramp("#280c14", "#481424", "#6c2034", "#8c3448", "#b05c6c")
LAMP = ramp("#286c1c", "#64c43c", "#b0fc74", "#e4ffb8", "#ffffff")

TORPEDO = [(-11, 1.4), (-5, 4), (2, 5), (9, 4.4), (14, 2.6), (17.6, 0)], [(-11, -1.4), (-5, -4), (2, -5), (9, -4.2), (14, -2.6), (17.6, 0)]
FORK = [(-9, 0), (-13.6, 5.4), (-18, 5.4), (-14.8, 0), (-18, -5.4), (-13.6, -5.4)]
FAN = [(-9, 0), (-13, 5), (-18, 5.6), (-16.6, 0), (-18, -5.6), (-13, -5)]


def whiskers(c, f):
    for a, b, d in (((15, -1), (17.4, -3), (16.4, -6.4)), ((12.6, -3), (13, -6.6), (10, -8.6)), ((15, 1.6), (17, 3.8), (14.6, 7))):
        c.curve([F(*a) + (.9,), F(*b) + (.8,), F(*d) + (.6,)], f)


def scutes(c, f):
    """The sturgeon's armour: a row of plates down its back."""
    for u, v in ((-7.4, 3.6), (-2, 5), (3.6, 5)):
        c.plate(at((u - 2.4, v - 1.6), (u - .4, v + 2.8), (u + 2.4, v - 1.6), (u, v - 3)), SILVER if f is LEADEN else CREAM, bevel=.6, lift=1)


def teeth(c, f):
    """The angler's gape, and the lamp it hunts by."""
    c.plate(at((15.8, 3.6), (7.4, .8), (5.4, -1.4), (8, -4.6), (13.8, -7.6)), GAPE, bevel=.6)
    for u, v, d in ((13.4, 2.8, -1), (9.8, 1.6, -1), (12, -6.6, 1), (8.8, -5, 1)):
        c.plate(at((u - 1.5, v), (u + 1.5, v + .4 * -d), (u + .3, v + 4 * d)), WHITE, bevel=.3, edge=0, lift=1)
    c.curve([F(3, 8) + (1,), F(5, 11.4) + (.9,), F(9, 11) + (.8,), F(11.6, 8.6) + (.8,)], f)
    x, y = F(12.8, 7.4)
    c.ball(x, y, 2.6, 2.6, LAMP if f is DEEP else GOLD)


def gleam(col):
    def marks(c):
        for u, v in ((-5, 1.6), (0, 3.4), (5, 2.4), (-.4, -.8)):
            c.plate(at((u - 2, v), (u, v + 1.7), (u + 2, v), (u, v - 1.7)), col, bevel=.4, edge=0, lift=1)
    return marks


def shrimp(col, dark):
    """Curled up, tail fan tucked under."""
    def draw(c):
        c.curve([(8, 23, .9), (12, 25, .8), (13, 29.4, .7)], dark)
        c.curve([(4, 25, .9), (7, 28, .8), (6.4, 30, .7)], dark)
        for x, y in ((-1, 12.4), (2.4, 13.6), (5, 16)):
            c.limb([(x, y, 1.1), (x + 2.6, y - 3.4, .9)], dark)
        c.plate([(2, 6.4), (9, 9.6), (13, 7), (10, 5), (12, 1.6), (4, 1.8)], dark, bevel=1)
        c.curve([(8, 20, 4), (3.4, 22.8, 4.8), (-3, 22.2, 5), (-7.4, 17.4, 4.8), (-7, 11, 4.3), (-2.8, 6.6, 3.6), (2.6, 4.8, 2.6)], col)
        for a, b in (((1.4, 28), (2, 18.4)), ((-6.4, 27), (-2, 18)), ((-12.4, 18.4), (-3.4, 16.2)), ((-10.4, 7.8), (-3.6, 12)), ((-4, 2.6), (-1, 9.4))):
            c.carve([a, b], 1)
        c.plate([(5, 23.6), (13, 20), (8, 16.6)], col, bevel=1.2)
        flat(c, box(6, 21, 8, 23), INK)
    return plain(draw)


def ray(cooked=False, glaze=None):
    """A moonray from above: wide pale wings and a whip of a tail."""
    b, w = (toast(RAY, .5), toast(SILVER, .4)) if cooked else (RAY, SILVER)

    def draw(c):
        c.curve([F(-6, 0) + (1.6,), F(-12, 1) + (1.2,), F(-17, -2) + (.8,), F(-20, 0) + (.6,)], b)
        c.plate(at((-9, 0), (-4, 5), (-1, 14.4), (4, 11), (10, 5), (14.4, 2.6), (14.4, -2.6), (10, -5), (4, -11), (-1, -14.4), (-4, -5)), b, bevel=2.6)
        c.plate(at((-6, 0), (-1, 3), (6, 3), (11, 0), (6, -3), (-1, -3)), b, bevel=1.4, lift=1, edge=0)
        if cooked:
            for u in (-1, 3.4):
                c.limb([F(u, 8) + (1,), F(u, 3.6) + (1,)], CHAR, edge=0)
                c.limb([F(u, -8) + (1,), F(u, -3.6) + (1,)], CHAR, edge=0)
        else:
            for u, v in ((1.6, 8), (1.6, -8), (5.4, 6), (5.4, -6)):
                x, y = F(u, v)
                oval(c, x, y, 1.4, 1.4, w, 3)
        for v in (3, -3):
            eye(c, 10.4, v, 1.8)
        if glaze:
            glaze(c)
    return plain(draw)


FISH = {
    "perch": fish([(-10, 1.8), (-4, 6), (3, 7.4), (9, 6), (14, 3), (17, 0)], [(-10, -1.8), (-4, -5), (3, -6), (9, -5), (14, -3), (17, 0)], FAN, OLIVE, PALEY,
                  [[(-5, 4), (-7, 9), (-3, 9), (-1, 12), (2, 9.6), (5, 12), (7, 6)], [(-4, -3), (-6, -9), (1, -5)]], ORANGE, stripes(DKOLIVE, (-6, -1, 4), 5.6, -2.4, 1.3)),
    "trout": fish(*TORPEDO, FAN, STREAM, PALEY, [[(-1, 3), (-2, 8.4), (4, 7.4), (5, 4)], [(-2, -3), (-5, -8), (2, -4)], [(-7, 2), (-9, 5.4), (-5, 4)]], None,
                  lambda c: (c.limb([F(-8, -.4) + (1.3,), F(7, -.2) + (1.5,)], ROSE, edge=0), spots(CHAR, [(-6, 2.6), (-1.6, 3), (2.6, 3.4), (7, 2.8)], 1.2)(c)), wide=2.2),
    "mackerel": fish([(-12, 1), (-6, 3.4), (2, 4.6), (10, 4), (15, 2), (18.4, 0)], [(-12, -1), (-6, -3.4), (2, -4.6), (10, -3.8), (15, -2), (18.4, 0)],
                     [(-10, 0), (-14, 5.6), (-18.4, 5.8), (-13.6, 0), (-18.4, -5.8), (-14, -5.6)], BLUE, SILVER,
                     [[(2, 3), (1, 7.4), (6, 4)], [(-6, 2), (-8, 5.6), (-4, 3)], [(-6, -2), (-8, -5.6), (-4, -3)]], BLUE, stripes(DKBLUE, (-7, -2.6, 1.8, 6), 3.4, 1, 1.2, -1), gill=10, wide=4),
    "salmon": fish([(-10, 2), (-4, 5.4), (3, 6.8), (9, 5.8), (14, 3.8), (18, 1)], [(-10, -2), (-4, -5.6), (3, -6.8), (9, -5.6), (13, -4), (16.8, -2)], FAN, STEEL, CORAL,
                   [[(-1, 4), (-2, 9.6), (4, 9), (6, 5)], [(-3, -4), (-6, -9), (1, -5)], [(-7, 3), (-9, 6), (-5, 5)]], STEEL,
                   spots(DKBLUE, [(-5, 3.4), (0, 4.6), (4.6, 4.2)], 1.1), line=1, wide=7),
    "pike": fish([(-12, 1.6), (-6, 3.6), (2, 4), (8, 3.8), (12, 2), (19.6, 1.2)], [(-12, -1.6), (-6, -3.4), (2, -3.8), (8, -3.4), (13, -2), (19.6, -1.2)], FAN, REED, PALEY,
                 [[(-9, 2), (-11, 7.6), (-5, 7.4), (-4, 3)], [(-9, -2), (-11, -7), (-5, -3)], [(3, -3), (1, -7), (6, -3)]], ORANGE,
                 spots(PALEY, [(-7, 1.4), (-3, 2.2), (1, 1.4), (5, 2.2)], 1.1), look=(9.6, 2), gill=6.4, wide=1.8, size=1.9),
    "sea_bass": fish([(-10, 1.8), (-4, 5), (2, 6.8), (8, 6.4), (13, 4), (17, .4)], [(-10, -1.8), (-4, -4.8), (2, -6), (8, -5.6), (13, -4), (17, -1)], FORK, STEEL, SILVER,
                     [[(-6, 3), (-8, 7), (-4, 7), (-2.6, 9.6), (-.6, 7.6), (1.4, 11), (3.4, 8.4), (6, 11), (8, 6)], [(-3, -4), (-6, -9), (1, -5)]], STEEL,
                     lambda c: c.limb([F(-8, .8) + (.8,), F(8, 1.8) + (.8,)], DKBLUE, edge=0), wide=5, line=-.2),
    "catfish": fish([(-11, 1.6), (-5, 3.6), (2, 5.4), (8, 7), (13, 6), (16.4, 2.6)], [(-11, -1.6), (-5, -4), (2, -5.6), (8, -6.6), (13, -5.6), (16.4, -2)],
                    [(-9, 0), (-13, 4.4), (-17, 4), (-18, 0), (-17, -4), (-13, -4.4)], MUD, CLAYEY,
                    [[(2, 4), (.4, 10.6), (5, 6)], [(-8, -2), (-8, -6), (0, -6.6), (2, -4)]], MUD, None, look=(12, 3.4), gill=7, wide=3, more=whiskers),
    "sturgeon": fish([(-12, 1.6), (-6, 4.6), (2, 6), (8, 5.4), (12, 3), (18.6, -.4)], [(-12, -1.6), (-6, -4.6), (2, -5.8), (8, -5), (13, -3), (18.6, -.4)],
                     [(-9, 0), (-13.4, 4), (-18, 6.6), (-15.4, 0), (-16.4, -3.6), (-13, -3)], LEADEN, SILVER, [[(-7, -3), (-9, -7), (-4, -4)], [(5, -4), (2, -8.6), (9, -4)]], LEADEN, None,
                     look=(11.4, .4), gill=7.6, size=1.8, wide=2.6, more=scutes, bars=(-9, 9)),
    "glimmerfin": fish(*TORPEDO, [(-8, 0), (-11.4, 6.4), (-17.6, 6), (-14, 2.6), (-16, 0), (-14, -2.6), (-17.6, -6), (-11.4, -6.4)], AQUA, SILVER,
                       [[(-5, 3), (-9, 11.4), (-2, 9.8), (2, 12), (7, 4)], [(-4, -3), (-8, -11), (-1, -9), (4, -4)]], GOLD, gleam(WHITE), wide=2.4),
    "anglerfish": fish([(-9, 2.4), (-5, 6.4), (1, 8.4), (7, 8), (12, 5.6), (15.4, 3.4)], [(-9, -2.4), (-5, -7), (1, -9), (7, -9.4), (11.4, -8.6), (13.4, -7.4)],
                       [(-7, 0), (-11, 5), (-16, 5), (-15, 0), (-16, -5), (-11, -5)], DEEP, STREAM, [[(-3, 6), (-6, 10.4), (0, 9.8), (2, 7)], [(-1, -8), (-4, -12), (3, -9)]], DEEP, None,
                       look=(5.4, 4.6), gill=0, size=2.4, wide=3, more=teeth, bars=(-4, 0)),
}
PINKY = ramp("#543844", "#94707c", "#c8a4ac", "#e8ccd0", "#fff0f0")
FISH["shrimp"] = shrimp(PINKY, ramp("#3c2834", "#6c4c58", "#a07c84", "#c8a4ac", "#e8ccd0")), shrimp(ORANGE, ramp("#4c1408", "#8c3014", "#c85424", "#f08048", "#ffc090"))
FISH["moonray"] = ray(), ray(True)
WATERS = "shrimp perch trout mackerel salmon pike sea_bass catfish sturgeon glimmerfin moonray anglerfish".split()


# ---------------- Meat ----------------

SKIN = ramp("#7c4434", "#c88468", "#f4bc9c", "#ffdcc4", "#fff4e8")
MEAT = ramp("#4c0c14", "#8c1c24", "#c83c40", "#ec7468", "#ffb8a4")
DARKMEAT = ramp("#34080e", "#64141c", "#94282c", "#c45450", "#f09c8c")
LEAN = ramp("#64222c", "#ac4450", "#e87c80", "#ffb0a8", "#ffdcd4")
PORK = ramp("#74343c", "#bc6c70", "#f4a8a4", "#ffd0c8", "#fff0ec")
FAT = ramp("#94705c", "#d4b096", "#f8e4cc", "#fff6e8", "#ffffff")
GOLDEN = ramp("#54240c", "#a0541c", "#dc8c34", "#fcc060", "#ffe8a4")
MAHOG = ramp("#340f08", "#702a10", "#ac4c1c", "#dc8034", "#fcc474")
ROASTED = ramp("#2c120c", "#582816", "#8c4824", "#bc7440", "#eab078")
WEB = ORANGE
BUTTER = ramp("#a07018", "#dca838", "#fcdc68", "#fff0a4", "#ffffe0")
GREEN = ramp("#123c1c", "#28742c", "#4cac40", "#8cdc64", "#d0f8a8")


def bone(c, x0, y0, x1, y1, w=1.8, r=2.3):
    """A bone from inside the meat to its knuckle."""
    dx, dy = x1 - x0, y1 - y0
    q = (dx * dx + dy * dy) ** .5
    nx, ny = -dy / q * r * .8, dx / q * r * .8
    c.limb([(x0, y0, w), (x1, y1, w)], BONE)
    c.ball(x1 + nx, y1 + ny, r, r, BONE)
    c.ball(x1 - nx, y1 - ny, r, r, BONE)


def raw_chicken(c):
    bone(c, 4, 11, 10, 5)
    c.limb([(-4, 20, 9.4), (5, 10.4, 3.4)], SKIN)
    oval(c, -8, 24, 2.2, 1.6, SKIN, 4)


def raw_duck(c):
    """The foot is still on it."""
    c.limb([(3, 13, 2.4), (8, 8.4, 1.5)], WEB)
    c.plate([(6, 10), (8.6, 11.6), (14, 9.4), (12.4, 6.6), (12.6, 2.2), (8.6, 4), (4.4, 2.6)], WEB, bevel=1.2)
    c.limb([(-4.4, 20.4, 9), (3, 13, 4.4)], FAT)
    c.limb([(-5, 20, 6.8), (1.8, 13.4, 2.8)], DARKMEAT, edge=0)
    c.limb([(-7.6, 22, 1), (-3.4, 23.4, 1)], FAT, edge=0)


def raw_rabbit(c):
    """A long lean haunch, a bone at each end."""
    bone(c, -8, 23, -11, 27.4, 1.5, 1.9)
    bone(c, 7, 9, 11.6, 5, 1.5, 1.9)
    c.curve([(-8.4, 23.6, 3.4), (-4.4, 18.6, 7.4), (1.4, 14.6, 5.4), (7.4, 9, 2.4)], LEAN)
    c.carve([(-7, 13.4), (-1, 14.6), (3, 18)], 1)


def raw_goat(c):
    """A shank, cut across the top."""
    bone(c, 5, 8, 9.6, 4.6, 2, 2.5)
    c.limb([(-3.6, 19.4, 8.6), (5, 8.6, 3.4)], DARKMEAT)
    c.ball(-5.6, 22, 8, 6.4, FAT, deg=39)
    c.ball(-5.6, 22, 6.6, 5, MEAT, deg=39, edge=0)
    oval(c, -5.6, 22, 2.8, 2.6, BONE, 3)
    oval(c, -5.6, 22, 1.4, 1.3, MEAT, 1)


def chop(meat, fat, extra=None):
    """The eye of the meat, a rim of fat, its rib curling up to the right."""
    def draw(c):
        c.curve([(2, 10, 2), (8, 15, 2), (11, 22, 1.9), (10, 27.6, 1.8)], BONE)
        c.plate([(-13, 15), (-11, 21.6), (-4, 24), (4, 21), (8.6, 14), (7.4, 7), (1, 3), (-7, 4.4), (-12, 9)], fat, bevel=2)
        c.plate([(-10, 15), (-8.4, 19), (-3.6, 20.8), (2, 18.4), (5.6, 13.6), (4.6, 8.6), (0, 5.8), (-6, 7), (-9.4, 10.4)], meat, bevel=1.4, edge=0)
        if extra:
            extra(c)
    return plain(draw)


def marbling(*lines):
    def extra(c):
        for a, b, d in lines:
            c.curve([a + (.8,), b + (.9,), d + (.7,)], FAT, edge=0)
    return extra


def grill(*lines):
    def extra(c):
        for a, b in lines:
            c.limb([a + (1,), b + (1,)], CHAR, edge=0)
    return extra


def joint(skin, meat, fat, crackling=False):
    """A rolled joint tied with string, its cut end towards you."""
    def draw(c):
        c.limb([(-5.6, 19.4, 7.4), (3.6, 12.6, 8)], skin)
        if crackling:
            for x in (-9, -5, -1):
                c.carve([(x - 1, 26.4 - (x + 9) * .74), (x - 4.4, 19.4 - (x + 9) * .74)], 1)
        c.ball(5.4, 11.4, 7, 8, fat, deg=-36)
        c.ball(5.4, 11.4, 5.4, 6.4, meat, deg=-36, edge=0)
        c.curve([(2.4, 11, 1), (4, 15, 1), (8, 13.4, 1), (7.4, 9, 1), (5, 9.6, .9)], fat, edge=0)
        for x, y in ((-8, 21.2), (-2, 16.8)):
            c.curve([(x - 4.4, y - 6, .9), (x + .8, y - .4, .9), (x + 4.4, y + 6, .9)], CREAM, edge=0)
    return plain(draw)


def tbone(meat, fat, extra):
    def draw(c):
        c.plate([(-13, 17), (-10, 25), (-2, 28), (7, 26.4), (12.6, 20), (12, 12.6), (6, 8.4), (2, 3.6), (-4, 3), (-7, 8), (-12, 11)], fat, bevel=2)
        c.plate([(-10.4, 17), (-8, 22.6), (-2, 25), (0, 23.4), (-.6, 14), (-2, 6), (-3.6, 6), (-5, 10), (-9.6, 12.8)], meat, bevel=1.2, edge=0)
        c.plate([(3, 24.6), (6.4, 24), (10, 19.4), (9.4, 14), (5, 11), (3, 13)], meat, bevel=1.2, edge=0)
        c.limb([(-6.4, 25.6, 1.2), (1.4, 24, 1.5), (7, 25.4, 1.2)], BONE, edge=0)
        c.limb([(1.4, 24, 1.5), (1, 5.6, 1.4)], BONE, edge=0)
        extra(c)
    return plain(draw)


def raw_yak(c):
    """A thick round cut, marrow bone in the middle."""
    c.ball(0, 13, 13.6, 10.6, DARKMEAT, lift=-1)
    c.ball(0, 17, 13.6, 10.8, FAT)
    c.ball(0, 17, 11.4, 8.8, DARKMEAT, edge=0)
    marbling(((-9, 17), (-6, 20), (-2.6, 23)), ((4, 11.4), (7, 13), (8.6, 17)))(c)
    oval(c, 0, 17, 4, 3.6, BONE, 3)
    oval(c, 0, 17, 2, 1.8, MEAT, 1)


def tomahawk(meat, fat, extra):
    """A great rib as long as your arm."""
    def draw(c):
        bone(c, 2, 16, 11, 26, 2.3, 2.9)
        c.plate([(-13.4, 10), (-13, 17), (-8, 22.6), (0, 23), (7, 18), (9, 11), (6, 4.6), (-1, 2.4), (-9, 4)], fat, bevel=2.2)
        c.plate([(-11, 10.6), (-10.6, 16), (-6.8, 19.8), (-.6, 20), (4.4, 16.4), (6.2, 11), (4, 6.8), (-1.2, 5.2), (-7.8, 6.4)], meat, bevel=1.6, edge=0)
        extra(c)
    return plain(draw)


def bird(col, extra=None):
    """A whole roast bird, legs up."""
    def draw(c):
        bone(c, 1, 20, 5.4, 27, 1.5, 1.9)
        c.limb([(-1, 16, 5), (3.6, 23.4, 2.2)], col, lift=-1)
        c.ball(-2.4, 13.6, 11, 9.2, col)
        c.limb([(-10.4, 11.6, 2.8), (-5, 9.4, 3.2), (-6.6, 14.6, 2)], col)
        bone(c, 8, 15.6, 12, 22, 1.5, 1.9)
        c.limb([(3.4, 10.6, 5.6), (9.6, 18.2, 2.4)], col)
        if extra:
            extra(c)
    return plain(draw)


def orange_slices(c):
    for x in (-4.6, 5):
        c.ball(x, 6, 4, 4, ORANGE)
        oval(c, x, 6, 2.8, 2.8, BUTTER, 3)
        flat(c, box(x - 3, 5.5, x + 3, 6.5), ORANGE, 2)
        flat(c, box(x - .5, 3, x + .5, 9), ORANGE, 2)


def butter(c, x, y, r=3):
    c.plate([(x - r, y), (x, y + r * .7), (x + r, y), (x + r, y - 1.6), (x, y - 1.6 - r * .7), (x - r, y - 1.6)], BUTTER, bevel=.6)


def parsley(c, x, y, r=1.9):
    for dx, dy in ((-r, 0), (r, 0), (0, r * .9)):
        c.ball(x + dx, y + dy, r, r, GREEN)


MEAT_DISHES = "roast_chicken roast_duck rabbit_stew goat_curry mutton_chop pork_roast beef_steak yak_stew bison_roast".split()  # Cooking's, one per animal (anim.py)
MEATS = {
    "raw_chicken": plain(raw_chicken), "raw_duck": plain(raw_duck), "raw_rabbit": plain(raw_rabbit), "raw_goat": plain(raw_goat),
    "raw_mutton": chop(MEAT, FAT, marbling(((-7, 16), (-3, 17.6), (0, 16)), ((-4, 9.6), (0, 11), (2.4, 13)))),
    "raw_pork": joint(FAT, PORK, FAT), "raw_beef": tbone(MEAT, FAT, marbling(((-7.4, 19), (-6, 16), (-7, 14)), ((5, 20), (7, 18), (6.4, 15)))),
    "raw_yak": plain(raw_yak), "raw_bison": tomahawk(DARKMEAT, MEAT, marbling(((-8.4, 14), (-5, 16.4), (-2.4, 15)), ((-4, 8), (0, 9.6), (2.4, 12.6)))),
    "roast_chicken": bird(GOLDEN, lambda c: parsley(c, 7, 4.8)), "roast_duck": bird(MAHOG, orange_slices),
    "mutton_chop": chop(ROASTED, GOLDEN, grill(((-6, 18.6), (-2, 7.4)), ((-1.4, 18.6), (2.6, 8.4)))),
    "pork_roast": joint(GOLDEN, ramp("#6c3024", "#a8604c", "#dc9c80", "#f8c8ac", "#ffe8d8"), FAT, True),
    "beef_steak": tbone(ROASTED, GOLDEN, lambda c: (grill(((-8, 21), (-3, 12)), ((-4.6, 23), (-1.6, 18)), ((5, 21), (8, 15)))(c), butter(c, -4, 15.6, 3.4))),
    "bison_roast": tomahawk(MAHOG, ROASTED, lambda c: (grill(((-8.4, 16.6), (-5, 7.6)), ((-3.4, 18), (0, 7)), ((1.4, 16.6), (3.6, 9)))(c),)),
}


# ---------------- Bowls ----------------

BOWLWOOD = ramp("#381c10", "#6c3c1c", "#a0642c", "#cc9048", "#f0c484")
BRASS = ramp("#48240c", "#945018", "#d08830", "#f4c060", "#ffeab0")
IRON = ramp("#14161c", "#2c3038", "#4c525e", "#7c8490", "#b4bcc8")
BLUEWARE = ramp("#142450", "#284c90", "#4478c8", "#7cacf0", "#c8e0ff")
GREENWARE = ramp("#143828", "#286848", "#449c68", "#7ccc90", "#c8f4cc")
BASALT = ramp("#1c1214", "#382428", "#5c3c40", "#885c5c", "#b89088")
CLAYWARE = ramp("#4c1c10", "#8c4024", "#c86c40", "#ec9c6c", "#ffd0a8")
GRAVY = ramp("#44200c", "#7c441c", "#b87434", "#dca45c", "#f8d49c")
CURRY = ramp("#7c3808", "#c06c10", "#f0a424", "#ffcc5c", "#ffeca8")
DARKSTEW = ramp("#28100c", "#4c2014", "#7c3c20", "#a86038", "#d49468")
CHOWDER = ramp("#8c6c4c", "#ccac80", "#f4e0b4", "#fff4d8", "#ffffff")
BROTH = ramp("#7c5010", "#bc8420", "#ecb83c", "#fcdc78", "#fff4bc")
HOTRED = ramp("#4c0808", "#941810", "#e03c1c", "#fc7434", "#ffc060")
CARROT = ORANGE


def bowl(ware, soup, bits, handles=False, low=None):
    """A deep bowl, full to the brim; what is in it stands up out of it."""
    def draw(c):
        if handles:
            for s in (-1, 1):
                c.curve([(11 * s, 14, 1.4), (14 * s, 15.4, 1.3), (13.4 * s, 10, 1.3), (10 * s, 9.4, 1.4)], ware)
        r = 12.6 if handles else 13.8
        c.plate([(-6, 2), (6, 2), (7, 5), (-7, 5)], ware, bevel=.8, lift=-1)
        c.plate([(-r, 16), (-r + .8, 11), (-r + 4, 6.4), (-6, 3.6), (6, 3.6), (r - 4, 6.4), (r - .8, 11), (r, 16)], ware, bevel=3)
        if low:
            low(c)
        c.ball(0, 16.4, r, 5.6, ware, lift=1)
        oval(c, 0, 16.4, r - 2, 4, soup, 1)
        oval(c, 0, 15.8, r - 2.6, 3.4, soup, 2)
        bits(c)
    return plain(draw)


def rounds(col, at, r=2.6):
    """Slices of carrot (or whatever col is) lying in the soup."""
    def bits(c):
        for x, y in at:
            c.ball(x, y, r, r * .72, col, lift=1)
    return bits


def chunks(col, at):
    def bits(c):
        for x, y, r in at:
            c.plate([(x - r, y - r * .5), (x - r * .8, y + r * .7), (x + r * .5, y + r), (x + r, y), (x + r * .6, y - r * .8)], col, bevel=1)
    return bits


def rabbit_stew(c):
    bone(c, 2, 18, 9, 26, 1.7, 2.1)
    c.limb([(-3, 17.4, 4.4), (4.4, 21, 2.6)], ROASTED)
    rounds(CARROT, ((-8.4, 16.4), (6, 15), (0, 13.6)))(c)
    parsley(c, -6, 20, 1.6)


def goat_curry(c):
    chunks(ROASTED, ((-4.6, 17, 3.4), (3.4, 17.6, 3.8)))(c)
    c.curve([(-7, 14, 1.5), (-1, 13.2, 1.9), (5.6, 14.8, 1.8), (9.4, 20, 1.3), (9.6, 24, .7)], HOTRED)
    c.limb([(-7, 14, 1.3), (-9.6, 16.8, 1)], GREEN)


def yak_stew(c):
    chunks(ROASTED, ((-6, 17.6, 4.4), (3, 19.4, 5), (8, 15.6, 3)))(c)
    rounds(CARROT, ((-1.4, 14.4),), 2.6)(c)
    c.curve([(-13, 16, 1.2), (-11, 24, 1.2), (0, 28.4, 1.2), (11, 24, 1.2), (13, 16, 1.2)], IRON)


def fish_stew(c):
    t = LEADEN
    c.limb([(3, 15, 4), (5.4, 21, 2.2)], t)
    c.plate([(4.4, 20), (0, 27), (5.4, 25.4), (11.6, 28.4), (11, 23), (7, 19)], t, bevel=1.2)
    c.ball(-6.4, 18.4, 4.4, 3, HIDEY)
    c.limb([(-6.4, 14, 1.4), (-6.4, 17, 1.4)], CREAM)
    rounds(CARROT, ((-.4, 13.8), (9.4, 15)), 2.2)(c)


def vegetable_soup(c):
    c.plate([(-12, 16), (-12.6, 21.6), (-8, 26), (-2.6, 24.6), (0, 19), (-3, 14.6)], GREEN, bevel=2)
    for q in (((-6, 15), (-7.4, 24)), ((-6.4, 18), (-10.4, 21.6)), ((-6.4, 18), (-3, 21.6))):
        c.limb([q[0] + (.7,), q[1] + (.6,)], CREAMGREEN, edge=0)
    chunks(CREAM, ((3.4, 17.6, 3.6),))(c)
    rounds(CARROT, ((8.4, 15.6), (0, 13.6)))(c)


def ember_stew(c):
    chunks(ROASTED, ((-6, 17, 3.6),))(c)
    c.curve([(-3, 15, 2.8), (2, 17.4, 3), (6, 22, 2), (6.4, 27, .9)], HOTRED)
    c.curve([(-1, 15.6, .8), (3, 18.4, .8), (5.6, 22.4, .7)], EMBER, edge=0, lift=1)
    c.limb([(-3, 15, 2), (-6, 13.4, 1.2)], GREEN)


def cinders(c):
    for q in ([(-9, 11), (-6.4, 8.6), (-7, 6)], [(1, 10), (3, 7), (1.6, 4.6)], [(9.6, 11), (8, 8)]):
        c.curve([p + (.9,) for p in q], EMBER, edge=0)


HIDEY = ramp("#50281c", "#885034", "#bc8054", "#e0b080", "#f8dcb8")
CREAMGREEN = ramp("#5c8c3c", "#90c060", "#c8ec98", "#ecffcc", "#ffffff")
BOWLS = {
    "rabbit_stew": bowl(BOWLWOOD, GRAVY, rabbit_stew), "goat_curry": bowl(BRASS, CURRY, goat_curry, True), "yak_stew": bowl(IRON, DARKSTEW, yak_stew),
    "fish_stew": bowl(BLUEWARE, CHOWDER, fish_stew), "vegetable_soup": bowl(GREENWARE, BROTH, vegetable_soup), "ember_stew": bowl(BASALT, HOTRED, ember_stew, low=cinders),
}
# What the pot holds while it cooks (art/cook_station.py), a dish made in one and its colour.
SOUP = {"rabbit_stew": GRAVY, "goat_curry": CURRY, "yak_stew": DARKSTEW, "fish_stew": CHOWDER, "vegetable_soup": BROTH, "ember_stew": HOTRED, "cheese": BUTTER}


# ---------------- Baked ----------------

CRUST = ramp("#54280c", "#9c5820", "#d8943c", "#f8c470", "#ffecb8")
FLOURY = ramp("#8c5c2c", "#c89450", "#f4cc88", "#ffe8bc", "#fffae8")
PUMPKIN = ramp("#64240a", "#b04c10", "#ec7c20", "#ffac54", "#ffd8a0")
YOLK = ramp("#8c5408", "#d89018", "#fccc38", "#ffe880", "#fffcd0")
TRUFFLE = ramp("#14100e", "#28201c", "#443830", "#6c5c4c", "#a08c74")
MASH = ramp("#90642c", "#d4a454", "#fce09c", "#fff4cc", "#ffffff")


def bread(c):
    c.limb([(-6, 11.6, 8.2), (5.4, 19, 8.2)], CRUST)
    for x, y in ((-7, 14), (-.6, 18.4), (6, 22.4)):
        c.limb([(x - 2.4, y + 2.4, 1.4), (x + 2.6, y - 4.6, 1.5)], FLOURY, edge=0, lift=1)


def starbread(c):
    pts = []
    for i in range(10):
        r, a = (15 if i % 2 == 0 else 9.6), math.pi / 2 - math.pi * i / 5
        pts.append((math.cos(a) * r, 14.6 + math.sin(a) * r))
    c.plate(pts, CRUST, bevel=3.4)
    for x, y in ((-5, 13), (0, 16), (5, 19)):
        c.limb([(x - 1.6, y + 3, 1.3), (x + 1.8, y - 3.6, 1.4)], FLOURY, edge=0, lift=1)


def pan(ware, top=15, r=13.6, foot=9.6):
    """A shallow round dish."""
    def base(c):
        c.plate([(-r, top), (-foot, 3), (foot, 3), (r, top)], ware, bevel=2.4)
        c.ball(0, top, r, 6, ware, lift=1)
    return base


def crimped(c, y=15.4, r=13.2, ry=6, col=CRUST, front=True):
    """A crust pinched all the way round."""
    for i in range(16):
        a = math.tau * i / 16
        if front == (math.sin(a) <= .1):
            c.ball(math.cos(a) * r * .92, y + math.sin(a) * ry * .92, 2.4, 2, col)


def pumpkin_pie(c):
    pan(SLATEWARE, 14)(c)
    crimped(c, front=False)
    oval(c, 0, 15.6, 11.6, 5.2, PUMPKIN, 2)
    for a in ((-9, 18), (9, 18), (-7.6, 12), (7.6, 12)):
        c.carve([(0, 15.4), a], 1)
    crimped(c)
    c.ball(0, 17.4, 4.8, 3.2, CREAM)
    c.ball(0, 20.4, 3, 2.4, CREAM)
    c.plate([(-1, 21), (0, 24), (1.4, 21)], CREAM, bevel=.6)


GRAPE = ramp("#2c1040", "#5c2478", "#9040a8", "#c078d4", "#ecc0f4")
SOOT = ramp("#1a1618", "#302a2c", "#4a4244", "#70666a", "#a89ca0")
SLATEWARE = ramp("#28303c", "#4c5a6c", "#7c8ca0", "#acbccc", "#e0e8f0")


def truffle_pie(c):
    """Black under its lattice, a truffle on top."""
    pan(SLATEWARE, 14)(c)
    crimped(c, front=False)
    oval(c, 0, 15.6, 11.6, 5.2, TRUFFLE, 1)
    for x in (-7, 0, 7):
        c.limb([(x - 3, 12 - abs(x) * .1, 1.1), (x + 3, 20 - abs(x) * .2, 1.1)], CRUST, edge=0, lift=1)
        c.limb([(x + 3, 12 - abs(x) * .1, 1.1), (x - 3, 20 - abs(x) * .2, 1.1)], CRUST, edge=0)
    crimped(c)
    for x, y, r in ((-2.4, 21, 3.4), (2.4, 21.4, 3.6), (0, 24, 3.4)):
        c.ball(x, y, r, r, TRUFFLE, lift=1)


def fish_pie(c):
    t = ramp("#6c2418", "#b05038", "#ec8c6c", "#ffb89c", "#ffe0d4")
    c.limb([(4, 16, 3.4), (6.4, 23, 2)], t)
    c.plate([(5.4, 21.6), (.4, 28.4), (6.4, 26.8), (12.6, 29.4), (12, 24.4), (8, 20.8)], t, bevel=1.2)
    pan(CLAYWARE, 13)(c)
    c.ball(0, 13.6, 12, 5, MASH)
    for x, y, r in ((-8, 15.4, 3.4), (-2.6, 17, 3.8), (3.4, 15.6, 3.6), (8.6, 14.4, 3), (-5, 12.4, 3.2), (.8, 12, 3.4), (5.8, 11.8, 2.8)):
        c.ball(x, y, r, r * .9, MASH)


def custard(c):
    pan(CLAYWARE, 13)(c)
    c.ball(0, 14.4, 11.6, 7.6, YOLK)
    c.plate([(-8, 17.6), (-5, 20.6), (0, 21.8), (5, 20.6), (8, 17.6), (5.4, 16), (3.4, 17), (1, 14.4), (-1.6, 16.6), (-5, 15.4)], GRAVY, bevel=1.2, edge=0)
    c.limb([(6, 17, 1.6), (12.6, 27, 1.3)], SILVER)


def omelette(c):
    """Folded over its onion and greens, browned in places."""
    c.plate(at((-15, 4), (15, 4), (14, -6), (8, -12), (0, -13.6), (-8, -12), (-14, -6)), YOLK, bevel=2, lift=-1)
    for u, v, col in ((-9, -8, GREEN), (-4.6, -9.6, CREAM), (0, -10, RED), (4.6, -9.4, GREEN), (9, -7.6, CREAM)):
        c.ball(*F(u, v), 2.5, 2.5, col)
    c.plate(at((-16.6, 3), (-15, 8.4), (-8, 10.6), (8, 10.6), (15, 8.4), (16.6, 3), (13.6, -4), (8, -7.6), (0, -9), (-8, -7.6), (-13.6, -4)), YOLK, bevel=3.6)
    for u, v, r in ((-8, 4, 3), (.6, -1, 2.6), (8.4, 4.4, 2.8)):
        c.ball(*F(u, v), r * 1.3, r * .8, GRAVY, deg=30, edge=0, lift=1)


def cheese(c):
    """A wheel in red wax, one wedge gone."""
    c.plate([(-13.6, 18), (-13.6, 8), (-8, 4), (0, 2.6), (8, 4), (13.6, 8), (13.6, 18)], RED, bevel=2)
    c.ball(0, 18.4, 13.6, 7, RED)
    oval(c, 0, 18.8, 11.8, 5.6, YOLK, 3)
    flat(c, [(0, 19), (1.4, 11.8), (1.4, 2.6), (0, 9)], YOLK, 1)
    flat(c, [(0, 19), (-3, 12), (-3, 2.6), (0, 8.6)], YOLK, 2, 1)
    flat(c, [(0, 19), (0, 8.6), (9.6, 5.4), (12, 14.4)], YOLK, 1, 1)
    for x, y, r in ((-6, 20, 1.6), (4, 22, 1.4), (4, 13, 1.7), (8, 10, 1.4)):
        oval(c, x, y, r, r * .9, YOLK, 0)


def baked_potato(c):
    c.ball(0, 13.4, 14, 10, HIDEY)
    c.plate([(-10, 15), (-7, 21), (0, 24), (7, 21), (10, 15), (4, 11), (-4, 11)], MASH, bevel=2.4)
    for x, y in ((-6, 17), (6, 17), (-3, 20.6), (3.6, 20.4)):
        c.ball(x, y, 3.2, 2.6, MASH)
    butter(c, 0, 18.6, 4.4)


def glaze(c):
    c.plate(at((-6, 0), (-3, 4), (1, 8.4), (3, 5.4), (6.4, 6.4), (8.4, 2), (8.4, -2), (6.4, -6.4), (3, -5.4), (1, -8.4), (-3, -4)), CURRY, bevel=1.6, edge=0)
    c.ball(9, 7, 5, 5, ORANGE)
    oval(c, 9, 7, 3.6, 3.6, BUTTER, 3)
    flat(c, box(8.5, 3.4, 9.5, 10.6), ORANGE, 2)
    flat(c, box(5.4, 6.5, 12.6, 7.5), ORANGE, 2)


def starfeast(c):
    """The last word in dinners: a glazed fish on gold, sunfruit round it and a star on top."""
    body = toast(RAY, .3)
    c.plate([(-7, 2), (7, 2), (4, 5.6), (-4, 5.6)], GOLD, bevel=1, lift=-1)
    c.ball(0, 7, 14, 4, GOLD)
    c.plate([(5, 14), (11, 23), (14, 22.6), (12.4, 15), (14, 9), (10, 8.6)], body, bevel=1.4)
    c.plate([(-13.6, 12), (-10, 17), (-4, 20.4), (2, 20), (8, 15.4), (8, 11.4), (2, 7), (-8, 7)], body, bevel=3)
    c.plate([(-6, 19), (-3, 20.4), (2, 20), (7, 16), (4.6, 13), (2, 16), (-1, 12), (-3.6, 16)], CURRY, bevel=1.2, edge=0)
    oval(c, -9, 14, 2.1, 2.1, WHITE, 3)
    flat(c, box(-10, 13, -8, 15), INK)
    star(c, -.6, 23.6, 6.4, YOLK, points=5, inner=.5)
    for x in (-7, 0, 7):
        c.ball(x, 7, 3.7, 3.7, ORANGE)
        oval(c, x, 7, 2.2, 2.2, BUTTER, 3)


def burnt_food(c):
    """It was a drumstick, once."""
    bone(c, 4, 11, 10, 5, 1.9, 2.5)
    c.plate([(-13.4, 19), (-12, 26), (-6.4, 28), (-3, 30), (2, 27), (5.4, 23.4), (6.6, 15), (8.4, 11), (6, 8), (1, 9.4), (-6, 10), (-11.6, 14)], SOOT, bevel=3)
    for q in ([(-9.4, 24), (-6, 21), (-8, 16.6)], [(-1, 26.4), (.6, 21.6), (-2, 17.4), (0, 12.6)]):
        c.curve([p + (1.1,) for p in q], EMBER, edge=0)


def cooking_dish(c):
    for s in (-1, 1):
        c.limb([(11 * s, 14, 2.6), (13 * s, 14, 2)], CLAYWARE)
    pan(CLAYWARE, 15, 12.6, 9)(c)
    oval(c, 0, 15, 10.6, 4.4, CLAYWARE, 0)
    oval(c, 0, 13.8, 9, 3, CLAYWARE, 1)
    c.plate([(-8.6, 3), (-10.6, 7), (-5, 5.6), (0, 7), (5, 5.6), (10.6, 7), (8.6, 3)], TRUFFLE, bevel=.8, edge=0, lift=1)


BAKED = {k: plain(globals()[k]) for k in "bread starbread baked_potato omelette custard cheese pumpkin_pie fish_pie truffle_pie starfeast burnt_food cooking_dish".split()}
BAKED["glazed_moonray"] = ray(True, glaze)


# ---------------- Rations ----------------

OAT = ramp("#583818", "#98683c", "#d0a064", "#f0cc94", "#fff0cc")
WAXED = ramp("#6c6448", "#b0a680", "#e8dfbc", "#fcf8e0", "#ffffff")
SAUSAGE = ramp("#3c0c08", "#782014", "#b43c24", "#e07048", "#ffb48c")


def hardtack(c):
    """Square, pricked through, and one bite taken: it cost a tooth."""
    c.plate([(-13, 3), (-13.6, 28), (1, 29), (2.4, 25.6), (6, 25), (7.4, 21.6), (12, 20.6), (13.6, 17.4), (13, 3)], OAT, bevel=2.6)
    for x in (-8, 0, 8):
        for y in (8, 15, 22):
            if x + y < 24:
                flat(c, box(x - 1, y - 1, x + 1, y + 1), OAT, 0)


def trail_biscuit(c):
    """Half out of its waxed paper."""
    c.ball(1.4, 18.4, 11.6, 11, OAT)
    for x, y, r in ((-4, 24, 1.7), (3, 26, 1.5), (8, 21, 1.7), (1.6, 20, 1.7)):
        c.ball(x, y, r, r, CHAR, lift=1)
    c.plate([(-13.6, 16), (-7, 13.6), (-3, 17), (2, 12.6), (7, 15.6), (13.6, 11.6), (11, 4), (4, 2), (-7, 2), (-12, 5.6)], WAXED, bevel=1.8)
    c.carve([(-6, 13), (-4, 4)], 1)
    c.carve([(3, 12), (4, 4)], 1)


def trail_ration(c):
    """A knotted cloth, bread and an apple in it."""
    c.ball(-6, 19, 6, 5.6, RED)
    c.limb([(-6, 24, 1), (-5, 27, .9)], WOODY)
    c.limb([(3, 17, 4.6), (9.4, 23.6, 4)], CRUST)
    for x, y in ((5, 20.4), (8.6, 24)):
        c.limb([(x - 1.6, y + 1.6, .9), (x + 1.6, y - 1.6, .9)], FLOURY, edge=0, lift=1)
    c.plate([(-13, 5), (-12.6, 14), (-7, 18.6), (0, 15), (7, 18.6), (12.6, 14), (13, 5), (8, 2), (-8, 2)], BLUEWARE, bevel=2.6)
    c.plate([(0, 14), (-8, 13), (-6.6, 8.6), (0, 11), (6.6, 8.6), (8, 13)], BLUEWARE, bevel=1.2, lift=1)
    c.ball(0, 12.6, 2.8, 2.6, BLUEWARE)


def field_ration(c):
    """An open tin of stew."""
    c.ball(0, 23.6, 10, 6, IRONWARE)
    oval(c, 0, 23.4, 7.4, 4.2, IRONWARE, 1)
    c.plate(box(-10.4, 4, 10.4, 16), IRONWARE, bevel=2.4)
    c.ball(0, 4.6, 10.4, 2.6, IRONWARE, edge=0, lift=-1)
    c.plate(box(-10.6, 5.6, 10.6, 13.6), GREENWARE, bevel=2.4)
    c.ball(0, 16.6, 10.8, 4, IRONWARE, lift=1)
    oval(c, 0, 16.6, 9, 2.8, DARKSTEW, 2)
    chunks(CARROT, ((-3.6, 17, 2.2), (3.6, 16.6, 2.4)))(c)
    c.ball(0, 9.2, 3.2, 3.2, CREAM)


def soldiers_ration(c):
    """Smoked sausage and cheese on a raisin cake."""
    c.plate([(-13.6, 3), (-13.6, 9), (-8, 11.4), (8, 11.4), (13.6, 9), (13.6, 3), (9, 2), (-9, 2)], ROASTED, bevel=2.2)
    for x, y in ((-9, 6.6), (-3, 5), (3.6, 6.4), (9.4, 5)):
        c.ball(x, y, 1.5, 1.3, INK)
    c.plate([(-1, 10.6), (13.4, 10.6), (13.4, 17), (9, 21), (-1, 13.6)], YOLK, bevel=1.2)
    for x, y, r in ((9.6, 15.4, 1.7), (4.6, 12.8, 1.2)):
        oval(c, x, y, r, r, YOLK, 0)
    c.curve([(-10.6, 12.6, 3.4), (-6, 16, 3.8), (-1, 21.6, 3.8), (3.6, 26, 3.2)], SAUSAGE)
    c.limb([(4.6, 27, 1.2), (6.6, 28.8, 1.2)], CREAM)
    for x, y in ((-7.4, 17.6), (-3, 21.6)):
        c.carve([(x, y), (x + 4, y - 4.6)], 1)


WOODY = BOWLWOOD
IRONWARE = ramp("#2a2e38", "#646c7a", "#9ca4b0", "#d4dae0", "#ffffff")
RATIONS = {k: plain(globals()[k]) for k in "hardtack trail_biscuit trail_ration field_ration soldiers_ration".split()}


# ---------------- Drinks ----------------

HERBGREY = ramp("#28342c", "#546858", "#8ca48c", "#bcd0b8", "#e8f4e0")
LILAC = ramp("#2c1c54", "#5c4094", "#9470d0", "#c4a4f4", "#ecdcff")
MINTY = ramp("#0c4434", "#1c8864", "#48c898", "#98f0cc", "#e0fff0")
NETTLE = ramp("#1c3410", "#3c641c", "#6c9c30", "#a4cc58", "#dcf4a0")
ROSY = ramp("#4c0c28", "#942048", "#d84878", "#fc8cac", "#ffd4e0")
TEA = ramp("#54240c", "#985018", "#d48830", "#f8bc60", "#ffe8b0")
MOONY = ramp("#34446c", "#6884b0", "#a8c4e8", "#dcecfc", "#ffffff")
NIGHTY = ramp("#0c1c44", "#1c3c80", "#3468c0", "#6ca4ec", "#c0e0ff")
CAPGLOW = ramp("#0c4c60", "#1c94ac", "#4cd8e4", "#a8fcf8", "#ffffff")
BARK = ramp("#3c2414", "#6c4828", "#a07448", "#cca478", "#f0d8b4")


def cup(ware, tea, garnish):
    """A round cup, full, with what it was brewed from on the rim."""
    def draw(c):
        c.curve([(9, 15, 1.8), (13, 14.6, 1.7), (13.2, 9.4, 1.7), (7.4, 6.6, 1.8)], ware)
        c.plate([(-5, 2), (3.4, 2), (4, 4.6), (-5.6, 4.6)], ware, bevel=.8, lift=-1)
        c.plate([(-12.4, 17), (-12, 11), (-9.4, 6.4), (-5, 3.6), (3.4, 3.6), (7.8, 6.4), (10.4, 11), (10.8, 17)], ware, bevel=3)
        c.ball(-.8, 17, 11.6, 5, ware, lift=1)
        oval(c, -.8, 17, 9.8, 3.6, tea, 1)
        oval(c, -.8, 16.5, 9.2, 3, tea, 3)
        garnish(c)
    return plain(draw)


def sprig(leaf, col, n=2.4):
    """A few leaves on a stalk standing in the cup."""
    def garnish(c):
        c.limb([(-4, 16, 1), (-7, 25.4, .9)], col, lift=-1)
        for x, y, a in ((-5.4, 20.6, -1), (-5.6, 20.6, 1), (-7, 26, 0)):
            leaf(c, x, y, a, col, n)
    return garnish


def broad(c, x, y, a, col, n):
    tip = (x + a * 6, y + 3.4) if a else (x - 1, y + 4)
    c.plate([(x, y - 1), (x + a * 2 - (2.6 if not a else 0), y + 2.6 if a else y + 1), tip, (x + a * 4.6 + (2.4 if not a else 0), y - .6 if a else y + 1)], col, bevel=1)


def spikes(col, tiny=False):
    """Lavender's flower heads, or thyme's wiry stems with their small leaves."""
    def garnish(c):
        for x, y in ((-10, 22.4), (-4.4, 26)):
            c.limb([(x * .5 - 1, 16, .9), (x, y, .9)], NETTLE)
            if tiny:
                for q in (.35, .75):
                    X, Y = x * .5 - 1 + (x * .5 + 1) * q, 16 + (y - 16) * q
                    c.ball(X - 2, Y + .6, 1.4, 1.2, NETTLE)
                    c.ball(X + 2, Y + .6, 1.4, 1.2, NETTLE)
                c.ball(x, y + 1.4, 2.2, 2, col)
            else:
                for i in range(4):
                    c.ball(x - .2 * i, y - 3 + i * 2, 2.3 - i * .3, 1.5, col)
    return garnish


def berried(c):
    for x, y in ((-8, 20), (-3.6, 19), (-6, 23.4)):
        c.ball(x, y, 2.7, 2.7, GRAPE)
    c.plate([(-6, 25), (-3, 28), (.6, 26.6), (-3, 24.4)], GREEN, bevel=.8)


def sliced(c):
    c.ball(-7, 21.4, 5.4, 5.4, ORANGE)
    oval(c, -7, 21.4, 4, 4, BUTTER, 3)
    flat(c, box(-7.5, 17.6, -6.5, 25.2), ORANGE, 2)
    flat(c, box(-10.8, 20.9, -3.2, 21.9), ORANGE, 2)
    oval(c, -.8, 15.4, 8.6, 2, TEA, 3)


def tankard(ware, band, tea, cap):
    """A mug with its mushroom standing in it."""
    def draw(c):
        c.curve([(7, 14, 1.9), (12.6, 13.4, 1.8), (12.6, 6.4, 1.8), (7, 5.4, 1.9)], ware)
        c.plate([(-12, 16), (-11, 2), (7, 2), (8, 16)], ware, bevel=2.8)
        c.limb([(-11.6, 5.4, 1.3), (7.4, 5.4, 1.3)], band, edge=0)
        c.ball(-2, 16, 10.2, 3.8, ware, lift=1)
        oval(c, -2, 16, 8.4, 2.6, tea, 3)
        c.limb([(-2, 16, 2.4), (-2, 22, 2.2)], CREAM)
        c.ball(-2, 21.4, 8.4, 8.2, cap, clip=c._mid(c.Y) > 20.6)
        for x, y, r in ((-6, 24, 1.4), (-1, 26.4, 1.7), (3, 23, 1.3)):
            oval(c, x, y, r, r, cap, 4)
    return plain(draw)


def flask(glass, tea, mark):
    def draw(c):
        c.limb([(0, 18, 3.4), (0, 24, 3)], glass)
        c.ball(0, 11.4, 11, 9.8, glass)
        c.ball(0, 10.6, 9.2, 8, tea, edge=0, clip=c._mid(c.Y) < 14.6)
        c.limb([(-2.6, 24.4, 1.4), (2.6, 24.4, 1.4)], glass, lift=1)
        c.plate(box(-2.6, 25, 2.6, 29.6), BARK, bevel=.8)
        mark(c)
    return plain(draw)


def moon(c, x=0, y=10, r=5.6, col=WHITE):
    out = [(x + math.cos(math.radians(a)) * r, y + math.sin(math.radians(a)) * r) for a in range(50, 311, 20)]
    inn = [(x + 2.6 + math.cos(math.radians(a)) * r * .74, y + math.sin(math.radians(a)) * r * .74) for a in range(290, 69, -20)]
    c.plate(out + inn, col, bevel=.8)


DRINKS = {
    "nettle_tea": cup(CREAM, NETTLE, sprig(broad, NETTLE)), "berry_tea": cup(ROSY, RED, berried), "sunfruit_tea": cup(YOLK, TEA, sliced),
    "mint_tea": cup(CHINA, MINTY, sprig(broad, MINTY)), "sage_tea": cup(CLAYWARE, HERBGREY, sprig(broad, HERBGREY)), "thyme_tea": cup(BARK, TEA, spikes(ROSY, True)),
    "lavender_tea": cup(CHINA, LILAC, spikes(LILAC)),
    "mushroom_brew": tankard(BOWLWOOD, IRONWARE, DARKSTEW, ROASTED), "glowcap_brew": tankard(NIGHTY, SILVER, CAPGLOW, CAPGLOW),
    "starbloom_tonic": flask(MOONY, LILAC, lambda c: star(c, 0, 10.4, 6, WHITE, points=5, inner=.5)), "moonleaf_tonic": flask(MOONY, NIGHTY, moon),
}

ICONS = {"raw_" + k: FISH[k][0] for k in WATERS}
ICONS.update({k: FISH[k][1] for k in WATERS}, **MEATS, **BOWLS, **BAKED, **RATIONS, **DRINKS)
