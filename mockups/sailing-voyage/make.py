"""Mockup: Sailing's backdrop becomes a zoomed-out view of the vessel you're working, and both it and the animation bar
follow the time of day.
1. the skill backdrop: idle, your vessel is moored at the harbour pier (sails furled, lamps on the quay, a lighthouse on
   the headland). Start a voyage and it casts off, unfurls its sails and heads out; the scene fades to the open sea,
   where it keeps sailing (bobbing, wake, scrolling swell) past that voyage's far scenery;
2. both scenes and the animation bar follow the day/night cycle (DayLight's sky bands, tint, stars; sun or moon with a
   path on the water; lanterns, windows and the lighthouse beam lit at night).
Run: python3 mockups/sailing-voyage/make.py"""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))

from PIL import Image, ImageChops, ImageDraw  # noqa: E402

from art import backdrops  # noqa: E402
from art.backdrop_kit import H, W, finish  # noqa: E402
from art.core import font, hexc  # noqa: E402

ANIM = os.path.join(ROOT, "Assets", "Resources", "Art", "Anim")
BG = (18, 16, 14, 255)

# ------------------------------------------------------------------ time of day (as DayLight.cs)

LOOKS = ["night", "dawn", "day", "dusk"]
SKY = {  # DayLight.Sky: top to horizon
    "night": ["#0c1020", "#10152a", "#151b33", "#1b223c"],
    "dawn": ["#3b3f78", "#7a5c92", "#d0848a", "#f2b27a"],
    "day": ["#4f86c6", "#6a9fd6", "#8fbbe2", "#bcd8ec"],
    "dusk": ["#2a2858", "#6b3a6e", "#c25a5a", "#f09050"],
}
TINT = {"night": (0.5, 0.55, 0.72), "dawn": (0.95, 0.82, 0.8), "day": (1, 1, 1), "dusk": (1, 0.76, 0.64)}
STARS = {"night": 1.0, "dawn": 0.15, "day": 0.0, "dusk": 0.1}
REFLECT = {"night": 0.05, "dawn": 0.3, "day": 0.12, "dusk": 0.3}
LAMPS = {"night": 1.0, "dawn": 0.35, "day": 0.0, "dusk": 0.6}
KEY_HOURS = [0, 4.5, 6, 8, 17, 18.75, 20.5, 24]
KEY_LOOKS = ["night", "night", "dawn", "day", "day", "dusk", "night", "night"]
LOOK_HOUR = {"night": 23.0, "dawn": 6.3, "day": 12.5, "dusk": 18.9}


def lerp(a, b, t):
    return a + (b - a) * t


def lerpc(a, b, t):
    return tuple(int(round(lerp(a[i], b[i], t))) for i in range(len(a)))


class Tod:
    """The look at an hour, blended between key hours like DayLight."""

    def __init__(self, hour):
        self.hour = hour % 24
        for i in range(len(KEY_HOURS) - 1):
            if KEY_HOURS[i] <= self.hour <= KEY_HOURS[i + 1]:
                a, b = KEY_LOOKS[i], KEY_LOOKS[i + 1]
                t = (self.hour - KEY_HOURS[i]) / (KEY_HOURS[i + 1] - KEY_HOURS[i])
                break
        self.sky = [lerpc(hexc(SKY[a][k])[:3], hexc(SKY[b][k])[:3], t) for k in range(4)]
        self.tint = tuple(lerp(TINT[a][k], TINT[b][k], t) for k in range(3))
        self.stars = lerp(STARS[a], STARS[b], t)
        self.reflect = lerp(REFLECT[a], REFLECT[b], t)
        self.lamps = lerp(LAMPS[a], LAMPS[b], t)
        self.night = 1.0 if a == b == "night" else (lerp(a == "night", b == "night", t))

    def sky_at(self, f):
        """f: 0 at the top, 1 at the horizon."""
        f = max(0.0, min(1.0, f)) * 3
        i = min(2, int(f))
        return lerpc(self.sky[i], self.sky[i + 1], f - i)

    def orbs(self):
        """(kind, x 0..1 across, height 0..1) of the sun and moon above the horizon: rise on the right, set left."""
        out = []
        if 5.2 <= self.hour <= 20.2:
            p = (self.hour - 5.2) / 15.0
            out.append(("sun", 1 - p, math.sin(p * math.pi)))
        mh = (self.hour - 19.5) % 24
        if mh <= 11:
            p = mh / 11.0
            out.append(("moon", 1 - p, math.sin(p * math.pi)))
        return out


def tinted(layer, tint):
    """Multiply a layer's colours (not alpha) by the tint."""
    r, g, b, a = layer.split()
    r = r.point(lambda v: int(v * tint[0]))
    g = g.point(lambda v: int(v * tint[1]))
    b = b.point(lambda v: int(v * tint[2]))
    return Image.merge("RGBA", (r, g, b, a))


class Blend:
    """ImageDraw that blends see-through colours over what's there (ImageDraw on an RGBA image replaces the pixel)."""

    def __init__(self, img):
        self.img = img

    def _do(self, method, *a, **kw):
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        getattr(ImageDraw.Draw(layer), method)(*a, **kw)
        self.img.alpha_composite(layer)

    def __getattr__(self, method):
        return lambda *a, **kw: self._do(method, *a, **kw)


def opaque(img):
    """The scene is solid: drawing with alpha onto it (ImageDraw "RGBA") lowers alpha, so set it back."""
    img.putalpha(255)
    return img


def glow(img, cx, cy, rgb, r, a=1.0):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k, al in ((1.0, 14), (0.6, 24), (0.3, 40)):
        rr = r * k
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=tuple(rgb) + (int(al * a),))
    img.alpha_composite(layer)


# ------------------------------------------------------------------ vessels (side view, heading right)

PRE = 0.7  # drawn darker: finish() brightens by half, like the other backdrops
LW, LH, CX, WL = 180, 120, 90, 100  # vessel layer: size, centre, waterline
HULL, HULL_D, TRIM, CLOTH, CLOTH_D = hexc("#7a5130"), hexc("#4e321c"), hexc("#c9a13a"), hexc("#efe8da"), hexc("#c8bea8")
MAST, ROPE, PENNANT, RED = hexc("#3a2614"), hexc("#5a4632"), hexc("#3f8fa8"), hexc("#c2384a")


