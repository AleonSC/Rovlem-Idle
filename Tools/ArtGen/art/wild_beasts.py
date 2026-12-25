"""Hunter's beasts (ContentDb.HunterSkill; mockups/hunter), drawn with the enemies' kit (art/beasts/clay.py): each faces left.

  picture(id, scale)  one standing, trimmed (its bottom row is FOOT px under the ground line): the node's card
  Look(id, scale)     one frame for the hunting scene (hunt_poses.py): step (0-1) through a walk, bow (degrees the head goes
                      down), breath (-1..1), and lean, hop: caught
A new beast: a draw function here, its row in BEASTS (id without "beast_", its neck: where its head bows from)."""
import math

from .beasts.clay import CX, GROUND, Clay, ramp

FOOT = 4
BONE = ramp("#4a3a3c", "#857061", "#bfa988", "#e4d5b2", "#fbf4dc")
INK = "#17101a"
HOOF = ramp("#1c1618")


def stride(c, k, r=2.4):
    """How far foot k (0, 1: near front and back; 2, 3: far) is from under its leg at this step of a walk, and off the ground."""
    if c.step is None:
        return 0, 0
    a = math.tau * (c.step + (0, .5, .5, 0)[k])  # a trot: the legs move in crossed pairs
    return -r * math.sin(a), max(0, 1.7 * math.cos(a))


def legs(c, xs, top, r, col, foot=None, far=False, bend=1.2, wide=1.5):
    """Legs at x (knee bent a little back), from y top to the ground."""
    for k, x in enumerate(xs):
        dx, up = stride(c, k + 2 * far)
        c.limb([(x, top, r), (x + bend + dx * .4, top * .48 + up * .5, r * .66), (x + dx, 1.4 + up, r * .55)], col, lift=-1 if far else 0)
        c.limb([(x + .3 + dx, 1 + up, wide * .75), (x - wide * .8 + dx, .8 + up, wide * .6)], foot or col, lift=-1 if far else 0)


def eye(c, x, y, col=INK):
    c.dot(x, y, col)
    c.dot(x, y + 1, "#efe3cc")


def pigeon(c):
    g, d = ramp("#262a3a", "#4c566c", "#7d8aa0", "#aab6c6", "#dbe4ea"), ramp("#1e2030", "#343c52", "#55607a", "#7a869e", "#a4b0c4")
    c.shadow = (2, 9)
    for k, x in enumerate((0, 3)):
        dx, up = stride(c, k)
        c.line([(x, 5), (x + dx, up), (x + dx - 2, up)], "#d8705a", over=False)
    c.plate([(8, 10), (17, 8), (17, 11), (9, 14)], d, bevel=.6)
    c.curve([(-4, 13, 4), (2, 10, 5.4), (9, 10.4, 3)], g)
    c.plate([(0, 14), (8, 13), (14, 9.4), (6, 7), (0, 8.6)], d, bevel=1.2, lift=1)
    c.line([(4, 12), (7, 8)], "#262a3a")
    c.line([(7, 12), (10, 9)], "#262a3a")
    c.limb([(-4, 13, 3.4), (-6, 18, 2.6)], ramp("#1c3430", "#2c5c50", "#4a8a74", "#8a7cb4", "#c4a8dc"))
    c.ball(-6.4, 20, 3, 2.8, g)
    c.limb([(-9, 19.6, 1), (-11.4, 19, .5)], ramp("#d8a05a"), edge=0)
    eye(c, -7.4, 20.4, "#d0502e")


def hare(c):
    f = ramp("#3a241c", "#6c4a34", "#a07850", "#c8a278", "#ead0a8")
    w = ramp("#8a7a6c", "#b8a898", "#dccfc0", "#f0e8dc", "#fffaf0")
    c.shadow = (1, 12)
    c.ball(13, 8, 2.6, 2.6, w)
    c.limb([(8, 9, 5), (10, 3, 2.4), (5, 1.2, 1.4)], f, lift=-1)
    c.curve([(-6, 11, 4), (0, 11, 5.4), (7, 9.4, 6)], f, tex=.16, cell=2)
    c.limb([(-6, 9, 2.4), (-7.6, 4, 1.4), (-9, 1, 1.2)], f)
    c.limb([(-3, 8, 2.2), (-3.6, 4, 1.4), (-5, 1, 1.2)], f, lift=1)
    c.ball(7.4, 7, 5, 4.6, f)
    c.limb([(8, 3, 1.8), (2, 1.3, 1.5)], f, lift=1)
    c.curve([(-7, 7.6, 1.6), (0, 6.2, 1.4), (4, 5.4, .8)], w, edge=0)
    for dx, l in ((2.6, -1), (0, 0)):
        c.plate([(-9 + dx, 18), (-9.6 + dx, 24), (-7 + dx, 31), (-4.6 + dx, 29.6), (-5 + dx, 23), (-6 + dx, 18)], f, bevel=1, lift=l)
    c.line([(-7.4, 21), (-6.4, 28)], "#d89a8c")
    c.dots([(-6.6, 30), (-5.8, 30), (-4, 30)], "#2c1a16")
    c.ball(-9, 16, 4.4, 4, f)
    c.ball(-11.4, 14.4, 2.2, 1.8, w, edge=0)
    c.dot(-13, 15.6, "#c86a68")
    eye(c, -10, 17)


