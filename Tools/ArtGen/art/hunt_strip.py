"""Hunter in the strip over the list (WorkScene.cs strip mode; mockups/hunter): six living places at 2x, one per group of
beasts (NodeDef.Group, in lower case after "hunt_"), in the game's own time of day.

fx(ids): each place per look, "farmstrip_<place>_living_<look>". Trees, floor, light and loops are wood_strip.py's: this
only says what stands there. The beasts, the trap and the hunters are hunt_poses.py.
A new group needs a row in PLACES, what stands there in SHOWS, and a place() of its own (CONTENT_RULES.md).
Only + - * / sqrt floor on numpy arrays, python's math for the rest, so the art check matches on any CPU."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import farm_strip as fs
from . import wood_strip as ws
from .chore_poses import shade

W, H, CX, spread = ws.W, ws.H, ws.CX, ws.spread
PLACES = {
    "hunt_meadow": ws.T("3a6c30 5a9038 84b448 b8d868", ws.OAKB, "78ac40", "round", flower="f0c84c f4f0e0 d86a78"),
    "hunt_woods": ws.T("24482c 386c34 56903c 88b850", ws.OAKB, "567f36", "oak", flower="e0a050 d8583c", mist=.12),
    "hunt_highlands": ws.T("1e4038 2e5c48 48785c 74a07c", ws.YEWB, "7a9048", "conifer", flower="b888d8 e0c8f0", mist=.12),
    "hunt_marsh": ws.T("38502c 566c34 7c8c44 a8ac60", "40342c 64543c 86704e", "587c44", "willow", flower="c8a0e0 e8e0f0", mist=.45,
                       fly=(214, 244, 150)),
    "hunt_frostwild": ws.T("4c7090 86a8c4 c4dcec ffffff", "3c3440 5c5058 7c7078", "dce8f4", "conifer", flower="ffffff c0e0ff",
                           soil=(.86, 1.02, 1.3), mist=.2, fly=(250, 252, 255)),
    "hunt_riftlands": ws.T("2c2460 443a8c 6c5cbc a898f0", "1c1838 342c60 584c94", "5c50a4", "conifer", flower="7cf0e8 d0a0ff", soil=(.66, .6, 1.12),
                           mist=.25, fly=(150, 244, 250)),
}


def den(d, x, b, c, dark=(26, 20, 24), wd=46, h=26):
    """A rocky mound with a dark mouth."""
    d.polygon([(x, b), (x + wd * .08, b - h * .6), (x + wd * .3, b - h * .95), (x + wd * .6, b - h), (x + wd * .9, b - h * .55), (x + wd, b)], fill=c)
    d.polygon([(x + wd * .08, b - h * .6), (x + wd * .3, b - h * .95), (x + wd * .6, b - h), (x + wd * .5, b - h * .72), (x + wd * .2, b - h * .6)], fill=shade(c, 1.25))
    d.polygon([(x + wd * .74, b), (x + wd * .8, b - h * .5), (x + wd * .9, b - h * .55), (x + wd, b)], fill=shade(c, .72))
    d.pieslice((x + wd * .26, b - h * .62, x + wd * .7, b + h * .6), 180, 360, fill=dark)


def meadow(d, t, r):
    """Rabbit warrens in tall grass, butterflies over it."""
    for x in spread(CX - 210, CX + 196):
        d.ellipse((x, 38, x + 54, 62), fill=(104, 146, 58))
        d.arc((x, 38, x + 54, 62), 200, 320, fill=(150, 192, 84))
        for q in (10, 32):
            d.ellipse((x + q, 43, x + q + 10, 51), fill=(142, 100, 62))
            d.ellipse((x + q + 1, 44, x + q + 9, 51), fill=(40, 26, 22))
    for x in range(4, W, 14):
        X = x + r.randint(-5, 5)
        for _ in range(6):
            q = r.randint(-7, 7)
            d.line((X + q, 52, X + q + r.choice((-2, -1, 1, 2)), 52 - r.randint(4, 10)), fill=r.choice([(120, 166, 66), (150, 190, 82), (184, 200, 100), (92, 138, 56)]))
        if r.random() < .3:
            c, X = r.choice([(240, 200, 76), (244, 240, 224), (216, 106, 120)]), x + r.randint(-4, 4)
            d.line((X, 51, X, 42), fill=(92, 138, 56))
            d.line((X - 1, 41, X + 1, 41), fill=c)
            d.line((X, 40, X, 42), fill=c)
            d.point((X, 41), fill=(250, 214, 96))
    for i, x in enumerate(spread(CX - 120, CX + 40, CX + 150)):
        a = ws.TAU * (t + i * .37)
        X, Y, up = x + 12 * math.sin(a), 30 + 4 * math.sin(2 * a), int(t * 24) % 2
        c = ((250, 214, 96), (240, 244, 250), (232, 130, 150))[i % 3]
        d.line((X - 1, Y - up, X - 1, Y + 1 - up), fill=c)
        d.line((X + 1, Y - up, X + 1, Y + 1 - up), fill=shade(c, .85))


def woods(d, t, r):
    """A bear's den, a fallen trunk with brackets, toadstools."""
    for x in spread(CX + 44):
        den(d, x, 52, (106, 102, 96), wd=64, h=33)
        for q in range(0, 40, 3):
            d.line((x + 10 + q, 25 - q % 4, x + 11 + q, 28 - q % 5), fill=(98, 142, 58))
    for x in spread(CX - 200, CX + 200):
        d.rectangle((x, 44, x + 50, 51), fill=(96, 64, 44))
        d.line((x, 44, x + 50, 44), fill=(112, 152, 66))
        d.line((x, 45, x + 44, 45), fill=(82, 122, 54))
        d.ellipse((x + 47, 43, x + 53, 51), fill=(206, 160, 104))
        d.ellipse((x + 49, 45, x + 51, 49), fill=(150, 104, 66))
        for q in (10, 14, 32):
            d.line((x + q, 47, x + q + 3, 47), fill=(236, 170, 90))
    for x in spread(CX - 90, CX + 150, CX - 260, CX + 270):
        d.line((x, 51, x, 47), fill=(236, 226, 200))
        d.pieslice((x - 4, 42, x + 4, 50), 180, 360, fill=(206, 66, 48))
        d.point((x - 1, 44), fill=(250, 236, 220))
        d.point((x + 2, 45), fill=(250, 236, 220))


