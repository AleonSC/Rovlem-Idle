"""The creatures Sorcery's fabrics come from: the giant spider, the harpy, the gem moth, the will-o'-wisp and the phoenix."""
import math

from .clay import Creature, lerp, polar, ramp
from .hides import GUM, blob, patch, shag
from .parts import *

CHITIN = ramp("#120c1a", "#281c38", "#46345c", "#6c5486", "#9c82b4")
SHANK = ramp("#0e0a14", "#1e162a", "#342646", "#54406c", "#806898")
SILKB = ramp("#2a1c34", "#4c3858", "#7a6284", "#aa94b0", "#dccbdc")
WEB = "#e8ecf6"


def spider_leg(c, at, way, foot, r, **k):
    """A spider's leg: up to a high knee, over, and down to a point."""
    kx, ky = way
    c.limb([at + (r[0],), (kx, ky, r[1])], SHANK, tex=.16, cell=2, **k)
    c.limb([(kx, ky, r[1] + .2), (lerp(kx, foot[0], .55), lerp(ky, foot[1], .5), r[2]), (foot[0], foot[1] + .6, .6)], SHANK, tex=.16, cell=2, **k)
    c.limb([(lerp(kx, foot[0], .22), lerp(ky, foot[1], .2), r[1] + .5), (lerp(kx, foot[0], .32), lerp(ky, foot[1], .29), r[1] + .3)], SILKB, edge=0, **k)


def giant_spider(c, j):
    c.shadow = (3, 34)
    b, s, u = j.b * .8, j.step, j.rear
    c.body(lean=j.lean, dx=j.dx, dy=j.up, pivot=(6, 10))
    # the far four
    for at, knee, foot in (((-2, 22), (-11, 46 + u * .5), (-27 - s, 3 + u * 1.3)), ((2, 22), (6, 45), (12, 2)), ((6, 22), (19, 44), (17, 1)), ((9, 21), (33, 38), (38, 2))):
        spider_leg(c, (at[0], at[1] + b), (knee[0], knee[1] + b), foot, (2.6, 1.9, 1.5), lift=-1)
    # the great round belly, a pale mark on it
    m = c.ball(19, 27 + b * 1.4, 16.5, 14, CHITIN, deg=18, tex=.2, cell=2)
    for p in ([(13, 40), (18, 34), (23, 40), (18, 45)], [(16, 31), (20, 26.6), (24, 31.6), (20, 35)], [(20, 24), (23, 20), (26, 24.4), (23, 27)]):
        patch(c, m, [(x, y + b * 1.4) for x, y in p], SILKB)
    c.carve([(8, 37 + b), (12, 30 + b), (11, 20 + b)], 1)
    for i, (x, y) in enumerate(((33, 20), (35, 16.6), (31, 16))):  # spinnerets, and the thread off them
        c.limb([(x - 2, y + 2 + b, 1.6), (x + 1.6, y - .6 + b, .8)], CHITIN)
    for i in range(16):
        c.dot(36.6 + math.sin(i * .5 + j.b) * .8, 15 + b - i, WEB, over=False)
    # the near four, the first pair thrown up when it rears
    for at, knee, foot in (((8, 19), (30, 32), (27, 0)), ((4, 18), (15, 35), (9, -1)), ((1, 18), (3, 34), (-3, -1)), ((-3, 20), (-20 - u * .3, 45 + u * .5), (-37 - s * 1.2, 1 + u * 1.7))):
        spider_leg(c, (at[0], at[1] + b), (knee[0], knee[1] + b), foot, (3.2, 2.4, 1.8))
    # the front half and its eyes
    hx, hy, k = -11 + j.head[0], 21 + b + j.head[1], j.jaw
    c.ball(-1, 22 + b, 9, 7.6, CHITIN, tex=.16, cell=2)
    c.ball(hx, hy, 9, 8, CHITIN, tex=.14, cell=2)
    shag(c, [(hx - 1, hy + 6, 118), (hx + 2.6, hy + 6.6, 96), (hx + 6, hy + 6, 76)], CHITIN, 4)
    for i, (x, o) in enumerate(((-6.6, k), (-2.6, k * .6))):  # the jaws and their fangs
        c.limb([(hx + x + 1, hy - 3, 2.9), (hx + x - .6, hy - 7.4, 2.5)], SILKB)
        c.limb([(hx + x - .8, hy - 8.6, 1.4), (hx + x - 1.6 - o, hy - 12, 1), (hx + x + .8 - o * .4, hy - 15.4, .4)], BONE, edge=0, lift=1)
    for x, y, r in ((-6, 1.2, 2.3), (-.8, 2, 2.4)):
        c.ball(hx + x, hy + y, r, col=ramp("#2a0610", "#6a0f1c", "#c4242c", "#ff5a4a", "#ffc2a8"), edge=0)
        c.dot(hx + x - .6, hy + y + .6, "#ffe2d0", lit=True)
    c.dots([(hx - 6.8, hy + 4.4), (hx - 4, hy + 5), (hx - .4, hy + 5), (hx + 1.6, hy + 3), (hx - 8, hy - .8)], "#ff5a4a", lit=True)
    if j.hit > .8:
        for r in (18, 22, 26):
            swoosh(c, (hx - 2, hy + 4), r, 138, 214, "#ffd2c4", width=2)
        dust(c, -30, n=4, wide=12, size=3)
    if j.wind > .6:
        for i in range(6):
            c.spark(hx - 10 - (i * 5) % 9, hy - 10 - (i * 7) % 8, "#c8ff8a", .8)