def fox(c):
    r = ramp("#4a1c18", "#8a3520", "#cc5c28", "#ec8c3c", "#ffc478")
    w = ramp("#8a7468", "#c0ac9c", "#e8dccc", "#fbf4e8", "#ffffff")
    k = ramp("#141016", "#231a20", "#38282c", "#54403e", "#705a54")
    c.shadow = (4, 18)
    c.curve([(14, 13, 2.4), (20, 10, 4), (26, 12, 4.4), (31, 17, 1.4)], r, tex=.2, cell=2)
    c.curve([(27, 13, 3.6), (30, 16, 2), (31.6, 18, .8)], w, tex=.14, cell=2, edge=0)
    legs(c, (-5, 11), 10, 2, k, far=True)
    c.curve([(-7, 14, 4.8), (2, 13, 4.4), (12, 13.4, 5)], r, tex=.14, cell=2)
    c.curve([(-8, 10.6, 2.2), (0, 9.8, 1.6), (6, 10, 1)], w, edge=0)
    legs(c, (-8, 14), 10.4, 2.3, r, foot=k)
    for x in (-8, 14):
        c.limb([(x + 1, 5, 1.6), (x, 1.4, 1.4)], k, edge=0)
    c.limb([(-8, 16, 4.2), (-13, 20, 3.4)], r)
    c.limb([(-11, 14.6, 2.4), (-13.4, 17, 2)], w, edge=0)
    c.plate([(-12, 23), (-10.4, 29.4), (-8, 22)], k, bevel=.6, lift=-1)
    c.ball(-14, 20.6, 4.4, 3.8, r)
    c.limb([(-16, 19.4, 2.6), (-22, 18, 1)], r, edge=0)
    c.limb([(-14, 18, 1.8), (-20.6, 17, .7)], w, edge=0)
    c.plate([(-17.4, 23), (-16.4, 30), (-12.6, 23.4)], r, bevel=.8)
    c.dots([(-16.4, 29), (-16.2, 28)], "#231a20")
    c.dots([(-23, 18.4), (-22.4, 17.8)], INK)
    eye(c, -16, 21)


def boar(c):
    f = ramp("#1e1418", "#3c2a28", "#624636", "#86644a", "#ae8a66")
    m = ramp("#140e14", "#281c20", "#40302e", "#5e483e", "#806650")
    c.shadow = (2, 19)
    c.line([(17, 17), (21, 14), (20, 10)], "#3c2a28", over=False)
    c.dots([(20, 9), (21, 9), (20, 8)], "#140e14", over=False)
    legs(c, (-6, 10), 9, 2.6, m, foot=HOOF, far=True)
    c.curve([(-8, 16, 8), (2, 15, 7.4), (12, 13.6, 6)], f, tex=.3, cell=2)
    c.plate([(-14, 22), (-12, 28), (-9, 25), (-7, 29), (-4, 25.6), (-2, 28), (1, 24), (4, 26), (7, 21), (12, 21), (8, 18), (-10, 19)], m, bevel=1, tex=.3, cell=2)
    legs(c, (-10, 13), 9.4, 3, f, foot=HOOF)
    c.limb([(-10, 15, 7), (-17, 11.6, 4.6), (-22.6, 9, 2.6)], f, tex=.2, cell=2)
    c.ball(-24.4, 9, 1.6, 2.6, ramp("#8a5a54"), edge=0)
    c.dot(-25.4, 9, "#2a1416")
    c.plate([(-13, 18), (-10, 24), (-8.6, 17)], m, bevel=.7)
    c.curve([(-20.6, 7.4, 1.1), (-23, 9, 1), (-22.8, 12.6, .5)], BONE, edge=0, lift=1)
    eye(c, -17.6, 13.4, "#c8482c")


def ram(c):
    w = ramp("#5c5058", "#948484", "#c8b8a6", "#e8dcc8", "#fffaf0")
    f = ramp("#2a2024", "#4c3c3a", "#77604e", "#9a8068", "#bfa386")
    h = ramp("#33241e", "#6a4e36", "#a07c50", "#cca670", "#f0d49c")
    c.shadow = (2, 17)
    legs(c, (-4, 9), 11, 2, f, foot=HOOF, far=True)
    c.ball(16, 18, 2.4, 2, w)
    c.curve([(-6, 18, 7), (3, 17.4, 7), (10, 17, 6.6)], w, tex=.34, cell=3)
    for x, y in ((-4, 14), (1, 19), (5, 14), (9, 19), (-1, 23)):
        c.carve([(x - 1.6, y), (x, y - 1.4), (x + 1.8, y - .4)], 1)
    legs(c, (-7, 12), 11.4, 2.3, f, foot=HOOF)
    c.limb([(-8, 20, 5.6), (-12, 24, 4)], w, tex=.3, cell=2)
    c.ball(-14, 25, 4, 3.8, f)
    c.limb([(-16, 24, 3), (-20.6, 20.6, 1.9)], f, edge=0)
    c.dots([(-22, 20.4), (-21.6, 21.4)], INK)
    c.curve([(-13, 28.6, 2.6), (-8, 30.4, 2.8), (-4.6, 26, 2.6), (-7, 21.6, 2.1), (-11.4, 21.4, 1.5), (-12.6, 24, .8)], h)
    for p in (((-10, 32), (-9.4, 28)), ((-6, 31), (-7, 27.6)), ((-3, 27), (-6.4, 26)), ((-4, 22), (-7, 24)), ((-9, 19.6), (-9, 23))):
        c.carve(list(p), 1)
    eye(c, -16.4, 25.4, "#d8a040")