def highlands(d, t, r):
    """Boulders in the heather, an eagle circling."""
    for x in spread(CX - 240, CX - 60, CX + 86, CX + 236):
        ws.rock(d, x, 52, 38, 17 + x % 7, (132, 128, 130), r)
        ws.rock(d, x + 30, 52, 20, 9, (112, 108, 114), r)
    for x in range(3, W, 11):
        for q in range(5):
            X = x + r.randint(-4, 6)
            d.line((X, 52, X, 47 - q % 3), fill=(96, 112, 62))
            d.point((X, 46 - q % 3), fill=r.choice([(184, 124, 208), (214, 160, 228), (150, 96, 180)]))
    for x in spread(CX + 20):
        a = ws.TAU * t
        X, Y, f = x + 26 * math.cos(a), 12 + 3 * math.sin(a), round(1 + math.sin(ws.TAU * t * 3))
        d.line((X - 4, Y - f, X, Y), fill=(74, 60, 62))
        d.line((X + 4, Y - f, X, Y), fill=(74, 60, 62))


def marsh(d, t, r):
    """Pools, bulrushes and a beavers' lodge."""
    for x in spread(CX - 250, CX + 60):
        ws.pond(d, x, x + 170, t, (74, 112, 112), (120, 160, 146))
    for x in spread(CX - 262, CX - 70, CX + 40, CX + 236, CX + 256):
        for q in range(0, 12, 3):
            h = 14 + (x + q * 5) % 9
            d.line((x + q, 53, x + q + 1, 53 - h), fill=(134, 156, 70))
            d.rectangle((x + q, 48 - h, x + q + 1, 53 - h), fill=(116, 70, 44))
    for x in spread(CX - 40):
        for _ in range(26):
            a, X, Y = r.uniform(-.5, .5), x + r.randint(0, 34), 50 - r.randint(0, 9)
            d.line((X, Y, X + 12 * math.cos(a), Y + 12 * math.sin(a)), fill=r.choice([(120, 84, 54), (150, 108, 70), (90, 62, 42)]))


def frostwild(d, t, r):
    """An ice cave hung with icicles, and spikes of ice."""
    for x in spread(CX + 70):
        den(d, x, 52, (150, 176, 204), (24, 34, 58), 62, 32)
        for q in (22, 30, 38):
            y = 33 + abs(q - 30) // 4
            d.polygon([(x + q, y), (x + q + 3, y), (x + q + 1, 39)], fill=(236, 248, 255))
    for i, x in enumerate(spread(CX - 220, CX - 80, CX + 210)):
        for q, h in ((0, 16), (7, 24), (15, 13)):
            d.polygon([(x + q, 52), (x + q + 1, 52 - h * .7), (x + q + 4, 52 - h), (x + q + 8, 52)], fill=(140, 200, 236))
            d.line((x + q + 2, 50, x + q + 4, 53 - h), fill=(232, 250, 255))
        k = int(t * 24 + i * 7) % 24  # a glint on the tallest
        if k < 3:
            q = (0, 1, 0)[k]
            d.line((x + 10 - q, 34, x + 10 + q, 34), fill=(255, 255, 255))
            d.line((x + 10, 34 - q, x + 10, 34 + q), fill=(255, 255, 255))


