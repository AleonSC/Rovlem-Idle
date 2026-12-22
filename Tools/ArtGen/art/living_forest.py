"""Woodcutting's own living light backdrop, behind the tree list while you chop nothing: a clearing deep in the pines, as
detailed as each tree's own place (living_trees.py, whose kit it is drawn with). A brook falls over mossy rocks into a
pool, a felled pine lies across the moss with a fox asleep against it, sunbeams slant in through the morning haze.
Pines only, no round trees and no bare trunks in front (the owner's call). It follows the hour's tint (SkillPanel), so it
is drawn by day. Wide (432x150) and upright for phones (144x256), a 4 s loop each; living_backdrops.py hands them on."""

from .living_trees_kit import *  # noqa: F401,F403
from .living_trees import falling, fireflies, birds, woods

BARK, NEEDLES = "2c1c18 4a3022 6e4a30 946844 b88a58", "10281c 1c4030 2c5c38 488040 78a84c b4d468"
SUN = (1.0, .90, .58)


class Wide:
    """Where things stand."""
    size, far, floor, shore, sun = (432, 150), 98, 112, 113, (300, 47)
    # the near pines: x, foot, height, seed, whether its lit side is the right, how far in shade; back to front
    big = ((153, 116, 66, 6, 1, 0), (281, 117, 60, 5, 0, 0), (122, 117, 86, 5, 1, 0), (358, 120, 104, 4, 0, 0), (76, 120, 106, 2, 1, .08), (404, 128, 124, 3, 0, .22), (27, 128, 122, 1, 1, .22))
    rows = ((84, (36, 51), 12, "#cfe4b0", .66), (96, (48, 66), 19, "#94c094", .44), (107, (63, 81), 40, "#4c8468", .20))
    gap = (150, 284)                      # no near pines round the falls
    falls, top, pool, cliff, crown = 218, 66, 44, 68, ((-52, 36), (-34, 45), (31, 42), (50, 33))
    log, fox = (300, 135, 84), (334, 137)
    shafts = ((128, 8), (176, 13), (240, 9), (296, 13), (390, 5))
    slant, sheaves, reach, drift, beam, warm = -.42, 26, 190, 26, .50, .46
    shrooms = ((152, 143, 5), (276, 142, 4), (404, 144, 5), (60, 142, 4))
    ferns = ((14, 147, 15), (112, 147, 13), (138, 128, 8), (300, 149, 11), (420, 148, 15), (274, 126, 7))
    stump = (96, 139)


class Tall:
    size, far, floor, shore, sun = (144, 256), 156, 184, 186, (94, 74)
    big = ((106, 193, 117, 4, 0, 0), (30, 196, 126, 2, 1, .08), (132, 207, 171, 3, 0, .40), (8, 211, 162, 1, 1, .36))
    rows = ((138, (45, 60), 10, "#cfe4b0", .66), (152, (57, 78), 16, "#94c094", .44), (172, (78, 96), 34, "#4c8468", .20))
    gap = (28, 112)
    falls, top, pool, cliff, crown = 68, 128, 30, 42, ((-30, 42), (26, 48))
    log, fox = (88, 230, 60), (112, 232)
    shafts = ((58, 9), (88, 13), (124, 10), (150, 9))
    slant, sheaves, reach, drift, beam, warm = -.30, 26, 190, 16, .24, .22
    shrooms = ((22, 243, 5), (126, 249, 5), (92, 246, 4))
    ferns = ((8, 252, 15), (136, 240, 11), (100, 253, 11), (46, 206, 7))
    stump = (24, 227)


