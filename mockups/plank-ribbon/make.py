"""Sprites for the plank and ribbon options (README.md). Every sprite is shown at 2x and 9-sliced: fixed ends, a middle
that tiles sideways, so any title or button width works. Run: python3 make.py"""

import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.uint8)


def save(name, px):
    Image.fromarray(px, "RGBA").save(os.path.join(HERE, name + ".png"))


class Px:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.uint8)

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x] = (0, 0, 0, 0) if c is None else (*(rgb(c) if isinstance(c, str) else c), 255)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c)

    def both(self, x, y, c):
        self.put(x, y, c)
        self.put(self.w - 1 - x, y, c)

    def gem(self, cx, cy, r, ramp):
        """A cut diamond, lit from the top left."""
        for dy in range(-r - 1, r + 2):
            for dx in range(-r - 1, r + 2):
                d = abs(dx) + abs(dy)
                if d <= r:
                    self.put(cx + dx, cy + dy, ramp[1] if dx + dy < 0 else ramp[2] if dx + dy < 2 else ramp[3])
                elif d == r + 1:
                    self.put(cx + dx, cy + dy, ramp[0])


# ---- planks ----------------------------------------------------------------------------------------------------------
OAK = ["#3a2110", "#54321a", "#6a4121", "#7c4e29", "#935f35", "#b57a48"]
WALNUT = ["#24140c", "#372014", "#44291a", "#523221", "#644029", "#855a3a"]
GOLD = ["#2a1a08", "#f3cd75", "#d9ad55", "#8a6a2c"]
IRON = ["#15161c", "#8b90a0", "#5c6070", "#3a3d4a"]


def grain(w, h, seed, stretch=30.0, rows=1.6):
    """0..1 wood grain: noise pulled out along the board, with fine dark lines."""
    r = np.random.RandomState(seed)
    out = np.zeros((h, w))
    for sx, sy, amp in ((stretch, rows, 0.55), (stretch * 0.5, 1.0, 0.45)):
        gw, gh = max(2, int(round(w / sx))), int(h / sy) + 3
        g = r.rand(gh, gw)
        for y in range(h):
            for x in range(w):
                fx, fy = x / w * gw, y / sy
                x0, y0 = int(fx), int(fy)
                tx, ty = fx - x0, fy - y0
                tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
                a = g[y0, x0 % gw] * (1 - tx) + g[y0, (x0 + 1) % gw] * tx
                b = g[y0 + 1, x0 % gw] * (1 - tx) + g[y0 + 1, (x0 + 1) % gw] * tx
                out[y, x] += amp * (a * (1 - ty) + b * ty)
    return (out - out.min()) / (out.max() - out.min())


def board(p, x0, y0, x1, y1, ramp, seed, lip=2, knots=()):
    """One board: lit top edge, grain, and the thickness of the wood (lip) in shadow under it."""
    w, h = x1 - x0 + 1, y1 - y0 + 1
    g = grain(w, h, seed)
    for kx, ky, kr in knots:
        for y in range(h):
            for x in range(w):
                d = np.hypot((x - kx) / 1.7, y - ky)
                if d < kr * 2.4:
                    ring = 0.5 + 0.5 * np.cos(d * 2.6)
                    k = max(0, 1 - d / (kr * 2.4))
                    g[y, x] = g[y, x] * (1 - k) + (0.05 if d < kr * 0.6 else ring * 0.75) * k
    for y in range(h):
        for x in range(w):
            v = g[y, x]
            i = 1 if v < 0.2 else 2 if v < 0.55 else 3 if v < 0.88 else 4
            if y == 0:
                i = 5 if v > 0.3 else 4
            elif y == 1:
                i = min(4, i + 1)
            elif y >= h - lip:
                i = 0 if y > h - lip or v < 0.5 else 1
            p.put(x0 + x, y0 + y, ramp[i])


def outline(p, c="#170c06"):
    a = p.a[..., 3] > 0
    pad = np.pad(a, 1)
    edge = ~a & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
    p.a[edge] = (*rgb(c), 255)


def nail(p, x, y, big):
    if big:
        for dx, dy, c in ((0, 0, "#d8dbe4"), (1, 0, "#9a9eac"), (0, 1, "#9a9eac"), (1, 1, "#5c6070"), (2, 1, "#1d1008"), (1, 2, "#1d1008"), (2, 2, "#1d1008"), (0, 2, "#1d1008"), (2, 0, "#1d1008")):
            p.put(x + dx, y + dy, c)
    else:
        p.put(x, y, "#c6cad6")
        p.put(x + 1, y + 1, "#1d1008")


