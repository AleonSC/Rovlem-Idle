"""Mockup: the Shop's general store redrawn with the pantry's lit canvas (Tools/ArtGen/art/living_pantry_kit.py): a striped awning,
teal boards, a shop window on the street, a lantern, and a counter with the shopkeeper, his shelves and the cat. The left is bare
boards: the page's cabinet (pieces.py) stands there. wide 540x290, as today's scene; tall 160x287, a phone's whole page. frame(look, i) gives the picture; the shopkeeper and the cat are drawn on it."""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art import living_pantry_goods as g  # noqa: E402
from art.living_pantry_kit import TAU, Light, Pad, c, finish, grain, light, mix, smooth  # noqa: E402

N = 48
WAL, WAL_DK, WAL_LT, GOLD = "#6e4224", "#3c2212", "#a26c3c", "#d8a840"
TEAL, RED, CREAM = "#2f5558", "#b23a2e", "#e6d7b4"
# ambient, the window's colour, its strength, the lanterns' strength
LOOKS = {"night": ((.30, .32, .48), (.50, .64, 1.0), .55, 1.45), "dawn": ((.46, .42, .48), (1.0, .76, .60), .85, .95),
         "day": ((.62, .60, .55), (1.0, .95, .82), .92, .30), "dusk": ((.40, .33, .38), (1.0, .56, .32), .90, 1.25)}


class Lay:
    def __init__(self, tall):
        self.tall = tall
        self.w, self.h = (160, 287) if tall else (540, 290)
        self.cx = 47 if tall else 413  # the lantern by the counter: shadows fall away from it
        if tall:
            self.awn, self.stripe = 15, 9
            self.counter, self.cx0, self.cx1 = 210, -4, 164
            self.win = (12, 160, 40, 198)
            self.shelf = (52, 164, (170, 195))
            self.lamps = ((47, 159),)
            self.keeper, self.cat, self.floor = 92, 126, 276
        else:
            self.awn, self.stripe = 25, 14
            self.counter, self.cx0, self.cx1 = 107, 364, 530
            self.win = (370, 42, 402, 90)
            self.shelf = (424, 534, (62, 88))
            self.lamps = ((413, 46),)
            self.keeper, self.cat, self.floor = 446, 474, 264


# ------------------------------------------------------------------ the room

def boards(p, L):
    """Teal tongue and groove, a gold-lined rail under the awning."""
    for i, x in enumerate(range(0, L.w, 11)):
        k = .90 + .07 * ((i * 5) % 4)
        p.wood(x, 0, x + 10, L.h - 1, c(TEAL) * k, seed=11 + i, across=False, amt=.22, gl=.10)
        p.rect(x, 0, x, L.h - 1, c(TEAL) * .45, nx=.4)
        p.rect(x + 1, 0, x + 1, L.h - 1, c(TEAL) * 1.35, nx=-.5, gl=.2)