Creature("giant_spider", giant_spider, dict(lean=0, dx=0, up=0, step=0, rear=0, head=(0, 0), jaw=0),
         dict(lean=-9, dx=5, step=-2, rear=15, head=(2, 4), jaw=2.4), dict(lean=8, dx=-12, up=1, step=7, rear=0, head=(-4, -1), jaw=.6),
         dict(lean=-8, dx=5, step=-3, rear=5, head=(3, 2), jaw=2), face=(-29, 5), rim="#c8b8ff", wide=64, scale=.92, death="slump",
         limp=dict(lean=0, dx=0, up=-8, step=5, rear=-3, head=(0, -5), jaw=1))

PLUME = ramp("#321a1c", "#643024", "#a05a30", "#d08c4c", "#f2c486")
QUILL = ramp("#221620", "#40282c", "#6c4438", "#98684c", "#c89a70")
CREAM = ramp("#6e5648", "#a88c70", "#dcc49a", "#f4e6c4", "#fffaea")
HSKIN = ramp("#5a3230", "#96604c", "#cc967a", "#ecc2a0", "#ffe6c8")
MANEH = ramp("#1a1622", "#30283a", "#4e4056", "#726078", "#a08ea4")


def feather_wing(c, s, up, fore, fan, cover, quill, l1=13, l2=14, r=2.6, far=False, tips=None, layers=2):
    """A bird's wing: shoulder, elbow, wrist, flight feathers fanned from (angle, length) and shorter ones over their roots."""
    k = dict(lift=-1) if far else {}
    e, w = reach(s[0], s[1], up, l1, fore, l2)
    n = len(fan)
    roots = [(lerp(w[0], e[0], min(1, i / n * 1.7)), lerp(w[1], e[1], min(1, i / n * 1.7))) if i / n * 1.7 < 1
             else (lerp(e[0], s[0], (i / n * 1.7 - 1) * 1.2), lerp(e[1], s[1], (i / n * 1.7 - 1) * 1.2)) for i in range(n)]
    for i in range(n - 1, -1, -1):  # the longest lie on top
        (x, y), (d, l) = roots[i], fan[i]
        t, m = polar(x, y, d, l), polar(x, y, d + 3, l * .55)
        c.limb([(x, y, 1.9), m + (2.5,), t + (.9,)], quill, **k)
        if tips:
            c.limb([polar(x, y, d, l * .84) + (1.7,), t + (.7,)], tips, edge=0, **k)
    for i in range(n - 1, -1, -1):
        (x, y), (d, l) = roots[i], fan[i]
        c.limb([(x, y, 2.4), polar(x, y, d + 4, l * .46) + (1.6,)], cover, edge=1, **k)
    if layers > 1:
        for i in range(n - 1, -1, -2):
            (x, y), (d, l) = roots[i], fan[i]
            c.limb([(x, y, 2.4), polar(x, y, d + 8, l * .22) + (1.6,)], cover, edge=0, lift=0 if far else 1)
    c.limb([s + (r * 1.5,), e + (r * 1.1,), w + (r * .8,)], cover, **k)
    return w


def bird_foot(c, x, y, col, grab=0, **k):
    """Three long toes and their hooks: open under it, or reaching forward (grab 0 to 1)."""
    for d in (212, 246, 292):
        d -= grab * 48
        t = polar(x, y, d, 4.6)
        c.limb([(x, y, 1.5), t + (1.1,)], col, **k)
        c.limb([t + (1,), polar(t[0], t[1], d + 34, 3.2) + (.35,)], HOOKS, edge=0, **k)


HOOKS = ramp("#15101a", "#2a2430", "#443c46", "#686064", "#948c8c")
YELLOW = ramp("#4a2a14", "#8a5418", "#cc8a28", "#ecb84c", "#fce49a")


