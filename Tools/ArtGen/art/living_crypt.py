"""The Reaper's Hall page in "living light" (Settings > Living light backdrops; mockups/reaper-shop): his shop past the tear in the
sky, drawn with the pantry's lit canvas (living_pantry_kit.py) as the Shop's store is: a torn black and blood-red awning, crypt
stone, a pointed window on the tear, shelves of souls in jars, and the Reaper behind his counter with a raven. The left is bare
wall: the page's cabinet (hall_pieces.py) stands there. One 4 s loop, wide 650x290 ("reaperhall_living"), its right end the
counter, and upright 160x287 ("..._portrait", nobody at the counter: the cabinet covers it). Shown at full strength by PageScene, its
edges not feathered. It has no time of day.

ReaperHallPanel places the picked thing and its card by the wide counter: CARD and LIP are ReaperHallPanel.Counter.cs's (a core
test compares them). With living light off the page shows the counter alone, still and framed: counters().

What moves: the tear and its cloud, souls drifting from it to the jars, the souls in them, the caged one in the lantern, candles,
the Reaper's breath and an idle finger, the raven's head, mist along the floor."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .living_pantry_kit import TAU, Light, Pad, c, dsin, finish, grain, light, mix

N, FPS = 48, 12
EBON, EBON_DK, EBON_LT = "#493842", "#20161c", "#78606c"
BONE, BONE_DK, STONE, IRON = "#ddd0b0", "#8f7f66", "#5b5570", "#6a6680"
BLACK, BLOOD, SOUL, SOULHI = "#3a3246", "#8e2430", "#5fe6d4", "#e4fffa"
CY, VI = (.40, 1.0, .90), (.62, .42, 1.0)
# Where the page's card stands in the wide scene (its left and right), and its top; the still's frame.
CARD, LIP, STILL = (504, 641), 126, 6


def sin(x):
    return math.sin(TAU * x)


class Lay:
    def __init__(self, tall):
        self.tall = tall
        if tall:
            self.w, self.h, self.awn, self.stripe = 160, 287, 14, 9
            self.counter, self.cx0, self.cx1, self.floor = 212, -4, 164, 280
            self.win, self.shelf = (9, 160, 33, 202), (48, 170, (174, 197))
            self.lamp, self.keeper, self.raven, self.candles = (42, 156), None, 132, ((52, 0),)  # nobody in upright
            self.scythe = (118, 158, 1)
        else:
            o = 110
            self.w, self.h, self.awn, self.stripe = 540 + o, 290, 25, 14
            self.counter, self.cx0, self.cx1, self.floor = 114, 386 + o, 560 + o, 264
            self.win, self.shelf = (396 + o, 46, 424 + o, 98), (443 + o, 556 + o, (66, 92))
            self.lamp, self.keeper, self.raven, self.candles = (436 + o, 40), 476 + o, 517 + o, ((440 + o, 0),)
            self.scythe = (506 + o, 39, -1)
        self.stand = self.keeper or self.w // 2  # where the light falls on the counter


# ------------------------------------------------------------------ bones

def skull(o, x, y, k=1.0, col=BONE, eye=None, jaw=True):
    """A skull face on, k = 1: 9 wide, 11 tall, its middle at (x, y)."""
    o.ball(x, y - 1.4 * k, 4.6 * k, 4.4 * k, col, gl=.25)
    o.rect(x - 3.2 * k, y + 1.4 * k, x + 3.2 * k, y + 2.8 * k, c(col) * .92)
    if jaw:
        o.rect(x - 2.4 * k, y + 2.8 * k, x + 2.4 * k, y + 4.6 * k, c(col) * .80, ny=.3)
        for i in range(-1, 2):
            o.line([(x + i * 1.5 * k, y + 3 * k), (x + i * 1.5 * k, y + 4.4 * k)], c(col) * .30)
    for s in (-1, 1):
        o.ball(x + s * 2 * k, y - .6 * k, 1.35 * k, 1.4 * k, "#120c14")
        if eye:
            o.dot(x + s * 2 * k, y - .6 * k, eye, em=1)
    o.dot(x, y + 1.4 * k, "#1c1218")


def flame(o, x, y, h, t, ph, cols=("#6a3ad8", "#b58bff", "#f6efff")):
    """A candle's flame standing on (x, y)."""
    lean = .8 * sin(t * 2 + ph)
    hh = h * (.88 + .12 * sin(t * 5 + ph))
    for col, w, q in zip(cols, (1.9, 1.3, .6), (1, .72, .42)):
        o.ball(x + lean * (1 - q) * .5, y - hh * q * .5, w, hh * q * .5, col, em=1)
    o.dot(x + lean, y - hh, cols[0], em=.9)


