"""The Trading Post's merchant at his counter (TradingPostPanel.Booth.cs, trading.uss; mockups/trading-post-clerk), drawn with the pantry's
lit canvas (living_pantry_kit.py) as the Shop's keeper is: an arch open on the bazaar, shelves of far-off goods, a lantern, a parrot on
his strongbox. The merchant is Nodes/npc_merchant's (turban, plume, beard, purple robe), big. Shown at 3 px a pixel, at full strength.

A 4 s loop per look in three shapes: wide over the deal card ("trading_booth_living_<look>"), "_slim" the same on 4:3 screens, where the
parrot stays home, and "_portrait" between the stall and the card on phones (its sides are cut off on all but the widest canvas).
trading.uss sizes them (.trade-booth-scene, a core test compares) and stands the picked item in front of the arch. fronts() is the
counter's planked front, behind the deal card (Art/Ui/stall_front_<look>, by stall.py): it hangs from its foot and is cut at the top.

What moves: he breathes and blinks and his plume sways, the parrot nods, coins glint, the lantern sways and flickers, clouds and flags."""

import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import living_pantry_goods as g
from .living_pantry_kit import TAU, Light, Pad, c, dsin, finish, grain, light, mix, smooth

N, FPS = 48, 12
OAK, OAK_DK, OAK_LT, GOLD = "#8a5a34", "#3e2614", "#b8804c", "#e0b040"
# ambient, the daylight's colour, its strength, the lantern's strength
LOOKS = {"night": ((.34, .34, .48), (.50, .64, 1.0), .50, 1.40), "dawn": ((.48, .42, .46), (1.0, .76, .60), .80, .95),
         "day": ((.62, .59, .54), (1.0, .95, .82), .88, .35), "dusk": ((.42, .34, .38), (1.0, .56, .32), .85, 1.25)}
KINDS = {"wide": "", "slim": "_slim", "phone": "_portrait"}  # shape -> what its specs' names end in


def sin(x):
    return float(dsin(TAU * x))


class Lay:
    """Where things stand, art px. lift: how far his shoulders are over the counter."""
    def __init__(self, kind):
        self.phone = kind == "phone"
        if self.phone:
            self.w, self.h, self.counter, self.lift = 180, 76, 66, 23
            self.arch, self.shelf, self.rows = (21, 17, 55, 58), (67, 184), (26, 48)
            self.lamp, self.keeper, self.box = (61, 10), 103, 139
        else:
            self.w, self.h, self.counter, self.lift = 122, 118, 106, 28
            self.arch, self.shelf, self.rows = (10, 56, 40, 98), (50, 126), (62, 86)
            self.lamp, self.keeper, self.box = (45, 50), 73, 94
        if kind == "slim":
            self.w, self.arch, self.shelf, self.lamp, self.keeper, self.box = 100, (9, 57, 33, 98), (42, 104), (38, 50), 66, None


# ------------------------------------------------------------------ the booth

def boards(p, L):
    for i, x in enumerate(range(0, L.w, 11)):
        p.wood(x, 0, x + 10, L.h - 1, c("#7a5236") * (.88 + .07 * ((i * 5) % 4)), seed=31 + i, across=False, amt=.30, gl=.06)
        p.rect(x, 0, x, L.h - 1, c("#7a5236") * .42, nx=.4)
        p.rect(x + 1, 0, x + 1, L.h - 1, c("#7a5236") * 1.3, nx=-.5, gl=.1)


def arched(L, e):
    """A round-headed opening's mask, e pixels bigger than the arch all round."""
    x0, y0, x1, y1 = L.arch
    m, r = (x0 + x1) / 2, (x1 - x0) / 2
    y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)
    return ((x >= x0 - e) & (x <= x1 + e) & (y >= y0 + r) & (y <= y1 + e)) | ((np.sqrt((x - m) ** 2 + (y - y0 - r) ** 2) <= r + e + .3) & (y <= y0 + r))