def crocodile(c):
    g = ramp("#16241c", "#2c4630", "#4c7044", "#769a5a", "#aac47e")
    b = ramp("#6a5c40", "#988a5c", "#c8ba80", "#e4d8a4", "#fbf4cc")
    c.shadow = (4, 30)
    c.curve([(12, 8, 5), (22, 6.4, 3.8), (31, 4, 2.4), (39, 5.6, .8)], g, tex=.12, cell=2)
    legs(c, (-5, 15), 6, 2.4, g, far=True, bend=2)
    c.curve([(-9, 8, 4.6), (2, 8.6, 6), (13, 8, 5)], g, tex=.12, cell=2)
    c.curve([(-9, 4.6, 1.8), (2, 4, 2.2), (13, 4.4, 1.6)], b, edge=0)
    for i, x in enumerate((-6, -2, 2, 6, 10, 14, 18, 22, 26, 30)):
        t = [13, 14.4, 14.8, 14.4, 13.4, 12, 10.6, 9.4, 7.6, 6.4][i]
        c.plate([(x - 1.6, t - 1), (x + .8, t + 2), (x + 2, t - 1.2)], g, bevel=.4, lift=1)
    for x, y in ((-3, 10), (1, 8), (5, 10), (9, 8), (-6, 8), (13, 9)):
        c.carve([(x - 1, y), (x + 1, y)], 1)
    legs(c, (-9, 11), 6.4, 2.8, g, bend=2.4, wide=2)
    c.limb([(-10, 8.4, 4.6), (-16, 8.6, 4)], g)
    c.limb([(-15, 5.2, 2.2), (-31, 4, 1.4)], b)
    c.limb([(-15, 9, 3.6), (-22, 8, 2.4), (-31.6, 7.6, 1.7)], g, edge=0)
    c.ball(-17, 11.6, 2.4, 2, g)
    c.ball(-31.4, 9, 1.4, 1.1, g, edge=0)
    c.line([(-32, 6), (-24, 5.8), (-16, 6.4)], "#16241c")
    for x in (-31, -28.4, -25.6, -22.6, -19.6):
        c.dot(x, 5.4, "#fbf4dc")
        c.dot(x + 1, 6.4, "#fbf4dc")
    c.dots([(-18, 12), (-17, 12)], "#ffd24a")
    c.dot(-17.4, 12, INK)


def beaver(c):
    f = ramp("#2a1612", "#553020", "#84502e", "#ac7644", "#d2a06c")
    t = ramp("#1a161c", "#322a30", "#4e4246", "#6c5e5e", "#8c7e7a")
    c.shadow = (4, 16)
    c.plate([(10, 5), (16, 7.6), (24, 6.6), (27, 3.4), (24, .8), (16, .6), (10, 2)], t, bevel=1.4)
    for x in (14, 17, 20, 23):
        c.carve([(x, 6.6), (x + 1, 1.4)], 1)
    c.carve([(12, 4), (25, 3.8)], 1)
    c.curve([(-4, 13, 5.6), (3, 11, 7.6), (9, 8, 6)], f, tex=.24, cell=2)
    c.limb([(8, 4, 2.4), (3, 1.4, 1.9)], t)
    c.ball(-5, 18, 5.2, 4.8, f, tex=.14, cell=2)
    c.ball(-9.6, 16.2, 3, 2.6, ramp("#4a2c20", "#7c5438", "#b08458", "#d0a67c", "#ecd0a8"), edge=0)
    c.ball(-3, 22.4, 1.6, 1.6, f, lift=-1)
    c.dots([(-12.6, 17.4), (-11.6, 17.8), (-12.6, 16.4)], INK)
    c.limb([(-10.6, 13.4, 1), (-10.6, 11.6, .9)], ramp("#e8a040"), edge=0, lift=1)
    c.limb([(-3, 12, 2), (-8, 9.4, 1.4)], f, lift=1)
    # a stick to gnaw
    c.limb([(-15, 7.6, 1.3), (-3, 10.4, 1.3)], ramp("#3a2418", "#6a4428", "#96683c", "#c0905a", "#e4bc84"))
    c.dots([(-16, 7.4), (-16, 8.2)], "#f0d8a0")
    eye(c, -7.4, 19.4)


def deer(c):
    f = ramp("#33201c", "#644234", "#966a48", "#be9266", "#e4c090")
    w = ramp("#8a7a6c", "#b8a898", "#dccfc0", "#f0e8dc", "#fffaf0")
    c.shadow = (2, 15)
    legs(c, (-3, 9), 15, 1.8, f, foot=HOOF, far=True, wide=1.2)
    c.ball(14, 20, 1.8, 2.6, w)
    c.curve([(-6, 20, 5), (3, 19, 4.8), (10, 20.4, 5.2)], f, tex=.1, cell=2)
    c.curve([(-4, 15.6, 1.4), (4, 15, 1.6), (9, 16, 1)], w, edge=0)
    legs(c, (-6, 12), 16, 2.1, f, foot=HOOF, wide=1.2)
    for x, y in ((-2, 22), (2, 20), (5, 22.6), (8, 20.6), (0, 18.6), (11, 23)):
        c.dot(x, y, "#f0e0bc")
    c.limb([(-7, 22, 4), (-11, 29, 2.8)], f)
    c.limb([(-10, 21, 1.6), (-12.8, 27, 1.2)], w, edge=0)
    c.plate([(-9.6, 32), (-4.6, 36.4), (-5.8, 31)], f, bevel=.7, lift=-1)
    c.ball(-12, 31.4, 3.4, 3.2, f)
    c.limb([(-14, 30.6, 2.2), (-18.6, 28.6, 1.3)], f, edge=0)
    c.dots([(-20, 28.8), (-19.6, 29.6)], INK)
    c.plate([(-12.6, 33.6), (-9.4, 39.4), (-9, 33)], f, bevel=.7)
    c.limb([(-17, 27.4, .9), (-17.6, 23.4, .5)], BONE, edge=0, lift=1)  # a musk deer's tusk
    c.curve([(-12.8, 34, 1), (-14.4, 39, .9), (-13, 43, .6)], BONE)
    c.limb([(-14, 38, .8), (-17, 41, .5)], BONE, edge=0)
    eye(c, -13.4, 32)


