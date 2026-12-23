"""The barn's animals for scene.py: each a small sprite shaded by its form (rounded bodies lit from the door's side, in
five or six tones), posed by t in [0, 1), one 4 s loop. Every function returns (image, x of its middle, y of its feet)."""
import math

import numpy as np
from PIL import Image, ImageDraw

from art.living_trees_kit import ramp, rimmed

TAU = math.tau
WHITE, BLACK = ramp("6c6470 9c94a0 c8c0c0 e8e2d8 fcfaf0"), ramp("0e0a12 18121c 262028 3a323e 5a5060")
CREAM, BROWN = ramp("8c5c34 b88048 d8a868 f0cc90 fce8bc"), ramp("3c1c10 5c2e18 844826 a8663a cc8c58")
PINK, FLESH = ramp("7c3c44 ac605c d88c80 f4b4a0 ffd8c4"), ramp("8c4c50 bc7870 e4a498 f8c8b8 ffe0d0")
WOOL, SOOT = ramp("7c7078 a89ca0 d0c6be ece4d6 fffcf0"), ramp("1c181e 2e2830 484048 645a62 887c84")
FACE, HOOF, HORN = ramp("1c161c 2e262e 463c44 665a62 887c84"), ramp("16100e 2a201c 443630"), ramp("8c7c64 c4b494 f0e4c4")
GINGER, RUST = ramp("6c3014 984818 c86c28 ec9844 fcc478"), ramp("4c1c10 74301a a04c24 cc7438 eca05c")
RED, BEAK = ramp("7c1414 b82420 e8443a ff7c64"), ramp("a86818 e8a430 ffd060")
MUD = ramp("5c3c24 74502f 8c6640")


class Form:
    def __init__(self, w, h, lx):
        self.w, self.h = w, h
        self.Y, self.X = np.mgrid[0:h, 0:w].astype(np.float64)
        n = math.sqrt(lx * lx + .62 * .62 + .5 * .5)
        self.l = lx / n, -.62 / n, .5 / n
        self.v, self.on = np.zeros((h, w)), np.zeros((h, w), bool)
        self.rgb = np.zeros((h, w, 3))

    def put(self, m, v, col, seam=.22):
        """Paints a part over the ones before it, with a dark seam round it where it lies on them."""
        if seam:
            ring = m.copy()
            for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
                ring |= np.roll(m, s, ax)
            ring &= self.on & ~m
            self.rgb[ring] *= 1 - seam
        pal = np.array(col, np.float64)
        k = np.clip(np.floor(v * len(pal)), 0, len(pal) - 1).astype(int)
        self.rgb[m] = pal[k][m]
        self.on |= m
        return m

    def ball(self, cx, cy, rx, ry, col, k=0.0, pw=2.0, seam=.22, pat=None, rot=0.0):
        """A rounded mass; pw over 2 squares it up; pat(x, y) -> mask, ramp: markings in the coat."""
        dx, dy = self.X - cx, self.Y - cy
        if rot:
            a, b = math.cos(rot), math.sin(rot)
            dx, dy = dx * a + dy * b, dy * a - dx * b
        nx, ny = dx / rx, dy / ry
        q = np.abs(nx) ** pw + np.abs(ny) ** pw
        m = q <= 1
        nz = np.sqrt(np.clip(1 - q, 0, 1))
        v = .47 + .50 * (self.l[0] * nx + self.l[1] * ny + self.l[2] * nz) + k
        self.put(m, v, col, seam)
        for f, r in pat or ():
            self.put(m & f(self.X - cx, self.Y - cy), v, r, 0)
        return m

    def limb(self, x0, y0, x1, y1, w0, w1, col, k=0.0, seam=.22):
        dx, dy = x1 - x0, y1 - y0
        n = max(1e-6, dx * dx + dy * dy)
        u = np.clip(((self.X - x0) * dx + (self.Y - y0) * dy) / n, 0, 1)
        ox, oy = self.X - x0 - dx * u, self.Y - y0 - dy * u
        r = (w0 + (w1 - w0) * u) / 2
        d = np.sqrt(ox * ox + oy * oy) / r
        nz = np.sqrt(np.clip(1 - d * d, 0, 1))
        return self.put(d <= 1, .47 + .50 * (self.l[0] * ox / r + self.l[1] * oy / r + self.l[2] * nz) + k, col, seam)

    def poly(self, pts, col, v=.5, seam=.22):
        im = Image.new("L", (self.w, self.h))
        ImageDraw.Draw(im).polygon(pts, fill=255)
        return self.put(np.asarray(im) > 0, np.full((self.h, self.w), v), col, seam)

    def dot(self, x, y, col):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.rgb[y, x], self.on[y, x] = col, True

    def line(self, pts, col):
        im = Image.new("L", (self.w, self.h))
        ImageDraw.Draw(im).line(pts, fill=255)
        m = np.asarray(im) > 0
        self.rgb[m], self.on[m] = col, True

    def image(self, rim=None, side=1, k=.5, flip=False):
        a = np.zeros((self.h, self.w, 4), np.uint8)
        a[..., :3], a[..., 3] = np.clip(self.rgb, 0, 255), self.on * 255
        im = Image.fromarray(a, "RGBA")
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        return rimmed(im, rim, side, -1, k) if rim else im


