"""Placeholder art for the mockup, into art/: reagents, oils, bombs, the skill's icon and tools, the bench and the laboratory. python3 make.py [sheet.png]"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../Tools/ArtGen"))
from PIL import Image  # noqa: E402

import lab  # noqa: E402
from art.beasts.clay import CX, GROUND, Clay, ramp  # noqa: E402

OUT = os.path.join(HERE, "art")
os.makedirs(OUT, exist_ok=True)
save = lambda im, n: im.save(os.path.join(OUT, n + ".png"), optimize=True)
GLASS = ramp("#3c5464", "#7ea4b4", "#b4d4de", "#dceff4", "#ffffff")
CORK = ramp("#3e2616", "#6e4626", "#9a6a3c", "#c4925a", "#e6c08a")
CLAY = ramp("#4a2218", "#80402a", "#b4643e", "#d88c5c", "#f4bc8c")
IRON = ramp("#20222c", "#434856", "#747c8c", "#aab2bc", "#e8ecf0")
GOLD = ramp("#4f2f16", "#8a5a20", "#c98f30", "#ecc256", "#fff0a8")
COPPER = ramp("#4a1e14", "#843c20", "#c06a34", "#e8a05c", "#ffd8a0")
SILVER = ramp("#3c4254", "#707a90", "#a8b2c4", "#dce2ec", "#ffffff")
ROPE = ramp("#3c2a1a", "#6c4e30", "#a07c4c", "#ccaa74", "#ecd4a4")
SOOT = ramp("#0e0e14", "#22232c", "#3a3c48", "#5a5e6c", "#8a90a0")
SALT = ramp("#6c7488", "#a4acbc", "#d4dae4", "#f0f4f8", "#ffffff")


def icon(draw, seed=3, rim="#ffe8b0", scale=1.0):
    """A 32 x 32 item: drawn round (0, 16). At half scale: the one that stands on the bench."""
    c = Clay(seed=seed, scale=scale)
    draw(c)
    im = c.finish(rim=rim, rim_amount=.3, under=False)
    h = 16 if scale == 1 else 8
    return im.crop((CX - h, GROUND - h * 2, CX + h, GROUND))


# ---- reagents
def heap(c, col, n=16, grains=None):
    c.plate([(-14, 1), (-11, 6), (-6, 11), (-1, 15), (4, 12), (9, 7), (14, 1)], col, bevel=4, tex=.5, cell=2)
    for i in range(n):
        a = i * 2.4
        x, y = 11 * math.cos(a) * (.3 + .7 * (i % 5) / 5), 2 + (i * 7 % 11) * (1 - abs(math.cos(a)) * .5)
        c.dot(x, y, grains or col[4])


def dish(c):
    c.limb([(-13, 4, 2.6), (13, 4, 2.6)], CLAY)
    c.limb([(-9, 2, 2), (9, 2, 2)], CLAY, lift=-1)


def potash(c):
    c.plate([(-11, 6), (-7, 12), (-1, 17), (5, 13), (11, 6)], SALT, bevel=3, tex=.4, cell=2)
    dish(c)
    c.spark(8, 20, "#ffffff", .7)


def crystals(c, col, spec, glow=None):
    for x, y, w, h, lean in spec:
        c.plate([(x - w, y), (x - w * .9 + lean * .6, y + h * .72), (x + lean, y + h), (x + w * .9 + lean * .6, y + h * .66), (x + w, y)], col, bevel=2, face=(lean * .1, .1))
        c.line([(x - w * .2, y + 2), (x + lean * .7, y + h * .8)], col[4])
    if glow:
        for x, y in ((-10, 24), (11, 22), (3, 29)):
            c.spark(x, y, glow, .8)


def vitriol(c):
    crystals(c, ramp("#0c2c6c", "#1a5cb4", "#2c98e0", "#74ccf8", "#dcf6ff"), [(-7, 3, 4, 14, -4), (7, 3, 4, 12, 5), (0, 2, 5, 23, 1), (-3, 1, 4, 9, -2), (5, 1, 3.4, 8, 2)], "#a8e8ff")


def saltpetre(c):
    crystals(c, SALT, [(-9, 3, 2, 12, -5), (9, 3, 2, 12, 5), (-5, 2, 2.2, 20, -4), (5, 2, 2.2, 18, 4), (0, 2, 2.4, 25, 0), (-3, 1, 2, 10, -1), (3, 1, 2, 11, 1)], "#ffffff")


def powder(c):
    heap(c, SOOT, 18, "#9aa0b0")
    c.limb([(7, 22, 3), (13, 27, 2.4)], CORK, lift=1)  # a scoop
    c.ball(4, 18, 5, 3.4, IRON, deg=35)
    c.ball(4, 18.6, 3.4, 2, SOOT, deg=35)


def quicksilver(c):
    q = ramp("#1c2234", "#46506a", "#7c88a0", "#bcc6d6", "#ffffff")
    c.ball(-1, 9, 8.6, 6, q)
    c.ball(8, 18, 3.6, 3.6, q)
    c.ball(-7, 20, 2.4, 2.4, q)
    c.ball(1, 26, 1.7, 1.7, q)
    for x, y in ((-5, 12), (-4, 12), (-5, 11), (7, 20), (-8, 21)):
        c.dot(x, y, "#ffffff")
    c.curve([(-6, 5.4, .6), (0, 4.2, .6), (5, 6, .6)], ramp("#a8b8d0", "#c0d0e4", "#d8e4f0", "#f0f8ff", "#ffffff"), edge=0)
    dish(c)


# ---- oils: one bottle shape a family (venom a drop, acid a square jar, bane slim with a cut stopper)
def liquid(h):
    return ramp(h)


def venom(col, mark=0):
    def d(c):
        q = liquid(col)
        c.ball(0, 10, 10.6, 9.6, GLASS)
        c.ball(0, 9, 8.8, 7.8, q, edge=0, shine=.25)
        c.limb([(0, 18, 4), (0, 24, 3)], GLASS)
        c.limb([(0, 25, 3.4), (0, 28, 3.4)], CORK)
        c.limb([(-4, 21, 1.3), (4, 21, 1.3)], ROPE)
        if mark:  # a fang on the string
            c.curve([(5, 20, 1.9), (6.4, 15, 1.7), (4.6, 10.6, .4)], ramp("#6a5a44", "#a89878", "#dccfae", "#f4ecd4", "#ffffff"))
        if mark > 1:  # a skull-white label
            c.ball(-3, 9, 3.4, 3.4, SALT)
            c.dot(-4.4, 9.4, "#22182c"), c.dot(-1.8, 9.4, "#22182c"), c.dot(-3, 6.8, "#22182c")
        c.spark(-6, 14, "#ffffff", .8)
    return d


def acid(col, mark=0):
    def d(c):
        q = liquid(col)
        c.plate([(-10, 2), (-10, 17), (-7, 20), (7, 20), (10, 17), (10, 2)], GLASS, bevel=2)
        c.plate([(-8, 3.6), (-8, 13), (8, 15), (8, 3.6)], q, bevel=1.6, edge=0)
        c.limb([(0, 20, 5), (0, 23, 5)], GLASS)
        c.limb([(-5, 25, 2), (5, 25, 2)], IRON)
        c.limb([(-3, 28, 1.6), (3, 28, 1.6)], IRON)
        c.plate([(-3, 5), (-3, 11), (3, 11), (3, 5)] if not mark else [(-4, 4.4), (-4, 11.4), (4, 11.4), (4, 4.4)], ramp("#7a5c34", "#b49460", "#dcc490", "#f4e4bc", "#fffbe8"), bevel=.6)
        for x, y in ((0, 9.4), (0, 8), (0, 6)) if not mark else ((-2, 10), (0, 6), (2, 10), (0, 8), (0, 9)):
            c.dot(x, y, "#5a2a18")
        for x, y, r in ((12, 4, 1.6), (13, 9, 1)):  # what it does to the table
            c.smoke(x, y + 14, r * 2.4, col, .5)
        c.spark(-7, 17, "#ffffff", .8)
    return d


def bane(col, mark=0):
    def d(c):
        q = liquid(col)
        c.plate([(-6, 2), (-8, 8), (-5, 20), (5, 20), (8, 8), (6, 2)], GLASS, bevel=2.4)
        c.plate([(-4.6, 3.4), (-6.4, 8), (-4.6, 15), (4.6, 15), (6.4, 8), (4.6, 3.4)], q, bevel=2, edge=0)
        c.limb([(-4.6, 21, 1.6), (4.6, 21, 1.6)], (IRON, SILVER, GOLD)[mark])
        g = (SILVER, ramp("#3c1c64", "#7038ac", "#a868e0", "#d4a4f8", "#ffffff"), ramp("#5c84a4", "#a0c8e0", "#d8f0fc", "#ffffff", "#ffffff"))[mark]
        c.plate([(0, 22), (-5, 26.4), (0, 31.6), (5, 26.4)], g, bevel=2)
        c.plate([(0, 5), (-3, 9), (0, 13), (3, 9)], g, bevel=.8, edge=0)
        if mark == 2:
            for x, y in ((-10, 25), (10, 22), (9, 30)):
                c.spark(x, y, "#e8f8ff", .9)
    return d


# ---- bombs: a stoppered clay pot, a fuse and what is in it
def pot(c, col=CLAY, fuse=True):
    c.ball(0, 11, 11.4, 10.4, col, tex=.1, cell=2)
    c.limb([(-4.6, 20.6, 2.2), (4.6, 20.6, 2.2)], col)
    c.limb([(-2.4, 23.4, 1.8), (2.4, 23.4, 1.8)], CORK)
    if fuse:
        c.curve([(0, 24, 1), (2, 28, 1), (7, 29, .9)], ROPE)
        c.spark(8, 29.4, "#ffd860", 1), c.spark(10.6, 30.6, "#ff8a30", .9)


def clay_pot(c):
    c.ball(0, 11, 11.4, 10.4, CLAY, tex=.1, cell=2)
    c.limb([(-6, 21, 2.4), (6, 21, 2.4)], CLAY)
    c.ball(0, 22, 5, 1.4, ramp("#1c0c08", "#2c140e", "#3c1c14", "#4c281c", "#5c3424"), edge=0)


def band(c, y, col, r=1.6, w=10.6):
    c.curve([(-w, y + 1.4, r), (0, y - 1.4, r), (w, y + 1.4, r)], col, edge=0)


def smoke_pot(c):
    pot(c, ramp("#2c2e36", "#50545e", "#7c828c", "#a8aeb8", "#dce0e6"), False)
    band(c, 11, CLAY)
    for x, y, r in ((-3, 27, 4), (4, 29, 4.4), (9, 25, 3), (-9, 24, 2.6)):
        c.smoke(x, y, r, "#c8ccd4", .75, True)


def fire_pot(c):
    pot(c)
    f = [ramp("#7c1c0c", "#d04414", "#f88028", "#ffc04c", "#fff4b0"), ramp("#c86410", "#f8a828", "#ffdc60", "#fff4b0", "#ffffff")]
    c.plate([(-6, 4), (-7, 9), (-4, 12), (-4, 16), (0, 13), (3, 18), (6, 11), (7, 7), (5, 3)], f[0], bevel=1.6)
    c.plate([(-3, 4), (-3, 8), (0, 11), (3, 8), (3, 4)], f[1], bevel=1, edge=0)


def shrapnel(c):
    for a in (-62, -28, 28, 62, 118, 242):
        q = math.radians(a)
        c.limb([(8 * math.sin(q), 11 + 7 * math.cos(q), 1.3), (15.4 * math.sin(q), 11 + 14 * math.cos(q), .5)], IRON)
    pot(c, ramp("#241c1a", "#443832", "#6c5a50", "#947e70", "#c4b0a0"))
    band(c, 8, IRON, 1.3), band(c, 14, IRON, 1.3, 10)
    for x in (-6, 0, 6):
        c.dot(x, 8, "#ffffff")


def frost(c):
    ice = ramp("#2c64a0", "#5ca4d8", "#a0dcf4", "#dcf6ff", "#ffffff")
    pot(c, ramp("#2c4c74", "#4c80ac", "#84b8d8", "#bce0f0", "#f0fcff"))
    for p in ([(-11, 12), (-7, 19), (-5, 9)], [(11, 12), (8, 19), (5, 10)], [(-3, 3), (-1, 11), (2, 2)], [(5, 4), (7, 10), (9, 5)]):
        c.plate(p, ice, bevel=1)
    for x, y in ((-12, 24), (12, 20), (-8, 28)):
        c.spark(x, y, "#e0f8ff", .9)


def thunder(c):
    c.ball(0, 11, 11.2, 10.4, GLASS)
    c.ball(0, 10, 9.4, 8.4, ramp("#1c2050", "#3440a0", "#5c74e0", "#9cb4fc", "#e8f0ff"), edge=0, shine=.25)
    c.limb([(0, 20, 3.6), (0, 24, 3)], GLASS)
    c.limb([(-3, 26, 1.8), (3, 26, 1.8)], SILVER)
    c.plate([(2, 18), (-5, 10), (-1, 10), (-3, 3), (5, 12), (1, 12), (5, 18)], GOLD, bevel=.8)
    for x, y in ((-12, 22), (12, 24), (13, 5), (-13, 6)):
        c.spark(x, y, "#fff0a0", 1)


def starfall(c):
    pot(c, ramp("#120e34", "#28206c", "#4438a4", "#7466d4", "#b8acf8"))
    pts = [(math.sin(i * math.pi / 5) * (7 if i % 2 == 0 else 3), 10.4 + math.cos(i * math.pi / 5) * (7 if i % 2 == 0 else 3)) for i in range(10)]
    c.plate(pts, GOLD, bevel=1.4)
    for x, y in ((-12, 25), (-7, 29), (13, 17), (-13, 5)):
        c.spark(x, y, "#ffe890", 1)


# ---- the skill's icon, tool and workplace
CYAN = ramp("#0c4458", "#1c8498", "#40c4d0", "#90ecec", "#e8ffff")


def skill(c):
    """Chemistry: a conical flask on the boil."""
    c.plate([(-13, 3), (-12, 1), (12, 1), (13, 3), (4, 19), (4, 25), (-4, 25), (-4, 19)], GLASS, bevel=2.4)
    c.plate([(-11, 3), (11, 3), (5.6, 13), (-5.6, 13)], CYAN, bevel=2.6, edge=0)
    c.limb([(-5, 26, 1.6), (5, 26, 1.6)], GLASS)
    for x, y, r in ((-4, 7, 1.8), (3, 9, 1.4), (5, 5, 1.6), (0, 17, 1.7), (1, 22, 1.3)):
        c.ball(x, y, r, r, ramp("#40c4d0", "#90ecec", "#c8fcfc", "#ffffff", "#ffffff"), edge=0)
    c.ball(4, 30, 1.7, 1.7, CYAN)
    c.spark(-7, 14, "#ffffff", 1), c.spark(11, 26, "#ffd860", 1), c.spark(-11, 25, "#ffd860", .8)


def retort(c, metal=IRON):
    c.ball(-4, 9, 9.4, 8.6, metal, shine=.25)
    c.curve([(-5, 16, 4.4), (0, 22, 3.6), (8, 19, 2.4), (14, 10, 1.5)], metal)
    band(c, 9, GOLD, 1, 8.6)


def still(c):
    """The Practitioner's workplace: a copper still."""
    c.ball(-3, 11, 10, 9.6, COPPER, shine=.25)
    c.limb([(-3, 20, 4), (-3, 24, 3)], COPPER)
    c.ball(-3, 25, 5, 3, COPPER)
    c.curve([(-3, 27, 1.6), (5, 29, 1.6), (12, 24, 1.4), (12, 10, 1.3)], COPPER)
    c.plate([(8, 1), (8, 9), (15, 9), (15, 1)], CORK, bevel=1)
    for y in (9, 13):
        c.dot(-12, y, "#ffe8b0")