class Forest(Scene):
    amb = (.66, .74, .70)
    bloom = .9
    water = ("#2c6c6c", .34)

    def __init__(self, at):
        self.at, self.shore = at, at.shore
        Scene.__init__(self, "forest-" + at.__name__)

    # ---------------------------------------------------------------- what stands still
    def build(self, p):
        r, A, (w, h) = self.rng, self.at, self.at.size
        mk = lambda hh, s: fir(hh, NEEDLES, BARK, s)
        for i, (base, hs, step, haze, k) in enumerate(A.rows):  # pines behind pines, sunk in the haze
            top = ridge(201 + i, base - 6 + i * 2, (12, 5), (40, 2))
            ground(p, top, mixc("#2c5c40", haze, k), mixc("#6c9c50", haze, k), 201 + i, lit=.1, haze=(haze, .4))
            woods(p, r, mk, base, hs, step, haze, k, (.1, .25, .5)[i], -6, w + 6, A.gap if i == 2 else None)
        ground(p, ridge(205, A.floor - 1, (12, 3), (50, 1)), "#1c4028", "#5c9040", 205, "#a4c858", tex=(80, 5), sun=1)
        self.cliff(p)
        self.brook(p)
        keep = lambda x, y: self.wet(x, y, 4)
        for _ in range(w * 2 // 5):  # needles and cones shed on the moss
            x, y = r.randint(0, w), r.randint(A.floor + 4, h - 1)
            if not keep(x, y):
                p.line([(x, y), (x + r.randint(0, 2), y)], r.choice(("#8c5c34", "#6c4428", "#a87c48", "#3c6c34")))
        grass(p, r, w * h // 110, A.floor, h, ("#1c4028", "#2f6034", "#5c9040", "#8cb850"), (2, 5), keep=keep)
        for x, y, s in A.ferns:
            fern(p, x, y, s, "#24583a", "#78b050")
        self.stump(p, *A.stump)
        self.log(p, *A.log)
        for x, y, s in A.shrooms:
            for dx, k in ((0, s), (6, s - 2), (-5, s - 1)):
                p.rect(x + dx, y - k, x + dx + 1, y, "#f4e4cc")
                p.ell(x + dx - 3, y - k - 3, x + dx + 4, y - k + 1, "#c8382c"); p.line([(x + dx - 1, y - k - 3), (x + dx + 2, y - k - 3)], "#f07858")
                p.dot(x + dx - 1, y - k - 2, "#fff0e0"); p.dot(x + dx + 2, y - k - 1, "#fff0e0")
        self.near = []
        for x, y, hh, s, flip, dim in A.big:  # sunward sides lit: the sprites are lit from the left
            im, mid = fir(hh, NEEDLES, BARK, s)
            self.near.append(((hazed(rimmed(im, "#f4f0a0", -1, -1, .45), "#0c2820", dim), mid), x, y, bool(flip), s))

    def cliff(self, p):
        """The mossy rock step the brook falls over, pines along its top."""
        A, r = self.at, random.Random(7)
        x, y0, y1, half = A.falls, A.top, A.floor + 3, A.cliff
        steps = [(0, 1), (.36, 4), (.52, 13), (.66, 20), (.80, 32), (.92, 41)]  # ledges going down both ways (share of half, px below y0)

        def top(i):
            e = abs(i) / half + .04 * math.sin(i * .7)
            return y0 + max(b for a, b in steps if e >= a or a == 0) + 1.2 * math.sin(i * .31 + 1)

        for dx, h in A.crown:
            im, c0 = fir(h, NEEDLES, BARK, 7 + abs(dx) % 3)
            p.tree((hazed(im, "#7cac80", .24), c0), x + dx, top(dx) + 3, .5, dx < 0)
        for i in range(-half, half + 1):
            p.line([(x + i, top(i)), (x + i, y1)], "#2c3c3c", 0, .7)
        for q, w in ((-13, 13), (13, 12)):
            lc.boulder(p, x + q, y0 + 9, w, 13, "#33443f", "#64786c", "#a4b494", .8, sun=1)
            p.line([(x + q - 3, y0 - 4), (x + q + 3, y0 - 4)], "#88b848", 0, .8)
        y = y0 + 9
        while y < y1 + 6:  # rock on rock, the lower ones in front
            i = -half - 4 + r.randint(0, 8)
            while i < half + 4:
                w = r.randint(13, 22)
                if top(i + w / 2) < y - 5 and top(i) < y + 3:
                    h = min(r.uniform(.62, .85) * w, y - top(i + w / 2) + 3)
                    lc.boulder(p, x + i + w / 2, y, w * 1.12, h, "#33443f", "#5c7068", "#94a48c", .8, sun=1)
                    if r.random() < .75:  # moss on its shoulder
                        for q in range(int(w * .55)):
                            p.dot(x + i + w * .24 + q, y - h * (.99 - .10 * abs(q / (w * .55) - .5)) + r.randint(0, 1), r.choice(("#88b848", "#5c9040", "#3c6c34")), 0, .8)
                    if r.random() < .30:
                        a, b = x + i + w * .5, y - 1
                        for q in (-3, 0, 3):
                            p.line([(a, b), (a + q, b - 4 + abs(q) * .4)], "#6ca044", 0, .8)
                i += w * .8
            y += 9
        for i in range(-half, half + 1):  # turf over the lip
            if abs(i) > 8:
                for q in range(r.randint(2, 5)):
                    p.dot(x + i, top(i) + q - 1, ("#8cb84c", "#5c9040", "#3c6c34")[min(2, q)], 0, .7)
        p.rect(x - 9, y0 + 2, x + 8, y1, "#1c3438", 0, .7)  # the wet dark behind the water

    def bank(self, y):
        """The brook's middle and half width at height y: the pool under the falls, then out to the front."""
        A = self.at
        k = max(0.0, (y - A.shore) / (A.size[1] - A.shore))
        pool = A.pool * math.sqrt(max(0.0, 1 - ((k - .22) / .30) ** 2)) if k < .52 else 0
        run = 10 + 16 * k
        return A.falls - (26 * k * k + 7 * math.sin(k * 5)) * (1 if A is Wide else .5), max(pool, run)

    def wet(self, x, y, m=0):
        if y < self.at.shore:
            return False
        c0, hw = self.bank(y)
        return abs(x - c0) < hw + m

    def brook(self, p):
        A, r = self.at, random.Random(9)
        h = A.size[1]
        for y in range(A.shore - 1, h):
            x, hw = self.bank(y)
            p.line([(x - hw - 3, y), (x + hw + 3, y)], "#6c7050")
            p.line([(x - hw - 1, y), (x + hw + 1, y)], "#34483c")
        for y in range(A.shore, h):
            x, hw = self.bank(y)
            p.line([(x - hw, y), (x + hw, y)], WATER)
        for i in range(15):  # stones along the banks and one or two in the stream
            y = A.shore + 1 + (h - A.shore - 3) * ((i * .618) % 1)
            x, hw = self.bank(y)
            s = 6 + (i * 5) % 7 + 5 * (y - A.shore) / (h - A.shore)
            q = (-1, 1)[i % 2] * (hw + 2) if i % 7 else hw * .3
            lc.boulder(p, x + q, y + 2, s * 1.4, s * .8, "#4c5c54", "#7c8c78", "#c0c8a4", sun=1)
            if i % 3 == 0:
                p.line([(x + q - s * .3, y + 2 - s * .75), (x + q + s * .2, y + 2 - s * .8)], "#7ca848")

    def stump(self, p, x, y):
        p.ell(x - 13, y - 4, x + 15, y + 3, "#183420")
        for q in (-1, 1):
            p.poly([(x + q * 6, y - 6), (x + q * 14, y + 1), (x + q * 4, y + 1)], "#5c3c28" if q < 0 else "#946844")
        for i in range(-8, 9):
            v = max(0, min(4, int(2.2 + i * .24 + .8 * math.sin(i * 1.9))))
            p.line([(x + i, y - 11), (x + i, y)], ramp(BARK)[v])
        p.ell(x - 9, y - 15, x + 9, y - 8, "#e8c484"); p.ell(x - 6, y - 14, x + 6, y - 9, "#c89858"); p.ell(x - 3, y - 13, x + 3, y - 10, "#ecd09c")
        p.line([(x - 9, y - 10), (x - 4, y - 8), (x + 2, y - 8)], "#7ca848"); p.line([(x - 8, y - 8), (x - 6, y - 4)], "#5c8c3c")

    def log(self, p, x, y, ln):
        """A felled pine, mossed over, its sawn end to the brook."""
        bk, r = ramp(BARK), random.Random(4)
        p.ell(x - 4, y - 4, x + ln + 6, y + 4, "#183420")
        for i in range(ln + 1):
            k = i / ln
            hh, lift = 15 - 4 * k, -3 * k
            for j in range(int(hh) + 1):
                u = j / hh
                n = math.sin(j * 1.9 + .8 * math.sin(i * .21)) + .5 * math.sin(i * .7 + j)
                v = 3.7 - 3.6 * u + (.8 if n > 1.0 else -.9 if n < -.8 else 0)
                p.dot(x + i, y - hh + j + lift, bk[max(0, min(4, int(v)))])
            for j in range(int(2.6 + 1.8 * math.sin(i * .23) + 1.2 * math.sin(i * .61) + r.random() * 1.6)):  # moss along the top
                p.dot(x + i, y - hh + j + lift - 1 + (math.sin(i * .37) > .5), ("#94bc50" if math.sin(i * .5 + 1) > 0 else "#78a848", "#5c9040", "#4c8038", "#2f6034")[min(3, j)])
        p.ell(x - 5, y - 16, x + 5, y + 1, "#5c3c28"); p.ell(x - 4, y - 15, x + 4, y, "#e8c484")  # rings
        p.ell(x - 3, y - 12, x + 3, y - 3, "#c89858"); p.ell(x - 1, y - 9, x + 1, y - 6, "#f0d8a4")
        for a, b in ((.34, 9), (.72, 7)):  # snapped boughs
            q = x + ln * a
            p.line([(q, y - 13), (q + 3, y - 13 - b)], bk[2], w=2); p.dot(q + 3, y - 14 - b, "#e8c484")
        for a in (.50, .56, .86):  # shelf mushrooms
            q = x + ln * a
            p.ell(q - 3, y - 9 + (a > .52) * 3, q + 4, y - 6 + (a > .52) * 3, "#d8a868"); p.line([(q - 2, y - 9 + (a > .52) * 3), (q + 3, y - 9 + (a > .52) * 3)], "#fce8c0")

    # ---------------------------------------------------------------- what moves
    def sky(self, t):
        A = self.at
        rgb = disc(self.grad("#5ca4ac", "#8cc4a8", "#c8dc98", "#f4e8a0", bottom=A.far), A.sun[0], A.sun[1], 10, "#fffce4", "#ffec9c", .55, 8)
        return clouds(rgb, t, 211, "#c8dcb8", "#fffcec", .54, 14, y1=A.far // 2, cells=7, cy=13, amount=.6)

    def dyn(self, p, t):
        self.fall(p, t)
        for (im, half), x, y, flip, s in self.near:
            p.ell(x - im.width * .26, y - 2, x + im.width * .30, y + 2, "#1c4028")
            p.tree((swayed(im, im.height / 62, t, s * .13), half), x, y, .8, flip)
        self.fox(p, *self.at.fox, t)

    def fall(self, p, t):
        """The water going down: streaks that fall a whole number of their own lengths in a loop, foam at the foot."""
        A = self.at
        x, y0, y1 = A.falls, A.top, A.shore + 2
        cols = ("#5c9ca4", "#8cc4c4", "#c4e8e0", "#f8fffc")
        for i in range(-6, 7):
            n, ph = 3 + (i * 7) % 3, (i * .618) % 1
            ln = 24.0
            wob = 1 if (i * 5) % 3 == 0 else 0
            for y in range(int(y0 + abs(i) * .35), int(y1) + 1):
                q = ((y - y0) / ln - t * n + ph) % 1
                v = 1.2 + 1.7 * (q < .45) - .8 * (q > .8) + (.5 if abs(i) < 3 else -.3) + 2 * (y < y0 + 4)
                sp = i * (1 + .28 * (y - y0) / (y1 - y0))
                p.dot(x + sp + wob, y, cols[max(0, min(3, int(v)))], .12, .8)
        for i in range(22):  # foam
            a = (i * .618) % 1
            q = (t * 2 + a) % 1
            sx = x + (a * 2 - 1) * (9 + 10 * q)
            p.ell(sx - 1.5, y1 - 1 + (i % 4) * 1.4, sx + 1.5, y1 + (i % 4) * 1.4, "#f8fffc" if q < .5 else "#b4dcd4", .15)

    def fox(self, p, x, y, t):
        """Curled up against the log: it breathes, an ear twitches, the tail's tip lifts."""
        a, b, e, w = "#d8702c", "#f4a050", "#8c4020", "#fff0dc"
        br = .5 + .5 * sin(t * 2)
        p.ell(x - 13, y - 2, x + 15, y + 3, "#183420")
        p.ell(x - 11, y - 10 - br, x + 12, y + 1, a)
        p.ell(x - 7, y - 10 - br, x + 9, y - 5, b)
        p.line([(x + 11, y - 6), (x + 12, y - 2), (x + 9, y + 1)], e)
        p.ell(x - 4, y - 5, x + 13, y + 2, a); p.line([(x - 2, y - 4), (x + 8, y - 5)], b)  # the tail, round to its nose
        lift = 1 if .30 < t % 1 < .42 else 0
        p.ell(x - 9, y - 3 - lift, x - 1, y + 2 - lift, w); p.dot(x - 9, y - lift, "#e8d0b4")
        p.poly([(x - 16, y - 2), (x - 10, y - 8), (x - 4, y - 7), (x - 5, y - 2), (x - 11, y)], b)  # the head
        p.line([(x - 15, y - 1), (x - 9, y - 1)], w); p.dot(x - 16, y - 2, "#2c1810"); p.line([(x - 12, y - 4), (x - 10, y - 4)], e)
        tw = 1 if (t * 4) % 1 > .88 else 0
        p.poly([(x - 10, y - 7), (x - 9 + tw, y - 13), (x - 6, y - 8)], a); p.dot(x - 9 + tw, y - 12, e)
        p.poly([(x - 6, y - 7), (x - 4, y - 12), (x - 2, y - 6)], a); p.dot(x - 4, y - 11, e)

    # ---------------------------------------------------------------- light and air
    def lights(self, t):
        A = self.at
        w, h = A.size
        g = 1 + .06 * sin(t)
        return [(A.sun[0], A.sun[1] + 30, 150 if A is Wide else 90, 90, SUN, A.warm, .04),
                (A.falls, A.shore + 8, 90 if A is Wide else 60, 44, SUN, .42 * g, .05),
                (A.log[0] + A.log[2] * .5, A.log[1] - 4, 70, 26, SUN, .40 * g, 0)]

    def air(self, rgb, L, t):
        A = self.at
        rgb = mist(rgb, L, t, 221, "#e4f0b8", A.floor - 10, 11, .30, 30)
        k = np.clip(1.2 - np.sqrt(((V.X - A.falls) / 24) ** 2 + ((V.Y - A.shore) / 9) ** 2), 0, 1) * (.42 + .10 * lc.dsin(V.X * .3 + TAU * t))  # spray
        rgb = rgb * (1 - k[..., None]) + arr("#f0fff0") * k[..., None]
        beams = shafts(np.zeros_like(rgb), "#fff0a0", A.beam, t, tuple((x + A.size[1] * .30, hw) for x, hw in A.shafts), A.slant, A.size[1] - 14)
        rgb = rgb + beams * smooth(A.far * .30, A.far * .85, V.Y)[..., None]  # they show in the wood's shade, not against the sky
        rgb = mist(rgb, L, t, 222, "#b8d8a8", A.size[1] - 22, 8, .16, 44, 6)
        return rays(rgb, A.sun[0], A.sun[1], "#ffe890", .22, t, 1.4, A.sheaves, A.reach)

    def post(self, d, t):
        A = self.at
        w, h = A.size
        area = w * h / 64800.0
        fireflies(d, t, int(24 * area) + 8, (10, A.far - 20, w - 10, h - 10), "#fff8b8", 9, (190, 214, 120))
        r = random.Random(17)
        for x0, hw in A.shafts:  # dust drifting down the beams
            for _ in range(8):
                q, dx, sp, ph = r.random(), r.uniform(-hw, hw), r.choice((1, 1, 2)), r.random()
                y = ((q + t * sp) % 1) * (A.floor + 6)
                x = x0 + h * .30 + y * A.slant + dx + 2 * sin(t + ph)
                if sin(t * 3 + ph) > -.2:
                    d.point((x, y), fill=(255, 248, 200) if sin(t * 3 + ph) > .6 else (214, 220, 150))
        falling(d, t, int(10 * area) + 4, ("#e0b050", "#b4d468", "#d88a3a"), 5, h - 10, A.drift)
        birds(d, t, 4, w * .30, h * .10, (58, 84, 80), 1, w * .42)


def frames(tall=False):
    """The loop's N frames, edges feathered."""
    at = Tall if tall else Wide
    V.use(1, at.size[0], at.size[1], 0, 0)
    try:
        s = Forest(at)
        return [feather(s.frame(i / N)) for i in range(N)]
    finally:
        V.use()
