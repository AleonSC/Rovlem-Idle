"""Mining's living light backdrop, behind the rock list (mockups/mining-cavern), as detailed as Woodcutting's forest
(living_forest.py) and drawn with the same kit: a great cavern the miners have broken into. A pale shaft of light (sun or
moon: nothing tints it by the hour) falls through the roof onto giant crystals in a lake that mirrors them; old galleries
in the haze, a trestle with ore carts, a timbered tunnel mouth, a hoist, a canary in its cage and a mole. Wide (432x150)
and upright for phones (144x256), a 4 s loop each; living_backdrops.py hands them on. BackdropFx's ore cart still rolls
along the front track (fx())."""

from .living_trees_kit import *  # noqa: F401,F403

NEAR = ("#1a1422", "#3c3040", "#62504e", "#957a62", "#c8a880")      # dark, shade, body, lit, edge
FAR = "#4a8ca6"                                                     # the cavern's haze
WOOD = "2a1810 4e3018 7a4c26 a87038 d49c58"
LAMP, COLD = (1.0, .68, .34), (.50, .86, 1.0)
CYAN, VIOLET = "0e3c5c 1c7a9c 48c0d8 a4f0f4 f4ffff", "2c1c5c 5a3ca4 9470e0 ccb4ff fcf4ff"
ORES = {"copper": ("#6e3418", "#c8682c", "#ffb070", "#3c8c70"), "gold": ("#7c5010", "#d8a028", "#fff0a0", "#d8a028"),
        "silver": ("#3c4254", "#8490a8", "#e4ecf8", "#6c7890")}


def bend(d):
    """d to the power 1.75."""
    return d * np.sqrt(d) * np.sqrt(np.sqrt(d))


class Wide:
    """Where things stand."""
    reach = 150                                                     # how far the crystals light
    size, shore, sky, c0 = (432, 150), 111, 104, 226
    roof, left, right = (14, 40), (104, 118), (338, 322)            # the near rock: roof height mid and sides; walls at the top and the foot
    hole, shaft = 262, ((262, 15), (238, 5), (290, 6))              # the hole in the roof and the light through it
    slant = -.32
    crystal, scale = (226, 117), 1.0
    tunnel = (56, 128, 42, 54)                                      # middle, foot, width, height
    head = (372, 126, 30)                                           # the headframe: middle, foot, top
    deck, deck_x = 87, (92, 344)
    front, rail = (124, 129), 135
    lamps = ((91, 80), (18, 78), (346, 76), (414, 72), (293, 115))
    cage, crate, barrel = (112, 74), (290, 131), (100, 130)
    heaps = ((132, 131, 30, 12, "copper"), (326, 131, 30, 12, "gold"))
    veins = ((4, 60, 40, -24, "copper"), (60, 52, 36, -26, "gold"), (400, 100, 30, 10, "silver"))
    rubies = ((406, 46, 1.0), (26, 112, .8))
    mole, bats, drips = (254, 131), (246, 26, 50, 8), ((168, 119, .1), (140, 114, .6))
    galleries = ((112, 154, 58), (118, 146, 74), (300, 336, 66), (284, 322, 48))
    columns = ((166, 9, .52), (312, 7, .58), (196, 5, .74), (280, 4, .76))


class Tall:
    reach = 120
    size, shore, sky, c0 = (144, 256), 178, 168, 74
    roof, left, right = (18, 66), (24, 22), (120, 124)
    hole, shaft = 92, ((92, 13), (76, 4), (110, 5))
    slant = -.16
    crystal, scale = (71, 187), .80
    tunnel = (19, 214, 30, 42)
    head = (120, 214, 96)
    deck, deck_x = 142, (14, 134)
    front, rail = (206, 212), 238
    lamps = ((37, 180), (14, 120), (129, 150), (89, 212))
    cage, crate, barrel = (36, 132), (86, 228), (131, 230)
    heaps = ((50, 229, 28, 11, "copper"),)
    veins = ((0, 146, 26, -14, "copper"), (0, 86, 28, -9, "gold"))
    rubies = ((131, 74, .8),)
    mole, bats, drips = (108, 232), (80, 62, 26, 14), ((44, 190, .1), (98, 186, .6))
    galleries = ((28, 58, 92), (28, 52, 110), (88, 114, 112))
    columns = ((36, 6, .55), (104, 5, .62), (60, 4, .76))


def rock(p, x, y, w, h, r, pal=NEAR, sun=1, lit=1.0):
    """A quarried block standing on y: a lit top, a face to the light and one in shade."""
    j = lambda k: r.uniform(-k, k)
    dk, sh, md, lt, hi = pal
    a, b = (x - w * .5, y), (x - w * .5 + j(1), y - h * .55 + j(1.5))
    e, f = (x + w * .5 + j(1), y - h * .52 + j(1.5)), (x + w * .5, y)
    t0, t1 = (x - w * .24 + j(1.5), y - h + j(1)), (x + w * .24 + j(1.5), y - h * .95 + j(1))
    k, g = (x - w * .10 * sun + j(1.5), y - h * .56 + j(1)), (x - w * .06 * sun, y)
    p.poly([(q[0] + (1 if q[0] > x else -1), q[1] - (0 if q[1] > y - 1 else 1)) for q in (a, b, t0, t1, e, f)], dk, 0, lit)
    p.poly([a, b, k, g], sh if sun > 0 else md, 0, lit)
    p.poly([g, k, e, f], md if sun > 0 else sh, 0, lit)
    p.poly([b, t0, t1, e, k], lt, 0, lit)
    p.line([t0, t1], hi, 0, lit)
    p.line([k, (k[0] + 1, k[1] + h * .22)], dk, 0, lit)
    if r.random() < .5:
        q = r.uniform(.15, .4) * sun
        p.line([(x + q * w, y - h * .40), (x + q * w + 2, y - h * .22), (x + q * w, y - 2)], sh, 0, lit)


def fang(p, x, y, ln, w, pal=NEAR, sun=1, lit=1.0, up=False):
    """A stalactite hanging from (x, y), or a stalagmite standing on it."""
    s = -1 if up else 1
    for i in range(int(ln) + 1):
        k = i / ln
        hw = w / 2 * (1 - k) * math.sqrt(math.sqrt(1 - k)) + .4 + .5 * (math.sin(i * 1.1 + x) > .7)
        yy = y + s * i
        p.line([(x - hw - 1, yy), (x + hw + 1, yy)], pal[0], 0, lit)
        p.line([(x - hw, yy), (x + hw, yy)], pal[1], 0, lit)
        p.line([(x - hw * .1 * sun, yy), (x + hw * sun, yy)], pal[2], 0, lit)
        if hw > 1.2:
            p.line([(x + hw * .45 * sun, yy), (x + hw * .8 * sun, yy)], pal[3], 0, lit)