def arch(p, L):
    x0, y0, x1, y1 = L.arch
    m, r = (x0 + x1) / 2, (x1 - x0) / 2
    x = np.mgrid[0:L.h, 0:L.w][1].astype(np.float64)
    o = p.new()
    for e, col in ((5, OAK_DK), (4, OAK), (2, OAK_LT), (1, OAK_DK)):
        o.put(0, 0, arched(L, e), c(col) * (.9 + .2 * grain(L.w, L.h, 9, 3, 3))[..., None], nx=np.clip((x - m) / (r + 5), -1, 1) * .5, gl=.2)
    p.comp(o, .6, (0, 4, .5))
    p.glass = arched(L, 0)


def bazaar(L, look, t):
    """What the arch looks on: the hour's sky, a dome and towers far off, striped tents, a string of flags."""
    x0, y0, x1, y1 = L.arch
    top, low, sun, far, lit = {"day": ("#4f9fe0", "#d6ecf0", "#fff6c8", "#c0ae9c", 0), "dawn": ("#7f8fd0", "#ffd2a8", "#fff0c0", "#a88c9c", 1),
                               "dusk": ("#5a3f86", "#ff9a52", "#ffd890", "#7e4a68", 1), "night": ("#101a44", "#33508a", "#f2f0dc", "#22345e", 1)}[look]
    k = smooth(y0, y1 - 10, np.arange(L.h).astype(np.float64))[:, None, None]
    im = Image.fromarray(np.clip(np.zeros((L.h, L.w, 3)) + c(top) * (1 - k) + c(low) * k, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    T = lambda v: tuple(int(q) for q in np.clip(c(v), 0, 255))  # noqa: E731
    if look == "night":
        r = random.Random(4)
        for i in range(20):
            if sin(t * (1 + i % 2) + i * .37) > -.5:
                d.point((r.randint(x0, x1), r.randint(y0, y0 + 24)), fill=T(mix("#7c90c8", "#ffffff", r.random())))
    sx, sy = x0 + (11 if look in ("dawn", "night") else 23), y0 + {"day": 11, "dawn": 19, "dusk": 19, "night": 11}[look]
    d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=T(sun))
    if look == "night":
        d.ellipse([sx - 1, sy - 4, sx + 5, sy + 2], fill=T(mix(top, low, .2)))
    for a, b, s in ((2, 15, 1.0), (24, 8, .7)):
        x = x0 - 8 + (a + 48 * t) % 48
        for dx, dy, rr in ((-4, 0, 3), (0, -1.4, 3.4), (4, 0, 2.8)):
            d.ellipse([x + (dx - rr) * s, y0 + b + (dy - 1.6) * s, x + (dx + rr) * s, y0 + b + (dy + 1.6) * s], fill=T(mix(low, "#ffffff", .5 if look in ("day", "dawn") else .1)))
    base, F, Fd = y1 + 1, T(far), T(mix(far, "#000000", .16))
    d.rectangle([x0 - 1, base - 19, x1 + 1, base], fill=F)  # the town: walls, a dome, two towers
    d.pieslice([x0 + 9, base - 28, x0 + 21, base - 12], 180, 360, fill=Fd)
    d.line([(x0 + 15, base - 31), (x0 + 15, base - 28)], fill=Fd)
    for x, h in ((x0 + 3, 29), (x0 + 27, 33)):
        d.rectangle([x, base - h, x + 3, base], fill=Fd)
        d.polygon([(x - 1, base - h), (x + 1.5, base - h - 5), (x + 4, base - h)], fill=F)
        d.point((x + 1, base - h + 4), fill=(255, 210, 110) if lit else T(mix(far, "#000000", .4)))
    dim = {"day": .06, "dawn": .25, "dusk": .35, "night": .66}[look]
    shade = "#101a34" if look == "night" else low
    for x, w, h, col in ((x0 - 5, 20, 13, "#b8443a"), (x0 + 17, 20, 15, "#3a7a94")):  # tents
        for i in range(w + 1):
            f = 1 - abs(i - w / 2) / (w / 2)
            yy = base - h - 4 + int(round((1 - f) * 6))
            d.line([(x + i, yy), (x + i, base - h + 6)], fill=T(mix(col if (i // 3) % 2 else "#eadcbc", shade, dim)))
            d.point((x + i, base - h + 7 - (i % 3 == 0)), fill=T(mix("#e0b040", shade, dim)))
        d.rectangle([x + 2, base - h + 8, x + w - 2, base], fill=T(mix("#4a3020", shade, dim * .6)))
        for i in range(4, w - 3, 4):
            d.ellipse([x + i, base - 4, x + i + 2, base - 2], fill=T(mix(("#d8803a", "#a8b04a", "#c04a5a")[i // 4 % 3], shade, dim * .8)))
    n = 9  # flags on a string
    for i in range(n):
        fx = x0 + i * (x1 - x0) / (n - 1)
        fy = y0 + 17 + 4 * (1 - ((i - 4) / 4) ** 2)
        d.point((fx, fy), fill=T("#3a2414"))
        d.line([(fx, fy + 1), (fx + .8 * sin(t * 2 + i * .2), fy + 3)], fill=T(mix(("#d84a3a", "#e8c040", "#4a9ad0", "#6aa84a")[i % 4], shade, dim)))
    return np.asarray(im).astype(np.float64)


def glaze(p, L, look, t):
    m = p.glass
    p.rgb[m] = bazaar(L, look, t)[m]
    p.em[m], p.gl[m], p.nx[m], p.ny[m] = 1.0, 0, 0, 0


# ------------------------------------------------------------------ far-off goods

def vase(o, x, b, w=13, h=21, col="#3a7a94"):
    m = x + w / 2 - .5
    o.cyl(m - 2.5, b - h + 2, m + 2.5, b - 11, col, gl=.6)
    o.rect(m - 4, b - h, m + 4, b - h + 1, mix(col, "#ffffff", .25), ny=-.5, gl=.7)
    o.ball(m, b - 8, w / 2 - .2, 7.6, col, gl=.7, y1=b - 1)
    for i in range(-5, 6):
        o.dot(m + i, b - 8 + (i % 2), "#f0d890", gl=.6, nx=i / 9)
    for sd in (-1, 1):
        o.line([(m + sd * 3, b - h + 4), (m + sd * 6, b - h + 6), (m + sd * 5, b - 13)], c(col) * .8, gl=.5)
    return w


def lamp(o, x, b, w=20, h=11):
    """A brass oil lamp."""
    m = x + 9
    o.ball(m, b - 5, 6.6, 3.6, GOLD, gl=1)
    o.line([(m + 5, b - 5), (m + 9, b - 8), (m + 11, b - 8)], GOLD, gl=1, ny=-.3, width=2)
    o.rect(m - 3, b - 2, m + 3, b - 1, "#a87a2a", gl=.8)
    o.poly([(m - 3, b - 8), (m, b - 11), (m + 3, b - 8)], GOLD, gl=1, ny=-.4)
    o.line([(m - 6, b - 7), (m - 9, b - 8), (m - 9, b - 4), (m - 6, b - 4)], "#a87a2a", gl=.8)
    return w


def rolls(o, x, b, w=20, h=16):
    """Rolled carpets, their ends to you."""
    for px, py, col in ((4, 4, "#a8322a"), (12, 4, "#3a5a8a"), (8, 11, "#8a5a9a")):
        o.ball(x + px, b - py, 4.2, 4.2, col, flat=.5)
        for r2, cc in ((2.8, "#f0d890"), (1.7, col), (.7, "#2a1a10")):
            o.ball(x + px, b - py, r2, r2, cc, flat=.3)
    return w - 3


def stock(p, x, x1, base, items):
    for gap, fn, *a in items:
        o = p.new()
        w = fn(o, x + gap, base, *a)
        if x + gap + w > x1 + 6:
            break
        p.comp(o, .60, (3, 2, .5))
        x += gap + w


J, B = g.jar, g.bottle


def shelves(p, L):
    x0, x1 = L.shelf
    x1 = min(x1, L.w + 3)
    top, foot = L.rows[0] - 29, L.counter + 2
    for i, x in enumerate(range(x0, x1 + 1, 9)):
        p.wood(x, top, min(x + 8, x1), foot, c("#301d12") * (.9 + .1 * ((i * 7) % 3)), seed=40 + i, across=False, amt=.4, gl=.04)
        p.rect(x, top, x, foot, "#180d07")
    yy = np.arange(p.h)[:, None]
    goods = ([(1, vase, 13, 21, "#a8483a"), (3, g.spices), (18, lamp), (2, vase)], [(1, rolls), (52, J, 13, 18, "honey", "gold", True), (3, vase)]) if L.phone else \
            ([(1, vase, 13, 22, "#3a8a8a"), (28, lamp), (2, B, 7, 24, "#4a1626")], [(0, vase, 11, 17, "#a8483a"), (36, rolls)])
    for i, y in enumerate(L.rows):
        t = top if i == 0 else L.rows[i - 1] + 4
        p.occ[:, max(0, x0):x1 + 1] *= np.where((yy >= t) & (yy < y), 1 - .5 * np.clip(1 - (yy - t) / 14.0, 0, 1), 1.0)
        stock(p, x0 + 6, x1 - 2, y, goods[i])
        o = p.new()
        o.wood(x0, y, x1, y + 3, c(OAK) * 1.1, seed=60 + i, amt=.5, gl=.25)
        o.rect(x0, y, x1, y, OAK_LT, ny=-.7, gl=.3)
        o.rect(x0, y + 3, x1, y + 3, OAK_DK, ny=.6)
        p.comp(o, 1, (0, 3, .5))
    o = p.new()
    o.wood(x0, top - 3, x0 + 4, foot + 3, c(OAK) * 1.05, seed=9, across=False, amt=.35)
    o.rect(x0 + 2, top, x0 + 2, foot, OAK_LT, nx=-.3, gl=.3)
    p.comp(o, .7, (2, 1, .35))


def counter(p, L):
    y, w = L.counter, L.w - 1
    o = p.new()
    o.wood(0, y, w, y + 5, "#b98550", seed=5, amt=.34, gl=.35)
    o.ny[y:y + 6, :] = -.6
    o.rect(0, y, w, y, "#e8b878", ny=-.8, gl=.4)
    o.rect(0, y + 6, w, y + 6, "#e8b878", ny=-.6, gl=.5)
    o.wood(0, y + 7, w, y + 8, "#85552f", seed=8, gl=.2)
    o.rect(0, y + 9, w, y + 9, "#2a190e", ny=.6)
    p.comp(o, .9, None)


# ------------------------------------------------------------------ who's in

def merchant(o, m, b, t, blink, lift):
    """The merchant of Nodes/npc_merchant from the waist up behind a counter at y = b: a gold turban with a ruby and a teal plume,
    a black beard, a purple robe with gold hems over a cream shirt, a gold sash, his hands on the wood."""
    br = round(.55 * sin(t) + .2)
    skin, robe, gold, beard, cream = "#c98d63", "#74429a", "#e4b448", "#33211c", "#efe4cc"
    sh = b - lift - br
    q = o.new()  # the robe
    yy, xx = np.mgrid[0:b - sh + 1, 0:49].astype(np.float64)
    u = (xx - 24) / 24
    half = np.minimum(1.0, .50 + .17 * np.sqrt(np.clip(yy, 0, None))) * 20.5
    s = np.abs(xx - 24) <= half
    q.put(m - 24, sh, s, c(robe) * (.88 + .22 * grain(49, b - sh + 1, 7, 2, 9))[..., None], nx=u * np.abs(u) * .95, ny=np.where(yy < 4, -.45, 0.0))
    o.comp(q, .38, None)
    q = o.new()  # the shirt down its front between gold hems
    q.poly([(m - 7, sh), (m + 7, sh), (m + 4, sh + 14), (m + 5, b), (m - 5, b), (m - 4, sh + 14)], cream)
    for y in range(sh + 8, b, 5):
        q.dot(m, y, "#a8742c")
    for sd in (-1, 1):
        q.line([(m + sd * 8, sh), (m + sd * 5, sh + 14), (m + sd * 6, b)], gold, width=2, nx=sd * .3, gl=.8)
        q.line([(m + sd * 9.5, sh + 1), (m + sd * 6.5, sh + 14), (m + sd * 7.5, b)], c(robe) * .6)
    o.comp(q, .7, None)
    q = o.new()  # the sash and its clasp
    q.poly([(m - 19, b - 8), (m + 19, b - 8), (m + 20, b), (m - 20, b)], gold, gl=.5)
    for x in range(m - 19, m + 20):
        for y in range(b - 8, b + 1):
            if 0 <= x < q.w and q.a[y, x]:
                uu = (x - m) / 20
                q.nx[y, x] = uu * abs(uu) * .8
                q.rgb[y, x] *= .80 if (x + 2 * y) % 7 == 0 else 1
    q.ball(m, b - 4, 3, 3, "#c8322e", gl=1)
    o.comp(q, .5, (0, 1, .3))
    for sd in (-1, 1):  # arms: wide sleeves with a gold hem, a hand on the wood
        X = lambda *v: [(m + sd * px, py) for px, py in v]  # noqa: E731
        q = o.new()
        q.poly(X((17, b - 11), (25, b - 11), (22, b - 3), (14, b - 3)), skin, nx=sd * .35)
        q.ball(m + sd * 16, b - 1.5, 5.6, 3.7, skin)
        for k in range(3):
            q.line([(m + sd * 16 - 3 + k * 2.6, b), (m + sd * 16 - 3 + k * 2.6, b + 1)], c(skin) * .68, ny=.4)
        q.dot(m + sd * 16 - 1, b - 1, gold, gl=1)
        q.dot(m + sd * 16, b - 1, "#38b8a8", gl=1)
        o.comp(q, .42, (0, 2, .3))
        q = o.new()
        q.poly(X((11, sh + 1), (18, sh + 2), (23.5, sh + 8), (29, b - 11), (15, b - 9), (13.5, sh + 11)), robe, nx=sd * .3)
        q.poly(X((21, sh + 5), (23.5, sh + 8), (29, b - 11), (25.5, b - 10.5)), c(robe) * .84, nx=sd * .65)
        q.line(X((17, sh + 8), (19, b - 14)), c(robe) * .7)
        q.line(X((15, b - 10), (29, b - 12)), gold, nx=sd * .2, gl=.8, width=2)
        o.comp(q, .42, (0, 2, .35))
    hy = sh - 8  # the head
    q = o.new()
    q.rect(m - 4, hy + 8, m + 4, hy + 11, c(skin) * .75)
    o.comp(q, .45, None)
    q = o.new()
    for sd in (-1, 1):
        q.ball(m + sd * 11, hy + 1, 2.2, 2.8, skin)
        q.dot(m + sd * 12, hy + 4, gold, gl=1)
    q.ball(m, hy, 10.4, 10.6, skin, gl=.2)
    q.poly([(m - 10, hy + 1), (m - 7.5, hy + 5), (m + 7.5, hy + 5), (m + 10, hy + 1), (m + 9.5, hy + 8), (m + 5, hy + 13), (m, hy + 16), (m - 5, hy + 13), (m - 9.5, hy + 8)], beard)
    for y in range(int(hy), int(hy) + 17):
        for x in range(m - 11, m + 12):
            if q.a[y, x] and np.abs(q.rgb[y, x] - c(beard)).sum() < 1:
                q.nx[y, x], q.ny[y, x] = (x - m) / 12 * .8, max(0, (y - hy - 6) / 14)
                q.rgb[y, x] *= 1.5 if (x * 2 + y) % 5 == 0 else 1
    for sd in (-1, 1):
        q.ball(m + sd * 6.6, hy + 3, 2.0, 1.4, "#d8866a", flat=.5)
        ex = m + sd * 4.4
        if blink:
            q.line([(ex - 1, hy + 1), (ex + 1, hy + 1)], "#6a3e28")
        else:
            q.rect(ex - 1.5, hy - 1, ex + 1.4, hy + 1, "#f0e4d4")
            q.rect(ex - .5, hy - 1, ex + .5, hy + 1, "#1c120c")
            q.dot(ex - .5, hy - 1, "#ffffff", em=.5)
        q.line([(ex - 2.4, hy - 2.6 - (sd > 0) * .8), (ex + 2.4, hy - 2.6 - (sd < 0) * .8)], beard)
    q.ball(m, hy + 3, 2.3, 2.1, mix(skin, "#d8805a", .4), gl=.3)
    q.line([(m - 1.6, hy + 9), (m + 1.6, hy + 9)], "#c0624e")
    for sd in (-1, 1):  # the moustache, waxed up at its ends
        q.ball(m + sd * 3.2, hy + 6.2, 3.4, 1.7, mix(beard, "#8a6248", .55))
        q.line([(m + sd * 6, hy + 6.2), (m + sd * 8.6, hy + 4.6), (m + sd * 9.4, hy + 2.8)], mix(beard, "#8a6248", .55))
    o.comp(q, .36, (0, 3, .35))
    ty = hy - 12  # the turban: wound cloth, a plume in a ruby brooch
    q = o.new()
    lean = .7 * sin(t + .2)
    for k in range(9):  # the plume: curls up out of the brooch and over
        px, py = m + 1 + k * .25 + max(0, k - 4) * .9 + lean * k / 8, ty - 5 - k * 1.15 + max(0, k - 5) ** 2 * .22
        q.ball(px, py, 2.6 - abs(k - 4) * .22, 1.9, mix("#1f8a88", "#5fe0cc", k / 8), gl=.2)
    q.line([(m + 1, ty - 6), (m + 2, ty - 10), (m + 5 + lean, ty - 13)], "#c8fff0")
    o.comp(q, .5, None)
    q = o.new()
    q.ball(m, ty, 13.6, 8.0, gold, gl=.3)
    q.ball(m - 1, ty - 4, 9.6, 5.4, mix(gold, "#fff0b8", .25), gl=.3)
    q.ball(m, ty + 4.5, 12.6, 3.6, mix(gold, "#8a5a20", .10), gl=.3)
    for sd in (-1, 1):  # the folds, wound towards the brooch
        for x1, y1, x2, y2 in ((12.5, 3, 3, 3.4), (11, -2.4, 3, 1), (7, -6.4, 2, -1.4)):
            q.line([(m + sd * x1, ty + y1), (m + sd * (x1 + x2) / 2, ty + (y1 + y2) / 2 - 1), (m + sd * x2, ty + y2)], c(gold) * .70)
    q.ball(m, ty + 1, 3.4, 3.6, "#a87a2a", gl=.8)
    q.ball(m, ty + 1, 2.2, 2.4, "#d8322e", gl=1)
    q.dot(m - 1, ty, "#ffc8b8", em=.4)
    o.comp(q, .42, (0, 3, .45))


def strongbox(o, x, b, t):
    """His takings: an open box of coins, a purse, and the parrot on its lid's edge."""
    q = o.new()
    q.wood(x, b - 8, x + 19, b, "#7a4826", seed=3, gl=.3)
    for a in (x, x + 9, x + 18):
        q.rect(a, b - 8, a + 1, b, GOLD, gl=.9)
    q.rect(x, b - 9, x + 19, b - 8, "#a87040", ny=-.5, gl=.3)
    for i, (dx, dy) in enumerate(((3, 0), (7, -1), (11, 0), (15, -1), (5, -2), (9, -3), (13, -2))):
        q.ball(x + dx + .5, b - 10 + dy, 2.2, 1.4, "#f2c84a", gl=1)
        q.dot(x + dx, b - 11 + dy, "#fff0b0", em=.35 if sin(t * 2 + i * .3) > .75 else 0)
    o.comp(q, .5, None)


def parrot(o, x, b, t):
    bob = 1 if .30 < t < .36 or .42 < t < .48 else 0
    grn, dk = "#3aa84a", "#1f6a3a"
    q = o.new()
    q.poly([(x + 2, b - 4), (x + 5, b - 3), (x + 9, b + 7), (x + 7, b + 8)], "#2a5ab0", nx=.3)
    q.ball(x, b - 6, 4.6, 6.6, grn, gl=.2)
    q.ball(x + 2, b - 5, 3, 5.2, dk)
    q.line([(x + 1, b - 1), (x + 4, b + 2)], "#d83a2e", width=2)
    q.line([(x + 1, b - 6), (x + 3, b - 2)], "#f0c83a")
    q.ball(x - 1.5, b - 14 + bob, 4.2, 4.0, "#d83a2e", gl=.2)
    q.ball(x - 3.4, b - 13.6 + bob, 1.8, 1.8, "#f4ece0")
    q.dot(x - 3, b - 14.4 + bob, "#1c120c")
    q.poly([(x - 5, b - 14 + bob), (x - 8, b - 12 + bob), (x - 7, b - 9.6 + bob), (x - 4.6, b - 11 + bob)], "#f0b83a", nx=-.3, gl=.5)
    for d in (-2, 1):
        q.rect(x + d, b, x + d + 1, b, "#c8a070")
    o.comp(q, .42, None)


# ------------------------------------------------------------------ the whole

class Booth:
    def __init__(self, kind):
        self.L = L = Lay(kind)
        p = self.p = Pad(L.w, L.h)
        boards(p, L)
        shelves(p, L)
        arch(p, L)
        counter(p, L)

    def frame(self, look, i):
        t, L = i / N, self.L
        amb, col, win, lamp_k = LOOKS[look]
        p = self.p.copy()
        p.glass = self.p.glass
        glaze(p, L, look, t)
        o = p.new()
        merchant(o, L.keeper, L.counter + 1, t, i in (20, 21), L.lift)
        p.comp(o, 1, (5, 2, .45))
        if L.box:
            o = p.new()
            strongbox(o, L.box, L.counter + 3, t)
            parrot(o, L.box + 13, L.counter - 6, t)
            p.comp(o, 1, (3, 1, .35))
        p.occ[L.counter + 1:L.counter + 6, L.keeper - 23:L.keeper + 23] *= .86
        x0, y0, x1, y1 = L.arch
        wx, wy = (x0 + x1) / 2, (y0 + y1) / 2
        lx, ly = L.lamp
        f = 1 + .08 * sin(t * 2) + .05 * sin(t * 5)
        sw = .8 * sin(t)
        o = p.new()
        o.line([(lx, 0), (lx + sw, ly - 4)], "#6a6058", gl=.6)
        g.lantern(o, int(round(lx - 5 + sw)), ly + 17, min(1.0, .35 + lamp_k * .5))
        p.comp(o, .5, None)
        lights = [Light(wx, wy, 34, 150, 100, col, win, .10, .30), Light(lx + .5, ly + 8, 26, 130, 100, (1.0, .66, .34), lamp_k * f, .18, .30)]
        rgb, glow, src = light(p, amb, lights)
        y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)
        halo = np.clip(1 - np.sqrt((x - wx) ** 2 + ((y - wy) * .8) ** 2) / 60, 0, 1)
        rgb = rgb + (halo * halo * {"night": 14, "dawn": 40, "day": 34, "dusk": 44}[look] * ~p.glass)[..., None] * np.array(col)
        for rad, k in ((1.5, .22), (6, .30)):
            b = np.asarray(src.filter(ImageFilter.GaussianBlur(rad))).astype(np.float64)
            rgb = rgb + b * k * (1 - p.em[..., None])
        return finish(rgb + glow, L.w, L.h).convert("RGBA")


def frames(kind, look):
    b = Booth(kind)
    return [b.frame(look, i) for i in range(N)]


def specs(draw):
    """Yields (spec name, its BackdropFx spec, frames). draw: jobs.ahead's."""
    for kind, suffix in KINDS.items():
        for look in LOOKS:
            f = draw(frames, kind, look)
            yield "trading_booth_living_" + look + suffix, {"scene_w": f[0].width, "scene_h": f[0].height, "loops": [
                ("living_trading_booth_%s%s" % (look, suffix), 0, 0, FPS, f)]}, f


def fronts(w=122, h=200):
    """look -> the counter's front: planks, a skirting at the foot. trading.uss shades it under the counter's lip."""
    out = {}
    for look, (amb, col, win, k) in LOOKS.items():
        p = Pad(w, h)
        for i, x in enumerate(range(0, w, 11)):
            p.wood(x, 0, x + 10, h - 1, c("#85552f") * (.88 + .07 * ((i * 5) % 4)), seed=71 + i, across=False, amt=.34, gl=.08)
            p.rect(x, 0, x, h - 1, c("#85552f") * .42, nx=.4)
            p.rect(x + 1, 0, x + 1, h - 1, c("#85552f") * 1.3, nx=-.5, gl=.1)
        p.rect(0, h - 8, w - 1, h - 1, "#5c381e", gl=.1)
        p.rect(0, h - 8, w - 1, h - 8, OAK_LT, ny=-.6)
        lamps = [Light(w * .4, h - 180, 40, 190, 210, (1.0, .72, .42), k * .7), Light(w * .2, h - 170, 50, 180, 190, col, win * .5)]
        out[look] = finish(light(p, amb, lamps)[0], w, h).convert("RGBA")
    return out