def wave(t, n=1, ph=0.0):
    return math.sin(TAU * (t * n + ph))


def blot(*bs):
    """Markings: a few wobbly-edged patches (x, y, rx, ry) from the body's middle."""
    def f(x, y):
        m = np.zeros(x.shape, bool)
        for i, (a, b, rx, ry) in enumerate(bs):
            w = 1 + .20 * np.sin(x * 1.1 + i * 2 + y * .5) + .14 * np.sin(y * 1.7 - x * .4 + i)
            m |= ((x - a) / rx) ** 2 + ((y - b) / ry) ** 2 < w
        return m
    return f


def cow(t, ph=0.0, kind=0, side=1, rim=None, k=.5):
    """Faces left, pulling hay: the head dips and lifts, the jaw works, the tail swishes, an ear flicks."""
    t = (t + ph) % 1
    f, F = Form(66, 48, .55 * side), 45
    coat, mark = (WHITE, BLACK) if kind == 0 else (BROWN, WHITE)
    pat = [(blot((-8, -5, 6, 6), (6, 1, 5.5, 6), (14, -7, 4, 4.4), (-15, 5, 3, 3.4)), mark)] if kind == 0 else [(blot((0, 9, 14, 3.2)), WHITE)]
    br = .35 * wave(t, 2)
    x = 17
    for lx, lean in ((x + 7, -.4), (x + 29, .6)):  # the far legs
        f.limb(lx, F - 13, lx + lean, F - 3, 5, 3.4, coat, -.24, 0); f.limb(lx + lean, F - 2, lx + lean, F, 3.6, 3.6, HOOF, -.1, 0)
    sw = wave(t, 3) * 3.6 + wave(t, 1) * 1.6  # the tail
    f.limb(x + 34, F - 26, x + 37 + sw * .25, F - 18, 2.4, 1.9, coat, -.05); f.limb(x + 37 + sw * .25, F - 18, x + 37 + sw * .8, F - 11, 1.9, 1.7, coat, -.05)
    f.ball(x + 37 + sw, F - 8.5, 2, 3.6, BLACK if kind == 0 else CREAM, .1)
    f.ball(x + 26, F - 10, 4.6, 3.8, FLESH, -.05); f.dot(x + 24, F - 6, FLESH[1]); f.dot(x + 28, F - 6, FLESH[1])
    f.ball(x + 17.5, F - 19 - br * .4, 18.5, 9.4 + br, coat, 0, 2.7, .22, pat)
    f.ball(x + 29, F - 20, 6.6, 7.4, coat, .05, 2.2, 0, [(lambda a, b: blot((14 - 11.5, -7 + 1, 4, 4.4))(a, b), mark)] if kind == 0 else None)  # haunch
    f.line([(x + 22.5, F - 17), (x + 23.5, F - 13)], coat[1])
    for lx, lean in ((x + 3, -.6), (x + 32, .8)):
        f.limb(lx, F - 14, lx + lean, F - 7, 6.4, 4, coat, 0, .12); f.limb(lx + lean, F - 7, lx + lean, F - 3, 4, 3.6, coat, .04, 0)
        f.limb(lx + lean, F - 2, lx + lean - .4, F, 4.2, 4.6, HOOF, .12, 0)
    dip = 2.6 + 2.6 * wave(t, 2)
    hx, hy = 11, F - 28 + dip
    f.limb(x + 5, F - 22, hx + 4, hy + 2, 12.5, 8.5, coat, .02, .12)
    if kind == 0:
        f.limb(x + 1, F - 22 + dip * .3, hx + 6, hy + 2, 6, 6, BLACK, .06, 0)
    f.line([(x - 3, F - 15), (x - 1, F - 12)], coat[1])
    flick = 2 if (t * 5) % 1 < .14 else 0
    f.limb(hx + 5, hy - 2, hx + 11, hy - 1 - flick, 4, 2, mark if kind == 0 else coat, -.12)  # the ear behind
    for q in (2.4, 5):  # horns
        f.limb(hx + q, hy - 3, hx + q - 1.6, hy - 7.4, 2.4, 1.3, HORN, .1)
    f.limb(hx + 4, hy, hx - 2, hy + 6.6, 9, 6.4, mark if kind == 0 else coat, .04)
    f.limb(hx + .6, hy - 1.4, hx - 3, hy + 5, 2.8, 2.6, WHITE, .1, 0)  # the blaze
    jaw = 1 if (t * 12) % 1 < .5 else 0
    f.limb(hx - 1, hy + 9 + jaw, hx - 3, hy + 9.4 + jaw, 3, 2.8, FLESH, -.2, 0)
    f.ball(hx - 2.8, hy + 7, 4, 3, FLESH, .04)
    f.dot(hx - 5, hy + 6, FLESH[0]); f.dot(hx - 2, hy + 6.4, FLESH[0])
    f.dot(hx + 2.6, hy + 1, (10, 8, 12)); f.dot(hx + 3.6, hy + 1, (10, 8, 12)); f.dot(hx + 2.6, hy, WHITE[4] if kind == 0 else BROWN[4])
    for a, b in ((-7, 0), (-9, 1), (-8, 3), (-6, -1)):  # a wisp of hay in its mouth
        f.line([(hx - 5, hy + 9 + jaw), (hx + a, hy + 10 + b + jaw)], (232, 200, 104) if b & 1 else (190, 148, 60))
    return f.image(rim, side, k), x + 17, F