def wolf(c):
    f = ramp("#1c1c28", "#363a4c", "#5c6478", "#8890a0", "#bcc4cc")
    m = ramp("#12121c", "#242636", "#3c4256", "#5c6478", "#808a9c")
    c.shadow = (3, 20)
    c.curve([(15, 18, 2.4), (21, 15, 3.8), (26, 10, 3), (28, 6, .8)], m, tex=.3, cell=2)
    legs(c, (-5, 12), 12, 2.4, m, far=True, bend=2, wide=2)
    c.curve([(-8, 18.6, 7), (2, 18, 5.6), (13, 18, 5.4)], f, tex=.2, cell=2)
    c.plate([(-14, 26), (-10, 29), (-7, 26.4), (-4, 28), (0, 24.6), (3, 25.8), (7, 22.6), (13, 23.6), (15, 20), (4, 21), (-8, 21)], m, bevel=1, tex=.34, cell=2)
    c.curve([(-8, 12.6, 1.8), (2, 13, 1.4), (8, 14, .9)], ramp("#6a6a74", "#94949a", "#c0c0c0", "#dedcd6", "#f8f4ea"), edge=0)
    legs(c, (-9, 15), 13, 2.8, f, bend=2, wide=2.2)
    c.limb([(-9, 21, 6), (-15, 24, 4.4)], f, tex=.24, cell=2)
    c.plate([(-12, 27), (-9.4, 34), (-7, 26)], m, bevel=.8, lift=-1)
    c.ball(-16, 25, 4.8, 4.4, f)
    c.limb([(-18, 21, 1.8), (-25, 19.6, .9)], f, lift=-1)
    c.limb([(-18, 24, 3.2), (-26.4, 22.4, 1.5)], f, edge=0)
    c.line([(-27, 20.8), (-19, 21.4)], INK)
    for x in (-25.6, -23, -20.6):
        c.dot(x, 20.4, "#fbf4dc")
    c.dots([(-28, 23), (-27, 23.6), (-28, 22)], INK)
    c.plate([(-19, 28), (-17.6, 35.4), (-13.4, 28.4)], f, bevel=.9)
    c.dots([(-19, 25.4), (-18, 26)], "#ffcf4a")


def bear(c):
    f = ramp("#1e120e", "#40281e", "#684430", "#8e6444", "#b88c64")
    n = ramp("#4a3020", "#7a5638", "#a88256", "#c8a478", "#e8caa0")
    c.shadow = (3, 25)
    legs(c, (-7, 14), 11, 4, f, far=True, bend=1, wide=3)
    c.ball(23, 19, 2.6, 2.4, f)
    c.curve([(-10, 21, 10), (0, 20, 9.6), (13, 19, 9.6)], f, tex=.28, cell=3)
    c.ball(-7, 27, 6.4, 5.4, f, tex=.24, cell=3, edge=0)
    c.carve([(-2, 27), (0, 21), (-3, 15)], 1)
    c.carve([(8, 25), (6, 18), (9, 13)], 1)
    legs(c, (-12, 17), 12, 4.8, f, bend=1, wide=3.2)
    for x in (-12, 17):
        for q in (-4.4, -2.6, -.8):
            c.dot(x + q, .6, "#e8d8b0")
    c.limb([(-11, 23, 8), (-18, 24, 6)], f, tex=.22, cell=2)
    c.ball(-14, 31, 2.6, 2.6, f, lift=-1)
    c.ball(-20, 25, 6.6, 6.2, f, tex=.12, cell=2)
    c.ball(-19.6, 31.4, 2.6, 2.4, f)
    c.ball(-19.8, 31.2, 1.2, 1.1, n, edge=0)
    c.limb([(-23, 23.4, 3.6), (-28, 22.4, 2.5)], n, edge=0)
    c.dots([(-31, 23.6), (-30, 24.4), (-30, 23.4), (-31, 24.2)], INK)
    c.line([(-29.6, 20.6), (-25, 20.6)], "#2a1814")
    eye(c, -24, 27)


def leopard(c):
    w = ramp("#4a5068", "#8088a0", "#b8c0d0", "#dce4ec", "#ffffff")
    s = "#4c5268"
    c.shadow = (4, 22)
    c.curve([(15, 16, 2.6), (22, 13, 2.8), (29, 14, 3), (34, 21, 3), (33, 27, 2)], w, tex=.1, cell=2)
    for x, y in ((21, 14), (25, 12.6), (29, 14.6), (33, 18), (35, 22), (33, 27)):
        c.dots([(x, y), (x + 1, y), (x, y + 1)], s)
    legs(c, (-5, 12), 11, 2.4, w, far=True, bend=1.6, wide=2)
    c.curve([(-8, 16, 5.8), (2, 15, 5.2), (13, 15.6, 5.8)], w, tex=.08, cell=2)
    for x, y in ((-7, 18.6), (-3, 17), (1, 18.6), (5, 16.6), (9, 19), (13, 17), (-5, 14), (0, 13.6), (4, 13), (9, 14), (14, 13)):
        c.dots([(x, y), (x + 1, y + 1), (x + 2, y), (x + 1, y - 1)], s)
        c.dot(x + 1, y, "#9098ac")
    legs(c, (-9, 15), 11.4, 2.8, w, bend=1.6, wide=2.2)
    for x, y in ((-9, 8), (-8, 5), (15, 8), (16, 5)):
        c.dot(x, y, s)
    c.limb([(-9, 18, 4.8), (-14, 20, 4)], w)
    c.ball(-11.6, 25, 1.9, 1.9, w, lift=-1)
    c.ball(-15.4, 21, 5, 4.6, w)
    c.ball(-15.6, 25.6, 1.9, 1.8, w)
    c.ball(-19, 19.4, 2.5, 2, w, edge=0, lift=1)
    c.dots([(-21, 20.4), (-20.6, 21)], "#c87a80")
    c.line([(-20.6, 18.4), (-18, 18.2)], s)
    c.dots([(-14, 23), (-12, 21), (-13, 18.6), (-16, 24.4)], s)
    eye(c, -17.4, 22, "#3a8ac0")


