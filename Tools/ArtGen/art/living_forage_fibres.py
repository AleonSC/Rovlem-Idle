"""Foraging's fibre plants, whose finds Crafting weaves into robes: thistles on the hill, the lotus pond, the silk moths' grove,
the nightbloom dell and the cocoons at the Astral Rift, on the trees' kit. living_forage.py lists them."""

from .living_forage_kit import *  # noqa: F401,F403
from .living_forage_kit import _new
from .living_forage_deep import litter


# ------------------------------------------------------------------ what grows there

def head(d, x, y, s, gone=False):
    """One thistle head: a scaly globe, and over it a purple brush, or a ball of down."""
    d.ellipse((x - s, y - s * .6, x + s, y + s * 1.2), fill=c("#3c5c38") + (255,))
    d.ellipse((x - s, y - s * .6, x + s * .4, y + s * .8), fill=c("#6c9050") + (255,))
    for q in range(int(-s), int(s) + 1, 2):
        px(d, x + q, y + (q % 4) * .3, "#a8c47c")
    if gone:
        q = s * 1.35
        d.ellipse((x - q, y - q * 1.9, x + q, y + q * .1), fill=c("#b8b4c4") + (255,))
        d.ellipse((x - q, y - q * 1.9, x + q * .7, y - q * .2), fill=c("#e8e4ec") + (255,))
        d.ellipse((x - q * .7, y - q * 1.7, x + q * .1, y - q * .8), fill=c("#ffffff") + (255,))
        return
    for i in range(int(-s - 1), int(s) + 2):
        t = 2.0 * s * (1 - .28 * (i / s) ** 2) + (i * 7 % 3) * .6
        ln(d, [(x + i * .7, y - s * .3), (x + i * 1.25, y - s * .3 - t)], ("#7c3ca4", "#a85cd0", "#c884ec")[2 if i < 0 and i % 2 else 1 if i < s * .5 else 0])
        px(d, x + i * 1.25, y - s * .3 - t, "#f0c0ff")


@lru_cache(None)
def thistle(seed, h, heads=5, gone=.35):
    """A thistle h px tall: a branching stem, jagged leaves, purple tufts on green globes, some gone to white down."""
    r, (im, d) = random.Random("thistle%d%d" % (seed, h)), _new(h * 1.3, h * 1.25 + 6)
    x, y = im.width // 2, im.height - 1
    tips = [(0, 1.0)] + [((-1, 1)[i % 2] * r.uniform(.20, .46), r.uniform(.58, .92)) for i in range(heads - 1)]
    for a, b in sorted(tips, key=lambda q: -abs(q[0])):
        x1, y1, y0 = x + a * h, y - b * h, y - b * h * .42
        pts = [(x, y), (x, y0), ((x + x1) / 2 + a * 6, (y0 + y1) / 2), (x1, y1)]
        ln(d, pts, "#3c5c38", 2 if h > 30 else 1)
        ln(d, [(u - 1, v) for u, v in pts], "#7ca064")
    n = int(h / 4.5)
    for i in range(n):  # jagged leaves, longest at the foot
        k = i / n
        s, ll = (-1, 1)[i % 2], h * (.34 - .22 * k) * r.uniform(.8, 1.15)
        yy = y - 2 - k * h * .62
        for q in range(int(ll)):
            e = q / ll
            a, b = x + s * q, yy - ll * .55 * math.sin(e * 2.0)
            w = 2.2 * (1 - e) + (1.6 if q % 4 == 0 else 0)
            ln(d, [(a, b - w), (a, b + w * .8)], "#4c7440" if s > 0 else "#648c4c")
            px(d, a, b, "#a4c080")
            if q % 4 == 0:
                px(d, a, b - w - 1, "#d0dca8"); px(d, a, b + w, "#2c4c30")
    for i, (a, b) in enumerate(tips):
        head(d, x + a * h, y - b * h, max(2.2, h * .085 * r.uniform(.85, 1.15)), i > 0 and r.random() < gone)
    return im, x


def lotus(p, x, y, s, g=0.0, cols=("#b83c78", "#e8709c", "#fcb0c8", "#fff0f4")):
    """A lotus open on the water: a cup of pointed petals round a golden heart. s: its half width; g: its own light."""
    dk, md, hi, tip = cols

    def petal(a, n, w, col, edge):
        up = n * (1.05 - abs(a) * .62)
        p.poly([(x, y), (x + a * n - w, y - up * .55), (x + a * n * 1.15, y - up), (x + a * n + w, y - up * .55)], col, g)
        p.line([(x + a * n * .5, y - up * .35), (x + a * n * 1.15, y - up)], edge, g)
    for a in (-.55, .55, 0):
        petal(a, s * 1.25, s * .24, dk, md)
    for a in (-1.0, 1.0, -.30, .30):
        petal(a, s * 1.12, s * .26, md, hi)
    p.ell(x - s * .3, y - s * .52, x + s * .3, y - s * .18, "#ffc83c", g); p.line([(x - s * .2, y - s * .5), (x + s * .1, y - s * .5)], "#fff0a0", g)
    for a in (-.72, .72, -.05):
        petal(a, s * .92, s * .28, hi, tip)


def pad(p, x, y, w, lit=1.0, up=0):
    """A lotus leaf lying on the water, or (up) held over it on a stalk."""
    h = max(1.2, w * .24)
    if up:
        p.line([(x, y), (x + 1, y - up)], "#3c6c44"); y -= up
    p.ell(x - w, y - h, x + w, y + h + 1, "#1c4c3c", 0, lit); p.ell(x - w, y - h, x + w, y + h, "#38805c", 0, lit)
    p.ell(x - w * .9, y - h, x + w * .4, y + h * .4, "#58a870", 0, lit)
    for a in (-.8, -.3, .3, .8):
        p.line([(x, y), (x + a * w * .9, y - h * .5 + abs(a) * h * .3)], "#84c884", 0, lit)
    p.poly([(x, y), (x + w * .25, y + h + 1), (x - w * .1, y + h + 1)], "#1c4c3c", 0, lit)