def pig(t, ph=0.0, side=1, rim=None, k=.5):
    """Rooting at the trough: the head bobs, ears flop, the tail curls and uncurls."""
    t = (t + ph) % 1
    f, F = Form(50, 34, .55 * side), 31
    x, dip = 13, max(0.0, wave(t, 2)) * 2
    for lx in (x + 7, x + 23):
        f.limb(lx, F - 7, lx, F - 1, 4.6, 3.2, PINK, -.24, 0)
    w = wave(t, 5) * .9
    for a in range(9):  # the tail, a curl
        q = a / 8
        f.dot(x + 29.5 + 4 * q + 1.2 * math.sin(q * 6), F - 14 - 2.4 * math.sin(q * 5 + w), PINK[2 if a % 2 else 1])
    pat = [(lambda a, b: (b > 4.2 + 1.2 * np.sin(a * .9) + .8 * np.sin(a * 2.1)), MUD), (blot((8, -3, 3, 2.4), (-3, 2, 2, 1.7)), PINK[:4])]
    f.ball(x + 15, F - 11.5, 15.5, 9 + .3 * wave(t, 2), PINK, 0, 2.4, .2, pat)
    f.ball(x + 25, F - 10, 6, 7, PINK, .05, 2.1, 0)
    for lx in (x + 4, x + 26):
        f.limb(lx, F - 7, lx - .3, F - 1.4, 5.4, 3.6, PINK, .02, .14); f.limb(lx - .5, F, lx + .3, F, 3.2, 3.2, HOOF, .2, 0)
    hx, hy = x - 1, F - 15 + dip
    f.ball(hx + 1, hy, 7, 6.6, PINK, .05)
    f.limb(hx - 3, hy + 2.6, hx - 6.4, hy + 3.6, 6, 5, PINK, 0, .15)
    f.ball(hx - 7.6, hy + 3.6, 2, 2.8, FLESH, .1); f.dot(hx - 8, hy + 3, PINK[0]); f.dot(hx - 8, hy + 5, PINK[0])
    flop = wave(t, 4) * .8
    f.poly([(hx + 2, hy - 5), (hx + 7, hy - 7), (hx + 3.4 + flop, hy - .4)], PINK, .34)
    f.line([(hx + 2, hy - 5), (hx + 6, hy - 6.4)], PINK[3])
    f.dot(hx - 2, hy - 1, (24, 12, 16)); f.dot(hx - 2, hy, (24, 12, 16)); f.dot(hx - 1, hy - 1, WHITE[4])
    f.line([(hx - 4, hy + 5.6), (hx - 1, hy + 6)], PINK[0])
    return f.image(rim, side, k), x + 15, F