def plank_a(big):
    """A: one hewn oak board, rough sawn ends, a knot, iron nails."""
    w, h, m = (104, 26, 2) if big else (60, 13, 1)
    p = Px(w, h)
    board(p, 1, 1, w - 2, h - 2, OAK, 7 if big else 3, 3 if big else 2, ((13, 15, 2.6), (w - 17, 7, 2.0)) if big else ())
    bite_l = [2, 1, 1, 0, 0, 1, 2, 2, 1, 0, 0, 0, 1, 3, 2, 1, 1, 0, 0, 1, 1, 0, 1, 2] if big else [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1]
    bite_r = [1, 0, 1, 1, 2, 1, 0, 0, 1, 2, 3, 1, 1, 0, 0, 0, 1, 2, 1, 0, 0, 1, 1, 2] if big else [0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1]
    for y in range(h - 2):
        for x in range(bite_l[y]):
            p.put(1 + x, 1 + y, None)
        for x in range(bite_r[y]):
            p.put(w - 2 - x, 1 + y, None)
        p.put(1 + bite_l[y], 1 + y, OAK[4] if y < h - 5 else OAK[1])  # pale sawn end, left; shaded end, right
        p.put(w - 2 - bite_r[y], 1 + y, OAK[1] if y < h - 5 else OAK[0])
    if big:  # splits running in from the ends
        for x in range(4, 13):
            p.put(x, 19 + (x > 8), OAK[0])
            p.put(w - 1 - x, 13 - (x > 9), OAK[0])
    outline(p)
    for y in ((4, 18) if big else (3, 8)):
        nail(p, 6 if big else 4, y, big)
        nail(p, w - (9 if big else 6), y, big)
    save("plank_a" + ("" if big else "_s"), p.a)


def plank_b(big):
    """B: two boards held by black iron straps, a pointed tongue on each."""
    w, h = (104, 26) if big else (60, 13)
    p = Px(w, h)
    if big:
        board(p, 3, 2, w - 4, 12, OAK, 21, 1)
        board(p, 3, 13, w - 4, h - 3, OAK, 22, 2)
        for x in range(3, w - 3):  # the seam, soft enough to read a title over
            p.put(x, 12, OAK[0])
            p.put(x, 13, OAK[3])
    else:
        board(p, 2, 1, w - 3, h - 2, OAK, 23, 2)
    outline(p)
    sx, sw, mid = (6, 9, (h - 1) // 2) if big else (3, 4, 6)
    for x in range(sx, sx + sw):  # the strap goes over the boards' edges
        for y in range(h):
            c = IRON[1] if x == sx + 1 or y == 1 else IRON[3] if x == sx + sw - 2 or y >= h - 3 else IRON[2]
            if x in (sx, sx + sw - 1) or y in (0, h - 1):
                c = IRON[0]
            p.both(x, y, c)
    n = 7 if big else 0  # the small plank has no tongues: names need the room
    for d in range(n):
        half = 3 if d < n - 3 else n - 1 - d
        for y in range(mid - half - 1, mid + half + 2):
            edge = abs(y - mid) == half + 1
            c = IRON[0] if edge else IRON[1] if y == mid - half and half else IRON[2] if y <= mid else IRON[3]
            p.both(sx + sw - 1 + d, y, c)
    if big:
        p.both(sx + sw - 1 + n, mid, IRON[0])
    for y in ((5, 12, 19) if big else (3, 8)):
        x = sx + (3 if big else 1)
        for q in (x, w - 1 - x - (2 if big else 1)):
            if big:
                p.rect(q, y, q + 2, y + 2, IRON[0])
                p.rect(q, y, q + 1, y + 1, "#b9becb")
                p.put(q, y, "#eef0f6")
                p.put(q + 1, y + 1, "#7b8090")
            else:
                p.put(q, y, "#d6dae4")
                p.put(q + 1, y + 1, IRON[0])
    save("plank_b" + ("" if big else "_s"), p.a)


def plank_c(big):
    """C: a dark walnut guild sign, notched corners, inlaid gold line, a gold diamond at each end."""
    w, h, n = (104, 26, 4) if big else (60, 13, 2)
    p = Px(w, h)
    board(p, 1, 1, w - 2, h - 2, WALNUT, 41 if big else 42, 2)
    for y in range(h):
        for x in range(n):
            if y < n or y >= h - n:  # one square bite per corner
                p.both(x, y, None)
    for x in range(n, w - n):
        p.put(x, 0, None)
        p.put(x, h - 1, None)
    outline(p, "#120906")
    # The gold rim follows the notch one pixel in; bright on top, dark below.
    a = p.a[..., 3] > 0
    er = a.copy()
    for _ in range(1):
        q = np.pad(er, 1)
        er = q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:] & q[:-2, :-2] & q[2:, 2:] & q[:-2, 2:] & q[2:, :-2]
    q = np.pad(er, 1)
    er2 = q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:] & q[:-2, :-2] & q[2:, 2:] & q[:-2, 2:] & q[2:, :-2]
    for y, x in zip(*np.where(er & ~er2)):
        p.put(x, y, GOLD[1] if y < h * 0.3 else GOLD[2] if y < h * 0.7 else GOLD[3])
    if big:  # a thin routed groove inside the rim
        for x in range(9, w - 9):
            p.put(x, 4, WALNUT[0])
            p.put(x, h - 6, WALNUT[0])
            p.put(x, h - 5, WALNUT[4])
        for cx in (11, w - 12):
            p.gem(cx, 12, 3, GOLD)
        for cx in (17, w - 18):
            p.gem(cx, 12, 1, GOLD)
    save("plank_c" + ("" if big else "_s"), p.a)