def crystal(p, x, y, lean, ln, w, cols, em=.45, lit=1.0):
    """A six-sided crystal growing from (x, y): three faces up its length and a cut point."""
    q = ramp(cols)
    n = math.sqrt(1 + lean * lean)
    ux, uy = lean / n, -1 / n                                       # along it
    vx, vy = -uy, ux                                                # across it
    at = lambda a, b: (x + ux * ln * a + vx * w * b, y + uy * ln * a + vy * w * b)
    cap = 1 - .75 * w / ln
    p.poly([at(-.05, -.62), at(cap, -.62), at(1.03, .04), at(cap, .62), at(-.05, .62)], q[0], em * .4, lit)
    p.poly([at(0, -.5), at(cap - .02, -.5), at(cap - .05, -.18), at(0, -.18)], q[2], em, lit)
    p.poly([at(0, -.18), at(cap - .05, -.18), at(cap - .05, .24), at(0, .24)], q[1], em, lit)
    p.poly([at(0, .24), at(cap - .05, .24), at(cap - .02, .5), at(0, .5)], q[0], em, lit)
    p.poly([at(cap - .02, -.5), at(1, 0), at(cap - .05, -.18)], q[4], em, lit)
    p.poly([at(cap - .05, -.18), at(1, 0), at(cap - .05, .24)], q[3], em, lit)
    p.poly([at(cap - .05, .24), at(1, 0), at(cap - .02, .5)], q[2], em, lit)
    p.line([at(.04, -.18), at(cap - .05, -.18)], q[3], em, lit)
    p.line([at(.18, .04), at(.42, .10)], q[2], em, lit)             # a flaw inside
    p.line([at(.52, -.36), at(.70, -.36)], q[4], em, lit)


def timber(p, x0, y0, x1, y1, seed=1, lit=1.0):
    """A squared beam, standing or lying, grained."""
    q, r = ramp(WOOD), random.Random(seed)
    up = y1 - y0 > x1 - x0
    m = int((x1 - x0) if up else (y1 - y0))
    for i in range(m + 1):
        v = 3 if i == 0 else 0 if i == m else 2 if i < m * .5 else 1
        p.line([(x0 + i, y0), (x0 + i, y1)] if up else [(x0, y0 + i), (x1, y0 + i)], q[v], 0, lit)
    for _ in range(int(max(x1 - x0, y1 - y0) / 7)):                 # grain
        a, b, n = r.uniform(.05, .8), r.randint(1, max(1, m - 1)), r.randint(3, 7)
        if up:
            y = y0 + (y1 - y0) * a
            p.line([(x0 + b, y), (x0 + b, min(y1, y + n))], q[1], 0, lit)
        else:
            x = x0 + (x1 - x0) * a
            p.line([(x, y0 + b), (min(x1, x + n), y0 + b)], q[1], 0, lit)


def strut(p, a, b, w=2, lit=1.0, cols=("#2a1810", "#6a4222", "#a87038")):
    p.line([(a[0] + 1, a[1] + 1), (b[0] + 1, b[1] + 1)], cols[0], 0, lit, w)
    p.line([a, b], cols[1], 0, lit, w)
    p.line([a, b], cols[2], 0, lit)


def vein(p, x, y, dx, dy, ore, r, sparks):
    """Ore in the rock: a crooked seam that swells and pinches, with spurs, a dark bed and bright broken faces."""
    dk, md, hi, stain = ORES[ore]
    n = int(max(abs(dx), abs(dy)))
    ph = r.random() * 9

    def seam(x, y, dx, dy, n, w):
        for i in range(n + 1):
            k = i / n
            a = x + dx * k + 1.6 * math.sin(i * .33 + ph)
            b = y + dy * k + 2.2 * math.sin(i * .21 + ph * 2) + 1.2 * math.sin(i * .71)
            hw = w * (.45 + .55 * abs(math.sin(i * .27 + ph))) * (1 - k * .5)
            p.line([(a, b - hw - 1), (a + 1, b + hw + 1)], dk)
            p.line([(a, b - hw), (a, b + hw)], stain if math.sin(i * .45 + ph) > .55 else md, .08)
            if i % 3 != 2:
                p.dot(a, b - hw, hi, .18)
            if i % 5 == 1:
                sparks.append((int(a), int(b - hw), hi, r.random()))

    seam(x, y, dx, dy, n, 2.6)
    m = 9 if n > 28 else 4
    for q, s in ((.25, 1), (.5, -1), (.72, 1)):                     # spurs
        seam(x + dx * q, y + dy * q, m, m * s, m, 1.3)