def piglet(t, side=1, rim=None, k=.5, flip=False):
    """Trotting. (scene.py moves it to and fro.)"""
    f, F = Form(30, 22, .55 * side * (-1 if flip else 1)), 19
    x, step = 8, t * 12
    bob = .7 * abs(math.sin(TAU * step / 2))
    for i, lx in enumerate((x + 4, x + 13, x + 2, x + 11)):
        sw = 2 * math.sin(TAU * (step / 2 + (i % 2) * .5))
        f.limb(lx, F - 5 - bob, lx + sw, F - max(0, math.cos(TAU * (step / 2 + (i % 2) * .5))) * 1.4, 3, 2.2, PINK, -.2 if i < 2 else 0, 0 if i < 2 else .12)
    f.ball(x + 7.5, F - 7.4 - bob, 8, 5, PINK, .06, 2.3, .2, [(blot((3, -1, 2.6, 2.2)), RUST)])
    f.ball(x - .5, F - 9 - bob, 4.2, 4, PINK, .08); f.limb(x - 3, F - 7.6 - bob, x - 4.6, F - 7.2 - bob, 3.4, 3, FLESH, .06, .1)
    f.poly([(x, F - 12 - bob), (x + 4, F - 13.4 - bob), (x + 1, F - 8.6 - bob)], PINK, .3)
    f.dot(x - 1.6, F - 10 - bob, (24, 12, 16)); f.dot(x + 16, F - 9 - bob, PINK[1]); f.dot(x + 17, F - 10.4 - bob, PINK[2]); f.dot(x + 16, F - 11 - bob, PINK[1])
    return f.image(rim, side, k, flip), (30 - 1 - (x + 7)) if flip else x + 7, F


