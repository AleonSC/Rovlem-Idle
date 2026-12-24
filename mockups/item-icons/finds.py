"""Totems and Thieving's finds in the icon standard (CONTENT_RULES.md "Item and gear icons"). Every wood's totem is a beast of its own; the
gem carved into it is its belly and its eyes. Feather totems wear three feathers, bone ones a skull. Id -> icon."""
import gamekit  # noqa: F401
from art.beasts.clay import ramp
from art.item_icons.kit import BONE, COPPER, METALS, NIGHT, VIOLET, star
from art.item_icons.materials import CUT
from art.plain import EMBER, GOLD, GREY, HIDE, INK, RED, SACK, STONE, WHITE, WOOD, box, flat, oval, plain, roll, shaped, slant
from jewels import GEMS, cut

# ---------------- Totems ----------------

WOODS = dict(CUT, normal=WOOD, oak=ramp("#3c200c", "#7c4c20", "#b07c3c", "#dcac68", "#fcdca4"), yew=ramp("#38140c", "#74301c", "#ac5434", "#d88860", "#fcc4a4"))
STONES = {"oak": "amethyst", "willow": "amethyst", "maple": "sapphire", "yew": "emerald", "ironwood": "ruby", "elderwood": "diamond"}


def pair(f):
    for s in (-1, 1):
        f(s)


def man(c, col):
    """The plain one: only a stern face."""


def bear(c, col):
    pair(lambda s: c.ball(s * 8.4, 22, 3.6, 3.6, col))


def drooping(c, col):
    pair(lambda s: c.plate([(s * 6, 24), (s * 10, 23), (s * 12.6, 18), (s * 12, 11.6), (s * 9, 12.6), (s * 8, 18)], col, bevel=1.4))


def fox(c, col):
    pair(lambda s: c.plate([(s * 4, 22), (s * 13, 26.6), (s * 11.4, 17), (s * 7, 15)], col, bevel=1.4))


def owl(c, col):
    pair(lambda s: c.plate([(s * 7, 14), (s * 12.4, 13), (s * 13, 7), (s * 10.4, 3), (s * 7, 6)], col, bevel=1.4))
    pair(lambda s: c.plate([(s * 3, 23), (s * 10.6, 25.6), (s * 9, 18)], col, bevel=1))


def ram(c, col):
    pair(lambda s: c.curve([(s * 6, 22, 2.6), (s * 11.4, 21.6, 2.4), (s * 12, 15.6, 2), (s * 9, 14.6, 1.2)], BONE))


def stag(c, col):
    pair(lambda s: c.curve([(s * 5, 20, 1.7), (s * 11.4, 20, 1.7), (s * 12.8, 26, 1.3)], GOLD))
    pair(lambda s: c.limb([(s * 9, 20, 1.4), (s * 9, 25, 1.2)], GOLD))


BEASTS = {"normal": man, "oak": bear, "willow": drooping, "maple": fox, "yew": owl, "ironwood": ram, "elderwood": stag}


def feathers(c):
    pair(lambda s: c.plate([(s * 1.4, 21), (s * 5.4, 28.6), (s * 9.4, 30), (s * 9, 26), (s * 5.4, 21)], WHITE, bevel=1))
    c.plate([(-2.2, 21), (-2.8, 27), (0, 30.4), (2.8, 27), (2.2, 21)], RED, bevel=1)


def skull(c):
    c.ball(0, 25.4, 6, 5, BONE)
    c.plate([(-3.6, 23), (3.6, 23), (3, 19.4), (-3, 19.4)], BONE, bevel=.6)
    for x in (-4, 1.4):
        flat(c, box(x, 23, x + 2.8, 26), INK)


def totem(wood, bone):
    col, gem = WOODS[wood], STONES.get(wood)

    def draw(c):
        trim = GOLD if gem else col
        if not bone:
            feathers(c)
        BEASTS[wood](c, col)
        shaped(c, box(-7.4, 3, 7.4, 23), roll(0, 8.4), 0, col)
        c.plate([(-9, 2), (9, 2), (9, 5), (-9, 5)], trim, bevel=.8, lift=0 if gem else 1)
        c.plate([(-8.4, 13), (8.4, 13), (8.4, 15), (-8.4, 15)], trim, bevel=.6, lift=0 if gem else 1)
        if gem:
            cut(c, gem, 0, 9, 3.6)
        else:
            c.plate([(-3.4, 11.4), (3.4, 11.4), (0, 6)], col, bevel=.6, lift=1)
        if bone:
            skull(c)
        top = 19 if bone else 22
        for s in (-1, 1):  # the eyes under a heavy brow
            x = 1.4 if s > 0 else -5.4
            flat(c, box(x, top - 4, x + 4, top - 1), INK)
            flat(c, box(x + 1, top - 4, x + 3, top - 2), GEMS[gem] if gem else BONE, 3)
            if not bone:
                flat(c, [(s * 1, top - 1.4), (s * 7.4, top), (s * 7.4, top + 1.4), (s * 1, top)], col, 3)
        flat(c, [(-1.4, top - 3), (1.4, top - 3), (0, top - 6)] if wood == "yew" else box(-1, top - 5, 1, top - 1), col, 4 if wood != "yew" else 0)
    return plain(draw)


# ---------------- Lockpicks: a tip of its own each ----------------