def sabrecat(c):
    f = ramp("#3a1c12", "#74401e", "#b4742e", "#dca458", "#f8d89a")
    st = "#5a2e18"
    c.shadow = (3, 23)
    c.curve([(17, 19, 2), (22, 20, 1.8), (25, 24, 1.8)], f)
    legs(c, (-6, 13), 13, 3, f, far=True, bend=1.6, wide=2.4)
    c.curve([(-9, 20, 8), (2, 18.6, 6.4), (14, 18, 6)], f, tex=.12, cell=2)
    for x in (-5, -1, 3, 7, 11, 15):
        c.line([(x, 26 - abs(x + 5) * .1), (x + 1.4, 22), (x + .6, 19)], st)
    c.curve([(-8, 13, 1.8), (2, 13, 1.4), (9, 13, .9)], ramp("#8a7460", "#b89c80", "#e0c8a8", "#f4e4cc", "#fffaf0"), edge=0)
    legs(c, (-10, 16), 14, 3.6, f, bend=1.6, wide=2.6)
    c.limb([(-10, 22, 6.8), (-16, 25, 5)], f, tex=.16, cell=2)
    c.ball(-13, 31, 2, 2, f, lift=-1)
    c.ball(-18, 26, 5.6, 5.2, f)
    c.ball(-17.6, 31.4, 2, 1.9, f)
    c.limb([(-20, 25, 3.4), (-24.4, 24, 2.6)], f, edge=0, lift=1)
    c.limb([(-19, 20, 1.6), (-23, 19, 1.2)], f, lift=-1)
    c.dots([(-27, 25.4), (-26.4, 26)], INK)
    c.line([(-26, 21.8), (-20, 22)], "#3a1c12")
    for x in (-25, -21.4):
        c.limb([(x, 22, 1.1), (x + .8, 15, .4)], BONE, edge=0, lift=1)
    c.dots([(-15, 29), (-14, 26), (-15, 23)], st)
    eye(c, -21, 27.6, "#ffd24a")


def stag(c):
    f = ramp("#6a7090", "#a0a8c4", "#d0d8e8", "#ecf2fa", "#ffffff")
    h = ramp("#6a4a1c", "#a87c2c", "#e0b448", "#ffe08a", "#fffbe0")
    c.shadow = (3, 19)
    legs(c, (-4, 12), 18, 2.2, f, foot=HOOF, far=True, wide=1.5)
    c.ball(18, 25, 2, 3, f, lift=1)
    c.curve([(-8, 24, 6.6), (3, 23, 6), (13, 24, 6.2)], f, tex=.06, cell=2)
    legs(c, (-8, 15), 19, 2.7, f, foot=HOOF, wide=1.5)
    c.limb([(-9, 27, 5.8), (-14, 36, 3.8)], f, tex=.16, cell=2)
    c.plate([(-15, 32), (-17, 26), (-14, 22), (-11, 19.6), (-8, 24), (-9, 32)], f, bevel=1.4, tex=.24, cell=2, lift=1)
    # antlers
    for m, l in ((1, -1), (-1, 0)):  # one beam back, one forward
        at = lambda x, y: (-14 + m * x, y)
        c.curve([at(0, 41) + (1.4,), at(7, 45) + (1.3,), at(10, 52) + (1.1,), at(6, 59) + (.5,)], h, lift=l)
        for p, q in (((4, 43), (5, 50)), ((9, 48), (15, 51)), ((10, 52), (15, 58)), ((9, 55), (4, 53))):
            c.limb([at(*p) + (.95,), at(*q) + (.45,)], h, lift=l, edge=0)
    c.plate([(-12, 39), (-6, 42), (-8, 37.4)], f, bevel=.7, lift=-1)
    c.ball(-15, 38, 4, 3.8, f)
    c.limb([(-17, 37, 2.8), (-23, 34.4, 1.7)], f, edge=0)
    c.dots([(-25, 34.6), (-24.4, 35.4)], "#3a3448")
    eye(c, -17, 39, "#4a7ac8")


def badger(c):
    g = ramp("#24242c", "#4a4c56", "#7a7c84", "#a8a8a8", "#d4d2ca")
    k = ramp("#120e12", "#221c20", "#383036", "#544a4e", "#706468")
    w = ramp("#8a8480", "#bcb6b0", "#e4e0d8", "#f8f6f0", "#ffffff")
    c.shadow = (3, 18)
    c.limb([(16, 10, 2.6), (22, 8, 1.4)], g, tex=.3, cell=2)
    legs(c, (-6, 10), 7, 2.6, k, far=True, wide=2.2)
    c.curve([(-8, 10, 5.4), (2, 10.6, 7), (13, 9.6, 5.8)], g, tex=.36, cell=2)
    c.curve([(-8, 5.6, 1.9), (2, 4.8, 2.2), (12, 5.4, 1.7)], k, edge=0)
    for x, y in ((-3, 14.6), (1, 12.6), (5, 15), (8, 12), (12, 13.4), (-1, 10.4), (4, 9.6), (10, 9)):
        c.carve([(x - 1.2, y), (x + 1.6, y - .8)], 1)
    legs(c, (-10, 12), 7, 3, k, wide=2.6)
    for x in (-10, 12):
        for q in (-4, -2.4):
            c.dot(x + q, .8, "#e8dcc0")
    c.limb([(-9, 11, 5), (-15, 11, 4.4)], w)
    c.limb([(-15, 10.6, 4), (-22, 8, 2), (-24.4, 7.4, 1.5)], w, edge=0)
    c.limb([(-12, 14, 1.4), (-17, 12.4, 1.3), (-22, 9, .9)], k, edge=0, lift=1)  # the stripe through its eye
    c.limb([(-12, 8, 1.7), (-17, 7, 1.2)], k, edge=0)
    c.ball(-11.6, 15.6, 1.9, 1.8, k)
    c.dot(-12, 16.4, "#f8f6f0")
    c.ball(-25.2, 8, 1.4, 1.3, k, edge=0)
    c.line([(-24, 5.8), (-19, 6.2)], "#4a3a3c")
    c.dot(-17.4, 13, "#ffffff")