def cocoon(p, x, y, h, cols, g=0.0, vein=None, seed=0):
    """A cocoon hung by its thread, h px long, wound round and round. vein: the colours of the light cracking it."""
    dk, md, hi, top = cols
    w = h * .34
    for j in range(int(h) + 1):
        k = j / h
        q = w * math.sqrt(max(0, 1 - (2 * k - 1) ** 2)) * (1 - .22 * (1 - k)) + .4
        for e in range(int(-q), int(q) + 1):
            wind = (j + int(e * .6) + seed) % 5
            v = .62 - .42 * e / max(1, q) - .10 * k + (-.24 if wind == 0 else .10 if wind == 1 else 0)
            p.dot(x + e, y + j, dk if v < .28 else md if v < .56 else hi if v < .86 else top, g)
    if vein:
        pts = [(x + w * .5 * math.sin(i * 2.1 + seed), y + h * (.12 + .19 * i)) for i in range(5)]
        p.line(pts, vein[0], 1); p.line([pts[2], (pts[2][0] - w * .7, pts[2][1] - h * .10)], vein[0], 1)
        for a, b in pts[1:4]:
            p.dot(a, b, vein[1], 1)


def moth(d, x, y, s, f, col, hi, body=(74, 52, 60)):
    """A broad-winged moth; f: -1 (wings down) to 1 (up)."""
    up = f * s * .7
    for e in (-1, 1):
        d.polygon([(x, y), (x + e * s, y - up - s * .35), (x + e * s * 1.1, y - up * .4 + s * .12), (x + e * s * .4, y + s * .36)], fill=col)
        d.line((x, y, x + e * s, y - up - s * .35), fill=hi)
        d.point((x + e * s * .7, y - up * .55), fill=body)
    d.line((x, y - 1, x, y + s * .45), fill=body)


# ================================================================== 14
class ThistlePatch(Scene):
    """A windy hillside in the late afternoon: tall thistles in flower and in down, a dry-stone wall, heather hills, goldfinches."""
    amb = (.84, .82, .80)
    HILL = ("#546c34", "#7c9440", "#a8b850", "#d8d878")
    HAZE = "b4a4bc dcbcc0 f4d8c8 fcecdc ffffff"
    BEDS = ((22, 131, 34), (74, 127, 27), (128, 133, 38), (182, 126, 28), (238, 132, 36), (290, 127, 29), (344, 134, 40), (404, 129, 32),
            (48, 147, 44), (104, 149, 30), (208, 148, 46), (266, 149, 31), (314, 149, 34), (382, 148, 45), (160, 149, 33), (428, 149, 36))

    def build(self, p):
        r = self.rng
        ground(p, peaks(143, 86, ((50, 60, 110), (170, 50, 120), (300, 62, 100), (410, 48, 110)), 3), "#7c84b0", "#b0a8c8", 143, lit=.05, haze=("#f4dcc8", .55))
        ground(p, ridge(144, 90, (9, 12), (40, 2)), "#6c6c94", "#b088a8", 144, lit=.15, tex=(26, 5), haze=("#f0d0b8", .32))
        ground(p, ridge(145, 101, (6, 8), (26, 2)), "#64783c", "#b0b468", 145, lit=.4, tex=(40, 5), haze=("#f0dca0", .18))
        for x, y, w in ((66, 101, 20), (94, 98, 12), (308, 100, 24), (344, 102, 14), (196, 100, 14)):  # heather
            for _ in range(w * 5):
                p.dot(x + r.gauss(0, w * .6), y + r.gauss(0, 1.8), r.choice(("#9c5c9c", "#c484bc", "#7c4880", "#e0a8d0")), 0, .5)
        for x, y, s in ((236, 98, 1), (252, 101, 1), (268, 97, -1), (120, 96, -1)):  # sheep up the hill
            p.ell(x - 4, y - 5, x + 4, y, "#d8d0c4", 0, .6); p.ell(x - 4, y - 6, x + 3, y - 2, "#fffaf0", 0, .6)
            p.rect(x + s * 5 - 1, y - 5, x + s * 5 + 1, y - 3, "#4c4040", 0, .6)
            for q in (-2, 2):
                p.line([(x + q, y), (x + q, y + 1)], "#4c4040", 0, .6)
        ground(p, ridge(146, 109, (7, 3), (40, 1)), "#50682c", "#a8b048", 146, "#e0dc80", tex=(70, 5))
        self.wall(p, r)
        grass(p, r, 560, 118, 150, self.HILL, (2, 7))
        flowers(p, r, 46, 122, 149, ("#fff4d8", "#f8d048", "#e8a0d8", "#fff4d8"))
        self.beds = sorted(((thistle(i + 1, h, 5 + i % 3), x, y, r.random()) for i, (x, y, h) in enumerate(self.BEDS)), key=lambda b: b[2])
        self.sky_ = [(cumulus(21, 96, 22, self.HAZE), 40, 16), (cumulus(22, 70, 17, self.HAZE), 190, 6), (cumulus(23, 52, 13, self.HAZE), 266, 30)]
        self.down = [(r.uniform(-30, W), r.uniform(20, 132), r.random(), r.choice((1, 1, 2)), r.random()) for _ in range(54)]

    def wall(self, p, r):
        """A dry-stone wall over the hill, a gap where it has come down."""
        at = lambda x: 120 + 2.5 * math.sin(x / 60)
        for x in range(-4, W + 6):
            if not 206 < x < 262:
                p.dot(x, at(x) + 1, "#3c4c28"); p.dot(x, at(x) + 2, "#4c6030")
        for row in range(4):
            x = -6 - row * 4
            while x < W + 6:
                w, y = r.randint(6, 12), at(x) - row * 3.4
                if not 206 - row * 5 < x + w / 2 < 258 + row * 5:
                    g = r.choice(("#8c8480", "#a49a90", "#74706c", "#988c88"))
                    p.rect(x, y - 3, x + w - 1, y, g); p.line([(x, y - 3), (x + w - 2, y - 3)], mixc(g, "#fff0d0", .5))
                    p.line([(x, y), (x + w - 1, y)], "#4c4848"); p.line([(x + w - 1, y - 3), (x + w - 1, y)], "#5c5654")
                    if row == 3 and r.random() < .5:
                        p.line([(x + 1, y - 4), (x + w - 3, y - 4)], "#88a048")
                x += w
        for x, y in ((210, 121), (219, 123), (232, 122), (246, 123), (256, 121)):  # what fell from it
            p.ell(x - 4, y - 3, x + 4, y + 2, "#5c5654"); p.ell(x - 4, y - 3, x + 2, y, "#a49a90")

    def sky(self, t):
        rgb = sun(self.grad("#6c98cc", "#94b4dc", "#d0ccdc", "#f8d8b8", "#ffe4a8", bottom=100), 352, 44, 11, "#fffce8", "#ffe4a0", .8, 10)
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        for sp, x, y, ph in self.beds:
            w = sp[0].width * .3
            p.ell(x - w, y - 2, x + w + 3, y + 2, "#3c5024")
            p.tree((swayed(sp[0], 1.0 + sp[0].height * .035, t, ph * .25 + x / W * .5), sp[1]), x, y + 1)

    def lights(self, t):
        return [(352, 60, 300, 110, (1.0, .86, .58), .42 + .03 * sin(t), .02)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 147, "#fce4c8", 92, 7, .34, 30)
        return gust(rays(rgb, 352, 44, "#ffe0a0", .13, t, 2.2), t, 108)

    def post(self, d, t):
        for x0, y0, ph, sp, z in self.down:  # thistledown on the wind, each once (or twice) across the loop
            q = (t * sp + ph) % 1
            if min(q, 1 - q) < .04:
                continue
            x, y = (x0 + q * (W + 40) / (3 - sp)) % (W + 30) - 10, y0 - 12 * sin(q + ph) - 5 * sin(q * 3 + ph)
            d.point((x, y), fill=(255, 255, 250) if z < .7 else (232, 224, 240))
            if z < .55:
                for a, b in ((-1, -1), (1, -1), (0, -2)):
                    d.point((x + a, y + b), fill=(236, 228, 236))
                d.point((x, y + 1), fill=(150, 120, 90))
        for i, (x, y) in enumerate(((120, 74), (150, 66), (252, 78), (284, 70))):  # goldfinches
            flier(d, t, x + 26 * sin(t + i * .21), y + 7 * sin(t * 2 + i * .3), (200, 60, 50) if i % 2 else (120, 84, 60), (255, 208, 70), 4, 6, i * .27, .3)


