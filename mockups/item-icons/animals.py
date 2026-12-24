"""Husbandry's animals in the icon standard (CONTENT_RULES.md "Item and gear icons"), all facing left. A rare one is its plain one in
another coat, with one thing of its own; nothing sparkles round it. Id -> icon."""
import gamekit  # noqa: F401
from art.beasts.clay import ramp
from art.item_icons.farm import GRAPE, MINT, WOOLLY, leaf
from art.item_icons.kit import NIGHT, PINK, star
from art.item_icons.materials import ICE
from art.plain import CREAM, EMBER, GOLD, INK, LEAF, RED, SLATE, WHITE, box, flat, plain

HENNY = ramp("#4c1c0c", "#8c4420", "#c47038", "#ec9c60", "#ffd0a4")
HENDARK = ramp("#34140c", "#602c18", "#8c4824", "#b86c40", "#e4a478")
MALLARD = ramp("#0c3420", "#1c6438", "#2c9450", "#64c87c", "#b4f0c0")
DRAKE = ramp("#5c5650", "#a8a298", "#e0dcd0", "#faf8f0", "#ffffff")
FLUFF = ramp("#6c5848", "#b8a088", "#ecdcc4", "#fff6e8", "#ffffff")
GOATY = ramp("#5c5048", "#a49888", "#dcd4c4", "#f8f4ea", "#ffffff")
FACE = ramp("#1c1614", "#38302c", "#584c46", "#7c6e66", "#a89a90")
PIGGY = ramp("#7c2c3c", "#c86878", "#f4a0a8", "#ffc8cc", "#ffe8e8")
COWISH = ramp("#5c5a5c", "#b0acac", "#f0eeea", "#ffffff", "#ffffff")
BLOTCH = ramp("#0c0a0c", "#201c20", "#343034", "#504a50", "#7c767c")
SHAG = ramp("#24140c", "#482c18", "#704828", "#986c44", "#c89c70")
MANE = ramp("#1c100c", "#342014", "#50341f", "#745030", "#a07c54")
RUST = ramp("#3c1c10", "#6c3c20", "#985c34", "#c48858", "#ecb888")
HORN = ramp("#6c5c44", "#b8a47c", "#ecdcb4", "#fff8e0", "#ffffff")
# the rare coats
GILT = ramp("#7c4808", "#cc8c14", "#fcc830", "#ffe884", "#fffbd8")
GILTDARK = ramp("#5c3408", "#a06810", "#d89c1c", "#fcc848", "#ffe89c")
JADE = ramp("#0c4838", "#209070", "#58d0a4", "#a4f4d0", "#e4fff4")
JADEDARK = ramp("#083028", "#10604c", "#1c9474", "#54c8a4", "#a4f0d4")
MOONLIT = ramp("#3c4484", "#8088cc", "#bcc4fc", "#e4e8ff", "#ffffff")
PEWTER = ramp("#343c50", "#74829c", "#b0bed4", "#e4ecfa", "#ffffff")
ROSE = ramp("#6c0c40", "#b82470", "#f054a0", "#ff94c8", "#ffd4e8")
LILACCOW = ramp("#4c4c90", "#949cdc", "#ccd4ff", "#f0f4ff", "#ffffff")
FROST = ramp("#143454", "#2c6490", "#549cc8", "#90d0f0", "#d4f4ff")
FROSTDARK = ramp("#0c2440", "#1c4870", "#34749c", "#64a4cc", "#a8d8f0")
SNOWY = ramp("#787484", "#bcb8c4", "#ece8f0", "#ffffff", "#ffffff")
SNOWDARK = ramp("#5c5868", "#9c98a8", "#d0ccd8", "#f0eef4", "#ffffff")


def eye(c, x, y, s=2):
    flat(c, box(x, y, x + s, y + s), INK)


def legs(c, col, xs, top, w=1.7, hoof=None):
    """Far ones first, a tone darker."""
    for i, x in enumerate(xs):
        c.limb([(x, 3.2, w), (x, top, w + .3)], col, lift=-1 if i % 2 else 0)
        if hoof:
            flat(c, box(x - w - .4, 1, x + w + .4, 4.2), hoof, 2)