def adder(c):
    b = ramp("#22301c", "#46582e", "#748446", "#a0ac64", "#ccd496")
    z = "#2a2018"
    y_ = ramp("#6a5a34", "#9c8850", "#ccb878", "#e8dca4", "#fff8d4")
    c.shadow = (4, 20)
    c.curve([(14, 4, 2.6), (22, 3, 2.2), (28, 5, 1.6), (30, 9, .7)], b, tex=.1, cell=2)
    c.curve([(-10, 3.6, 3), (2, 2.8, 3.4), (14, 3.2, 3.2), (19, 6, 3), (14, 9, 3), (4, 8.4, 3.2)], b, tex=.1, cell=2)
    c.curve([(6, 9, 3.2), (-6, 8, 3.4), (-12, 9, 3.3), (-10, 13, 3.2), (0, 14, 3.2), (8, 13.4, 3)], b, tex=.1, cell=2)
    for pts in ([(-8, 5), (-5, 3), (-2, 5), (1, 3), (4, 5), (7, 3), (10, 5), (13, 3), (16, 6), (18, 5)], [(-12, 11), (-9, 8.6), (-6, 10), (-3, 7.6), (0, 9.6), (3, 7.8), (6, 10), (9, 8)],
                [(-10, 14.6), (-7, 13), (-4, 15.4), (-1, 13), (2, 15.2), (5, 13)], [(20, 4), (23, 2.6), (26, 5)]):  # its zigzag
        c.line(pts, z)
        c.line([(x, y + 1) for x, y in pts], z)
    c.curve([(6, 14, 3), (2, 18, 3.1), (-5, 20, 2.9), (-7, 25, 2.7), (-10, 28, 2.8)], b, tex=.1, cell=2)
    c.curve([(-1, 16.4, 1.2), (-7.6, 20, 1.3), (-9.4, 25, 1.2)], y_, edge=0)
    c.line([(5, 18), (1, 20.6), (-2, 20), (-4, 23), (-5, 26)], z)
    c.limb([(-10, 29, 3.6), (-14, 28.6, 3.4), (-19, 27, 1.8)], b)
    c.limb([(-13, 26.2, 1.6), (-19, 25.4, 1)], y_, edge=0)
    c.line([(-20, 26.2), (-14, 27)], z)
    c.line([(-9, 32), (-11, 30.4), (-13, 32)], z)
    c.line([(-20, 26), (-23, 25), (-25, 26.4)], "#d8384a", over=False)
    c.line([(-23, 25), (-25, 23.6)], "#d8384a", over=False)
    c.dots([(-15.4, 29.6), (-14.4, 29.6)], "#e8602c")
    c.dot(-15, 29.6, INK)


def snowfox(c):
    w = ramp("#5c6c90", "#98a8c8", "#d0dcec", "#f0f6fc", "#ffffff")
    b = ramp("#48587c", "#7c90b4", "#b0c4e0", "#d4e4f4", "#f4faff")
    c.shadow = (4, 18)
    c.curve([(13, 12, 2.6), (20, 9.4, 4.6), (27, 12, 5.2), (32, 19, 1.8)], w, tex=.24, cell=2)
    c.curve([(28, 13, 4), (31, 17, 2.4), (32.4, 20, .9)], b, tex=.16, cell=2, edge=0)
    legs(c, (-5, 11), 9, 2.2, b, far=True)
    c.curve([(-7, 13.4, 5.4), (2, 12.6, 5), (12, 13, 5.4)], w, tex=.2, cell=2)
    c.curve([(-8, 9.4, 2.4), (0, 8.8, 1.9), (7, 9, 1.2)], b, edge=0)
    legs(c, (-8, 13), 9.6, 2.5, w, foot=b)
    c.limb([(-8, 15.6, 4.8), (-12.6, 19, 4)], w, tex=.2, cell=2)
    c.plate([(-12, 22.6), (-10, 27.4), (-7.6, 21.6)], b, bevel=.6, lift=-1)
    c.ball(-14, 19.8, 4.8, 4.2, w)
    c.limb([(-16, 18.4, 2.7), (-21.4, 17.2, 1.1)], w, edge=0)
    c.plate([(-17.6, 22.6), (-16.4, 28), (-12.8, 23)], w, bevel=.8)
    c.dots([(-16, 25), (-15.4, 24)], "#e8b8c8")
    c.dots([(-22.4, 17.8), (-21.8, 17.2)], INK)
    eye(c, -16.4, 20.4, "#2c6cb0")