# ---- ribbons ---------------------------------------------------------------------------------------------------------
# Drawn as light levels, 0 (outline) to 5 (light), then coloured by state: in game that is one grey sprite tinted with the
# theme's gold (ready, hover) or its border brown (off).
LEVELS = {
    "ready": ["#2a1b0a", "#5c421a", "#8a6a2c", "#b98f42", "#d9ad55", "#f3cd75"],
    "hover": ["#2a1b0a", "#6e5120", "#a98238", "#d9ad55", "#f3cd75", "#fff0c4"],
    "off": ["#120f0c", "#231d18", "#2f2720", "#3a3028", "#312922", "#5a4b3c"],
}


class Rib:
    """A ribbon of light levels; -1 is empty."""

    def __init__(self, w, h):
        self.w, self.h, self.a = w, h, np.full((h, w), -1)

    def both(self, x, y, v):
        if 0 <= y < self.h and 0 <= x < self.w:
            self.a[y, x] = self.a[y, self.w - 1 - x] = v

    def outline(self):
        a = self.a >= 0
        pad = np.pad(a, 1)
        self.a[~a & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])] = 0

    def save(self, name, press=None):
        for state, ramp in LEVELS.items():
            out = np.zeros((self.h, self.w, 4), np.uint8)
            for i, col in enumerate(ramp):
                out[self.a == i] = (*rgb(col), 255)
            save(f"{name}_{state}", out)


def swallowtail(r, x0, x1, y0, y1, notch, stitch):
    """A tail from x0 to under the face at x1, a V cut in its end, darker toward the fold."""
    mid = (y0 + y1) / 2
    for y in range(y0, y1 + 1):
        cut = int(round(notch * (1 - abs(y - mid) / ((y1 - y0) / 2 + 0.5))))
        for x in range(x0 + cut, x1 + 1):
            k = (x - x0) / max(1, x1 - x0)
            v = 3 if k < 0.45 else 2
            if y == y0:
                v = 4 if k < 0.45 else 3
            if y == y1:
                v = 2
            if stitch and y in (y0 + 2, y1 - 2) and x > x0 + cut + 1 and x % 3:
                v = 1 if v == 2 else 2
            r.both(x, y, v)


