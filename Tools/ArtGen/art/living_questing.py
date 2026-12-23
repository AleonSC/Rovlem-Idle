"""Questing's guild hall in "living light" (mockups/questing-living, redrawn in mockups/questing-fancy): the quest board with its
notices, a stained-glass window onto mountains and a castle, a map table on a carpet, a shelf with a keepsake from each quest, a
hearth with a kettle, antlers and crossed swords, a hound asleep by the fire and a lantern on its chain. Drawn on Crafting's canvas
(living_crafting_kit.py) with the furniture of living_questing_props.py, lit per pixel by the window, the fire, the lantern, wall
lamps and candles, which throw shadows; dithered per channel (17 levels). Always day. 4 s loops, wide (480x270, the Daily hall's
size: the page has no work scene above it, so it is close to 16:9 and a wider room would crop at the sides) and tall for portrait
(144x256; the hearth is off to the right). backdrops.py writes them as "questing_living" (+ "_portrait"), played behind the Questing
page (QuestsPanel.Living). Where the page crops the top, it fades too ("fadetop", BackdropFx.cs).

Only + - * / sqrt floor on numpy arrays, so the art check matches on any CPU.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import living_crafting_props as P
from . import living_questing_props as Q
from .backdrop_styles import BAYER
from .living_crafting import feather
from .living_crafting_kit import TAU, Cv, lit, pick, ramp, vn

N, FPS, LEVELS = 48, 12, 17
FEATHER = 18  # px the edges fade over (living_crafting.feather)
WARM, FIRE, SUN = np.array((1.0, .72, .42)), np.array((1.0, .56, .26)), np.array((1.0, .94, .80))
AMB = np.array((.52, .47, .50))
FLAME = ramp("8a1c0c c43a10 ee6c18 fca032 ffd060 fff0a8 fffce4")


# ------------------------------------------------------------------------------------------------ out of the window

def mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def view(t, w, h):
    """Snowy peaks, a castle on its crag, woods, a river and the road there; clouds, flags, birds and something large circling."""
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    sky = ramp("3a78c8 5a9ade 88bcec b8dcf4 e6f2f4")
    k = np.clip(Y / (h * .70), 0, 1) * 4
    i = np.minimum(k.astype(int), 3)
    a = sky[i] + (sky[i + 1] - sky[i]) * (k - i)[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    span = w + 44
    for cx, cy, s in ((2, h * .17, 1.35), (40, h * .31, 1.0), (66, h * .09, .9), (22, h * .43, .7)):  # clouds, once round a loop
        cx = (cx + t * span) % span - 22
        lumps = ((-9, 1, 3.4), (-4, -2, 5), (2, -3, 5.4), (8, -.6, 4), (12, 1.4, 2.4))
        for px, py, r in lumps:
            r *= s
            d.ellipse((cx + px * s - r, cy + py * s - r + 1.6, cx + px * s + r, cy + py * s + r * .7 + 1.6), fill=(166, 192, 224))
        for px, py, r in lumps:
            r *= s
            d.ellipse((cx + px * s - r, cy + py * s - r, cx + px * s + r - 1, cy + py * s + r * .45), fill=(224, 236, 248))
        for px, py, r in lumps:
            r *= s * .72
            d.ellipse((cx + px * s - r - .8, cy + py * s - r - 1, cx + px * s + r - 1.4, cy + py * s + r * .1), fill=(255, 255, 255))

    def peaks(pts, light, dark, snow, line, seed):
        xs = [p[0] * w for p in pts]; ys = [p[1] * h for p in pts]
        for x in range(w):
            y = float(np.interp(x, xs, ys)) + (vn(x * .55, 0.0, seed) - .5) * 3.4
            j = max(q for q in range(len(xs)) if xs[q] <= x + .001)
            j = min(j, len(xs) - 2)
            down = ys[j + 1] > ys[j]
            for yy in range(max(0, int(y)), h):
                v = vn(x * .34 + (yy - y) * (.24 if down else -.24), yy * .16, seed + 2)
                c = dark if down else light
                c = mix(c, light if down else dark, .55 if v > .60 else 0)
                sn = yy < line * h + (v - .5) * 13 and v < .74
                if sn:
                    c = mix(snow, (150, 176, 214), .55 if down else .0)
                c = mix(c, (188, 212, 232), max(0, min(.72, (yy - line * h) / (h * .42))))
                d.point((x, yy), fill=c)
    peaks(((-.02, .60), (.16, .47), (.30, .59), (.50, .43), (.66, .56), (.82, .40), (1.02, .56)), (150, 172, 206), (112, 136, 178), (250, 252, 255), .55, 3)
    peaks(((-.02, .52), (.10, .42), (.34, .66), (.52, .60), (.74, .70), (1.02, .55)), (122, 140, 172), (78, 96, 136), (246, 250, 255), .55, 8)

    def hill(y0, amp, f, ph, cols, haze, tex):
        for x in range(w):
            y = y0 * h - amp * math.sin(x * f + ph) - amp * .4 * math.sin(x * f * 2.3 + ph * 2)
            for yy in range(int(y), h):
                v = (yy - y) / 8 + (vn(x * .4, yy * .8, 3) - .5) * tex
                d.point((x, yy), fill=mix(cols[0 if yy - y < 1 else 1 if v < .4 else 2 if v < 1 else 3], (180, 206, 224), haze))
    hill(.735, 2.0, .11, .6, ((140, 190, 120), (102, 162, 98), (82, 142, 88), (70, 126, 82)), .34, .8)
    # the castle on its crag
    cx, base = round(w * .74), round(h * .74)
    for j in range(13):
        ww = 9 + j * 1.0
        for x in range(int(cx - ww), int(cx + ww) + 1):
            v = vn(x * .5, j * .6, 5)
            d.point((x, base - 5 + j), fill=mix((168, 158, 150), (92, 92, 104), max(0, min(1, (x - cx) / ww * .5 + .45 + (v - .5) * .9))) if v > .30 + j * .03 else (96, 146, 84))

    def tower(x, top, bot, hw, roof=None):
        for yy in range(top, bot):
            for x_ in range(x - hw, x + hw + 1):
                u = (x_ - x) / (hw + .4)
                d.point((x_, yy), fill=(246, 234, 214) if u < -.35 else (214, 200, 184) if u < .35 else (152, 144, 148))
        if roof:
            for j in range(roof):
                r = (j + 1) / roof * (hw + 1.4)
                for x_ in range(int(x - r + .5), int(x + r + .5) + 1):
                    d.point((x_, top - roof + j), fill=(96, 136, 206) if x_ < x else (58, 88, 156) if x_ > x + r * .3 else (76, 112, 184))
        else:
            d.point([(x_, top - 1) for x_ in range(x - hw, x + hw + 1, 2)], fill=(226, 212, 194))
        for yy in range(top + 3, bot - 2, 6):
            d.point((x, yy), fill=(70, 62, 84)); d.point((x, yy + 1), fill=(70, 62, 84))
    tower(cx, base - 24, base - 4, 3, 9)
    tower(cx - 8, base - 16, base - 3, 2, 6); tower(cx + 8, base - 18, base - 3, 2, 7)
    for yy in range(base - 9, base - 2):
        for x_ in range(cx - 7, cx + 8):
            d.point((x_, yy), fill=(228, 216, 196) if x_ < cx - 1 else (186, 174, 166))
    d.point([(x_, base - 10) for x_ in range(cx - 7, cx + 8, 2)], fill=(232, 220, 200))
    d.rectangle((cx - 1, base - 6, cx + 1, base - 3), fill=(74, 52, 48))
    for x_, y_, ph in ((cx, base - 33, 0), (cx - 8, base - 22, .3), (cx + 8, base - 25, .6)):  # flags
        d.line((x_, y_ - 4, x_, y_), fill=(74, 66, 80))
        for j in range(1, 5):
            q = round(.8 * math.sin(TAU * (t * 4 - j * .16 + ph)))
            d.point((x_ + j, y_ - 4 + q), fill=(226, 60, 50)); d.point((x_ + j, y_ - 3 + q), fill=(178, 36, 40))
    hill(.815, 1.6, .13, 2.6, ((164, 210, 108), (118, 178, 82), (90, 150, 70), (74, 130, 64)), .14, .9)
    for j in range(int(h * .26)):  # the river, glinting
        yy = round(h * .78) + j
        q = j / (h * .26)
        mx = w * .30 + 9 * math.sin(q * 4.4) * (.4 + q); ww = .8 + q * 4.4
        for x_ in range(int(mx - ww), int(mx + ww) + 1):
            g = math.sin(x_ * 1.7 + j * 2.1 + TAU * t * 2)
            d.point((x_, yy), fill=(236, 248, 255) if g > .86 else (120, 184, 226) if g > -.3 else (86, 152, 206))
    r = random.Random(12)  # firs
    trees = sorted((r.uniform(.79, .97) * h, r.uniform(-.02, 1.02) * w) for _ in range(34))
    for y, x in trees:
        q = (y / h - .79) / .18
        mx = w * .30 + 9 * math.sin(max(0, (y / h - .78) / .26) * 4.4) * (.4 + q)
        if abs(x - mx) < 4 + q * 4 or abs(x - cx + (y - base) * .9) < 3:
            continue
        s = 4 + q * 7
        for j in range(int(s)):
            hw = (j % 3 + 1) * .55 + j * .30
            for x_ in range(int(x - hw), int(x + hw) + 1):
                d.point((x_, y - s + j), fill=mix((112, 168, 84) if x_ < x - hw * .3 else (52, 104, 66) if x_ <= x + hw * .4 else (32, 74, 58), (180, 206, 224), .20 * (1 - q)))
        d.point((x, y), fill=(74, 52, 40))
    for j in range(20):  # the road up to the gate
        q = j / 19
        x_, y_ = cx + 1 + 8 * math.sin(q * 3.4) + q * 4, base - 2 + q * (h * .26)
        d.line((x_ - q * 1.6, y_, x_ + .6 + q * 1.8, y_), fill=(226, 204, 158) if j % 4 else (196, 170, 124))
    for j in range(3):  # birds
        x, y = (t * span * 1 + 9 * j + 30) % span - 10, h * .36 + 3 * j + math.sin(TAU * t * 2 + j)
        f = 1 if math.sin(TAU * (t * 8 + j * .3)) > 0 else 0
        d.point([(x - 1, y - f), (x, y), (x + 1, y - f)], fill=(56, 66, 96))
    b = TAU * t  # the dragon, round the keep
    x, y, back = cx + 17 * math.cos(b), base - 33 + 5 * math.sin(b), math.sin(b) < 0
    if not (back and abs(x - cx) < 4 and y > base - 34):
        dr = -1 if math.sin(b) > 0 else 1
        f = math.sin(TAU * t * 6)
        c1, c2 = (46, 40, 66), (84, 70, 104)
        d.line((x - 5 * dr, y + 1, x + 2 * dr, y), fill=c1); d.point([(x + 3 * dr, y - 1), (x + 4 * dr, y - 1), (x - 6 * dr, y + 2)], fill=c1)
        for j in range(1, 6):
            yy = y - f * j * .8
            d.line((x - 1 * dr - j * .3 * dr, yy, x + (2 - j * .4) * dr, yy), fill=c2 if j % 2 else c1)
    return np.asarray(im).astype(float)


# ------------------------------------------------------------------------------------------------ the room

class Hall:
    def __init__(self, tall=False):
        self.tall = tall
        self.w, self.h = (144, 256) if tall else (480, 270)
        self.Y, self.X = np.mgrid[0:self.h, 0:self.w].astype(float)
        self.D = np.tile(BAYER - .5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        c = self.c = Cv(self.w, self.h)
        self.lamps, self.candles, self.cloths, self.sheets, self.glow = [], [], [], [], []
        self.mouth = None
        (self._tall if tall else self._wide)(c)
        self._ready()
        r = random.Random(5)
        self.motes = [(r.uniform(-1.2, 1.2), r.random(), r.random(), r.random()) for _ in range(120 if not tall else 60)]
        self.sparks = [(r.uniform(-1, 1), r.random(), r.random()) for _ in range(20)]

    # ------------------------------------------------------------ the still parts, back to front
    def _wide(self, c):
        self.fl, self.win, self.lean = 238, (190, 70, 244, 160), 66
        fl = self.fl
        Q.plaster(c, fl, 214, 3, ((36, 56, 12, 7),))
        P.floor(c, fl, 236, 150, 9)
        for x, s in ((9, 1), (173, 2), (336, 3), (471, 4)):
            Q.post(c, x, 13, 20, 213, s)
        for a, b in ((16, 44), (166, 138), (180, 208), (330, 304), (343, 362), (464, 448)):
            Q.brace(c, a, 62, b, 22, a)
        Q.beam(c, 20, ((9, 13), (173, 13), (336, 13), (471, 13)))
        # over the board: the guild's arms
        Q.sword(c, 68, 74 - 20, 112, 26, 7, 3, 9); Q.sword(c, 114, 74 - 20, 70, 26, 7, 3, 9)
        Q.shield(c, 91, 26, 24, 30, P.BLUE, Q.RED, 11)
        self.cloths += [(48, 28, 15, 26, P.RED, .10, "swords", 1.6), (134, 28, 15, 26, P.GREEN, .45, "swords", 1.6)]
        Q.board(c, 27, 84, 155, 184)
        self._sheets(27, 84, [(6, 7, 20, 27, "ogre"), (31, 5, 17, 21, "hen"), (53, 8, 22, 17, "map"), (80, 5, 17, 25, "seal"), (103, 8, 19, 26, "wolf"),
                              (7, 40, 17, 20, "lamp"), (28, 31, 21, 28, "seal"), (54, 30, 18, 23, "text"), (77, 36, 21, 26, "skull"), (104, 40, 18, 20, "star"),
                              (5, 66, 22, 18, "map"), (31, 65, 17, 26, "text"), (53, 59, 19, 26, "crown"), (77, 68, 20, 21, "text"), (102, 65, 18, 25, "tear")])
        self._window(c)
        self.lamp0, self.chain = (290, 20), 66
        self.cloths += [(263, 30, 21, 62, P.BLUE, .20, "star", 3.0), (317, 30, 21, 62, P.RED, .62, "star", 3.0)]
        Q.shelf(c, 262, 326, 153)
        self.keep = (262, 326, 153)
        self.lamps += [Q.wall_lamp(c, 173, 104), Q.wall_lamp(c, 10, 104)]
        # the hearth
        a, b, crown = Q.hearth(c, 352, 460, 164, fl, 21)
        self.mouth = (a, b, crown)
        m = (a + b) // 2
        Q.stag(c, m, 84, 1.0)
        Q.sword(c, m - 32, 158, m + 30, 122, 11, 3, 9); Q.sword(c, m + 32, 158, m - 30, 122, 11, 3, 9)
        Q.shield(c, m, 125, 22, 28, P.RED, Q.LINEN, 15)
        P.candle(c, 358, 163, 9, 5); P.candle(c, 367, 163, 6, 4); P.candle(c, 452, 163, 8, 5)
        self.candles += [(358, 152), (367, 155), (452, 153)]
        Q.tankard(c, 440, 163, 9, 4)
        Q.grate(c, m, fl, 34)
        # kit under the board
        Q.round_shield(c, 34, 236, 17); Q.pack(c, 66, 241)
        Q.crate(c, 116, 241); Q.coins(c, 129, 222)
        self.staff = Q.arms_barrel(c, 100, 244)
        # the table
        Q.carpet(c, 226, 246, 262, 92, 104)
        tx0, tx1, ty = self.table = 180, 326, 200
        Q.table(c, tx0, tx1, ty, 243)
        P.trunk(c, 272, 243, 32, 19)
        Q.chart(c, 208, 280, ty)
        Q.scrolls(c, 206, 245)
        Q.dagger(c, 243, ty + 5); Q.quill(c, 190, ty + 5); Q.compass(c, 292, ty + 6)
        Q.tankard(c, 307, ty + 4, 12, 4.4); P.candle(c, 320, ty + 5, 9, 4)
        self.candles += [(320, ty - 6)]
        Q.logs(c, 452, 252)
        Q.mat(c, 366, 256, 40, 6)
        self.dog = (334, 256)

    def _tall(self, c):
        self.fl, self.win, self.lean = 224, (99, 42, 133, 106), -14
        fl = self.fl
        Q.plaster(c, fl, 204, 3, ((20, 160, 10, 9), (92, 128, 5, 10)))
        P.floor(c, fl, 72, 140, 9)
        for x, s in ((3, 1), (141, 4)):
            Q.post(c, x, 11, 16, 203, s)
        Q.brace(c, 8, 42, 26, 18, 3); Q.brace(c, 136, 38, 120, 18, 4)
        Q.beam(c, 16, ((3, 11), (141, 11)))
        Q.board(c, 14, 52, 82, 130)
        self._sheets(14, 52, [(3, 5, 18, 25, "ogre"), (24, 4, 17, 21, "hen"), (45, 6, 18, 25, "seal"), (4, 35, 17, 19, "lamp"), (25, 29, 18, 24, "seal"), (47, 35, 17, 20, "star"),
                              (3, 58, 19, 17, "map"), (26, 56, 16, 20, "text"), (46, 58, 18, 19, "text")], ((0, 1), (1, 5), (5, 4), (4, 3)))
        self._window(c)
        self.lamp0, self.chain = (26, 141), 5
        c.tube([(12, 139), (19, 137), (28, 138), (29, 141)], 2.2, P.IRON, 13, .56, .7); c.tube([(12, 150), (22, 139)], 1.6, P.IRON, 12, .5, .6)
        c.box(10, 134, 13, 154, P.IRON, 12, .46, None, 0, 0, .3, .7)
        Q.shelf(c, 43, 97, 165); self.keep = (43, 97, 165)
        tx0, tx1, ty = self.table = 12, 132, 193
        Q.carpet(c, 72, 230, 246, 52, 62)
        Q.table(c, tx0, tx1, ty, 229)
        Q.chart(c, 34, 92, ty)
        Q.scrolls(c, 33, 231)
        Q.dagger(c, 64, ty + 5, 20); Q.quill(c, 20, ty + 5); Q.compass(c, 100, ty + 6); Q.tankard(c, 111, ty + 4, 11, 4); P.candle(c, 124, ty + 5, 9, 4)
        self.candles += [(124, ty - 6)]
        Q.mat(c, 100, 246, 38, 6)
        self.dog = (70, 246)

    def _sheets(self, x0, y0, rows, links=((0, 1), (1, 7), (7, 9), (7, 6), (6, 5), (12, 7))):
        r = random.Random(8)
        pins = (Q.RED, Q.BRASS, Q.BLUE, Q.GREEN)
        for i, (x, y, w, h, k) in enumerate(rows):
            tilt = r.choice((-.05, 0, 0, .05, .08, -.08))
            paper = Q.AGED if k in ("ogre", "wolf", "skull", "map") else r.choice((Q.PAPER, Q.PAPER, Q.AGED))
            self.sheets.append((x0 + x, y0 + y, w, h, k, pins[i % 4], r.random(), paper, tilt))
        at = lambda i: (self.sheets[i][0] + self.sheets[i][2] / 2, self.sheets[i][1] + 1.5)
        self.links = [(at(a), at(b)) for a, b in links]

    # ------------------------------------------------------------ the window
    def arch(self, X, Y, g=0.0):
        x0, y0, x1, y1 = self.win
        m, r = (x0 + x1) / 2, (x1 - x0) / 2 + .5
        return (np.abs(X - m) <= r + g) & (Y <= y1) & ((Y >= y0 + r) | ((X - m) ** 2 + (Y - y0 - r) ** 2 <= (r + g) ** 2))

    def _window(self, c):
        x0, y0, x1, y1 = self.win
        m, r = (x0 + x1) / 2, (x1 - x0) / 2 + .5
        sl, X, Y = c.reg(x0 - 9, y0 - 10, x1 + 9, y1 + 1)
        ring = self.arch(X, Y, 8) & ~self.arch(X, Y)
        up = Y < y0 + r
        # voussoirs round the head, quoins down the sides
        dx, dy = X - m, Y - y0 - r
        dd = np.sqrt(dx * dx + dy * dy) + 1e-6
        k = dx / dd  # -1..1 across the arch: near enough even stones without a sine
        seg = np.floor((k * (1 + .28 * k * k) / 1.28) * 4.5 + .5); f = ((k * (1 + .28 * k * k) / 1.28) * 4.5 + .5) % 1
        t = np.where(up, .58 + ((seg * 5) % 3 - 1) * .06 - .36 * ((f < .08)), .58 + (np.floor((Y - y0) / 9) % 3 - 1) * .06 - .36 * ((Y - y0) % 9 < 1))
        t = t + (vn(X * .6, Y * .6, 4) - .5) * .24
        n = np.stack([np.where(up, dx / dd, np.sign(dx)) * .30, np.where(up, dy / dd, 0) * .30, np.ones(X.shape)], -1)
        lip = ring & (self.arch(X, Y, 1.6))
        n[lip] = np.stack([-np.sign(dx) * .7, np.where(up, .5, 0), np.ones(X.shape) * .6], -1)[lip]
        t = np.where(lip, t - .20, t)
        n /= np.sqrt((n * n).sum(-1, keepdims=True))
        c.put(sl, ring, pick(Q.STONE, t), n, 9, .2)
        c.poly([(m - 6, y0 - 13), (m + 6, y0 - 13), (m + 4, y0 + 1), (m - 4, y0 + 1)], Q.STONE, 12, .70, "x", .2, 2, .32, .2)
        Q.star(c, round(m), y0 - 7, 3, 13)
        self.glass = np.zeros((self.h, self.w), bool)
        self.glass[sl] = self.arch(X, Y)
        P.sill(c, x0 - 11, x1 + 11, y1 + 3)
        if not self.tall:  # flowers and a book on it
            P.flowerpot(c, x0 + 2, y1 + 3)

    def _lead(self, c):
        """The stained head with the guild's star, the mullion, the bars and the leads: over the view."""
        x0, y0, x1, y1 = self.win
        m, r = (x0 + x1) / 2, (x1 - x0) / 2 + .5
        sl, X, Y = c.reg(x0, y0, x1, y1)
        g = self.glass[sl]
        spring = y0 + r
        dx, dy = X - m, Y - spring
        dd = np.sqrt(dx * dx + dy * dy)
        head = g & (Y < spring - 1)
        s4 = np.sqrt(np.abs(dx) / (r * .60)) + np.sqrt(np.abs(dy + r * .44) / (r * .44))
        cols = {"blue": ((34, 66, 168), (70, 120, 226)), "gold": ((236, 160, 40), (255, 226, 120)), "red": ((168, 30, 44), (232, 76, 66)), "green": ((40, 128, 84), (96, 198, 120))}
        k = dx / (dd + 1e-6)
        seg = np.floor((k * (1 + .28 * k * k) / 1.28 + 1) * 5)
        tone = .5 + (vn(X * .35, Y * .35, 9) - .5) * 1.1
        a = np.zeros(X.shape + (3,))
        for nm, mask in (("blue", head), ("red", head & (dd > r * .78) & (seg % 2 == 0)), ("green", head & (dd > r * .78) & (seg % 2 == 1)), ("gold", head & (s4 <= 1))):
            lo, hi = (np.array(v, float) for v in cols[nm])
            a = np.where(mask[..., None], lo + (hi - lo) * np.clip(tone, 0, 1)[..., None], a)
        c.a[sl][head] = a[head]
        leadl = head & ((np.abs(dd - r * .78) < .7) | ((dd > r * .78) & (np.abs((k * (1 + .28 * k * k) / 1.28 + 1) * 5 % 1 - .0) < .14)) | ((s4 > 1) & (s4 < 1.10)))
        dia = g & ~head & ((np.abs((X - m + (Y - spring) * .62) % 11 - 5.5) > 5.0) | (np.abs((X - m - (Y - spring) * .62) % 11 - 5.5) > 5.0))
        c.a[sl][dia] = c.a[sl][dia] * .62 + np.array((40, 44, 60)) * .20
        c.a[sl][leadl] = (26, 24, 34); c.e[sl][leadl] = 0; c.z[sl][leadl] = 4
        x_ = round(m)
        c.box(x_ - 2, int(spring), x_ + 1, y1, P.OAK, 7, .46, None, 0, 0, .34)
        c.box(x0, int(spring) - 1, x1, int(spring) + 1, P.OAK, 8, .46, None, 0, 0, .34)
        y_ = int(spring + (y1 - spring) * .52)
        c.box(x0, y_, x1, y_ + 1, P.OAK, 6, .44, None, 0, 0, .30)
        out = ~g
        for b in "anzeg":
            getattr(c, b)[sl][out] = getattr(self.c, b)[sl][out]

    # ------------------------------------------------------------ what moves
    def dyn(self, c, t):
        for x, y, w, h, r, ph, crest, amp in self.cloths:
            Q.cloth(c, x, y, w, h, r, t, ph, Q.GOLD, crest, amp)
        for x, y, w, h, k, pin, ph, paper, tilt in self.sheets:
            Q.notice(c, x, y, w, h, k, pin, t, ph, paper, tilt)
        for a, b in self.links:
            Q.twine(c, (a, b), t)
        self.glow = Q.keepsakes(c, *self.keep, t)
        if self.mouth:
            a, b, _ = self.mouth
            self.spout = Q.kettle(c, (a + b) // 2 - 3, 196, t)
        Q.hound(c, *self.dog, t)
        self.zshade = c.z.copy()  # the lantern throws no shadow of its own
        return P.lantern(c, *self.lamp0, (.085 if self.chain > 20 else .16) * math.sin(TAU * t), self.chain)

    def fire(self, t):
        """How hot each pixel of the hearth's mouth is, 0..1, and the box it fills."""
        a, b, crown = self.mouth
        m, fy = (a + b) / 2, self.fl - 4
        sl = (slice(crown, self.fl), slice(a, b + 1))
        X, Y = self.X[sl], self.Y[sl]
        f = np.zeros(X.shape)
        for x, w, h, n, ph in ((-20, 6, 24, 3, .1), (-12, 8, 35, 2, .55), (-2, 9.6, 41, 3, .8), (8, 8.6, 39, 2, .25), (18, 6.6, 27, 4, .4), (-6, 6, 31, 4, .0), (4, 6, 34, 5, .6), (13, 5, 30, 3, .9)):
            hh = h * (.80 + .20 * math.sin(TAU * (n * t + ph)) + .06 * math.sin(TAU * (7 * t + ph * 3)))
            u = (fy + 2 - Y) / hh
            belly = np.clip(1 - u, 0, 1) * (.72 + 1.5 * np.clip(u, 0, 1) * np.clip(1 - u, 0, 1))
            off = (2.6 * Q.wave(2 * t - u * .9 + ph) + 1.4 * Q.wave(5 * t - u * 1.7 + ph * 2)) * np.clip(u, 0, 1)
            q = 1 - np.abs(X - m - x - off) / np.maximum(w * belly, .01)
            q = np.sqrt(np.clip(q, 0, 1))
            f = np.maximum(f, np.where((u > -.06) & (u < 1), q * (.45 + .55 * q) * (1 - .52 * np.clip(u, 0, 1)), 0))
        for k in range(7):  # tongues that tear off
            p = (t * 3 + k / 7) % 1
            x, y, s = m + (k * 13 % 29) - 14 + 3 * math.sin(TAU * (p + k * .3)), fy - 20 - p * 22, 2.6 * (1 - p)
            q = 1 - np.sqrt(((X - x) / max(s * .8, .4)) ** 2 + ((Y - y) / max(s * 1.6, .6)) ** 2)
            f = np.maximum(f, np.clip(q, 0, 1) * (.6 - .3 * p))
        return sl, f

    # ------------------------------------------------------------ light
    def beams(self):
        """How much of the window's light hangs in the air, and where its panes land on the floor."""
        x0, y0, x1, y1 = self.win
        X, Y, fl = self.X, self.Y, self.fl
        w, h, bot = x1 - x0 + 1, y1 - y0 + 1, fl + 13
        air, land = np.zeros(X.shape), np.zeros(X.shape)
        top = y0 + h * .28
        for a, b in ((.02, .48), (.52, .98)):
            k = np.clip((Y - top) / (bot - top), 0, 1)
            wide = 1 + .40 * k
            mid = (x0 + x1) / 2 + self.lean * k
            lo, hi = mid + (a - .5) * w * wide, mid + (b - .5) * w * wide
            e = np.clip(np.minimum(X - lo, hi - X) / (2 + 4 * k), 0, 1)
            air = np.maximum(air, e * (Y > top) * (1 - .45 * k) * np.clip((bot - Y) / 12, 0, 1))
            for p, q in ((0, .42), (.54, 1)):
                ya, yb = fl + 3 + p * 22, fl + 3 + q * 22
                mm = (x0 + x1) / 2 + self.lean * (1 + (Y - fl - 13) * .016)
                ww = w * (1.30 + (Y - fl - 13) * .020)
                ex = np.clip(np.minimum(X - mm - (a - .5) * ww, mm + (b - .5) * ww - X) / 2, 0, 1)
                land = np.maximum(land, ex * np.clip(np.minimum(Y - ya, yb - Y) / 1.5 + .5, 0, 1))
        return air, land

    def _ready(self):
        c = self.c
        x0, y0, x1, y1 = self.win
        self.front = np.zeros((self.h, self.w), bool)  # what stands on the sill, over the glass
        self.front[self.glass] = c.z[self.glass] > 13
        z = Image.fromarray(np.clip((c.z + 8) * 3.4, 0, 255).astype(np.uint8))
        near = np.asarray(z.filter(ImageFilter.GaussianBlur(3))).astype(float) / 3.4 - 8
        far = np.asarray(z.filter(ImageFilter.GaussianBlur(10))).astype(float) / 3.4 - 8
        self.ao = np.clip(1 - np.clip(near - c.z, 0, 14) * .040 - np.clip(far - c.z, 0, 20) * .018, .32, 1)
        fl = self.fl
        floor = (self.Y >= fl) & (c.n[..., 1] < -.5)
        self.ao = np.where(floor, np.clip(.60 + (self.Y - fl) * .035, 0, 1), self.ao)
        dx, dy = (self.X - self.w / 2) / (self.w / 2), (self.Y - self.h / 2) / (self.h / 2)
        self.vig = 1 - np.clip(np.sqrt(dx * dx * .8 + dy * dy * .5) - .60, 0, 1) * .42
        self.zwin = c.z.copy()
        self.zwin[max(0, y0 - 14):y1 + 26, x0 - 13:x1 + 14] = 0
        self.air, self.land = self.beams()
        self.floor = floor

    def frame(self, i):
        t = i / N
        c = self.c.copy()
        x0, y0, x1, y1 = self.win
        g = self.glass
        v = view(t, x1 - x0 + 1, y1 - y0 + 1)
        full = np.zeros_like(c.a); full[y0:y1 + 1, x0:x1 + 1] = v
        keep = self.front
        q = g & ~keep
        c.a[q] = full[q]; c.n[q] = (0, 0, 1); c.z[q] = 0; c.g[q] = 0; c.e[q] = 1
        self._lead(c)
        for k in "anzeg":
            getattr(c, k)[keep] = getattr(self.c, k)[keep]
        view_px = g & (c.e == 1) & ~keep
        lx, ly = self.dyn(c, t)
        X, Y, fl = self.X, self.Y, self.fl
        if self.mouth:
            sl, heat = self.fire(t)
            iron = c.z[sl] > 6.5  # the kettle and the dogs stand before it
            on = (heat > .10 + .5 * np.clip((Y[sl] - fl + 12) / 9, 0, 1)) & ~iron
            c.a[sl][on] = pick(FLAME, np.clip(heat * 1.16 - .06, 0, 1))[on]; c.e[sl][on] = 1; c.z[sl][on] = 1
        up = np.clip(.80 - .28 * c.n[..., 1] + .10 * c.n[..., 2], 0, 1.3)[..., None]
        L = np.zeros((self.h, self.w, 3)) + AMB * up * self.ao[..., None]
        shine = np.zeros_like(L)

        def lamp(*a, zmap=None, **k):
            r = lit(c, X, Y, L, *a, zmap=self.zshade if zmap is None else zmap, **k)
            if r:
                shine[r[0]] += r[1]
        air, land = self.air, self.land
        br = 1 + .05 * math.sin(TAU * t)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        S = 1.35 if not self.tall else 1.0  # the wide room is the bigger one
        lamp(cx + self.lean * .25, cy + 8, 60, SUN, .78, 150 * S, 120 * S, wrap=.22, shadow=.5, zmap=self.zwin)
        L += (land * br * np.where(self.floor, np.where(c.z == self.c.z, 1.35, .30), 0))[..., None] * SUN  # less on what lies on the floor
        L += (air * .34 * br)[..., None] * SUN
        f = 1 + .05 * math.sin(TAU * t * 3) + .035 * math.sin(TAU * (t * 7 + .3))
        lamp(lx, ly, 34, WARM, (.92 if not self.tall else .85) * f, 130 * S, 112 * S, wrap=.18, shadow=.78)
        for j, (kx, ky) in enumerate(self.lamps):
            f = 1 + .10 * math.sin(TAU * (t * 3 + j * .5)) + .05 * math.sin(TAU * (t * 7 + j * .3))
            lamp(kx, ky, 36, WARM, 1.30 * f, 128, 116, wrap=.2, shadow=.72)
        for j, (kx, ky) in enumerate(self.candles):
            f = 1 + .12 * math.sin(TAU * (t * 3 + j * .4)) + .06 * math.sin(TAU * (t * 8 + j * .7))
            lamp(kx, ky, 34, WARM, .62 * f, 54, 46, wrap=.2, shadow=.7, steps=(1, 2, 3, 5, 8, 12, 17))
        for x, y, col, k in self.glow:
            lamp(x, y, 24, col, k * .9, 26, 24, wrap=.3, shadow=0)
        if not self.tall:
            lamp(self.staff[0], self.staff[1], 26, (.30, .85, 1.0), .75 + .15 * math.sin(TAU * t), 34, 34, wrap=.3, shadow=0)
        f = 1 + .07 * math.sin(TAU * t * 3) + .05 * math.sin(TAU * (t * 7 + .2)) + .03 * math.sin(TAU * (t * 11 + .6))
        if self.mouth:
            m = (self.mouth[0] + self.mouth[1]) / 2 + 2 * math.sin(TAU * (t * 3 + .1))
            lamp(m, fl - 14, 58, FIRE, 1.55 * f, 190, 150, wrap=.22, shadow=.62)
            lamp(m, fl - 10, 30, FIRE, .95 * f, 70, 40, wrap=.45, shadow=0)
        else:  # the hearth is off to the right: its glow comes in low
            lamp(self.w + 14, fl - 8, 48, FIRE, 1.5 * f, 130, 120, wrap=.22, shadow=.65)
        e = c.e[..., None]
        rgb = c.a * L * (1 - e) + c.a * e * np.where(view_px[..., None], .98, 1.06) + shine * (1 - e)
        src = c.a * e * np.where(view_px, .30, 1.0)[..., None]
        si = Image.fromarray(np.clip(src, 0, 255).astype(np.uint8))
        for r, k in ((2, .30), (8, .55)):
            rgb += np.asarray(si.filter(ImageFilter.GaussianBlur(r))).astype(float) * k * (1 - e * .8)
        for x, y, rx, k in [(lx, ly, 50, 48)] + [(x, y, 34, 34) for x, y in self.lamps]:
            q = np.clip(1 - np.sqrt(((X - x) / rx) ** 2 + ((Y - y) / (rx * .9)) ** 2), 0, 1)
            rgb += (q * q * q * k)[..., None] * WARM
        dusty = .72 + .56 * vn(X * .045 - Y * .02, Y * .03, 6)
        a = air * dusty * br * 56
        rgb += (a * np.where(view_px, .22, 1))[..., None] * SUN
        rgb *= self.vig[..., None]
        rgb = np.clip(rgb, 0, 255)
        rgb = rgb + (rgb.mean(-1, keepdims=True) - rgb) * -.10
        out = Image.fromarray((np.clip(np.floor(np.clip(rgb, 0, 255) / 255 * LEVELS + self.D + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(out, t, lx, ly)
        return feather(out)

    # ------------------------------------------------------------ on top, undithered
    def flame(self, d, x, y, t, ph):
        f, b = math.sin(TAU * (t * 3 + ph)), math.sin(TAU * (t * 8 + ph))
        o = 1 if f > .6 else -1 if f < -.75 else 0
        x, y = round(x), round(y)
        d.line((x, y + 1, x, y - 1), fill=(255, 244, 196))
        d.point([(x - 1, y), (x + 1, y)], fill=(255, 190, 84)); d.point((x, y + 1), fill=(120, 150, 240))
        d.point((x + (o if b > 0 else 0), y - 2), fill=(255, 206, 104))
        if f > -.3:
            d.point((x + o, y - 3), fill=(255, 146, 54))

    def post(self, out, t, lx, ly):
        d = ImageDraw.Draw(out, "RGBA")
        x0, y0, x1, y1 = self.win
        bot = self.fl + 10
        for u, v, ph, s in self.motes:
            y = y1 + ((v + t * (1 if s < .5 else -1)) % 1) * (bot - y1)
            k = (y - y0) / (bot - y0)
            x = (x0 + x1) / 2 + self.lean * k + u * (x1 - x0) * .5 * (1 + .4 * k) + 5 * math.sin(TAU * (t + ph))
            if 0 <= x < self.w and 0 <= y < self.h and self.air[int(y), int(x)] > .25:
                tw = .5 + .5 * math.sin(TAU * (t * 2 + ph))
                if tw > .35:
                    d.point((x, y), fill=(255, 246, 214, int(90 + 150 * tw)))
        for j, (x, y) in enumerate(self.candles):
            self.flame(d, x, y, t, j * .4)
        for j, (x, y) in enumerate(self.lamps):
            self.flame(d, x, y, t, .2 + j * .5)
        f = 1 if math.sin(TAU * t * 3) > .5 else 0
        d.ellipse((lx - 2, ly - 2, lx + 2, ly + 3), fill=(255, 250, 222)); d.line((lx, ly - 4 - f, lx, ly), fill=(255, 255, 240)); d.point((lx + f, ly - 5 - f), fill=(255, 236, 170))
        d.point([(lx - 1, ly + 4), (lx, ly + 4), (lx + 1, ly + 4)], fill=(220, 120, 40))
        if self.mouth:
            m = (self.mouth[0] + self.mouth[1]) / 2
            for u, v, ph in self.sparks:
                p = (v + t * 2) % 1
                x, y = m + u * 20 * (1 - p * .4) + 4 * math.sin(TAU * (p * 1.4 + ph)), self.fl - 14 - p * 40
                if y > self.mouth[2] + 2 and math.sin(TAU * (p * 3 + ph)) > -.4:
                    d.point((x, y), fill=(255, int(220 - 90 * p), int(130 - 90 * p), int(255 * (1 - p * .7))))
            for j in range(5):  # the kettle's steam
                p = (t * 1 + j / 5) % 1
                r = .8 + p * 2.2
                x, y = self.spout[0] + 2 * math.sin(TAU * (p + j * .2)), self.spout[1] - p * 15
                d.ellipse((x - r, y - r, x + r, y + r), fill=(226, 218, 214, int(70 * (1 - p))))
        else:  # sparks drifting in from the fire
            for u, v, ph in self.sparks[:7]:
                p = (v + t) % 1
                x, y = self.w - 4 - p * 26 + 3 * math.sin(TAU * (p * 2 + ph)), self.fl - 6 - p * 46 + u * 8
                d.point((x, y), fill=(255, int(210 - 90 * p), 90, int(230 * (1 - p))))
        if .56 < t < .92:  # the hound's dream
            p = (t - .56) / .36
            for j, z in enumerate((0, .30, .60)):
                q = p * 1.6 - z
                if 0 < q < 1:
                    x, y = self.dog[0] + 4 - q * 5 + j * 1.5, self.dog[1] - 18 - q * 14
                    s = 2 if q < .5 else 3
                    a = int(230 * min(1, (1 - q) * 2.2, q * 6))
                    d.line((x, y, x + s, y), fill=(236, 226, 206, a)); d.line((x + s, y, x, y + s), fill=(236, 226, 206, a)); d.line((x, y + s, x + s, y + s), fill=(236, 226, 206, a))
        for (x, y), ph in self.glints:
            k = (t * 2 + ph) % 1
            if k < .16:
                d.point((x, y), fill=(255, 255, 255))
                if .04 < k < .12:
                    d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=(236, 236, 230, 200))

    @property
    def glints(self):
        if self.tall:
            return [((58, 158), .1), ((64, 182), .45), ((100, 186), .7)]
        return [((104, 31), .1), ((266, 146), .42), ((246, 190), .7), ((405, 137), .3), ((423, 131), .85), ((290, 193), .55), ((84, 184), .2)]


def frames(tall=False):
    hall = Hall(tall)
    return [hall.frame(i) for i in range(N)]


def specs(draw):
    """Yields (spec name, its BackdropFx spec, frames). The wide loop is cut in two side by side, as living_daily.py's.
    draw: jobs.ahead's."""
    for tall in (False, True):
        f = draw(frames, tall)
        w, h = f[0].size
        half = w // 2
        loops = [("living_questing_tall", 0, 0, FPS, f)] if tall else [
            ("living_questing_%d" % k, x, 0, FPS, [g.crop((x, 0, x + half, h)) for g in f]) for k, x in enumerate((0, half))]
        yield "questing_living" + ("_portrait" if tall else ""), {"scene_w": w, "scene_h": h, "fade_top": FEATHER, "loops": loops}, f