def lizard(c):
    s = ramp("#2c3040", "#525a6c", "#808a9a", "#aeb6c0", "#e0e4e8")
    h = ramp("#33302c", "#5c564e", "#8a8274", "#b0a894", "#d8d0ba")
    m = ramp("#24401c", "#3e6a2a", "#64984a", "#94c464", "#c8e898")
    c.shadow = (5, 30)
    c.curve([(13, 9, 5.2), (23, 7, 4), (32, 4, 2.6), (40, 4.6, 1)], h, tex=.14, cell=2)
    legs(c, (-6, 14), 7, 2.8, h, far=True, bend=2.4, wide=2)
    c.curve([(-10, 9.6, 5), (2, 10, 6.4), (13, 9.4, 5.6)], h, tex=.12, cell=2)
    for x, y, r, u in ((-11, 14, 4, 2.6), (-5, 16.4, 4.6, 3.6), (2, 17.4, 5, 4), (9, 16.4, 4.6, 3.6), (15, 13.6, 4, 2.8), (21, 10.6, 3.2, 2.2), (27, 8, 2.6, 1.7), (33, 5.8, 2, 1.2)):  # slabs of stone down its back
        c.plate([(x - r, y - u), (x - r * .7, y + u * .5), (x - r * .1, y + u), (x + r * .7, y + u * .6), (x + r, y - u * .8), (x + r * .2, y - u * 1.3)], s, bevel=1.1)
    for x, y in ((-7, 19), (3, 20.6), (4.6, 20), (10, 18.6), (16, 15)):  # moss in the cracks
        c.ball(x, y, 1.9, 1.1, m, edge=0)
    for x, y in ((-6, 8), (-1, 6.6), (4, 8.4), (9, 6.8), (1, 11)):
        c.carve([(x - 1.4, y), (x + 1.4, y - .4)], 1)
    legs(c, (-10, 11), 7.6, 3.2, h, bend=2.8, wide=2.4)
    for x in (-10, 11):
        for q in (-4.4, -2.8, -1.2):
            c.dot(x + q, .8, "#e0e4e8")
    c.limb([(-11, 11, 5), (-17, 13, 4.4)], h)
    c.limb([(-18, 9.6, 2.4), (-26.4, 9, 1.5)], h, lift=-1)
    c.limb([(-18, 13, 4.2), (-24, 12, 3), (-28, 11.4, 2)], h, edge=0)
    c.plate([(-24, 14.4), (-22, 18), (-17, 19), (-13, 16.6), (-16, 14.6)], s, bevel=1)
    c.line([(-29, 10), (-22, 10.2), (-18, 11)], "#33302c")
    c.dots([(-29, 12.6), (-26, 14)], "#e0e4e8")
    c.dots([(-21, 13.6), (-20, 13.6)], "#ff9a3c", lit=True)
    c.dot(-20.6, 13.6, INK)


def panther(c):
    k = ramp("#0c0a18", "#1a162c", "#2c284e", "#48427c", "#7c76c0")
    d = ramp("#080612", "#141024", "#241f42", "#3a3468", "#565094")
    c.shadow = (4, 23)
    c.curve([(15, 16, 2.4), (22, 12, 2.4), (29, 13, 2.3), (34, 20, 2.1), (32, 27, 1.5)], k)
    legs(c, (-6, 12), 11, 2.5, d, far=True, bend=1.8, wide=2)
    c.curve([(-9, 16.4, 6), (2, 14.6, 5), (13, 16, 5.8)], k)
    for x, y in ((-6, 18.6), (-1, 16.6), (4, 17.4), (9, 18.6), (13, 16), (-3, 13.8), (6, 14)):  # its rosettes, just seen
        c.carve([(x, y), (x + 1.4, y + .9), (x + 2.4, y)], 1)
    legs(c, (-10, 15), 11.6, 3, k, bend=1.8, wide=2.4)
    c.limb([(-10, 18.4, 5.2), (-16, 19, 4.4)], k)
    c.ball(-13, 24, 1.9, 1.9, d)
    c.ball(-17.4, 20, 5.2, 4.7, k)
    c.ball(-17, 24.8, 2, 1.9, k)
    c.limb([(-19, 16.4, 1.7), (-23.6, 15.4, 1.1)], d)
    c.ball(-21.6, 18.4, 2.7, 2.1, k, edge=0, lift=1)
    c.dots([(-24, 19.4), (-23.4, 20)], "#d890b8")
    c.line([(-24, 16.6), (-19, 17)], "#080612")
    for x in (-23.4, -21):
        c.dots([(x, 16), (x, 15.2)], "#f4f0ff")
    c.dots([(-20, 21.4), (-19, 21.6)], "#c8ff6a", lit=True)
    for i, (x, y) in enumerate(((-4, 22), (3, 20.6), (11, 22.6), (19, 17), (30, 27), (35, 24), (-14, 27))):  # shadow coming off it
        c.smoke(x, y + 1, 2.2 + i % 3 * .5, "#3a2c74", .34)


def mammoth(c):
    f = ramp("#2c160e", "#5c3018", "#8f5226", "#bc7c40", "#e4b070")
    d = ramp("#1e0f0a", "#40200f", "#683a1a", "#8f5a2c", "#b8824a")
    c.shadow = (5, 29)
    c.curve([(24, 26, 1.6), (27, 19, 1.4), (26, 12, 1.8)], d)
    legs(c, (-5, 17), 14, 4.6, d, far=True, bend=.6, wide=3.4)
    c.curve([(-9, 29, 11), (4, 26, 11.4), (16, 23, 10)], f, tex=.3, cell=3)
    for x0, y0, n in ((-13, 17, 10), (-1, 14.6, 10), (11, 14, 10)):  # its skirt of hair, in locks
        for i in range(4):
            x = x0 + i * 3.4
            c.plate([(x - 2, y0 + 5), (x + 2.4, y0 + 5), (x + 1.4, y0 - 1), (x - .4, y0 - n * (.34 + .12 * (i % 2))), (x - 1.6, y0)], f if i % 2 else d, bevel=.9, lift=0, edge=0)
    legs(c, (-10, 20), 13, 5.4, f, bend=.6, wide=3.8)
    for x in (-10, 20):
        for q in (-5, -3, -1):
            c.dot(x + q, 1, "#e8d8b8")
        c.carve([(x - 4, 6), (x - 2, 4), (x, 6.4), (x + 2, 4)], 1)
    for x, y in ((-2, 32), (5, 28), (12, 27), (0, 24), (8, 21), (17, 23), (20, 28)):
        c.carve([(x, y), (x - 1, y - 3)], 1)
    c.ball(-19, 33, 9, 9.4, f, tex=.18, cell=2)
    c.ball(-18, 41.4, 5, 4, f, tex=.24, cell=2)
    c.plate([(-14, 37), (-8, 38), (-5, 32), (-8, 24), (-12, 27)], d, bevel=1.6)
    c.curve([(-25, 30, 4.8), (-30, 22, 3.6), (-31, 13, 2.7), (-28, 7, 2.1), (-31, 4, 1.6)], f, tex=.1, cell=2)
    for y in (24, 20, 16, 12):
        c.carve([(-33, y), (-28, y - .6)], 1)
    c.curve([(-22, 24, 2.3), (-25, 16, 2.2), (-32, 11, 2), (-39, 14, 1.6), (-41, 21, .8)], BONE, edge=1, lift=1)
    eye(c, -24, 34, "#1c1010")