def hen(body, dark, comb=RED, beak=GOLD):
    def draw(c):
        for x in (0, 5):
            c.limb([(x, 2.6, 1), (x, 7, 1)], beak)
            c.limb([(x - 2.4, 2.6, .9), (x + 1.4, 2.6, .9)], beak)
        for x, y, w in ((13.4, 18.4, 3), (12.6, 23.4, 3.2), (8.6, 26.6, 3.2)):
            leaf(c, 5, 12, x, y, w, dark, vein=False)
        c.ball(2.4, 12.4, 10, 7.8, body)
        c.limb([(-4, 14, 5), (-6.6, 21, 4.4)], body)
        for x, y in ((-9, 26.6), (-6, 28), (-3, 26.4)):
            c.ball(x, y, 2, 2.2, comb)
        c.ball(-7, 22, 5, 4.8, body)
        c.plate([(-11, 23.4), (-14.4, 21), (-11, 19.4)], beak, bevel=.6)
        c.ball(-9.6, 17.6, 1.7, 2.4, comb)
        c.plate([(-2, 14.6), (6, 16), (11, 12.4), (7, 8), (1, 8.6)], dark, bevel=1.6)
        eye(c, -9, 21.6)
    return plain(draw)


def duck(head, body, wing, bill=EMBER, ring=WHITE):
    def draw(c):
        for x in (0, 5):
            c.limb([(x, 5, 1.1), (x, 3, 1.1), (x - 2.6, 2.8, 1)], bill)
        c.plate([(6, 12), (11, 20), (14.4, 19.4), (13.6, 10)], body, bevel=1.6)
        c.ball(2.4, 10.4, 11.4, 6.8, body)
        c.limb([(-6, 12, 4), (-7, 18, 3.4)], body)
        c.limb([(-9.6, 17.4, 1.4), (-3.4, 17.4, 1.4)], ring)
        c.ball(-6.6, 23, 5.6, 5.6, head)
        c.plate([(-10.6, 24), (-14.6, 22), (-14.4, 19.8), (-9.6, 20)], bill, bevel=.8)
        c.plate([(-3, 12.6), (4, 15.4), (12.4, 13), (8, 7.4), (0, 7.4)], wing, bevel=1.8)
        eye(c, -8.6, 23)
    return plain(draw)


def rabbit(coat, ear, moon=False):
    def draw(c):
        c.ball(12, 7.6, 2.8, 2.8, WHITE)
        for x, y, r in ((9, 6, 4), (9.6, 11.4, 4), (5, 14.6, 4.4), (0, 13, 4.4)):
            c.ball(x, y, r, r, coat, lift=-1)
        c.ball(3, 8.8, 9, 6.8, coat)
        c.limb([(0, 20, 2.4), (3.4, 27.6, 2.2)], coat, lift=-1)
        c.limb([(-5, 20, 2.6), (-4.6, 27.4, 2.6)], coat)
        c.limb([(-5, 21, 1.1), (-4.6, 27, 1.1)], ear, edge=0)
        c.ball(-5.4, 15.4, 7, 6.2, coat)
        c.ball(-6, 4.4, 4, 2.4, coat)
        eye(c, -9, 15.4)
        c.ball(-11.8, 13.6, 1.3, 1.1, PINK if moon else PIGGY, lift=0)
        if moon:  # the moon on its flank
            c.ball(6, 9.4, 4.2, 4.2, CREAM, lift=1)
            c.ball(8, 10.4, 3.6, 3.6, coat, edge=0)
    return plain(draw)


def goat(coat, horn=HORN, bell=None):
    def draw(c):
        legs(c, coat, (-3, 1, 8, 11.6), 12, 1.6, FACE)
        c.limb([(11, 17, 1.6), (14, 21, 1.2)], coat)
        c.ball(4, 14, 9.4, 6, coat)
        c.limb([(-3, 15, 4), (-6.6, 21, 3.4)], coat)
        c.curve([(-4.6, 25, 1.8), (-1.6, 29, 1.6), (4, 28.6, 1.2)], horn)
        c.plate([(-3.6, 22.6), (2, 21.4), (0, 18.6), (-4, 20)], coat, bevel=.8, lift=-1)
        c.limb([(-6.4, 22.4, 3.9), (-11.4, 19.4, 2.6)], coat)
        c.plate([(-9.6, 17.6), (-5.6, 18), (-8, 11.6)], coat, bevel=.8, lift=-1)
        eye(c, -8, 22)
        if bell:
            c.limb([(-6.4, 14.6, 1), (0, 17.6, 1)], RED)
            c.ball(-3.4, 13, 2.4, 2.4, bell)
    return plain(draw)


