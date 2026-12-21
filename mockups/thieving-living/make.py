"""Mockup: Thieving in "living light": the alley behind the job list redrawn, and a scene for each job's place (Thieving
has no job scenes today), all at night, lit per pixel by moonlight and their own lamps, ordered-dithered per channel
(11 levels), as 4 s loops.

The 28 jobs share 10 places (a job's place fades in while you work it, like a tree's forest or a fishing spot's water):
  farmstead   Farmer, Farmhouse Chest            docks         Fisherman, Tackle Box
  guardhouse  Guard, Guardhouse Chest            market        Merchant, Townhouse, Merchant's Strongbox
  warehouses  Courier, Warehouse                 estate        Noble, Noble's Coffer, Noble Estate
  bank        Banker, Bank Vault                 barracks      Knight, Barracks Armoury, Knight's Footlocker
  tower       Archmage, Archmage's Tower         palace        Royal Treasurer, Royal Strongbox, Royal Treasury
Everything moves: lamps and torches flicker and throw warm pools, lit windows come and go, clouds slide over the moon,
stars twinkle, and each place has its own life (see each draw function).
Run: python3 mockups/thieving-living/make.py   (Pillow + numpy)
"""

import base64
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.backdrop_kit import bricks, planks  # noqa: E402
from art.backdrop_styles import BAYER, dsin  # noqa: E402
from art.core import hexc  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
W, H, G = 432, 150, 132          # G: the ground line
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
WARM, TORCH, COLD, MAGIC = (1.0, 0.72, 0.42), (1.0, 0.55, 0.25), (0.6, 0.7, 1.0), (0.7, 0.45, 1.0)
JOBS = {
    "farmstead": ["npc_farmer", "chest_farmhouse"], "docks": ["npc_fisherman", "chest_tackle_box"],
    "guardhouse": ["npc_guard", "chest_guardhouse"], "market": ["npc_merchant", "breakin_townhouse", "chest_strongbox"],
    "warehouses": ["npc_courier", "breakin_warehouse"], "estate": ["npc_noble", "chest_noble_coffer", "breakin_estate"],
    "bank": ["npc_banker", "heist_bank_vault"], "barracks": ["npc_knight", "breakin_barracks", "chest_footlocker"],
    "tower": ["npc_archmage", "heist_wizard_tower"],
    "palace": ["npc_treasurer", "chest_royal_strongbox", "heist_royal_treasury"],
}


def c(h):
    return hexc(h)[:3]