def harpy(c, j):
    c.shadow = (2, 17)
    b = j.b * 2
    f = j.flap + j.b * 13
    c.body(lean=j.lean, dx=j.dx, dy=j.up + b, pivot=(0, 26))
    fan = lambda o: [(o + f * .9, 25), (o - 16 + f * .85, 26), (o - 32 + f * .8, 25), (o - 47 + f * .7, 22), (o - 61 + f * .55, 19), (o - 74 + f * .4, 16)]
    feather_wing(c, (3, 41), 66 + f * .5, 38 + f * .8, fan(34), PLUME, QUILL, far=True, tips=CREAM)
    # tail
    for d, l in ((-38, 17), (-52, 19), (-66, 18), (-80, 15)):
        t = polar(6, 22, d - f * .1, l)
        c.limb([(6, 23, 3), polar(6, 22, d, l * .6) + (2.6,), t + (1.2,)], QUILL, lift=-1)
        c.limb([polar(6, 22, d - f * .1, l * .82) + (1.9,), t + (1,)], CREAM, edge=0, lift=-1)
    # legs, hanging or thrown forward
    g = j.grab
    for hx, o, k in ((5, 4, dict(lift=-1)), (-1, 0, {})):
        knee = (hx - 3 - g * 9, 16 + g * 4)
        foot = (hx - 1 + o * .5 - g * 21, 7 + g * 7)
        c.limb([(hx, 24, 5.4), knee + (3,)], PLUME, tex=.2, cell=2, **k)
        c.limb([knee + (1.7,), foot + (1.4,)], YELLOW, **k)
        bird_foot(c, foot[0], foot[1], YELLOW, g, **k)
    # body in feathers
    m = c.curve([(4, 24, 7), (1, 31, 7.4), (0, 38, 7.4), (-1, 43, 5.4)], PLUME)
    patch(c, m, [(-10, 48), (-3, 46), (-1.6, 37), (-3, 28), (-1, 20), (-10, 22)], CREAM)
    for x, y in ((1, 40), (5, 39), (3, 35.6), (7, 34), (1, 32), (5, 30.6), (3, 27), (7, 26), (1, 23.6), (-5, 39), (-5, 34), (-5, 29), (-3, 25)):
        c.carve([(x - 1.6, y + .8), (x, y - .8), (x + 1.6, y + .8)], 1)
    # neck, face, a mane of dark feathers blown back
    hx, hy, k = -6 + j.head[0], 52 + j.head[1], j.jaw
    for d, l in ((96, 12), (72, 14), (48, 15), (24, 15), (2, 14), (-22, 12)):
        t = polar(hx + 2, hy + 1, d + math.sin(j.t * math.tau + d) * 4, l)
        c.limb([(hx + 2, hy + 1, 3.4), polar(hx + 2, hy + 1, d + 3, l * .6) + (2.5,), t + (.7,)], MANEH, lift=-1)
    c.limb([(-1, 44, 4.4), (hx + 2, hy - 3, 3.6)], CREAM)
    c.ball(hx + .6, hy, 6, 6.4, HSKIN)
    c.limb([(hx - 2, hy - 2, 3.4), (hx - 3.6, hy - 4.4, 2.2)], HSKIN, edge=0)
    if k > .6:
        c.ball(hx - 3.6, hy - 4.4, 1.7, 1.2 + k * .5, GUM, edge=0)
        c.dots([(hx - 4.4, hy - 3.6), (hx - 2.6, hy - 3.6)], "#fff6e0")
    else:
        c.line([(hx - 5.4, hy - 4), (hx - 2, hy - 4.4)], "#5a2428")
    c.limb([(hx - 4.8, hy + 1, 1.5), (hx - 7.8, hy - 1.4, 1), (hx - 7.6, hy - 3, .4)], YELLOW)  # a hooked beak of a nose
    c.dots([(hx - 3.6, hy + 1), (hx - 2.6, hy + 1), (hx - 3.6, hy + .2)], "#ffd23a", lit=True)
    c.dot(hx - 3.6, hy + 1, "#fffbe0", lit=True)
    c.line([(hx - 5.6, hy + 3), (hx - .6, hy + 2)], "#2a1420")
    c.plate([(hx - 5.4, hy + 3), (hx - 2, hy + 8), (hx + 3, hy + 8.4), (hx + 6.6, hy + 4), (hx + 5, hy - 4), (hx + 2, hy + 1.6), (hx - 1.6, hy + 4)], MANEH, bevel=1.4)
    for x in (-1, 2.4):
        c.limb([(hx + x, hy + 7, 1.5), (hx + x + 2.4, hy + 13, .5)], PLUME)
    # near wing
    feather_wing(c, (1, 42), 40 + f * .5, 22 + f * .9, fan(14), PLUME, QUILL, l1=13, l2=15, tips=CREAM)
    if j.hit > .8:
        for r in (16, 20, 24):
            swoosh(c, (-6, 22), r, 150, 226, "#fff0c8", width=2)
    if j.wind > .5 or j.hit:
        for x, y in ((18, 12), (24, 30), (-14, 30), (12, 2)):
            c.spark(x, y, PLUME[3])
            c.spark(x + 1, y + 1, PLUME[4])


