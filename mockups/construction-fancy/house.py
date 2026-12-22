"""The house itself, for scene.py: stone by stone, tile by tile. House(p, at, stage).draw() paints it as far as it is built.
Lit from the left. Every size comes from `at` (Wide or Tall in scene.py)."""
import math
import random

from art.living_trees import LEAF
from art.living_trees_kit import c, mixc, ramp

STONE, SLATE = ramp("55505a 77726f 97907f b8ae96 d8cfb2"), ramp("2c3450 404c70 586a94 7c90b8 a8bcd8")
TILE = ramp("5e2622 8c3a2a b4502f d4713f f09c5e")
WOOD, NEW = ramp("2e1c16 4a2e20 6c442a 8e6038 b4824e"), ramp("6e4826 9c6c38 c8965a e4ba7c f8dca4")
CHAR = ramp("16120f 2a211c 40322a 5c493c 7a6350")
PLASTER, GLASS = (240, 224, 186), ("#40566c", "#6c8ca4", "#b8d4dc")
IVY = ramp("1c4024 2c6030 4c8838 84b448")


def sh(col, k):
    return tuple(max(0, min(255, int(v * k))) for v in c(col))


def pick(rmp, v):
    return rmp[max(0, min(len(rmp) - 1, int(v + .5)))]


def masonry(p, x0, y0, x1, y1, seed, cols=STONE, row=4, wide=(5, 9), clip=None, lit=None, moss=0.0):
    """Coursed stone, each with a lit top and left edge, from the foot up."""
    r, y = random.Random(seed), int(y1)
    while y >= y0:
        x = int(x0) - r.randint(0, 5)
        while x <= x1:
            w, b = r.randint(*wide), r.choice((1.4, 2, 2, 2.4, 3))
            for yy in range(y - row + 1, y + 1):
                for xx in range(x, x + w):
                    if xx < x0 or xx > x1 or yy < y0 or (clip and not clip(xx, yy)):
                        continue
                    v = 0 if yy == y or xx == x + w - 1 else b + (1 if yy == y - row + 1 or xx == x else 0) - (.6 if r.random() < .12 else 0)
                    col = pick(cols, v)
                    if moss and yy <= y - row + 2 and r.random() < moss:
                        col = r.choice(IVY[1:])
                    p.dot(xx, yy, sh(col, lit(xx, yy)) if lit else col)
            x += w
        y -= row


def plaster(p, x0, y0, x1, y1, seed, lit=1.0, eave=3):
    r = random.Random(seed)
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            k = lit * (1 - .22 * max(0, 1 - (y - y0) / max(1, eave))) * (1 + .05 * math.sin(x * .7 + seed) * math.sin(y * .9)) - (.07 if r.random() < .07 else 0)
            if y > y1 - 3 and r.random() < .3:
                k -= .10
            p.dot(x, y, sh(PLASTER, k))