# ================================================================== 15
class LotusPond(Scene):
    """A still pond at sunrise: pink lotuses open among their pads, a little arched bridge, willows, frogs and gold carp."""
    amb = (.78, .76, .80)
    shore = 100
    water = ("#3c7c94", .30)
    TREE = "2c5440 447450 6c9c58 a0c068 e0dc90"
    PINKS = (("#b83c78", "#e8709c", "#fcb0c8", "#fff0f4"), ("#c46c9c", "#f0a4c4", "#fcdce8", "#ffffff"))
    PADS = ((30, 111, 13), (68, 107, 10), (108, 113, 14), (154, 108, 11), (196, 114, 14), (250, 108, 11), (288, 114, 14), (330, 108, 11), (372, 113, 14), (412, 108, 11),
            (18, 131, 21), (74, 126, 18), (124, 135, 23), (178, 128, 19), (232, 137, 24), (296, 129, 20), (346, 137, 24), (402, 128, 20), (62, 147, 25), (180, 149, 25), (290, 149, 25), (404, 148, 26))
    HELD = ((54, 124, 13, 13), (134, 121, 12, 11), (242, 124, 13, 14), (306, 121, 12, 12), (388, 124, 13, 13), (8, 148, 17, 20), (424, 149, 17, 21), (150, 148, 15, 17), (262, 149, 15, 18))
    BLOOMS = ((44, 109, 6), (92, 110, 7), (138, 109, 6), (212, 111, 7), (268, 110, 6), (312, 111, 7), (356, 110, 6), (394, 112, 7),
              (44, 130, 12), (100, 129, 11), (152, 134, 13), (206, 131, 11), (262, 135, 13), (322, 132, 12), (374, 133, 12), (424, 133, 11), (96, 148, 14), (222, 149, 14), (340, 149, 14))

    def build(self, p):
        r = self.rng
        ground(p, peaks(153, 90, ((90, 46, 130), (230, 58, 110), (360, 50, 130)), 2), "#8c94bc", "#c4b4cc", 153, lit=.05, haze=("#fce0c8", .5))
        mk = lambda h, s: broad("round", h, self.TREE, OAKB, s, .08, dab=(1.6, 2.4))
        woods(p, r, mk, 97, (22, 32), 14, "#e4ccb8", .42, .3, skip=(176, 262))
        woods(p, r, self.willow, 100, (42, 54), 74, "#d4c4a8", .18, .5, skip=(150, 286))
        underwood(p, r, 100, "#c8c4a8", .24, (5, 9), .4, leaf=self.TREE, skip=(184, 256))
        p.rect(0, 101, W, H, WATER)
        for x in range(W):  # the bank
            y = 100 + 1.3 * math.sin(x / 17) + .8 * math.sin(x / 7)
            p.line([(x, 98), (x, y)], "#4c7440"); p.dot(x, y + 1, "#2c4838"); p.dot(x, 98, "#94b058")
        self.bridge(p, 219, 101)
        for q in self.PADS:
            pad(p, *q)
        for x, y, w, up in self.HELD:  # leaves held high
            pad(p, x, y, w, 1.0, up)
        self.reeds = reeds(r, 74, ((6, 110, 6), (426, 110, 6), (60, 103, 7), (372, 103, 7), (128, 102, 5), (316, 102, 5)), (11, 24))

    @staticmethod
    def willow(h, s):
        body, x, strands = willow(h, "2c5444 44704c 6c9854 a4bc64 e0dc94", OAKB, s)
        im = body.copy(); im.alpha_composite(strands)
        return im, x

    def bridge(self, p, x, y):
        """A red-railed bridge humped over the narrows."""
        top = lambda e: y - 5 - 14 * math.sqrt(max(0, 1 - (e / 43) ** 2))
        for e in range(-42, 43):
            b = top(e)
            p.line([(x + e, b), (x + e, b + 4)], "#6c4430", 0, .8); p.dot(x + e, b, "#d8a878", 0, .8); p.dot(x + e, b + 4, "#3c2824", 0, .8)
            p.dot(x + e, b - 8, "#e86850", 0, .8); p.dot(x + e, b - 7, "#a83434", 0, .8); p.dot(x + e, b - 4, "#c04840", 0, .8)
        for e in range(-40, 41, 10):
            b = top(e)
            p.rect(x + e - 1, b - 10, x + e, b, "#b83c38", 0, .8); p.line([(x + e - 1, b - 10), (x + e - 1, b)], "#f48868", 0, .8); p.dot(x + e, b - 11, "#ffd88c", 0, .8)
        for e in (-24, 24):
            p.rect(x + e - 1, y - 8, x + e + 1, y + 2, "#4c3028", 0, .8)

    def sky(self, t):
        rgb = sun(self.grad("#7890c8", "#a8a8d4", "#e8bccc", "#fcd4b8", "#ffe8b0", bottom=98), 219, 78, 14, "#fffce4", "#ffd8a0", .85, 9)
        return clouds(rgb, t, 151, "#a898c0", "#ffe4d4", .50, 12, y1=66, cells=6, cy=8, amount=.7)

    def dyn(self, p, t):
        for q in self.reeds:
            reed(p, *q, t, ("#4c7440", "#749850", "#b0bc6c"))
        for i, (x, y, s) in enumerate(self.BLOOMS):
            y += .6 * sin(t + i * .17)
            p.ell(x - s * 1.2, y - 1, x + s * 1.2, y + 2, "#28584c")
            lotus(p, x, y, s, .05, self.PINKS[i % 3 == 1])
        for x, y, ph, f in ((74, 125, 0, 1), (346, 135, .5, -1)):  # frogs on the pads
            b = 1 if sin(t * 2 + ph) > .2 else 0
            p.ell(x - 5, y - 6 - b, x + 5, y, "#3c7430"); p.ell(x - 5, y - 6 - b, x + 3, y - 2, "#78b848")
            p.rect(x + f * 3 - 1, y - 8 - b, x + f * 3 + 1, y - 6 - b, "#98d058"); p.dot(x + f * 3, y - 7 - b, "#201c18")
            p.line([(x - f * 5, y), (x - f * 8, y - 2)], "#4c8838"); p.line([(x + f, y - 1), (x + f * 5, y - 1 - b)], "#e8e8a0")

    def lights(self, t):
        return [(219, 84, 280, 100, (1.0, .84, .64), .50 + .04 * sin(t), .03)]

    def ripple(self, rgb, t):
        k = np.clip(1 - np.abs(XX - 219 - 3 * lc.dsin(YY * .9 + TAU * t)) / 30, 0, 1) * (lc.dsin(YY * 2.1 - TAU * t * 2) > -.2)
        out = rgb + arr("#ffd8a0") * (k * .42)[..., None]
        for x, y, ph in ((226, 120, 0), (150, 121, .4), (320, 122, .7)):  # rings spreading
            q = (t + ph) % 1
            d = np.sqrt((XX - x) ** 2 + ((YY - y) * 3.8) ** 2)
            out = out + arr("#fff0e0") * ((np.abs(d - 3 - q * 24) < 1.3) * (1 - q) * .45)[..., None]
        return out

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 155, "#ffe8dc", 98, 6, .55, 34)
        return rays(rgb, 219, 78, "#ffe0b0", .15, t, 1.1)

    def post(self, d, t):
        for i in range(3):  # gold carp under the surface
            a = t + i * .33
            x, y = (224, 142, 318)[i] + 15 * sin(a), 123 + (0, 2, 1)[i] + 2.4 * sin(a * 2)
            e = 1 if math.cos(TAU * a) > 0 else -1
            col = ((255, 140, 60), (255, 250, 240), (255, 180, 70))[i]
            d.line((x - 4 * e, y, x + 4 * e, y), fill=col); d.line((x - 2 * e, y - 1, x + 3 * e, y - 1), fill=col)
            d.line((x - 5 * e, y - 1 + (int(t * 16) % 2), x - 6 * e, y), fill=col)
        falling(d, t, 12, ("#fcb0c8", "#ffe0ec", "#f490b0"), 61, 144, 30)
        for i, (x, y) in enumerate(((196, 100), (116, 116), (334, 114))):  # dragonflies: they dart, then hang
            q = (t * 3 + i * .3) % 3
            j = int(q)
            f = float(smooth(.55, .95, np.array(q - j)))
            pts = ((0, 0), (16, -7), (-9, -12), (0, 0))
            x, y = x + pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, y + pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f
            d.line((x - 3, y, x + 2, y), fill=((40, 170, 210), (220, 80, 110), (70, 180, 130))[i]); d.point((x + 3, y), fill=(40, 60, 70))
            o = 1 if int(t * 48) % 2 else 0
            d.line((x, y - 1, x - 2, y - 3 + o), fill=(250, 250, 250)); d.line((x + 1, y - 1, x + 3, y - 3 + o), fill=(250, 250, 250))
        fireflies(d, t, 14, (20, 60, 410, 100), "#fffbe0", 62, (240, 216, 190))