def sheep(t, ph=0.0, black=False, flip=False, up=False, side=-1, rim=None, k=.5):
    """Grazes and chews, glancing up now and then, an ear flicking; up: keeps its head up, chewing."""
    t = (t + ph) % 1
    f, F = Form(42, 36, .55 * side * (-1 if flip else 1)), 33
    x, wool, skin = 13, SOOT if black else WOOL, FACE
    for lx in (x + 6, x + 17):
        f.limb(lx, F - 9, lx, F - 1, 3.4, 2.6, skin, -.14, 0)
    f.ball(x + 11.5, F - 14.6, 11.8, 8.6, wool, -.12, 2.2)
    r = np.random.RandomState(5)
    br = .3 * wave(t, 2)
    curls = []
    for row, (yy, half) in enumerate(((-6.6, 7), (-3.6, 9.6), (-.4, 10.6), (2.8, 10), (5.6, 8))):
        n = int(half * 2 / 4.4) + 1
        for i in range(n):
            curls.append((-half + 2 * half * (i + .25 * (row % 2)) / (n - .7), yy + r.uniform(-.6, .6)))
    for a, b in curls:  # the fleece, curl by curl: each shaded by itself and by where it sits
        nx, ny = a / 11.8, b / 8.6
        f.ball(x + 11.5 + a, F - 14.6 + b * (1 + br * .03) - br * .4, 2.9, 2.6, wool, .01 + .26 * (f.l[0] * nx + f.l[1] * ny), 2, .10)
    for lx in (x + 3.6, x + 19.6):
        f.limb(lx, F - 8, lx, F - 1, 3.8, 2.8, skin, .06, .14)
    f.ball(x + 23.4, F - 14, 2, 2.8, wool, .05)
    look = up or math.sin(t * TAU) > .82
    e = (t * 2) % 1
    low = 0 if look else 5.5 * min(1, max(0, e / .08), max(0, (.55 - e) / .08)) * (e < .55)
    chew = .8 if (t * 12) % 1 < .5 else 0
    hx, hy = (x - 1.6, F - 25) if up else (x - 2.6, F - 19.4 + low)
    f.limb(x + 3, F - 17, hx + 2, hy, 9, 7, wool, .03, .16)
    ear = 1.8 if (t * 5) % 1 < .12 else 0
    f.limb(hx + 2, hy - 1, hx + 6.6, hy + 1.6 - ear, 3.2, 2, skin, .08, .3)
    f.limb(hx, hy, hx - 4, hy + 5 + chew * .4, 7, 4.8, skin, .06, .3)
    f.ball(hx + 1.4, hy - 3, 3.8, 2.6, wool, .08)  # the topknot
    f.dot(hx - 1.6, hy + .6, (236, 214, 130)); f.dot(hx - .8, hy + .6, (10, 8, 12))
    f.dot(hx - 5, hy + 5.4 + chew * .4, FACE[4]); f.line([(hx - 5, hy + 7 + chew), (hx - 3, hy + 7 + chew)], FACE[4])
    return f.image(rim, side, k, flip), (42 - 1 - (x + 11.5)) if flip else x + 11.5, F


HENS = {"red": (GINGER, RUST), "white": (WHITE, WOOL), "brown": (RUST, BROWN), "black": (BLACK, SOOT)}