Creature("harpy", harpy, dict(lean=-4, dx=0, up=3, flap=0, grab=0, head=(0, 0), jaw=0),
         dict(lean=-14, dx=4, up=6, flap=26, grab=.35, head=(2, 1), jaw=2.4), dict(lean=-20, dx=-10, up=2, flap=-34, grab=1, head=(-2, 0), jaw=3),
         dict(lean=-16, dx=6, up=5, flap=16, grab=.2, head=(3, 0), jaw=2.6), face=(-23, 36), rim="#ffd8a0", wide=40, scale=.80, death="slump",
         limp=dict(lean=4, dx=0, up=-6, flap=-40, grab=0, head=(-3, -9), jaw=1.6))

DOWN = ramp("#5c4458", "#a08098", "#d8bccc", "#f4e2e6", "#ffffff")
ROSE = ramp("#3a1a3c", "#6e2e64", "#a84e90", "#d484b8", "#f6c0dc")
DUSK = ramp("#1c1230", "#36244e", "#5a3c74", "#84609c", "#b494c4")
SAPPH = ramp("#0e1c54", "#1c3c98", "#2e6cd8", "#6cacf8", "#d8f2ff")
EMER = ramp("#0a3426", "#126044", "#24986a", "#66d69c", "#d6ffe6")


def moth_wing(c, s, a, long, wide, lit=0, hind=False, **k):
    """A broad soft wing from s, pointing a degrees, a cut gem set in it like an eye, scalloped at its edge."""
    n = 7
    edge = [(0, -1.6), (long * .3, -wide * .52), (long * .62, -wide * .62)]
    for i in range(n + 1):  # the far edge, scalloped
        t = i / n
        u, v = lerp(long * .72, long * (.98 if not hind else .9), math.sin(t * math.pi * .8 + .3)), lerp(-wide * .62, wide * .55, t)
        edge.append((u + (1.6 if i % 2 else 0), v))
    edge += [(long * .5, wide * .52), (long * .2, wide * .22), (0, 1.6)]
    m = c.plate(turn(s, a, edge), ROSE, bevel=2.4, tex=.14, cell=2, **k)
    patch(c, m, turn(s, a, [(long * .8, -wide), (long * 1.3, -wide), (long * 1.3, wide), (long * .74, wide), (long * .86, 0)]), DUSK)
    patch(c, m, turn(s, a, [(0, -wide * .3), (long * .3, -wide * .4), (long * .26, wide * .3), (0, wide * .2)]), DOWN)
    for v in (-.36, -.1, .18):
        c.carve(turn(s, a, [(long * .12, wide * v * .3), (long * .78, wide * v)]), 1)
    x, y = turn(s, a, [(long * .58, -wide * .04)])[0]
    r = wide * (.21 if not hind else .17)
    c.ball(x, y, r + 1.5, col=GOLD, edge=1, **k)
    c.plate(turn((x, y), a, [(r, 0), (r * .4, r * .9), (-r * .6, r * .7), (-r, 0), (-r * .6, -r * .7), (r * .4, -r * .9)]), EMER if hind else SAPPH, bevel=.7, edge=0, tones=(-.5, -.1, .4, .85))
    c.dots([(x - r * .3, y + r * .4), (x - r * .3 + 1, y + r * .4)], "#ffffff", lit=lit > .5)
    if lit > .2:
        c.shine(x, y, 9, "#8ac8ff" if not hind else "#8affc0", .5 * lit)
    return x, y


def feeler(c, at, a, long, **k):
    """A moth's feathered antenna."""
    tip, mid = polar(at[0], at[1], a + 14, long), polar(at[0], at[1], a - 6, long * .55)
    c.curve([at + (.8,), mid + (.7,), tip + (.5,)], GOLD, **k)
    for t in (.3, .45, .6, .75, .9):
        x, y = lerp(lerp(at[0], mid[0], t), lerp(mid[0], tip[0], t), t), lerp(lerp(at[1], mid[1], t), lerp(mid[1], tip[1], t), t)
        for o in (52, -52):
            c.limb([(x, y, .6), polar(x, y, a + o, 3.8 * (1.15 - t * .7)) + (.5,)], GOLD, edge=0, **k)