def sheep(wool, face, ram=False):
    def draw(c):
        legs(c, face, (-4, 0, 6, 9.6), 8, 1.7)
        for x, y, r in ((11, 12, 4), (10, 18, 4.4), (4.4, 21, 4.6), (-2, 20.6, 4.6), (-4, 11, 4.4), (1.6, 8.8, 4.4), (7.4, 8.8, 4.4)):
            c.ball(x, y, r, r, wool)
        c.ball(3.4, 14.6, 9.4, 7.4, wool, edge=0)
        for x, y in ((5, 17), (8.6, 12.4), (1.4, 12.4)):
            c.carve([(x - 2, y - .6), (x, y - 1.6), (x + 2, y - .4)])
        c.plate([(-6, 18), (-2.4, 14.6), (-5, 13.4), (-8, 15.6)], face, bevel=.8, lift=-1)
        c.ball(-9, 14.4, 4.8, 5.8, face, deg=-14)
        c.ball(-7.4, 20.4, 4, 3, wool)
        flat(c, box(-12, 14.6, -10, 16.6), WHITE, 3)
        if ram:
            c.curve([(-8, 20.6, 2.2), (-1.6, 21, 2.4), (.4, 15, 2.2), (-4, 11.6, 1.9), (-5.6, 14.6, 1.4)], HORN)
    return plain(draw)


def pig(skin, rose=False):
    def draw(c):
        c.curve([(11.6, 14, 1), (14, 16, 1), (12.4, 18.4, 1), (14.4, 20, .9)], skin)
        legs(c, skin, (-3.4, .4, 6.4, 10), 9, 2.2, RUST if not rose else GRAPE)
        c.ball(3, 13.4, 10.6, 7.8, skin)
        c.ball(-7, 15.6, 6.8, 6.4, skin)
        c.plate([(-7.4, 20), (-4.4, 26), (0, 19.6)], skin, bevel=1.2, lift=-1)
        c.plate([(-11.6, 20), (-12, 25.4), (-7.4, 21.6)], skin, bevel=1.2)
        c.ball(-12, 13, 2.7, 3.2, skin, lift=1)
        for y in (13.6, 11.4):
            flat(c, box(-13, y - 1, -11.6, y + .4), skin, 0)
        eye(c, -9.4, 16)
        if rose:  # tucked behind its ear
            leaf(c, 0, 24.6, 6.4, 25, 2.2, LEAF, vein=False)
            c.ball(-1.4, 25, 3.8, 3.8, RED)
            c.ball(-1.2, 25.4, 1.8, 1.8, RED, lift=1)
    return plain(draw)


def cow(coat, spot, stars=False):
    def draw(c):
        c.curve([(12.4, 17, .9), (14, 12, .9), (13.6, 8, 1)], coat)
        c.ball(13.4, 7.4, 1.5, 2, spot)
        legs(c, coat, (-3.4, .4, 8, 11.4), 10, 1.9, spot)
        c.ball(6.6, 8.6, 3, 2.4, PIGGY)
        c.plate([(-6, 20), (-2, 22), (10, 22), (13, 19.4), (13, 11), (10, 8.6), (-2, 8.6), (-6, 12)], coat, bevel=2.6)
        c.plate([(2, 21.8), (9.6, 21.8), (10.6, 17), (7, 13.6), (2.4, 15.6)], spot, bevel=0, lift=0, edge=0)
        c.plate([(-4.6, 10.4), (-1, 9), (.6, 12.6), (-2.4, 14.4)], spot, bevel=0, lift=0, edge=0)
        if stars:
            star(c, 6.4, 18, 3.2, CREAM)
        c.plate([(-6, 22), (-1.6, 23.4), (-2, 20), (-6, 19)], spot, bevel=.8)
        c.limb([(-9.4, 25, 1.4), (-10.6, 28.4, 1)], HORN)
        c.limb([(-5.6, 25, 1.4), (-4.4, 28.4, 1)], HORN)
        c.ball(-8, 19.6, 5, 6, coat)
        c.plate([(-12, 23.4), (-8.4, 25.4), (-8, 19), (-11.6, 17.6)], spot, bevel=0, edge=0)
        c.ball(-10, 14.8, 4.4, 3.2, PIGGY)
        eye(c, -7, 20)
        if not stars:
            flat(c, box(-12, 14, -10.6, 15.4), PIGGY, 0)
    return plain(draw)


