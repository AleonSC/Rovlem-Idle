"""The laboratory (placeholder art): a stone powder-house with its back to the hill. room() paints the scene's strip (480 x 72, shown at 3x),
the picture behind the cards (432 x 150) and the phone's (144 x 256); bench() is what you and the crew work at."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

STONE, WOOD, DARK, FLOOR = (104, 116, 124), (142, 98, 62), (84, 56, 40), (112, 100, 92)
COPPER, IRON, CLAY, CYAN = (200, 112, 60), (86, 92, 106), (180, 100, 62), (70, 208, 220)
JARS = [(70, 208, 220), (240, 184, 60), (140, 200, 60), (192, 80, 184), (240, 116, 40), (228, 232, 240), (92, 116, 224), (200, 60, 70)]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


class Lab:
    def __init__(self, w, h, g, seed=4):
        self.w, self.h, self.g = w, h, g
        self.im = Image.new("RGB", (w, h))
        self.d = ImageDraw.Draw(self.im)
        self.r = random.Random(seed)
        self.glow = []  # (x, y, radius, colour, strength)

    def box(self, x0, y0, x1, y1, c, top=1.22, side=.72):
        d = self.d
        d.rectangle((x0, y0, x1, y1), fill=c)
        d.line((x0, y0, x1, y0), fill=shade(c, top))
        d.line((x1, y0, x1, y1), fill=shade(c, side))
        d.line((x0, y1, x1, y1), fill=shade(c, side))

    # ---- the shell
    def wall(self, bw=13, bh=6):
        d, r = self.d, self.r
        d.rectangle((0, 0, self.w, self.g), fill=shade(STONE, .62))
        for j, y in enumerate(range(0, self.g, bh)):
            for x in range(-(j % 2) * bw // 2, self.w, bw):
                q = r.randint(-1, 1)
                c = shade(STONE, r.uniform(.84, 1.06))
                if r.random() < .12:
                    c = shade((126, 116, 104), r.uniform(.86, 1))
                d.rectangle((x, y, x + bw - 2 + q, min(self.g, y + bh - 2)), fill=c)
                d.line((x, y, x + bw - 2 + q, y), fill=shade(c, 1.13))
                if r.random() < .18:
                    d.point((x + r.randint(2, bw - 3), y + r.randint(1, 3)), fill=shade(c, .74))

    def floor(self):
        d, r, g = self.d, self.r, self.g
        d.rectangle((0, g, self.w, self.h), fill=shade(FLOOR, .62))
        y, h, w, i = g, 3, 15, 0
        while y < self.h:
            for x in range(-(i % 2) * w // 2, self.w, w):
                c = shade(FLOOR, r.uniform(.86, 1.06))
                d.rectangle((x, y, x + w - 2, y + h - 1), fill=c)
                d.line((x, y, x + w - 2, y), fill=shade(c, 1.14))
            y, h, w, i = y + h + 1, h + 1, w + 6, i + 1
        d.line((0, g, self.w, g), fill=shade(FLOOR, .45))

    def beams(self, xs, y=0, t=5):
        for x in xs:
            self.box(x, y, x + t, self.g, WOOD, 1.1)
            for q in range(y + 4, self.g, 9):
                self.d.line((x + 2, q, x + 2, q + 4), fill=shade(WOOD, .82))
        self.box(0, y, self.w, y + t, shade(WOOD, .94))

    # ---- things
    def window(self, x, y, w, h):
        d = self.d
        d.rectangle((x - 3, y - 3, x + w + 3, y + h + 3), fill=shade(STONE, 1.22))
        d.rectangle((x - 3, y + h + 1, x + w + 3, y + h + 3), fill=shade(STONE, .8))
        for q in range(h):
            k = q / h
            d.line((x, y + q, x + w, y + q), fill=(int(120 + 90 * k), int(188 + 40 * k), int(232 + 8 * k)))
        for q in range(w + 1):
            t = int(h * .62 + math.sin(q * .21 + x) * h * .09)
            d.line((x + q, y + t, x + q, y + h), fill=(96, 144, 92))
            t = int(h * .78 + math.sin(q * .13 + x * 2) * h * .07)
            d.line((x + q, y + t, x + q, y + h), fill=(74, 120, 66))
        d.ellipse((x + w * .15, y + h * .16, x + w * .5, y + h * .32), fill=(244, 250, 252))
        for q in range(1, 3):
            d.line((x + w * q // 3, y, x + w * q // 3, y + h), fill=DARK)
        d.line((x, y + h // 2, x + w, y + h // 2), fill=DARK)
        d.rectangle((x - 1, y - 1, x + w + 1, y + h + 1), outline=DARK)
        self.box(x - 10, y - 2, x - 4, y + h + 2, shade(WOOD, .86))  # blast shutters, folded back
        self.box(x + w + 4, y - 2, x + w + 10, y + h + 2, shade(WOOD, .86))
        for sx in (x - 10, x + w + 4):
            for q in (4, h - 4):
                d.line((sx, y + q, sx + 6, y + q), fill=IRON)
        self.glow.append((x + w / 2, y + h * .7, w * 1.7, (255, 236, 196), .34))

    def shelf(self, x, y, w, tall=9):
        d, r = self.d, self.r
        q = x + 2
        while q < x + w - 5:
            k = r.random()
            jw, jh = r.randint(4, 7), r.randint(int(tall * .55), tall)
            if q + jw > x + w - 1:
                break
            c = r.choice(JARS)
            if k < .62:  # a jar
                d.rectangle((q, y - jh, q + jw, y - 1), fill=(170, 200, 212))
                d.rectangle((q + 1, y - int(jh * r.uniform(.4, .8)), q + jw - 1, y - 1), fill=c)
                d.line((q + 1, y - jh + 1, q + 1, y - 2), fill=(240, 250, 255))
                d.rectangle((q + 1, y - jh - 1, q + jw - 1, y - jh), fill=(132, 92, 58))
                self.glow.append((q + jw / 2, y - 3, 7, c, .1))
            elif k < .8:  # a round flask
                d.ellipse((q, y - jw, q + jw, y), fill=(170, 200, 212))
                d.chord((q, y - jw, q + jw, y), 0, 180, fill=c)
                d.rectangle((q + jw // 2 - 1, y - jh - 1, q + jw // 2 + 1, y - jw + 1), fill=(190, 216, 226))
            else:  # books
                for b in range(3):
                    d.rectangle((q + b * 2, y - jh + b % 2, q + b * 2 + 1, y - 1), fill=shade(r.choice([(150, 60, 54), (60, 92, 130), (96, 120, 70), (176, 140, 70)]), 1 - b * .06))
            q += jw + r.randint(2, 3)
        self.box(x, y, x + w, y + 1, WOOD)
        for q in (x + 4, x + w - 5):
            d.line((q, y + 2, q, y + 4), fill=DARK)

    def board(self, x, y, w, h):
        """What the last attempt was meant to do."""
        d = self.d
        self.box(x, y, x + w, y + h, WOOD)
        d.rectangle((x + 2, y + 2, x + w - 2, y + h - 2), fill=(38, 54, 52))
        c, m = (206, 220, 214), (128, 150, 146)
        a, b = x + 5, y + h - 6
        d.line([(a, b), (a + 4, b - 8), (a + 8, b), (a, b)], fill=c)
        d.line((a + 2, b - 3, a + 6, b - 3), fill=c)
        d.ellipse((a + 13, b - 8, a + 20, b - 1), outline=c)
        d.point((a + 16, b - 5), fill=c), d.line((a + 16, b, a + 16, b + 2), fill=c)
        d.line((a + 23, b - 4, a + 29, b - 4), fill=c), d.line([(a + 27, b - 6), (a + 29, b - 4), (a + 27, b - 2)], fill=c)
        q = a + 36
        for k in range(8):
            t = k * math.pi / 4
            d.line((q + 2 * math.cos(t), b - 4 + 2 * math.sin(t), q + 5 * math.cos(t), b - 4 + 5 * math.sin(t)), fill=(250, 206, 110))
        for k in range(3):
            if y + 5 + k * 3 < b - 10:
                d.line((a, y + 5 + k * 3, x + w - 8 - k * 7, y + 5 + k * 3), fill=m)
        d.rectangle((x + w - 9, y + h + 1, x + w - 5, y + h + 1), fill=(236, 236, 230))

    def scorch(self, x, y, s):
        """What it did."""
        a = np.asarray(self.im).astype(float).copy()
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        r = np.hypot(xx - x, (yy - y) * 1.15)
        t = np.arctan2(yy - y, xx - x)
        k = np.clip(1.25 - r / (s * (1 + .24 * np.sin(t * 7) + .12 * np.sin(t * 13 + 1))), 0, .74)
        k = np.round(k * 5) / 5
        a *= (1 - k)[..., None]
        self.im.paste(Image.fromarray(a.astype("uint8")))

    def still(self, x, k=1.0):
        d, g = self.d, self.g
        R, H = int(13 * k), int(17 * k)
        self.box(x - R - 2, g - int(9 * k), x + R + 2, g + 1, (132, 74, 60))
        d.rectangle((x - R // 2, g - int(7 * k), x + R // 2, g), fill=(40, 20, 18))
        for q in range(-R // 2 + 1, R // 2, 2):
            f = int(5 * k) - abs(q) // 2 - (q % 3)
            d.line((x + q, g, x + q, g - max(1, f)), fill=(255, 176, 64)), d.point((x + q, g - 1), fill=(255, 240, 170))
        y = g - int(9 * k)
        d.ellipse((x - R, y - H, x + R, y + int(4 * k)), fill=COPPER)
        d.ellipse((x - R + 2, y - H + 1, x + 1, y - H // 3), fill=shade(COPPER, 1.24))
        d.line((x - R + int(5 * k), y - H + int(5 * k), x - R + int(5 * k), y - H // 2), fill=(255, 226, 180))
        d.arc((x - R, y - H, x + R, y + int(4 * k)), 300, 90, fill=shade(COPPER, .62))
        d.line((x - R + 1, y - H // 2 + 2, x + R - 1, y - H // 2 + 2), fill=shade(COPPER, .7))
        for q in range(x - R + 2, x + R, 4):
            d.point((q, y - H // 2 + 1), fill=(255, 220, 160))
        t = y - H - int(6 * k)
        d.rectangle((x - 3, t, x + 3, y - H + 2), fill=shade(COPPER, .92)), d.ellipse((x - int(7 * k), t - int(5 * k), x + int(7 * k), t + 3), fill=shade(COPPER, 1.08))
        e = x + int(31 * k)
        d.line([(x + 5, t - 2), (x + int(16 * k), t - 3), (e, t + int(6 * k)), (e, g - int(15 * k))], fill=COPPER, width=2)
        self.box(e - int(8 * k), g - int(15 * k), e + int(8 * k), g + 1, WOOD)  # the cooling tub and its coil
        for q in (g - int(12 * k), g - int(4 * k)):
            d.line((e - int(8 * k), q, e + int(8 * k), q), fill=IRON)
        self.glow.append((x, g - 3, 34 * k, (255, 150, 60), .7))

    def kegs(self, x, k=1.0, rows=((0, 0), (1, 0), (2, 0), (.5, 1), (1.5, 1), (1, 2))):
        """Black powder, kept well away from the fire (now)."""
        d = self.d
        w, h = int(13 * k), int(11 * k)
        for i, j in rows:
            a, b = int(x + i * (w + 1)), self.g + 1 - j * h
            d.ellipse((a, b - h, a + w, b), fill=(74, 56, 48))
            d.ellipse((a + 1, b - h + 1, a + w - 1, b - 1), fill=(130, 88, 58))
            for q in range(3, w - 2, 3):
                d.line((a + q, b - h + 2, a + q, b - 2), fill=(108, 70, 46))
            d.ellipse((a, b - h, a + w, b), outline=IRON)
            d.rectangle((a + w // 2 - 2, b - h // 2 - 2, a + w // 2 + 2, b - h // 2 + 2), fill=(196, 50, 44))
            d.point((a + w // 2, b - h // 2 - 1), fill=(255, 236, 200)), d.point((a + w // 2, b - h // 2 + 1), fill=(255, 236, 200))

    def sandbags(self, x, n, rows):
        d = self.d
        for j in range(rows):
            for i in range(n - j):
                a, b = x + i * 12 + j * 6, self.g + 2 - j * 5
                c = shade((176, 154, 112), .86 + .14 * ((i * 3 + j) % 3) / 2)
                d.rounded_rectangle((a, b - 5, a + 11, b), 2, fill=c)
                d.line((a + 2, b - 5, a + 9, b - 5), fill=shade(c, 1.2)), d.line((a + 1, b, a + 10, b), fill=shade(c, .62))
                d.point((a + 5, b - 3), fill=shade(c, .7))

    def pots(self, x, n=4):
        """Clay pots, waiting."""
        d = self.d
        for i in range(n):
            a = x + i * 9
            for j in range(2 if i < n - 1 else 1):
                b = self.g + 1 - j * 9
                d.ellipse((a, b - 8, a + 8, b), fill=shade(CLAY, .96 + .06 * (i % 2)))
                d.ellipse((a + 1, b - 7, a + 4, b - 3), fill=shade(CLAY, 1.25))
                d.rectangle((a + 2, b - 9, a + 6, b - 8), fill=shade(CLAY, .8))

    def tubes(self, x, y, w):
        """Glass along the wall, carrying something cyan somewhere."""
        d = self.d
        for q in range(0, w, 14):
            d.ellipse((x + q, y, x + q + 9, y + 9), outline=(176, 214, 224))
            d.chord((x + q + 1, y + 1, x + q + 8, y + 8), 10, 170, fill=CYAN)
            d.line((x + q + 9, y + 4, x + q + 14, y + 4), fill=(176, 214, 224))
            d.line((x + q + 4, y - 4, x + q + 4, y), fill=(176, 214, 224))
            self.glow.append((x + q + 5, y + 6, 13, CYAN, .34))
        d.line((x, y - 4, x + w, y - 4), fill=(176, 214, 224)), d.line((x, y - 3, x + w, y - 3), fill=CYAN)

    def lamp(self, x, y):
        d = self.d
        d.line((x, 0, x, y), fill=DARK)
        d.polygon([(x - 4, y + 2), (x, y - 2), (x + 4, y + 2)], fill=IRON)
        d.rectangle((x - 2, y + 3, x + 2, y + 7), fill=(255, 226, 140)), d.line((x - 3, y + 8, x + 3, y + 8), fill=IRON)
        self.glow.append((x, y + 5, 40, (255, 196, 110), .55))

    def fuse(self, x, y):
        for k in (5, 3):
            self.d.ellipse((x - k, y - k, x + k, y + k), outline=(188, 152, 100))
        self.d.line((x + 5, y, x + 7, y + 9), fill=(188, 152, 100)), self.d.point((x, y - 6), fill=IRON)

    def light(self, ambient, bloom=.35):
        a = np.asarray(self.im).astype(float) / 255
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        lit = np.ones((self.h, self.w, 3)) * np.array(ambient)
        lit *= (1.05 - .3 * np.clip((yy - self.g) / max(1, self.h - self.g), 0, 1))[..., None]
        add = np.zeros_like(lit)
        for x, y, r, c, s in self.glow:
            k = np.clip(1 - np.hypot(xx - x, (yy - y) * 1.1) / r, 0, 1) ** 1.6
            k = np.floor(k * 9 + ((xx + yy) % 2) * .5) / 9  # stepped and dithered, as the game's light is
            lit += (k * s * 1.5)[..., None] * np.array(c) / 255
            add += (k * s * .16)[..., None] * np.array(c) / 255
        out = np.clip(a * lit + add, 0, 1)
        return Image.fromarray((out * 255).astype("uint8"))


def strip():
    s = Lab(480, 72, 54)
    s.wall(), s.beams((22, 100, 238, 338, 458), 16, 4)
    s.window(52, 25, 30, 17), s.window(382, 25, 34, 17)
    s.board(118, 22, 54, 18)
    s.shelf(256, 33, 44, 8), s.shelf(256, 46, 44, 8)
    s.scorch(322, 36, 13)
    s.fuse(108, 30), s.fuse(442, 32)
    s.floor()
    s.sandbags(16, 3, 3), s.kegs(50, .8, ((0, 0), (1, 0), (.5, 1)))
    s.still(203, .92)
    s.pots(308, 3)
    s.sandbags(404, 5, 2)
    s.lamp(310, 21), s.lamp(180, 21)
    return s.light((1.02, 1.03, 1.06))


def back():
    s = Lab(432, 150, 122, 8)
    s.wall(17, 8), s.beams((8, 122, 298, 418), 6, 6)
    s.window(38, 28, 52, 44), s.window(334, 28, 52, 44)
    s.tubes(146, 24, 136)
    s.shelf(140, 58, 62, 13), s.shelf(140, 82, 62, 13), s.shelf(222, 58, 66, 13), s.shelf(222, 82, 66, 13)
    s.scorch(312, 92, 20)
    s.fuse(112, 44), s.fuse(312, 40)
    s.floor()
    s.sandbags(6, 4, 4), s.kegs(56, 1.25), s.still(140, 1.35)
    s.pots(226, 5), s.kegs(300, 1.25, ((0, 0), (1, 0), (.5, 1))), s.sandbags(346, 7, 3)
    s.lamp(112, 14), s.lamp(308, 14)
    return s.light((.62, .68, .82))


def tall():
    s = Lab(144, 256, 214, 9)
    s.wall(17, 8), s.beams((4, 134), 10, 6)
    s.window(46, 34, 52, 48)
    s.tubes(24, 104, 98)
    s.shelf(20, 134, 48, 13), s.shelf(76, 134, 48, 13), s.shelf(20, 158, 48, 13), s.shelf(76, 158, 48, 13)
    s.floor()
    s.still(44, 1.3), s.kegs(98, 1.2, ((0, 0), (1, 0), (.5, 1)))
    s.lamp(22, 30), s.lamp(120, 30)
    return s.light((.62, .68, .82))


def bench():
    """The bench, side on: the beaker you tip into, a flask on its burner, its vapour through a coil. 74 x 31, standing on its last row, its top
    12 above it; what's done stands from x 43 on."""
    im = Image.new("RGBA", (74, 31))
    d = ImageDraw.Draw(im)
    out, glass, hi, wood, dark = (26, 18, 14), (176, 212, 222), (244, 252, 255), (142, 98, 62), (104, 70, 46)
    for x in (3, 67):  # legs
        d.rectangle((x, 23, x + 4, 30), fill=out), d.rectangle((x + 1, 23, x + 3, 29), fill=dark), d.line((x + 1, 23, x + 1, 29), fill=wood)
    d.rectangle((7, 26, 67, 28), fill=out), d.line((7, 27, 67, 27), fill=dark)
    d.rectangle((0, 19, 73, 23), fill=out), d.rectangle((1, 20, 72, 22), fill=wood), d.line((1, 20, 72, 20), fill=(190, 138, 88))
    for x in (9, 24, 38, 52, 64):
        d.point((x, 21), fill=dark), d.point((x + 1, 22), fill=dark)
    # the beaker
    d.rectangle((3, 10, 13, 19), fill=out), d.rectangle((4, 11, 12, 18), fill=glass), d.rectangle((4, 14, 12, 18), fill=(240, 150, 50))
    d.line((4, 14, 12, 14), fill=(255, 214, 120)), d.line((5, 11, 5, 17), fill=hi), d.line((2, 10, 14, 10), fill=out)
    # the burner, its ring and the flask
    d.rectangle((20, 18, 27, 19), fill=out), d.rectangle((22, 16, 25, 18), fill=(200, 146, 60)), d.line((22, 16, 22, 18), fill=(246, 206, 110))
    d.rectangle((23, 13, 24, 15), fill=(96, 200, 255)), d.point((23, 12), fill=(220, 248, 255))
    d.line((18, 12, 18, 19), fill=out), d.line((29, 12, 29, 19), fill=out), d.line((17, 12, 30, 12), fill=(112, 118, 132))
    d.ellipse((17, 1, 30, 13), fill=out), d.ellipse((18, 2, 29, 12), fill=glass)
    d.chord((18, 2, 29, 12), 8, 172, fill=CYAN), d.line((19, 7, 28, 7), fill=(170, 248, 250))
    for x, y in ((21, 9), (24, 8), (26, 10), (23, 11)):
        d.point((x, y), fill=hi)
    d.line((20, 4, 20, 6), fill=hi)
    d.rectangle((21, 0, 26, 2), fill=out), d.rectangle((22, 0, 25, 2), fill=glass)
    # the arm and the coil
    d.line([(29, 4), (33, 2), (37, 4)], fill=out, width=3), d.line([(29, 4), (33, 2), (37, 4)], fill=glass)
    for k in range(4):
        d.ellipse((34, 3 + k * 3, 41, 7 + k * 3), outline=out), d.arc((35, 3 + k * 3, 40, 7 + k * 3), 0, 180, fill=(120, 230, 238))
        d.point((35, 5 + k * 3), fill=glass), d.point((40, 5 + k * 3), fill=glass)
    d.line((42, 4, 42, 19), fill=(112, 118, 132))
    return im