ICONS = dict(potash=potash, blue_vitriol=vitriol, saltpetre=saltpetre, black_powder=powder, quicksilver=quicksilver, clay_pot=clay_pot,
             stinging_oil=venom("#8cc83c"), venom_oil=venom("#3cb45c", 1), deathcap_oil=venom("#9c54d0", 2), etching_oil=acid("#f0b83c"), corroding_oil=acid("#f07428", 1),
             bane_oil=bane("#7c90b0"), strong_bane_oil=bane("#c050b8", 1), true_bane_oil=bane("#50c8f0", 2), smoke_pot=smoke_pot, fire_pot=fire_pot, shrapnel_bomb=shrapnel,
             frost_bomb=frost, thunder_flask=thunder, starfall_bomb=starfall, skill=skill, retort=retort, still=still)


def main():
    for n, f in ICONS.items():
        save(icon(f, rim="#d8f4ff" if n in ("frost_bomb", "true_bane_oil", "blue_vitriol", "skill") else "#ffe8b0"), n)
    for n in [n for n in ICONS if n.endswith(("oil", "pot", "bomb", "flask")) or n in ("potash", "blue_vitriol", "saltpetre", "black_powder", "quicksilver")]:
        save(icon(ICONS[n], scale=.44), "small_" + n)
    lab.make(save)


if __name__ == "__main__":
    main()
    if len(sys.argv) > 1:
        names = list(ICONS)
        o = Image.new("RGBA", (8 * 136, (len(names) + 7) // 8 * 136), (54, 48, 43, 255))
        for k, n in enumerate(names):
            o.alpha_composite(Image.open(os.path.join(OUT, n + ".png")).convert("RGBA").resize((128, 128), 0), (k % 8 * 136 + 4, k // 8 * 136 + 4))
        o.convert("RGB").save(sys.argv[1])