def riftlands(d, t, r):
    """Islands adrift, crystals, light running through cracks in the ground."""
    for i, x in enumerate(spread(CX - 180, CX - 44, CX + 98, CX + 226)):
        y, w = 12 + i % 3 * 6 + round(1.8 * math.sin(ws.TAU * t + i)), 26 + i % 2 * 12
        d.polygon([(x, y), (x + w, y), (x + w * .72, y + w * .22), (x + w * .5, y + w * .42), (x + w * .28, y + w * .24)], fill=(66, 56, 126))
        d.polygon([(x, y), (x + w * .5, y), (x + w * .5, y + w * .42), (x + w * .28, y + w * .24)], fill=(102, 88, 176))
        d.line((x, y, x + w, y), fill=(196, 178, 252))
        d.polygon([(x + w * .4, y - 1), (x + w * .48, y - 8), (x + w * .56, y - 1)], fill=(96, 236, 232))
    for x in spread(CX - 236, CX - 92, CX + 66, CX + 190):
        for q, h, w in ((0, 15, 7), (6, 26, 9), (15, 18, 8), (22, 9, 6)):
            d.polygon([(x + q, 52), (x + q + 1, 52 - h * .7), (x + q + w * .5, 52 - h), (x + q + w, 52 - h * .62), (x + q + w, 52)], fill=(92, 78, 196))
            d.polygon([(x + q, 52), (x + q + 1, 52 - h * .7), (x + q + w * .5, 52 - h), (x + q + w * .4, 52)], fill=(140, 126, 240))
            d.line((x + q + w * .5, 52 - h, x + q + w * .4, 52), fill=(176, 248, 244))
    for i, x in enumerate(range(8, W, 46)):
        k = .62 + .38 * math.sin(ws.TAU * t + i)
        X, Y = x + r.randint(-9, 9), 48
        for _ in range(4):
            X1, Y1 = X + r.randint(4, 12), Y + r.randint(-1, 2)
            d.line((X, Y, X1, Y1), fill=shade((110, 240, 236), k))
            X, Y = X1, Y1
    for x in spread(CX + 14):  # a star falls
        if t < .3:
            q = t / .3
            d.line((x + q * 60 - 9, 3 + q * 16, x + q * 60, 6 + q * 16), fill=(236, 246, 255))


def _peaks(pid, cold):
    """Mountains behind the far woods."""
    def behind(far):
        im = Image.new("RGBA", (W, H))
        d, r = ImageDraw.Draw(im), random.Random(7)
        for step, top, c in ((74, 1, (134, 152, 178)), (58, 10, (106, 126, 146))):
            for x in range(-30, W, step):
                X, Y, q = x + r.randint(-10, 10), top + r.randint(0, 7), r.randint(34, 48)
                col = shade(c, 1.12) if cold else c
                d.polygon([(X - q, 46), (X, Y), (X + q, 46)], fill=col)
                d.polygon([(X, Y), (X + q, 46), (X + q * .3, 46), (X + 3, Y + 14)], fill=shade(col, .84))
                s = 14 if cold else 7
                d.polygon([(X - s * .9, Y + s), (X, Y), (X + s * .9, Y + s), (X + s * .4, Y + s - 2), (X, Y + s + 3), (X - s * .4, Y + s - 2)], fill=(240, 246, 252))
        a = np.asarray(far).copy()
        ridge = np.array([int(fs.HILL_Y(x + len(pid) * 60)) + (2 if cold else 4) for x in range(W)])
        a[fs.YY < ridge[None, :], 3] = 0
        im.alpha_composite(Image.fromarray(a, "RGBA"))
        return im
    return behind


SHOWS = {  # what stands there, what stands behind the far woods, and how close to the middle the big trees may not stand
    "hunt_meadow": (meadow, None, [(-1000, 1000)]),
    "hunt_woods": (woods, None, [(-50, 130)]),
    "hunt_highlands": (highlands, _peaks("hunt_highlands", False), [(-150, 170)]),
    "hunt_marsh": (marsh, None, [(-30, 150)]),
    "hunt_frostwild": (frostwild, _peaks("hunt_frostwild", True), [(-40, 160)]),
    "hunt_riftlands": (riftlands, None, [(-1000, 1000)]),
}
ws.KINDS.update(PLACES)
ws.MORE.update({k: v[:2] for k, v in SHOWS.items()})
ws.NO_TREE.update({k: v[2] for k, v in SHOWS.items()})
fx = ws.fx