def gem_moth(c, j):
    c.shadow = (1, 15)
    b = j.b * 1.8
    f = j.flap + math.sin(j.t * math.tau * 2) * 9
    c.body(lean=j.lean, dx=j.dx, dy=j.up + b, pivot=(0, 30))
    glow = j.wind + j.hit * .8
    # far wings
    moth_wing(c, (2, 36), 58 + f * .8, 29, 25, glow, lift=-1)
    moth_wing(c, (4, 30), -34 - f * .5, 22, 19, glow, True, lift=-1)
    # tail, ringed and furry
    m = c.curve([(2, 32, 6.6), (7, 24, 6.4), (10, 15, 5), (10 + j.tail, 7, 2)], DOWN, tex=.18, cell=2)
    for i, (x, y, w) in enumerate(((5, 26, 8), (8, 20, 7.6), (10, 14, 6), (10.6 + j.tail * .6, 9.6, 5))):
        patch(c, m, turn((x, y), -66, [(-1.3, -w), (1.3, -w), (1.3, w), (-1.3, w)]), DUSK)
    # legs
    for x, y, a, g in ((-3, 29, 214, 0), (-1, 26, 228, .5), (1, 24, 244, 1)):
        a -= j.grab * (30 - g * 14)
        e, h = reach(x, y, a, 7, a + 40 - j.grab * 40, 6)
        c.limb([(x, y, 1.5), e + (1.1,), h + (.6,)], DUSK)
    # the thorax: a great ruff of down
    c.ball(-.6, 34, 8.6, 8.4, DOWN, tex=.22, cell=2)
    shag(c, [(6, 38, 28), (4, 41, 62), (0, 42, 92), (-7, 30, 214), (-4, 27.4, 236), (0, 26.4, 268), (5, 28, 304)], DOWN, 5)
    # head
    hx, hy = -9 + j.head[0], 41 + j.head[1]
    feeler(c, (hx + 1, hy + 4), 74 + j.head[1] * 2 + b * 2, 17, lift=-1)
    c.ball(hx, hy, 6, 5.6, DOWN, tex=.14, cell=2)
    c.ball(hx - 2.4, hy + .2, 3.5, 3.9, ramp("#0a0a1c", "#141a3c", "#24306a", "#4a64b4", "#a8c8ff"), edge=1)
    c.dots([(hx - 3.6, hy + 1.6), (hx - 2.6, hy + 1.6), (hx - 3.6, hy + 2.4)], "#eaf6ff", lit=True)
    c.curve([(hx - 4, hy - 3.6, .9), (hx - 7, hy - 5.8 - j.jaw, .8), (hx - 6 - j.jaw * 1.6, hy - 9 - j.jaw, .7), (hx - 3.6 - j.jaw * 3, hy - 8.6 - j.jaw * 2, .6)], DUSK)
    feeler(c, (hx - 1, hy + 5), 112 + j.head[1] * 2 + b * 2, 18)
    # near wings
    moth_wing(c, (1, 30), -58 - f * .7, 23, 20, glow, True)
    moth_wing(c, (1, 36), 24 + f, 33, 28, glow)
    for i in range(9):  # gem dust falling off it
        y = (i * 11 - j.t * 34) % 46
        c.spark(8 + (i * 13) % 30 + math.sin(y * .2 + i) * 2, y, ("#9fd4ff", "#a8ffd0", "#ffe49a")[i % 3], .4 + y / 90)
    if j.hit > .8:
        for i in range(16):
            x, y = -20 - (i * 7) % 26, 26 + (i * 11) % 24
            c.spark(x, y, ("#9fd4ff", "#ffffff", "#a8ffd0")[i % 3], .95)
            if i % 3 == 0:
                for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    c.spark(x + u, y + v, "#9fd4ff", .6)


Creature("gem_moth", gem_moth, dict(lean=-6, dx=0, up=4, flap=0, tail=0, grab=0, head=(0, 0), jaw=0),
         dict(lean=-16, dx=4, up=8, flap=26, tail=3, grab=.5, head=(1, 1), jaw=0), dict(lean=4, dx=-9, up=3, flap=-24, tail=-4, grab=1, head=(-2, -1), jaw=2),
         dict(lean=-18, dx=5, up=4, flap=14, tail=4, grab=.2, head=(2, 0), jaw=1), face=(-27, 25), rim="#ffc8ec", wide=36, scale=.98, death="slump",
         limp=dict(lean=6, dx=0, up=-8, flap=-40, tail=-3, grab=.6, head=(-1, -5), jaw=.6))

WISP = ramp("#0c4a40", "#159070", "#48dca0", "#b2ffd2", "#ffffff")
IRON = ramp("#14161c", "#262c32", "#424c4e", "#68746e", "#9aa898")