def pour():
    """The flask in your hand, tipped, and what runs out of it. Its lip is at (13, 6)."""
    im = Image.new("RGBA", (16, 14))
    d = ImageDraw.Draw(im)
    out = (26, 18, 14)
    d.polygon([(0, 2), (4, -1), (13, 4), (13, 7), (11, 8), (3, 8)], fill=out)
    d.polygon([(1, 3), (4, 0), (12, 5), (12, 6), (4, 7)], fill=(176, 212, 222))
    d.polygon([(2, 4), (11, 5), (11, 6), (4, 7)], fill=(240, 184, 60))
    d.point((4, 1), fill=(255, 255, 255))
    d.line((13, 7, 13, 13), fill=(250, 206, 100)), d.point((14, 8), fill=(255, 236, 170))
    d.ellipse((0, 3, 6, 9), fill=out), d.ellipse((1, 4, 5, 8), fill=(222, 170, 130)), d.line((2, 5, 3, 5), fill=(246, 206, 170))  # your hand round it
    d.line((3, 7, 5, 7), fill=(176, 124, 92))
    return im


def burst():
    """A Fire Pot going off (shown at 2x)."""
    w, h = 52, 44
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    x, y = xx - 26, yy - 23
    t, r = np.arctan2(y, x), np.hypot(x, y * 1.12)
    edge = 15 * (1 + .16 * np.sin(t * 9 + 1) + .1 * np.sin(t * 17) + .07 * np.sin(t * 5 + 2)) + np.where(y < 0, 2, 0)
    im = np.zeros((h, w, 4), "uint8")
    for k, c in ((1, (120, 32, 20, 235)), (.88, (214, 72, 24, 255)), (.68, (248, 146, 44, 255)), (.46, (255, 214, 96, 255)), (.24, (255, 250, 214, 255))):
        im[r < edge * k] = c
    img = Image.fromarray(im)
    d, q = ImageDraw.Draw(img), random.Random(5)
    for i in range(20):
        a, l = q.uniform(0, math.tau), q.uniform(16, 24)
        px, py = 26 + math.cos(a) * l, 23 + math.sin(a) * l * .84
        c = q.choice([(255, 224, 120), (248, 146, 44), (180, 100, 62), (214, 72, 24)])
        d.rectangle((px, py, px + q.choice((0, 1)), py + q.choice((0, 1))), fill=c)
    for px, py, n in ((8, 9, 4), (42, 8, 3), (44, 31, 3), (6, 30, 3)):  # bits of pot
        d.polygon([(px, py), (px + n, py - 1), (px + n - 1, py + n - 1)], fill=CLAY), d.point((px + 1, py), fill=(236, 160, 116))
    return img


def make(save):
    save(strip(), "place_lab"), save(back(), "back_lab"), save(tall(), "back_lab_tall"), save(bench(), "bench"), save(pour(), "pour"), save(burst(), "burst")
