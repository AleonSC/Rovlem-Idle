"""Thieving in the strip over the list (WorkScene.cs strip mode; mockups/thieving-strip): the farm strips' look, each job at
one of the living places (living_thieving.py) at 2x, in the game's own time of day; lamps and windows come on at dusk.

fx(places): each place per look as one still and small loops where it moves (BackdropFx, cross-faded by LivingLooks), and for each
job "farmstrip_<job>_living_<look>", which plays its place's (living_thieving.py JOBS says which: jobs share the sheets). The
sky behind is FarmStripSky.cs; the thieves and their marks are thief_poses.py. A new place needs a function here, in PLACES.
Only + - * / sqrt floor on numpy arrays, python's math for the rest, so the art check matches on any CPU."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from . import farm_strip as fs
from .chore_poses import shade
from .living_thieving import JOBS
from .wood_strip import MOTE_W, motes

W, H, TAU = fs.W, fs.H, math.tau
G = 50  # the back edge of the ground
FRAMES, FPS = 24, 6  # 4 s, LivingLooks' clock
WARM, FIRE, MAGIC, COLD = (1.0, .66, .32), (1.0, .5, .2), (.66, .42, 1.0), (.4, .8, 1.0)


class Scene:
    def __init__(self, t):
        # wins: panes that light up; lamps: pools of light; glow: shapes with their own light (always, or after dark)
        self.t, self.im, self.wins, self.lamps, self.glow, self.smoke = t, Image.new("RGBA", (W, H)), [], [], [], []
        self.d = ImageDraw.Draw(self.im)

    # ---- kit
    def box(self, x, y, x1, y1, c, hi=True):
        d = self.d
        d.rectangle((x, y, x1, y1), fill=c)
        if hi:
            d.line((x, y, x1, y), fill=shade(c, 1.22))
            d.line((x, y, x, y1), fill=shade(c, 1.1))
            d.line((x1, y, x1, y1), fill=shade(c, .72))

    def win(self, x, y, w=5, h=6, c=(255, 214, 120), always=False, frame=(74, 52, 40)):
        self.d.rectangle((x - 1, y - 1, x + w, y + h), fill=frame)
        self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=(96, 122, 142))
        self.d.line((x, y + h - 1, x + w - 1, y), fill=(150, 180, 196))
        self.wins.append((x, y, w, h, c, always))

    def lamp(self, x, y, r=26, c=WARM, k=1.0, fire=False, always=False):
        ph = x * .37
        f = 1 + .14 * math.sin(TAU * (self.t * 4 + ph)) if fire else 1
        self.lamps.append((x, y, r, c, k * f, always, fire or always))

    def flame(self, x, y, s=3, c=((255, 120, 40), (255, 190, 70), (255, 244, 190)), always=True):
        h = s + 1 + round(1.2 * math.sin(TAU * (self.t * 5 + x * .3)))
        lean = round(math.sin(TAU * (self.t * 3 + x * .7)))
        self.glow += [("e", (x - s // 2, y - h, x + s // 2, y), c[0], always), ("e", (x - s // 2 + 1 + lean, y - h + 2, x + s // 2 - 1 + lean, y), c[1], always), ("p", (x, y - 1), c[2], always)]

    def post(self, x, top=26, c=(52, 48, 56), glow=(255, 224, 140), lc=WARM):
        d = self.d
        d.line((x, top + 5, x, G + 1), fill=c)
        d.line((x + 1, top + 5, x + 1, G + 1), fill=shade(c, 1.5))
        d.rectangle((x - 2, G - 1, x + 3, G + 1), fill=c)
        d.rectangle((x - 2, top, x + 3, top + 5), fill=c)
        d.rectangle((x - 1, top + 1, x + 2, top + 4), fill=(190, 200, 196))
        d.line((x - 1, top - 1, x + 2, top - 1), fill=c)
        self.wins.append((x - 1, top + 1, 4, 4, glow, False))
        self.lamp(x, top + 3, 30, lc)

    def torch(self, x, y):
        self.d.line((x, y, x, y + 5), fill=(84, 58, 42))
        self.d.line((x - 1, y, x + 1, y), fill=(60, 56, 62))
        self.flame(x, y - 1)
        self.lamp(x, y, 26, FIRE, .9, True)

    def roof(self, x, x1, y, h, c, over=3, flat=0):
        d = self.d
        mid = (x + x1) / 2
        for i in range(h + 1):
            k = i / h
            a, b = x - over + (mid - flat - x + over) * (1 - k), x1 + over - (x1 + over - mid - flat) * (1 - k)
            yy = y - h + i
            d.line((a, yy, b, yy), fill=shade(c, 1.12 if i % 3 == 0 else .92))
            d.line((mid + (b - mid) * .5, yy, b, yy), fill=shade(c, .9 if i % 3 == 0 else .74))
        d.line((x - over, y, x1 + over, y), fill=shade(c, .55))

    def house(self, x, w, h, wall, roof, r, timber=True, door=True, rh=None):
        d, top = self.d, G - h
        self.box(x, top, x + w, G, wall)
        if timber:
            b = (104, 72, 50)
            for q in (x, x + w // 2, x + w):
                d.line((q, top, q, G), fill=b)
            for q in range(top, G, 13):
                d.line((x, q, x + w, q), fill=b)
            d.line((x, top + 13, x + w // 2, top), fill=b)
        self.box(x + w - 9, top - (rh or w // 3) - 1, x + w - 6, top, (132, 104, 92))
        self.smoke.append((x + w - 7, top - (rh or w // 3) - 2))
        self.roof(x, x + w, top, rh or w // 3, roof)
        for row in range(top + 4, G - (12 if door else 6), 13):
            for q in (x + 4, x + w - 8):
                self.win(q, row)
        if door:
            q = x + w // 2 - 3
            d.rectangle((q - 1, G - 11, q + 6, G), fill=(74, 52, 40))
            d.rectangle((q, G - 10, q + 5, G), fill=r.choice([(142, 66, 52), (64, 98, 110), (86, 110, 70)]))
            d.point((q + 4, G - 5), fill=(240, 206, 110))

    def flag(self, x, y, c, w=10, h=6, trim=None):
        for i in range(w):
            dy = round(1.4 * math.sin(TAU * (self.t * 2 - i / 9) + x) * i / w)
            self.d.line((x + i, y + dy, x + i, y + h + dy - (i > w - 3 and h // 3)), fill=shade(c, 1.1 if math.sin(TAU * (self.t * 2 - i / 9) + x) > 0 else .86))
            if trim:
                self.d.point((x + i, y + dy), fill=trim)

    def hang(self, x, y, w, h, c, trim=(240, 200, 100)):
        s = round(math.sin(TAU * (self.t + x / 90)))
        for i in range(h):
            k = round(s * i / h)
            self.d.line((x + k, y + i, x + w + k, y + i), fill=shade(c, 1.0 if i % 7 else .85))
            self.d.point((x + k, y + i), fill=trim)
            self.d.point((x + w + k, y + i), fill=trim)
        self.d.polygon([(x + s, y + h), (x + w + s, y + h), (x + w / 2 + s, y + h + 4)], fill=c)
        self.d.ellipse((x + w / 2 - 2, y + h / 2 - 2, x + w / 2 + 2, y + h / 2 + 2), fill=trim)

    def person(self, x, c, base=G + 1, hat=None, step=None, skin=(232, 184, 144), way=1, h=15):
        """Someone in the street, further off than the crew."""
        d, x = self.d, round(x)
        s = step if step is not None else 0
        y = base - (1 if s % 2 else 0)
        d.line((x + 1 - (s % 2) * way, base - 3, x + 1 - (s % 2) * way, base), fill=(60, 44, 40))
        d.line((x + 4 + (s % 2) * way, base - 3, x + 4 + (s % 2) * way, base), fill=(60, 44, 40))
        d.polygon([(x + 1, y - h + 6), (x + 4, y - h + 6), (x + 6, y - 2), (x - 1, y - 2)], fill=c)
        d.line((x + 4, y - h + 6, x + 6, y - 2), fill=shade(c, .7))
        d.rectangle((x + 1, y - h + 1, x + 4, y - h + 5), fill=skin)
        d.point((x + (3 if way > 0 else 2), y - h + 3), fill=(40, 28, 26))
        d.rectangle((x + 1, y - h, x + 4, y - h + 1), fill=hat or (92, 62, 44))
        if hat:
            d.line((x, y - h + 1, x + 5, y - h + 1), fill=shade(hat, .8))

    def stroll(self, x0, x1, c, ph=0, **k):
        """Walks there and back in one loop."""
        u = (self.t + ph) % 1
        q, way = (u * 2, 1) if u < .5 else (2 - u * 2, -1)
        self.person(x0 + (x1 - x0) * q, c, step=int(u * 24), way=way, **k)

    def ground(self, a, b, kind, r, edge=None):
        d = self.d
        d.rectangle((0, G, W, H), fill=a)
        if kind == "cobble":
            for row, y in enumerate(range(G + 1, H, 4)):
                w = 6 + row
                for x in range(-(row % 2) * w // 2, W, w):
                    c = shade(b, r.uniform(.86, 1.12))
                    d.rectangle((x + 1, y, x + w - 1, y + 2), fill=c)
                    d.line((x + 1, y, x + w - 2, y), fill=shade(c, 1.14))
        elif kind == "plank":
            for y in range(G, H, 5):
                d.line((0, y, W, y), fill=shade(a, 1.18))
                d.line((0, y + 4, W, y + 4), fill=shade(a, .6))
                for x in range(r.randint(0, 40), W, 46):
                    d.line((x, y, x, y + 4), fill=shade(a, .6))
                    d.point((x + 2, y + 2), fill=shade(a, .5))
        elif kind == "tile":
            for i, y in enumerate((G, G + 4, G + 9, G + 15)):
                h, w = (4, 5, 6, 7)[i], 12 + i * 5
                for x in range(-3, W // w + 2):
                    q = W // 2 + (x * w - W // 2) - (i * 3)
                    d.rectangle((q, y, q + w - 1, y + h), fill=a if (x + i) % 2 else b)
                d.line((0, y, W, y), fill=shade(a, .8))
        else:
            for _ in range(1500):
                x, y = r.randrange(W), r.randrange(G + 1, H)
                d.line((x, y, x + r.randint(0, 3), y), fill=shade(r.choice((a, b)), r.uniform(.84, 1.14)))
        d.line((0, G, W, G), fill=edge or shade(a, 1.3))


def hills(s, y0, c, a=4, p=70, ph=0):
    for x in range(W):
        y = y0 + a * math.sin(x / p + ph) + a * .4 * math.sin(x / p * 2.9 + 1)
        s.d.line((x, y, x, G), fill=c)
        s.d.point((x, y), fill=shade(c, 1.15))


def roofline(s, r, y, c):
    """Far rooftops, one flat colour, a few lit windows."""
    x = -8
    while x < W:
        w, h = r.randint(16, 30), r.randint(-5, 6)
        s.d.rectangle((x, y + h, x + w, G), fill=c)
        s.d.polygon([(x - 2, y + h), (x + w / 2, y + h - r.randint(6, 11)), (x + w + 2, y + h)], fill=shade(c, .88))
        for q in range(x + 4, x + w - 4, 7):
            if r.random() < .5:
                s.wins.append((q, y + h + 4, 2, 3, (255, 200, 110), False))
                s.d.rectangle((q, y + h + 4, q + 1, y + h + 6), fill=shade(c, .8))
        x += w + r.randint(-2, 5)


def barrel(d, x, b, c=(146, 98, 58)):
    d.rectangle((x, b - 11, x + 9, b), fill=c)
    d.line((x + 2, b - 11, x + 2, b), fill=shade(c, 1.25))
    d.line((x + 8, b - 11, x + 8, b), fill=shade(c, .7))
    for y in (b - 9, b - 3):
        d.line((x, y, x + 9, y), fill=(92, 92, 100))
    d.line((x + 1, b - 12, x + 8, b - 12), fill=shade(c, .7))


def crate(d, x, b, w=12, c=(176, 128, 78)):
    d.rectangle((x, b - w + 1, x + w, b), fill=c, outline=shade(c, .58))
    d.line((x + 1, b - 1, x + w - 1, b - w + 2), fill=shade(c, .74))
    d.line((x + 1, b - w + 2, x + w - 1, b - w + 2), fill=shade(c, 1.2))


def hedge(d, x, x1, y, b, c=(58, 108, 62)):
    d.rectangle((x, y, x1, b), fill=c)
    d.line((x, y, x1, y), fill=shade(c, 1.4))
    r = random.Random(x)
    for _ in range((x1 - x) * (b - y) // 5):
        d.point((r.randint(x, x1), r.randint(y + 1, b)), fill=shade(c, r.choice((.72, 1.22))))


def topiary(d, x, b, kind, c=(62, 120, 66)):
    d.rectangle((x - 4, b - 4, x + 4, b), fill=(196, 124, 86))
    d.line((x - 5, b - 5, x + 5, b - 5), fill=(222, 156, 110))
    if kind:
        for y, q in ((b - 10, 5), (b - 18, 4), (b - 24, 2.4)):
            d.ellipse((x - q, y - q, x + q, y + q), fill=c)
            d.ellipse((x - q, y - q, x + q * .3, y + q * .3), fill=shade(c, 1.3))
    else:
        d.polygon([(x, b - 28), (x + 6, b - 6), (x - 6, b - 6)], fill=c)
        d.polygon([(x, b - 28), (x + 1, b - 6), (x - 6, b - 6)], fill=shade(c, 1.28))


def column(s, x, y, b, c, w=5):
    s.box(x, y, x + w, b, c)
    s.d.line((x + 2, y, x + 2, b), fill=shade(c, .86))
    s.box(x - 1, y - 2, x + w + 1, y, shade(c, 1.05))
    s.box(x - 1, b - 2, x + w + 1, b, shade(c, .95))


# ---------------------------------------------------------------- the ten

def farmstead(s, r):
    t, d = s.t, s.d
    hills(s, 30, (112, 152, 144)), hills(s, 37, (118, 158, 78), 3, 50, 2)
    for x in range(0, W, 5):  # a field of maize
        q = round(math.sin(TAU * t + x / 40))
        h = 9 + (x * 7) % 5
        d.line((x, G, x + q, G - h), fill=(96, 138, 58))
        d.line((x + 1 + q, G - h, x + 1 + q, G - h + 3), fill=(236, 196, 84))
    for x in (56, 420, 760):
        s.box(x, 22, x + 46, G, (182, 62, 48))
        for q in range(x + 3, x + 46, 4):
            d.line((q, 23, q, G), fill=(156, 48, 42))
        d.polygon([(x - 4, 23), (x + 5, 11), (x + 23, 5), (x + 41, 11), (x + 50, 23)], fill=(112, 58, 48))
        d.polygon([(x - 4, 23), (x + 5, 11), (x + 23, 5), (x + 23, 8), (x + 7, 13), (x, 23)], fill=(156, 84, 62))
        s.win(x + 20, 13, 6, 6)
        d.rectangle((x + 13, 32, x + 33, G), fill=(236, 224, 206))
        d.rectangle((x + 15, 34, x + 31, G), fill=(146, 44, 40))
        d.line((x + 15, 34, x + 31, G), fill=(236, 224, 206))
        d.line((x + 31, 34, x + 15, G), fill=(236, 224, 206))
        s.lamp(x + 23, 30, 24)
    for x in (150, 338, 566, 864):  # hay ricks
        for i, w in enumerate((8, 11, 12, 11, 10)):
            d.rectangle((x - w, G - 16 + i * 3, x + w, G - 13 + i * 3), fill=shade((226, 184, 86), 1.08 - i * .06))
        d.polygon([(x - 9, G - 16), (x, G - 22), (x + 9, G - 16)], fill=(240, 204, 110))
        for i in range(16):
            d.line((x - 10 + i * 9 % 20, G - 14 + i * 5 % 13, x - 9 + i * 9 % 20, G - 12 + i * 5 % 13), fill=(188, 142, 58))
    for x0 in (230, 644):  # the washing
        for x in (x0, x0 + 58):
            d.line((x, 26, x, G), fill=(126, 88, 58))
        d.line((x0, 27, x0 + 29, 30, x0 + 58, 27), fill=(236, 230, 214))
        for i, (c, w, h) in enumerate((((240, 236, 226), 11, 11), ((198, 82, 74), 8, 9), ((92, 132, 178), 9, 12), ((240, 206, 120), 8, 8))):
            q = round(1.6 * math.sin(TAU * t + i + x0))
            x = x0 + 5 + i * 13
            d.polygon([(x, 29), (x + w, 29), (x + w + q, 29 + h), (x + q, 29 + h)], fill=c)
            d.line((x + w - 1, 30, x + w - 1 + q, 28 + h), fill=shade(c, .82))
    s.ground((150, 112, 74), (128, 92, 60), "dirt", r, (112, 158, 66))
    for x in range(0, W, 3):
        d.line((x, G - 1 - x * 7 % 3, x, G + 1), fill=(104, 150, 62))
    for i in range(11):  # hens about the yard
        x, y = 40 + i * 87 + (i * 31) % 40, G + 4 + i * 5 % 4
        peck = math.sin(TAU * (t * 2 + i * .37)) > .3
        c = [(240, 236, 226), (186, 104, 60), (92, 70, 66)][i % 3]
        d.ellipse((x, y - 4, x + 6, y), fill=c)
        d.point((x, y - 5), fill=c)
        hx = x + 6
        hy = y - 1 if peck else y - 6
        d.rectangle((hx, hy, hx + 1, hy + 1), fill=c)
        d.point((hx, hy - 1), fill=(214, 58, 48))
        d.point((hx + 2, hy + 1), fill=(240, 180, 70))


def docks(s, r):
    t, d = s.t, s.d
    roofline(s, r, 34, (120, 142, 164))
    d.rectangle((0, 41, W, G), fill=(62, 116, 146))
    for i in range(240):
        x, y = r.randrange(W), r.randint(42, G - 1)
        if math.sin(TAU * (t + r.random())) > 0:
            d.line((x, y, x + r.randint(2, 6), y), fill=(128, 182, 200))
    for i, (x, c, sc) in enumerate(((60, (142, 76, 52), (238, 226, 200)), (300, (76, 92, 122), (202, 84, 70)), (478, (142, 76, 52), (238, 226, 200)), (770, (84, 110, 84), (232, 190, 110)))):
        y = 42 + round(math.sin(TAU * t + i * 2))
        d.polygon([(x - 26, y - 4), (x + 28, y - 6), (x + 22, y + 6), (x - 18, y + 6)], fill=c)
        d.line((x - 26, y - 4, x + 28, y - 6), fill=shade(c, 1.4))
        d.line((x - 22, y + 1, x + 24, y), fill=(236, 206, 130))
        for mx, top in ((x - 8, 4), (x + 12, 8)):
            d.line((mx, y - 5, mx, y - 42 + top), fill=(104, 72, 50))
            d.line((mx + 1, y - 5, mx + 1, y - 42 + top), fill=(150, 108, 72))
            for yy in (y - 34 + top, y - 21 + top // 2):  # furled sails
                d.rectangle((mx - 9, yy, mx + 9, yy + 2), fill=sc)
                d.line((mx - 9, yy + 2, mx + 9, yy + 2), fill=shade(sc, .75))
            d.line((mx, y - 40 + top, x - 25, y - 4), fill=(92, 78, 70))
            d.line((mx, y - 40 + top, x + 27, y - 6), fill=(92, 78, 70))
            s.flag(mx + 1, y - 42 + top, (206, 66, 58), 7, 4)
        s.win(x - 21, y - 2, 3, 3)
    for x in (150, 580, 868):  # sheds on the quay
        s.box(x, 30, x + 50, G, (134, 110, 92))
        for q in range(x + 5, x + 50, 6):
            d.line((q, 31, q, G), fill=(112, 90, 76))
        s.roof(x, x + 50, 30, 11, (92, 112, 124))
        d.rectangle((x + 17, 36, x + 33, G), fill=(82, 62, 54))
        s.win(x + 5, 35, 6, 6), s.win(x + 39, 35, 6, 6)
        s.lamp(x + 25, 34, 22)
    for x in (392, 690):  # a crane, its load turning in the air
        q = round(4 * math.sin(TAU * t + x))
        d.line((x, G, x, 12), fill=(112, 78, 52), width=3)
        d.line((x, 14, x + 26, 9), fill=(146, 104, 68), width=2)
        d.line((x, 28, x + 14, 12), fill=(112, 78, 52))
        d.line((x + 25, 10, x + 25 + q, 26), fill=(214, 194, 150))
        crate(d, x + 19 + q, 38, 12)
    s.ground((148, 108, 72), (128, 92, 60), "plank", r)
    for x in range(20, W, 92):  # bollards and coils
        d.rectangle((x, G - 4, x + 4, G + 3), fill=(70, 66, 74))
        d.line((x - 1, G - 4, x + 5, G - 4), fill=(120, 116, 126))
        d.arc((x + 10, G, x + 20, G + 5), 0, 360, fill=(214, 184, 124))
        d.arc((x + 12, G + 1, x + 18, G + 4), 0, 360, fill=(176, 142, 90))
    for i in range(9):  # gulls
        x, y = (i * 113 + 60 * t * (1 if i % 2 else -1)) % W, 6 + i * 7 % 17
        u = 1 if math.sin(TAU * (t * 4 + i * .3)) > 0 else -1
        d.line((x - 3, y - u, x, y), fill=(250, 250, 246))
        d.line((x, y, x + 3, y - u), fill=(214, 220, 226))


def guardhouse(s, r):
    t, d = s.t, s.d
    roofline(s, r, 24, (136, 148, 168))
    c = (142, 138, 142)
    d.rectangle((0, 27, W, G), fill=c)
    for row, y in enumerate(range(27, G, 5)):
        for x in range(-(row % 2) * 6, W, 12):
            k = r.uniform(.88, 1.1)
            d.rectangle((x + 1, y + 1, x + 11, y + 4), fill=shade(c, k))
            d.line((x + 1, y + 1, x + 10, y + 1), fill=shade(c, k * 1.12))
    for i in range(4):  # the watch on the wall
        x0 = 40 + i * 240
        s.stroll(x0, x0 + 130, (66, 96, 152), i * .27, base=27, hat=(176, 182, 194))
        u = (t + i * .27) % 1
        q = x0 + 130 * (u * 2 if u < .5 else 2 - u * 2) + 8
        d.line((q, 7, q, 25), fill=(150, 104, 66))
        d.line((q, 5, q, 7), fill=(230, 236, 242))
    for x in range(0, W, 10):  # battlements
        d.rectangle((x, 21, x + 5, 27), fill=shade(c, 1.05))
        d.line((x, 21, x + 5, 21), fill=shade(c, 1.3))
        d.line((x + 5, 21, x + 5, 27), fill=shade(c, .7))
    for x in (84, 408, 716):  # gate towers and the portcullis between them
        for q in (x, x + 54):
            s.box(q, 8, q + 20, G, shade(c, 1.06))
            for y in range(12, G, 6):
                d.line((q + 1 + y % 5, y, q + 8 + y % 5, y), fill=shade(c, .86))
            for k in range(q - 1, q + 20, 6):
                d.rectangle((k, 3, k + 3, 8), fill=shade(c, 1.1))
            s.win(q + 8, 17, 4, 8, frame=(74, 70, 78))
            s.hang(q + 5, 29, 9, 11, (58, 88, 156))
            s.torch(q + (17 if q == x else 2), 28)
        d.rectangle((x + 24, 24, x + 50, G), fill=shade(c, .7))
        d.pieslice((x + 25, 25, x + 49, 49), 180, 360, fill=(46, 42, 52))
        d.rectangle((x + 25, 37, x + 49, G), fill=(46, 42, 52))
        for q in range(x + 27, x + 49, 4):
            d.line((q, 27, q, 43), fill=(128, 124, 134))
            d.point((q, 44), fill=(190, 190, 200))
        for q in (31, 36, 41):
            d.line((x + 26, q, x + 48, q), fill=(104, 100, 110))
    s.ground((122, 116, 118), (134, 126, 126), "cobble", r)
    for x in (232, 560, 880):  # the stocks, spears racked, a sentry box
        d.rectangle((x, G - 18, x + 13, G), fill=(66, 92, 146))
        for q in (x + 3, x + 9):
            d.line((q, G - 18, q, G), fill=(226, 220, 206))
        d.polygon([(x - 2, G - 18), (x + 6, G - 25), (x + 15, G - 18)], fill=(178, 60, 54))
        for i in range(4):
            d.line((x + 24 + i * 4, G, x + 26 + i * 4, G - 18), fill=(150, 104, 66))
            d.line((x + 26 + i * 4, G - 20, x + 26 + i * 4, G - 17), fill=(232, 238, 244))
        d.line((x + 21, G - 9, x + 42, G - 9), fill=(104, 72, 50))


def market(s, r):
    t, d = s.t, s.d
    roofline(s, r, 20, (150, 156, 176))
    x, i = -10, 0
    while x < W:
        w, h = r.choice((28, 34, 40)), r.choice((27, 31, 35))
        s.house(x, w, h, r.choice([(236, 216, 180), (226, 196, 160), (214, 206, 190), (232, 190, 150)]),
                r.choice([(176, 82, 58), (150, 70, 60), (98, 106, 130)]), r, rh=10, door=False)
        x += w + 1
    for x0 in range(-20, W, 120):  # bunting from house to house
        for k in range(0, 120, 6):
            u = k / 120
            y = 13 + 26 * u * (1 - u) + .8 * math.sin(TAU * t + k / 9)
            d.line((x0 + k, y, x0 + k + 6, y), fill=(120, 96, 80))
            cc = [(226, 84, 70), (244, 200, 90), (90, 158, 150), (240, 236, 226)][(k // 6) % 4]
            d.polygon([(x0 + k + 1, y + 1), (x0 + k + 5, y + 1), (x0 + k + 3 + round(math.sin(TAU * t * 2 + k)), y + 5)], fill=cc)
    s.stroll(140, 210, (96, 128, 98), .1, hat=(222, 196, 130)), s.stroll(520, 590, (176, 92, 118), .6)
    s.stroll(806, 742, (92, 104, 156), .3, hat=(60, 60, 78)), s.stroll(330, 372, (196, 150, 84), .8)
    goods = [((226, 74, 58), (244, 160, 60)), ((110, 160, 72), (232, 210, 100)), ((202, 154, 100), (232, 196, 140)), ((104, 128, 196), (196, 96, 150))]
    for i, x in enumerate((44, 238, 424, 616, 862)):
        c = [(210, 68, 60), (64, 128, 150), (222, 160, 62), (112, 142, 74), (152, 86, 150)][i]
        s.person(x + 18, shade(c, .8), base=G - 1, hat=(238, 232, 216))
        s.box(x, G - 9, x + 44, G + 1, (158, 112, 72))
        for q in range(x + 5, x + 44, 6):
            d.line((q, G - 7, q, G + 1), fill=(128, 88, 58))
        for k in range(9):  # what's for sale, in heaps
            q = x + 2 + k * 4.6
            for a, b in ((0, 0), (2, 0), (1, -2)):
                d.ellipse((q + a, G - 12 + b, q + a + 2, G - 10 + b), fill=goods[(i + k // 3) % 4][(a + k) % 2])
        for q in (x, x + 43):
            d.line((q, 28, q, G), fill=(112, 78, 54))
        for k in range(8):  # the awning
            cc = c if k % 2 else (244, 236, 220)
            sw = round(math.sin(TAU * t + k * .8) * .6)
            d.polygon([(x + 2 + k * 5, 23), (x + 7 + k * 5, 23), (x + 5 + k * 6, 30), (x - 1 + k * 6, 30)], fill=cc)
            d.rectangle((x - 1 + k * 6, 30, x + 4 + k * 6, 32 + sw), fill=shade(cc, .84))
        s.glow.append(("r", (x + 21, 34, x + 23, 36), (255, 224, 140), False))
        d.line((x + 22, 32, x + 22, 33), fill=(90, 70, 60))
        s.lamp(x + 22, 35, 26)
    s.ground((146, 126, 112), (164, 142, 124), "cobble", r)
    for x in (108, 312, 492, 706, 930):
        s.post(x, 24)


def warehouses(s, r):
    t, d = s.t, s.d
    roofline(s, r, 22, (138, 136, 152))
    for i, x in enumerate((-20, 88, 190, 304, 408, 520, 626, 736, 844)):
        w, c = 84 + i * 7 % 12, [(162, 92, 72), (176, 112, 82), (146, 88, 76)][i % 3]
        d.rectangle((x, 16, x + w, G), fill=c)
        for row, y in enumerate(range(17, G, 3)):
            for q in range(x + (row % 2) * 4, x + w, 8):
                d.line((q, y, q, y + 1), fill=shade(c, .8))
            d.line((x, y + 2, x + w, y + 2), fill=shade(c, .87))
        d.polygon([(x - 1, 17), (x + 10, 8), (x + w / 2, 3), (x + w - 10, 8), (x + w + 1, 17)], fill=shade(c, .92))
        d.line((x - 1, 17, x + 10, 8, x + w / 2, 3, x + w - 10, 8, x + w + 1, 17), fill=(226, 206, 184))
        for q in (x + 8, x + w - 17):
            d.pieslice((q - 1, 19, q + 9, 29), 180, 360, fill=(226, 206, 184))
            s.win(q, 23, 8, 8)
        m = x + w // 2
        d.rectangle((m - 8, 15, m + 8, 27), fill=(70, 50, 44))   # the loft door, its hoist, the load going up and down
        d.rectangle((m - 7, 16, m - 5, 27), fill=(116, 80, 56))
        d.line((m, 9, m, 12), fill=(58, 50, 52), width=3)
        y = 30 + round(6 * math.sin(TAU * t + i * 1.3))
        d.line((m, 12, m, y), fill=(222, 202, 156))
        if i % 2:
            crate(d, m - 5, y + 10, 10)
        else:
            d.ellipse((m - 5, y, m + 5, y + 10), fill=(214, 190, 142))
            d.line((m - 3, y + 1, m + 3, y + 1), fill=(150, 116, 74))
        d.rectangle((m - 15, 37, m + 15, G), fill=(86, 104, 96) if i % 3 else (108, 74, 54))
        for q in range(m - 11, m + 15, 5):
            d.line((q, 38, q, G), fill=(66, 82, 78) if i % 3 else (84, 58, 44))
        d.line((m, 37, m, G), fill=(50, 44, 46))
    s.ground((124, 116, 116), (138, 128, 126), "cobble", r)
    for x in (56, 262, 372, 590, 800):  # the courier's parcels, waiting carts
        d.rectangle((x, G - 13, x + 26, G - 6), fill=(150, 104, 66))
        d.line((x - 2, G - 13, x + 28, G - 13), fill=(190, 140, 92))
        for q in (x + 3, x + 18):
            d.ellipse((q - 1, G - 8, q + 8, G + 1), outline=(84, 58, 44))
            d.point((q + 3, G - 4), fill=(210, 180, 120))
        for k, (w, h, c) in enumerate(((8, 7, (214, 176, 122)), (7, 5, (236, 222, 196)), (9, 9, (196, 146, 96)))):
            q = x + 1 + k * 8
            d.rectangle((q, G - 14 - h, q + w - 1, G - 14), fill=c)
            d.line((q + w // 2, G - 14 - h, q + w // 2, G - 14), fill=(196, 62, 56))
            d.line((q, G - 14 - h // 2, q + w - 1, G - 14 - h // 2), fill=(196, 62, 56))
    for x in (170, 486, 706, 924):
        s.post(x, 25)
    for i in range(3):  # a cat along the wall
        x = 150 + i * 330 + 50 * math.sin(TAU * t + i)
        way = 1 if math.cos(TAU * t + i) > 0 else -1
        c = [(52, 46, 54), (214, 140, 74), (226, 222, 214)][i]
        d.rectangle((x, G - 2, x + 7, G + 1), fill=c)
        hx = x + 7 if way > 0 else x - 2
        d.rectangle((hx, G - 5, hx + 2, G - 2), fill=c)
        d.point((hx, G - 6), fill=c), d.point((hx + 2, G - 6), fill=c)
        tx = x if way > 0 else x + 7
        d.line((tx, G - 2, tx - way * 2, G - 6 - round(math.sin(TAU * t * 3))), fill=c)
        for q in (0, 6):
            d.point((x + q + int(t * 24) % 2, G + 2), fill=c)


def estate(s, r):
    t, d = s.t, s.d
    hills(s, 34, (116, 154, 128), 3, 60)
    wall, roof = (232, 216, 192), (92, 104, 130)
    for x in (30, 372, 700):  # the great house, a ball going on inside
        for q, w, h in ((x, 40, 27), (x + 100, 40, 27), (x + 40, 60, 34)):
            s.box(q, G - h, q + w, G, wall)
            for i in range(9):
                a = i * .6
                d.line((q - 2 + a, G - h - i, q + w + 2 - a, G - h - i), fill=shade(roof, 1.15 if i % 3 == 0 else .95))
            d.line((q - 2, G - h, q + w + 2, G - h), fill=shade(wall, 1.12))
            d.line((q, G - h + 13, q + w, G - h + 13), fill=shade(wall, .86))
            for k in range(q + 5, q + w - 6, 10):
                s.win(k, G - h + 4, 5, 7, frame=(250, 244, 232))
                if w < 60:
                    s.win(k, G - h + 16, 5, 8, frame=(250, 244, 232))
        d.polygon([(x + 50, 17), (x + 70, 6), (x + 90, 17)], fill=shade(wall, 1.04))
        d.line((x + 50, 17, x + 70, 6, x + 90, 17), fill=shade(wall, .78))
        d.ellipse((x + 67, 10, x + 73, 15), fill=(206, 164, 84))
        s.win(x + 48, 34, 44, 15, frame=(250, 244, 232))  # the ballroom's tall windows, dancers turning past them
        for k in range(4):
            u = TAU * (t + k / 4)
            q = x + 69 + 17 * math.cos(u)
            if math.sin(u) > -.95:
                cc = [(196, 74, 92), (84, 108, 170), (120, 84, 150), (70, 128, 110)][k]
                s.glow.append(("poly", [(q - 1, 40), (q + 1, 40), (q + 3, 48), (q - 3, 48)], shade(cc, .8), True))
                s.glow.append(("r", (q - 1, 37, q + 1, 39), (92, 60, 50), True))
        for q in range(x + 47, x + 95, 11):
            s.glow.append(("r", (q, 34, q + 1, 49), wall, True))
        s.lamp(x + 70, 42, 40, WARM, .9)
    hedge(d, 0, 26, 38, G), hedge(d, 172, 366, 40, G), hedge(d, 516, 696, 40, G), hedge(d, 844, W, 40, G)
    for x in (200, 540, 916):  # peacocks on the hedge
        q = round(math.sin(TAU * t + x))
        for i in range(7):
            a = math.pi * (.15 + .7 * i / 6)
            d.line((x, 39, x + math.cos(a) * 10, 39 - math.sin(a) * 9 + q * .5), fill=(52, 128, 112))
            d.point((x + math.cos(a) * 10, 39 - math.sin(a) * 9 + q * .5), fill=(96, 208, 226))
        d.rectangle((x - 1, 33, x + 1, 40), fill=(44, 84, 176))
        d.point((x + 2, 34), fill=(240, 200, 100))
    s.ground((206, 186, 150), (186, 164, 128), "dirt", r, (96, 146, 72))
    for x in (270, 606):  # a fountain
        d.ellipse((x - 19, G - 5, x + 19, G + 5), fill=(196, 192, 194))
        d.ellipse((x - 16, G - 4, x + 16, G + 2), fill=(94, 166, 198))
        s.box(x - 1, G - 15, x + 2, G - 1, (206, 202, 204))
        d.ellipse((x - 8, G - 17, x + 9, G - 13), fill=(216, 212, 214))
        for k in range(26):
            u, a = (t * 3 + k * .383) % 1, -1 if k % 2 else 1
            d.point((x + a * u * (5 + k % 9), G - 16 - 26 * u * (1 - u) + 14 * u * u), fill=(226, 244, 250))
    for i, x in enumerate((186, 232, 318, 350, 530, 654, 684, 860, 886, 946, 14)):
        topiary(d, x, G + 1, i % 2)


def bank(s, r):
    t, d = s.t, s.d
    roofline(s, r, 20, (144, 152, 172))
    c, gold = (214, 210, 206), (232, 190, 92)
    for x in (22, 356, 692):
        s.box(x, 18, x + 216, G, shade(c, .9))
        d.polygon([(x + 48, 18), (x + 108, 3), (x + 168, 18)], fill=shade(c, 1.06))
        d.line((x + 48, 18, x + 108, 3, x + 168, 18), fill=shade(c, .7))
        s.box(x - 3, 17, x + 219, 21, shade(c, 1.1))
        for q in range(x + 4, x + 216, 5):
            d.rectangle((q, 22, q + 1, 23), fill=shade(c, .7))
        d.ellipse((x + 100, 6, x + 116, 18), fill=gold)      # the clock, hands turning
        d.ellipse((x + 102, 7, x + 114, 17), fill=(250, 246, 234))
        for a, L in ((TAU * t, 4.6), (TAU * (t / 12 + .3), 3)):
            d.line((x + 108, 12, x + 108 + math.sin(a) * L, 12 - math.cos(a) * L), fill=(60, 48, 48))
        for q in range(x + 12, x + 210, 24):
            if not x + 90 < q < x + 118:
                s.win(q + 9, 27, 8, 13, frame=(168, 160, 156))
                for b in (q + 11, q + 14):
                    d.line((b, 27, b, 39), fill=(70, 66, 74))
        d.rectangle((x + 95, 26, x + 121, G), fill=(74, 58, 54))  # the vault's round door shows through the hall
        s.wins.append((x + 96, 27, 25, 23, (150, 112, 64), False))
        s.glow += [("e", (x + 98, 28, x + 118, 48), (150, 156, 170), True), ("e", (x + 101, 31, x + 115, 45), (184, 190, 204), True)]
        for k in range(4):
            a = TAU * (t / 2 + k / 4)
            s.glow.append(("l", (x + 108, 38, x + 108 + math.cos(a) * 6, 38 + math.sin(a) * 6), (92, 96, 112), True))
        s.glow.append(("e", (x + 106, 36, x + 110, 40), gold, True))
        for q in range(x + 6, x + 212, 24):
            column(s, q, 24, G, shade(c, 1.12), 6)
        s.lamp(x + 108, 34, 34)
        for q in (x + 84, x + 128):
            s.torch(q, 33)
    s.ground((188, 182, 178), (160, 154, 156), "tile", r)
    for x in (0, 246, 582, 918):  # railings and gold-tipped spikes
        for q in range(x, x + 104, 5):
            if q < W:
                d.line((q, 35, q, G), fill=(54, 52, 62))
                d.point((q, 34), fill=gold)
        for y in (38, 47):
            d.line((x, y, x + 104, y), fill=(54, 52, 62))
        s.post(x + 52, 22)
    s.stroll(262, 330, (62, 60, 80), .2, hat=(38, 36, 46)), s.stroll(596, 664, (122, 74, 92), .7, hat=(236, 220, 200))
    s.stroll(470, 540, (84, 92, 122), .45, hat=(38, 36, 46), base=G + 2)


def barracks(s, r):
    t, d = s.t, s.d
    hills(s, 30, (128, 146, 158), 4, 60)
    c = (128, 124, 134)
    for x in (-30, 270, 590, 850):  # the keep's long walls
        s.box(x, 20, x + 130, G, c)
        for y in range(24, G, 5):
            for q in range(x + (y % 2) * 5, x + 128, 13):
                d.line((q, y, q + 9, y), fill=shade(c, r.choice((.84, 1.12))))
        for q in range(x, x + 130, 9):
            d.rectangle((q, 14, q + 4, 20), fill=shade(c, 1.1))
        for q in range(x + 14, x + 124, 30):
            s.win(q, 27, 4, 8, frame=(84, 80, 90))
            s.hang(q + 12, 23, 9, 14, (168, 46, 48))
    for x in (128, 470, 756):  # tents
        for q, cc in ((x, (206, 190, 158)), (x + 46, (172, 56, 54))):
            d.polygon([(q, G), (q + 20, 23), (q + 42, G)], fill=cc)
            d.polygon([(q + 20, 23), (q + 42, G), (q + 28, G)], fill=shade(cc, .76))
            d.polygon([(q + 20, 30), (q + 25, G), (q + 14, G)], fill=(66, 50, 48))
            d.line((q + 20, 23, q + 20, 15), fill=(104, 74, 54))
            s.flag(q + 21, 15, (226, 178, 72), 9, 5)
            s.wins.append((q + 17, 42, 6, 7, (236, 160, 80), False))
            s.lamp(q + 20, 42, 24)
    s.ground((172, 144, 106), (152, 124, 90), "dirt", r)
    for i, x in enumerate((70, 420, 566, 720, 944)):  # a brazier
        d.polygon([(x - 5, G - 9), (x + 5, G - 9), (x + 3, G - 5), (x - 3, G - 5)], fill=(62, 58, 66))
        for q in (-4, 4):
            d.line((x + q // 2, G - 5, x + q, G + 1), fill=(62, 58, 66))
        s.flame(x, G - 9, 6)
        s.lamp(x, G - 10, 34, FIRE, 1.0, True)
    for i, x in enumerate((236, 448, 670, 880)):  # knights at the straw men
        k = (t * 3 + i * .3) % 1
        hit = k < .25
        q = x + 22 + (1 if hit else 0)
        d.line((q, G + 1, q, G - 13), fill=(120, 84, 56))
        d.line((q - 6, G - 10, q + 6, G - 10), fill=(150, 108, 70))
        d.ellipse((q - 3, G - 12, q + 3, G - 4), fill=(226, 186, 96))
        d.ellipse((q - 2, G - 17, q + 2, G - 13), fill=(236, 204, 124))
        s.person(x + 6, (156, 162, 176), hat=(196, 202, 214), skin=(160, 166, 178))
        d.line((x + 9, G - 15, x + 11, G - 16), fill=(206, 60, 54))
        a = .1 if hit else .1 + 1.6 * min(1, (k - .25) * 2)
        d.line((x + 12, G - 7, x + 12 + math.cos(a) * 9, G - 7 - math.sin(a) * 9), fill=(236, 242, 248))
        d.line((x + 11, G - 8, x + 13, G - 6), fill=(226, 180, 80))
        if hit:
            for j in range(3):
                d.point((q - 3 + j * 3, G - 9 - j * 2 + round(k * 12)), fill=(250, 226, 150))
    for x in (20, 336, 520, 826):  # shields and swords on a rack
        d.rectangle((x, G - 13, x + 26, G - 12), fill=(112, 78, 54))
        for q in (x, x + 26):
            d.line((q, G - 15, q, G + 1), fill=(112, 78, 54))
        for k in range(3):
            q = x + 5 + k * 8
            if k % 2:
                d.ellipse((q - 3, G - 11, q + 3, G - 3), fill=(168, 46, 48), outline=(210, 214, 222))
                d.point((q, G - 7), fill=(240, 200, 100))
            else:
                d.line((q, G - 16, q, G - 4), fill=(222, 228, 236))
                d.line((q - 2, G - 14, q + 2, G - 14), fill=(226, 180, 80))


def tower(s, r):
    t, d = s.t, s.d
    hills(s, 32, (112, 106, 158), 5, 44), hills(s, 40, (88, 88, 136), 3, 30, 2)
    c, roof = (138, 126, 172), (84, 62, 150)
    for i, (x, w, top) in enumerate(((58, 26, 14), (150, 16, 24), (286, 20, 20), (420, 28, 12), (506, 16, 24), (640, 26, 14), (742, 18, 22), (846, 28, 12), (934, 16, 24))):
        for y in range(top, G):  # a tower that leans a little
            q = round(1.6 * math.sin((y - 20) / 14 + i))
            d.line((x + q, y, x + w + q, y), fill=shade(c, 1.0 if (y + i) % 5 else .86))
            d.line((x + q, y, x + 2 + q, y), fill=shade(c, 1.24))
            d.line((x + w - 4 + q, y, x + w + q, y), fill=shade(c, .7))
        q = round(1.6 * math.sin((top - 20) / 14 + i))
        h = min(top - 1, w // 2 + 6)
        d.polygon([(x - 4 + q, top), (x + w / 2 + q + 3, top - h), (x + w + 4 + q, top)], fill=roof)
        d.polygon([(x - 4 + q, top), (x + w / 2 + q + 3, top - h), (x + w * .4 + q, top)], fill=shade(roof, 1.35))
        d.line((x - 4 + q, top, x + w + 4 + q, top), fill=(226, 184, 92))
        for y in range(top + 5, G - 9, 12):
            s.win(x + w // 2 - 2, y, 4, 6, (190, 150, 255) if (y + i) % 2 else (140, 230, 240), frame=(98, 84, 130))
        s.lamp(x + w // 2, top + 9, 24, MAGIC, .9)
        d.pieslice((x + w // 2 - 4, G - 12, x + w // 2 + 4, G - 2), 180, 360, fill=(58, 44, 72))
        d.rectangle((x + w // 2 - 4, G - 7, x + w // 2 + 4, G), fill=(58, 44, 72))
    for i, x in enumerate((110, 226, 356, 474, 576, 700, 806, 896)):  # a rock floats with a crystal, or an orb on its stand
        y = 25 + round(2.5 * math.sin(TAU * t + i * 1.7))
        cc = [(120, 236, 244), (214, 140, 255), (255, 170, 220)][i % 3]
        lc = [(.4, .85, .95), MAGIC, (1.0, .5, .75)][i % 3]
        d.polygon([(x - 10, y), (x + 10, y - 1), (x + 5, y + 7), (x - 1, y + 11), (x - 6, y + 6)], fill=(108, 100, 128))
        d.line((x - 10, y, x + 10, y - 1), fill=(112, 172, 118))
        s.glow.append(("poly", [(x - 3, y - 1), (x - 1, y - 9), (x + 3, y - 1)], cc, True))
        s.glow.append(("l", (x - 2, y - 2, x - 1, y - 8), (250, 250, 255), True))
        s.lamp(x, y - 4, 24, lc, .8, False, True)
        for k in range(4):  # books and motes on their rounds
            a = TAU * (t + k / 4)
            q, z = x + math.cos(a) * 15, y - 2 + math.sin(a) * 4
            if k % 2:
                s.glow.append(("p", (q, z), cc, True))
            else:
                f = int(t * 12 + k) % 2
                d.line((q - 2, z - f, q, z, q + 2, z - f), fill=(244, 236, 214))
                d.line((q - 2, z + 1 - f, q, z + 1, q + 2, z + 1 - f), fill=(150, 62, 74))
    s.ground((118, 108, 146), (134, 124, 164), "tile", r)
    for i, x in enumerate((190, 390, 540, 780)):  # runes breathing in the floor
        k = .5 + .5 * math.sin(TAU * t + i * 1.6)
        cc = tuple(int(118 + (v - 118) * (.35 + .65 * k)) for v in (150, 240, 250))
        s.glow.append(("arc", (x - 16, G + 2, x + 16, G + 10), cc, True))
        s.glow.append(("arc", (x - 11, G + 4, x + 11, G + 9), cc, True))
        s.lamp(x, G + 5, 22, COLD, .6 * k, False, True)


def palace(s, r):
    t, d = s.t, s.d
    hills(s, 32, (142, 172, 176), 4, 66)
    c, gold = (240, 230, 216), (238, 192, 84)
    for x in (36, 366, 700):
        s.box(x, 22, x + 220, G, c)
        s.box(x - 3, 20, x + 223, 23, shade(c, 1.05))
        for q, q1, top in ((x + 14, x + 40, 14), (x + 88, x + 132, 11), (x + 180, x + 206, 14)):  # golden domes
            s.box(q, top, q1, 21, shade(c, .96))
            h = (q1 - q) // 2 - 2
            y0 = top - h * .72
            d.pieslice((q - 1, y0, q1 + 1, top + h * .72), 180, 360, fill=gold)
            d.pieslice((q + (q1 - q) * .55, y0 + 1, q1 + 1, top + h * .72), 180, 360, fill=shade(gold, .78))
            d.arc((q + 2, y0 + 1, q1 - 6, top + h * .6), 190, 270, fill=(255, 240, 180))
            d.line(((q + q1) / 2, y0 - 3, (q + q1) / 2, y0), fill=gold)
            k = (t * 2 + q * .13) % 1  # a glint slides over
            if k < .25:
                gx = q + 4 + k * 4 * (q1 - q - 8)
                s.glow += [("l", (gx - 2, top - h * .4, gx + 2, top - h * .4), (255, 255, 236), True), ("l", (gx, top - h * .4 - 2, gx, top - h * .4 + 2), (255, 255, 236), True)]
        for q in range(x + 7, x + 216, 14):
            if not x + 92 < q < x + 124:
                d.pieslice((q - 1, 26, q + 7, 34), 180, 360, fill=gold)
                s.win(q, 29, 6, 12, frame=(226, 200, 150))
            d.line((q - 4, 24, q - 4, G), fill=shade(c, .84))
        d.pieslice((x + 95, 25, x + 125, 55), 180, 360, fill=gold)
        d.pieslice((x + 98, 28, x + 122, 52), 180, 360, fill=(92, 40, 52))
        d.rectangle((x + 98, 40, x + 122, G), fill=(92, 40, 52))
        s.wins.append((x + 102, 34, 16, 16, (255, 206, 120), False))
        s.lamp(x + 110, 40, 36)
        for q in (x + 82, x + 128):
            s.hang(q, 27, 9, 15, (122, 58, 148), gold)
    s.ground((226, 216, 204), (198, 186, 182), "tile", r)
    for x in (36, 366, 700):  # the red carpet
        d.polygon([(x + 98, G), (x + 122, G), (x + 140, H), (x + 80, H)], fill=(184, 44, 56))
        d.line((x + 98, G, x + 80, H), fill=gold)
        d.line((x + 122, G, x + 140, H), fill=gold)
        for q, cc in ((x + 86, 0), (x + 130, 1)):
            s.person(q, (206, 58, 62), base=G + 1, hat=(38, 34, 42))
            d.line((q + (7 if cc else -2), G - 18, q + (7 if cc else -2), G + 1), fill=gold)
    for x in (0, 262, 592, 926):  # balustrade, roses climbing it, statues
        for q in range(x, x + 98, 6):
            d.rectangle((q + 1, 41, q + 3, G), fill=(226, 216, 206))
        s.box(x, 39, x + 98, 41, (246, 238, 226))
        rr = random.Random(x)
        for _ in range(60):
            q, y = x + rr.randint(0, 97), rr.randint(38, 49)
            d.rectangle((q, y, q + 1, y + 1), fill=rr.choice([(84, 138, 76), (70, 118, 66), (222, 84, 108), (246, 164, 176)]))
        for q in (x + 22, x + 74):
            s.box(q - 4, 34, q + 5, G, (232, 222, 210))
            d.polygon([(q - 2, 34), (q + 3, 34), (q + 2, 24), (q - 1, 24)], fill=gold)
            d.ellipse((q - 1, 19, q + 2, 23), fill=gold)
            d.line((q + 2, 26, q + 6, 20), fill=gold)
            d.line((q + 3, 34, q + 2, 24), fill=shade(gold, .7))
            s.lamp(q, 26, 18)


def _rock(s, seed, top, bottom, c, k=1.0):
    """Broken stone wherever top(x) <= y < bottom(x): blocks lit from the upper left, dark between them."""
    r, px = random.Random(seed), s.im.load()
    at = [[(gx * 13 + r.uniform(1, 12), gy * 9 + r.uniform(1, 8), r.uniform(.72, 1.18)) for gx in range(-1, W // 13 + 2)] for gy in range(-1, 8)]
    for x in range(W):
        for y in range(max(0, int(top(x))), min(G + 1, int(bottom(x)))):
            gx, gy, a, b = x // 13 + 1, y // 9 + 1, (99, 0, 0, 1), (99, 0, 0, 1)
            for j in (-1, 0, 1):
                for i in (-1, 0, 1):
                    if 0 <= gy + j < 8 and 0 <= gx + i < len(at[0]):
                        u, v, q = at[gy + j][gx + i]
                        d = math.sqrt((x - u) ** 2 + ((y - v) * 1.4) ** 2)
                        a, b = ((d, x - u, y - v, q), a) if d < a[0] else (a, (d,)) if d < b[0] else (a, b)
            v = a[3] * (1 - .022 * a[1] - .045 * a[2]) * (.55 if b[0] - a[0] < 1.3 else 1) * k
            px[x, y] = shade(c, v) + (255,)


def _teeth(s, r, xs, y, c, up=False):
    """Stalactites from y down (up: stalagmites standing on it)."""
    for x in xs:
        n, w = r.randint(7, 15), r.randint(2, 4)
        for i in range(n):
            hw, yy = w * (1 - i / n), y - i if up else y + i
            s.d.line((x - hw, yy, x + hw, yy), fill=shade(c, .78 if i % 4 == 3 else 1))
            s.d.line((x - hw, yy, x - hw * .4, yy), fill=shade(c, 1.3))
            s.d.point((x + hw, yy), fill=shade(c, .6))


CAVE = (92, 82, 98)


def cove(s, r):
    """The smugglers' cave: the sea through its arches, their goods stacked under lanterns. Nobody is about."""
    t, d = s.t, s.d
    arches = ((60, 150), (330, 452), (520, 640), (806, 912))
    for a, b in arches:  # the sea, a ship at anchor, light on the water
        d.rectangle((a - 8, 33, b + 8, G), fill=(52, 124, 150))
        d.line((a - 8, 33, b + 8, 33), fill=(128, 188, 200))
        for i in range((b - a) // 3):
            x, y, q = r.randint(a, b), r.randint(35, G - 2), math.sin(TAU * (t + r.random()))
            if q > .1:
                d.line((x, y, x + 2 + q * 3, y), fill=(150, 210, 214))
        run = round(1.3 * math.sin(TAU * t + a))
        d.line((a - 8, G - 2 + run, b + 8, G - 2 + run), fill=(230, 246, 244))
    for x in (374, 592):
        b = 34 + round(.6 * math.sin(TAU * t + x))
        d.polygon([(x - 13, b - 4), (x + 13, b - 4), (x + 9, b + 2), (x - 10, b + 2)], fill=(56, 44, 52))
        for q, h in ((-7, 10), (0, 13), (7, 9)):
            d.line((x + q, b - 5, x + q, b - 5 - h), fill=(56, 44, 52))
            d.rectangle((x + q - 3, b - 4 - h, x + q + 3, b - 8), fill=(62, 58, 74))
        s.glow.append(("p", (x + 12, b - 5), (255, 206, 110), False))

    def roof(x):  # where the rock ends: just the vault over an arch, the floor between them
        for a, b in arches:
            if a < x < b:
                q = (x - (a + b) / 2) / ((b - a) / 2)
                return 8 + 42 * (1 - math.sqrt(max(0, 1 - q * q * q * q))) + 1.5 * math.sin(x * .5) + 1.5 * math.sin(x * .21)
        return G + 1
    _rock(s, 5, lambda x: 0, roof, CAVE)
    for a, b in arches:
        _teeth(s, r, [a + 16 + i * 13 + r.randint(-3, 3) for i in range((b - a - 24) // 13)], 9, shade(CAVE, .9))
    s.ground((198, 170, 128), (176, 148, 112), "sand", r)
    for x in (12, 176, 262, 474, 668, 734, 926):  # the goods
        crate(d, x, G + 2, 14), crate(d, x + 15, G + 2, 12, (150, 106, 68)), crate(d, x + 4, G - 13, 12, (188, 140, 86))
        if x % 4:
            barrel(d, x - 11, G + 2)
        for i, c in enumerate(((172, 52, 62), (62, 92, 168), (128, 72, 150))[:1 + x % 3]):  # bolts of cloth
            d.rectangle((x + 16, G - 13 - i * 3, x + 27, G - 11 - i * 3), fill=c)
            d.line((x + 16, G - 13 - i * 3, x + 27, G - 13 - i * 3), fill=shade(c, 1.3))
            d.line((x + 19, G - 13 - i * 3, x + 19, G - 11 - i * 3), fill=(240, 204, 100))
    for x in (212, 300, 708, 776):  # kegs on their sides
        for q, b in ((0, G + 2), (13, G + 2), (6, G - 9)):
            d.ellipse((x + q, b - 12, x + q + 12, b), fill=(134, 88, 54), outline=(84, 82, 92))
            d.line((x + q + 3, b - 9, x + q + 3, b - 3), fill=(168, 116, 72))
            d.line((x + q + 6, b - 10, x + q + 6, b - 2), fill=(100, 64, 42))
            d.point((x + q + 8, b - 6), fill=(236, 190, 110))
    for x in (100, 396, 850):  # a boat drawn up
        d.polygon([(x - 24, G - 6), (x + 24, G - 6), (x + 17, G + 3), (x - 17, G + 3)], fill=(56, 104, 122))
        d.polygon([(x - 21, G - 2), (x + 21, G - 2), (x + 17, G + 3), (x - 17, G + 3)], fill=(42, 80, 100))
        d.line((x - 25, G - 7, x + 25, G - 7), fill=(204, 158, 100))
        d.line((x - 19, G - 10, x + 30, G - 7), fill=(176, 130, 84))
    for x in (38, 200, 286, 490, 690, 762, 940):  # lanterns on hooks
        d.line((x, 0, x, 20), fill=(52, 46, 56))
        d.rectangle((x - 2, 20, x + 2, 27), fill=(52, 46, 56))
        s.glow += [("r", (x - 1, 22, x + 1, 26), (255, 206, 100), True), ("p", (x, 24), (255, 250, 210), True)]
        s.lamp(x, 24, 40, WARM, 1.15, True, True)
    for i, x in enumerate((130, 560, 880)):  # crabs, the only ones home
        q = x + round(11 * math.sin(TAU * t + i * 2))
        d.rectangle((q, G + 4, q + 5, G + 6), fill=(214, 84, 56))
        d.line((q + 1, G + 3, q + 4, G + 3), fill=(244, 138, 96))
        for z in (-1, 6):
            d.point((q + z, G + 3 - int(t * 24 + z) % 2), fill=(214, 84, 56))


GILT = ((122, 70, 24), (190, 126, 34), (238, 184, 58), (255, 224, 122), (255, 248, 206))


def _hoard(x):
    return G - 7 - 5 * math.sin(x / 41 + 1) - 3 * math.sin(x / 17)


def lair(s, r):
    """The dragon's hall behind Drake's Spire: gold in drifts, lava down the walls, and a great red back that rises and falls."""
    t, d = s.t, s.d
    _rock(s, 9, lambda x: 0, lambda x: G + 1, (84, 66, 82), .92)
    for a, b in ((70, 176), (260, 350), (640, 742), (850, 930)):  # halls going on into the dark
        for x in range(a, b):
            q = (x - (a + b) / 2) / ((b - a) / 2)
            y = 11 + 39 * (1 - math.sqrt(max(0, 1 - q * q)))
            d.line((x, y, x, G), fill=(30, 22, 36))
            d.line((x, y, x, y + 2), fill=(54, 40, 56))
    _teeth(s, r, range(9, W, 23), 0, (92, 72, 88))
    for x in (40, 236, 612, 800, 946):  # lava down the wall
        for y in range(12, G):
            q = x + 1.6 * math.sin(y * .23 + x)
            k = math.sin(TAU * (y / 13 - t * 2)) + math.sin(TAU * (y / 5 - t * 3) + 1)
            s.glow += [("l", (q - 2, y, q + 2, y), (150, 40, 24), True), ("l", (q - 1, y, q + 1, y), (255, 214, 96) if k > .8 else (255, 140, 40) if k > -.4 else (226, 78, 28), True)]
        s.lamp(x, 30, 44, FIRE, 1.2, True, True)
    red = ((66, 18, 28), (120, 32, 36), (176, 52, 42), (222, 88, 56), (250, 150, 92))
    breath = 1.6 * math.sin(TAU * t)

    def part(cx, cy, rx, ry):  # a rounded, scaled piece of it
        for y in range(int(cy - ry), min(G + 1, int(cy + ry) + 1)):
            hw = rx * math.sqrt(max(0, 1 - ((y - cy) / ry) ** 2))
            for x in range(int(cx - hw), int(cx + hw) + 1):
                u, v = (x - cx) / rx, (y - cy) / ry
                k = 2.7 - 1.3 * v - .4 * u - (.9 if (x + (y // 2 % 2) * 2) % 4 == 0 and y % 2 else 0) + ((x + y) % 2 - .5) * .5
                d.point((x, y), fill=red[max(0, min(4, int(k)))])
    x = 404  # it lies there asleep
    for i in range(26):  # tail
        q = i / 25
        part(x + 74 + 46 * q, 42 - 10 * math.sin(q * 2.4) + 6 * q, 8 * (1 - q) + 1.5, 7 * (1 - q) + 1.5)
    part(x + 52, 40, 27, 15), part(x + 14, 37 - breath * .6, 38, 19 + breath * .6)
    for i in range(24):  # neck
        q = i / 23
        part(x - 14 - 50 * q, 33 - breath * (1 - q) * .5 + 8 * q * q, 13 - 6 * q, 12 - 5 * q)
    for i in range(11):  # plates down its back
        q = x - 52 + i * 12
        y = 33 - 15 * math.sin(max(0, min(1, (i + 1) / 11)) * math.pi) - breath * .5
        d.polygon([(q - 3, y + 6), (q + 3, y + 6), (q + 4, y)], fill=red[1])
        d.line((q - 2, y + 5, q + 4, y), fill=red[4])
    w = (x + 24, 2 - breath)  # the folded wing
    tips = [(x + 60, 8 - breath * .6), (x + 78, 20), (x + 76, 34), (x + 54, 41)]
    web = [(x - 2, 28 - breath), w]
    for i, (a, b) in enumerate(tips):
        web.append((a, b))
        if i < 3:
            e, f = tips[i + 1]
            web.append((((a + e) / 2) * .84 + w[0] * .16, ((b + f) / 2) * .84 + w[1] * .16))
    d.polygon(web, fill=(104, 28, 38))
    for a, b in tips:
        d.line((*w, a, b), fill=red[3])
    d.line((x - 2, 28 - breath, *w), fill=red[3], width=3)
    d.line((x - 3, 27 - breath, w[0] - 1, w[1]), fill=red[4])
    part(x + 44, 45, 15, 10)
    px = s.im.load()
    for x in range(W):  # the gold, drifted against the walls
        for y in range(int(_hoard(x)), G + 1):
            q = ((x * 7 + y * 13 + (x // 3) * (y // 2) * 5) % 17) / 17
            v = 1.1 + 2.3 * q + (1.2 if y < _hoard(x) + 1 else 0) - (y - _hoard(x)) * .05
            px[x, y] = GILT[max(0, min(4, int(v)))] + (255,)
    X = 338
    y = _hoard(X - 6) - 5 + breath * .4  # its head, chin on the gold
    for a, b in ((8, -6), (12, -2)):
        d.line((X + 4, y - 4, X + a + 9, y + b - 6), fill=(234, 206, 156), width=2)
    d.polygon([(X + 11, y - 6), (X + 3, y - 8), (X - 6, y - 3), (X - 18, y - 3), (X - 23, y + 1), (X - 20, y + 6), (X + 9, y + 6)], fill=red[2])
    d.line((X + 11, y - 6, X + 3, y - 8, X - 6, y - 3, X - 18, y - 3, X - 23, y + 1), fill=red[4])
    d.line((X - 20, y + 4, X + 4, y + 3), fill=red[0])
    for a in range(-18, 2, 4):
        d.line((X + a, y + 4, X + a, y + 5), fill=(255, 244, 214))
    d.line((X - 5, y - 1, X, y - 1), fill=(40, 12, 16))
    d.point((X - 20, y), fill=(40, 12, 16))
    for i in range(6):  # smoke off its nose
        q = (t * 2 + i / 6) % 1
        z, a, b = 1 + 2 * q, X - 24 - 12 * q + 2 * math.sin(q * 7 + i), y - 2 - 26 * q
        d.ellipse((a - z, b - z, a + z, b + z), fill=tuple(int(v + (w - v) * (1 - q) * .7) for v, w in zip((34, 26, 40), (206, 190, 196))))
    s.ground(GILT[1], GILT[2], "coins", r, GILT[3])
    for i in range(520):  # coins by themselves, brighter
        x, y = r.randrange(W), r.randrange(G - 6, H)
        if y > _hoard(x):
            d.line((x, y, x + 1 + i % 2, y), fill=GILT[3 + (i % 5 == 0)])
            d.line((x, y + 1, x + 2, y + 1), fill=GILT[0])
    for i in range(90):
        x, y = r.randrange(W), r.randrange(G - 4, H)
        if y > _hoard(x):
            s.glow.append(("r", (x, y, x + 1, y + 1), ((255, 90, 110), (90, 226, 140), (110, 186, 255), (214, 150, 255), (244, 255, 255))[i % 5], True))
    for i in range(70):  # winks
        x, y, ph = r.randrange(W), r.randrange(G - 5, H - 2), r.random()
        if y > _hoard(x) and math.sin(TAU * (t * 2 + ph)) > .8:
            s.glow += [("l", (x - 1, y, x + 1, y), (255, 244, 190), True), ("l", (x, y - 1, x, y + 1), (255, 255, 240), True)]
    for x in (20, 206, 262, 540, 690, 772, 884):  # chests, cups and swords in it
        b = G + 3
        s.box(x, b - 9, x + 17, b, (134, 60, 48))
        d.polygon([(x, b - 10), (x + 17, b - 10), (x + 19, b - 17), (x - 2, b - 17)], fill=(104, 42, 40))
        d.line((x - 2, b - 17, x + 19, b - 17), fill=GILT[3])
        for q in range(x + 1, x + 17, 2):
            d.rectangle((q, b - 12 - q % 3, q + 1, b - 10), fill=GILT[2 + q % 3])
        for q in (x, x + 8, x + 16):
            d.line((q, b - 9, q, b), fill=GILT[3])
        q = x + 32
        d.line((q, b, q + 5, b - 22), fill=(214, 224, 240))
        d.line((q + 1, b, q + 6, b - 22), fill=(130, 140, 166))
        d.line((q + 1, b - 19, q + 9, b - 17), fill=GILT[3])
        d.polygon([(x - 15, b - 9), (x - 7, b - 9), (x - 9, b - 4), (x - 13, b - 4)], fill=GILT[2])
        d.line((x - 15, b - 9, x - 7, b - 9), fill=GILT[4])
        d.line((x - 11, b - 4, x - 11, b), fill=GILT[2])
        d.line((x - 14, b, x - 8, b), fill=GILT[3])
    for x in range(30, W, 118):
        s.lamp(x, G, 60, WARM, .55, False, True)


PLACES = dict(farmstead=farmstead, docks=docks, guardhouse=guardhouse, market=market, warehouses=warehouses, estate=estate,
              bank=bank, barracks=barracks, tower=tower, palace=palace, cove=cove, lair=lair)
MORE = {}  # other skills' places drawn with this kit and light (brew_strip.py adds Herblore's, shrine_strip.py Devotion's)
VEIL = {"tower": (88, 48, 150, 62)}  # over the sky: colour and alpha
HAZE = {"market": .2, "warehouses": .2, "guardhouse": .2, "cove": .04, "lair": 0}  # how far the busy ones sink back


def draw(place, t):
    s = Scene(t)
    (PLACES.get(place) or MORE[place])(s, random.Random(place))
    for i, (x, y) in enumerate(s.smoke):
        for k in range(3 if i % 3 == 0 else 0):
            p = (t + k / 3 + i * .21) % 1
            q, X, Y = 1 + p * 1.6, x + p * 6 + math.sin(p * 6), y - p * 12
            s.d.ellipse((X - q, Y - q, X + q, Y + q), fill=(212, 210, 216, int(150 * (1 - p))))
    return s


# ---------------------------------------------------------------- the light

def _pool(x, y, r, c, k):
    """A lamp's light: a ball round it, and a pool on the ground."""
    g = np.clip(1 - fs._dist(x, y) / r, 0, 1)
    p = np.clip(1 - fs._dist(x, G + 10, 3.2) / (r * 1.1), 0, 1) * (.55 if y > 10 else 0)
    return np.array(c) * (k * (1.15 * g * g + .8 * p * p))[..., None]


@lru_cache(None)
def _steady(place, look):
    """The light that never changes: the sky's, the low sun's or moon's, and the lamps that don't flicker."""
    _, amb, (sx, sc, strength), lamps = fs.LOOKS[look]
    light = np.array(amb) + np.array(sc) * strength * np.clip(1 - fs._dist(sx, 26, 1.6) / 420, 0, 1)[..., None]
    light = light * (1 - .16 * np.clip((fs.YY - 62) / 10, 0, 1))[..., None]
    for x, y, r, c, k, always, moves in draw(place, 0).lamps:
        if not moves and lamps > 0:
            light = light + _pool(x, y, r, c, k * lamps)
    return light


def _own_light(d, place, look, s):
    """What gives its own light: lit windows, flames, orbs and runes; through a ballroom's or bank's glass, dimmed by day."""
    _, amb, _, lamps = fs.LOOKS[look]
    for i, (x, y, w, h, c, always) in enumerate(s.wins):
        if always or lamps > .7 and i % 7 != 3 or lamps > .3 and i % 3 == 0:
            d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)
            if h > 5 and w < 9:
                d.line((x + w // 2, y, x + w // 2, y + h - 1), fill=shade(c, .66))
                d.line((x, y + h // 2, x + w - 1, y + h // 2), fill=shade(c, .66))
    shapes = {"e": d.ellipse, "r": d.rectangle, "p": d.point, "l": d.line, "poly": d.polygon}
    for kind, p, c, always in s.glow:
        if not always and lamps < .3:
            continue
        if place in ("estate", "bank"):
            c = shade(c, .82) if look == "night" else tuple(int(v * min(1, a)) for v, a in zip(c, amb))
        if kind == "arc":
            d.ellipse(p, outline=c)
        else:
            shapes[kind](p, fill=c)


def frame(place, look, t):
    """The whole strip at t (0-1 round its loop), the sky see-through."""
    s = draw(place, t)
    stops, _, _, lamps = fs.LOOKS[look]
    light = _steady(place, look)
    for x, y, r, c, k, always, moves in s.lamps:
        k *= max(lamps, .45) if always else lamps
        if moves and k > .02:
            light = light + _pool(x, y, r, c, k)
    a = np.asarray(s.im).astype(np.float64)
    col = a[..., :3] * light
    col = col + (np.array(stops[2], np.float64) - col) * np.where(fs.YY < G, HAZE.get(place, .1), 0)[..., None]
    lit = Image.fromarray(np.dstack([np.clip(col, 0, 255), a[..., 3]]).astype(np.uint8), "RGBA")
    _own_light(ImageDraw.Draw(lit), place, look, s)
    px = np.asarray(lit)
    out = np.dstack([fs._dither(px[..., :3].astype(np.float64)), px[..., 3]])
    out[px[..., 3] == 0] = VEIL.get(place, 0)
    return out


MOTES = {"tower": (206, 170, 255), "farmstead": (222, 255, 130), "estate": (222, 255, 130)}  # drifting sparks, fireflies


def fx(places, jobs=JOBS, sheet="farmstrip_%s_%s"):
    """Spec name -> its BackdropFx loops, as farm_strip.fx(), for these places (backdrops.py draws one per job).
    sheet: what the pictures are called; jobs: place -> the ids that show it."""
    from .farm_chores import _boxes
    out = {}
    pic = lambda a: Image.fromarray(a.copy(), "RGBA")
    for place in places:
        for look in fs.LOOKS:
            name = sheet % (place, look)
            fr = np.stack([frame(place, look, i / FRAMES) for i in range(FRAMES)])
            still = fr[0].copy()
            loops = []
            for i, (a, b, c, d) in enumerate(_boxes((fr != fr[0]).any(axis=(0, 3)))):
                loops.append(("%s_%d" % (name, i), a, b, FPS, [pic(f[b:d, a:c]) for f in fr]))
                still[b:d, a:c] = 0  # only the loops draw where it moves
            loops.insert(0, (name, 0, 0, FPS, [pic(still)]))
            if place in MOTES and (place == "tower" or look in ("night", "dusk")):
                loops += [(name + "_motes", x, 10, FPS, motes(place, look, MOTES[place])) for x in range(0, W, MOTE_W)]
            for job in jobs[place]:
                out["farmstrip_%s_living_%s" % (job, look)] = {"scene_w": W, "scene_h": H, "loops": loops}
    return out