class Cavern(Scene):
    amb = (.40, .37, .54)
    bloom = 1.0
    water = ("#14506e", .20)

    def __init__(self, at):
        self.at, self.shore, self.sparks = at, at.shore, []
        Scene.__init__(self, "cavern-" + at.__name__)

    # ---------------------------------------------------------------- the near rock's outline
    def roof(self, x):
        A = self.at
        k = abs(x - A.c0) / (A.size[0] / 2)
        return A.roof[0] + (A.roof[1] - A.roof[0]) * k * k + 2.5 * math.sin(x * .11) + 1.5 * math.sin(x * .27 + 1)

    def side(self, y, s):
        """The near wall's edge at height y; s: 0 the left one, 1 the right."""
        A = self.at
        a, b = (A.left, A.right)[s]
        k = min(1.0, y / A.front[0])
        belly = 9 * math.sin(k * 4.4 + s) * (1 if A is Wide else .35)
        return a + (b - a) * k + belly * (1 if s else -1) + 2 * math.sin(y * .31 + s * 2)

    def solid(self, x, y):
        return y < self.roof(x) or x < self.side(y, 0) or x > self.side(y, 1)

    # ---------------------------------------------------------------- what stands still
    def build(self, p):
        A, r = self.at, self.rng
        self.distance(p)
        self.trestle(p)
        self.near_rock(p)
        self.lake(p)
        self.floor(p)
        for v in A.veins:
            vein(p, *v, r, self.sparks)
        for x, y, k in A.rubies:                                    # rubies grown in a pocket of the rock
            p.ell(x - 15 * k, y - 10 * k, x + 15 * k, y + 9 * k, NEAR[0]); p.ell(x - 13 * k, y - 8 * k, x + 13 * k, y + 8 * k, "#2c1020")
            for dx, dy, lean, ln, w in ((-7, 6, -.7, 13, 5), (8, 6, .75, 13, 5), (-3, 7, -.22, 18, 6), (4, 7, .28, 16, 6), (0, 8, .02, 10, 5)):
                crystal(p, x + dx * k, y + dy * k, lean, ln * k, w * k, "4c0c24 901c3c d83c58 ff8c98 ffe4e0", .22)
            self.sparks += [(int(x + dx * k), int(y + dy * k), "#ff8c98", r.random()) for dx, dy in ((-7, -10), (0, -11), (10, -6))]
        self.tunnel(p, *A.tunnel)
        self.headframe(p, *A.head)
        self.furnish(p)

    def distance(self, p):
        """The far side of the cavern, three walls deep, each less sunk in the haze: columns, hanging rock, galleries."""
        A, r = self.at, random.Random(31)
        w, h = A.size
        x = np.arange(lc.W)
        d = np.abs(x - A.c0) / (w / 2)
        for i, (lo, hi, k, lit) in enumerate(((.52, .42, .78, .10), (.76, .74, .56, .2), (.95, 1.05, .34, .35))):
            foot, haze = A.shore + 2, FAR
            top = foot - (foot * (1 - lo) * .8 + foot * hi * bend(np.clip(d * (1.5 - .15 * i), 0, 1)))
            top = top + (noise(61 + i, x, 0, 26, 1) - .5) * 13 + (noise(71 + i, x, 0, 80, 1) - .5) * 5
            ground(p, top, mixc("#241c34", haze, k), mixc("#7a6a74", haze, k), 61 + i, mixc("#b8a8a0", haze, k * .8), lit, (70, 9), (haze, .25))
            for _ in range((9, 8, 6)[i] * w // 432 + 2):            # rock standing on it
                sx = r.uniform(0, w)
                pal = [mixc(q, haze, k) for q in NEAR]
                fang(p, sx, top[int(sx)] + 4, r.uniform(10, 24), r.uniform(5, 10), pal, 1 if sx < A.hole else -1, lit, True)
            for _ in range((12, 9, 7)[i] * w // 432 + 2):           # and hanging from the roof
                sx = r.uniform(0, w)
                pal = [mixc(q, haze, k) for q in NEAR]
                if abs(sx - A.hole) > 26:
                    fang(p, sx, self.roof(sx) - 6, r.uniform(18, 42) - 5 * i, r.uniform(6, 13), pal, 1 if sx < A.hole else -1, lit)
            for cx, cw, ck in A.columns:                            # columns, floor to roof
                if (ck > .7) == (i == 0) and i < 2:
                    pal = [mixc(q, haze, ck) for q in NEAR]
                    y0, y1 = self.roof(cx) - 4, foot
                    for y in range(int(y0), int(y1) + 1):
                        q = (y - y0) / (y1 - y0)
                        hw = cw * (.55 + 2.7 * (q - .5) * (q - .5)) + .6 * math.sin(y * .7 + cx)
                        for j in range(int(-hw), int(hw) + 1):
                            u = j / hw * (1 if cx < A.hole else -1)
                            v = 1.6 + 1.5 * u + .8 * math.sin(j * 1.7 + .6 * math.sin(y * .12 + cx))
                            p.dot(cx + j, y, pal[max(0, min(4, int(v + .5)))], 0, .25)
        self.far_lamps = []
        for i, (x0, x1, y) in enumerate(A.galleries):               # the old workings: ledges, ladders, lamps
            wood = [mixc(q, FAR, .30) for q in ("#2a1810", "#6a4222", "#b07a40")]
            p.rect(x0, y - 11, x1, y, mixc("#120e1c", FAR, .24), 0, .3)
            for gx in range(x0 + 2, x1, 11):                        # openings cut in the wall
                p.rect(gx, y - 9, gx + 5, y - 1, mixc("#0a0810", FAR, .14), 0, .3)
                p.line([(gx, y - 10), (gx + 5, y - 10)], wood[1], 0, .5)
            p.rect(x0 - 2, y, x1 + 2, y + 1, wood[2], 0, .7); p.line([(x0 - 2, y + 2), (x1 + 2, y + 2)], wood[0], 0, .5)
            for gx in range(x0, x1 + 1, 10):
                p.line([(gx, y + 2), (gx, y + 8)], wood[1], 0, .5)
                p.line([(gx, y - 5), (gx, y)], wood[1], 0, .5)
            p.line([(x0, y - 5), (x1, y - 5)], wood[1], 0, .5)
            self.far_lamps.append((x0 + (x1 - x0) * (.3 if i % 2 else .7), y - 9, i * .23))
            lx = x1 - 5 if i % 2 else x0 + 4
            for q in range(0, 15):                                  # a ladder down
                p.dot(lx, y + 3 + q, wood[1], 0, .5); p.dot(lx + 3, y + 3 + q, wood[1], 0, .5)
                if q % 3 == 0:
                    p.line([(lx, y + 3 + q), (lx + 3, y + 3 + q)], wood[2], 0, .5)

    def trestle(self, p):
        """The track across the lake, on crossed timbers."""
        A = self.at
        y, (x0, x1) = A.deck, A.deck_x
        k = lambda q: mixc(q, FAR, .16)
        cols = (k("#1c1014"), k("#5c3a22"), k("#94643a"))
        foot = A.shore + 1
        for x in range(x0, x1 + 1, 21):
            strut(p, (x - 3, y + 2), (x - 5, foot), 2, .6, cols); strut(p, (x + 3, y + 2), (x + 5, foot), 2, .6, cols)
            m = y + (foot - y) * .55
            p.line([(x - 5, m), (x + 5, m)], cols[2], 0, .6)
            p.line([(x - 4, y + 4), (x + 4, m)], cols[1], 0, .6); p.line([(x + 4, y + 4), (x - 4, m)], cols[1], 0, .6)
            p.line([(x - 4, m), (x + 5, foot)], cols[1], 0, .6); p.line([(x + 4, m), (x - 5, foot)], cols[1], 0, .6)
            p.line([(x + 5, m), (x + 16, y + 4)], cols[1], 0, .6); p.line([(x - 5, m), (x - 16, y + 4)], cols[1], 0, .6)
        p.rect(x0 - 4, y, x1 + 4, y + 2, cols[1], 0, .7); p.line([(x0 - 4, y + 3), (x1 + 4, y + 3)], cols[0], 0, .6)
        for x in range(x0 - 4, x1 + 4, 4):
            p.rect(x, y, x + 1, y + 1, cols[2], 0, .7)
        p.line([(x0 - 4, y - 1), (x1 + 4, y - 1)], k("#a8a0a4"), 0, .8)

    def near_rock(self, p):
        """The rock you look out from: block on block down both sides and over the roof."""
        A, r = self.at, random.Random(12)
        w, h = A.size
        for y in range(0, A.front[0] + 6):
            a, b = self.side(y, 0), self.side(y, 1)
            p.line([(0, y), (a, y)], NEAR[0], 0, .8); p.line([(b, y), (w, y)], NEAR[0], 0, .8)
        for x in range(w):
            p.line([(x, 0), (x, self.roof(x))], NEAR[0], 0, .5)
        y = 6
        while y < A.front[0] + 8:
            x = -8 + r.randint(0, 10)
            while x < w + 8:
                bw = r.randint(13, 25)
                bh = bw * r.uniform(.52, .74)
                m = x + bw / 2
                hole = abs(m - A.hole) < 15 and y < 24
                if self.solid(m, y - bh * .4) and not hole:
                    roofed = y < self.roof(m) + 3 and self.side(y, 0) < m < self.side(y, 1)
                    rock(p, m, y, bw * 1.08, bh, r, NEAR, 1 if m < A.c0 else -1, .45 if roofed else 1.0)
                x += bw * .9
            y += 8
        r = random.Random(5)
        for i in range(15 * w // 432 + 3):                          # hanging rock along the roof's edge
            x = w * ((i * .618 + .1) % 1)
            if abs(x - A.hole) > 24 and self.side(self.roof(x) + 6, 0) < x < self.side(self.roof(x) + 6, 1):
                fang(p, x, self.roof(x) - 5, r.uniform(10, 27), r.uniform(6, 12), NEAR, 1 if x < A.hole else -1, .55)
        x = A.hole                                                  # the hole: a ragged bright rim, roots and grass over it
        for i in range(-19, 20):
            y = self.roof(x + i) * max(0, 1 - (abs(i) / 19) ** 4)
            p.line([(x + i, 0), (x + i, y + 2)], "#4c7c94" if abs(i) > 15 else "#6cb4d0", .8)
            p.line([(x + i, 0), (x + i, y - 4 + 2 * math.sin(i * .9))], "#4c7c94" if abs(i) > 15 else "#9cd8e8", .8)
            p.line([(x + i, y + 2), (x + i, y + 4)], "#8ca0a8" if i % 5 else "#c4d8dc", .1)
        for i in (-17, -14, 13, 16, 18, -20):
            p.line([(x + i, 0), (x + i + 1, 6 + (i * 5) % 7), (x + i - 1, 14 + (i * 7) % 9)], "#4c6c3c", 0, .9)
            p.dot(x + i - 1, 14 + (i * 7) % 9, "#88b050", 0, .9)

    def lake(self, p):
        A = self.at
        for y in range(A.shore, A.front[1] + 4):
            p.line([(self.side(y, 0) - 4, y), (self.side(y, 1) + 4, y)], WATER)
        r = random.Random(8)
        for i in range(11 * A.size[0] // 432 + 4):                  # stones at the water's edge
            s = i % 2
            y = A.shore + 1 + (i * 5) % 9
            rock(p, self.side(y, s) + (1 if s == 0 else -1) * r.uniform(-4, 9), y + 2, r.uniform(8, 15), r.uniform(4, 8), r, NEAR, 1 if s == 0 else -1)

    def floor(self, p):
        A, r = self.at, random.Random(21)
        w, h = A.size
        x = np.arange(lc.W)
        d = np.clip(np.abs(x - A.c0) / (w * .32), 0, 1) ** 2
        top = A.front[1] - (A.front[1] - A.front[0]) * d + (noise(91, x, 0, 60, 1) - .5) * 3.5
        self.ftop = top
        ground(p, top, "#2c2230", "#8c7060", 91, "#c4a484", 1.0, (110, 4), None, 1.0)
        for _ in range(w * h // 260):                               # gravel, a chip of ore here and there
            gx, gy = r.randint(0, w - 1), r.randint(A.front[0] + 3, h - 1)
            if gy > top[gx] + 1:
                p.line([(gx, gy), (gx + r.randint(1, 2), gy)], r.choice(("#b8987c", "#6c5650", "#d0b090", "#4a3a40", "#c8682c")))
                p.line([(gx, gy + 1), (gx + 2, gy + 1)], "#241a26")
        y = A.rail                                                  # the track
        for sx in range(-4, w + 6, 9):
            p.poly([(sx + 1, y - 2), (sx + 5, y - 2), (sx + 4, y + 7), (sx - 1, y + 7)], "#7a4c26")
            p.line([(sx + 1, y - 2), (sx + 5, y - 2)], "#b88448"); p.line([(sx - 1, y + 8), (sx + 4, y + 8)], "#1e1218")
        for ry in (y, y + 5):
            p.line([(0, ry), (w, ry)], "#e0d4c8"); p.line([(0, ry + 1), (w, ry + 1)], "#7c7078"); p.line([(0, ry + 2), (w, ry + 2)], "#2a2028")

    def tunnel(self, p, x, y, w, h):
        """A timbered way into the rock, lamplit, set within set of props going back."""
        vx, vy = x + w * .05, y - h * .42                           # where it runs to
        sets = 5
        fill = ("#1a1018", "#2c1a1c", "#50291c", "#8c4c24", "#e09444")
        for i in range(sets):
            k = 1 - i * .19
            x0, x1 = vx + (x - w / 2 - vx) * k, vx + (x + w / 2 - vx) * k
            y0, y1 = vy + (y - h - vy) * k, vy + (y - vy) * k
            em = (.05, .12, .28, .5, .85)[i]
            p.poly([(x0, y1), (x0, y0 + 3), (x0 + 3 * k, y0), (x1 - 3 * k, y0), (x1, y0 + 3), (x1, y1)], fill[i], em)
            if i:
                q = ramp(WOOD)
                m = min(3, 1 + i)
                pw = max(1, int(4 * k))
                p.rect(x0, y0 + 1, x0 + pw - 1, y1, q[m], em * .6); p.rect(x1 - pw + 1, y0 + 1, x1, y1, q[m - 1], em * .6)
                p.rect(x0 - 1, y0, x1 + 1, y0 + pw - 1, q[m], em * .6)
        y0, y1 = vy + (y - vy) * .28, self.at.rail - 1              # its track, coming out to join the other
        at = lambda k, s: (vx + (x - 1 - vx) * k + s * (1.6 + 10.5 * k), y0 + (y1 - y0) * k)
        for k in (.10, .20, .33, .50, .72, .96):
            (a, b), (e, _) = at(k, -1), at(k, 1)
            p.line([(a - 3 * k, b), (e + 3 * k, b)], "#6e4526", .05, 1, 1 if k < .4 else 2)
        for s in (-1, 1):
            p.line([at(0, s), at(1, s)], "#a89078", .05); p.line([(at(0, s)[0] + 1, y0 + 2), (at(1, s)[0] + 1, y1)], "#3a2a2c")
        for s in (-1, 1):                                           # the front set
            px = x + s * (w / 2 + 2)
            timber(p, px - 3, y - h, px + 3, y + 1, 3 + s)
            p.rect(px - 4, y - 6, px + 4, y - 4, "#4a4650"); p.line([(px - 4, y - 6), (px + 4, y - 6)], "#a8a0a8")
            rock(p, px + s * 4, y + 3, 13, 8, random.Random(7 + s), NEAR, 1)
            strut(p, (px - s * 3, y - h + 13), (px - s * 13, y - h + 3), 3)
        timber(p, x - w / 2 - 9, y - h - 7, x + w / 2 + 9, y - h, 9)
        for s in (-1, 1):
            p.dot(x + s * (w / 2 + 2), y - h - 4, "#d8d0c8"); p.dot(x + s * (w / 2 + 2), y - h - 2, "#3a3238")
        p.rect(x - 8, y - h - 9, x + 8, y - h + 2, "#3a2414"); p.rect(x - 7, y - h - 8, x + 7, y - h + 1, "#c08c4c")  # its sign: crossed picks
        for s in (-1, 1):
            p.line([(x - s * 4, y - h - 1), (x + s * 3, y - h - 6)], "#4a2c18"); p.line([(x + s * 1, y - h - 7), (x + s * 5, y - h - 4)], "#3c3a48")

    def headframe(self, p, x, y, top):
        """The hoist over the shaft: raked legs, cross braces, the wheel's axle; the wheel, rope and bucket move."""
        half, h = 21 if self.at is Wide else 16, y - top
        leg = lambda s, k: x + s * (6 + (half - 6) * k)
        for s in (-1, 1):
            strut(p, (leg(s, 0) - 3 * s, top + 6), (leg(s, 1) - 5 * s, y - 3), 2, .7, ("#1c1014", "#4a2e1a", "#74492a"))
        for k0, k1 in ((.18, .50), (.50, .86)):
            a, b = top + h * k0, top + h * k1
            strut(p, (leg(-1, k0), a), (leg(1, k1), b), 2); strut(p, (leg(1, k0), a), (leg(-1, k1), b), 2)
            timber(p, leg(-1, k1) - 2, b - 1, leg(1, k1) + 2, b + 2, int(k1 * 10))
        q = ramp(WOOD)
        for s in (-1, 1):
            for i in range(int(h) + 1):
                lx = leg(s, i / h)
                for j in range(5):
                    p.dot(lx - 2 + j, top + i, q[(3, 2, 2, 1, 0)[j if s > 0 else (1, 0, 1, 3, 4)[j]]])
            p.rect(leg(s, 1) - 6, y - 2, leg(s, 1) + 6, y + 2, "#5c5058"); p.line([(leg(s, 1) - 6, y - 2), (leg(s, 1) + 6, y - 2)], "#b0a098")
        timber(p, x - 14, top - 2, x + 14, top + 2, 5)
        p.ell(x - 12, y - 4, x + 12, y + 4, "#5c5058"); p.ell(x - 12, y - 5, x + 12, y + 2, "#a09088"); p.ell(x - 9, y - 4, x + 9, y + 1, "#0c0810")
        self.wheel = x, top + 1

    def furnish(self, p):
        A, r = self.at, random.Random(41)
        for x, y, w, h, ore in A.heaps:                             # heaps of ore
            dk, md, hi, st = ORES[ore]
            p.ell(x - w * .6, y - 2, x + w * .6, y + 3, "#1a121c")
            for row in range(3):
                n = 5 - row * 2 + (w > 26)
                for i in range(n):
                    cx = x + (i - (n - 1) / 2) * w / 6.4 + r.uniform(-1.8, 1.8)
                    cy, s = y - row * h * .36 + r.uniform(-1.4, 1.4), r.uniform(3.2, 6.0)
                    p.poly([(cx - s, cy + 1), (cx - s * .8, cy - s * .8), (cx, cy - s * 1.25), (cx + s * .9, cy - s * .6), (cx + s, cy + 1)], "#231a26")
                    p.poly([(cx - s + 1, cy), (cx - s * .6, cy - s * .7), (cx, cy - s), (cx + s * .7, cy - s * .5), (cx + s - 1, cy)], "#6c5a5c")
                    p.poly([(cx - s * .4, cy - 1), (cx - s * .3, cy - s * .7), (cx + s * .4, cy - s * .6), (cx + s * .3, cy - 1)], st if (i + row) % 3 == 1 else md, .08)
                    p.line([(cx - s * .3, cy - s * .7), (cx + s * .3, cy - s * .7)], hi, .15)
                    self.sparks.append((int(cx), int(cy - s * .7), hi, r.random()))
        x, y = A.barrel
        for i in range(-6, 7):                                      # a barrel
            b = 1.5 * (1 - (i / 6) ** 2)
            p.line([(x + i, y - 16 - b), (x + i, y + b)], ("#4e3018", "#7a4c26", "#a87038", "#8a5a2e", "#5e3a1c")[min(4, int((6 - i) / 2.7))])
        for q in (-13, -4):
            p.line([(x - 6, y + q), (x, y + q + 1), (x + 6, y + q)], "#8c8890", 0, 1, 2)
        p.ell(x - 6, y - 18, x + 6, y - 14, "#2a1810"); p.ell(x - 5, y - 17, x + 5, y - 15, "#b88448")
        x, y = A.crate                                              # a crate for a table, a pick against it
        p.rect(x - 9, y - 12, x + 9, y, "#3a2414"); p.rect(x - 8, y - 11, x + 8, y - 1, "#96622f")
        for q in (-8, -5):
            p.line([(x - 8, y + q), (x + 8, y + q)], "#5e3a1c")
        p.line([(x - 8, y - 1), (x + 8, y - 11)], "#c89458", 0, 1, 2); p.line([(x - 9, y - 12), (x + 9, y - 12)], "#d8a868")
        strut(p, (x - 19, y + 1), (x - 11, y - 18), 2, 1, ("#2a1810", "#8a5a2e", "#c89458"))
        p.line([(x - 19, y - 14), (x - 15, y - 19), (x - 10, y - 20), (x - 4, y - 17)], "#4c4a58", 0, 1, 3)
        p.line([(x - 19, y - 15), (x - 15, y - 20), (x - 10, y - 21), (x - 4, y - 18)], "#c8ccd8")

    # ---------------------------------------------------------------- what moves
    def sky(self, t):
        A = self.at
        return self.grad("#141a34", "#1e3854", "#3a7490", "#6cb4c4", bottom=A.sky)

    def flick(self, t, ph):
        return 1 + .06 * sin(t * 3 + ph) + .04 * sin(t * 7 + ph * 3)

    def lantern(self, p, x, y, t, ph, swing=True):
        s = 1.3 * sin(t + ph) if swing else 0
        if swing:
            p.line([(x, y - 9), (x + s, y - 5)], "#8c8088")
            p.line([(x - 3, y - 9), (x + 3, y - 9)], "#4a4048")
        x += s
        p.poly([(x - 4, y - 3), (x, y - 6), (x + 4, y - 3)], "#4a3c38"); p.line([(x - 2, y - 5), (x + 2, y - 5)], "#a08c74")
        p.rect(x - 3, y - 2, x + 3, y + 5, "#f0983c", .95); p.rect(x - 2, y - 1, x + 2, y + 4, "#ffd070", 1); p.rect(x - 1, y + 1, x, y + 4, "#fffbe0", 1)
        for q in (-3, 3):
            p.line([(x + q, y - 2), (x + q, y + 5)], "#4a3028")
        p.rect(x - 4, y + 6, x + 4, y + 7, "#5c4a40")
        return x, y + 2

    def dyn(self, p, t):
        A = self.at
        for x, y, ph in self.far_lamps:                             # far off, a lamp and someone at work beside it
            p.rect(x, y, x + 1, y + 2, "#ffd080", 1); p.dot(x, y + 1, "#fffbe0", 1)
            self.miner(p, x + (9 if ph % .46 else -9), y + 9, t, ph, 1 if ph % .46 else -1)
        gap = 60                                                    # the ore train: it moves on one cart's place a loop
        x0, x1 = A.deck_x
        n = int((x1 - x0) / gap) + 2
        for i in range(-1, n):
            self.cart(p, x0 - 4 + (i + t) * gap, A.deck - 2, t, i)
        r = random.Random(2)                                        # it runs into the near rock at both ends
        for s in (0, 1):
            for q in (2, 1, 0):
                y = A.deck + 9 - q * 9
                e = self.side(y, s)
                for o in (21, 8):
                    rock(p, e + (-o if s == 0 else o), y, 21, 14, r, NEAR, 1 if s == 0 else -1)
        self.crystals(p, t)
        self.hoist(p, t)
        self.lit = [self.lantern(p, x, y, t, i * .31, i < len(A.lamps) - 1) for i, (x, y) in enumerate(A.lamps)]
        self.canary(p, *A.cage, t)
        self.moley(p, *A.mole, t)

    def miner(self, p, x, y, t, ph, s):
        """Eight pixels of miner, swinging a pick at the rock."""
        u = (t * 2 + ph) % 1
        k = mixc("#3a2c34", FAR, .15)
        p.rect(x - 1, y - 5, x + 1, y - 2, mixc(("#a84838", "#4c7ca8", "#5c8c48")[int(ph * 10) % 3], FAR, .15), .1, .8)
        p.line([(x - 1, y - 1), (x - 1, y)], k); p.line([(x + 1, y - 1), (x + 1, y)], k)
        p.rect(x - 1, y - 7, x + 1, y - 6, "#dca880", .1, .8); p.line([(x - 1, y - 8), (x + 1, y - 8)], "#c8a040"); p.dot(x + s, y - 8, "#fffbe0", 1)
        a, b = ((-3, -9), (-1, -11), (3, -8), (5, -4))[min(3, int(u * 4))]
        p.line([(x, y - 4), (x + s * a, y + b)], "#a87038"); p.line([(x + s * a - 1, y + b - 1), (x + s * a + 1, y + b)], "#d8dce4")
        if .75 < u < .9:
            p.dot(x + s * 7, y - 6, "#fff0a0", 1); p.dot(x + s * 6, y - 3, "#ffc060", 1)

    def cart(self, p, x, y, t, i):
        if not (self.side(y, 0) - 10 < x < self.side(y, 1) + 10):
            return
        dk, md, hi, _ = ORES["gold"]
        p.poly([(x - 8, y - 9), (x + 8, y - 9), (x + 6, y - 2), (x - 6, y - 2)], "#2a2a38", 0, .9)
        p.poly([(x - 7, y - 8), (x + 7, y - 8), (x + 5, y - 3), (x - 5, y - 3)], "#66687c", 0, .9)
        p.line([(x - 8, y - 9), (x + 8, y - 9)], "#b4b8c8", 0, .9); p.line([(x - 2, y - 8), (x - 2, y - 3)], "#3c3c4c", 0, .9)
        for q, z in ((-5, 1), (-2, 3), (1, 2), (4, 1)):
            p.rect(x + q - 1, y - 9 - z, x + q + 1, y - 10, md, .1); p.dot(x + q, y - 10 - z, hi, .2)
        for q in (-4, 4):
            p.ell(x + q - 2, y - 3, x + q + 2, y + 1, "#1a1820"); p.dot(x + q + (1 if (t * 6) % 1 < .5 else 0), y - 1, "#a8a8b8")

    def crystals(self, p, t):
        A = self.at
        x, y = A.crystal
        k = A.scale
        em = .50 + .09 * sin(t)
        r = random.Random(3)
        for dx, dy, w, h in ((-34, 1, 20, 9), (33, 1, 22, 9), (-18, 0, 22, 12), (18, 0, 24, 12), (0, -1, 26, 13)):  # the islet
            rock(p, x + dx * k, y + dy, w * k, h, r, ("#141830", "#28385a", "#40607c", "#74a4b0", "#c0ecec"), 1 if dx < 4 else -1)
        for dx, dy, lean, ln, w, col in ((-22, -5, -.62, 30, 8, CYAN), (24, -5, .66, 32, 8, CYAN), (-12, -7, -.30, 47, 11, CYAN), (15, -7, .34, 44, 10, VIOLET),
                                         (2, -7, .03, 64, 14, CYAN), (-30, -2, -.95, 17, 6, VIOLET), (33, -2, 1.0, 17, 6, CYAN), (-6, -3, -.18, 24, 8, VIOLET), (9, -3, .20, 21, 7, CYAN)):
            crystal(p, x + dx * k, y + dy, lean, ln * k, w * k, col, em, .30)
        for dx, w, h in ((-25, 15, 7), (-8, 16, 7), (11, 16, 7), (27, 14, 7)):
            rock(p, x + dx * k, y + 2, w * k, h, r, ("#141830", "#28385a", "#40607c", "#74a4b0", "#c0ecec"), 1 if dx < 4 else -1)

    def hoist(self, p, t):
        """The wheel turns, the rope runs over it, the bucket of ore goes up and comes down."""
        x, y = self.wheel
        A, foot = self.at, self.at.head[1]
        R = 12 if A is Wide else 10
        lo, hi = foot - 16, y + 34
        up = .5 - .5 * math.cos(TAU * t)
        by = lo + (hi - lo) * up
        a = (lo - by) / R
        wx = x + (30 if A is Wide else 19)                          # to the winch
        p.line([(x + R - 1, y), (wx - 3, foot - 6)], "#7c6448")
        p.poly([(wx - 7, foot + 2), (wx - 3, foot - 8), (wx + 3, foot - 8), (wx + 7, foot + 2)], "#4e3018"); p.line([(wx - 3, foot - 8), (wx - 7, foot + 2)], "#a87038")
        p.ell(wx - 5, foot - 10, wx + 5, foot, "#1c1820"); p.ell(wx - 4, foot - 9, wx + 4, foot - 1, "#a08458"); p.ell(wx - 2, foot - 7, wx + 2, foot - 3, "#6a5238")
        b = -(foot - 16 - (foot - 16 + (y + 34 - foot + 16) * (.5 - .5 * math.cos(TAU * t)))) / 5
        p.line([(wx, foot - 5), (wx + 7 * math.cos(b), foot - 5 + 7 * math.sin(b))], "#d0d4e0")
        p.line([(x - R + 1, y), (x - R + 1, y + 2)], "#c0a47c"); p.line([(x, y + R), (x, by)], "#d8bc90")
        for q, col in ((R + 1, "#1c1820"), (R, "#8c8c9c"), (R - 2, "#3a3844")):
            p.ell(x - q, y - q, x + q, y + q, col)
        p.ell(x - R + 3, y - R + 3, x + R - 3, y + R - 3, "#17111c")
        p.poly([(x - R + 1, y - 4), (x - 5, y - R + 1), (x - 2, y - R)], "#d0d4e0")
        for i in range(6):
            b = a + TAU * i / 6
            p.line([(x, y), (x + (R - 2) * math.cos(b), y + (R - 2) * math.sin(b))], "#a87038" if i % 3 else "#d49c58")
        p.ell(x - 2, y - 2, x + 2, y + 2, "#d0d4e0"); p.dot(x, y, "#3a3844")
        p.line([(x - 5, by + 4), (x, by), (x + 5, by + 4)], "#a8a0a8")
        for q, z in ((-4, 2), (-1, 4), (2, 3), (4, 2)):
            p.rect(x + q - 1, by + 5 - z, x + q + 1, by + 5, "#c02848" if q % 2 else "#d8a028", .15); p.dot(x + q, by + 5 - z, "#fff0c0", .3)
        p.poly([(x - 6, by + 5), (x + 6, by + 5), (x + 5, by + 14), (x - 5, by + 14)], "#4e3018")
        p.poly([(x - 5, by + 6), (x + 2, by + 6), (x + 1, by + 13), (x - 4, by + 13)], "#a87038")
        p.line([(x - 6, by + 5), (x + 6, by + 5)], "#d8dce4"); p.line([(x - 5, by + 11), (x + 5, by + 11)], "#8c8c9c")

    def canary(self, p, x, y, t):
        """The miners' canary, hopping on its perch."""
        s = .8 * sin(t + .4)
        p.line([(x - 9, y - 10), (x + 3, y - 10)], "#7a4c26", 0, 1, 2)
        p.line([(x, y - 9), (x + s, y - 5)], "#a09080")
        x += round(s)
        p.ell(x - 7, y - 7, x + 7, y + 7, "#1c1420", 0, .25); p.rect(x - 7, y, x + 7, y + 11, "#1c1420", 0, .25)
        for q in (-7, 7):
            p.line([(x + q, y), (x + q, y + 11)], "#a8843c", 0, .7)
        for i in range(-7, 8):
            p.dot(x + i, y - math.sqrt(49 - i * i), "#c89c48", 0, .7)
        for q in (-3, 3):
            p.line([(x + q, y - 6), (x + q, y + 11)], "#5c4830", 0, .6)
        hop = 1 if (t * 4) % 1 < .2 else 0
        f = 1 if t < .5 else -1
        bx, by = x + f, y + 5 - hop
        p.line([(x - 6, y + 8), (x + 6, y + 8)], "#8a5a2e", 0, .6)
        p.line([(bx - f * 2, by + 1), (bx - f * 5, by + 3)], "#c88818", .5, .5)
        p.ell(bx - 3, by - 2, bx + 3, by + 2, "#ffcc30", .6, .5); p.ell(bx + f * 2 - 2, by - 5, bx + f * 2 + 1, by - 2, "#ffe060", .7, .5)
        p.line([(bx - f * 2, by), (bx, by + 1)], "#d89820", .5, .5)
        p.dot(bx + f * 2, by - 4, "#180c0c"); p.dot(bx + f * 4, by - 3, "#ff7c20", .7, .5)
        p.rect(x - 8, y + 11, x + 8, y + 12, "#c89c48", 0, .7); p.rect(x - 1, y - 9, x + 1, y - 8, "#e8c478", 0, .7)

    def moley(self, p, x, y, t):
        """A mole comes up by the track, looks about and goes down again."""
        k = min(1, max(0, (t - .10) * 8)) * min(1, max(0, (.86 - t) * 8))
        up = int(k * 13 + .5)
        p.ell(x - 13, y - 3, x + 13, y + 3, "#1e151e")
        under = [(im, im.crop((0, y, im.width, im.height))) for im in (p.img, p.em, p.ca)]
        if up > 1:
            s = -1 if .32 < t < .56 else 1
            o = y - up
            p.ell(x - 7, o - 1, x + 7, o + 18, "#1e1828"); p.ell(x - 6, o, x + 6, o + 17, "#5c4c74"); p.ell(x - 5, o, x + 3, o + 7, "#8874a8"); p.line([(x - 2, o), (x + 2, o)], "#b4a0d0")
            p.poly([(x + s, o + 2), (x + s * 6, o + 3), (x + s * 10, o + 6), (x + s * 6, o + 9), (x + s, o + 9)], "#1e1828")  # its snout
            p.poly([(x + s, o + 3), (x + s * 5, o + 4), (x + s * 9, o + 6), (x + s * 5, o + 8), (x + s, o + 8)], "#c0a4c8")
            p.rect(min(x + s * 9, x + s * 11), o + 5, max(x + s * 9, x + s * 11), o + 7, "#ff7088", .5)
            p.rect(x + s * 3 - (s < 0), o + 2, x + s * 3 + (s > 0), o + 3, "#0c0810"); p.dot(x + s * 3, o + 2, "#fff4f8", .5)
            for im, was in under:                                   # what's still underground doesn't show over the track
                im.paste(was, (0, y))
        for q, w, h in ((-9, 10, 5), (9, 10, 5), (-3, 11, 4), (4, 11, 4)):
            p.ell(x + q - w / 2, y - h + 1, x + q + w / 2, y + 2, "#3a2a2c"); p.ell(x + q - w / 2, y - h, x + q + w / 2 - 1, y, "#8c6a58"); p.line([(x + q - 2, y - h), (x + q + 2, y - h)], "#c8a484")
        if up > 9:
            for q in (-7, 5):                                       # its paws on the heap
                p.rect(x + q, y - 6, x + q + 2, y - 4, "#ffa4ac", .3)
                for z in (0, 2):
                    p.dot(x + q + z, y - 3, "#ffe0dc", .3)

    # ---------------------------------------------------------------- light and air
    def lights(self, t):
        A, g = self.at, 1 + .10 * sin(t)
        x, y = A.crystal
        out = [(x, y - 26, A.reach, 74, COLD, .90 * g, .05), (A.hole, 10, 52, 40, COLD, 1.0, .03)]
        for i, (lx, ly) in enumerate(self.lit):
            f = self.flick(t, i * .31)
            out.append((lx, ly, 86, 64, LAMP, 1.45 * f, .08))
            out.append((lx, ly, 26, 22, LAMP, .7 * f, .16))
        tx, ty, tw, th = A.tunnel
        out.append((tx, ty - 6, 52, 40, LAMP, 1.1 * self.flick(t, .5), .06))
        for lx, ly, ph in self.far_lamps:
            out.append((lx, ly, 26, 18, LAMP, 2.0 * self.flick(t, ph), .26))
        return out

    def air(self, rgb, L, t):
        A = self.at
        w, h = A.size
        rgb = mist(rgb, L, t, 231, "#7cc0d0", A.shore - 6, 12, .34, 30)
        b = shafts(np.zeros_like(rgb), "#b0e4f4", .44, t, tuple((x, hw) for x, hw in A.shaft), A.slant, A.shore + 6)
        rgb = rgb + b * smooth(0, 20, V.Y)[..., None]
        return mist(rgb, L, t, 232, "#a08c88", h - 20, 8, .16, 44, 6)

    def post(self, d, t):
        A = self.at
        w, h = A.size
        r = random.Random(17)
        for x0, hw in A.shaft:                                      # dust falling down the light
            for _ in range(int(hw * 1.6)):
                q, dx, sp, ph = r.random(), r.uniform(-hw, hw), r.choice((1, 1, 2)), r.random()
                y = 8 + ((q + t * sp) % 1) * (A.shore - 14)
                if sin(t * 3 + ph) > -.2:
                    d.point((x0 + y * A.slant + dx + 2 * sin(t + ph), y), fill=(236, 255, 255) if sin(t * 3 + ph) > .5 else (150, 206, 220))
        for i, (lx, ly) in enumerate(self.lit):                     # and warm dust round the lamps
            for _ in range(9):
                ph, a, q = r.random(), r.uniform(-30, 30), r.uniform(-22, 26)
                if sin(t * 2 + ph) > .1:
                    d.point((lx + a + 5 * sin(t + ph), ly + q + 3 * sin(t * 2 + ph)), fill=(255, 214, 130) if sin(t * 2 + ph) > .6 else (190, 130, 70))
        for x, y, col, ph in self.sparks:                           # ore catching the light
            k = (t * 2 + ph) % 1
            if k < .14 and 0 <= x < w and 0 <= y < h:
                d.point((x, y), fill=(255, 255, 240))
                if .04 < k < .10:
                    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        d.point((x + a, y + b), fill=c(col))
        cx, cy = A.crystal
        for i, (dx, dy) in enumerate(((3, -69), (-25, -50), (30, -46), (-37, -20), (-4, -40), (12, -30), (45, -30), (2, -52))):  # and the crystals
            k = (t * 2 + i * .377) % 1
            if k < .22:
                s = 2 if .06 < k < .16 else 1
                x, y = cx + dx * A.scale, cy + dy * A.scale
                d.line((x - s, y, x + s, y), fill=(200, 248, 255)); d.line((x, y - s, x, y + s), fill=(200, 248, 255)); d.point((x, y), fill=(255, 255, 255))
        for i in range(12):                                         # motes rising off them
            q = (t + i * .618) % 1
            x, y = cx + ((i * 29) % 84 - 42) * A.scale + 3 * sin(q * 2 + i * .2), cy - 6 - q * 62
            if q < .85:
                d.point((x, y), fill=(196, 250, 255) if q < .5 else (96, 170, 200))
        for x, y, ph in A.drips:                                    # drips into the lake
            q = (t + ph) % 1
            y0 = self.roof(x) + 14
            if q < .35:
                yy = y0 + (y - y0) * (q / .35) ** 2
                d.line((x, yy - 2, x, yy), fill=(208, 244, 252))
            elif q < .75:
                s = (q - .35) / .4
                d.ellipse((x - 3 - 14 * s, y - 1 - 2.5 * s, x + 3 + 14 * s, y + 1 + 2.5 * s), outline=(176, 226, 236) if s < .5 else (92, 150, 170))
        bx, by, rx, ry = A.bats
        for i in range(4):                                          # bats wheeling in the light
            a = TAU * (t + i * .21)
            x, y = bx + rx * math.sin(a), by + ry * math.sin(a * 2 + i) + i * 3
            f = (-2, 0, 2, 0)[int(t * N / 2 + i) % 4]
            col = (22, 20, 40)
            d.line((x - 4, y + f, x - 1, y), fill=col); d.line((x + 1, y, x + 4, y + f), fill=col); d.line((x - 2, y + f / 2 + 1, x + 2, y + f / 2 + 1), fill=col); d.point((x, y - 1), fill=col)


def fx(tall=False):
    """BackdropFx extras: the ore cart on the front track, warmed by the lamps it passes."""
    at = Tall if tall else Wide
    return {"cart_bottom": at.rail + 3, "lamps": sorted([(at.tunnel[0], at.tunnel[1])] + [(x, y) for x, y in at.lamps])}


def frames(tall=False):
    """The loop's N frames, edges feathered."""
    at = Tall if tall else Wide
    V.use(1, at.size[0], at.size[1], 0, 0)
    try:
        s = Cavern(at)
        return [feather(s.frame(i / N)) for i in range(N)]
    finally:
        V.use()