def flame(c, x, y, r, tongues, t, col, seed=0.0, lean=0.0, **k):
    """Cold fire: a round foot at (x, y) and tongues (where on its shoulders -1 to 1, how far they lean, how tall), licking."""
    pts, n = [], len(tongues)
    for i, (u, way, tall) in enumerate(tongues):
        lick = math.sin(t * math.tau + i * 2.2 + seed)
        w, tip = r / n * .95, (x + u * r + way + lean * tall / 30 + lick * 1.5, y + tall * (1 + .06 * lick))
        base = y + r * .7 * math.sqrt(max(0, 1 - u * u * .8))
        bow = way * .1 - (tip[0] - x - u * r) * .16
        pts += [(x + u * r - w, base), (lerp(x + u * r - w, tip[0], .5) + bow, lerp(base, tip[1], .56)), tip, (lerp(x + u * r + w, tip[0], .5) + bow, lerp(base, tip[1], .4)), (x + u * r + w, base)]
    foot = [(x + math.cos(a) * r, y + math.sin(a) * r) for a in (math.radians(d) for d in range(20, -201, -20))]
    return c.plate(pts + foot, col, **dict(dict(bevel=r * .22, edge=0), **k))


def will_o_wisp(c, j):
    c.shadow = (0, 13)
    b = j.b * 2.2
    c.body(lean=j.lean, dx=j.dx, dy=j.up + b, pivot=(0, 24))
    for i in range(10):  # marsh mist under it
        c.smoke(-15 + i * 3.6 + math.sin(j.t * math.tau + i) * 2, -b * .5 + 1 + (i * 5) % 7, 4.4 + i % 3, "#5fae96", .17)
    x, y, big, tr = 0, 24, 1 + j.wind * .14 + j.hit * .08, j.trail
    # the fire: dark at its edge, white at its heart
    flame(c, x, y, 15 * big, [(-.8, -5, 21 * big), (-.42, -1, 31 * big), (.02, 5, 43 * big), (.46, 7, 33 * big), (.82, 9, 23 * big)], j.t, ramp("#0c4a48", "#13695e", "#1d8a72", "#2fae86", "#5ed6a4"), 0, tr)
    flame(c, x - .4, y - .8, 11.4 * big, [(-.66, -3, 17 * big), (-.1, 1, 29 * big), (.5, 5, 21 * big)], j.t, ramp("#2aa07c", "#3cc692", "#5ce8ac", "#96fcc8", "#ccffe4"), 1.4, tr * .8)
    flame(c, x - 1, y - 2, 7.6 * big, [(-.4, -1, 12 * big), (.3, 2, 17 * big)], j.t, ramp("#96fcc8", "#c4ffde", "#e8fff2", "#ffffff", "#ffffff"), 2.6, tr * .5)
    c.dots([(x + 5 + tr * .8, y + 40 * big), (x - 6, y + 29 * big)], "#a8ffd2", lit=True, over=False)
    # a face, or the holes where one would be
    dark = ramp("#06262a", "#06262a", "#0a3236", "#0a3236", "#0e3e40")
    c.plate([(x - 9.4, y + 5.6), (x - 4, y + 2.2), (x - 4.4, y - 1.6), (x - 8, y - .6)], dark, bevel=0, edge=0)
    c.plate([(x + 5.4, y + 6), (x - .4, y + 2.2), (x + .2, y - 1.6), (x + 4.6, y - .4)], dark, bevel=0, edge=0)
    c.dots([(x - 6, y + 1), (x + 2, y + 1)], "#ffffff", lit=True)
    k = j.jaw
    c.plate([(x - 9, y - 4), (x - 7, y - 5.4), (x - 5.4, y - 4), (x - 3.4, y - 5.6), (x - 1.4, y - 4), (x + .6, y - 5.4), (x + 3.4, y - 3.6), (x + 2, y - 7 - k), (x - .6, y - 7.4 - k * 1.8), (x - 2.6, y - 8.8 - k * 2.2), (x - 4.8, y - 7.4 - k * 1.8), (x - 7.4, y - 7 - k)], dark, bevel=0, edge=0)
    # hands of fire, one with the lantern it leads you off with
    for s, (a, l), k in ((11, j.far, dict(lift=-1)), (-12, j.arm, {})):
        e = polar(x + s, y, a, l * .55)
        h = polar(e[0], e[1], a + (18 if s < 0 else -18), l * .5)
        c.limb([(x + s, y, 3.4), e + (2.6,), h + (2.4,)], WISP, edge=0, **k)
        for d in (-34, 0, 34):
            c.limb([h + (1.4,), polar(h[0], h[1], a + d, 4.4) + (.5,)], WISP, edge=0, **k)
        if s < 0:
            sw = j.swing + j.b * 1.4
            q = (h[0] + math.sin(math.radians(sw)) * 5, h[1] - 5)
            c.curve([(h[0] - 1.4, h[1], .6), (q[0], q[1] + 3.6, .7), (h[0] + 1.4, h[1], .6)], IRON, edge=0)
            c.body(lean=j.lean, dx=j.dx, dy=j.up + b, pivot=(0, 24))
            T = lambda pts: turn(q, sw * .8, pts)
            c.plate(T([(-5, 0), (0, 4), (5, 0)]), IRON, bevel=1)
            c.plate(T([(-4, 0), (4, 0), (4.6, -10), (-4.6, -10)]), ramp("#1e7a5a", "#48dca0", "#a4ffce", "#ecfff4", "#ffffff"), bevel=2, edge=0)
            for u in (-4.2, 0, 4.2):
                c.limb([p + (.6,) for p in T([(u, 0), (u * 1.1, -10)])], IRON, edge=0)
            c.plate(T([(-5.6, -9.4), (5.6, -9.4), (4.8, -12), (-4.8, -12)]), IRON, bevel=.9)
            c.dots(T([(-2, -5), (2, -5)]), "#ffffff", lit=True)
    for i in range(9):
        yy = (i * 13 + j.t * 52) % 62
        c.spark(math.sin(i * 2.4 + yy * .11) * (18 - yy * .1) + 3, yy + 4, ("#9ff6c8", "#e4fff0")[i % 2], .85 * (1 - yy / 74))
    if j.hit > .8:
        for i in range(18):
            c.spark(-22 - (i * 7) % 22, 14 + (i * 11) % 30, ("#9ff6c8", "#ffffff", "#48dca0")[i % 3], .9)
        for r in (22, 26, 30):
            swoosh(c, (0, 30), r, 132, 214, "#a8ffd2", width=2)