def awning(p, L):
    """Red and cream canvas, a fold in every stripe, a gold cord and a scalloped edge with a trim."""
    o, s, y1 = p.new(), L.stripe, L.awn
    y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)
    off = (L.w // 2 - s // 2) % (2 * s)
    band = np.floor((x - off) / s).astype(int)
    u = ((x - off) % s) / s * 2 - 1 + 1.0 / s
    drop = y1 + (s * .52) * np.sqrt(np.clip(1 - u * u, 0, 1))
    m = y <= drop
    col = np.where((band % 2 == 0)[..., None], c(RED), c(CREAM))
    col = col * (.93 + .10 * grain(L.w, L.h, 5, 1.6, 7))[..., None]
    col = col * (1.02 - .34 * np.clip(1 - y / (y1 * .75), 0, 1))[..., None]
    o.put(0, 0, m, col, nx=u * np.abs(u) * .75, ny=np.where(y > y1, .35, -.12), gl=.06)
    seam = m & (np.abs(np.abs(u) - 1) < 2.0 / s)
    o.rgb[seam] *= .74
    edge = m & (drop - y < 2.2) & (y > y1 - 1)
    o.rgb[edge] = np.where((band % 2 == 0)[..., None], c("#8a261e"), c("#c9b07c"))[edge]
    for xx in range(L.w):  # the cord the scallops hang from
        o.dot(xx, y1 - 1, "#f2cc70" if xx % 3 else "#a87a2a", ny=-.4, gl=.9)
        o.dot(xx, y1, "#b88430" if xx % 3 else "#7a5418", ny=.4, gl=.6)
    p.comp(o, .75, (0, 7, .62), 4)


def stock(p, x, x1, base, L, items):
    """Things in a row on a shelf from x, as many as fit before x1."""
    x1 = min(x1, p.w - 2)
    for gap, fn, *a in items:
        o = p.new()
        if x + gap + (a[0] if a and isinstance(a[0], int) else 14) > x1:
            break
        w = fn(o, x + gap, base, *a)
        if x + gap + w > x1:
            break
        p.comp(o, .60, ((-3 if x < L.cx else 3), 2, .5))
        x += gap + w


def unit(p, x0, x1, rows, L, goods, foot=None):
    """A walnut shelf unit: posts, a boarded back in shadow, boards with a gold lip, what stands on them."""
    top = rows[0] - 27
    foot = foot or rows[-1]
    back = c("#2a1a0f")
    for i, x in enumerate(range(x0, x1 + 1, 9)):
        p.wood(x, top, min(x + 8, x1), foot, back * (.9 + .1 * ((i * 7) % 3)), seed=40 + i, across=False, amt=.4, gl=.04)
        p.rect(x, top, x, foot, back * .5)
    for i, y in enumerate(rows):
        t = top if i == 0 else rows[i - 1] + 4
        yy = np.arange(p.h)[:, None]
        k = np.where((yy >= t) & (yy < y), 1 - .5 * np.clip(1 - (yy - t) / 14.0, 0, 1), 1.0)
        p.occ[:, max(0, x0):x1 + 1] *= k
        if goods[i % len(goods)]:
            stock(p, max(x0, -2) + 5, x1 - 4, y, L, goods[i % len(goods)])
        o = p.new()
        o.wood(x0, y, x1, y + 3, c(WAL) * 1.2, seed=60 + i + x0, amt=.5, gl=.25)
        o.rect(x0, y, x1, y, c(WAL_LT) * 1.2, ny=-.7, gl=.3)
        o.rect(x0, y + 2, x1, y + 2, GOLD, ny=-.2, gl=.9)
        o.rect(x0, y + 3, x1, y + 3, WAL_DK, ny=.6)
        p.comp(o, 1, (0, 3, .5))
    for a in (x0, x1 - 4):
        o = p.new()
        o.wood(a, top - 3, a + 4, foot + 3, c(WAL) * 1.1, seed=a + 9, across=False, amt=.35)
        for j in range(5):
            if 0 <= a + j < p.w:
                o.nx[:, a + j] = (j - 2) / 2 * .7
        o.rect(a + 2, top, a + 2, foot, c(WAL_LT) * 1.15, nx=-.3, gl=.3)
        p.comp(o, .7, (2, 1, .35))
    o = p.new()  # the crown
    o.wood(x0 - 2, top - 5, x1 + 2, top - 1, c(WAL) * 1.25, seed=x0 + 3, amt=.4, gl=.2)
    o.rect(x0 - 2, top - 5, x1 + 2, top - 5, c(WAL_LT) * 1.2, ny=-.7, gl=.3)
    o.rect(x0 - 1, top - 2, x1 + 1, top - 2, GOLD, gl=.9)
    p.comp(o, .8, (0, 4, .5))


def wall_window(p, L):
    """The shop window's frame: walnut, an arched head, a sill with a pot of geraniums. The street is painted per frame."""
    x0, y0, x1, y1 = L.win
    m, r = (x0 + x1) / 2, (x1 - x0) / 2
    y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)

    def shape(e):
        return ((x >= x0 - e) & (x <= x1 + e) & (y >= y0 + r) & (y <= y1 + e)) | ((np.sqrt((x - m) ** 2 + (y - y0 - r) ** 2) <= r + e + .3) & (y <= y0 + r))
    o = p.new()
    for e, col in ((5, WAL_DK), (4, WAL), (2, WAL_LT), (1, WAL_DK)):
        k = c(col) * (.9 + .2 * grain(L.w, L.h, 9, 3, 3))[..., None]
        s = shape(e)
        o.put(0, 0, s, k, nx=np.where(s, np.clip((x - m) / (r + 5), -1, 1) * .5, 0), ny=np.where(y < y0 + r, -.3, 0.0), gl=.2)
    o.rect(x0 - 8, y1 + 4, x1 + 8, y1 + 7, c(WAL) * 1.2, gl=.2)
    o.rect(x0 - 8, y1 + 4, x1 + 8, y1 + 4, WAL_LT, ny=-.7, gl=.3)
    o.poly([(m - 3, y0 - 7), (m + 3, y0 - 7), (m + 2, y0), (m - 2, y0)], GOLD, gl=1, ny=-.3)
    p.comp(o, .6, (0, 4, .5))
    p.glass = shape(0)