def bison(c):
    f = ramp("#0e1030", "#20265c", "#3a4596", "#6270c8", "#a4b2f4")
    m = ramp("#1c0e34", "#3c1f66", "#64389c", "#9464cc", "#cca4f4")
    h = ramp("#1c5a64", "#38a0a4", "#6ce0d8", "#b0f8ee", "#ffffff")
    v = "#74f4ec"
    c.shadow = (5, 27)
    c.curve([(21, 20, 1.5), (26, 16, 1.2), (26, 10, 1)], f)
    c.ball(26, 8.6, 2, 2.8, m)
    legs(c, (-4, 15), 12, 3.4, f, foot=HOOF, far=True, wide=2.4)
    c.curve([(-8, 24, 12), (4, 21, 9.6), (16, 19, 8)], f, tex=.1, cell=2)
    legs(c, (-9, 18), 12, 4, f, foot=HOOF, wide=2.6)
    c.curve([(-15, 25, 9), (-9, 30, 9), (-2, 30, 6.4)], m, tex=.36, cell=2)  # its mane
    for i, x in enumerate((-19, -15, -11, -7, -3)):
        y = 17 - i % 2 * 2 + i * .8
        c.plate([(x - 2.4, y + 6), (x + 2.6, y + 6), (x + .6, y - 3), (x - 1.4, y)], m, bevel=.9, edge=0)
    for pts in ([(3, 28), (6, 23), (4, 19), (8, 14)], [(12, 26), (14, 21), (12, 17)], [(6, 23), (10, 22)], [(18, 24), (20, 19), (18, 15)], [(-8, 11), (-7, 7), (-9, 4)], [(18, 10), (19, 6)]):  # the rift's light through it
        c.line(pts, v, lit=True)
    c.ball(-22, 21, 6.6, 7, m, tex=.24, cell=2)
    c.limb([(-24, 17, 4.6), (-29, 13, 3.2)], f, edge=0)
    c.plate([(-26, 12), (-20, 13), (-21, 6), (-23, 3), (-25, 7)], m, bevel=1, tex=.2, cell=2)
    c.curve([(-19, 27, 2.4), (-15, 32, 2), (-18, 37, 1.1), (-20, 38, .6)], h, lift=0)
    c.curve([(-26, 26, 2.4), (-31, 28, 2), (-32, 34, 1.1), (-31, 36, .6)], h, lift=0)
    c.dots([(-32, 13.6), (-31.4, 14.4)], INK)
    c.dots([(-27.4, 20), (-26.4, 20.4)], "#e8ffff", lit=True)
    for x, y in ((-2, 38), (7, 33), (-12, 41), (15, 30), (22, 26)):  # sparks rising off it
        c.spark(x, y, v, .9)


BEASTS = {  # what the node is called after "beast_": draw, the neck (x, y)
    "pigeon": (pigeon, (-3, 13)), "hare": (hare, (-5, 13)), "fox": (fox, (-8, 15)), "boar": (boar, (-9, 15)), "ram": (ram, (-7, 20)),
    "crocodile": (crocodile, (-9, 8)), "beaver": (beaver, (-2, 15)), "deer": (deer, (-7, 21)), "wolf": (wolf, (-9, 20)),
    "bear": (bear, (-12, 23)), "leopard": (leopard, (-9, 18)), "sabrecat": (sabrecat, (-10, 22)), "stag": (stag, (-9, 26)),
    "badger": (badger, (-9, 11)), "adder": (adder, (-5, 20)), "snowfox": (snowfox, (-8, 15)), "lizard": (lizard, (-11, 11)), "panther": (panther, (-10, 18)),
    "mammoth": (mammoth, (-12, 30)), "bison": (bison, (-14, 22)),
}
RIM = {"leopard": "#c8e8ff", "sabrecat": "#c8e8ff", "stag": "#fff0b0", "snowfox": "#c8e8ff", "mammoth": "#c8e8ff", "panther": "#a890ff", "bison": "#8cf4f0"}
HOPS = ("hare", "beaver")  # no four legs to trot on: they hop along


def look(bid, scale=1.0, step=None, bow=0.0, breath=0.0, lean=0.0, hop=0.0):
    """One frame, uncropped (clay.py's W x H; between its feet at CX, GROUND)."""
    draw, (nx, ny) = BEASTS[bid]
    c = Clay(seed=len(bid) + ord(bid[0]), scale=scale)
    c.step = step
    if step is not None:
        hop += 2.6 * abs(math.sin(math.tau * step)) if bid in HOPS else .5 * abs(math.sin(math.tau * step * 2))
    c.body(dy=hop, lean=lean, sy=1 + breath * .018, pivot=(0, 0))
    whole = c.xf

    def bend(x, y):
        """The head bows about the neck; what's near the neck bows less, so nothing comes apart."""
        k = min(1.0, max(0.0, (nx + 3 - x) / 8)) * bow
        if k:
            a = math.radians(k)
            x, y = nx + (x - nx) * math.cos(a) - (y - ny) * math.sin(a), ny + (x - nx) * math.sin(a) + (y - ny) * math.cos(a)
        return whole(x, y)
    c.xf = bend
    draw(c)
    return c.finish(rim=RIM.get(bid, "#ffd89a"), rim_amount=.4)


def picture(bid, scale=1.0):
    im = look(bid, scale)
    x0, y0, x1, _ = im.getbbox()
    return im.crop((x0, y0, x1, GROUND + FOOT))


def fit(bid, wide, high):
    """The scale at which it is no wider and no higher than this (px over the ground line)."""
    im = picture(bid)
    return min(wide / im.width, high / (im.height - FOOT))