def yak(coat, dark, horn=HORN):
    """A haystack with horns."""
    def draw(c):
        legs(c, dark, (-3, 8), 8, 2)
        c.plate([(-5, 22), (0, 26), (8, 24.6), (13.6, 19), (14, 8), (12, 4.4), (10, 7.4), (8, 3.6), (5.6, 7), (3, 3.6), (1, 7), (-2, 3.8), (-4, 7.4), (-7, 9)], coat, bevel=2.4)
        for x in (1, 6, 10.6):
            c.carve([(x, 18), (x + .8, 9)])
        c.curve([(-10, 22, 1.7), (-13.6, 23.6, 1.6), (-13, 28.6, 1)], horn)
        c.curve([(-4, 22.6, 1.7), (0, 25, 1.6), (-1.4, 29.4, 1)], horn)
        c.ball(-7.4, 15.6, 5.6, 6.6, dark)
        c.plate([(-12, 21), (-9.4, 24), (-5, 24), (-2.6, 20), (-4.6, 16.6), (-6.6, 19.4), (-8.6, 16.6), (-10.4, 19)], coat, bevel=1.2, lift=1)
        c.ball(-8.6, 11, 4, 2.8, dark, lift=1)
        eye(c, -11, 15)
        eye(c, -6, 15)
    return plain(draw)


def bison(coat, dark, horn=HORN):
    """All shoulders."""
    def draw(c):
        legs(c, dark, (-3, 1.4), 10, 2.2)
        legs(c, coat, (8, 11.4), 10, 1.9)
        c.ball(7.4, 13.6, 7, 6.6, coat)
        c.ball(-1, 17.4, 10, 10.4, dark)
        c.plate([(-9, 8), (-6, 3.6), (-4.4, 6), (-2, 4), (0, 9), (-2, 15)], dark, bevel=1.2, lift=-1)
        c.ball(-8.4, 13.6, 5.6, 7, dark, lift=0)
        c.curve([(-5, 18, 1.7), (-.4, 19, 1.6), (.4, 23.4, 1)], horn)
        c.curve([(-11.4, 19, 1.6), (-14, 21, 1.4), (-13.4, 24, .9)], horn)
        c.ball(-10, 9.4, 3.2, 2.6, coat, lift=0)
        eye(c, -12, 14)
        eye(c, -8, 14)
    return plain(draw)


ICONS = {
    "hen": hen(HENNY, HENDARK), "duck": duck(MALLARD, DRAKE, DRAKE), "rabbit": rabbit(FLUFF, PIGGY), "goat": goat(GOATY), "sheep": sheep(WOOLLY, FACE),
    "pig": pig(PIGGY), "cow": cow(COWISH, BLOTCH), "yak": yak(SHAG, MANE), "bison": bison(RUST, MANE),
    "golden_hen": hen(GILT, GILTDARK), "jade_duck": duck(JADEDARK, JADE, MINT, GOLD, CREAM), "moon_rabbit": rabbit(MOONLIT, NIGHT, True), "silver_goat": goat(PEWTER, SLATE, GOLD),
    "golden_ram": sheep(GILT, FACE, True), "rose_pig": pig(ROSE, True), "starry_cow": cow(LILACCOW, NIGHT, True), "frost_yak": yak(FROST, FROSTDARK, ICE),
    "white_bison": bison(SNOWY, SNOWDARK, GOLD)}