Creature("will_o_wisp", will_o_wisp, dict(lean=0, dx=0, up=0, trail=0, arm=(196, 13), far=(-14, 11), swing=0, jaw=0),
         dict(lean=-8, dx=4, up=4, trail=-6, arm=(142, 15), far=(30, 13), swing=24, jaw=1), dict(lean=8, dx=-10, up=-1, trail=13, arm=(184, 18), far=(160, 8), swing=-38, jaw=2),
         dict(lean=-9, dx=5, up=1, trail=-7, arm=(220, 11), far=(20, 13), swing=30, jaw=1.6), face=(-19, 9), rim="#b8ffe0", rim_amount=.2, wide=32, scale=.96, death="fade")

EMBER = ramp("#4c1420", "#8c2024", "#cc3a26", "#f0702c", "#ffb45a")
FIRE = ramp("#a02c1c", "#e05a1c", "#ff9a2c", "#ffce58", "#fff4b4")
GILT = ramp("#6e3a14", "#b06a1c", "#e6a430", "#ffd668", "#fff6bc")


def fire_wing(c, s, up, fore, fan, far=False):
    """The harpy's wing on fire: ember coverts, flight feathers that burn yellow to their tips."""
    w = feather_wing(c, s, up, fore, fan, EMBER, FIRE, l1=14, l2=15, r=3, far=far, tips=GILT)
    return w


