"""Sailing's five vessels (voyage.py's sprites, living_sailing.py's portrait), side on and heading right: VW x VH px, the
waterline's middle at (CX, WL). Unlit layers: sail_light.py lights them."""
import math

from .sail_light import LAMP, TAU, Layer, sh

VW, VH, CX, WL = 190, 124, 92, 104
OAK, DARK, GOLD, ROPE = (132, 84, 48), (74, 46, 30), (232, 186, 84), (98, 78, 60)


def hull(l, x0, x1, top, col, wale=GOLD, rake=9, stern=3):
    """top(x): the rail's height over the water. Planked, darker low down, a gilded wale, the bow raked."""
    for x in range(x0, x1 + 1):
        h = top(x)
        lift = max(0, (x - (x1 - rake)) / rake) ** 1.6 * h * .92 + max(0, ((x0 + stern) - x) / stern) * h * .5
        for y in range(int(-h), int(-lift) + 3):
            k = (y + h) / (h + 2)
            c = sh(col, 1.14 - .5 * k)
            if int(y + h) % 4 == 3:
                c = sh(c, .78)
            if (x * 7 + int(y + h) // 4 * 11) % 23 == 0:
                c = sh(c, .82)
            if y > -2:
                c = sh((62, 92, 84), .8)
            l.d.point((CX + x, WL + y), fill=c)
        l.d.point((CX + x, WL - h), fill=sh(col, 1.42))
        for q in (5,):
            if h > 9 and -h + q < -lift:
                l.d.point((CX + x, WL - h + q), fill=wale)


def square(l, x, y, w, h, full, cloth, stripe=None, mark=False, sway=0):
    """A square sail on its yard at (x, y): bellied by the wind; furled along the yard at full 0."""
    l.d.line((x - w / 2 - 2, y, x + w / 2 + 2, y), fill=DARK, width=2)
    if full <= 0:
        for q in range(int(-w / 2), int(w / 2) + 1):
            l.d.line((x + q, y + 1, x + q, y + 3 + (q % 7 > 1)), fill=sh(cloth, .82 if q % 7 else .6))
        return
    n = max(3, int(h * full))
    for r in range(n):
        v = r / max(1, n - 1)
        bel = (5.5 * math.sin(math.pi * v ** .8) + 1.5) * full + sway * v
        half = w / 2 * (.86 + .2 * v)
        cut = 2.4 * math.sin(math.pi * v) if v > .85 else 0
        for q in range(int(-half + cut), int(half - cut) + 1):
            u = q / half
            k = 1.08 - .3 * max(0, -u) ** 1.4 - .1 * v + .07 * math.sin(u * 5 + v * 3)
            c = stripe if stripe and int((u + 1) * 3.5) % 2 else cloth
            if v > .9:
                k *= .88
            if abs(u) < .03 or abs(abs(u) - .5) < .025:
                k *= .93
            l.d.point((x + q + bel, y + 1 + r), fill=sh(c, k))
    if mark and full > .6:  # your mark: a gold compass star
        mx, my = x + 5 * full, y + n * .52
        for a, r in ((0, 6), (1, 3)):
            for j in range(4):
                g = a * TAU / 8 + j * TAU / 4
                l.d.line((mx, my, mx + r * math.cos(g), my + r * math.sin(g)), fill=(202, 138, 56), width=1)
        l.d.ellipse((mx - 2, my - 2, mx + 2, my + 2), fill=(232, 176, 80))


def tri(l, a, b, c, cloth, n=6):
    l.d.polygon([a, b, c], fill=cloth)
    for k in range(1, n):
        p, q = k / n, k / n
        l.d.line((a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, a[0] + (c[0] - a[0]) * q, a[1] + (c[1] - a[1]) * q), fill=sh(cloth, .93 - .02 * k))
    l.d.line((*b, *c), fill=sh(cloth, .74))


def mast(l, x, foot, h, w=2):
    l.d.rectangle((CX + x, WL - h, CX + x + w - 1, WL - foot), fill=DARK)
    l.d.line((CX + x, WL - h, CX + x, WL - foot), fill=sh(OAK, .95))


def flag(l, x, y, t, col, n=13):
    for q in range(n):
        dy = round(1.4 * math.sin(q / 2.6 - TAU * 2 * t) * q / n)
        l.d.line((x - q, y + dy, x - q, y + dy + max(1, 4 - q // 4)), fill=sh(col, 1.1 - .25 * (q % 5 > 2)))


def shrouds(l, x, top, foot, spread, n=4):
    for q in range(n):
        l.d.line((CX + x, WL - top, CX + x - spread + q * spread * 2 / (n - 1), WL - foot), fill=ROPE)


def man(l, x, y, shirt, hat, arm=0):
    x, y = CX + x, WL + y
    l.d.rectangle((x - 1, y - 3, x + 1, y), fill=(58, 48, 60))
    l.d.rectangle((x - 2, y - 8, x + 1, y - 3), fill=shirt)
    l.d.rectangle((x - 1, y - 11, x + 1, y - 8), fill=(226, 178, 138))
    l.d.line((x - 2, y - 12, x + 2, y - 12), fill=hat)
    l.d.line((x - 1, y - 13, x + 1, y - 13), fill=hat)
    l.d.line((x, y - 7, x + 4, y - 6 - arm), fill=sh(shirt, .8))


def lantern(l, x, y, r=26):
    l.glow((CX + x - 1, WL + y - 3, CX + x + 1, WL + y), LAMP, r, .95)
    l.d.line((CX + x - 1, WL + y - 4, CX + x + 1, WL + y - 4), fill=DARK)


def galleon(l, t, full, col, cloth, stripe, pennant, mark):
    top = lambda x: 15 + (17 if x < -44 else 9 if x < -22 else 0) + (7 if x > 40 else 0) + (x / 24) ** 2 * .45
    for x, h in ((-38, 76), (0, 92), (36, 80)):
        mast(l, x, 12, h)
        shrouds(l, x, h * .72, 16, 12)
    l.d.line((CX + 58, WL - 24, CX + 90, WL - 40), fill=DARK, width=2)
    for a, b in (((36, 78), (88, 39)), ((0, 90), (36, 76)), ((-38, 74), (0, 88)), ((-38, 74), (-64, 36))):
        l.d.line((CX + a[0], WL - a[1], CX + b[0], WL - b[1]), fill=ROPE)
    if full > .3:
        tri(l, (CX + 40, WL - 70), (CX + 84, WL - 38), (CX + 50, WL - 32), sh(cloth, .98))
        tri(l, (CX + 39, WL - 52), (CX + 70, WL - 32), (CX + 48, WL - 28), sh(cloth, .9))
    square(l, CX - 38, WL - 68, 22, 14, full, cloth, stripe)
    square(l, CX - 38, WL - 52, 29, 17, full, cloth, stripe)
    square(l, CX + 36, WL - 74, 21, 14, full, cloth, stripe)
    square(l, CX + 36, WL - 58, 29, 28, full, cloth, stripe)
    square(l, CX, WL - 86, 24, 14, full, cloth, stripe)
    square(l, CX, WL - 70, 34, 17, full, cloth, stripe)
    square(l, CX, WL - 50, 40, 28, full, cloth, stripe, mark)
    l.d.rectangle((CX - 5, WL - 90, CX + 6, WL - 87), fill=OAK)
    hull(l, -66, 66, top, col)
    for x in range(-18, 40, 11):  # gun ports, a glow behind them after dark
        l.d.rectangle((CX + x, WL - 9, CX + x + 4, WL - 6), fill=(36, 24, 26))
        l.d.line((CX + x, WL - 10, CX + x + 4, WL - 10), fill=(196, 76, 62))
    for y in (27, 18):  # the captain's windows
        for x in range(-62, -46, 5):
            l.glow((CX + x, WL - y, CX + x + 2, WL - y + 4), LAMP, 0)
    l.lights.append((CX - 56, WL - 20, 26, LAMP, .5))
    for x in range(-20, 40, 4):
        l.d.line((CX + x, WL - 17, CX + x, WL - 20), fill=sh(col, .9))
    l.d.line((CX - 21, WL - 20, CX + 41, WL - 20), fill=sh(col, 1.35))
    l.d.line((CX + 65, WL - 28, CX + 71, WL - 24, CX + 70, WL - 19), fill=GOLD, width=2)
    for x, y, c in ((-56, -35, (70, 110, 168)), (-30, -24, (196, 90, 70)), (12, -16, (92, 150, 100)), (24, -16, (214, 164, 80))):
        man(l, x, y, c, (48, 40, 52) if x < -50 else sh(c, .7), 1)
    lantern(l, -67, -38, 34)
    lantern(l, 62, -29, 24)
    flag(l, CX, WL - 97, t, pennant, 17)
    l.d.line((CX, WL - 98, CX, WL - 90), fill=DARK)
    flag(l, CX - 38, WL - 80, t + .2, pennant, 11)


def ship(l, t, full):
    galleon(l, t, full, (146, 88, 48), (250, 240, 214), None, (62, 158, 178), True)


def merchant(l, t, full):
    """A fat trading cog: two masts, striped sails, cargo to the rail."""
    top = lambda x: 15 + (11 if x < -32 else 0) + (6 if x > 38 else 0) + (x / 22) ** 2 * .55
    for x, h in ((-24, 72), (20, 84)):
        mast(l, x, 12, h, 3)
        shrouds(l, x + 1, h * .74, 16, 13)
    l.d.line((CX + 50, WL - 24, CX + 74, WL - 38), fill=DARK, width=2)
    l.d.line((CX + 21, WL - 82, CX + 73, WL - 38), fill=ROPE)
    l.d.line((CX + 21, WL - 82, CX - 23, WL - 71), fill=ROPE)
    if full > .3:
        tri(l, (CX + 26, WL - 72), (CX + 69, WL - 38), (CX + 38, WL - 30), (238, 226, 200))
    square(l, CX - 23, WL - 64, 32, 36, full, (240, 228, 200), (190, 82, 66))
    square(l, CX + 21, WL - 78, 26, 17, full, (240, 228, 200), (190, 82, 66))
    square(l, CX + 21, WL - 59, 40, 34, full, (240, 228, 200), (190, 82, 66))
    for x, y, w, c in ((-8, 21, 9, (182, 130, 78)), (2, 19, 7, (150, 98, 58)), (-4, 28, 7, (202, 156, 98)), (34, 21, 8, (182, 130, 78))):
        l.d.rectangle((CX + x, WL - y, CX + x + w, WL - 12), fill=c)
        l.d.line((CX + x, WL - y, CX + x + w, WL - y), fill=sh(c, 1.25))
        l.d.line((CX + x, WL - y + 3, CX + x + w, WL - y + 3), fill=sh(c, .7))
    hull(l, -56, 58, top, (120, 74, 48), (206, 96, 70))
    for x in range(-52, -36, 6):
        l.glow((CX + x, WL - 21, CX + x + 2, WL - 18), LAMP, 0)
    l.lights.append((CX - 46, WL - 18, 22, LAMP, .5))
    man(l, -44, -31, (92, 116, 150), (60, 48, 50))
    man(l, 14, -15, (196, 150, 82), (150, 72, 60), 2)
    lantern(l, -56, -34, 32)
    lantern(l, 54, -27, 22)
    flag(l, CX + 21, WL - 89, t, (206, 86, 66), 14)
    l.d.line((CX + 21, WL - 90, CX + 21, WL - 84), fill=DARK)


def skiff(l, t, full):
    """Your own: one mast, a mainsail and a jib, you at the tiller."""
    top = lambda x: 9 + (x / 15) ** 2 * .8
    mast(l, 4, 7, 74)
    l.d.line((CX + 34, WL - 12, CX + 48, WL - 17), fill=DARK, width=2)
    l.d.line((CX + 5, WL - 72, CX + 47, WL - 17), fill=ROPE)
    if full > .3:
        cl = (250, 238, 210)
        for r in range(54):  # the gaff mainsail, bellied
            v = r / 53
            w = 12 + 23 * v + 2 * math.sin(v * math.pi)
            for q in range(int(w)):
                u = q / w
                k = 1.07 - .26 * u ** 2 - .08 * (r % 13 == 12) + .05 * math.sin(v * 5 - u * 4)
                l.d.point((CX + 2 - q, WL - 67 + r + int(4 * u * (1 - v))), fill=sh(cl if r % 26 < 24 else (206, 132, 78), k))
        l.d.line((CX + 3, WL - 68, CX - 12, WL - 74 + 10), fill=DARK, width=2)
        l.d.line((CX + 3, WL - 12, CX - 36, WL - 13), fill=DARK, width=2)
        tri(l, (CX + 8, WL - 64), (CX + 44, WL - 18), (CX + 10, WL - 16), (244, 230, 200))
    else:
        l.d.line((CX + 3, WL - 14, CX - 34, WL - 16), fill=(226, 214, 188), width=4)
    hull(l, -38, 40, top, (154, 92, 50), rake=12)
    man(l, -28, -10, (70, 110, 168), (48, 40, 52))
    l.d.line((CX - 26, WL - 16, CX - 38, WL - 13), fill=OAK)
    l.d.rectangle((CX + 14, WL - 13, CX + 21, WL - 9), fill=(182, 130, 78))
    lantern(l, -37, -17, 28)
    flag(l, CX + 4, WL - 78, t, (62, 158, 178), 11)


def fishing(l, t, full):
    """A smack with tanned sails, her net over the side and the catch on deck."""
    top = lambda x: 12 + (x / 17) ** 2 * .6 + (5 if x > 28 else 0)
    for x, h in ((-26, 56), (12, 78)):
        mast(l, x, 9, h)
    l.d.line((CX + 42, WL - 20, CX + 64, WL - 27), fill=DARK, width=2)
    l.d.line((CX + 13, WL - 76, CX + 63, WL - 27), fill=ROPE)
    tan = (196, 98, 62)
    if full > .3:
        for ox, h, w0, w1 in ((10, 52, 10, 32), (-28, 34, 7, 20)):
            for r in range(h):
                v = r / h
                w = w0 + (w1 - w0) * v
                for q in range(int(w)):
                    u = q / w
                    l.d.point((CX + ox - q, WL - 16 - h + r + int(3 * u * (1 - v))), fill=sh(tan, 1.12 - .3 * u - .12 * (r % 11 == 10)))
        tri(l, (CX + 17, WL - 66), (CX + 59, WL - 27), (CX + 22, WL - 22), (212, 122, 78))
    hull(l, -46, 48, top, (76, 104, 110), (236, 214, 168))
    l.d.line((CX - 4, WL - 12, CX - 22, WL - 34), fill=DARK, width=2)  # the boom with the net
    for q in range(16):
        w = 7 * math.sin(math.pi * (q + 2) / 19)
        for j in range(int(-w), int(w) + 1):
            if (q + j) % 3 == 0:
                l.d.point((CX - 22 + j, WL - 33 + q), fill=(214, 206, 176))
            elif q > 6 and (q * 3 + j * 5) % 7 < 3:
                l.d.point((CX - 22 + j, WL - 33 + q), fill=(158, 194, 210))
    man(l, -38, -14, (206, 170, 72), (206, 170, 72))
    man(l, 2, -11, (206, 170, 72), (206, 170, 72), 4)
    man(l, 30, -14, (150, 84, 70), (60, 70, 90))
    lantern(l, -46, -20, 28)
    lantern(l, 14, -60, 34)


def ferry(l, t, full):
    """The broad ferry: an awning, benches of passengers, oars going once she casts off."""
    top = lambda x: 10 + (x / 26) ** 2 * .9
    l.d.line((CX - 30, WL - 34, CX - 30, WL - 8), fill=DARK, width=2)
    l.d.line((CX + 28, WL - 34, CX + 28, WL - 8), fill=DARK, width=2)
    for x, y, c, h in ((-22, -9, (176, 84, 92), (84, 50, 60)), (-12, -9, (100, 140, 100), (226, 206, 160)), (-1, -9, (92, 104, 160), (60, 48, 50)), (10, -9, (214, 164, 92), (150, 80, 60)), (20, -9, (150, 110, 160), (90, 60, 100))):
        man(l, x, y, c, h, 0)
    for x in range(-36, 35):  # striped awning, its scalloped edge lifting
        y = 35 + round(2.4 * math.cos(x / 23))
        c = (240, 228, 200) if (x + 36) // 6 % 2 else (70, 140, 150)
        l.d.line((CX + x, WL - y, CX + x, WL - y + 5 + (x % 6 in (2, 3)) + round(.6 * math.sin(TAU * t + x / 5))), fill=c)
        l.d.point((CX + x, WL - y), fill=sh(c, 1.15))
    hull(l, -54, 54, top, (164, 106, 60), (232, 214, 170), rake=14, stern=12)
    man(l, -42, -12, (86, 96, 128), (226, 206, 160), 1)
    a = math.sin(TAU * t) if full > 0 else 0  # moored, the oars rest still in the water
    for x in (-20, 0, 20):
        l.d.line((CX + x, WL - 9, CX + x - 10 + 7 * a, WL + 3 - (2 if a > 0 else 0)), fill=(214, 172, 116), width=1)
        l.d.line((CX + x - 9 + 7 * a, WL + 2 - (2 if a > 0 else 0), CX + x - 12 + 8 * a, WL + 5 - (2 if a > 0 else 0)), fill=(236, 202, 150), width=2)
    lantern(l, -54, -22, 26)
    lantern(l, 52, -20, 26)


# How each is drawn, and half her hull's length.
KINDS = {"ship": (ship, 66), "merchant": (merchant, 57), "skiff": (skiff, 39), "fishing": (fishing, 47), "ferry": (ferry, 54)}


def boat(kind, t, full=1.0):
    """A vessel at t (0..1: her flag, awning and oars), her sails furled (0) to full (1)."""
    l = Layer(VW, VH, rim=.55)
    KINDS[kind][0](l, t, full)
    return l