def candle(o, x, b, w, h, col="#cfc4b4"):
    """A dripping candle with its foot at b, its wick's top at (x, b - h - 1)."""
    o.cyl(x - w // 2, b - h, x - w // 2 + w - 1, b, col, gl=.2)
    o.rect(x - w // 2, b - h, x - w // 2 + w - 1, b - h, mix(col, "#ffffff", .4), ny=-.6, em=.25)
    o.line([(x - w // 2, b - h), (x - w // 2, b - h // 2)], mix(col, "#ffffff", .25), nx=-.4)
    o.line([(x - w // 2 + w - 1, b - h + 1), (x - w // 2 + w - 1, b - h // 3)], c(col) * .8, nx=.5)
    o.dot(x - w // 2 - 1, b, col, ny=-.4)
    o.dot(x - w // 2 + w, b, c(col) * .8, ny=-.4)
    o.dot(x, b - h - 1, "#1c1218")


# ------------------------------------------------------------------ the room

def wall(p, L):
    """Crypt stone: courses of big blocks, chipped, stained and cracked."""
    r, y, j = random.Random(5), 0, 0
    while y < L.h:
        x, h = -r.randint(0, 26), 15
        while x < L.w:
            w = r.randint(22, 38)
            xa, xb = max(0, x), min(L.w - 1, x + w - 1)
            if xa <= xb:
                k = r.uniform(.80, 1.06)
                g = .84 + .32 * grain(xb - xa + 1, h, 900 + j * 31 + x % 97, 5, 4)
                p.put(xa, y, np.ones((h, xb - xa + 1), bool), c(mix(STONE, "#4a5a68", r.random() * .35)) * k * g[..., None], gl=.05)
                p.rect(xa, y, xb, y, mix(STONE, "#c8c0e0", .30), ny=-.6)
                p.rect(xa, y + h - 1, xb, y + h - 1, c(STONE) * .36, ny=.6)
                p.rect(xa, y, xa, y + h - 1, c(STONE) * .36, nx=.4)
                if r.random() < .28:
                    a = x + r.randint(5, w - 5)
                    p.line([(a, y + 1), (a + r.randint(-2, 2), y + 5), (a + r.randint(-3, 3), y + 9), (a + r.randint(-5, 5), y + 13)], c(STONE) * .34)
            x += w
        y, j = y + h, j + 1


def awning(p, L):
    """The Shop's awning gone bad: black and blood-red cloth, faded, its edge in rags, sewn with bone; skulls hang from it."""
    o, s, y1, r = p.new(), L.stripe, L.awn, random.Random(9)
    y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)
    off = (L.w // 2 - s // 2) % (2 * s)
    band = np.floor((x - off) / s).astype(int)
    u = ((x - off) % s) / s * 2 - 1 + 1.0 / s
    rag = np.zeros(L.w)
    v = 0.0
    for i in range(L.w):  # a torn hem: short runs, now and then a long shred
        if r.random() < .42:
            v = r.choice((-3, -1.5, 0, 0, 1, 2.5, 5 if r.random() < .5 else 0))
        rag[i] = v
    drop = y1 + s * .50 * np.sqrt(np.clip(1 - u * u, 0, 1)) + rag[None, :] * (.6 if L.tall else 1)
    m = y <= drop
    red = (band % 2 == 0)[..., None]
    col = np.where(red, c(BLOOD), c(BLACK)) * (.72 + .46 * grain(L.w, L.h, 5, 2.2, 9))[..., None]
    col = col * (1.05 - .45 * np.clip(1 - y / (y1 * .9), 0, 1))[..., None]
    for _ in range(L.w // 26):  # holes worn through
        hx, hy, hr = r.randint(0, L.w), r.randint(5, y1 - 2), r.uniform(.8, 2.0)
        m &= ~(((x - hx) / 1.0) ** 2 + ((y - hy) / 1.7) ** 2 < hr * hr)
    o.put(0, 0, m, col, nx=u * np.abs(u) * .75, ny=np.where(y > y1, .35, -.12), gl=.05)
    seam = m & (np.abs(np.abs(u) - 1) < 2.0 / s)
    o.rgb[seam] *= .55
    hem = m & (drop - y < 1.6) & (y > y1 - 1)
    o.rgb[hem] *= .55
    for xx in range(0, L.w, 4):  # a cord of finger bones
        o.rect(xx, y1 - 1, xx + 2, y1, BONE, ny=-.3, gl=.3)
        o.dot(xx + 2, y1 - 1, c(BONE) * .72)
        o.rect(xx + 3, y1 - 1, xx + 3, y1, "#2a1a20")
    p.comp(o, .6, (0, 7, .62), 4)
    k = 0
    for i in range(-1, L.w // s + 2):
        sx = off + i * s
        if i % 5 == 2 and 6 < sx < L.w - 6:
            o, ln = p.new(), (5, 9, 6)[k % 3] * (.6 if L.tall else 1)
            o.line([(sx, y1), (sx, y1 + ln)], "#8f7f66")
            skull(o, sx, y1 + ln + 4, .8)
            p.comp(o, .45, (2, 3, .5))
            k += 1


def pointed(L, box, e):
    """A pointed arch's mask, e pixels bigger than box all round."""
    x0, y0, x1, y1 = box
    m, hw = (x0 + x1) / 2, (x1 - x0) / 2 + e
    y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)
    sp = y0 + (x1 - x0) * .80
    rr = hw * 1.62
    arch = (np.sqrt((x - (m - hw + rr)) ** 2 + (y - sp) ** 2) <= rr) & (np.sqrt((x - (m + hw - rr)) ** 2 + (y - sp) ** 2) <= rr)
    return np.where(y >= sp, (np.abs(x - m) <= hw) & (y <= y1 + e), arch)


def window(p, L):
    """The pointed window's frame of carved stone, a horned skull at its peak. What it looks on is drawn per frame."""
    x0, y0, x1, y1 = L.win
    m = (x0 + x1) / 2
    x = np.mgrid[0:L.h, 0:L.w][1].astype(np.float64)
    o = p.new()
    for e, col in ((5, "#3a3450"), (4, "#8a84a8"), (2, "#5e5878"), (1, "#2c2638")):
        s = pointed(L, L.win, e)
        o.put(0, 0, s, c(col) * (.9 + .2 * grain(L.w, L.h, 9, 3, 3))[..., None], nx=np.clip((x - m) / (x1 - x0), -.6, .6), gl=.15)
    o.rect(x0 - 8, y1 + 4, x1 + 8, y1 + 7, "#6e6888", gl=.1)
    o.rect(x0 - 8, y1 + 4, x1 + 8, y1 + 4, "#a8a2c6", ny=-.7)
    p.comp(o, .5, (0, 4, .5))
    p.glass = pointed(L, L.win, 0)


def rift(L, t):
    """The tear in the sky: violet cloud, stars, the white-hot split with cracks off it, a dead tree in front."""
    x0, y0, x1, y1 = L.win
    w, h = x1 - x0 + 1, y1 - y0 + 1
    y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)
    a = np.zeros((L.h, L.w))
    g1, g2 = grain(128, 96, 41, 16, 12), grain(128, 96, 42, 8, 6)
    ys, xs = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    for ph in (0, .5):  # two drifting copies, each faded out while it jumps back
        q = (t + ph) % 1
        k = .5 - .5 * math.cos(TAU * q)
        gx, gy = (xs - x0 + int(q * 14) + int(ph * 60)) % 128, (ys - y0 + int(q * 5)) % 96
        a[y0:y1 + 1, x0:x1 + 1] += k * (.65 * g1[gy, gx] + .35 * g2[gy, gx])
    n = np.clip((a - .34) * 2.6, 0, 1)[..., None]
    rgb = c("#120a2c") * (1 - n) + c("#6a35c8") * n
    m = (x0 + x1) / 2 - 1
    f = np.clip((y - y0 - 4) / (h - 12), 0, 1)
    tx = m + 3.4 * dsin(f * 9.0 + .4) * (1 - f * .4) + 1.2 * dsin(f * 23.0)
    tw = np.clip(dsin(f * math.pi), 0, 1) * (w / 11.0) * (1 + .12 * sin(t))
    d = np.maximum(np.abs(x - tx) - tw, 0)
    out = np.where((y < y0 + 4) | (y > y1 - 8), 6.0, 0)
    glow = np.clip(1 - (d + out) / (w * .42), 0, 1) ** 2 * (.92 + .08 * sin(t * 2))
    rgb = rgb + glow[..., None] * c("#4fd8d0") * .95
    core = (np.abs(x - tx) <= tw) & (f > 0) & (f < 1)
    rgb[core] = c("#e8fffb")
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    r = random.Random(4)
    for i in range(16):
        if sin(t * (1 + i % 2) + i * .37) > -.4:
            dr.point((r.randint(x0, x1), r.randint(y0 + 4, y1 - 14)), fill=(214, 208, 255))
    b = y1 + 1
    dr.polygon([(x0 - 1, b), (x0 - 1, b - 7), (x0 + 7, b - 9), (x0 + 15, b - 6), (x1 + 1, b - 8), (x1 + 1, b)], fill=(16, 10, 26))
    tr = x1 - 6
    for pts in (((tr, b - 5), (tr - 1, b - 17), (tr + 1, b - 26)), ((tr - 1, b - 15), (tr - 7, b - 22), (tr - 8, b - 28)), ((tr, b - 19), (tr + 5, b - 25)), ((tr - 4, b - 19), (tr - 9, b - 20)), ((tr + 1, b - 24), (tr - 2, b - 31))):
        dr.line(pts, fill=(16, 10, 26), width=1)
    dr.line([(tr, b - 5), (tr, b - 14)], fill=(16, 10, 26), width=2)
    for gx in (x0 + 5, x0 + 12):  # two graves
        dr.rectangle([gx, b - 12, gx + 3, b - 6], fill=(16, 10, 26))
        dr.point((gx, b - 12), fill=tuple(int(v) for v in rgb[b - 12, gx]))
    return np.asarray(im).astype(np.float64)


def glaze(p, L, t):
    x0, y0, x1, y1 = L.win
    m = p.glass
    p.rgb[m] = rift(L, t)[m]
    p.em[m], p.gl[m], p.nx[m], p.ny[m] = 1.0, 0, 0, 0
    y, x = np.mgrid[0:L.h, 0:L.w]
    lead = m & ((np.abs(x - (x0 + x1) / 2) < 1) | ((y - y1) % 17 == 0))
    p.rgb[lead] = c("#150e20")


def jar(o, x, b, w, h, ph, t):
    """A soul in a jar: it bobs, turns, and lights the glass."""
    k = .80 + .20 * sin(t + ph)
    o.cyl(x, b - h + 4, x + w - 1, b, mix("#17434e", "#2c9c98", k * .8), gl=1, em=.35 + .2 * k, cut=1, top=1)
    o.rect(x + 1, b - h + 1, x + w - 2, b - h + 3, "#6a4a3c", gl=.2)
    o.rect(x + 1, b - h + 1, x + w - 2, b - h + 1, "#a87c5a", ny=-.6)
    ox, oy = x + (w - 1) / 2 + .8 * sin(t + ph + .25), b - h * .42 + 1.2 * sin(t + ph)
    col = mix("#2aa8a4", SOUL, k)
    o.ball(ox, oy, 2.8, 2.8, col, em=1)
    o.line([(ox, oy + 2), (ox + 1.2 * sin(t * 2 + ph), oy + 5)], col, em=.8)
    o.dot(ox - 1, oy - 2, SOULHI, em=1)
    for s in (-1, 1):
        o.dot(ox + s * 1.2, oy, "#0c2a30", em=.2)
    o.dot(ox, oy + 1.6, "#0c2a30", em=.2)
    o.line([(x + 1, b - h + 6), (x + 1, b - 3)], "#c8fff8", em=.5)


def tomes(o, x, b, n, seed):
    r, px = random.Random(seed), x
    for _ in range(n):
        w, h, col = r.choice((4, 5)), r.randint(15, 21), r.choice(("#6a2430", "#3a2c58", "#4a4058", "#5a3a2c", "#2c4450"))
        o.cyl(px, b - h, px + w - 1, b, col, gl=.2)
        for y in (b - h + 3, b - 4):
            o.rect(px, y, px + w - 1, y, "#a89668", gl=.5)
        px += w
    return px - x


def hourglass(o, x, b, t):
    for y in (b - 20, b - 1):
        o.rect(x, y, x + 12, y + 1, "#8a6a4a", gl=.4)
        o.rect(x, y, x + 12, y, "#c8a070", ny=-.6)
    for s in (0, 12):
        o.line([(x + s, b - 19), (x + s, b - 2)], "#8a6a4a", nx=.4 if s else -.4)
    for y in range(b - 18, b - 1):
        q = abs(y - (b - 10)) / 8
        hw = .8 + 4.2 * min(1, q * 1.2)
        o.line([(x + 6 - hw, y), (x + 6 + hw, y)], "#26343e", gl=1, em=.1)
        if (b - 15 <= y < b - 10) or y > b - 5:
            o.line([(x + 6 - hw + 1, y), (x + 6 + hw - 1, y)], "#46c4b8", em=.8)
    o.dot(x + 6, b - 9 + int(t * 24) % 5, SOULHI, em=1)
    return 13


def unit(p, L):
    """The black shelves behind him: the back, the boards, the posts. What stands on them moves, so it is drawn per frame."""
    x0, x1, rows = L.shelf
    x1 = min(x1, L.w + 3)
    top, foot = rows[0] - 27, L.counter + 2
    for i, x in enumerate(range(x0, x1 + 1, 9)):
        p.wood(x, top, min(x + 8, x1), foot, c("#2c1e2c") * (.9 + .1 * ((i * 7) % 3)), seed=40 + i, across=False, amt=.4, gl=.04)
        p.rect(x, top, x, foot, "#120b12")
    yy = np.arange(p.h)[:, None]
    for i, y in enumerate(rows):
        t = top if i == 0 else rows[i - 1] + 4
        p.occ[:, max(0, x0):x1 + 1] *= np.where((yy >= t) & (yy < y), 1 - .5 * np.clip(1 - (yy - t) / 14.0, 0, 1), 1.0)
    L.boards = o = p.new()
    for y in rows:
        o.wood(x0, y + 1, x1, y + 4, c(EBON) * 1.2, seed=60 + y, amt=.5, gl=.25)
        o.rect(x0, y + 1, x1, y + 1, EBON_LT, ny=-.7, gl=.3)
        o.rect(x0, y + 3, x1, y + 3, BONE_DK, ny=-.2, gl=.4)
        o.rect(x0, y + 4, x1, y + 4, EBON_DK, ny=.6)
    o.wood(x0, top - 3, x0 + 4, foot + 2, c(EBON) * 1.1, seed=x0, across=False, amt=.35)
    o.rect(x0 + 2, top, x0 + 2, foot, EBON_LT, nx=-.3, gl=.3)
    o.wood(x0 - 2, top - 5, x1 + 2, top - 1, c(EBON) * 1.25, seed=x0 + 3, amt=.4, gl=.2)
    o.rect(x0 - 2, top - 5, x1 + 2, top - 5, EBON_LT, ny=-.7, gl=.3)


def stock(p, L, t):
    x0, x1, (a, b) = L.shelf
    p.comp(L.boards, .8, (0, 3, .5))
    j = lambda x, y, w, h, ph: (lambda o: jar(o, x, y, w, h, ph, t))  # noqa: E731
    if L.tall:
        put = [j(x0 + 7, a, 11, 17, .1), lambda o: skull(o, x0 + 26, a - 5, 1), j(x0 + 72, a, 11, 17, .5), lambda o: tomes(o, x0 + 86, a, 5, 3),
               j(x0 + 8, b, 12, 18, .7), lambda o: hourglass(o, x0 + 92, b, t)]
    else:
        put = [j(x0 + 7, a, 11, 17, .1), j(x0 + 20, a, 11, 19, .4), lambda o: tomes(o, x0 + 72, a, 4, 3), j(x0 + 92, a, 11, 17, .8), lambda o: skull(o, x0 + 110, a - 5, 1),
               lambda o: skull(o, x0 + 11, b - 5, 1), j(x0 + 74, b, 12, 18, .25), lambda o: hourglass(o, x0 + 90, b, t)]
    for fn in put:
        o = p.new()
        fn(o)
        p.comp(o, .5, (2, 2, .5))


def lamp(p, L, t):
    """A caged soul on a chain."""
    x, y = L.lamp
    s = 1.0 * sin(t)
    o = p.new()
    for k in range(0, y, 3):
        o.rect(x + s * k / y - (k % 2), k, x + s * k / y + (k % 2), k + 1, IRON if k % 2 else "#3c3850", gl=.8)
    x = x + s
    o.poly([(x - 6, y + 4), (x - 1, y - 2), (x + 1, y - 2), (x + 6, y + 4)], IRON, ny=-.4, gl=.8)
    o.rect(x - 5, y + 5, x + 5, y + 17, "#1c5a60", em=.6)
    b = 1.2 * sin(t * 2)
    o.ball(x, y + 11 + b, 3.4, 3.6, SOUL, em=1)
    o.poly([(x - 2, y + 9 + b), (x + 1.4 * sin(t * 3), y + 5 + b), (x + 2, y + 9 + b)], SOUL, em=1)
    o.ball(x, y + 11.5 + b, 1.6, 1.6, SOULHI, em=1)
    for dx in (-5, -2, 2, 5):
        o.line([(x + dx, y + 5), (x + dx, y + 17)], c(IRON) * (.9 if abs(dx) == 5 else .5), gl=.6)
    o.rect(x - 6, y + 18, x + 6, y + 19, IRON, ny=-.4, gl=.8)
    o.poly([(x - 2, y + 20), (x + 2, y + 20), (x, y + 23)], c(IRON) * .8, gl=.8)
    p.comp(o, .5, None)


def counter(p, L):
    """A black slab, bone inlaid along its lip, over panels carved with ribs."""
    x0, x1, y = max(0, L.cx0), min(L.w - 1, L.cx1), L.counter
    o = p.new()
    o.wood(x0, y, x1, y + 5, "#6a4a5a", seed=5, amt=.42, gl=.45)
    o.ny[y:y + 6, x0:x1 + 1] = -.6
    o.rect(x0, y, x1, y, "#9a7488", ny=-.8, gl=.4)
    o.rect(x0, y + 6, x1, y + 6, BONE, ny=-.5, gl=.4)
    o.rect(x0, y + 7, x1, y + 7, BONE_DK, ny=.3)
    for x in range(x0, x1 + 1, 5):
        o.rect(x, y + 6, x, y + 7, "#33222c")
    o.wood(x0, y + 8, x1, y + 10, EBON, seed=8, gl=.2)
    o.rect(x0, y + 11, x1, y + 11, EBON_DK, ny=.6)
    o.wood(x0, y + 12, x1, L.floor, c(EBON) * .85, seed=21, amt=.3)
    for px in range(x0 + 4, x1, 40):
        o.rect(px, y + 17, px + 34, L.floor - 8, EBON_DK)
        o.line([(px + 17, y + 20), (px + 17, L.floor - 12)], BONE_DK, width=2)
        for k in range(0, L.floor - y - 34, 8):
            for s in (-1, 1):
                o.line([(px + 17, y + 22 + k), (px + 17 + s * 11, y + 24 + k), (px + 17 + s * 13, y + 28 + k)], BONE_DK)
    for x, ln in ((x0 + 14, 5), (x0 + 15, 9), (x0 + 58, 4), (x0 + 101, 7), (x0 + 102, 4)):  # something has run down the front
        if x < x1:
            o.rect(x, y + 4, x, y + 6 + ln, "#7a1a22", gl=.8)
    o.rect(x0 + 11, y + 2, x0 + 17, y + 4, "#7a1a22", ny=-.6, gl=.9)
    p.comp(o, .8, None)
    p.occ[y + 12:y + 19, x0:x1 + 1] *= np.linspace(.45, .95, 7)[:, None]


def floor(p, L):
    """Flagstones, cracked."""
    r = random.Random(3)
    for j, y in enumerate(range(L.floor, L.h, 8)):
        x = -r.randint(0, 40)
        while x < L.w:
            w = r.randint(30, 52)
            a, b = max(0, x), min(L.w - 1, x + w)
            if a <= b:
                g = .84 + .3 * grain(b - a + 1, min(8, L.h - y), 700 + j * 9 + x % 13, 6, 3)
                p.put(a, y, np.ones(g.shape, bool), c("#4c475e") * r.uniform(.8, 1.1) * g[..., None], gl=.25)
                p.rect(a, y, a, y + 7, "#1c1826")
                if r.random() < .4:
                    q = a + r.randint(3, 20)
                    p.line([(q, y + 1), (q + 4, y + 4), (q + 3, y + 7)], "#221d2e")
            x += w
        p.rect(0, y, L.w - 1, y, "#1c1826")
    p.ny[L.floor:, :] = -.5
    p.occ[L.floor:L.floor + 9] *= np.linspace(.45, 1, 9)[:min(9, L.h - L.floor), None]


# ------------------------------------------------------------------ who's in

def scythe(p, L):
    x, y, d = L.scythe
    o = p.new()
    o.line([(x + 3 * d, L.counter + 2), (x, y + 2)], "#7a5a48", width=3, nx=-.2)
    o.line([(x + 3 * d - 1, L.counter + 2), (x - 1, y + 2)], "#a07c60", nx=-.5)
    for k in (18, 21):
        o.line([(x + d * k * .04 - 1, y + k), (x + d * k * .04 + 2, y + k)], "#3c2c30")
    ln = 27 if L.tall else 50
    top = [(x + d * ln * q, y + dy) for q, dy in ((-.04, 0), (.26, -4.5), (.60, -2.5), (.84, 4), (1, 13))]
    under = [(x + d * ln * q, y + dy) for q, dy in ((.80, 7.5), (.56, 3.5), (.26, 3), (-.04, 7))]
    o.poly(top + under, "#8a88a6", ny=-.3, gl=1)
    o.line(top, "#c8c8e4", ny=-.6, gl=1)
    o.line([top[-1]] + under, "#f0f4ff", ny=.2, em=.35, gl=1)
    o.rect(x - 2, y - 1, x + 3, y + 7, IRON, gl=.9)
    o.rect(x - 2, y - 1, x + 3, y - 1, "#a8a4c0", ny=-.6)
    p.comp(o, .45, (3, 3, .5))


def reaper(o, m, b, t, L):
    """The shopkeeper: a hood with a skull deep in it, eyes of cold light, and his finger bones on the wood. b: the counter."""
    br = round(.55 * sin(t) + .2)  # he has no need to breathe; he does it anyway
    robe, inner = "#453c5c", "#0b0810"
    sh = b - 34 - br
    q = o.new()  # the body: heavy cloth to the counter
    yy, xx = np.mgrid[0:b - sh + 1, 0:55].astype(np.float64)
    u = (xx - 27) / 27
    half = np.minimum(1.0, .42 + .20 * np.sqrt(np.clip(yy, 0, None))) * 22
    s = np.abs(xx - 27) <= half
    fold = .70 + .55 * grain(55, b - sh + 1, 7, 3.2, 26)
    q.put(m - 27, sh, s, c(robe) * .62 * fold[..., None], nx=u * np.abs(u) * .95, ny=np.where(yy < 4, -.45, 0.0), gl=.08)
    q.poly([(m - 4, sh + 6), (m + 4, sh + 6), (m + 7, b), (m - 7, b)], c(robe) * .34)  # the robe's opening, bare ribs in it
    for k in range(4):
        y = sh + 13 + k * 5
        q.line([(m - 5 - k * .4, y + 1), (m - 2, y), (m + 2, y), (m + 5 + k * .4, y + 1)], c(BONE) * (.80 - .08 * k), ny=-.2)
    q.line([(m, sh + 12), (m, b)], c(BONE) * .62)
    for sd in (-1, 1):
        q.line([(m + sd * 4, sh + 6), (m + sd * 7, b)], mix(robe, "#b8a8e0", .45), nx=-sd * .4)
    o.comp(q, .40, None)
    for sd in (-1, 1):  # sleeves: wide cuffs that hang to the wood, the hand out of the dark of each
        X = lambda *v: [(m + sd * px, py) for px, py in v]  # noqa: E731
        q = o.new()
        q.poly(X((8, sh + 1), (15, sh + 1), (22, sh + 6), (28, sh + 19), (31, b - 5), (16, b - 4), (14, sh + 16)), robe, nx=sd * .3, gl=.08)
        q.poly(X((22, sh + 6), (28, sh + 19), (31, b - 5), (27, b - 5), (24, sh + 18)), c(robe) * .70, nx=sd * .7)
        for k in range(3):
            q.line(X((12 + k * 3, sh + 6 + k), (17 + k * 4, b - 6)), c(robe) * (.55 if k % 2 else 1.35), nx=sd * (.1 + .2 * k))
        q.poly(X((16, b - 6), (31, b - 7), (30, b - 3), (17, b - 2)), inner)
        q.line(X((16, b - 6), (31, b - 7)), mix(robe, "#b8a8e0", .40), ny=-.4)
        o.comp(q, .42, (0, 2, .35))
        q = o.new()
        wx = m + sd * 23
        q.rect(wx - 3, b - 6, wx + 3, b - 3, c(BONE) * .9, ny=-.3)
        tap = 1 if sd > 0 and (.50 < t < .53 or .58 < t < .61) else 0
        for k in range(4):  # long finger bones, a knuckle at each joint
            fx = wx - 6 + k * 4
            tip = b + 4 - (tap if k == 1 else 0) - (1 if k in (0, 3) else 0)
            q.line([(wx - 3 + k * 2, b - 3), (fx, b - 1), (fx + (k - 1.5) * .6, tip)], mix(BONE, "#ffffff", .25), ny=-.3)
            q.dot(fx, b - 1, "#ffffff", ny=-.5)
            q.dot(fx + (k - 1.5) * .6, tip, c(BONE) * .7)
        q.line([(wx - sd * 4, b - 4), (wx - sd * 8, b - 1), (wx - sd * 9, b + 1)], BONE, ny=-.3)
        o.comp(q, .85, (1, 2, .6))
    q = o.new()  # the mantle over his shoulders, frayed, a skull to clasp it
    q.poly([(m - 21, sh + 8), (m - 18, sh - 1), (m - 9, sh - 7), (m + 9, sh - 7), (m + 18, sh - 1), (m + 21, sh + 8), (m + 15, sh + 7), (m + 11, sh + 11), (m + 6, sh + 8), (m, sh + 12), (m - 6, sh + 8), (m - 11, sh + 11), (m - 15, sh + 7)],
           c(robe) * .84, ny=-.25, gl=.1)
    for k in (-14, -8, 8, 14):
        q.line([(m + k * .6, sh - 4), (m + k, sh + 7)], c(robe) * .5, nx=.3 if k < 0 else -.3)
    o.comp(q, .42, (0, 3, .45))
    hy = sh - 10  # the hood
    q = o.new()
    yy, xx = np.mgrid[0:46, 0:43].astype(np.float64)
    v = yy / 45
    hw = np.interp(v, [0, .05, .16, .36, .62, .85, 1], [1.0, 4.2, 9.6, 14.2, 16.2, 17.2, 15.0])
    lean = np.interp(v, [0, .22, 1], [3.6, .8, 0])
    uu = (xx - 21 - lean) / np.maximum(hw, 1)
    q.put(m - 21, hy - 26, np.abs(uu) <= 1, c(robe) * (.86 + .3 * grain(43, 46, 17, 3, 12))[..., None], nx=uu * np.abs(uu) * .92, ny=np.interp(v, [0, .3, 1], [-.75, -.25, .15]), gl=.12)
    for sd in (-1, 1):
        q.line([(m + 3, hy - 24), (m + sd * 9, hy - 14), (m + sd * 13, hy + 2), (m + sd * 11, hy + 16)], c(robe) * .60, nx=sd * .5)
    o.comp(q, .40, (0, 3, .5))
    q = o.new()  # its mouth, with a lit rim
    for e, col in ((1.4, mix(robe, "#c8b8f0", .30)), (0, inner)):
        q.poly([(m + .5, hy - 18 - e), (m + 5.5 + e * .7, hy - 12), (m + 10 + e, hy - 5), (m + 11 + e, hy + 2), (m + 9.5 + e, hy + 9), (m + 5 + e, hy + 15), (m, hy + 18 + e),
                (m - 5 - e, hy + 15), (m - 9.5 - e, hy + 9), (m - 11 - e, hy + 2), (m - 10 - e, hy - 5), (m - 5 - e * .7, hy - 12)], col, gl=.1)
    o.comp(q, 1, None)
    q = o.new()  # the skull
    y0 = hy + 1
    q.ball(m, y0 - 3.5, 8.2, 8.4, BONE, gl=.25)
    for sd in (-1, 1):
        q.ball(m + sd * 5.4, y0 + 3.4, 2.7, 2.2, BONE)
        q.line([(m + sd * 7, y0 + 4), (m + sd * 5, y0 + 9)], c(BONE) * .72, nx=sd * .5)
    q.poly([(m - 5, y0 + 2), (m + 5, y0 + 2), (m + 4, y0 + 7), (m - 4, y0 + 7)], c(BONE) * .95)
    q.poly([(m - 5, y0 + 9), (m + 5, y0 + 9), (m + 3.4, y0 + 13), (m - 3.4, y0 + 13)], c(BONE) * .86, ny=.2)
    q.rect(m - 4.4, y0 + 8, m + 4.4, y0 + 8, "#1a1016")
    for i in range(-4, 5, 2):
        q.line([(m + i, y0 + 6), (m + i, y0 + 10)], c(BONE) * .34)
    for sd in (-1, 1):
        q.ball(m + sd * 3.7, y0 - 1.2, 2.7, 2.9, "#0c0810")
        q.poly([(m + sd * 1.6, y0 - 2.6), (m + sd * 7, y0 - 6), (m + sd * 7, y0 - 4)], c(BONE) * .42)  # a scowl in the brow
        q.dot(m + sd * 3.4, y0 - 1.2, SOULHI, em=1)
        q.dot(m + sd * 4.4, y0 - 1.2, SOUL, em=1)
        q.dot(m + sd * 3.4, y0 - .2, SOUL, em=.9)
    q.poly([(m, y0 + 2), (m - 1, y0 + 4), (m + 1, y0 + 4)], "#1a1016")
    q.line([(m + 3, y0 - 11), (m + 2, y0 - 8), (m + 4, y0 - 6)], c(BONE) * .45)
    yy = np.arange(q.h)[:, None]
    q.occ = np.broadcast_to(np.interp(yy, [y0 - 12, y0 - 5, y0 + 2], [.16, .55, 1.0]), q.occ.shape).copy()
    o.comp(q, .45, None)


def raven(o, x, b, t):
    """A raven on a skull: it cocks its head, and its eye never leaves you."""
    q = o.new()
    skull(q, x + 7, b - 5, 1.25, BONE)
    o.comp(q, .42, None)
    q, y = o.new(), b - 12
    blk, hi = "#50557a", "#9aa4d8"
    q.poly([(x + 9, y + 1), (x + 20, y + 5), (x + 22, y + 9), (x + 19, y + 9), (x + 12, y + 5)], c(blk) * .8, ny=-.2, gl=.5)  # the tail
    q.ball(x + 8, y - 5, 5.2, 6.6, blk, gl=.6)
    q.poly([(x + 6, y - 9), (x + 12, y - 8), (x + 17, y + 3), (x + 11, y + 1)], c(blk) * .72, nx=.4, gl=.6)
    for k in range(3):
        q.line([(x + 9 + k * 2, y - 7 + k), (x + 13 + k * 2, y + 1 + k)], hi, nx=.2, gl=.8)
    d = -1 if .30 < t < .62 else 0
    q.ball(x + 5 + d, y - 13, 4, 3.8, blk, gl=.6)
    q.poly([(x + 2 + d, y - 14), (x - 4 + d, y - 11.5 - d), (x + 2 + d, y - 11)], "#5c5a68", gl=1)
    q.line([(x + 1 + d, y - 12), (x - 3 + d, y - 11 - d)], "#1c1a24")
    q.dot(x + 4 + d, y - 14, "#ff5a3c", em=1)
    for k in (6, 9):
        q.line([(x + k, y + 1), (x + k - 1, y + 3)], "#8a8494")
    o.comp(q, .38, (2, 1, .4))


# ------------------------------------------------------------------ the whole

class Crypt:
    def __init__(self, tall=False):
        self.L = L = Lay(tall)
        p = self.p = Pad(L.w, L.h)
        wall(p, L)
        floor(p, L)
        unit(p, L)
        window(p, L)

    def frame(self, i):
        t, L = i / N, self.L
        p = self.p.copy()
        p.glass = self.p.glass
        glaze(p, L, t)
        stock(p, L, t)
        scythe(p, L)
        awning(p, L)
        lamp(p, L, t)
        counter(p, L)
        if L.keeper:
            o = p.new()
            reaper(o, L.keeper, L.counter + 1, t, L)
            p.comp(o, 1, (6, 2, .5))
        o = p.new()
        raven(o, L.raven, L.counter + 4, t)
        p.comp(o, .9, (3, 1, .4))
        lights = []
        for k, (x, dy) in enumerate(L.candles):
            for dx, w, h in ((-4, 3, 7), (0, 4, 12), (5, 3, 5)):
                o = p.new()
                candle(o, x + dx, L.counter + 4 + (dx != 0), w, h)
                p.comp(o, .45, (1, 1, .4))
                o = p.new()
                flame(o, x + dx, L.counter + 2 + (dx != 0) - h, 7 if dx == 0 else 5, t, k * .3 + dx * .21)
                p.comp(o, 1, None)
            lights.append(Light(x, L.counter - 14, 16, 74, 60, VI, 1.15 + .10 * sin(t * 4 + k), .10, .3))
        big = .62 if L.tall else 1
        x0, y0, x1, y1 = L.win
        wx, wy = (x0 + x1) / 2, (y0 + y1) / 2
        lx, ly = L.lamp
        lights += [Light(wx, wy, 30, 170 * big, 110 * big, (.52, .74, 1.0), .62 + .05 * sin(t), .06, .3),
                   Light(lx, ly + 12, 24, 130 * big, 96 * big, CY, .95 + .06 * sin(t * 2), .14, .3),
                   Light(L.stand + 2, L.counter - 2, 30, 58, 46, (1.0, .72, .50), .80 + .06 * sin(t * 3), .02, .4),
                   Light(L.stand + 56, L.counter - 36, 34, 90, 90, VI, .85, .02, .3)]
        for x in range(60, L.lamp[0] - 60, 170):  # out of sight, over the cabinet
            lights.append(Light(x, 30, 60, 170, 130, VI if x % 340 < 170 else CY, .55, 0, .3))
        rgb, glow, src = light(p, (.23, .21, .31), lights)
        for rad, k in ((1.5, .30), (6, .55)):
            rgb = rgb + np.asarray(src.filter(ImageFilter.GaussianBlur(rad))).astype(np.float64) * k * (1 - p.em[..., None] * .8)
        rgb = rgb + glow
        # mist over the floor
        yy = np.arange(L.h)[:, None]
        g = grain(L.w * 2, L.h, 77, 26, 7)
        q = np.roll(g, int(t * L.w * 2), 1)[:, :L.w] * .5 + np.roll(g[::-1], -int(t * L.w * 2), 1)[:, :L.w] * .5
        a = np.clip((q - .36) * 2.4, 0, 1) * np.clip(1 - np.abs(yy - L.floor - 4) / 20.0, 0, 1) * .55
        rgb = rgb * (1 - a[..., None]) + c("#6a86a8") * a[..., None]
        out = finish(rgb, L.w, L.h)
        dr = ImageDraw.Draw(out)
        r = random.Random(5)
        for k in range(12):  # souls on their way from the window to the jars
            ph, v = r.random(), r.random()
            for j in range(7):
                s = (t + ph) % 1 - j * .012
                if s <= 0:
                    continue
                x = wx + (L.shelf[0] + 20 + v * (30 if L.tall else 70) - wx) * s
                y = wy - 8 + v * 24 - math.sin(math.pi * s) * (16 + 14 * v) + (L.shelf[2][0] - wy) * s * .6 + 1.4 * sin(s * 2 + ph)
                e = min(1, s * 6, (1 - s) * 6) * (1 - j / 7)
                if e > .25 and (not L.keeper or abs(x - L.keeper) > 16):
                    base = np.array(out.getpixel((int(x), int(y))), float)
                    dr.point((int(x), int(y)), fill=tuple(int(q) for q in base * (1 - e) + c(SOULHI if j == 0 else SOUL) * e))
        return out


def frames(tall=False):
    s = Crypt(tall)
    return [s.frame(i).convert("RGBA") for i in range(N)]


def specs(draw):
    """Yields (spec name, its BackdropFx spec, frames). The wide loop is cut in four side by side: a texture may be 2048 px."""
    for tall in (False, True):
        f = draw(frames, tall)
        w, h = f[0].size
        cuts = [0, w] if tall else [0, 162, 325, 487, w]
        yield "reaperhall_living" + ("_portrait" if tall else ""), {"scene_w": w, "scene_h": h, "loops": [
            ("living_reaperhall_" + ("tall" if tall else str(k)), a, 0, FPS, [im.crop((a, 0, b, h)) for im in f])
            for k, (a, b) in enumerate(zip(cuts, cuts[1:]))]}, f


def counters():
    """The counter alone, still, for the page with living light off: name -> the part of the scene over the card (CARD's width), down to
    the counter's bone edge. Upright pages have no counter."""
    return {"counter": Crypt().frame(STILL).crop((CARD[0], 0, CARD[1], LIP))}