def face(r, x0, y0, y1, edges):
    """The front: a satin sheen, light above the middle and shaded below."""
    h = y1 - y0
    for y in range(y0, y1 + 1):
        t = (y - y0) / h
        for x in range(x0, r.w // 2 + 1):
            v = 4
            if y == y0:
                v = 5
            elif y == y1:
                v = 2
            elif y == y1 - 1:
                v = 3
            elif t > 0.74 and h > 14 and (x + y) % 2 == 0:
                v = 3
            elif 0.12 < t < 0.3 and h > 14 and (x + y) % 2 == 0:
                v = 5
            r.both(x, y, v)
    for y in edges:
        for x in range(x0 + 1, r.w // 2 + 1):
            if x % 4 < 2 or r.w // 2 - x < 0:
                r.both(x, y, 2)


def fold(r, x0, y0, w, h):
    for y in range(h):
        for x in range(w):
            if x >= y * w / h:
                r.both(x0 + x, y0 + y, 1)


def ribbon_a(big):
    """A: folded satin. Shaded swallowtails, deep folds, a stitched hem."""
    w, h, fx, fh, drop = (96, 30, 13, 22, 6) if big else (60, 18, 7, 14, 3)
    r = Rib(w, h)
    swallowtail(r, 1, fx + (6 if big else 4), 1 + drop, h - 2, 5 if big else 3, big)
    r.outline()
    face(r, fx, 1, fh, (3, fh - 3) if big else ())
    for y in range(0, fh + 2):
        r.both(fx - 1, y, 0)
    for x in range(fx - 1, w // 2 + 1):
        r.both(x, 0, 0)
        r.both(x, fh + 1, 0)
    fold(r, fx, fh + 2, 7 if big else 5, h - fh - 3)
    for y in range(fh + 1, h):  # close the fold's outer side
        r.both(fx + (7 if big else 5), y, 0)
    r.save("ribbon_a" + ("" if big else "_s"))


def ribbon_b(big):
    """B: a rolled banner. The ends curl into rolls; no tails, so nothing pokes out of a card."""
    w, h, rw = (96, 30, 9) if big else (60, 18, 6)
    r = Rib(w, h)
    y0, y1 = (3, h - 6) if big else (2, h - 4)
    face(r, rw + 1, y0, y1, (y0 + 2, y1 - 2) if big else ())
    for x in range(rw, w // 2 + 1):
        r.both(x, y0 - 1, 0)
        r.both(x, y1 + 1, 0)
    for y in range(y0, y1 + 1):  # the roll's shadow on the face
        r.both(rw + 1, y, 2)
        r.both(rw + 2, y, 3)
    levels = [2, 3, 4, 5, 5, 4, 3, 2] if big else [3, 5, 5, 4, 2]
    top, bot = 1, h - 2 - (1 if big else 0)
    for i, v in enumerate(levels):
        end = i in (0, len(levels) - 1)
        for y in range(top + end, bot + 1 - end):
            r.both(1 + i, y, v)
    # The rolled end: a dark spiral on top of the roll.
    for i in range(2, len(levels)):
        r.both(i, top + 1, 1)
    if big:
        for x in (3, 4, 5, 6):
            r.both(x, top + 3, 2)
        r.both(2, top + 2, 1)
        r.both(7, top + 2, 1)
        for x in range(2, 8):
            r.both(x, bot - 1, 2)
    r.outline()
    for y in range(top, bot + 1):
        r.both(rw if big else rw, y, 0)
    r.save("ribbon_b" + ("" if big else "_s"))


def ribbon_c(big):
    """C: a pennant. Pointed ends over a short darker back ribbon, a double rim and a diamond stud at each point."""
    w, h, fx, fh = (96, 30, 5, 22) if big else (60, 18, 3, 14)
    r = Rib(w, h)
    bx = fx + (7 if big else 4)
    swallowtail(r, 1, bx + (8 if big else 3), (9 if big else 5), h - 2, 4 if big else 2, False)
    r.a[r.a > 1] -= 1
    r.outline()
    mid = (1 + fh) / 2
    pt = 9 if big else 5
    f = Rib(w, h)
    for y in range(1, fh + 1):
        x0 = fx + int(round(pt * abs(y - mid) / (mid - 1)))
        for x in range(x0, w // 2 + 1):
            v = 5 if y == 1 else 2 if y == fh else 3 if y == fh - 1 else 4
            if x == x0:
                v = 5 if y < mid else 2
            f.both(x, y, v)
    if big:  # inner rim
        for y in range(4, fh - 2):
            f.both(fx + 4 + int(round(pt * abs(y - mid) / (mid - 1))), y, 2)
        for x in range(fx + 4 + int(round(pt * (mid - 4) / (mid - 1))), w // 2 + 1):
            f.both(x, 4, 2)
            f.both(x, fh - 3, 2)
    f.outline()
    r.a[f.a >= 0] = f.a[f.a >= 0]
    cx, cy, k = (fx + 11, int(mid), 2) if big else (fx + 5, int(mid), 1)
    for dy in range(-k - 1, k + 2):
        for dx in range(-k - 1, k + 2):
            d = abs(dx) + abs(dy)
            if d <= k + 1:
                r.both(cx + dx, cy + dy, 1 if d == k + 1 else 5 if dx + dy < 0 else 3)
    r.save("ribbon_c" + ("" if big else "_s"))


for size in (True, False):
    for draw in (plank_a, plank_b, plank_c, ribbon_a, ribbon_b, ribbon_c):
        draw(size)

# Today's tail, tinted as the game does (gold-dark when ready, border-light when off), for the "Now" row.
tail = np.asarray(Image.open(os.path.join(HERE, "../../Assets/Resources/Art/Ui/ribbon_tail.png")).convert("RGBA")).astype(float)
for state, tint in (("ready", "#8a6a2c"), ("off", "#5a4b3c")):
    t = tail.copy()
    t[..., :3] *= rgb(tint) / 255.0
    save("now_tail_" + state, t.astype(np.uint8))
    save("now_tail_" + state + "_r", t[:, ::-1].astype(np.uint8))