# ================================================================== 16
class MothCocoons(Scene):
    """The silk moths' grove at dusk: old mulberries, rosy cocoons hung from every bough, silk between them, great pale moths."""
    amb = (.60, .52, .68)
    bloom = .4
    SILKS = (("#8c3c7c", "#c064a4", "#e894c8", "#ffd4ec"), ("#7c5890", "#b088c0", "#dcb8e4", "#fff0ff"))
    LEAF = "241c40 3c2c5c 5c4078 84589c b480c0"
    BARK = "1c1428 3c2c3c 604850 8c7070 b89c94"
    HUNG = ((14, 28, 58, 13), (84, 24, 48, 15), (104, 22, 74, 17), (128, 26, 52, 14), (152, 24, 66, 16), (176, 30, 50, 13), (196, 32, 78, 14), (244, 32, 60, 14), (262, 28, 76, 16),
            (286, 24, 50, 14), (306, 22, 70, 17), (334, 24, 54, 15), (356, 28, 80, 13), (416, 26, 60, 15), (36, 32, 84, 12), (402, 30, 86, 12))  # x, bough, cocoon's top, its length

    def build(self, p):
        r = self.rng
        self.add_stars(46, 40)
        mk = lambda h, s: broad("oak", h, self.LEAF, self.BARK, s, .09, dab=(1.7, 2.6))
        woods(p, r, mk, 101, (52, 66), 24, "#c878a8", .52, .2, skip=(186, 266))
        woods(p, r, mk, 110, (66, 86), 48, "#8c5090", .30, .3, skip=(160, 280))
        underwood(p, r, 111, "#8c5090", .30, (6, 12), .3, leaf="2c2444 44345c 6c5078 947098 c8a0c0")
        ground(p, ridge(161, 111, (11, 2.4), (50, 1)), "#2c2444", "#745c7c", 161, "#a888a0", tex=(70, 5))
        for x, w, b, s in ((52, 27, 130, 3), (384, 29, 131, 4)):
            p.ell(x - w * 1.2, b - 4, x + w * 1.3, b + 5, "#1c1830")
            self.tree(p, x, w, b, s)
        litter(p, r, 200, 113, 149, ("#94587c", "#5c4070", "#c87ca0", "#443058"))
        grass(p, r, 360, 113, 150, ("#342c4c", "#54466c", "#80688c", "#b494ac"), (2, 6))
        for x, y, s in ((106, 138, 13), (150, 131, 9), (270, 131, 10), (322, 139, 13), (12, 142, 13), (426, 141, 12)):
            fern(p, x, y, s, "#4c4068", "#ac88b8")
        self.phase = [r.random() for _ in self.HUNG]
        self.bough = []
        for x, y, s in ((36, -4, 1), (128, -8, 2), (216, -10, 3), (306, -8, 4), (398, -4, 5)):  # leaves hanging in from above
            im, d = _new(128, 46)
            leaves(d, [(64 + r.uniform(-48, 48), 14 + r.uniform(-8, 10), 18, 9) for _ in range(9)], ramp("1c1430 342450 54386c 7c5490 b480b8"), random.Random(s), (2.0, 3.2), 1.1)
            self.bough.append((im, x - 64, y))

    def tree(self, p, x, w, base, seed):
        """An old mulberry: a knuckled trunk, boughs reaching out overhead."""
        rng, (im, d) = random.Random(seed), _new(300, base + 2)
        bk, m = ramp(self.BARK), 150
        for a, y1, ww in ((-104, 26, .30), (98, 22, .32), (-58, 10, .34), (62, 8, .34), (-122, 44, .16), (118, 46, .16)):
            limb(d, m, base * .46, m + a, y1, w * ww * 1.3, 1.5, bk, rng, -abs(a) * .10)
        limb(d, m, base, m + (seed % 3 - 1) * 5, 0, w, w * .72, bk, rng, 4 - seed)
        roots(d, m, base, w, bk, rng, 6, 1.2)
        p.stamp(rimmed(im, "#f0a0c0", 1 if x < 216 else -1, 0, .45), x - m, 0, .8)
        for y in (base * .36, base * .62):  # knots
            p.ell(x - 4, y - 3, x + 3, y + 3, "#1c1428"); p.line([(x - 4, y - 4), (x + 2, y - 4)], "#8c7070")

    def sky(self, t):
        rgb = self.star_field(self.grad("#2c2458", "#583878", "#a05090", "#e87c94", "#ffb488", bottom=104), t)
        rgb = disc(rgb, 226, 62, 15, "#fff0dc", "#ffb8a8", .55, 5)
        return clouds(rgb, t, 162, "#6c4084", "#ffb0a4", .52, 12, y1=80, cells=6, cy=8, amount=.6)

    def dyn(self, p, t):
        for im, x, y in self.bough:
            p.stamp(swayed(im, 1.6, t, x * .003, True), x, y, .8)
        at = []
        for (x, y0, y1, h), ph in zip(self.HUNG, self.phase):
            e = (y1 - y0) * .05 * sin(t + ph) + .5 * sin(t * 2 + ph)
            at.append((x + e, y1, h))
            p.line([(x, y0 - 14), (x + e * .5, (y0 + y1) / 2), (x + e, y1)], "#e8c0e0", .25)
        for a, b in ((1, 2), (3, 4), (7, 8), (9, 10), (11, 12)):  # silk slung from one to the next
            (xa, ya, _), (xb, yb, _) = at[a], at[b]
            p.line([(xa, ya + 2), ((xa + xb) / 2, (ya + yb) / 2 + 9), (xb, yb + 2)], "#b088b8", .2)
        for i, (x, y, h) in enumerate(at):
            cocoon(p, x, y, h, self.SILKS[i % 4 == 2], .28 + .10 * sin(t + i * .21), None, i)

    def lights(self, t):
        return [(x, y + h / 2, 30, 26, (1.0, .56, .82), .34 * (.8 + .2 * sin(t + i * .21)), .02) for i, (x, _, y, h) in enumerate(self.HUNG)] + [(226, 70, 210, 90, (1.0, .70, .62), .42, .02)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 163, "#f0a0b8", 104, 8, .42, 32)
        rgb = shafts(rgb, "#ffc0a8", .15, t, ((150, 9), (206, 14), (268, 10)), .10, 132)
        return mist(rgb, L, t, 164, "#b480b4", 126, 6, .22, 44)

    def post(self, d, t):
        for i, (x, y, s, sp) in enumerate(((142, 92, 8, 1), (232, 98, 9, 1), (292, 104, 8, 1), (188, 112, 6, 2), (340, 112, 6, 2), (92, 108, 7, 1), (250, 40, 5, 2), (172, 38, 5, 2))):
            a = t * sp + i * .19
            moth(d, x + 17 * sin(a) + 4 * sin(a * 3), y + 7 * sin(a * 2 + .1), s, sin(t * 12 + i * .3), (252, 236, 224) if i % 3 else (240, 190, 220), (255, 255, 250))
        fireflies(d, t, 30, (14, 60, 418, 142), "#ffe0f0", 63, (190, 120, 160))