def street(L, look, t):
    """What the window shows: roofs across the street, a lamp post, chimneys, the hour's sky."""
    x0, y0, x1, y1 = L.win
    top, low, sun, far, near, lit = {"day": ("#4f9fe0", "#cfeaf4", "#fff6c8", "#8ea4b4", "#a8694a", 0), "dawn": ("#7f8fd0", "#ffd2a8", "#fff0c0", "#9a88ac", "#8a5a56", 1),
                                     "dusk": ("#5a3f86", "#ff9a52", "#ffd890", "#7a4a74", "#5e3a44", 1), "night": ("#101a44", "#33508a", "#f2f0dc", "#22345e", "#1c2442", 1)}[look]
    k = smooth(y0, y1 - 10, np.arange(L.h).astype(np.float64))[:, None, None]
    im = Image.fromarray(np.clip(np.zeros((L.h, L.w, 3)) + c(top) * (1 - k) + c(low) * k, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    T = lambda v: tuple(int(q) for q in np.clip(c(v), 0, 255))  # noqa: E731
    if look == "night":
        r = random.Random(4)
        for i in range(22):
            if math.sin(TAU * (t * (1 + i % 2) + i * .37)) > -.5:
                d.point((r.randint(x0, x1), r.randint(y0, y0 + 26)), fill=T(mix("#7c90c8", "#ffffff", r.random())))
    sx, sy = x0 + (10 if look in ("dawn", "night") else 22), y0 + {"day": 11, "dawn": 20, "dusk": 21, "night": 11}[look]
    d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=T(sun))
    if look == "night":
        d.ellipse([sx - 1, sy - 4, sx + 5, sy + 2], fill=T(mix(top, low, .2)))
    for a, b, s in ((0, 16, 1.0), (20, 9, .7)):  # clouds
        x = x0 - 8 + (a + 48 * t) % 48
        for dx, dy, rr in ((-4, 0, 3), (0, -1.4, 3.4), (4, 0, 2.8)):
            d.ellipse([x + (dx - rr) * s, y0 + b + (dy - 1.6) * s, x + (dx + rr) * s, y0 + b + (dy + 1.6) * s], fill=T(mix(low, "#ffffff", .5 if look in ("day", "dawn") else .1)))
    base = y1 - 2
    for a, w, h in ((-3, 11, 22), (8, 9, 27), (17, 12, 20), (27, 12, 25)):  # far roofs
        x = x0 + a
        d.rectangle([x, base - h + 6, x + w, base], fill=T(far))
        d.polygon([(x - 1, base - h + 6), (x + w / 2, base - h), (x + w + 1, base - h + 6)], fill=T(mix(far, "#000000", .18)))
    for a, w, h, wall, roof in ((-4, 15, 15, "#d8c49a", near), (13, 11, 11, "#b9a27c", mix(near, "#304050", .35)), (25, 14, 17, "#cdb288", near)):
        x = x0 + a
        w2 = mix(wall, low if look != "night" else "#101a34", .15 if look == "day" else .35 if look != "night" else .72)
        d.rectangle([x, base - h + 6, x + w, y1 + 1], fill=T(w2))
        d.polygon([(x - 2, base - h + 6), (x + 2, base - h), (x + w - 2, base - h), (x + w + 2, base - h + 6)], fill=T(roof))
        d.line([(x + w / 2, base - h + 7), (x + w / 2, y1)], fill=T(mix(w2, "#3a2414", .6)))
        for q in (3, w - 4):
            d.rectangle([x + q, base - h + 9, x + q + 1, base - h + 11], fill=(255, 210, 110) if lit else (92, 110, 122))
        d.rectangle([x + w - 3, base - h - 3, x + w - 2, base - h], fill=T(mix("#6a5a50", far, .3)))
    return np.asarray(im).astype(np.float64)


def glaze(p, L, look, t):
    x0, y0, x1, y1 = L.win
    m = p.glass
    p.rgb[m] = street(L, look, t)[m]
    p.em[m], p.gl[m], p.nx[m], p.ny[m] = 1.0, 0, 0, 0
    y, x = np.mgrid[0:L.h, 0:L.w]
    lead = m & ((np.abs(x - (x0 + x1) // 2) < 1) | ((y - y0 - (x1 - x0) // 2) % 15 == 0))
    p.rgb[lead] = c({"day": "#4a3020", "dawn": "#44303a", "dusk": "#341c22", "night": "#0c0e1c"}[look])


def counter(p, L):
    """An oak top seen a little from above over a panelled walnut front."""
    x0, x1, y = max(0, L.cx0), min(L.w - 1, L.cx1), L.counter
    o = p.new()
    o.wood(x0, y, x1, y + 5, "#b98550", seed=5, amt=.34, gl=.35)
    o.ny[y:y + 6, x0:x1 + 1] = -.6
    o.rect(x0, y, x1, y, "#d8a868", ny=-.8, gl=.4)
    o.rect(x0, y + 6, x1, y + 6, "#efc88a", ny=-.6, gl=.5)
    o.wood(x0, y + 7, x1, y + 9, "#8a5830", seed=8, gl=.2)
    o.rect(x0, y + 10, x1, y + 10, WAL_DK, ny=.6)
    o.wood(x0, y + 11, x1, L.floor, c(WAL) * .95, seed=21, amt=.3)
    for px in range(x0 + 4, x1 - 30, 40):
        o.rect(px, y + 17, px + 34, L.floor - 8, c(WAL_DK) * .8)
        o.wood(px + 2, y + 19, px + 32, L.floor - 10, c(WAL) * 1.2, seed=px, amt=.4)
        o.rect(px + 2, y + 19, px + 32, y + 19, WAL_LT, ny=-.6)
        o.rect(px + 5, y + 22, px + 29, y + 22, GOLD, gl=.8)
    o.rect(x0, L.floor - 4, x1, L.floor, WAL_DK)
    p.comp(o, .8, None)
    p.occ[y + 11:y + 18, x0:x1 + 1] *= np.linspace(.45, .95, 7)[:, None]


def floor(p, L):
    r = random.Random(3)
    for j, y in enumerate(range(L.floor, L.h, 7)):
        x = -r.randint(0, 40)
        while x < L.w:
            w = r.randint(44, 80)
            p.wood(max(0, x), y, min(L.w - 1, x + w), y + 6, c("#6a4526") * r.uniform(.85, 1.1), seed=200 + j * 9 + x % 13, amt=.4, gl=.15)
            if 0 <= x < L.w:
                p.rect(x, y, x, y + 6, "#2c1a0e")
            x += w
        p.rect(0, y, L.w - 1, y, "#2c1a0e")
    p.ny[L.floor:, :] = -.5
    p.occ[L.floor:L.floor + 9] *= np.linspace(.45, 1, 9)[:min(9, L.h - L.floor), None]


# ------------------------------------------------------------------ goods the pantry hasn't got

def books(o, x, b, n=5, seed=1):
    r, px = random.Random(seed), x
    for i in range(n):
        w, h, col = r.choice((4, 5, 5)), r.randint(16, 22), r.choice(("#7a2e36", "#2e5a6a", "#4a6a34", "#8a6a30", "#5a3a6a", "#a8562a"))
        o.cyl(px, b - h, px + w - 1, b - 1, col, gl=.3)
        for y in (b - h + 3, b - 5):
            o.rect(px, y, px + w - 1, y, "#e0b050", gl=.8)
        px += w
    return px - x


def flask(o, x, b, col="#b04a9a", w=15, h=20):
    m = x + w / 2 - .5
    o.rect(m - 2, b - h + 2, m + 2, b - 11, "#9ab4b8", gl=1)
    o.ball(m, b - 7, w / 2 - .3, 6.6, col, gl=1, y1=b - 1)
    o.ball(m, b - 10, w / 2 - 2, 2, mix(col, "#ffffff", .45), gl=1)
    o.line([(m - 5, b - 7), (m - 4, b - 10)], "#ffffff", gl=1)
    o.rect(m - 2, b - h - 1, m + 2, b - h + 2, "#b88850", gl=.2)
    return w


def clock(o, x, b, w=17, h=22):
    m = x + 8
    o.poly([(x, b - 1), (x, b - 14), (m, b - 22), (x + 16, b - 14), (x + 16, b - 1)], "#7a4826", gl=.3)
    o.ball(m, b - 11, 5.4, 5.4, GOLD, gl=1, flat=.5)
    o.ball(m, b - 11, 4.2, 4.2, "#f2e8d0", flat=.1)
    o.line([(m, b - 11), (m, b - 14)], "#2a1a10")
    o.line([(m, b - 11), (m + 2, b - 10)], "#2a1a10")
    o.rect(x - 1, b - 2, x + 17, b - 1, "#a06a3a", ny=-.5)
    return w + 1


J, B = g.jar, g.bottle
GREEN, WINE = "#24503a", "#4a1626"
BAY = ([(1, flask, "#3f8ac0"), (2, J, 13, 18, "strawberry", "red", True), (2, books, 5, 3), (3, g.teapot, 23, 15), (3, flask, "#c04a7a"), (2, J, 13, 17, "lemon", "gold", True)],
       [(1, B, 7, 24, GREEN), (38, B, 7, 25, WINE), (4, clock), (3, J, 13, 18, "pickle", "green", True), (2, flask, "#5aa84a")])
BAY_T = ([(0, J, 13, 18, "honey", "gold", True), (2, books, 4, 3), (3, flask, "#c04a7a"), (2, J, 13, 17, "strawberry", "red", True), (2, B, 7, 24, GREEN), (1, B, 7, 22, WINE)],
         [(1, flask, "#3f8ac0"), (36, J, 13, 18, "pickle", "green", True), (3, clock)])


# ------------------------------------------------------------------ who's in

def keeper(o, m, b, t, blink):
    """The shopkeeper from the waist up behind a counter at y = b: ginger moustache, spectacles, a green apron, hands on the wood."""
    br = round(.55 * math.sin(TAU * t) + .2)  # breathing
    skin, hair, shirt, apron = "#e2a57c", "#b05a26", "#dccaa2", "#3d6b4c"
    sh = b - 33 - br
    q = o.new()  # the body
    yy, xx = np.mgrid[0:b - sh + 1, 0:47].astype(np.float64)
    u = (xx - 23) / 23
    half = np.minimum(1.0, .50 + .17 * np.sqrt(np.clip(yy, 0, None))) * np.where(yy > 12, 1.0, 1.0) * 19.5
    s = np.abs(xx - 23) <= half
    fold = .92 + .16 * grain(47, b - sh + 1, 7, 2, 7)
    q.put(m - 23, sh, s, c(shirt) * fold[..., None], nx=u * np.abs(u) * .95, ny=np.where(yy < 4, -.45, 0.0))
    for k in range(-5, 6):  # its thin stripes
        px = m + k * 4
        q.a[0, 0] = q.a[0, 0]
        for y in range(sh + 5, b):
            if q.a[y, px] and abs(k) != 0:
                q.rgb[y, px] = q.rgb[y, px] * .86 + c("#7a5a3a") * .06
    o.comp(q, .38, None)
    q = o.new()  # the apron: a bib, straps, a pocket with a pencil
    q.poly([(m - 9, sh + 12), (m + 9, sh + 12), (m + 14, b), (m - 14, b)], apron)
    for y in range(sh + 11, b + 1):
        for x in range(m - 15, m + 16):
            if q.a[y, x]:
                uu = (x - m) / 15
                q.nx[y, x] = uu * abs(uu) * .7
                q.rgb[y, x] *= .92 + .14 * (((x * 3 + y) % 7) / 7)
    q.line([(m - 9, sh + 12), (m - 11, sh + 1)], c(apron) * .9, width=2)
    q.line([(m + 9, sh + 12), (m + 11, sh + 1)], c(apron) * .9, width=2)
    q.rect(m - 9, sh + 12, m + 9, sh + 12, mix(apron, "#ffffff", .35), ny=-.5)
    q.rect(m - 9, sh + 14, m + 9, sh + 14, c(apron) * .7)
    q.rect(m + 2, sh + 18, m + 8, sh + 24, c(apron) * .78)
    q.rect(m + 2, sh + 18, m + 8, sh + 18, mix(apron, "#ffffff", .25))
    q.rect(m + 4, sh + 14, m + 4, sh + 18, "#f0b83a")
    q.dot(m + 4, sh + 13, "#3a2418")
    q.ball(m - 5, sh + 18, 1.6, 1.6, GOLD, gl=1)
    o.comp(q, .55, None)
    for sd in (-1, 1):  # arms: a sleeve rolled to the elbow under a red garter, a bare forearm down to the wood
        X = lambda *v: [(m + sd * px, py) for px, py in v]  # noqa: E731
        q = o.new()
        q.poly(X((19, sh + 17), (25, sh + 18), (21.5, b - 3), (14, b - 3)), skin, nx=sd * .35)
        q.poly(X((23, sh + 18), (25, sh + 18), (21.5, b - 3), (19.5, b - 3)), c(skin) * .84, nx=sd * .6)
        q.ball(m + sd * 15.5, b - 1.5, 5.6, 3.7, skin)
        for k in range(3):
            q.line([(m + sd * 15.5 - 3 + k * 2.6, b), (m + sd * 15.5 - 3 + k * 2.6, b + 1)], c(skin) * .7, ny=.4)
        o.comp(q, .42, (0, 2, .3))
        q = o.new()
        q.poly(X((11, sh + 1), (17, sh + 2), (22, sh + 7), (26, sh + 18), (17.5, sh + 19), (14, sh + 11)), shirt, nx=sd * .3)
        q.poly(X((20, sh + 5), (22, sh + 7), (26, sh + 18), (23.5, sh + 18)), c(shirt) * .86, nx=sd * .65)
        q.poly(X((16.5, sh + 17), (26, sh + 16), (26.5, sh + 19), (17, sh + 20)), c(shirt) * 1.08, nx=sd * .2, ny=-.2)
        q.line(X((15.5, sh + 12), (23.5, sh + 10)), "#a8322a", nx=sd * .3, width=2)
        o.comp(q, .42, (0, 2, .35))
    hy = sh - 9  # the head
    q = o.new()
    q.rect(m - 4, hy + 8, m + 4, hy + 13, c(skin) * .8)
    q.poly([(m - 7, sh + 1), (m, sh + 5), (m - 7, sh + 7)], "#a8322a", nx=-.3)  # a bow tie
    q.poly([(m + 7, sh + 1), (m, sh + 5), (m + 7, sh + 7)], "#a8322a", nx=.3)
    q.ball(m, sh + 4, 1.6, 1.8, "#c84a3a")
    o.comp(q, .45, None)
    q = o.new()
    for sd in (-1, 1):
        q.ball(m + sd * 11.5, hy + 1, 2.4, 3, skin)
        q.dot(m + sd * 11.5, hy + 1, c(skin) * .7)
        q.ball(m + sd * 10, hy - 3.5, 3, 4.6, hair)
    q.ball(m, hy, 10.6, 11.4, skin, gl=.22)
    for sd in (-1, 1):
        q.line([(m + sd * 10, hy - 7), (m + sd * 9.6, hy + 1)], hair, nx=sd * .6)
        q.ball(m + sd * 6.4, hy + 4, 2.3, 1.6, "#e08a72", flat=.5)
    for i in range(-3, 4, 2):  # what's left on top, combed over
        q.line([(m + i - 3, hy - 10), (m + i + 3, hy - 11)], mix(hair, skin, .25), ny=-.6)
    for sd in (-1, 1):  # eyes, brows, spectacles
        ex = m + sd * 4.5
        if blink:
            q.line([(ex - 1, hy), (ex + 1, hy)], "#7a4a34")
        else:
            q.rect(ex - .5, hy - 1.5, ex + .5, hy + .5, "#1c120c")
            q.dot(ex - .5, hy - 1.5, "#e8e0d8", em=.4)
        for i in range(20):
            a = TAU * i / 20
            q.dot(ex + math.cos(a) * 3.3, hy - .4 + math.sin(a) * 3.1, "#a8742c", ny=.1)
        q.line([(ex - 2.5, hy - 5.5 + (sd < 0)), (ex + 2.5, hy - 5.5 + (sd > 0))], hair, width=2)
    q.dot(m, hy - 1, "#a8742c")
    q.ball(m, hy + 3, 2.6, 2.1, mix(skin, "#e08a6a", .4), gl=.3)
    for sd in (-1, 1):  # the moustache
        q.ball(m + sd * 3.4, hy + 6.3, 4, 2.2, hair)
        q.ball(m + sd * 7.4, hy + 5.4, 1.9, 1.5, mix(hair, "#ffffff", .12))
        q.dot(m + sd * 9, hy + 4, hair)
    q.rect(m - 1, hy + 9, m + 1, hy + 9, "#a85a48")
    o.comp(q, .36, (0, 3, .35))


def cat(o, x, b, t):
    """The ginger tabby asleep on the counter: she breathes, an ear and her tail's tip twitch."""
    up = .6 * math.sin(TAU * t)
    fur, dk, lt = "#d07a34", "#9a4e1c", "#f0b478"
    q = o.new()
    q.ball(x + 13, b - 5 - up * .5, 12, 6.4 + up * .4, fur, y1=b)
    for i in range(5):
        q.line([(x + 6 + i * 4, b - 11 - up + abs(i - 2) * .8), (x + 7 + i * 4, b - 7)], dk, ny=-.4)
    tip = 1.5 if .55 < t < .62 or .68 < t < .72 else 0
    q.line([(x + 1, b - 2), (x + 4, b), (x + 12, b), (x + 15, b - 1 - tip)], mix(fur, dk, .35), width=3)
    q.dot(x + 15, b - 1 - tip, lt)
    q.ball(x + 21, b - 4, 5.4, 4.6, fur, y1=b)
    ear = 1 if .30 < t < .34 else 0
    q.poly([(x + 17, b - 7), (x + 17, b - 11 + ear), (x + 20, b - 8)], fur, ny=-.4)
    q.poly([(x + 22, b - 8), (x + 25, b - 11), (x + 25, b - 7)], fur, ny=-.4)
    q.dot(x + 18, b - 9 + ear, "#e8a08a")
    q.dot(x + 24, b - 9, "#e8a08a")
    q.line([(x + 18, b - 4), (x + 20, b - 4)], "#4a2410")
    q.line([(x + 23, b - 4), (x + 25, b - 4)], "#4a2410")
    q.ball(x + 21.5, b - 1.5, 2.4, 1.4, lt, y1=b)
    q.dot(x + 21.5, b - 3, "#c86a5a")
    o.comp(q, .42, None)


# ------------------------------------------------------------------ the whole

class Store:
    def __init__(self, tall=False):
        self.L = L = Lay(tall)
        p = self.p = Pad(L.w, L.h)
        boards(p, L)
        floor(p, L)
        x0, x1, rows = L.shelf
        unit(p, x0, x1, rows, L, BAY_T if tall else BAY, L.counter + 2)
        wall_window(p, L)
        awning(p, L)
        self.front = Pad(L.w, L.h)
        counter(p, L)

    def frame(self, look, i, who=True, items=True):
        t, L = i / N, self.L
        amb, col, win, lamp = LOOKS[look]
        p = self.p.copy()
        p.glass = self.p.glass
        glaze(p, L, look, t)
        if who:
            o = p.new()
            keeper(o, L.keeper, L.counter + 1, t, i in (20, 21))
            p.comp(o, 1, (5, 2, .45))
            o = p.new()
            cat(o, L.cat, L.counter + 4, t)
            p.comp(o, 1, (3, 1, .35))
            y = L.counter
            p.occ[y + 1:y + 6, L.keeper - 22:L.keeper + 22] *= .86
        x0, y0, x1, y1 = L.win
        wx, wy = (x0 + x1) / 2, (y0 + y1) / 2
        big = 1 if not L.tall else .62
        lights = [Light(wx, wy, 34, 190 * big, 120 * big, col, win, .10, .30)]
        for j, (lx, ly) in enumerate(L.lamps):
            f = 1 + .08 * math.sin(TAU * (t * 2 + j * .5)) + .05 * math.sin(TAU * (t * 5 + j))
            sw = .8 * math.sin(TAU * t + j * 1.7)
            o = p.new()
            o.line([(lx, 2), (lx + sw, ly - 4)], "#6a6058", gl=.6)
            g.lantern(o, int(round(lx - 5 + sw)), ly + 17, min(1.0, .35 + lamp * .5))
            p.comp(o, .5, None)
            lights.append(Light(lx + .5, ly + 8, 26, 150 * big, 112 * big, (1.0, .66, .34), lamp * f, .20, .30))
        if not L.tall:  # lamps over the cabinet, out of sight
            for x in (120, 300):
                lights.append(Light(x, 48, 60, 210, 120, (1.0, .74, .48), .25 + lamp * .55, 0, .3))
        rgb, glow, src = light(p, amb, lights)
        y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)
        d = np.sqrt((x - wx) ** 2 + ((y - wy) * .8) ** 2)
        halo = np.clip(1 - d / (62 * big + 8), 0, 1)
        rgb = rgb + (halo * halo * {"night": 16, "dawn": 44, "day": 40, "dusk": 48}[look] * ~p.glass)[..., None] * np.array(col)
        for rad, k in ((1.5, .30), (6, .50)):
            b = np.asarray(src.filter(ImageFilter.GaussianBlur(rad))).astype(np.float64)
            rgb = rgb + b * k * (1 - p.em[..., None] * .8)
        rgb = rgb + glow
        out = finish(rgb, L.w, L.h)
        dr = ImageDraw.Draw(out)
        r = random.Random(5)
        gm = p.glass
        for k in range(40 if not L.tall else 20):  # dust in the window's light
            xa, ya = r.uniform(x0 - 6, x1 + 62 * big), r.uniform(0, L.counter - y0 - 6)
            yy = y0 + 4 + (ya + (L.counter - y0 - 8) * t * (1 + k % 2)) % (L.counter - y0 - 8)
            xx = xa + 4 * math.sin(TAU * t + ya)
            if math.sin(TAU * (t * 2 + ya)) > .1 and 0 <= xx < L.w and not gm[int(yy), int(xx)] and not (abs(xx - L.keeper) < 28 and yy > L.counter - 56):
                dr.point((xx, yy), fill=tuple(int(255 * v * (.45 if look == "night" else .72)) for v in col))
        return out


if __name__ == "__main__":
    tall = "tall" in sys.argv
    s = Store(tall)
    ims = [s.frame(k, 6) for k in (sys.argv[2].split(",") if len(sys.argv) > 2 else ("day",))]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * len(ims), h))
    for i, im in enumerate(ims):
        sheet.paste(im, (i * w, 0))
    sheet.resize((sheet.width * 3, sheet.height * 3), 0).save(sys.argv[1])