def phoenix(c, j):
    c.shadow = (4, 24)
    b = j.b * 1.2
    f = j.flap + j.b * 6
    c.body(lean=j.lean, dx=j.dx, dy=j.up + b * .4, pivot=(4, 12))
    fan = lambda o: [(o + f * .9, 27), (o - 15 + f * .85, 30), (o - 30 + f * .8, 30), (o - 45 + f * .7, 27), (o - 59 + f * .55, 23), (o - 72 + f * .4, 18)]
    fire_wing(c, (4, 34 + b), 76 + f * .5, 56 + f * .8, fan(48), far=True)
    # the train of its tail: long burning plumes, an eye at each end
    for i, (d, l) in enumerate(((-6, 38), (-20, 42), (-33, 38), (-45, 30))):
        w = math.sin(j.t * math.tau + i * 1.3) * 2.4 + j.tail
        a, m, t = (12, 22), polar(12, 22, d + 14, l * .5), polar(12, 22, d, l)
        t = (t[0], max(2.6, t[1] + w))
        c.curve([a + (3.4,), m + (2.4,), t + (1.2,)], EMBER if i % 2 else FIRE, lift=-(i % 2))
        c.ball(t[0], t[1], 3.4, 2.7, FIRE, deg=d)
        c.ball(t[0] + .4, t[1], 1.6, col=ramp("#3a1040", "#7a2a6a", "#d85a9a", "#ffa8c8", "#ffffff"), edge=0)
        c.limb([polar(t[0], t[1], d + 24, 2) + (1.1,), polar(t[0], t[1], d + 30, 7) + (.4,)], GILT, edge=0)
        c.limb([polar(t[0], t[1], d - 24, 2) + (1.1,), polar(t[0], t[1], d - 24, 6) + (.4,)], GILT, edge=0)
    # legs
    g = j.grab
    for hx, o, k in ((9, 5, dict(lift=-1)), (2, 0, {})):
        knee, foot = (hx + .6 - g * 8, 11 + g * 5), (hx - 1.6 + o * .3 - g * 17, 1.4 + g * 8)
        c.limb([(hx, 21, 5.6), knee + (3,)], EMBER, tex=.2, cell=2, **k)
        c.limb([knee + (1.7,), foot + (1.5,)], GILT, **k)
        if g > .3:
            bird_foot(c, foot[0], foot[1], GILT, g, **k)
        else:
            talon(c, foot[0], foot[1] - 1.4, GILT, claw=HOOKS, **k)
    # body and neck
    hx, hy, k = -12 + j.head[0], 52 + b + j.head[1], j.jaw
    m = c.curve([(14, 24, 7), (6, 27 + b, 10.6), (-2, 31 + b, 9.6), (-5 + j.head[0] * .2, 39 + b + j.head[1] * .3, 6.8), (hx + 3, hy - 3, 4.8)], EMBER)
    patch(c, m, [(-20, 60), (hx + 1, hy + 2), (hx + 1.4, hy - 6), (-6 + j.head[0] * .2, 38 + b), (-5, 30 + b), (1, 22 + b), (6, 16), (-16, 14)], FIRE)
    for x, y in ((-6, 36), (-2, 38), (-6, 31), (-1.6, 33), (2.6, 34), (-4, 26), (.6, 28), (5, 29.6), (3, 23), (8, 24.6), (13, 26)):
        c.carve([(x - 1.8, y + .9 + b), (x, y - .9 + b), (x + 1.8, y + .9 + b)], 1)
    c.shine(-4, 32 + b, 13, "#ffd070", .3 + j.wind * .3)
    # crest of fire
    for i, (d, l) in enumerate(((118, 11), (96, 15), (74, 17), (52, 16), (30, 13), (8, 10))):
        d += math.sin(j.t * math.tau + i * 1.6) * 5
        s = polar(hx + 1, hy + 1, d, 3.6)
        c.limb([s + (2.3,), polar(s[0], s[1], d - 4, l * .55) + (1.9,), polar(s[0], s[1], d - 12, l) + (.5,)], FIRE if i % 2 else EMBER, edge=1, lift=-(i % 2 == 0))
        c.limb([s + (1.2,), polar(s[0], s[1], d - 6, l * .6) + (.7,)], GILT, edge=0)
    c.ball(hx, hy, 6, 5.6, EMBER)
    patch(c, c.on, [(hx - 7, hy - 1), (hx - 1, hy - .6), (hx + 2, hy - 4), (hx - 1, hy - 7), (hx - 7, hy - 6)], FIRE)
    if k > .6:
        c.plate([(hx - 3.4, hy - 1.6), (hx - 9.6, hy - 3.4 - k), (hx - 3, hy - 4 - k * .4)], GILT, bevel=.7, lift=-1)
    c.plate([(hx - 3.6, hy + 2.6), (hx - 8, hy + 2), (hx - 12, hy - 1), (hx - 12, hy - 4), (hx - 9.4, hy - 2), (hx - 3.6, hy - 1.8)], GILT, bevel=1)
    c.dots([(hx - 3, hy + 1.4), (hx - 2, hy + 1.4), (hx - 3, hy + .6), (hx - 2, hy + .6)], "#fff6c0", lit=True)
    c.dot(hx - 2.6, hy + 1, "#4a1020")
    c.line([(hx - 4.4, hy + 3.4), (hx + .8, hy + 2.6)], "#3a0c18")
    fire_wing(c, (3, 34 + b), 46 + f * .5, 34 + f * .9, fan(26))
    for i in range(12):  # embers rising
        y = (i * 11 + j.t * 60) % 66
        c.spark(6 + math.sin(i * 2.1 + y * .1) * (24 - y * .1), y + 2, ("#ffd45a", "#ff8a2a", "#fff0b0")[i % 3], .95 * (1 - y / 78))
    if j.hit > .8:
        for r in (22, 27, 32):
            swoosh(c, (0, 28), r, 138, 220, "#ffd870", width=3)
        for i in range(14):
            c.spark(-24 - (i * 7) % 22, 8 + (i * 11) % 32, ("#ffd45a", "#ff8a2a", "#fff6c0")[i % 3], .95)


Creature("phoenix", phoenix, dict(lean=0, dx=0, up=0, flap=0, tail=0, grab=0, head=(0, 0), jaw=0),
         dict(lean=-13, dx=5, up=6, flap=26, tail=-3, grab=.4, head=(5, 2), jaw=2), dict(lean=6, dx=-12, up=4, flap=-40, tail=7, grab=1, head=(-6, -8), jaw=2.6),
         dict(lean=-12, dx=6, up=1, flap=14, tail=-3, grab=0, head=(6, 0), jaw=2.6), face=(-29, 37), rim="#fff0a0", rim_amount=.4, wide=56, scale=.80, death="slump",
         limp=dict(lean=2, dx=0, up=-4, flap=-56, tail=-6, grab=0, head=(-5, -26), jaw=1))