# ================================================================== 17
class NightbloomDell(Scene):
    """A dell under a full moon: a ruined arch hung with vines, great white blooms open to the light, pollen, a white owl."""
    amb = (.44, .52, .62)
    bloom = .5
    LEAF = "0c2830 184440 2c6450 4c9068 8cc890"
    TREE = "0c2430 14383c 20544c 3c7c64 7cb898"
    BEDS = ((20, 126, 7), (58, 122, 6), (92, 128, 8), (128, 122, 6), (304, 122, 6), (340, 128, 8), (374, 122, 6), (412, 127, 7),
            (34, 144, 11), (78, 146, 12), (126, 143, 11), (166, 147, 11), (266, 147, 11), (308, 143, 12), (354, 146, 12), (398, 143, 11))
    VINE = ((170, 86, 6), (166, 104, 5), (180, 66, 7), (196, 52, 6), (216, 46, 8), (238, 52, 6), (252, 66, 7), (262, 84, 5), (264, 102, 6), (204, 60, 4), (228, 60, 4))

    def build(self, p):
        r = self.rng
        self.add_stars(90, 62)
        ground(p, peaks(171, 110, ((40, 54, 90), (130, 66, 60), (320, 60, 80), (420, 50, 90)), 3), "#142c44", "#34607c", 171, lit=.05, rim="#5c90a8", haze=("#4c8498", .4))
        mk = lambda h, s: broad("round", h, self.TREE, "101c24 1c3038 2c4c50 4c7470", s, .08, dab=(1.7, 2.6))
        woods(p, r, mk, 103, (36, 48), 18, "#4c8898", .46, .2, skip=(176, 256))
        woods(p, r, mk, 111, (52, 74), 40, "#205060", .28, .3, skip=(140, 292))
        underwood(p, r, 112, "#205060", .28, (7, 13), .35, leaf=self.TREE, skip=(176, 256))
        ground(p, ridge(172, 112, (10, 2.6), (50, 1)), "#10302c", "#3c7060", 172, "#5c9c80", tex=(70, 5))
        for i in range(34):  # worn flags leading in
            w = 8 + i * .62
            for a in (-.5, .5) if i % 4 < 3 else ():
                x = 216 + a * w + (i // 4 % 2) * 2
                p.rect(x - w * .44, 114 + i, x + w * .40, 114 + i, ("#5c8088", "#48686f", "#385058")[i % 4])
        self.arch(p, r, 216, 120)
        grass(p, r, 520, 113, 150, ("#143c38", "#225a4c", "#3c8468", "#80c8a0"), (2, 7), keep=lambda x, y: abs(x - 216) < 10 + (y - 112) * .7)
        for x, y, s in ((40, 141, 15), (100, 136, 12), (156, 132, 9), (276, 132, 10), (330, 137, 13), (396, 141, 15)):
            fern(p, x, y, s, "#1c5044", "#7cc49c")
        for x, y, s in self.BEDS:  # stalks and broad leaves
            p.line([(x, y), (x + 1, y - s * 1.6)], "#4c9068")
            for a in (-1, 1):
                p.poly([(x, y), (x + a * s * .8, y - s * .8), (x + a * s * 1.5, y - s * .3), (x + a * s * .8, y + 1)], "#1c5848" if a > 0 else "#2c7458")
                p.line([(x, y), (x + a * s * 1.3, y - s * .4)], "#8cc890")
        self.blooms = [(x + 1, y - s * 1.6, s, r.random()) for x, y, s in self.BEDS] + [(x, y, s, r.random()) for x, y, s in self.VINE]

    def arch(self, p, r, x, y):
        """A broken stone arch, ivy over its shoulders."""
        st = ramp("1c2c38 34505c 54747c 84a8a8 c0dcd4")
        for yy in range(y - 78, y + 3):
            for xx in range(x - 54, x + 55):
                e, f = xx - x, y - yy
                q = math.sqrt(e * e + max(0, f - 34) ** 2)
                if not 31 <= q <= 45 or (e > 0 and f > 60 and math.sin(e * .9 + f) * 3 + e > 26):
                    continue
                ring = math.atan2(f - 34, abs(e) + .01) * 6
                joint = f % 7 == 0 if f < 34 else abs(ring % 1) < .13
                v = 2.6 - (q - 31) / 14 * (1 if e > 0 else -1) + math.sin((int(f / 7) if f < 34 else 5 + int(ring)) * 5 + (e > 0)) * .5 + r.uniform(-.35, .35)
                p.dot(xx, yy, st[max(0, min(4, int(v - (1.5 if joint else 0) - (.8 if q > 43 or q < 32 else 0))))], 0, .9)
        for a in (-38, 38):
            p.rect(x + a - 10, y - 4, x + a + 10, y + 1, "#34505c"); p.line([(x + a - 10, y - 4), (x + a + 9, y - 4)], "#84a8a8")
        for x0, y0 in ((x + 56, y + 6), (x + 66, y + 3), (x - 62, y + 5)):  # fallen blocks
            p.rect(x0 - 5, y0 - 6, x0 + 5, y0, "#34505c"); p.line([(x0 - 5, y0 - 6), (x0 + 4, y0 - 6)], "#9cc0b8"); p.line([(x0 + 5, y0 - 5), (x0 + 5, y0)], "#1c2c38")
        im, d = _new(130, 100)
        lumps = [(65 + 42 * math.cos(q), 62 - 42 * math.sin(q), 9, 7) for q in (.1, .5, .9, 1.3, 1.7, 2.1, 2.5, 2.9)] + [(22, 78, 7, 10), (108, 76, 7, 9), (24, 92, 6, 7)]
        leaves(d, lumps, ramp(self.LEAF), random.Random(9), (1.7, 2.9), .75)
        p.stamp(im, x - 65, y - 96, .9)

    def sky(self, t):
        rgb = self.star_field(self.grad("#081430", "#10284c", "#1c4c6c", "#3c8090", "#6cb0a8", bottom=112), t)
        rgb = disc(rgb, 216, 80, 21, "#f4fcf0", "#a8dcd8", .62, 5)
        for a, b, s in ((-7, -6, 5), (6, 3, 4), (-3, 9, 3), (9, -9, 2.4)):  # its seas
            q = np.sqrt((XX - 216 - a) ** 2 + (YY - 80 - b) ** 2)
            rgb = np.where((q < s)[..., None], arr("#cce4dc"), rgb)
        return clouds(rgb, t, 173, "#1c4460", "#8cc8c8", .58, 12, y1=60, cells=6, cy=8, amount=.5)

    def dyn(self, p, t):
        for x, y, s, ph in self.blooms:
            self.flower(p, x, y + .4 * sin(t + ph), s, .55 + .45 * sin(t + ph))

    def flower(self, p, x, y, s, g):
        """A nightbloom, face on: six white petals, blue in their shade, round a golden heart."""
        for q, col, e in ((1.0, "#7898dc", .35), (.84, mixc("#c4d8fc", "#ffffff", g), .55 + .25 * g)):
            q *= s
            for i in range(6):
                a = math.pi * (i / 3) + math.pi / 6
                u, v = math.cos(a), math.sin(a) * .86
                p.poly([(x, y), (x + (u * .55 - v * .30) * q, y + (v * .55 + u * .30) * q), (x + u * 1.12 * q, y + v * 1.12 * q), (x + (u * .55 + v * .30) * q, y + (v * .55 - u * .30) * q)], col, e)
        k = max(1, s * .24)
        p.ell(x - k, y - k, x + k, y + k, "#f0b030", .8); p.dot(x, y - 1, "#fff4b0", 1)

    def lights(self, t):
        return [(x, y, 14 + s * 3, 11 + s * 2.2, (.78, .90, 1.0), .52 * (.75 + .25 * sin(t + ph)), .03) for x, y, s, ph in self.blooms] + [(216, 88, 230, 90, (.62, .92, .94), .52, .03)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 174, "#8cd0cc", 106, 7, .42, 32)
        return rays(rgb, 216, 80, "#a0e0dc", .16, t, 1.7)

    def post(self, d, t):
        r = random.Random(17)
        for i in range(46):  # pollen rising from the blooms
            b, q = self.blooms[i % len(self.blooms)], (t + r.random()) % 1
            x, y = b[0] + r.uniform(-6, 6) + 5 * sin(q * 2 + i * .1), b[1] - q * 40
            if .06 < q < .9:
                d.point((x, y), fill=(255, 244, 190) if q < .5 else (150, 180, 160))
        if .15 < t < .85:  # an owl crossing before the moon
            e = (t - .15) / .7
            x, y = 104 + e * 224, 70 - 14 * math.sin(e * math.pi)
            moth(d, x, y, 10, sin(t * 4), (214, 230, 232), (250, 255, 250), (232, 240, 236))
            d.rectangle((x + 1, y - 2, x + 3, y), fill=(250, 255, 250)); d.point((x + 3, y - 1), fill=(40, 50, 60))
        fireflies(d, t, 16, (20, 90, 410, 142), "#e0ffe8", 64, (110, 170, 150))


# ================================================================== 18
class RiftCocoons(Scene):
    """The edge of the Astral Rift: the sky torn open, bare crystal trees hung with starry cocoons, islands adrift, star moths."""
    amb = (.48, .45, .72)
    bloom = .55
    SILK = ("#181c5c", "#2c3ca0", "#5068dc", "#a4b8ff")
    VEIN = ("#50f0e8", "#e8ffff")
    BARK = "14102c 28204c 443878 7060b0 b0a0f0"
    ISLES = ((62, 40, 46, 0.0), (150, 24, 24, .4), (330, 34, 34, .7), (404, 56, 26, .25), (108, 66, 18, .55))

    def build(self, p):
        r = self.rng
        self.add_stars(130, 100)
        ground(p, peaks(181, 104, ((40, 62, 60), (112, 78, 40), (300, 76, 44), (374, 58, 60), (430, 72, 40)), 4), "#1c1848", "#44388c", 181, lit=.05, rim="#8c78e8", haze=("#6c4cc0", .4))
        ground(p, ridge(182, 111, (9, 3), (34, 1.4)), "#1c1840", "#5c50a0", 182, "#a490f0", tex=(60, 5))
        self.cracks = []
        for k in range(11):  # light running out through the ground from under the tear
            x, y = 216 + (k - 5) * 7, 111
            pts = [(x, y)]
            for _ in range(6):
                x += (k - 5) * r.uniform(2.5, 6.5) + r.uniform(-5, 5); y += r.uniform(4, 8.5)
                pts.append((x, y))
            self.cracks.append(pts)
        grass(p, r, 230, 114, 150, ("#28245c", "#403884", "#6c60b8", "#8cd8e0"), (1, 4))
        for x, y, h in ((150, 118, 13), (158, 120, 19), (166, 119, 10), (270, 118, 16), (279, 120, 11), (18, 142, 26), (30, 145, 17), (408, 143, 28), (421, 146, 18), (120, 146, 14), (318, 147, 15)):  # crystals
            p.ell(x - h * .4, y - 1, x + h * .5, y + 2, "#141030")
            p.poly([(x - h * .22, y), (x - h * .18, y - h * .7), (x + 1, y - h), (x + h * .22, y - h * .6), (x + h * .24, y)], "#4838b0", .35)
            p.poly([(x - h * .22, y), (x - h * .18, y - h * .7), (x + 1, y - h), (x, y)], "#7c70f0", .45); p.line([(x + 1, y - h), (x, y - h * .4), (x, y)], "#a8f8f0", .85)
        self.hung = []  # x, bough, thread, length, phase
        for x, b, h, w, s in ((92, 124, 104, 11, 1), (344, 125, 108, 12, 2), (36, 138, 140, 17, 3), (398, 139, 142, 18, 4)):
            p.ell(x - w * 1.4, b - 3, x + w * 1.5, b + 4, "#120e28")
            self.tree(p, x, b, h, w, s)

    def tree(self, p, x, base, h, w, seed):
        """A bare tree gone to crystal; where its cocoons hang goes in self.hung."""
        rng, (im, d) = random.Random("rift%d" % seed), _new(h * 1.5, h + 4)
        m, y, bk = im.width // 2, im.height - 2, ramp(self.BARK)
        for a, b0, b1 in ((-.52, .42, .66), (.50, .48, .74), (-.36, .60, .92), (.32, .64, .96), (-.62, .34, .46), (.60, .38, .52)):
            a, b1 = a * rng.uniform(.88, 1.1), min(.97, b1 * rng.uniform(.95, 1.05))
            limb(d, m, y - b0 * h, m + a * h, y - b1 * h, w * .5, 1.4, bk, rng, h * .05)
            for q in (.55, .8):  # twigs
                xx, yy = m + a * h * q, y - (b0 + (b1 - b0) * q) * h
                limb(d, xx, yy, xx + a * h * .16, yy - h * .13, 2, 1, bk, rng)
            for q in (.45, .86):
                self.hung.append((x + a * h * q, base - (b0 + (b1 - b0) * q) * h + h * .03, h * rng.uniform(.05, .14), h * .13 * rng.uniform(.85, 1.2), rng.random()))
        limb(d, m, y, m + (seed % 2 * 2 - 1) * h * .03, y - h * .98, w, 2, bk, rng, h * .04)
        roots(d, m, y, w, bk, rng, 5, 1.4)
        p.stamp(rimmed(im, "#70e8f0", 1 if x < 216 else -1, 0, .5), x - m, base - im.height + 3, .9)

    def field(self, t):
        """How far inside the tear each pixel is: a ragged split, widest in the middle."""
        v = (YY - 56) / 52
        mid = 216 + 11 * lc.dsin(v * 3.1) + 5 * lc.dsin(v * 7 + 1)
        q = np.clip(1 - v * v, 0, 1)
        wid = 17 * np.sqrt(q) * (.92 + .08 * sin(t)) + 1.8 * lc.dsin(YY * .5 + TAU * t) * q
        return wid - np.abs(XX - mid), np.abs(v) < 1

    def sky(self, t):
        rgb = self.grad("#0a0820", "#181448", "#30247c", "#6040a4", "#8c58b8", bottom=112)
        n, m = flow(183, t, 26, 0, 6, 9, 4)[..., None], flow(184, t, -20, 0, 5, 10, 4)[..., None]
        rgb = rgb + arr("#7a30c0") * smooth(.46, .82, n) * .55 + arr("#1a90b0") * smooth(.50, .85, m) * .5
        rgb = self.star_field(rgb, t)
        f, ok = self.field(t)
        rgb = rgb + arr("#8a50ff") * (dexp(-np.clip(-f, 0, 99) / 16) * ok * (.72 + .12 * sin(t)))[..., None]
        k = np.clip(f / 17, 0, 1)[..., None]
        core = (arr("#30c8d8") * (1 - k) + arr("#f0ffff") * k) * (.70 + .5 * flow(185, t, 0, -40, 20, 6, 3)[..., None])
        rgb = np.where(((f > 0) & ok)[..., None], core, rgb)
        return np.where(((np.abs(f) < 1.2) & ok)[..., None], arr("#e0b8ff"), rgb)

    def dyn(self, p, t):
        for x, y, w, ph in self.ISLES:  # islands adrift
            y, s = y + 2.6 * sin(t + ph), 1 if x < 216 else -1
            p.poly([(x - w / 2, y), (x + w / 2, y), (x + w * .3, y + w * .18), (x + w * .1, y + w * .42), (x - w * .08, y + w * .3), (x - w * .34, y + w * .16)], "#30285c", 0, .8)
            p.poly([(x + s * w / 2, y), (x + s * w * .3, y + w * .18), (x + s * w * .1, y + w * .36), (x + s * w * .12, y)], "#6c5cb4", 0, .8)
            p.line([(x - w / 2, y), (x + w / 2, y)], "#bca8f8", 0, .8); p.line([(x - w * .4, y - 1), (x + w * .3, y - 1)], "#6cc8d0", 0, .8)
            p.poly([(x - 3, y - 1), (x, y - w * .26), (x + 3, y - 1)], "#50e8e0", .7, .8)
            for k in range(3):
                p.dot(x - 6 + k * 6, y + w * .45 + 3 + 2 * sin(t + ph + k * .3), "#8a7cd0", 0, .8)
        for k, pts in enumerate(self.cracks):
            q = .55 + .45 * sin(t * 2 - k * .11)
            p.line(pts, mixc("#3c3cb0", "#60f4ec", q), .5 + .5 * q)
        for i, (x, y, n, h, ph) in enumerate(self.hung):
            e = n * .14 * sin(t + ph) + .4 * sin(t * 2 + ph)
            p.line([(x, y - 2), (x + e, y + n)], "#a0b0f8", .4)
            cocoon(p, x + e, y + n, h, self.SILK, .30 + .15 * sin(t + ph), self.VEIN, i)

    def lights(self, t):
        return [(x, y + n + h / 2, 20 + h, 16 + h, (.42, .92, 1.0), .46 * (.75 + .25 * sin(t + ph)), .03) for x, y, n, h, ph in self.hung] + [(216, 90, 190, 80, (.58, .84, 1.0), .72 + .08 * sin(t), .05)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 186, "#8c78e8", 108, 7, .40, 32)
        return rays(rgb, 216, 56, "#80d8f0", .16, t, 2.4)

    def post(self, d, t):
        r = random.Random(23)
        for i in range(44):  # motes drawn up into the tear
            a, q = r.uniform(-1, 1), (t + r.random()) % 1
            x, y = 216 + a * 170 * (1 - q) * math.sqrt(1 - q) + 5 * sin(q * 2 + i * .1), 138 - q * 78
            if .05 < q < .95:
                d.point((x, y), fill=(170, 250, 250) if q > .4 else (130, 120, 230))
        for i, (x, y, s) in enumerate(((150, 92, 7), (286, 88, 7), (196, 118, 6), (250, 124, 6), (330, 106, 6), (112, 108, 6))):  # star moths
            a = t + i * .17
            moth(d, x + 18 * sin(a), y + 8 * sin(a * 2 + .1), s, sin(t * 12 + i * .3), (90, 120, 240) if i % 2 else (196, 130, 250), (190, 250, 255), (230, 250, 255))