def hull(d, x0, x1, deck, wl, stern_up=0, bow_up=4):
    """A hull from x0 (stern) to x1 (bow): raised stern and bow, keel under the waterline."""
    d.polygon([(x0, deck - stern_up), (x0 + 6, deck - stern_up), (x0 + 8, deck), (x1 - 10, deck), (x1, deck - bow_up),
               (x1 - 8, wl + 3), (x0 + 10, wl + 3), (x0 + 2, wl - 4)], fill=HULL)
    d.polygon([(x0 + 10, wl + 3), (x1 - 8, wl + 3), (x1 - 12, wl), (x0 + 6, wl)], fill=HULL_D)
    d.line([(x0 + 2, deck - stern_up + 3), (x0 + 8, deck + 3), (x1 - 10, deck + 3), (x1 - 2, deck - bow_up + 3)], fill=TRIM)
    d.line([(x0, deck - stern_up), (x0 + 6, deck - stern_up), (x0 + 8, deck), (x1 - 10, deck), (x1, deck - bow_up)],
           fill=hexc("#9a6a40"))


def square_sail(d, x, top, h, w, s, flap=0):
    """A square sail on a yard: s=0 furled on the yard, 1 full and bellied."""
    d.line([(x - w // 2 - 2, top), (x + w // 2 + 2, top)], fill=MAST, width=2)
    if s < 0.12:
        d.rounded_rectangle([x - w // 2, top, x + w // 2, top + 2], radius=1, fill=CLOTH_D)
        return
    hh = max(3, int(h * s))
    belly = int(3 * s) + flap
    d.polygon([(x - w // 2, top + 1), (x + w // 2, top + 1), (x + w // 2 + belly, top + hh // 2), (x + w // 2, top + hh),
               (x - w // 2, top + hh), (x - w // 2 + belly, top + hh // 2)], fill=CLOTH)
    d.line([(x - w // 2 + belly, top + hh // 2), (x + w // 2 + belly, top + hh // 2)], fill=CLOTH_D)
    d.line([(x + w // 2, top + 1), (x + w // 2 + belly, top + hh // 2), (x + w // 2, top + hh)], fill=CLOTH_D)


def lateen(d, x, foot, h, w, s):
    """A triangular sail aft of the mast (boom along the foot)."""
    d.line([(x - w, foot), (x + 2, foot)], fill=MAST, width=2)
    if s < 0.12:
        d.rounded_rectangle([x - w, foot - 2, x, foot], radius=1, fill=CLOTH_D)
        return
    top = foot - int(h * s)
    d.polygon([(x - 1, top), (x - 1, foot - 1), (x - w, foot - 1)], fill=CLOTH)
    d.line([(x - 1, top), (x - w + int(w * 0.3), foot - 1)], fill=CLOTH_D)


def jib(d, mx, mtop, bx, by, s):
    if s < 0.5:
        return
    k = (s - 0.5) * 2
    d.polygon([(mx + 1, mtop + 4), (mx + 1 + int((bx - mx) * 0.15), by - 2), (mx + 1 + int((bx - mx) * k), by - 2)],
              fill=CLOTH)


def pennant(d, x, y, col, f, long=8):
    wave = [0, 1, 1, 0, -1, -1][f % 6]
    d.polygon([(x, y), (x + long, y + 1 + wave), (x, y + 3)], fill=col)


def vessel(kind, sail=1.0, f=0, moored=False):
    """kind: ferry, fishing, merchant, skiff, ship. Returns (layer, lights) with lights as layer coords."""
    img = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    d = Blend(img)
    lights = []
    if kind == "ship":  # your three-master: stern castle, gunports, blue pennant
        deck = WL - 14
        d.line([(CX + 52, deck - 4), (CX + 80, deck - 16)], fill=MAST, width=2)  # bowsprit
        masts = ((CX - 26, 52, 30), (CX + 6, 66, 36), (CX + 36, 50, 28))
        for mx, mh, sw in masts:
            d.line([(mx, deck), (mx, deck - mh)], fill=MAST, width=2)
        for mx, mh, sw in masts:  # rigging
            d.line([(mx, deck - mh), (CX - 56, deck - 8)], fill=ROPE)
        d.line([(masts[2][0], deck - masts[2][1]), (CX + 80, deck - 16)], fill=ROPE)
        jib(d, masts[2][0], deck - masts[2][1], CX + 80, deck - 14, sail)
        for mx, mh, sw in masts:
            square_sail(d, mx, deck - mh + 8, 20, sw, sail, f % 2 if sail > 0.9 else 0)
            square_sail(d, mx, deck - mh + 30, 18, sw + 6, sail)
        pennant(d, masts[1][0], deck - masts[1][1] - 3, PENNANT, f, 12)
        d.polygon([(CX - 60, deck - 12), (CX - 32, deck - 12), (CX - 32, deck), (CX - 60, deck)], fill=HULL)  # stern castle
        d.line([(CX - 60, deck - 12), (CX - 32, deck - 12)], fill=TRIM)
        hull(d, CX - 64, CX + 58, deck, WL, stern_up=12, bow_up=6)
        for k in range(6):
            d.rectangle([CX - 40 + k * 16, deck + 6, CX - 37 + k * 16, deck + 8], fill=hexc("#2a1a0e"))
        for wx_ in (CX - 58, CX - 52):
            d.rectangle([wx_, deck - 8, wx_ + 3, deck - 5], fill=hexc("#2a1a0e"))
            lights.append(("window", LW - LW + wx_ + 1, deck - 7))
        d.line([(CX - 64, deck - 12), (CX - 64, deck - 20)], fill=MAST)
        lights.append(("lantern", CX - 64, deck - 21))
        d.line([(CX + 36, deck - 50), (CX + 36, deck - 52)], fill=MAST)
        lights.append(("lantern", CX + 52, deck - 6))
    elif kind == "merchant":  # two masts, square sails, crates and a red pennant
        deck = WL - 12
        d.line([(CX + 44, deck - 3), (CX + 64, deck - 12)], fill=MAST, width=2)
        masts = ((CX - 16, 50, 28), (CX + 20, 44, 24))
        for mx, mh, sw in masts:
            d.line([(mx, deck), (mx, deck - mh)], fill=MAST, width=2)
            d.line([(mx, deck - mh), (CX - 48, deck - 6)], fill=ROPE)
        jib(d, masts[1][0], deck - masts[1][1], CX + 64, deck - 10, sail)
        for mx, mh, sw in masts:
            square_sail(d, mx, deck - mh + 6, 18, sw, sail)
            square_sail(d, mx, deck - mh + 26, 14, sw + 4, sail)
        pennant(d, masts[0][0], deck - masts[0][1] - 3, RED, f)
        hull(d, CX - 52, CX + 48, deck, WL, stern_up=6, bow_up=5)
        for cx_ in (CX - 34, CX + 30):
            d.rectangle([cx_, deck - 6, cx_ + 7, deck - 1], fill=hexc("#a8784a"))
            d.line([(cx_, deck - 6), (cx_ + 7, deck - 6)], fill=hexc("#c9a06a"))
        lights.append(("lantern", CX - 52, deck - 8))
    elif kind == "fishing":  # one mast, a lateen, a net over the side, gulls follow
        deck = WL - 10
        mx = CX + 4
        d.line([(mx, deck), (mx, deck - 44)], fill=MAST, width=2)
        d.line([(mx, deck - 44), (CX + 40, deck - 4)], fill=ROPE)
        lateen(d, mx, deck - 6, 36, 34, sail)
        pennant(d, mx, deck - 46, RED, f, 6)
        hull(d, CX - 40, CX + 40, deck, WL, stern_up=3, bow_up=5)
        d.line([(CX - 34, deck - 2), (CX - 46, WL + 2)], fill=hexc("#c9b88a"))  # net line
        for k in range(4):
            d.line([(CX - 44 + k * 3, WL - 2), (CX - 46 + k * 3, WL + 3)], fill=hexc("#c9b88a"))
        d.rectangle([CX + 14, deck - 5, CX + 22, deck - 1], fill=hexc("#8a6a4a"))  # fish crate
        lights.append(("lantern", mx, deck - 30))
    elif kind == "skiff":  # your own: small, one lateen, your blue pennant
        deck = WL - 8
        mx = CX + 2
        d.line([(mx, deck), (mx, deck - 34)], fill=MAST, width=2)
        d.line([(mx, deck - 34), (CX + 26, deck - 2)], fill=ROPE)
        lateen(d, mx, deck - 4, 28, 24, sail)
        pennant(d, mx, deck - 36, PENNANT, f, 7)
        hull(d, CX - 26, CX + 26, deck, WL, stern_up=2, bow_up=4)
        lights.append(("lantern", CX - 24, deck - 6))
    else:  # ferry: wide and flat, a cabin with windows, a striped awning and a red flag
        deck = WL - 10
        hull(d, CX - 50, CX + 46, deck, WL, stern_up=2, bow_up=3)
        d.rectangle([CX - 22, deck - 14, CX + 18, deck], fill=hexc("#b8945a"))
        for k in range(5):
            d.rectangle([CX - 26 + k * 9, deck - 18, CX - 22 + k * 9, deck - 14], fill=hexc("#8a3a2a" if k % 2 else "#e8dcc0"))
        d.line([(CX - 26, deck - 18), (CX + 22, deck - 18)], fill=hexc("#5a2a1e"))
        for wx_ in (CX - 16, CX - 4, CX + 8):
            d.rectangle([wx_, deck - 10, wx_ + 5, deck - 6], fill=hexc("#bfe0e8"))
            lights.append(("window", wx_ + 2, deck - 8))
        d.line([(CX - 2, deck - 18), (CX - 2, deck - 34)], fill=MAST, width=2)
        pennant(d, CX - 1, deck - 34, RED, f, 9)
        lights.append(("lantern", CX + 44, deck - 6))
    if moored:  # fenders over the side
        for x in (CX - 30, CX, CX + 30):
            d.rectangle([x, WL - 9, x + 2, WL - 5], fill=hexc("#c9b88a"))
    return img, lights


def place_vessel(img, tod, kind, x, wl, sail, f, pitch=0.0, moored=False, alpha=1.0):
    """Draw the vessel tinted for the hour with its waterline at (x, wl); lanterns glow after dark."""
    v, lights = vessel(kind, sail, f, moored)
    if pitch:
        v = v.rotate(pitch, resample=Image.NEAREST, center=(CX, WL))
    v = tinted(v, tod.tint)
    if alpha < 1:
        v.putalpha(v.getchannel("A").point(lambda a: int(a * alpha)))
    ox, oy = int(x - CX), int(wl - WL)
    img.alpha_composite(v, (ox, oy))
    if tod.lamps > 0.05:
        d = Blend(img)
        for kind_, lx, ly in lights:
            # follow the pitch for the light's position
            a = math.radians(-pitch)
            rx, ry = lx - CX, ly - WL
            px, py = CX + rx * math.cos(a) - ry * math.sin(a), WL + rx * math.sin(a) + ry * math.cos(a)
            gx, gy = ox + px, oy + py
            col = (255, 210, 120)
            if kind_ == "lantern":
                glow(img, gx, gy, col, 7, tod.lamps * alpha)
                d.rectangle([gx - 1, gy - 1, gx + 1, gy + 1], fill=col + (int(255 * tod.lamps * alpha),))
            else:
                d.rectangle([gx - 1, gy - 1, gx + 1, gy], fill=(255, 200, 110, int(230 * tod.lamps * alpha)))


# ------------------------------------------------------------------ sky and sea

def sky(img, tod, hz, seed, drift=0.0, storm=False):
    d = Blend(img)
    for y in range(hz + 1):
        d.line([(0, y), (W, y)], fill=tod.sky_at(y / hz) + (255,))
    if tod.stars > 0.02:
        rnd = random.Random(seed)
        stars = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(stars)
        for _ in range(70):
            x, y = rnd.randint(0, W), rnd.randint(2, hz - 10)
            a = int(255 * max(0.0, tod.stars - 0.15) / 0.85 * (1 - y / hz) * rnd.uniform(0.4, 1))
            sd.point((x, y), fill=(220, 226, 250, a))
            if rnd.random() < 0.12:
                sd.point((x + 1, y), fill=(220, 226, 250, a // 2))
        img.alpha_composite(stars)
    orb_xy = None
    for kind, px, ph in tod.orbs():
        ox, oy = int(20 + px * (W - 40)), int(hz + 4 - ph * (hz - 14))
        if oy > hz + 4:
            continue
        if kind == "sun":
            glow(img, ox, oy, (255, 230, 170), 26)
            d = Blend(img)
            d.ellipse([ox - 6, oy - 6, ox + 6, oy + 6], fill=(255, 244, 210, 255))
            orb_xy = ("sun", ox)
        else:
            glow(img, ox, oy, (190, 205, 255), 16, 0.8)
            d = Blend(img)
            d.ellipse([ox - 5, oy - 5, ox + 5, oy + 5], fill=(232, 236, 248, 255))
            d.ellipse([ox - 2, oy - 7, ox + 8, oy + 3], fill=tod.sky_at((oy - 3) / hz) + (255,))  # crescent
            if orb_xy is None:
                orb_xy = ("moon", ox)
    # clouds: drift slowly; lit from below by the low sky
    rnd = random.Random(seed + 1)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(layer)
    lit = lerpc(tod.sky[3], (255, 255, 255), 0.5 if tod.night < 0.5 else 0.0)
    base = lerpc(tod.sky[1], (255, 255, 255), 0.35 if not storm else 0.0)
    if storm:
        base = lerpc(tod.sky[1], (40, 40, 52), 0.75)
    for _ in range(14 if storm else 7):
        cx = (rnd.randint(-60, W + 60) - drift * rnd.uniform(0.6, 1.0)) % (W + 120) - 60
        cy = rnd.randint(8, hz - 28) if not storm else rnd.randint(-4, 30)
        for _ in range(4):
            ox, oy, r = rnd.randint(-14, 14), rnd.randint(-2, 3), rnd.randint(4, 9 if not storm else 14)
            cd.ellipse([cx + ox - r * 2, cy + oy - r, cx + ox + r * 2, cy + oy + r], fill=base + (220,))
        cd.line([(cx - 20, cy + 6), (cx + 20, cy + 6)], fill=lit + (200,))
    img.alpha_composite(layer)
    return orb_xy


def sea(img, tod, hz, phase, orb, seed, palette=("#2a6390", "#4a88b0", "#1f5078"), deep="#173e5e"):
    """The water under the horizon: graded for the hour, mirrors some of the low sky, crests that scroll left with the
    phase (nearer rows faster), and a glittering path under the sun or moon."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    top, light, dark = hexc(palette[0])[:3], hexc(palette[1])[:3], hexc(palette[2])[:3]
    for y in range(hz, H):
        t = (y - hz) / (H - hz)
        d.line([(0, y), (W, y)], fill=lerpc(top, hexc(deep)[:3], t))
    rnd = random.Random(seed)
    for row in range(26):
        y = hz + 2 + int((row / 26) ** 1.4 * (H - hz - 2))
        depth = (y - hz) / (H - hz)
        speed = 0.6 + depth * 3.0
        w = 2 + int(depth * 9)
        gap = 14 + int(depth * 22)
        off = rnd.randint(0, gap)
        col = light if row % 3 else dark
        for x in range(-gap, W + gap, gap):
            xx = int((x + off - phase * speed) % (W + gap)) - gap
            d.line([(xx, y), (xx + w, y)], fill=col)
    layer = tinted(layer, tod.tint)
    img.alpha_composite(layer)
    # the low sky in the water
    refl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(refl).rectangle([0, hz, W, H], fill=tod.sky[3] + (int(150 * tod.reflect),))
    img.alpha_composite(refl)
    d = Blend(img)
    d.line([(0, hz), (W, hz)], fill=lerpc(tod.sky[3], (255, 255, 255), 0.3) + (255,))
    if orb:
        kind, ox = orb
        col = (255, 236, 180) if kind == "sun" else (200, 214, 250)
        rnd = random.Random(int(phase))
        for y in range(hz + 2, H, 2):
            depth = (y - hz) / (H - hz)
            w = 2 + int(depth * 12) + rnd.randint(0, 4)
            jitter = rnd.randint(-3, 3)
            if rnd.random() < 0.75:
                d.line([(ox - w + jitter, y), (ox + w + jitter, y)], fill=col + (int(200 * (1 - depth * 0.6)),))


def foam(d, x0, x1, y, n, rnd, a=255):
    for _ in range(n):
        x = rnd.randint(x0, x1)
        d.line([(x, y + rnd.randint(-1, 1)), (x + rnd.randint(1, 4), y + rnd.randint(-1, 1))], fill=(236, 244, 248, a))


# ------------------------------------------------------------------ scene A: the harbour

PIER_TOP = 124


def harbour(tod, f, ship_x, sail, kind="ship", rope=True, ship=True, raw=False):
    img = Image.new("RGBA", (W, H))
    hz = 84
    orb = sky(img, tod, hz, 7, drift=f * 0.3)
    # far shore: a hill with a town on the left, a headland with a lighthouse on the right
    land = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(land)
    d.polygon([(0, hz - 18), (40, hz - 26), (90, hz - 22), (150, hz - 10), (190, hz), (0, hz)], fill=hexc("#3e5a46"))
    rnd = random.Random(3)
    windows = []
    for k in range(12):
        x = 6 + k * 13 + rnd.randint(-2, 2)
        base = hz - max(0, 20 - k * 2) + 4
        hgt = rnd.randint(8, 13)
        wall = hexc(rnd.choice(["#d8c8a8", "#c8b090", "#e0d4bc", "#b89a7a"]))
        d.rectangle([x, base - hgt, x + 10, base], fill=wall)
        d.polygon([(x - 1, base - hgt), (x + 5, base - hgt - 6), (x + 11, base - hgt)], fill=hexc(rnd.choice(["#8a3a2a", "#6a4a3a", "#a8502a"])))
        d.rectangle([x + 3, base - hgt + 3, x + 5, base - hgt + 5], fill=hexc("#3a3030"))
        windows.append((x + 4, base - hgt + 4))
    d.rectangle([58, hz - 50, 62, hz - 20], fill=hexc("#c8b8a0"))  # church spire
    d.polygon([(56, hz - 50), (60, hz - 62), (64, hz - 50)], fill=hexc("#6a4a3a"))
    hx = 372  # headland + lighthouse
    d.polygon([(300, hz), (336, hz - 10), (372, hz - 16), (410, hz - 12), (W, hz - 6), (W, hz)], fill=hexc("#4a5a4a"))
    d.rectangle([hx - 4, hz - 46, hx + 4, hz - 15], fill=hexc("#e8e0d0"))
    for y in (hz - 40, hz - 28):
        d.rectangle([hx - 4, y, hx + 4, y + 4], fill=hexc("#a83a2a"))
    d.rectangle([hx - 6, hz - 48, hx + 6, hz - 46], fill=hexc("#3a3030"))
    d.rectangle([hx - 3, hz - 54, hx + 3, hz - 48], fill=hexc("#f0d890"))
    d.polygon([(hx - 5, hz - 54), (hx, hz - 59), (hx + 5, hz - 54)], fill=hexc("#3a3030"))
    img.alpha_composite(tinted(land, tod.tint))
    d = Blend(img)
    if tod.lamps > 0.05:
        for wx_, wy in windows:
            d.rectangle([wx_ - 1, wy - 1, wx_, wy], fill=(255, 200, 110, int(255 * tod.lamps)))
        glow(img, hx, hz - 51, (255, 224, 150), 16, tod.lamps)
        beam = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ang = math.sin(f * 0.12) * 0.9
        bx = hx + int(math.sin(ang) * 140)
        ImageDraw.Draw(beam).polygon([(hx, hz - 51), (bx - 18, hz - 62 - int(abs(math.cos(ang)) * 10)), (bx + 18, hz - 40)],
                                     fill=(255, 230, 170, int(46 * tod.lamps)))
        img.alpha_composite(beam)
    sea(img, tod, hz, f * 1.0, orb, 11)
    d = Blend(img)
    # the vessel, behind the pier while moored
    rnd = random.Random(f)
    leaving = ship_x > 150
    bob = math.sin(f * 0.5) * (0.6 if not leaving else 1.0)
    if ship:
        place_vessel(img, tod, kind, ship_x, 118 + bob, sail, f, pitch=math.sin(f * 0.4) * (0.4 if leaving else 0),
                     moored=not leaving)
    d = Blend(img)
    if ship and leaving:  # wake behind her as she gets under way
        foam(d, int(ship_x - 120), int(ship_x - 58), 120, int(min(30, (ship_x - 150) / 3)), rnd, 200)
        foam(d, int(ship_x + 50), int(ship_x + 60), 118, 4, rnd)
    # the pier: planks on piles, bollards, barrels and crates, lamp posts
    pier = Image.new("RGBA", img.size, (0, 0, 0, 0))
    p = ImageDraw.Draw(pier)
    end = 214
    for x in range(6, end, 26):
        p.rectangle([x, PIER_TOP + 4, x + 4, H], fill=hexc("#3a2818"))
        p.line([(x, PIER_TOP + 14), (x + 4, PIER_TOP + 14)], fill=hexc("#5a7a6a"))
    p.rectangle([0, PIER_TOP - 2, end, PIER_TOP + 5], fill=hexc("#7a5636"))
    p.line([(0, PIER_TOP - 2), (end, PIER_TOP - 2)], fill=hexc("#a07a4e"))
    for x in range(0, end, 9):
        p.line([(x, PIER_TOP - 1), (x, PIER_TOP + 5)], fill=hexc("#5a3e24"))
    p.line([(0, PIER_TOP + 5), (end, PIER_TOP + 5)], fill=hexc("#3a2818"))
    for bx in (40, 150, 206):
        p.rectangle([bx, PIER_TOP - 7, bx + 4, PIER_TOP - 2], fill=hexc("#2f2a28"))
        p.rectangle([bx - 1, PIER_TOP - 8, bx + 5, PIER_TOP - 7], fill=hexc("#3f3a36"))
    for bx in (12, 20):
        p.rounded_rectangle([bx, PIER_TOP - 10, bx + 7, PIER_TOP - 2], radius=2, fill=hexc("#8a5a32"))
        p.line([(bx, PIER_TOP - 7), (bx + 7, PIER_TOP - 7)], fill=hexc("#4a4a4a"))
    p.rectangle([28, PIER_TOP - 9, 37, PIER_TOP - 2], fill=hexc("#a8784a"))
    p.line([(28, PIER_TOP - 9), (37, PIER_TOP - 2)], fill=hexc("#6b4426"))
    p.ellipse([160, PIER_TOP - 5, 170, PIER_TOP - 2], outline=hexc("#c9b88a"))  # coil of rope
    lamps = []
    for lx in (90, 196):
        p.rectangle([lx, PIER_TOP - 26, lx + 1, PIER_TOP - 2], fill=hexc("#2a2420"))
        p.rectangle([lx - 2, PIER_TOP - 31, lx + 3, PIER_TOP - 26], fill=hexc("#3a3430"))
        lamps.append((lx + 1, PIER_TOP - 28))
    img.alpha_composite(tinted(pier, tod.tint))
    d = Blend(img)
    if ship and rope:  # mooring lines from the bollards to the vessel
        d.line([(152, PIER_TOP - 6), (ship_x + 40, 110)], fill=hexc("#c9b88a"))
        d.line([(42, PIER_TOP - 6), (ship_x - 50, 108)], fill=hexc("#c9b88a"))
    for lx, ly in lamps:
        a = tod.lamps
        if a > 0.05:
            glow(img, lx, ly, (255, 210, 120), 12, a)
            d = Blend(img)
        d.rectangle([lx - 1, ly - 1, lx + 1, ly + 1], fill=lerpc((120, 110, 90), (255, 220, 140), a) + (255,))
    # gulls by day
    if tod.night < 0.5:
        for k in range(4):
            gx = (60 + k * 90 + f * (2 + k % 2)) % (W + 40) - 20
            gy = 30 + (k * 13) % 30 + int(math.sin(f * 0.3 + k) * 2)
            wing = -1 if (f + k) % 4 < 2 else 0
            for dx, dy in ((-2, 0), (-1, wing), (0, 0), (1, wing), (2, 0)):
                d.point((gx + dx, gy + dy), fill=(236, 236, 236, 255))
    return img if raw else finish(opaque(tinted(img, (PRE,) * 3)))


# ------------------------------------------------------------------ scene B: the open sea

SCENERY = {  # each voyage's far horizon and sea colours
    "harbour": ("#2a6390", "#4a88b0", "#1f5078"), "fishing": ("#3a5a6a", "#6a8a9a", "#2a4a5a"),
    "lane": ("#2a6390", "#4a88b0", "#1f5078"), "coastal": ("#2f6a92", "#4a88b0", "#245a80"),
    "island": ("#2a9aa8", "#5ac0c8", "#1f8090"), "river": ("#3a6a62", "#5a8a7a", "#2f5a52"),
    "isles": ("#2f8a98", "#5ab0b8", "#22707e"), "edge": ("#1f3a52", "#3a5a78", "#152a3e"),
}


def far(img, tod, hz, kind, scroll):
    """What's on the horizon, scrolling slowly by (parallax)."""
    land = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(land)

    def xs(x0, period=W + 160):
        return int((x0 - scroll) % period) - 80

    if kind in ("harbour",):
        for k in range(9):
            x = xs(k * 70)
            d.rectangle([x, hz - 7, x + 10, hz], fill=hexc("#7a8a8a"))
            d.polygon([(x - 1, hz - 7), (x + 5, hz - 11), (x + 11, hz - 7)], fill=hexc("#6a5a5a"))
    elif kind in ("lane", "fishing", "merchant"):
        for k in range(5):
            x = xs(k * 110 + 30)
            d.polygon([(x, hz - 1), (x, hz - 9), (x + 6, hz - 1)], fill=hexc("#d8d0c8"))
            d.line([(x - 3, hz), (x + 7, hz)], fill=hexc("#3a2a22"))
    elif kind == "coastal":
        for k in range(4):
            x = xs(k * 150)
            d.polygon([(x, hz), (x + 10, hz - 16), (x + 26, hz - 20), (x + 44, hz - 12), (x + 56, hz)], fill=hexc("#6a6a72"))
            d.polygon([(x + 26, hz - 20), (x + 44, hz - 12), (x + 56, hz), (x + 30, hz)], fill=hexc("#55555e"))
            d.line([(x + 10, hz - 16), (x + 26, hz - 20)], fill=hexc("#5f9a43"))
    elif kind == "island":
        for k in range(3):
            x = xs(k * 200 + 40)
            d.ellipse([x, hz - 5, x + 50, hz + 3], fill=hexc("#d9c38a"))
            d.ellipse([x + 8, hz - 10, x + 42, hz - 1], fill=hexc("#4f8a3a"))
            d.line([(x + 34, hz - 4), (x + 38, hz - 22)], fill=hexc("#7a5130"), width=2)
            for dx, dy in ((-8, 3), (8, 3), (0, -2), (-5, -2)):
                d.line([(x + 38, hz - 22), (x + 38 + dx, hz - 22 + dy + 3)], fill=hexc("#4f8a3a"), width=2)
    elif kind == "river":
        d.rectangle([0, hz - 8, W, hz], fill=hexc("#4f7a3a"))
        for k in range(16):
            x = xs(k * 37, W + 160)
            d.ellipse([x, hz - 18, x + 30, hz - 4], fill=hexc("#3f6a32"))
        d.line([(0, hz), (W, hz)], fill=hexc("#8a7a5a"))
    elif kind == "isles":
        for k, (sz, col) in enumerate(((90, "#7a8aa8"), (130, "#6a7a9a"), (70, "#7a8aa8"))):
            x = xs(k * 190)
            d.polygon([(x, hz), (x + sz // 3, hz - sz // 4), (x + sz // 2, hz - sz // 3), (x + sz * 2 // 3, hz - sz // 4),
                       (x + sz, hz)], fill=hexc(col))
    img.alpha_composite(tinted(land, tod.tint))
    if kind == "isles":  # mist on the water
        mist = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(mist).rectangle([0, hz - 8, W, hz + 2], fill=lerpc(tod.sky[3], (255, 255, 255), 0.4) + (70,))
        img.alpha_composite(mist)


def open_sea(tod, f, kind="ship", scenery="lane", x=216, ship=True, raw=False):
    img = Image.new("RGBA", (W, H))
    hz = 80
    storm = scenery == "edge"
    orb = sky(img, tod, hz, 21, drift=f * 0.6, storm=storm)
    if storm and f % 24 in (5, 6):
        flash = Image.new("RGBA", img.size, (230, 230, 255, 70))
        img.alpha_composite(flash)
        Blend(img).line([(320, 10), (312, 26), (320, 26), (310, 46)], fill=(243, 226, 122, 255), width=2)
    if storm:  # heavy cloud over whatever the hour is
        Blend(img).rectangle([0, 0, W, hz], fill=(34, 38, 50, 170))
    far(img, tod, hz, scenery, f * 0.8)
    pal = SCENERY[scenery]
    sea(img, tod, hz, f * 2.0, None if storm else orb, 5, palette=pal)
    if ship:
        underway(img, tod, f, kind, x, storm)
    if storm:  # rain
        d = Blend(img)
        rnd = random.Random(f + 99)
        for _ in range(120):
            rx, ry = rnd.randint(0, W), rnd.randint(0, H)
            d.line([(rx, ry), (rx - 2, ry + 5)], fill=(170, 190, 210, 90))
    return img if raw else finish(opaque(tinted(img, (PRE,) * 3)))


def underway(img, tod, f, kind, x, storm=False):
    """The vessel under full sail at sea: bobbing and pitching, its wake trailing left, spray at the bow, gulls by day."""
    d = Blend(img)
    rnd = random.Random(f)
    wl = 114
    bob = math.sin(f * 0.35) * 2 + (math.sin(f * 0.9) * 1.5 if storm else 0)
    pitch = math.sin(f * 0.35 + 1.2) * (2.2 if not storm else 4.0)
    size = {"ship": 64, "merchant": 52, "fishing": 40, "skiff": 26, "ferry": 50}[kind]
    # wake trailing behind (left), drawn first so the hull sits over its start
    for k in range(8):
        y = int(wl + 1 + k * 0.6)
        x0 = int(x - size - k * 18 - (f * 2) % 18)
        a = int(220 * (1 - k / 8))
        foam(d, x0 - 14, x0, y, 5, rnd, a)
    place_vessel(img, tod, kind, x, wl + bob, 1.0, f, pitch=pitch)
    d = Blend(img)
    # bow wave and spray as she dips
    bx = int(x + size - 4)
    foam(d, bx - 6, bx + 6, int(wl + bob + 1), 6, rnd)
    if math.sin(f * 0.35) > 0.7:
        for _ in range(6):
            d.point((bx + rnd.randint(0, 8), int(wl + bob) - rnd.randint(2, 8)), fill=(236, 244, 248, 255))
    if tod.night < 0.5 and not storm:
        for k in range(3):
            gx = (x - 40 + k * 30 + int(math.sin(f * 0.2 + k) * 10))
            gy = 26 + k * 9 + int(math.sin(f * 0.3 + k * 2) * 3)
            wing = -1 if (f + k) % 4 < 2 else 0
            for dx, dy in ((-2, 0), (-1, wing), (0, 0), (1, wing), (2, 0)):
                d.point((gx + dx, gy + dy), fill=(236, 236, 236, 255))


# ------------------------------------------------------------------ the voyage: dock, cast off, fade, open sea

def ease(t):
    return t * t * (3 - 2 * t)


def voyage_frames(tod_at, kind="ship", scenery="lane", dock=30, fade=12, sea_n=40, scale=2):
    """tod_at(i) -> Tod for frame i. Moored, cast off, unfurl and pull away; then the harbour fades into the open sea
    under her while she settles back to the middle; then she keeps sailing (loops)."""
    frames = []
    end_x = 300
    for i in range(dock):
        t = i / (dock - 1)
        sail = min(1.0, max(0.0, (t - 0.15) / 0.4))
        x = 130 + ease(max(0.0, (t - 0.3) / 0.7)) * (end_x - 130)
        frames.append(harbour(tod_at(i), i, x, sail, kind, rope=t < 0.2))
    for k in range(fade):
        a = ease((k + 1) / (fade + 1))
        i = dock + k
        tod = tod_at(i)
        h = harbour(tod, i, 0, 1.0, kind, ship=False, raw=True)
        s = open_sea(tod, k, kind, scenery, ship=False, raw=True)
        img = Image.blend(h, s, a)
        underway(img, tod, k, kind, int(lerp(end_x, 216, a)))
        frames.append(finish(opaque(tinted(img, (PRE,) * 3))))
    for k in range(sea_n):
        frames.append(open_sea(tod_at(dock + fade + k), fade + k, kind, scenery))
    return [fr.resize((W * scale, H * scale), Image.NEAREST) for fr in frames]


def save_gif(frames, path, ms):
    rgb = [Image.alpha_composite(Image.new("RGBA", fr.size, BG), fr).convert("RGB") for fr in frames]
    rgb[0].save(path, save_all=True, append_images=rgb[1:], duration=ms, loop=0, optimize=True)


# ------------------------------------------------------------------ the animation bar, graded for the hour

BAR_NODES = [  # (label, background, clips: (file, frame size, x) drawn at the art's own scale, bottom-aligned)
    ("Harbour (no voyage)", "bg_sailing", [("player_sail_idle", 48, 30)]),
    ("Harbour Ferry Shiphand", "bg_crew_ferry", [("player_sail_idle", 48, 30), ("crew_ferry_idle", 48, 62)]),
    ("Coastal Run (your skiff)", "bg_sail_coastal_run", [("player_steer_idle", 70, 30)]),
    ("Trade Route (your ship)", "bg_sail_trade_route", [("sail_trade_route_ship4_idle", 160, 14)]),
]
SKY_ROWS = 22  # bar art: 4 sky bands of 6 rows over the horizon at 22 (anim._sky)


def bar_bg(name, tod, scroll=0):
    """(No sun or moon: bar_orbs puts one over the tiled strip.)"""
    """The node's bar art with its sky swapped for the hour's (and stars, sun or moon), the rest graded."""
    src = Image.open(os.path.join(ANIM, name + ".png")).convert("RGBA")
    w, h = src.size
    sky_cols = set(src.getpixel((0, y))[:3] for y in range(0, SKY_ROWS, 2))
    out = Image.new("RGBA", (w, h))
    od = Blend(out)
    for y in range(h):
        od.line([(0, y), (w, y)], fill=tod.sky_at(min(1.0, y / SKY_ROWS)) + (255,))
    if tod.stars > 0.02:
        rnd = random.Random(4)
        for _ in range(22):
            x, y = rnd.randint(0, w - 1), rnd.randint(1, SKY_ROWS - 4)
            od.point((x, y), fill=(220, 226, 250, int(255 * max(0.0, tod.stars - 0.15) / 0.85 * rnd.uniform(0.4, 1))))
    rest = src.copy()
    px = rest.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][:3] in sky_cols and y < SKY_ROWS + 1:
                px[x, y] = (0, 0, 0, 0)
    rest = tinted(rest, tod.tint)
    out.alpha_composite(rest)
    refl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(refl).rectangle([0, SKY_ROWS, w, h], fill=tod.sky[3] + (int(255 * tod.reflect * 0.6),))
    out.alpha_composite(refl)
    if tod.lamps > 0.05 and name == "bg_sailing":  # bollard lamps on the quay at night
        for x in (12, 76):
            glow(out, x, 33, (255, 210, 120), 5, tod.lamps)
    if scroll:
        out = ImageChops.offset(out, -scroll, 0)
    return opaque(out)


def bar_orbs(out, tod):
    """The sun or moon over the whole (tiled) bar, once."""
    w = out.width
    od = Blend(out)
    for kind, px, ph in tod.orbs():
        ox, oy = int(8 + px * (w - 16)), int(SKY_ROWS + 1 - ph * (SKY_ROWS - 5))
        if oy > SKY_ROWS:
            continue
        col = (255, 244, 210) if kind == "sun" else (232, 236, 248)
        glow(out, ox, oy, col, 7, 0.7)
        od = Blend(out)
        od.ellipse([ox - 2, oy - 2, ox + 2, oy + 2], fill=col + (255,))
        if kind == "moon":
            od.ellipse([ox - 1, oy - 3, ox + 3, oy + 1], fill=tod.sky_at((oy - 2) / SKY_ROWS) + (255,))


def bar_strip(tod, name, clips, scale=3, width=576, frame=0):
    bg = bar_bg(name, tod)
    art = Image.new("RGBA", (width // scale, 48))
    for x in range(0, art.width, bg.width):
        art.alpha_composite(bg, (x, 0))
    bar_orbs(art, tod)
    img = art.resize((width, 48 * scale), Image.NEAREST)
    for file, fs, x in clips:
        sheet = Image.open(os.path.join(ANIM, file + ".png")).convert("RGBA")
        n = sheet.width // fs
        fr = sheet.crop(((frame % n) * fs, 0, (frame % n) * fs + fs, sheet.height))
        fr = tinted(fr.resize((fr.width * scale, fr.height * scale), Image.NEAREST), tod.tint)
        img.alpha_composite(fr, (x * scale, 48 * scale - fr.height))
    return img.crop((0, 0, width, 48 * scale))


# ------------------------------------------------------------------ sheets

def label(dr, xy, text, size=16, col=(236, 214, 160, 255)):
    dr.text(xy, text, fill=col, font=font(size))


def main():
    out = HERE
    looks = {lk: Tod(LOOK_HOUR[lk]) for lk in LOOKS}

    # 1. the voyage at noon on the Trade Route
    frames = voyage_frames(lambda i: looks["day"])
    save_gif(frames, os.path.join(out, "1-voyage.gif"), 110)

    # 2. dock and open sea by time of day, with the current backdrop for comparison
    # (the old scene is gone from backdrops.py since this was built: the committed sheet keeps it)
    old = finish(backdrops.BACKDROPS["sailing"](random.Random("sailing"))) if "sailing" in backdrops.BACKDROPS else Image.new("RGBA", (W, H))
    cw, ch = W * 2, H * 2
    sheet = Image.new("RGBA", (60 + 2 * cw, 90 + 5 * (ch + 40)), BG)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 14), "Sailing backdrop: moored at the harbour (left) and out at sea (right), by time of day", 20)
    label(dr, (20, 50), "Now")
    sheet.alpha_composite(old.resize((cw, ch), Image.NEAREST), (20, 74))
    for r, lk in enumerate(LOOKS):
        y = 74 + (r + 1) * (ch + 40)
        label(dr, (20, y - 24), lk.title())
        sheet.alpha_composite(harbour(looks[lk], 3, 130, 0.0).resize((cw, ch), Image.NEAREST), (20, y))
        sheet.alpha_composite(open_sea(looks[lk], 8).resize((cw, ch), Image.NEAREST), (40 + cw, y))
    sheet.save(os.path.join(out, "2-day-night.png"))

    # 3. a whole day at sea (a day in ~12 s)
    frames = [open_sea(Tod(6.0 + i * 24 / 96), i).resize((cw, ch), Image.NEAREST) for i in range(96)]
    save_gif(frames, os.path.join(out, "3-day-at-sea.gif"), 120)

    # 4. the vessel you're working on each voyage, out at sea (day)
    nodes = [("Harbour Ferry (crew)", "ferry", "harbour"), ("Fishing Boat (crew)", "fishing", "fishing"),
             ("Merchant Ship (crew)", "merchant", "lane"), ("Coastal Run (skiff)", "skiff", "coastal"),
             ("Island Hop (skiff)", "skiff", "island"), ("River Trade (skiff)", "skiff", "river"),
             ("Trade Route (ship)", "ship", "lane"), ("Far Isles (ship)", "ship", "isles"),
             ("Edge of the Map (ship)", "ship", "edge")]
    tw, th = W, H
    sheet = Image.new("RGBA", (40 + 3 * (tw + 20), 70 + 3 * (th + 36)), BG)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 14), "The vessel you're working, out on each voyage (midday; Edge of the Map in its storm)", 18)
    for i, (name, kind, scen) in enumerate(nodes):
        x, y = 20 + (i % 3) * (tw + 20), 50 + (i // 3) * (th + 36)
        label(dr, (x, y), name, 14)
        sheet.alpha_composite(open_sea(looks["day"], 4, kind, scen), (x, y + 20))
    sheet.save(os.path.join(out, "4-vessels.png"))

    # 5. the animation bar by time of day
    sw = 576
    sheet = Image.new("RGBA", (40 + 2 * (sw + 20), 60 + len(BAR_NODES) * 400), BG)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 14), "Animation bar: the same art, sky and light by time of day", 18)
    y = 50
    for name, bgname, clips in BAR_NODES:
        label(dr, (20, y), name, 16, (255, 236, 190, 255))
        y += 24
        for r in range(2):
            for c in range(2):
                lk = LOOKS[r * 2 + c]
                x = 20 + c * (sw + 20)
                label(dr, (x, y), lk.title(), 13)
                sheet.alpha_composite(bar_strip(looks[lk], bgname, clips), (x, y + 18))
            y += 144 + 26
        y += 8
    sheet = sheet.crop((0, 0, sheet.width, y + 10))
    sheet.save(os.path.join(out, "5-bar-day-night.png"))

    # 6. the bar through a day (Trade Route), scrolling as it does while sailing
    frames = []
    for i in range(72):
        tod = Tod(6.0 + i * 24 / 72)
        bg = bar_bg("bg_sail_trade_route", tod, scroll=(i * 2) % 128)
        art = Image.new("RGBA", (192, 48))
        for x in range(0, 192, 128):
            art.alpha_composite(bg, (x, 0))
        bar_orbs(art, tod)
        img = art.resize((576, 144), Image.NEAREST)
        sheet_ = Image.open(os.path.join(ANIM, "sail_trade_route_ship4_idle.png")).convert("RGBA")
        fr = sheet_.crop(((i // 3 % 2) * 160, 112, (i // 3 % 2) * 160 + 160, 160)).resize((480, 144), Image.NEAREST)
        img.alpha_composite(tinted(fr, tod.tint), (42, 0))
        frames.append(img)
    save_gif(frames, os.path.join(out, "6-bar-day.gif"), 120)


if __name__ == "__main__":
    main()