class Scene:
    """A night scene: albedo (unlit), emissive pixels (lit windows, flames: their own light), lights that pool."""

    ambient = (0.48, 0.48, 0.72)
    moon = (330, 24)

    def __init__(self, name):
        self.name = name
        self.rng = random.Random("thieving-living-" + name)
        self.img = Image.new("RGB", (W, H))
        self.em = Image.new("L", (W, H))
        self.d, self.e = ImageDraw.Draw(self.img), ImageDraw.Draw(self.em)
        self.lights = []      # (x, y, rx, ry, rgb, strength, flicker phase or None)
        self.stars = []
        self.wins = []        # lit windows that may go dark now and then: (box, phase)
        self.skyrow = None
        self.draw()
        a = np.asarray(self.img).astype(np.int64)  # where the sky still shows (clouds and twinkles only there)
        self.skymask = (np.abs(a - self.skyrow[:, None, :]).sum(-1) == 0) if self.skyrow is not None else np.zeros((H, W), bool)
        self.stars = [st for st in self.stars if self.skymask[st[1], st[0]]]

    # ---------------------------------------------------------------- kit
    def sky(self, top="#0e0c22", bot="#2a2444", stars=40, moon=True):
        rows = []
        for y in range(H):
            k = y / (H - 1)
            rows.append(tuple(int(a + (b - a) * k) for a, b in zip(c(top), c(bot))))
            self.d.line([0, y, W, y], fill=rows[-1])
        self.skyrow = np.array(rows, np.int64)
        for _ in range(stars):
            p = (self.rng.randint(0, W - 1), self.rng.randint(0, 70))
            self.d.point(p, fill=c("#c8c8e0"))
            self.e.point(p, fill=255)
            self.stars.append(p + (self.rng.random(),))
        if moon:
            mx, my = self.moon
            self.d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=c("#f0ecd8"))
            self.e.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=255)
            self.d.point((mx - 2, my - 1), fill=c("#d8d0b8"))
            self.d.point((mx + 3, my + 2), fill=c("#d8d0b8"))

    def window(self, x, y, w=6, h=8, lit=True, col="#ffc870", flick=True):
        self.d.rectangle([x - 1, y - 1, x + w, y + h], fill=c("#1a1420"))
        if lit:
            self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=c(col))
            self.e.rectangle([x, y, x + w - 1, y + h - 1], fill=255)
            self.d.line([x + w // 2, y, x + w // 2, y + h - 1], fill=c("#3a2a20"))
            self.d.line([x, y + h // 2, x + w - 1, y + h // 2], fill=c("#3a2a20"))
            self.lights.append((x + w / 2, y + h + 6, 22, 16, WARM, 0.35, None))
            if flick:
                self.wins.append(((x, y, x + w - 1, y + h - 1), self.rng.random()))
        else:
            self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=c("#22202e"))
            self.d.line([x + w // 2, y, x + w // 2, y + h - 1], fill=c("#14121c"))

    def house(self, x, w, h, wall="#3a3446", roof="#2a2234", wins=2, rows=1, base=G):
        top = base - h
        self.d.rectangle([x, top, x + w, base], fill=c(wall))
        self.d.polygon([(x - 3, top), (x + w // 2, top - 10), (x + w + 3, top)], fill=c(roof))
        for r in range(rows):
            for k in range(wins):
                wx_ = x + 5 + k * ((w - 10) // max(1, wins - 1) if wins > 1 else 0) - (3 if wins > 1 and k == wins - 1 else 0)
                self.window(int(wx_), top + 6 + r * 16, lit=self.rng.random() < 0.6)

    def flame(self, x, y, k=1.0, col=TORCH, size=3):
        """A torch or lamp flame: emissive, with a flickering pool (drawn per frame in post)."""
        self.lights.append((x, y, 46 * k, 34 * k, col, 0.9 * k, self.rng.random()))
        self.flames = getattr(self, "flames", []) + [(x, y, size)]

    def torch(self, x, y):
        self.d.line([x, y + 2, x, y + 9], fill=c("#4a3420"), width=2)
        self.d.rectangle([x - 2, y, x + 2, y + 2], fill=c("#2a2a2e"))
        self.flame(x, y - 2)

    def lamp_post(self, x, top, base=G, col=WARM):
        self.d.line([x, top + 4, x, base], fill=c("#1e1e26"), width=2)
        self.d.rectangle([x - 3, top - 4, x + 3, top + 4], fill=c("#1e1e26"))
        self.d.rectangle([x - 2, top - 3, x + 2, top + 3], fill=c("#ffe0a0"))
        self.e.rectangle([x - 2, top - 3, x + 2, top + 3], fill=255)
        self.lights.append((x, top + 30, 50, 44, col, 0.75, self.rng.random()))

    def cobbles(self, top=G, a="#2a2434", b="#342c3e"):
        self.d.rectangle([0, top, W, H], fill=c("#201a28"))
        for y in range(top + 1, H, 4):
            for x in range((y // 4) % 2 * 4, W, 8):
                self.d.ellipse([x, y, x + 6, y + 2], fill=c(self.rng.choice([a, b])))

    # ---------------------------------------------------------------- per frame
    def dyn(self, d, e, t):
        """Things that move, drawn before lighting (lit like the rest)."""

    def post(self, d, t):
        """Things drawn over the lit frame (sparks, steam, twinkles)."""

    def frame(self, t):
        img, em = self.img.copy(), self.em.copy()
        d, e = ImageDraw.Draw(img), ImageDraw.Draw(em)
        for (x0, y0, x1, y1), ph in self.wins:  # now and then a window goes dark (someone took the candle away)
            if (t + ph) % 1 < 0.12:
                d.rectangle([x0, y0, x1, y1], fill=c("#22202e"))
                e.rectangle([x0, y0, x1, y1], fill=0)
        mx, my = self.moon
        self.dyn(d, e, t)
        alb = np.asarray(ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.35)).enhance(1.2)).astype(np.float64)
        emk = np.asarray(em).astype(np.float64)[..., None] / 255.0
        emk = emk * (alb.sum(-1, keepdims=True) > 360)  # a light painted over (a wall in front) no longer glows
        L = np.zeros((H, W, 3)) + np.array(self.ambient)
        gx, gy = (XX - mx) / 160, (YY - my) / 90
        L += (np.clip(1 - np.sqrt(gx * gx + gy * gy), 0, 1) * 0.35)[..., None] * np.array(COLD)
        for x, y, rx, ry, col, k, ph in self.lights:
            f = 1.0 if ph is None else 1 + 0.14 * math.sin(TAU * (t * 3 + ph)) + 0.07 * math.sin(TAU * (t * 7 + ph * 3))
            px, py = (XX - x) / rx, (YY - y) / ry
            p = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
            L += (p * p * k * f)[..., None] * np.array(col)
        rgb = alb * L * (1 - emk) + alb * 1.05 * emk
        clouds = Image.new("L", (W, H))  # thin clouds drifting across the sky, dimming what's behind
        cd = ImageDraw.Draw(clouds)
        for k in range(3):
            x = (-80 + ((t + k / 3) % 1) * (W + 160))
            y = 14 + k * 9
            cd.ellipse([x - 40, y - 5, x + 40, y + 5], fill=90)
            cd.ellipse([x - 22, y - 8, x + 18, y + 3], fill=110)
        ck = np.asarray(clouds).astype(np.float64)[..., None] / 255.0 * self.skymask[..., None]
        rgb = rgb * (1 - ck * 0.6) + np.array([70.0, 70, 96]) * ck * 0.5
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
        od = ImageDraw.Draw(out)
        for sx, sy, ph in self.stars:  # twinkling
            if math.sin(TAU * (t * 2 + ph)) > 0.7:
                od.point((sx, sy), fill=(255, 255, 255))
        for k, (fx, fy, s) in enumerate(getattr(self, "flames", [])):  # flames dancing
            ph = (k * 0.37) % 1
            h = s + (1 if math.sin(TAU * (t * 3 + ph)) > 0 else 0)
            od.point((fx, fy), fill=(255, 240, 170))
            od.line([fx, fy - 1, fx + (1 if math.sin(TAU * (t * 5 + ph)) > 0.3 else 0), fy - h], fill=(255, 170, 60))
            od.point((fx - 1, fy), fill=(255, 120, 40))
            od.point((fx + 1, fy), fill=(255, 120, 40))
        self.post(od, t)
        e_ = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
        out.putalpha(Image.fromarray(((e_ * e_ * (3 - 2 * e_)) * 255).astype(np.uint8), "L"))
        return out


def walker(d, x, y, t, body="#2a2a3a", spear=False, helm="#6a6a78"):
    """A small figure seen from the side (y: feet), legs scissoring."""
    s = 1 if math.sin(TAU * t * 4) > 0 else -1
    d.line([x, y - 4, x - s, y], fill=c(body))
    d.line([x, y - 4, x + s, y], fill=c(body))
    d.rectangle([x - 1, y - 10, x + 1, y - 4], fill=c(body))
    d.rectangle([x - 1, y - 13, x + 1, y - 11], fill=c(helm))
    if spear:
        d.line([x + 2, y - 16, x + 2, y - 2], fill=c("#8a8a92"))


def flag(d, x, y, t, col, w=10, h=6):
    """A banner flapping from a pole top at (x, y)."""
    d.line([x, y, x, y + 22], fill=c("#2a2a2e"))
    pts = []
    for k in range(w + 1):
        pts.append((x + k, y + 1 + 1.2 * math.sin(TAU * t * 2 - k * 0.5) * k / w))
    for k in range(w, -1, -1):
        pts.append((x + k, y + 1 + h + 1.2 * math.sin(TAU * t * 2 - k * 0.5) * k / w))
    d.polygon(pts, fill=c(col))


# ======================================================================== the places

class Alley(Scene):
    """The skill backdrop: today's alley (rooftops, brick walls, laundry, a door with a sign, a lantern, wet cobbles),
    with the laundry swaying, the sign creaking, the lantern's pool flickering, puddles rippling and a cat on the wall."""
    moon = (250, 16)

    def draw(self):
        self.sky()
        r = self.rng
        x = 112
        while x < 320:  # far rooftops through the gap, a few lit windows and chimneys
            w, h = r.randint(16, 28), r.randint(22, 48)
            top = 118 - h
            self.d.rectangle([x, top, x + w, 130], fill=c("#2a2640"))
            self.d.polygon([(x - 2, top), (x + w // 2, top - 12), (x + w + 2, top)], fill=c("#242036"))
            if r.random() < 0.5:
                self.d.rectangle([x + w - 9, top - 18, x + w - 4, top - 4], fill=c("#242036"))
            for _ in range(r.randint(0, 2)):
                self.window(x + r.randint(3, max(4, w - 9)), top + r.randint(6, max(7, h - 14)), 4, 5, lit=r.random() < 0.7)
            x += w + r.randint(0, 6)
        self.lw, self.rw = 118, 316
        bricks(self.d, 0, 12, self.lw, G, ["#4a4058", "#443a52", "#3e344c"], "#262034", r)
        bricks(self.d, self.rw, 18, W, G, ["#4a4058", "#443a52", "#3e344c"], "#262034", r)
        self.d.rectangle([self.lw, 12, self.lw + 2, G], fill=c("#1e1828"))
        self.window(self.lw - 60, 40, 12, 14)
        self.window(self.rw + 46, 52, 12, 14, lit=False)
        self.window(self.rw + 92, 36, 12, 14)
        dx = self.rw + 54 - 40
        self.d.rectangle([dx, 100, dx + 16, G], fill=c("#3a2818"))
        self.d.pieslice([dx, 92, dx + 16, 108], 180, 360, fill=c("#3a2818"))
        for k in range(dx + 3, dx + 16, 4):
            self.d.line([k, 98, k, G - 1], fill=c("#4a3420"))
        self.d.point((dx + 12, 116), fill=c("#e0b050"))
        self.sign = (dx - 8, 88)
        self.d.line([dx - 10, 88, dx - 1, 88], fill=c("#2a2a2e"))
        self.d.line([self.lw, 60, self.lw + 8, 60], fill=c("#2a2a2e"))
        self.lamp = (self.lw + 8, 60)
        self.lights.append((self.lw + 8, 72, 70, 60, WARM, 1.3, 0.2))
        self.cobbles()
        self.puddles = [(r.randint(140, 300), r.randint(136, 146), r.randint(6, 12)) for _ in range(6)]
        for x0, y0, w in self.puddles:
            self.d.ellipse([x0, y0, x0 + w, y0 + 2], fill=c("#3a3450"))
        for x0, y0 in ((92, G - 12), (100, G - 12), (96, G - 24)):  # barrels by the left wall
            self.d.rectangle([x0, y0, x0 + 10, y0 + 11], fill=c("#7a5430"))
            self.d.line([x0, y0 + 2, x0 + 10, y0 + 2], fill=c("#4a4a52"))
            self.d.line([x0, y0 + 9, x0 + 10, y0 + 9], fill=c("#4a4a52"))
            self.d.line([x0 + 3, y0, x0 + 3, y0 + 11], fill=c("#5a3e24"))
        for x0, y0, w in ((326, G - 12, 12), (338, G - 10, 10), (330, G - 22, 10)):  # crates by the door
            self.d.rectangle([x0, y0, x0 + w, y0 + w], fill=c("#8a6438"))
            self.d.rectangle([x0 + 1, y0 + 1, x0 + w - 1, y0 + w - 1], outline=c("#5a4024"))
            self.d.line([x0 + 1, y0 + 1, x0 + w - 1, y0 + w - 1], fill=c("#5a4024"))

    def dyn(self, d, e, t):
        lw, rw = self.lw, self.rw
        sway = 1.5 * math.sin(TAU * t)
        for k in range(lw, rw + 1):  # the laundry line and its washing, swaying
            q = (k - lw) / (rw - lw)
            d.point((k, int(30 + 14 * 4 * q * (1 - q) + sway * 4 * q * (1 - q))), fill=c("#8a809a"))
        for k, col in ((0.22, "#a84a5a"), (0.4, "#e8e0d0"), (0.62, "#5a7aaa"), (0.78, "#d8c080")):
            cx = lw + (rw - lw) * k
            cy = 30 + 14 * 4 * k * (1 - k) + sway * 4 * k * (1 - k)
            sk = 1.2 * math.sin(TAU * t + k * 4)
            d.polygon([(cx - 4, cy), (cx + 4, cy), (cx + 4 + sk, cy + 9), (cx - 4 + sk, cy + 9)], fill=c(col))
        sx, sy = self.sign  # the sign creaking
        a = 1.5 * math.sin(TAU * t)
        d.line([sx - 4, sy, sx - 4 + a * 0.3, sy + 3], fill=c("#2a2a2e"))
        d.line([sx + 4, sy, sx + 4 + a * 0.3, sy + 3], fill=c("#2a2a2e"))
        d.rectangle([sx - 6 + a, sy + 3, sx + 6 + a, sy + 11], fill=c("#7a5a32"))
        d.ellipse([sx - 3 + a, sy + 5, sx + 3 + a, sy + 9], fill=c("#e0b050"))  # a coin purse painted on it
        lx, ly = self.lamp  # the lantern on its bracket
        d.line([lx, ly, lx, ly + 3], fill=c("#2a2a2e"))
        d.rectangle([lx - 3, ly + 3, lx + 3, ly + 12], fill=c("#2a2a2e"))
        d.rectangle([lx - 2, ly + 5, lx + 2, ly + 10], fill=c("#ffd890"))
        e.rectangle([lx - 2, ly + 5, lx + 2, ly + 10], fill=255)
        p = (t * 1) % 1  # a cat walking along the left wall's top, then sitting
        cx = 10 + min(p, 0.6) / 0.6 * 80
        cy = 11
        d.rectangle([cx - 4, cy - 3, cx + 3, cy], fill=c("#14101a"))
        d.rectangle([cx + 2, cy - 5, cx + 5, cy - 2], fill=c("#14101a"))
        d.point((cx + 2, cy - 6), fill=c("#14101a"))
        d.point((cx + 5, cy - 6), fill=c("#14101a"))
        d.line([cx - 4, cy - 2, cx - 8, cy - 6 + 2 * math.sin(TAU * t * 2)], fill=c("#14101a"))
        d.point((cx + 4, cy - 4), fill=c("#c8e060"))
        e.point((cx + 4, cy - 4), fill=255)

    def post(self, d, t):
        for k, (x0, y0, w) in enumerate(self.puddles):  # drips rippling the puddles
            p = (t * 2 + k * 0.3) % 1
            r = 1 + p * w / 2
            if p < 0.8:
                d.ellipse([x0 + w / 2 - r, y0 + 1 - r / 4, x0 + w / 2 + r, y0 + 1 + r / 4], outline=(140, 130, 170))


class Farmstead(Scene):
    """A farmhouse at night: a lit window and a porch lantern, a barn, hay, a fence, the wheat swaying, a scarecrow,
    fireflies over the field and a dog asleep by the door, its tail thumping."""
    moon = (90, 22)

    def draw(self):
        self.sky("#0c1424", "#24304a", 50)
        r = self.rng
        self.d.polygon([(0, 110), (120, 98), (260, 104), (432, 96), (432, G), (0, G)], fill=c("#1e2a24"))
        self.d.rectangle([0, 118, W, G], fill=c("#3a3a22"))  # the field
        self.house(230, 70, 44, "#6a5a48", "#4a2a24", wins=2)
        self.d.rectangle([258, 108, 270, G], fill=c("#3a2618"))  # door
        self.d.rectangle([226, 104, 304, 106], fill=c("#4a3420"))  # porch roof
        self.lamp_post(232, 100, G)
        self.d.rectangle([330, 80, 400, G], fill=c("#7a2e24"))  # barn
        self.d.polygon([(324, 80), (365, 58), (406, 80)], fill=c("#4a2420"))
        self.d.rectangle([352, 100, 378, G], fill=c("#3a1a14"))
        self.d.line([352, 100, 378, G], fill=c("#c8b8a0"))
        self.d.line([378, 100, 352, G], fill=c("#c8b8a0"))
        for x0 in (410, 418):
            self.d.ellipse([x0 - 6, G - 8, x0 + 6, G + 2], fill=c("#b89a4a"))  # hay
        for x in range(0, 220, 10):  # fence
            self.d.line([x, G - 8, x, G], fill=c("#5a4a32"))
        self.d.line([0, G - 6, 220, G - 6], fill=c("#5a4a32"))
        self.d.line([0, G - 3, 220, G - 3], fill=c("#5a4a32"))
        self.wheat = [(x, r.randint(6, 10), r.random()) for x in range(2, 222, 3)]
        self.d.rectangle([0, G, W, H], fill=c("#2a2418"))
        self.flies = [(r.uniform(10, 210), r.uniform(96, 124), r.random()) for _ in range(10)]

    def dyn(self, d, e, t):
        for x, h, ph in self.wheat:
            s = 1.5 * math.sin(TAU * t - x * 0.03 + ph)
            d.line([x, G - 9, x + s, G - 9 - h], fill=c("#c8a84a"))
            d.point((x + s, G - 10 - h), fill=c("#e8c860"))
        s = 0.8 * math.sin(TAU * t)  # the scarecrow, its sleeves flapping
        d.line([150, G - 9, 150, G - 36], fill=c("#5a4a32"))
        d.line([140, G - 28, 160, G - 28 + s], fill=c("#6a5a8a"), width=2)
        d.ellipse([146, G - 42, 154, G - 34], fill=c("#d8b860"))
        d.polygon([(144, G - 40), (150, G - 48), (156, G - 40)], fill=c("#4a3a2a"))
        tail = 2 * math.sin(TAU * t * 4)  # the dog asleep on the porch
        d.ellipse([280, G - 6, 294, G], fill=c("#8a6a42"))
        d.ellipse([290, G - 8, 297, G - 2], fill=c("#8a6a42"))
        d.line([280, G - 3, 276, G - 5 + tail], fill=c("#8a6a42"), width=2)

    def post(self, d, t):
        for x0, y0, ph in self.flies:
            p = 0.5 + 0.5 * math.sin(TAU * (t * 2 + ph))
            if p > 0.4:
                d.point((x0 + 6 * math.sin(TAU * (t + ph)), y0 + 3 * math.sin(TAU * (t * 2 + ph))), fill=(220, 255, 120))


class Docks(Scene):
    """A wooden pier at night: moonlit water rippling with the moon's path, a moored boat bobbing, crates and nets,
    a lamp at the pier's end with its reflection, a far lighthouse sweeping its beam."""
    moon = (300, 20)

    def draw(self):
        self.sky("#0a1226", "#1e2c48", 50)
        self.d.rectangle([0, 86, W, H], fill=c("#14223a"))  # the sea
        self.d.polygon([(0, 86), (60, 78), (110, 86)], fill=c("#162030"))  # far headland and lighthouse
        self.d.rectangle([58, 58, 64, 80], fill=c("#c8c0b0"))
        self.d.rectangle([58, 64, 64, 66], fill=c("#a83a2a"))
        self.d.rectangle([57, 52, 65, 58], fill=c("#ffe8a0"))
        self.e.rectangle([57, 52, 65, 58], fill=255)
        planks(self.d, 160, 112, W, 120, ["#6a4e32", "#5e442a", "#725436"], self.rng, 6)  # the pier
        self.d.line([160, 112, W, 112], fill=c("#8a6a44"))
        for x in range(168, W, 30):
            self.d.rectangle([x, 120, x + 4, H], fill=c("#3a2a1a"))
        for x0, y0, w, h in ((300, 100, 14, 12), (316, 104, 10, 8), (380, 98, 16, 14)):
            self.d.rectangle([x0, y0, x0 + w, 112], fill=c("#7a5a34"))
            self.d.line([x0, y0, x0 + w, y0], fill=c("#a07a48"))
            self.d.line([x0, y0, x0 + w, 112], fill=c("#5a4024"))
        for k in range(8):  # nets hung on a rack
            self.d.line([240 + k * 3, 92, 238 + k * 3, 112], fill=c("#8a8070"))
        self.d.line([236, 92, 264, 92], fill=c("#5a4024"), width=2)
        self.lamp_post(176, 84, 112)
        self.d.rectangle([0, 130, 160, H], fill=c("#14223a"))

    def dyn(self, d, e, t):
        b = 1.5 * math.sin(TAU * t)  # the boat bobbing at its mooring
        bx, by = 96, 118 + b
        d.polygon([(bx - 26, by - 6), (bx + 26, by - 6), (bx + 20, by + 2), (bx - 20, by + 2)], fill=c("#6a3a22"))
        d.line([bx - 26, by - 6, bx + 26, by - 6], fill=c("#c89a5a"))
        d.line([bx, by - 6, bx + b * 0.6, by - 46], fill=c("#5a4024"), width=2)
        d.polygon([(bx + 2 + b * 0.5, by - 44), (bx + 22, by - 12), (bx + 2, by - 12)], fill=c("#c8c0a8"))
        d.line([bx + 26, by - 6, 160, 114], fill=c("#8a8070"))
        lx = 60 + 40 * math.sin(TAU * t)  # the lighthouse beam sweeping
        if math.cos(TAU * t) > -0.2:
            d.polygon([(61, 55), (lx - 60, 40), (lx - 60, 62)], fill=c("#3a4058"))

    def post(self, d, t):
        r = random.Random(3)
        for _ in range(90):  # the water: ripples, the moon's path and the lamp's reflection glinting
            x, y = r.uniform(0, W), r.uniform(88, H)
            if y > 112 and x > 160:
                continue
            w = r.randint(2, 6)
            ph = r.random()
            if math.sin(TAU * (t * 2 + ph) + x * 0.05) < 0.2:
                continue
            near_moon = abs(x - 300) < 12 + (y - 88) * 0.3
            near_lamp = abs(x - 176) < 6 and y < 112
            col = (230, 230, 210) if near_moon else (255, 200, 120) if near_lamp else (60, 90, 140)
            d.line([x, y, x + w, y], fill=col)


class Guardhouse(Scene):
    """A stone gatehouse: a portcullis between torches, a brazier, a weapon rack, banners flapping, a guard pacing."""

    def draw(self):
        self.sky("#100e22", "#262440", 40)
        bricks(self.d, 120, 30, 312, G, ["#5a5664", "#524e5c", "#4a4654"], "#2e2a38", self.rng, 14, 6)
        for x in range(120, 312, 16):  # battlements
            self.d.rectangle([x, 22, x + 9, 30], fill=c("#5a5664"))
        self.d.rectangle([186, 62, 246, G], fill=c("#0e0c14"))  # the gate's arch and portcullis
        self.d.pieslice([186, 46, 246, 78], 180, 360, fill=c("#0e0c14"))
        for x in range(190, 246, 6):
            self.d.line([x, 52, x, G - 4], fill=c("#4a4650"))
        for y in range(64, G, 8):
            self.d.line([188, y, 244, y], fill=c("#4a4650"))
        self.torch(176, 72)
        self.torch(256, 72)
        self.window(140, 50, 6, 10)
        self.window(286, 50, 6, 10)
        self.d.rectangle([40, 70, 120, G], fill=c("#3a3244"))  # the guard hut with its rack
        self.d.polygon([(36, 70), (80, 54), (124, 70)], fill=c("#2a2234"))
        self.window(56, 86, 8, 10)
        for k in range(5):
            self.d.line([94 + k * 4, 96, 94 + k * 4, G - 2], fill=c("#8a8a92"))
            self.d.polygon([(93 + k * 4, 96), (94 + k * 4, 92), (95 + k * 4, 96)], fill=c("#c8c8d0"))
        self.d.line([92, 112, 114, 112], fill=c("#5a4024"), width=2)
        self.d.polygon([(340, G), (346, 118), (362, 118), (368, G)], fill=c("#2a2a2e"))  # brazier
        self.flame(354, 114, 1.2)
        self.flames[-1] = (354, 114, 5)
        self.cobbles()

    def dyn(self, d, e, t):
        flag(d, 130, 6, t, "#a83a3a")
        flag(d, 296, 6, t + 0.2, "#a83a3a")
        p = t % 1  # the guard paces past the gate and back
        x = 150 + 120 * (2 * p if p < 0.5 else 2 - 2 * p)
        walker(d, x, G + 4, t, "#3a3a52", True)


class Market(Scene):
    """The market square: shuttered stalls with striped awnings, a string of lanterns swaying, a fountain playing,
    townhouses behind, a strongbox on the counting-house steps."""

    def draw(self):
        self.sky("#120e24", "#2c2440", 30)
        for x, w, h in ((0, 60, 70), (64, 54, 80), (122, 70, 64), (300, 60, 76), (364, 68, 70)):
            self.house(x, w, h, self.rng.choice(["#5a4a5a", "#4e4458", "#6a5048"]), "#2a2232", wins=3, rows=2)
        self.d.rectangle([196, 60, 296, G], fill=c("#6a6070"))  # the counting house
        self.d.polygon([(190, 60), (246, 38), (302, 60)], fill=c("#3a3044"))
        for x in range(204, 296, 18):
            self.d.rectangle([x, 70, x + 4, G - 8], fill=c("#8a8090"))
        self.d.rectangle([236, 104, 256, G - 8], fill=c("#2a1a10"))
        self.d.rectangle([196, G - 8, 296, G], fill=c("#7a7080"))
        self.d.rectangle([258, G - 15, 268, G - 9], fill=c("#5a4a2a"))  # the strongbox
        self.d.line([258, G - 13, 268, G - 13], fill=c("#c8a040"))
        for x0, col in ((20, "#a83a3a"), (110, "#3a6aa8"), (320, "#c8a040")):  # stalls, shuttered
            self.d.rectangle([x0, 112, x0 + 40, G], fill=c("#5a4028"))
            for k in range(0, 40, 6):
                self.d.polygon([(x0 - 2 + k, 100), (x0 + 4 + k, 100), (x0 + 6 + k, 110), (x0 + k, 110)],
                               fill=c(col if (k // 6) % 2 else "#e8e0d0"))
        self.cobbles()
        self.d.ellipse([170, G - 2, 196, G + 6], fill=c("#5a5664"))  # the fountain
        self.d.rectangle([181, G - 18, 185, G], fill=c("#7a7684"))
        self.lamps = [56 + k * 46 for k in range(8)]
        for x in self.lamps:
            self.lights.append((x, 44, 30, 26, WARM, 0.45, self.rng.random()))

    def dyn(self, d, e, t):
        s = 1.2 * math.sin(TAU * t)
        pts = [(x, 36 + 6 * math.sin(math.pi * (x - 40) / 360) + s * math.sin(math.pi * (x - 40) / 360)) for x in range(40, 401, 4)]
        d.line(pts, fill=c("#2a2a2e"))
        for x in self.lamps:  # the lantern string
            y = 36 + (6 + s) * math.sin(math.pi * (x - 40) / 360)
            d.line([x, y, x, y + 3], fill=c("#2a2a2e"))
            d.ellipse([x - 2, y + 3, x + 2, y + 8], fill=c("#ffb060"))
            e.ellipse([x - 2, y + 3, x + 2, y + 8], fill=255)

    def post(self, d, t):
        for j in range(10):  # the fountain's jets
            p = (t * 2 + j / 10) % 1
            side = -1 if j % 2 else 1
            x = 183 + side * p * 9
            y = G - 18 - 10 * p * (1 - p) * 4 + p * 16
            d.point((x, y), fill=(170, 200, 255))


class Warehouses(Scene):
    """The warehouse quay: big plank doors, a lamp over them, stacked crates, a hoist with its hook swinging, a cart,
    fog drifting low over the cobbles, a rat darting between the crates."""

    def draw(self):
        self.sky("#0e0e1e", "#22223a", 30)
        for x0, x1, top in ((20, 190, 40), (230, 410, 50)):
            self.d.rectangle([x0, top, x1, G], fill=c("#4a3e3a"))
            self.d.polygon([(x0 - 4, top), ((x0 + x1) // 2, top - 16), (x1 + 4, top)], fill=c("#2e2830"))
            planks(self.d, (x0 + x1) // 2 - 22, top + 40, (x0 + x1) // 2 + 22, G, ["#6a4a2a", "#5e4226"], self.rng, 7)
            self.d.line([(x0 + x1) // 2, top + 40, (x0 + x1) // 2, G], fill=c("#2a1a10"))
            self.window(x0 + 12, top + 12, 8, 8)
            self.window(x1 - 20, top + 12, 8, 8, lit=False)
            self.lamp_post((x0 + x1) // 2, top + 32, top + 34)
        self.d.line([200, 30, 200, G], fill=c("#3a2a1a"), width=3)  # the hoist
        self.d.line([200, 32, 226, 32], fill=c("#3a2a1a"), width=3)
        for x0, y0 in ((150, 116), (162, 116), (156, 104), (330, 118), (342, 118)):
            self.d.rectangle([x0, y0, x0 + 11, y0 + 11], fill=c("#7a5a34"))
            self.d.line([x0, y0, x0 + 11, y0 + 11], fill=c("#5a4024"))
            self.d.line([x0, y0, x0 + 11, y0], fill=c("#a07a48"))
        self.d.rectangle([380, 116, 414, 126], fill=c("#5a4024"))  # cart
        self.d.ellipse([384, 122, 394, G + 1], fill=c("#3a2a1a"))
        self.d.ellipse([402, 122, 412, G + 1], fill=c("#3a2a1a"))
        self.cobbles()

    def dyn(self, d, e, t):
        a = 4 * math.sin(TAU * t)  # the hook swinging on its rope
        d.line([224, 33, 224 + a, 70], fill=c("#8a8070"))
        d.arc([220 + a, 68, 228 + a, 76], 0, 220, fill=c("#9a9aa2"))
        p = (t * 2) % 1  # a rat darting between crate stacks
        if p < 0.4:
            x = 174 + p / 0.4 * 150
            d.rectangle([x, G - 2, x + 4, G], fill=c("#3a3232"))
            d.line([x, G - 1, x - 4, G - 2], fill=c("#5a4a4a"))

    def post(self, d, t):
        r = random.Random(4)  # low fog drifting
        for _ in range(50):
            x0, y0 = r.uniform(0, W), r.uniform(118, H)
            x = (x0 + W * t * 0.5) % W
            d.line([x, y0, x + r.randint(6, 18), y0], fill=(110, 110, 140))


class Estate(Scene):
    """A noble's manor: many-windowed facade, iron gates, clipped hedges and topiary, garden lamps along the path,
    a statue fountain, a peacock strutting on the lawn."""

    def draw(self):
        self.sky("#100c22", "#2a2440", 40)
        self.d.rectangle([120, 40, 312, 112], fill=c("#8a7e78"))  # the manor
        self.d.polygon([(112, 40), (216, 18), (320, 40)], fill=c("#3a3040"))
        for k in range(3):
            self.d.rectangle([140 + k * 70, 26 - (k == 1) * 6, 150 + k * 70, 40], fill=c("#4a3e44"))
        for row in (48, 72, 94):
            for x in range(132, 306, 20):
                self.window(x, row, 8, 12, lit=self.rng.random() < 0.6, col="#ffd080")
        self.d.rectangle([206, 94, 226, 112], fill=c("#3a2418"))
        self.d.rectangle([0, 112, W, G], fill=c("#2a3a28"))  # lawn
        for x in list(range(0, 110, 14)) + list(range(322, W, 14)):  # hedges and topiary
            self.d.ellipse([x, 98, x + 14, 114], fill=c("#2e4a2a"))
        for x in (100, 330):
            self.d.ellipse([x - 6, 84, x + 6, 96], fill=c("#365432"))
            self.d.ellipse([x - 8, 94, x + 8, 110], fill=c("#365432"))
        self.d.rectangle([180, 114, 252, G], fill=c("#8a8070"))  # path
        for x in (150, 282):
            self.lamp_post(x, 104, G)
        self.d.rectangle([0, G, W, H], fill=c("#1e1a24"))  # the gate's railings along the front
        for x in range(0, W, 5):
            self.d.line([x, G - 14, x, H], fill=c("#14121a"))
            self.d.point((x, G - 15), fill=c("#c8a040"))
        self.d.line([0, G - 8, W, G - 8], fill=c("#14121a"))

    def dyn(self, d, e, t):
        p = t % 1  # a peacock strutting on the lawn, its tail half fanned
        x = 40 + 40 * math.sin(TAU * p)
        d.ellipse([x - 7, 108, x + 1, 118], fill=c("#2a6a6a"))
        d.line([x + 1, 112, x + 3, 104], fill=c("#2a5aa8"), width=2)
        d.point((x + 4, 104), fill=c("#2a5aa8"))
        for k in range(4):
            d.point((x - 6 + k * 2, 110), fill=c("#e0c040"))


class Bank(Scene):
    """The bank: a columned facade up broad steps, bronze doors, two lamps, a coin emblem in the pediment, a night
    watchman with his lantern doing his round; a gleam runs over the gold now and then."""

    def draw(self):
        self.sky("#0e0e22", "#262844", 40)
        self.house(0, 70, 76, "#4e4658", "#2a2232", wins=2, rows=2)
        self.house(362, 70, 80, "#4e4658", "#2a2232", wins=2, rows=2)
        self.d.rectangle([90, 46, 342, 116], fill=c("#b0a898"))
        self.d.polygon([(84, 46), (216, 18), (348, 46)], fill=c("#c8bfae"))
        self.d.ellipse([206, 28, 226, 42], fill=c("#e0b040"))  # the coin emblem
        self.d.ellipse([210, 31, 222, 39], fill=c("#c89020"))
        for x in range(100, 340, 24):
            self.d.rectangle([x, 50, x + 8, 112], fill=c("#d8d0c0"))
            self.d.line([x + 1, 50, x + 1, 112], fill=c("#f0e8d8"))
        self.d.rectangle([200, 70, 232, 116], fill=c("#6a4a24"))
        self.d.line([216, 70, 216, 116], fill=c("#3a2a14"))
        for k in range(4):  # steps
            self.d.rectangle([80 - k * 4, 116 + k * 4, 352 + k * 4, 120 + k * 4], fill=c("#9a9284" if k % 2 else "#a8a090"))
        self.lamp_post(178, 84, 116)
        self.lamp_post(254, 84, 116)
        self.cobbles()

    def dyn(self, d, e, t):
        p = t % 1
        x = 60 + 300 * p
        walker(d, x, G + 6, t, "#2a2a3e", False, "#4a3a2a")
        d.rectangle([x + 2, G - 4, x + 4, G - 1], fill=c("#ffd890"))
        e.rectangle([x + 2, G - 4, x + 4, G - 1], fill=255)

    def post(self, d, t):
        p = (t * 1.5) % 1  # a gleam sweeping over the coin emblem
        if p < 0.3:
            x = 206 + p / 0.3 * 20
            d.line([x, 30, x - 2, 40], fill=(255, 250, 220))


class Barracks(Scene):
    """The barracks yard: a long barracks with lit windows, torches, banners, training dummies, an archery butt,
    a sergeant's brazier, a knight's shield on the wall glinting."""

    def draw(self):
        self.sky("#100e20", "#28243a", 40)
        bricks(self.d, 40, 50, 392, 112, ["#5a5260", "#544c5a", "#4c4452"], "#2e2a36", self.rng, 12, 5)
        self.d.polygon([(30, 50), (216, 30), (402, 50)], fill=c("#3a3242"))
        for x in range(62, 380, 36):
            self.window(x, 64, 8, 12)
        self.d.rectangle([200, 80, 232, 112], fill=c("#3a2418"))
        for x in (184, 248):
            self.torch(x, 80)
        self.d.ellipse([209, 54, 223, 70], fill=c("#8a8aa0"))  # the shield
        self.d.line([216, 56, 216, 68], fill=c("#a83a3a"), width=2)
        self.d.rectangle([0, 112, W, H], fill=c("#3a3228"))  # the yard
        for x in (70, 110, 330):  # dummies
            self.d.line([x, 112, x, G + 4], fill=c("#5a4024"), width=2)
            self.d.ellipse([x - 5, 100, x + 5, 120], fill=c("#c8a860"))
            self.d.line([x - 9, 106, x + 9, 106], fill=c("#5a4024"), width=2)
        self.d.ellipse([380, 102, 400, 122], fill=c("#d8c890"))
        self.d.ellipse([384, 106, 396, 118], fill=c("#a83a3a"))
        self.d.ellipse([388, 110, 392, 114], fill=c("#e0c040"))
        self.d.polygon([(280, G + 4), (286, 124), (300, 124), (306, G + 4)], fill=c("#2a2a2e"))
        self.flame(293, 120, 1.0)
        self.flames[-1] = (293, 120, 4)

    def dyn(self, d, e, t):
        flag(d, 44, 14, t, "#3a5aa8")
        flag(d, 380, 14, t + 0.3, "#3a5aa8")
        sw = 2 * math.sin(TAU * t * 2)  # a dummy still rocking from a blow
        d.line([110, 100, 110 + sw, 96], fill=c("#e0c070"))

    def post(self, d, t):
        if (t * 2) % 1 < 0.15:
            d.point((212, 58), fill=(255, 255, 255))
        for j in range(5):  # sparks from the brazier
            p = (t * 2 + j / 5) % 1
            d.point((293 + 4 * math.sin(TAU * (p + j * 0.3)), 118 - p * 26), fill=(255, 180, 80) if p < 0.6 else (200, 90, 40))


class Tower(Scene):
    """The Archmage's tower: a tall crooked tower with glowing violet windows, runes pulsing round its top, orbs
    circling, sparks rising from the chimney, gnarled trees, a cauldron's green glow in the yard."""
    ambient = (0.40, 0.38, 0.70)

    def draw(self):
        self.sky("#120a26", "#2a1e46", 60)
        self.d.polygon([(0, G), (0, 108), (80, 100), (180, 110), (260, 104), (432, 112), (432, G)], fill=c("#1e1830"))
        self.d.polygon([(186, G), (194, 40), (238, 40), (246, G)], fill=c("#5a5070"))  # the tower
        bricks(self.d, 196, 44, 236, G - 2, ["#5a5070", "#544a6a", "#4e4464"], "#3a3250", self.rng, 8, 4)
        self.d.polygon([(184, 40), (216, 2), (248, 40)], fill=c("#3a2a5a"))
        for y in (54, 76, 98):
            self.window(212, y, 8, 10, col="#c890ff", flick=False)
            self.lights[-1] = (216, y + 5, 40, 30, MAGIC, 0.6, self.rng.random())
        self.d.rectangle([208, 112, 224, G], fill=c("#2a1a3a"))
        for x0, h in ((60, 40), (360, 50)):  # gnarled trees
            self.d.line([x0, G, x0 + 4, G - h], fill=c("#2a2030"), width=3)
            self.d.line([x0 + 4, G - h + 10, x0 + 16, G - h], fill=c("#2a2030"), width=2)
            self.d.line([x0 + 2, G - h + 18, x0 - 10, G - h + 6], fill=c("#2a2030"), width=2)
        self.d.ellipse([290, 120, 310, G], fill=c("#2a2a2e"))  # cauldron
        self.d.ellipse([292, 118, 308, 124], fill=c("#60e080"))
        self.e.ellipse([292, 118, 308, 124], fill=255)
        self.lights.append((300, 118, 40, 30, (0.4, 1.0, 0.5), 0.6, 0.5))
        self.d.rectangle([0, G, W, H], fill=c("#1a1626"))

    def post(self, d, t):
        for k in range(3):  # orbs circling the top
            a = TAU * (t + k / 3)
            x, y = 216 + 30 * math.cos(a), 30 + 8 * math.sin(a)
            if math.sin(a) > -0.5 or True:
                d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(210, 160, 255) if math.sin(a) > 0 else (120, 80, 170))
        for k in range(6):  # runes round the roof pulsing in turn
            p = 0.5 + 0.5 * math.sin(TAU * (t * 2 - k / 6))
            if p > 0.5:
                x = 190 + k * 10
                d.point((x, 41), fill=(230, 190, 255))
                d.point((x + 1, 40), fill=(230, 190, 255))
        for j in range(8):  # sparks rising from the spire
            p = (t + j / 8) % 1
            d.point((216 + 6 * math.sin(TAU * (p * 2 + j * 0.4)), 2 - p * 10 + 10), fill=(200, 140, 255))
        for j in range(5):  # bubbles in the cauldron
            p = (t * 2 + j / 5) % 1
            d.point((294 + j * 3, 118 - p * 8), fill=(150, 255, 170) if p < 0.7 else (80, 160, 100))


class Palace(Scene):
    """The royal palace: towers with gold domes, a grand facade of lit windows, banners flapping on every tower,
    torches along the wall, two guards marching opposite ways, gold catching the torchlight."""
    moon = (290, 14)

    def draw(self):
        self.sky("#0e0a22", "#2a2244", 50)
        for x0, x1, top in ((60, 110, 30), (322, 372, 30), (180, 252, 16)):  # towers and domes
            self.d.rectangle([x0, top + 14, x1, 112], fill=c("#c8bca8"))
            self.d.pieslice([x0 - 2, top - 6, x1 + 2, top + 30], 180, 360, fill=c("#d8a838"))
            self.d.line([(x0 + x1) // 2, top - 6, (x0 + x1) // 2, top - 14], fill=c("#d8a838"))
            for y in range(top + 22, 104, 16):
                self.window((x0 + x1) // 2 - 4, y, 8, 10)
        self.d.rectangle([110, 56, 322, 112], fill=c("#d8ccb8"))
        for x in range(120, 318, 16):
            self.window(x, 64, 7, 12, col="#ffd890")
            self.window(x, 88, 7, 12, lit=self.rng.random() < 0.5, col="#ffd890")
        self.d.rectangle([196, 82, 236, 112], fill=c("#6a3a20"))
        self.d.pieslice([196, 70, 236, 96], 180, 360, fill=c("#6a3a20"))
        bricks(self.d, 0, 112, W, G, ["#7a7268", "#726a60"], "#4a4440", self.rng, 14, 5)  # the outer wall
        for x in range(0, W, 14):
            self.d.rectangle([x, 106, x + 8, 112], fill=c("#7a7268"))
        for x in (30, 150, 282, 402):
            self.torch(x, 118)
        self.cobbles()

    def dyn(self, d, e, t):
        flag(d, 85, -2, t, "#a83a6a")
        flag(d, 347, -2, t + 0.25, "#a83a6a")
        flag(d, 216, -16 + 2, t + 0.5, "#3a3aa8", 12, 7)
        p = t % 1
        walker(d, 40 + 340 * p, G + 8, t, "#6a2a3a", True, "#c8a040")
        walker(d, 380 - 340 * p, G + 8, t + 0.5, "#6a2a3a", True, "#c8a040")

    def post(self, d, t):
        for k, x in enumerate((85, 347, 216)):  # gold glinting on the domes
            if (t * 2 + k * 0.33) % 1 < 0.12:
                d.point((x - 6, 24 if k < 2 else 10), fill=(255, 250, 210))


PLACES = {"alley": Alley, "farmstead": Farmstead, "docks": Docks, "guardhouse": Guardhouse, "market": Market,
          "warehouses": Warehouses, "estate": Estate, "bank": Bank, "barracks": Barracks, "tower": Tower,
          "palace": Palace}


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def main():
    pad = 8
    names = list(PLACES)
    sheet = Image.new("RGB", (W * 4 + 3 * pad, (H * 2 + pad) * ((len(names) + 1) // 2) + pad), (13, 11, 9))
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>Thieving - living light</title><style>'
            'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
            'img{image-rendering:pixelated;display:block;margin:6px 0 22px;width:864px;max-width:100%}</style></head><body>']
    for k, name in enumerate(names):
        s = PLACES[name](name)
        frames = [flat(s.frame(i / N)) for i in range(N)]
        gif = os.path.join(OUT, name + ".gif")
        frames[0].save(gif, save_all=True, append_images=frames[1:], duration=1000 // FPS, loop=0, disposal=1)
        sheet.paste(frames[0].resize((W * 2, H * 2), Image.NEAREST), (pad + (k % 2) * (W * 2 + pad), pad + (k // 2) * (H * 2 + pad)))
        jobs = ", ".join(JOBS.get(name, ["(the backdrop behind the job list)"]))
        html.append('<h3>%s <small>%s</small></h3><img src="data:image/gif;base64,%s">'
                    % (name.capitalize(), jobs, base64.b64encode(open(gif, "rb").read()).decode()))
        print(name)
    sheet.save(os.path.join(OUT, "0-all-scenes.png"))
    cur = flat(Image.open(os.path.join(ROOT, "Assets", "Resources", "Art", "Backdrops", "thieving.png")))
    alley = Image.open(os.path.join(OUT, "alley.gif")).convert("RGB")
    cmp = Image.new("RGB", (W * 2 + 2 * pad, H * 4 + 3 * pad), (13, 11, 9))
    cmp.paste(cur.resize((W * 2, H * 2), Image.NEAREST), (pad, pad))
    cmp.paste(alley.resize((W * 2, H * 2), Image.NEAREST), (pad, 2 * pad + H * 2))
    cmp.save(os.path.join(OUT, "0-alley-today-vs-living.png"))
    html.append("</body></html>")
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write("".join(html))


if __name__ == "__main__":
    main()