def hen(t, ph=0.0, col="red", sit=False, flip=False, side=-1, rim=None, k=.5, walk=False):
    """sit: on the roost, turning its head; else scratching about and pecking."""
    t = (t + ph) % 1
    f, F = Form(30, 28, .55 * side * (-1 if flip else 1)), 24
    a, b = HENS[col]
    x = 15
    peck = not sit and (t * 4) % 1 < .42
    y = F - 7 if sit else F - 9
    if not sit:
        for i, lx in enumerate((x - 1, x + 3)):
            up = 1.6 * max(0, math.sin(TAU * (t * 8 + i * .5))) if walk else 0
            f.line([(lx, y + 4), (lx, F - 1 - up)], BEAK[1]); f.line([(lx - 2, F - up), (lx + 1, F - up)], BEAK[0])
    for i, (tx, ty) in enumerate(((11.5, -5), (10.6, -8), (8.6, -10.4), (6, -11))):  # the tail, feather on feather
        f.limb(x + 4, y - 1, x + tx, y + ty + (1.5 if peck else 0), 4, 2.6, b if i % 2 else a, -.16 + i * .06, .25)
    f.ball(x + .5, y, 7.4, 5.9, a, .02, 2.1)
    f.ball(x - 3.4, y - .4, 4.6, 5, a, .06, 2, 0)  # the breast
    f.ball(x + 2, y - .2, 5, 3.4, b, .08, 2, .26, None, .25)
    for i in range(3):
        f.line([(x + 1 + i * 1.8, y + 2 - i * .5), (x + 4 + i * 1.5, y + 1.4 - i)], b[1])
    turn = sit and (t * 2) % 1 > .72
    if peck:
        d = min(1, ((t * 4) % 1) / .10, (.42 - (t * 4) % 1) / .10)
        hx, hy = x - 7.5 - 1.5 * d, y - 8 + 13 * d
    else:
        hx, hy = x - 6 + (1 if turn else 0), y - 9.4 - (.6 if (t * 6) % 1 < .3 else 0)
    f.limb(x - 3.6, y - 2, hx + .6, hy + 1, 6.6, 4.4, a, .06, .10)
    f.ball(hx, hy, 2.9, 2.7, a, .12, 2, 0)
    s = 1 if turn else -1
    for i, q in enumerate((-1.6, .2, 2)):  # comb
        f.limb(hx + q, hy - 2, hx + q + .3, hy - 3.6 - (i == 1) * .8, 1.9, 1.5, RED, .12, 0)
    f.limb(hx + s * 2.6, hy + .2, hx + s * 4.4, hy + .8, 2, 1.1, BEAK, .15, .2)
    f.limb(hx + s * 2, hy + 2.6, hx + s * 2, hy + 3.8, 1.9, 1.7, RED, 0, 0)
    f.dot(hx + s * 1, hy - .2, (14, 8, 10))
    return f.image(rim, side, k, flip), (29 - x) if flip else x, F


def cat(t, side=-1, rim=None, k=.5):
    """The ginger barn cat, dozing on the loft: it breathes, an ear twitches, the tail's tip lifts."""
    f, F = Form(36, 20, .55 * side), 17
    b = .5 * wave(t, 2)
    tip = 2.4 * max(0.0, wave(t, 2, .1))
    f.limb(27, F - 2, 32, F - 1, 3, 2.6, GINGER, -.05); f.limb(32, F - 1, 33.4, F - 3 - tip, 2.6, 2, GINGER, .05, 0)
    f.dot(33, F - 4 - tip, GINGER[4])
    f.ball(20, F - 4.6 - b * .5, 9.5, 5 + b * .5, GINGER, .02, 2.2)
    f.ball(25.6, F - 4, 4.6, 4.4, GINGER, .06)
    for q in (13.5, 16.5, 19.5, 22.5):  # tabby stripes
        f.line([(q, F - 8.6 - b), (q + 1.4, F - 4.4)], GINGER[1])
    f.line([(25, F - 7), (27, F - 4)], GINGER[1])
    f.limb(14, F - .6, 6, F - .4, 3, 2.8, GINGER, .06); f.dot(5, F - 1, WHITE[4]); f.dot(5, F, WHITE[3])
    hx, hy = 10, F - 6 - b * .3
    tw = 1 if (t * 3) % 1 > .9 else 0
    f.poly([(hx - 4, hy - 2), (hx - 3.6 + tw, hy - 6.6), (hx, hy - 3.4)], GINGER, .55); f.poly([(hx + .6, hy - 3.4), (hx + 3.6, hy - 6.6), (hx + 4, hy - 1.6)], GINGER, .55)
    f.dot(hx - 3, hy - 4, PINK[2]); f.dot(hx + 3, hy - 4, PINK[2])
    f.ball(hx, hy, 4.8, 4, GINGER, .1)
    f.ball(hx - 1, hy + 2, 2.6, 1.8, WHITE, .12, 2, 0); f.dot(hx - 1, hy + .8, PINK[1])
    f.line([(hx - 3.6, hy), (hx - 2, hy)], GINGER[0]); f.line([(hx + 1, hy), (hx + 2.6, hy)], GINGER[0])
    f.dot(hx - 1, hy - 3, GINGER[1]); f.dot(hx + 1, hy - 3, GINGER[1])
    return f.image(rim, side, k), 18, F