def beam(p, x0, y0, x1, y1, w=3, cols=WOOD, k=1.0):
    """A squared timber: a lit edge, grain, a dark edge."""
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
    flat = abs(x1 - x0) > abs(y1 - y0)
    for i in range(n + 1):
        x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
        for j in range(w):
            v = 3.3 if j == 0 else 1.0 if j == w - 1 else 2.2
            if (i * 7 + j * 5 + int(x0) * 3) % 11 == 0:
                v -= 1
            col = sh(pick(cols, v), k)
            p.dot(x if flat else x - w // 2 + j, y - w // 2 + j if flat else y, col)


def tiles(p, y0, y1, edge, seed, cols=TILE, tw=5, rh=4, lit=None, moss=0.0, gone=None):
    """A tiled slope between edge(y)'s left and right ends; every tile rounded at its foot."""
    tone = {}
    r = random.Random(seed)
    for y in range(int(y0), int(y1) + 1):
        k, j = divmod(y - int(y0), rh)
        xl, xr = edge(y)
        for x in range(int(xl), int(xr) + 1):
            q, u = divmod(x + (k % 2) * (tw // 2 + 1), tw)
            b = tone.setdefault((k, q), r.choice((1.7, 2, 2, 2.3, 2.6, 3)))
            if gone and gone(x, k, q):
                continue
            v = b + (.9 if j == 0 else 0) - (1.7 if j == rh - 1 else 0) - (.9 if u == tw - 1 else 0) - (.8 if j == rh - 2 and u in (0, tw - 2) else 0)
            col = pick(cols, v)
            if moss and j == 0 and (q * 7 + k * 13) % 17 < moss * 17:
                col = IVY[2 + (q % 2)]
            p.dot(x, y, sh(col, lit(x, y)) if lit else col)


def ivy(p, x, y, w, h, seed, bloom=None):
    """Leaves climbing from (x, y): thick at the foot, thinning out up the wall."""
    r = random.Random(seed)
    for _ in range(int(w * h * .75)):
        q = r.random() ** 1.5
        a, b = x + r.gauss(0, .5) * w * (1 - q * .55) * .5 + 2 * math.sin(q * 5 + seed), y - q * h
        col = r.choice(IVY[:3] if a > x else IVY[1:])
        p.rect(a, b, a + 1, b, col)
        if bloom and r.random() < .13:
            p.rect(a, b, a + 1, b + 1, bloom); p.dot(a, b, mixc(bloom, "#ffffff", .5))


class House:
    def __init__(self, p, at, stage, lamps):
        self.p, self.at, self.s, self.lamps = p, at, stage, lamps
        self.g = g = at.g
        self.x0, self.x1 = at.x0, at.x0 + at.bays * at.step
        self.f1, self.f2, self.ev, self.rd, self.gp = (g - v for v in at.rise)  # plinth, upper floor, eaves, ridge, gable's peak
        self.posts = [at.x0 + i * at.step for i in range(at.bays + 1)]
        self.gx = self.posts[2]  # the front gable spans the first two bays
        self.gm = (self.x0 + self.gx) / 2
        self.hx = self.x1 - at.step // 2 - 1  # the old hearth, in the last bay: it outlives the ruin
        self.wins, self.lanterns, self.chimney, self.pole = [], [], None, None
        self.door = self.posts[at.door] + at.step // 2

    def lit(self, x, y=0):
        """Brighter towards the sun's end."""
        return 1.10 - .26 * (x - self.x0) / (self.x1 - self.x0)

    # ---------------------------------------------------------------- parts
    def window(self, x, y, w, h, on=True, shut=True, box=True, bars=2, col=(92, 128, 92)):
        p = self.p
        x, y = int(x), int(y)
        p.rect(x - 2, y - 2, x + w + 1, y + h + 1, WOOD[1]); p.line([(x - 2, y - 2), (x + w + 1, y - 2)], WOOD[4])
        if shut:
            for a in (x - 6, x + w + 2):
                p.rect(a, y - 1, a + 3, y + h, sh(col, 1.0 if a < x else .84))
                for q in range(y, y + h + 1, 2):
                    p.line([(a + 1, q), (a + 2, q)], sh(col, .68))
                p.line([(a, y - 1), (a, y + h)], sh(col, 1.35))
        k = self.lamps if on else 0
        for j in range(h):
            for i in range(w):
                if k > .2:
                    p.dot(x + i, y + j, mixc("#ffe9a0", "#f09a40", min(1, (j / h) * .9 + abs(i / w - .5) * .5)), k * .95)
                else:
                    p.dot(x + i, y + j, GLASS[2] if (i + j) % 7 == 1 else GLASS[1] if i + j < (w + h) * .45 else GLASS[0])
        for b in range(1, bars):
            p.line([(x + w * b // bars, y), (x + w * b // bars, y + h - 1)], WOOD[1])
        p.line([(x, y + h // 2), (x + w - 1, y + h // 2)], WOOD[1])
        p.line([(x - 3, y + h + 1), (x + w + 2, y + h + 1)], STONE[4])
        if box:
            r = random.Random(x * 31 + y)
            p.rect(x - 2, y + h + 2, x + w + 1, y + h + 4, WOOD[2]); p.line([(x - 2, y + h + 4), (x + w + 1, y + h + 4)], WOOD[0])
            for q in range(x - 2, x + w + 2):
                p.dot(q, y + h + 2 - r.randint(0, 1), r.choice(IVY[1:]))
                if r.random() < .6:
                    p.dot(q, y + h + r.randint(0, 1), r.choice(("#f05868", "#ffd050", "#fff4ec", "#d880f0")))
        if on:
            self.wins.append((x + w / 2, y + h / 2, w))

    def frame(self, k=1.0, dx=0, dy=0, cols=WOOD, upper=True, braces=True):
        """Posts, sills, plates and braces of the two storeys."""
        p, (x0, x1) = self.p, (self.x0 + dx, self.x1 + dx)
        f1, f2, ev = self.f1 + dy, self.f2 + dy, self.ev + dy
        if braces:
            for i, (a, b) in enumerate(zip(self.posts, self.posts[1:])):
                a, b = a + dx, b + dx
                if i in self.at.crossed:
                    beam(p, a + 2, ev + 2, b - 2, f2 - 2, 2, cols, k * .94); beam(p, a + 2, f2 - 2, b - 2, ev + 2, 2, cols, k * .94)
                elif i != self.at.door:
                    s = -1 if i % 2 else 1
                    beam(p, a + 2 if s > 0 else b - 2, f2 + 8, a + 8 if s > 0 else b - 8, f2 + 2, 2, cols, k * .94)
        for a in self.posts:
            beam(p, a + dx, ev, a + dx, f1, 3, cols, k * self.lit(a))
        for y in (f1, f2, ev):
            beam(p, x0 - (3 if y == f2 else 1), y, x1 + (3 if y == f2 else 1), y, 3, cols, k)
        if upper:
            for a in self.posts:  # the ends of the floor beams
                p.rect(a + dx - 1, f2 + 2, a + dx + 1, f2 + 3, sh(cols[1], k))

    def plinth(self, k=1.0):
        p = self.p
        n = int((self.x1 - self.x0 + 8) * k)
        masonry(p, self.x0 - 4, self.f1, self.x0 - 4 + n, self.g, 41, wide=(6, 11), row=max(3, (self.g - self.f1) // 2 + 1), lit=self.lit)
        p.line([(self.x0 - 4, self.f1), (self.x0 - 4 + n, self.f1)], STONE[4])

    def hearth(self, top, moss=.0, k=1.0):
        """The old hearth and its stack, from the ground up to `top`."""
        p, x, g = self.p, self.hx, self.g
        sho = g - 25
        clip = lambda xx, yy: abs(xx - x) <= (10 if yy > sho else max(5, 10 - (sho - yy) * .8))
        masonry(p, x - 10, top, x + 10, g - 2, 17, clip=clip, lit=lambda xx, yy: k * (1.12 - .024 * (xx - x + 10)), wide=(4, 7), moss=moss)
        p.ell(x - 5, g - 15, x + 5, g - 5, "#241c1e"); p.rect(x - 5, g - 10, x + 5, g - 3, "#241c1e")  # the fireplace
        p.rect(x - 8, g - 18, x + 8, g - 16, sh(WOOD[3], k)); p.line([(x - 8, g - 18), (x + 8, g - 18)], sh(WOOD[4], k))

    def stack(self):
        """The chimney over the finished roof."""
        p, x = self.p, self.hx
        top = self.rd - 13
        masonry(p, x - 5, top, x + 5, self.rd + 9, 18, lit=lambda xx, yy: 1.14 - .04 * (xx - x + 5), wide=(4, 6), row=3)
        p.rect(x - 7, top - 3, x + 7, top - 1, STONE[2]); p.line([(x - 7, top - 3), (x + 7, top - 3)], STONE[4]); p.line([(x - 7, top - 1), (x + 7, top - 1)], STONE[0])
        for a in (-3, 3):
            p.rect(x + a - 1, top - 7, x + a + 1, top - 4, TILE[2]); p.line([(x + a - 1, top - 7), (x + a - 1, top - 4)], TILE[4])
        self.chimney = (x, top - 8)

    def slope(self, y):
        k = (y - self.rd) / (self.ev - self.rd)
        return self.x0 + 8 - 13 * k, self.x1 - 9 + 15 * k

    def rafters(self, laid=0.0):
        """The bare roof, its left part tiled already."""
        p, n = self.p, 15 if self.at.bays > 5 else 11
        (a0, a1), (b0, b1) = self.slope(self.rd), self.slope(self.ev)
        for i in range(n + 1):  # the far slope's, then the near one's
            q = i / n
            p.line([(a0 + (a1 - a0) * q + 3, self.rd), (b0 + (b1 - b0) * q + 6, self.ev - 1)], sh(NEW[0], .75))
        for i in range(n + 1):
            q = i / n
            beam(p, a0 + (a1 - a0) * q, self.rd, b0 + (b1 - b0) * q, self.ev, 2, NEW, .98)
        for k in (.36, .70):
            y = self.rd + (self.ev - self.rd) * k
            xl, xr = self.slope(y)
            beam(p, xl, y, xr, y, 2, NEW, .9)
        beam(p, a0 - 1, self.rd, a1 + 1, self.rd, 3, NEW)
        if laid:
            cut = self.x0 + (self.x1 - self.x0) * laid
            tiles(p, self.rd + 1, self.ev + 1, self.slope, 5, lit=self.lit, gone=lambda x, k, q: x > cut + 9 * k - 30 + (q % 2) * 5)

    def roof(self):
        p = self.p
        tiles(p, self.rd, self.ev + 2, self.slope, 5, lit=lambda x, y: self.lit(x) * (.94 + .12 * (y - self.rd) / (self.ev - self.rd)), moss=.10)
        a, b = self.slope(self.rd)
        for x in range(int(a) - 1, int(b) + 2):  # ridge tiles
            p.rect(x, self.rd - 2, x, self.rd, TILE[1] if (x - int(a)) % 6 == 0 else TILE[4] if (x - int(a)) % 6 == 1 else TILE[3])
        a, b = self.slope(self.ev + 2)
        p.line([(a, self.ev + 3), (b, self.ev + 3)], WOOD[0])

    def gable(self, how):
        """The front gable: 'frame', 'walled' (no tiles yet) or 'done'."""
        p, m, ev, gp = self.p, self.gm, self.ev, self.gp
        w = (self.gx - self.x0) / 2 + 5
        cols = NEW if how == "frame" else WOOD
        if how != "frame":
            for y in range(int(gp) + 4, int(ev)):  # the wall
                h = (y - gp) / (ev - gp) * w - 3
                for x in range(int(m - h), int(m + h) + 1):
                    p.dot(x, y, sh(PLASTER, (1.08 if x < m else .96) + .05 * math.sin(x * .9) * math.sin(y * .7) - .26 * max(0, 1 - (h - abs(x - m)) / 3)))
            if how == "done":  # its shadow on the big roof
                for y in range(int(gp) + 6, int(ev) + 2):
                    h = (y - gp) / (ev - gp) * w
                    for q in range(1, 9):
                        x, yy = int(m + h + q), y
                        if yy >= self.rd and x < 575:
                            a = p.img.getpixel((min(x, p.img.width - 1), yy))
                            p.dot(x, yy, sh(a, .66 + q * .03))
        for q in (-.5, 0, .5):
            beam(p, m + q * w, gp + abs(q) * (ev - gp) + 3, m + q * w, ev, 2, cols)
        y = ev - (ev - gp) * .36
        beam(p, m - w * .62, y, m + w * .62, y, 2, cols)
        for s in (-1, 1):
            if how == "done":
                for j in range(6):  # the verge: two tiles deep, then a carved board
                    n = int(ev - gp) + 4
                    for i in range(n + 1):
                        q = i / n
                        x, yy = m + s * (w + 2) * q, gp - 3 + (ev - gp + 5) * q + j
                        col = pick(TILE, (3.4 if s < 0 else 2.2) - (1.6 if i % 5 == 4 else 0) - (.5 * j)) if j < 4 else (WOOD[4] if j == 4 else WOOD[1])
                        p.dot(x, yy, col)
            else:
                beam(p, m, gp, m + s * w, ev + 1, 3, cols, 1.05 if s < 0 else .85)
        if how == "done":
            p.line([(m, gp - 8), (m, gp - 3)], WOOD[1]); p.dot(m, gp - 9, "#f8d048"); p.dot(m - 1, gp - 6, "#f8d048"); p.dot(m + 1, gp - 6, "#f8d048")
            p.ell(m - 4, y - 9, m + 3, y - 2, WOOD[1])  # a round window
            p.ell(m - 3, y - 8, m + 2, y - 3, "#ffd880" if self.lamps > .2 else GLASS[1], self.lamps * .9 if self.lamps > .2 else 0)
            p.line([(m, y - 8), (m, y - 3)], WOOD[1]); p.line([(m - 3, y - 5), (m + 2, y - 5)], WOOD[1])

    def dormer(self, x):
        p, b = self.p, self.ev - 5
        t = b - 11
        p.rect(x - 6, t, x + 6, b, PLASTER); p.rect(x + 3, t, x + 6, b, sh(PLASTER, .82))
        self.window(x - 3, t + 3, 6, 6, shut=False, box=False)
        for s in (-1, 1):
            for j in range(4):
                for i in range(11):
                    p.dot(x + s * i, t - 7 + i * .8 + j, pick(TILE, (3.6 if s < 0 else 2.2) - j * .8 - (1 if i % 4 == 3 else 0)))
        for i in range(9):  # its shadow on the tiles
            p.dot(x + 8 + i % 3, b - i, TILE[0])

    def walls(self, part=False):
        """The ground floor in stone, the upper in plaster; part: only the first bays plastered, the next woven."""
        p, at = self.p, self.at
        masonry(p, self.x0, self.f2 + 2, self.x1, self.f1 - 1, 23, lit=lambda x, y: self.lit(x) * (.80 if y < self.f2 + 5 else 1), row=4)
        for i, (a, b) in enumerate(zip(self.posts, self.posts[1:])):
            if not part or i < 2:
                plaster(p, a, self.ev, b, self.f2, 60 + i, self.lit(a), 6 if not part else 1)
            elif i == 2:  # woven hazel, waiting for its plaster
                for y in range(int(self.ev) + 2, int(self.f2) - 1):
                    for x in range(int(a) + 2, int(b) - 1):
                        p.dot(x, y, pick(NEW, 1.8 + 1.1 * math.sin(x * 1.05 + (y // 2 % 2) * math.pi) - (y % 2) * 1.2))

    def entrance(self, done=True):
        p, x, g = self.p, int(self.door), self.g
        f = self.f1 + 1
        if not done:
            p.rect(x - 6, f - 17, x + 6, f, "#2c2226"); beam(p, x - 7, f - 18, x + 7, f - 18, 2, NEW)
            return
        p.rect(x - 8, f - 18, x + 8, f, STONE[3]); p.ell(x - 8, f - 23, x + 8, f - 10, STONE[3])  # dressed stone round it
        for q in range(-8, 9, 4):
            p.dot(x + q, f - 20 + abs(q) // 3, STONE[1])
        for y in range(f - 17, f, 5):
            p.line([(x - 8, y), (x - 7, y)], STONE[1]); p.line([(x + 7, y), (x + 8, y)], STONE[1])
        p.ell(x - 6, f - 21, x + 6, f - 9, WOOD[0]); p.rect(x - 6, f - 15, x + 6, f, WOOD[0])
        p.ell(x - 5, f - 20, x + 5, f - 9, "#944a30"); p.rect(x - 5, f - 15, x + 5, f, "#944a30")
        for q in (-3, 0, 3):
            p.line([(x + q, f - 18), (x + q, f)], "#6c3020")
        p.line([(x - 5, f - 17), (x - 5, f)], "#c87048")
        for y in (f - 14, f - 4):
            p.line([(x - 5, y), (x + 1, y)], "#383440")
        p.dot(x + 4, f - 8, "#ffd860"); p.dot(x + 4, f - 7, "#c89030")
        for i in range(3):  # steps
            w = 9 + i * 3
            p.rect(x - w, f + i * 3, x + w, f + 2 + i * 3, STONE[3]); p.line([(x - w, f + i * 3), (x + w, f + i * 3)], STONE[4]); p.line([(x - w, f + 2 + i * 3), (x + w, f + 2 + i * 3)], STONE[0])
        for s in (-1, 1):  # a hood on brackets
            for j in range(4):
                for i in range(14):
                    p.dot(x + s * i, f - 32 + i * .55 + j, pick(TILE, (3.6 if s < 0 else 2.3) - j * .8 - (1 if i % 4 == 3 else 0)))
            beam(p, x + s * 11, f - 23, x + s * 9, f - 17, 2)
        p.line([(x - 11, f - 13), (x - 11, f - 11)], "#383440")
        self.lantern(x + 12, f - 13); self.lantern(x - 12, f - 13)

    def lantern(self, x, y):
        p, k = self.p, max(self.lamps, .0)
        p.line([(x - 1, y - 4), (x + 1, y - 4)], "#302c34"); p.rect(x - 1, y - 3, x + 1, y, "#ffe090" if k > .2 else "#d8c078", k); p.line([(x - 1, y + 1), (x + 1, y + 1)], "#302c34")
        p.dot(x, y - 5, "#302c34")
        self.lanterns.append((x, y - 2))

    # ---------------------------------------------------------------- what comes later
    def wing(self):
        """The workshop wing: a wide arched door on the forge, a cart's width."""
        p, g, a, b = self.p, self.g, self.x1 + 2, self.x1 + self.at.wing
        f, ev, rd = self.f1 + 2, self.f2 - 1, self.f2 - 19
        lit = lambda x, y: .98 - .20 * (x - a) / (b - a)
        masonry(p, a, f, b + 2, g, 42, lit=lit)
        masonry(p, a, g - 14, b, f, 43, lit=lit)
        plaster(p, a, ev, b, g - 14, 77, .92, 5)
        for x in range(int(a) + 1, int(b) + 1, max(10, int((b - a) / 3))):
            beam(p, x, ev, x, f, 3, k=.92)
        beam(p, b, ev, b, f, 3, k=.84)
        beam(p, a, g - 14, b, g - 14, 2, k=.9)
        m = int(a + (b - a) * .40)
        p.ell(m - 10, g - 24, m + 10, g - 4, STONE[3]); p.rect(m - 10, g - 14, m + 10, g, STONE[3])
        for q in range(-9, 10, 3):
            p.dot(m + q, g - 14 - math.sqrt(max(0, 81 - q * q)), STONE[1])
        glow = self.lamps
        p.ell(m - 8, g - 22, m + 8, g - 6, "#3a2018"); p.rect(m - 8, g - 14, m + 8, g, "#3a2018")
        if glow > .2:
            p.ell(m - 7, g - 21, m + 7, g - 6, "#f08c38", glow * .7); p.rect(m - 7, g - 13, m + 7, g - 1, "#ffb050", glow * .7)
        p.rect(m - 6, g - 8, m + 6, g - 7, WOOD[1]); p.rect(m - 5, g - 6, m - 4, g, WOOD[1]); p.rect(m + 4, g - 6, m + 5, g, WOOD[1])  # a bench inside
        p.rect(m - 3, g - 11, m + 1, g - 9, WOOD[2])
        p.rect(m - 13, g - 19, m - 9, g, "#7c4a2c"); p.line([(m - 13, g - 19), (m - 13, g)], "#b07444"); p.line([(m - 11, g - 19), (m - 11, g)], "#54301e")  # its leaf, open
        p.line([(m - 13, g - 15), (m - 9, g - 15)], "#302c34"); p.line([(m - 13, g - 5), (m - 9, g - 5)], "#302c34")
        self.wins.append((m, g - 10, 16))
        if b < p.img.width - 6:
            self.window(b - 11, g - 23, 6, 6, shut=False)

        def edge(y):
            k = (y - rd) / (ev - rd)
            return a - 2, b - 8 + 13 * k
        tiles(p, rd, ev + 2, edge, 9, lit=lambda x, y: 1.02 - .20 * (x - a) / (b - a), moss=.10)
        for x in range(int(a) - 2, int(b) - 6):
            p.rect(x, rd - 1, x, rd, TILE[1] if x % 6 == 0 else TILE[3])
        p.line([(a - 2, ev + 3), (b + 5, ev + 3)], WOOD[0])
        for y in range(int(rd), int(ev) + 2):  # the big house's shade on it
            for x in range(int(a) - 2, int(a) + 3):
                p.dot(x, y, sh(p.img.getpixel((min(x, p.img.width - 1), y)), .74))

    def tower(self):
        p, g, w = self.p, self.g, self.at.tower
        x0, x1 = self.x0 - w - 1, self.x0 - 1
        m, tt = (x0 + x1) / 2, g - self.at.tall[0]
        pk = g - self.at.tall[1]
        round_ = lambda x, y: 1.16 - .55 * abs((x - x0) / (x1 - x0) - .28) ** 1.3 * 1.25
        pale = ramp("6c645e 948a7c b4a890 d0c4a6 ece2c4")
        masonry(p, x0 - 2, g - 5, x1 + 1, g, 71, lit=round_, row=3)
        masonry(p, x0, tt, x1, g - 5, 72, cols=pale, lit=round_, row=4, wide=(5, 8))
        for y in (g - int(self.at.tall[0] * .36), g - int(self.at.tall[0] * .70)):  # string courses
            for x in range(int(x0) - 1, int(x1) + 2):
                p.dot(x, y, sh(pale[4], round_(x, y))); p.dot(x, y + 1, sh(pale[1], round_(x, y)))
        for x in range(int(x0) - 3, int(x1) + 4):  # the gallery on its corbels
            k = 1.14 - .5 * abs((x - x0) / (x1 - x0) - .28)
            for y in range(tt - 5, tt + 1):
                if y > tt - 3 or (x - int(x0)) % 4 < 3:
                    p.dot(x, y, sh(pale[4 if y == tt - 5 else 3], k))
            if (x - int(x0)) % 4 < 2:
                p.dot(x, tt + 1, sh(pale[1], k)); p.dot(x, tt + 2, sh(pale[0], k))

        def edge(y):
            k = (y - pk) / (tt - 5 - pk)
            h = (w / 2 + 5) * k ** 1.12
            return m - h, m + h
        tiles(p, pk, tt - 4, edge, 73, SLATE, 4, 3, lit=lambda x, y: 1.16 - .5 * abs((x - edge(y)[0]) / max(1, edge(y)[1] - edge(y)[0]) - .25))
        a, b = edge(tt - 4)
        p.line([(a, tt - 3), (b, tt - 3)], SLATE[0])
        p.line([(m, pk - 11), (m, pk + 1)], "#4a3a34"); p.dot(m, pk - 12, "#ffd860")
        self.pole = (m, pk - 10)
        for y in (tt + 9, g - int(self.at.tall[0] * .55), g - 22):  # tall narrow windows
            k = self.lamps
            p.ell(m - 4, y - 4, m + 3, y + 3, pale[4]); p.rect(m - 4, y, m + 3, y + 9, pale[4])
            p.ell(m - 3, y - 3, m + 2, y + 3, "#ffe08c" if k > .2 else GLASS[1], k); p.rect(m - 3, y, m + 2, y + 8, "#ffc860" if k > .2 else GLASS[0], k)
            p.line([(m, y - 3), (m, y + 8)], WOOD[1]); p.line([(m - 3, y + 3), (m + 2, y + 3)], WOOD[1])
            self.wins.append((m, y + 3, 7))

    # ---------------------------------------------------------------- the ruin
    def ruin(self):
        """The Abandoned Shack: one end wall and the hearth still stand, the roof slid down between them long ago."""
        p, g, x0, x1 = self.p, self.g, self.x0, self.x1
        r, n = random.Random(3), x1 - x0
        X = lambda q: x0 + n * q
        ks = ((0, 45), (.10, 47), (.17, 41), (.27, 39), (.31, 29), (.38, 25), (.42, 13), (.50, 9), (.60, 6), (.70, 14), (.78, 19), (.86, 14), (1, 10), (1.1, 6))

        def wall(x):  # broken off stone by stone
            q = (x - x0) // 6 * 6 / n
            for (a, u), (b, v) in zip(ks, ks[1:]):
                if q < b:
                    return int((u + (v - u) * max(0, q - a) / (b - a)) / 4) * 4 + 1
            return 5
        hole = lambda x, y: X(.11) < x < X(.21) and g - 33 < y < g - 19
        for x in range(int(X(.11)), int(X(.21)) + 1):  # the inside of its window: ivy dark
            p.line([(x, g - 22 - (x * 7) % 5), (x, g - 19)], IVY[0])
        masonry(p, x0 - 3, g - 48, x1 + 3, g, 31, clip=lambda x, y: y > g - wall(x) and not hole(x, y), lit=lambda x, y: .96 * self.lit(x), moss=.20)
        beam(p, X(.09), g - 34, X(.23), g - 34, 3, CHAR, 1.2)
        p.line([(X(.10), g - 18), (X(.22), g - 18)], STONE[4])
        self.hearth(self.rd + 14, .12, .96)
        for q in (-6, -1, 5):  # its broken head
            p.rect(self.hx + q - 1, self.rd + 11 + abs(q), self.hx + q + 2, self.rd + 16, STONE[2]); p.line([(self.hx + q - 1, self.rd + 11 + abs(q)), (self.hx + q + 1, self.rd + 11 + abs(q))], STONE[4])
        # the roof: rafters leaning from the wall to the ground, a torn sheet of tiles still on them
        for q in (0, .055, .11, .165):
            beam(p, X(.27 + q), g - 46 + q * 30, X(.56 + q), g + 1, 3, CHAR, 1.25)
        jag = [r.randint(-4, 4) for _ in range(20)]

        def edge(y):
            k = (y - (g - 38)) / 36
            j = jag[int(y - g + 38) // 4]
            return X(.33 + .185 * k) + j * .5, X(.50 + .20 * k) + j
        for y in range(g - 38, g - 1):
            a, b = edge(y)
            p.line([(a, y), (b, y)], "#2e2224")
        tiles(p, g - 38, g - 2, edge, 12, ramp("4c2620 7c3a2a a0503a c07050 dc9870"), gone=lambda x, k, q: (q * 5 + k * 3) % 11 == 0, moss=.24)
        beam(p, X(.74), g - 8, X(.755), g - 33, 4, CHAR, 1.2); beam(p, X(.70), g - 31, X(.88), g - 26, 3, CHAR, 1.2)
        for _ in range(60):  # rubble
            x, y, w = r.gauss(X(.55), n * .30), r.randint(g - 1, g + 8), r.randint(2, 6)
            cols = r.choice((STONE, STONE, STONE, TILE))
            z = max(1, w // 2)
            p.rect(x, y + 1, x + w + 1, y + 1, "#2c3a28"); p.rect(x, y - z, x + w, y, cols[2]); p.line([(x, y - z), (x + w - 1, y - z)], cols[4]); p.line([(x + w, y - z + 1), (x + w, y)], cols[0])
        ivy(p, x0 + 3, g - 2, 11, 48, 6); ivy(p, X(.29), g - 20, 8, 20, 8); ivy(p, self.hx + 8, g - 2, 10, 40, 5)