def pick(col, tip, second=None, stem=24):
    """A flat grip and a long pin, leaning."""
    def draw(c):
        if second:
            second(c, col)
        p = slant(-9, 7)
        c.limb([p(0, 2) + (1.6,), p(0, stem) + (1.4,)], col)
        c.plate([p(-3, -5), p(3, -5), p(3.4, 6), (p(1.6, 8.6)), p(-1.6, 8.6), p(-3.4, 6)], col, bevel=1.2)
        x, y = p(0, -1)
        oval(c, x, y, 1.5, 1.5, INK)
        tip(c, col, p)
    return plain(draw)


def bent(c, col, p):
    c.limb([p(0, 24) + (1.4,), p(3.6, 27) + (1.3,)], col)


def hook(c, col, p):
    c.curve([p(0, 24) + (1.4,), p(1, 28) + (1.4,), p(5, 27.6) + (1.3,), p(5.4, 24) + (1.2,)], col)


def teeth(c, col, p):
    c.plate([p(-1, 28), p(1, 28), p(4.4, 26), p(1.4, 24), p(4.4, 21.6), p(1.4, 19.6), p(4.4, 17), p(1, 15), p(-1, 15)], col, bevel=.8)


def snake(c, col, p):
    c.curve([p(0, 14) + (1.5,), p(3.4, 17) + (1.5,), p(-2.6, 20.4) + (1.5,), p(3.4, 24) + (1.5,), p(-1, 28) + (1.3,)], col)


def starred(c, col, p):
    star(c, *p(0, 25), 6.4, col, lift=1)


def wrench(c, col):
    """The tension wrench behind it."""
    c.limb([(-10, 22, 1.6), (9, 5, 1.6), (12.4, 8.6, 1.5)], col, lift=-1)


# ---------------- Thieving's finds ----------------

def crowbar(c):
    p, col = slant(-7, 8), METALS["iron"]
    c.curve([p(0, -2) + (2.2,), p(0, 8) + (2.2,), p(0, 17) + (2.2,), p(1.4, 21.4) + (2.2,), p(6, 22.4) + (2,), p(8.4, 18.6) + (1.6,)], col)
    c.plate([p(-3.4, -6), p(3.4, -6), p(2.4, 0), p(-2.4, 0)], col, bevel=1, lift=1)
    c.plate([p(-3, 3), p(3, 3), p(3, 13), p(-3, 13)], RED, bevel=1.4)
    for q in (6, 10):
        c.carve([p(-3, q), p(3, q)])


def decoy_purse(c):
    """Tied up like a full one, and split: pebbles."""
    c.plate([(-6, 22), (-9, 28.4), (-3, 27), (0, 29.6), (3, 27), (9, 28.4), (6, 22)], HIDE, bevel=1.4)
    c.ball(0, 12, 13, 10, HIDE)
    c.plate([(-7, 20), (7, 20), (6, 23), (-6, 23)], GOLD, bevel=.8)
    c.plate([(-8, 11), (-3, 15), (4, 14.4), (8.6, 9), (4, 4.4), (-5, 4.6)], INK, bevel=0)
    for x, y, r in ((-3.4, 10.6, 3.2), (3, 10.4, 3.4), (-1, 6, 3), (4.6, 5.6, 2.6)):
        c.ball(x, y, r, r, STONE)


def shadow_key(c):
    """No teeth to speak of: they are a different shape every time."""
    p = slant(-9, 7)
    c.limb([p(0, 0) + (1.8,), p(0, 13) + (1.8,)], NIGHT)
    c.plate([p(-1, 1), p(-1, -4), p(2, -5), p(6.4, -4), p(6.4, -1), p(3.4, -1), p(3.4, 1.4), p(6.4, 1.4), p(6.4, 4.4), p(0, 4.4)], NIGHT, bevel=.8)
    x, y = p(0, 19.6)
    c.ball(x, y, 7.8, 7.8, NIGHT, lift=0)
    c.ball(x, y, 5, 5, VIOLET, lift=1)
    c.plate([(x, y + 4.6), (x + 1.8, y), (x, y - 4.6), (x - 1.8, y)], INK, bevel=0)


def smoke_pellets(c):
    """Three, their fuses waiting."""
    for x, y, r in ((0, 19, 6.4), (-7, 8.8, 6.6), (7, 8.8, 6.6)):
        c.curve([(x, y + r - 1, 1), (x + 1.6, y + r + 1.4, 1), (x + 3.6, y + r + 1.8, 1)], SACK)
        c.ball(x, y, r, r, GREY, lift=-1)
        c.plate([(x - r + .2, y - 1), (x + r - .2, y - 1), (x + r - .2, y + 1.6), (x - r + .2, y + 1.6)], RED, bevel=0)
        c.ball(x + 4, y + r + 1.8, 1.3, 1.3, EMBER, lift=1)


PICKS = {"lockpick_copper": pick(COPPER, bent), "lockpicks": pick(METALS["bronze"], hook), "lockpick_iron": pick(METALS["iron"], teeth), "lockpick_steel": pick(METALS["steel"], hook, wrench),
         "lockpick_duskite": pick(METALS["duskite"], snake, wrench, 14), "lockpick_starsteel": pick(METALS["starsteel"], starred, wrench)}
ICONS = dict({("bone_" if bone else "") + "totem_" + w: totem(w, bone) for bone in (False, True) for w in BEASTS}, **PICKS,
             **{f.__name__: plain(f) for f in (crowbar, decoy_purse, shadow_key, smoke_pellets)})
