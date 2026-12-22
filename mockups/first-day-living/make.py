"""Mockup art: First Day's nine places (the game's own strips at the hour each step falls on), Hale on his feet, his camp
at dawn and the tear over the Spire at night. Run: python3 make.py   then: node shot.js"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
import anim  # noqa: E402
from art import arms, farm_strip as fs, wardrobe, wood_strip as ws  # noqa: E402
from art.core import hexc, shade  # noqa: E402

A = os.path.join(ROOT, "Assets", "Resources", "Art")
op = lambda p: Image.open(os.path.join(A, p)).convert("RGBA")  # noqa: E731
W, H, TAU = 960, 72, math.tau


def cell(sheet, k, n, cols):
    rows = (n + cols - 1) // cols
    w, h = sheet.width // cols, sheet.height // rows
    k %= n
    return sheet.crop((k % cols * w, k // cols * h, k % cols * w + w, k // cols * h + h))


def spec(name, im, t):
    """A BackdropFx spec's loops at time t (seconds)."""
    for ln in open(os.path.join(A, "BackdropFx", name + ".txt")):
        q = ln.split()
        if q and q[0] == "loop":
            im.alpha_composite(cell(op("BackdropFx/%s.png" % q[1]), int(t * float(q[4])), int(q[5]), int(q[6])),
                               (int(q[2]), int(q[3])))


def sky(look):
    im = Image.new("RGBA", (W, H))
    im.alpha_composite(op("FarmStrip/sky_%s.png" % look))
    if look == "night":
        im.alpha_composite(op("FarmStrip/stars_0.png"))
    c = np.asarray(op("FarmStrip/clouds_light.png")).astype(float)
    tint = {"dawn": (1, .84, .8), "day": (1, 1, 1), "dusk": (1, .66, .62), "night": (.36, .42, .62)}[look]
    c[..., :3] *= tint
    c[..., 3] *= {"night": .5}.get(look, .9)
    im.alpha_composite(Image.fromarray(c.clip(0, 255).astype(np.uint8), "RGBA"))
    return im


def strip(sid, look, t=0.4):
    im = sky(look)
    spec("farmstrip_%s_living_%s" % (sid, look), im, t)
    return im


def mine(t=0.4):
    im = op("MineStrip/rock_copper.png")
    spec("minestrip", im, t)
    spec("minestrip_rock_copper", im, t)
    return im


def yard(t=0.4):
    im = Image.new("RGBA", (576, H))
    spec("combat_bar_training_yard", im, t)
    return im


# ------------------------------------------------------------------------------------------------ Hale

SKIN, BEARD, COAT, CAP = "#d8a47c", "#a8a094", "#8a6438", "#5a4028"


def hale(bob=0, arm="ledger"):
    """Foreman Hale side on, facing right: a long tan coat over a braced shirt, flat cap, a full grey beard."""
    b = bob / 48
    coat, cap, skin, beard = (hexc(x) for x in (COAT, CAP, SKIN, BEARD))

    def draw(c):
        c.ellipse(0.08, 0.90, 0.54, 0.98, (0, 0, 0, 70))
        wardrobe._leg(c, 0.205, 0.77, 0.29, 0.94, hexc("#4e4a52"))
        wardrobe._leg(c, 0.325, 0.77, 0.41, 0.94, hexc("#3c3840"))
        wardrobe._leg(c, 0.205, 0.87, 0.295, 0.94, hexc("#33241a"))
        wardrobe._leg(c, 0.325, 0.87, 0.435, 0.94, hexc("#281b13"))
        # coat, a little broader than a worker's, the skirt to the knee
        c.poly([(0.13, 0.86 + b), (0.165, 0.70 + b), (0.165, 0.56 + b), (0.22, 0.53 + b), (0.41, 0.53 + b), (0.445, 0.58 + b), (0.45, 0.70 + b), (0.46, 0.84 + b)], coat)
        c.poly([(0.36, 0.55 + b), (0.44, 0.57 + b), (0.45, 0.70 + b), (0.46, 0.84 + b), (0.40, 0.85 + b)], shade(coat, 1.22))
        c.poly([(0.13, 0.86 + b), (0.165, 0.70 + b), (0.165, 0.56 + b), (0.215, 0.55 + b), (0.21, 0.86 + b)], shade(coat, 0.72))
        c.line([(0.40, 0.56 + b), (0.41, 0.85 + b)], hexc("#e8dcc0"), 0.022)  # the shirt between the lapels
        c.rect(0.165, 0.70 + b, 0.45, 0.735 + b, hexc("#3e2818"))
        c.rect(0.38, 0.70 + b, 0.42, 0.735 + b, hexc("#e0b050"))
        c.line([(0.13, 0.86 + b), (0.46, 0.845 + b)], shade(coat, 0.55), 0.02)
        c.rect(0.20, 0.745 + b, 0.27, 0.80 + b, shade(coat, 0.88))  # pocket
        # head, beard, cap
        c.circle(0.31, 0.45 + b, 0.105, skin)
        c.rect(0.19, 0.42 + b, 0.245, 0.51 + b, beard)  # hair at the back
        c.poly([(0.25, 0.49 + b), (0.42, 0.485 + b), (0.435, 0.55 + b), (0.40, 0.63 + b), (0.34, 0.66 + b), (0.28, 0.60 + b)], beard)
        c.poly([(0.34, 0.49 + b), (0.42, 0.485 + b), (0.435, 0.55 + b), (0.40, 0.60 + b)], shade(beard, 1.2))
        c.line([(0.35, 0.505 + b), (0.43, 0.505 + b)], shade(beard, 1.35), 0.022)  # moustache
        c.rect(0.405, 0.455 + b, 0.43, 0.485 + b, shade(skin, 0.86))  # nose
        c.poly([(0.19, 0.415 + b), (0.20, 0.35 + b), (0.27, 0.315 + b), (0.37, 0.32 + b), (0.42, 0.37 + b), (0.42, 0.41 + b)], cap)
        c.poly([(0.21, 0.36 + b), (0.27, 0.32 + b), (0.36, 0.325 + b), (0.34, 0.35 + b)], shade(cap, 1.35))
        c.rect(0.28, 0.395 + b, 0.485, 0.42 + b, shade(cap, 0.7))
        c.line([(0.35, 0.44 + b), (0.39, 0.44 + b)], shade(beard, 0.8), 0.02)  # brow
        c.circle(0.375, 0.462 + b, 0.014, (20, 14, 10, 255))
        s = (0.31, 0.60 + b)
        sleeve = shade(coat, 0.9)
        if arm == "point":
            e, h = (0.45, 0.61 + b), (0.60, 0.55 + b)
        elif arm == "take":
            e, h = (0.41, 0.70 + b), (0.56, 0.67 + b)
        elif arm == "wave":
            e, h = (0.45, 0.58 + b), (0.53, 0.42 + b)
        else:
            e, h = (0.33, 0.73 + b), (0.45, 0.70 + b)
            c.poly([(0.42, 0.60 + b), (0.55, 0.57 + b), (0.57, 0.70 + b), (0.44, 0.73 + b)], hexc("#7a2e26"))  # the day book
            c.poly([(0.44, 0.615 + b), (0.54, 0.59 + b), (0.555, 0.685 + b), (0.455, 0.71 + b)], hexc("#efe4c8"))
            c.line([(0.46, 0.64 + b), (0.53, 0.622 + b)], hexc("#8a7a5a"), 0.012)
            c.line([(0.465, 0.67 + b), (0.535, 0.652 + b)], hexc("#8a7a5a"), 0.012)
        c.line([s, e], hexc("#1c140c"), 0.115)
        c.line([e, h], hexc("#1c140c"), 0.10)
        c.line([s, e], sleeve, 0.08)
        c.line([e, h], sleeve, 0.065)
        arms.hand(c, h[0], h[1], skin)
    return anim.render48(draw)


def you(k=0):
    """You standing, empty-handed."""
    return op("Anim/player_creep_strip_idle.png").crop((k * 48, 0, k * 48 + 48, 48))


# ------------------------------------------------------------------------------------------------ new places

VW = 320  # a scene's width: the window shows 248 px of its middle, a phone 126


def tent(d, x, b, w, h, cols):
    """A ridge tent seen from the front, its flap open."""
    lo, mid, hi = cols
    d.polygon([(x - w, b), (x, b - h), (x + w, b)], fill=mid)
    d.polygon([(x - w, b), (x, b - h), (x - w // 3, b)], fill=hi)
    d.polygon([(x + w, b), (x, b - h), (x + w // 2, b)], fill=lo)
    d.polygon([(x - w // 4, b), (x, b - h + 6), (x + w // 4, b)], fill=(44, 28, 22))
    d.line([(x, b - h - 3), (x, b - h + 1)], fill=(110, 78, 48))
    for k in (-1, 1):
        d.line([(x + k * w, b), (x + k * (w + 4), b + 1)], fill=(190, 170, 130))


def fire(im, x, b, t, glow=1.0, reach=60):
    """A campfire in its ring of stones, and the light it throws."""
    a = np.asarray(im).astype(float)
    yy, xx = np.mgrid[0:im.height, 0:im.width]
    q = np.clip(1 - np.sqrt((xx - x) ** 2 + ((yy - b + 4) * 1.5) ** 2) / (reach + 3 * math.sin(TAU * t)), 0, 1) ** 1.6
    a[..., :3] = a[..., :3] * (1 + q[..., None] * glow * np.array((1.5, .8, .3))) + q[..., None] * glow * np.array((52, 24, 6))
    im.paste(Image.fromarray(np.dstack([fs._dither(a[..., :3]) if im.size == (W, H) else a[..., :3].clip(0, 255).astype(np.uint8), a[..., 3].astype(np.uint8)]), "RGBA"))
    d = ImageDraw.Draw(im)
    for k in range(5):
        d.ellipse([x - 9 + k * 4, b - 2, x - 6 + k * 4, b + 1], fill=(96, 90, 92), outline=(52, 46, 50))
    d.line([(x - 6, b - 1), (x + 5, b - 4)], fill=(92, 56, 32), width=2)
    d.line([(x + 6, b - 1), (x - 5, b - 4)], fill=(116, 72, 40), width=2)
    for k, (col, hh, ww) in enumerate((((236, 96, 32), 13, 5), ((255, 172, 60), 9, 3.4), ((255, 240, 170), 5, 1.8))):
        for j in (-1, 0, 1):
            f = hh * (.72 if j else 1) + 1.6 * math.sin(TAU * (t * 2 + j * .33 + k * .2))
            X = x + j * ww * .8
            d.polygon([(X - ww * .7, b - 3), (X + .8 * math.sin(TAU * (t * 2 + j * .4)), b - 3 - f), (X + ww * .7, b - 3)], fill=col)
    r = random.Random(3)
    for _ in range(9):
        u = (t + r.random()) % 1
        d.point((x + r.uniform(-7, 7) + 4 * math.sin(TAU * u), b - 12 - 26 * u), fill=(255, 190, 90, int(255 * (1 - u))))


def camp(t=0.4):
    """Hale's camp at the forest's edge as the sun comes up: tents, the fire, the notice post, the first logs."""
    im = strip("tree_normal", "dawn", t).crop((500, 0, 500 + VW, H))
    d = ImageDraw.Draw(im)
    cream, rust, blue = ((150, 112, 84), (206, 164, 120), (246, 208, 158)), ((108, 48, 44), (158, 74, 58), (208, 112, 84)), ((56, 66, 104), (84, 102, 146), (134, 152, 190))
    tent(d, 250, 50, 22, 27, blue)
    tent(d, 206, 51, 25, 31, cream)
    tent(d, 62, 50, 20, 25, rust)
    for x0, x1 in ((62, 134), (134, 206)):  # bunting from tent to post to tent
        for q in range(0, 13):
            u = q / 12
            x, y = x0 + (x1 - x0) * u, 21 + 9 * 4 * u * (1 - u) + math.sin(TAU * (t + u)) * .6 - (3 if x0 > 100 else 0) * u
            d.point((x, y), fill=(236, 216, 170))
            if q % 2 and q < 12:
                d.polygon([(x - 2, y), (x + 2, y), (x, y + 4)], fill=[(196, 62, 50), (240, 200, 110), (76, 124, 160)][q // 2 % 3])
    d.rectangle([133, 16, 135, 52], fill=(104, 68, 42))  # the camp's post, its lantern
    d.line([(133, 16), (133, 52)], fill=(152, 104, 64))
    return im


def tear(im, x, y0, y1, t):
    """The rift: a jagged slit of violet with a pale heart, its glow on the sky."""
    h, w = im.height, im.width
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    mid = (y0 + y1) / 2
    lean = lambda y: x + (y - mid) * .22 + 2.2 * np.sin(y * .55) + 1.1 * np.sin(y * 1.3 + 1)  # noqa: E731
    half = 4.6 * np.clip(1 - ((yy - mid) / ((y1 - y0) / 2)) ** 2, 0, 1) ** .7
    q = np.abs(xx - lean(yy))
    a = np.asarray(im).astype(float)
    halo = np.clip(1 - np.sqrt((xx - x) ** 2 + ((yy - mid) * 1.2) ** 2) / 78, 0, 1) ** 2.2 * (.9 + .1 * math.sin(TAU * t))
    ring = np.sin(np.arctan2(yy - mid, xx - x) * 9 + 2 * math.sin(TAU * t)) * .16 + .84
    a[..., :3] += (halo * ring)[..., None] * np.array((150, 78, 214))
    inside = q < half
    a[inside, :3] = np.array((150, 96, 240))
    a[q < half * .62, :3] = (196, 170, 255)
    a[q < half * .3, :3] = (236, 255, 250)
    edge = (q >= half) & (q < half + 1.2) & (half > .4)
    a[edge, :3] = (126, 232, 224)
    a[..., :3] = np.floor(a[..., :3].clip(0, 255) / 255 * 15 + np.tile(fs.DITHER[:4, :4], (h // 4 + 1, w // 4 + 1, 1))[:h, :w] + .5).clip(0, 15) * 17
    im.paste(Image.fromarray(a.astype(np.uint8), "RGBA"))


def overlook(t=0.4):
    """Night at the camp: the Spire, the tear beside it, things climbing down, the tents' lamps."""
    im = sky("night").crop((300, 0, 300 + VW, H))
    tear(im, 176, 3, 35, t)
    d = ImageDraw.Draw(im)
    r = random.Random(5)
    for x in range(VW):  # two ranges, the far one paler
        y = 40 + 4 * math.sin(x / 19) + 2.4 * math.sin(x / 7.3) + 2 * math.sin(x / 41 + 2)
        d.line([(x, y), (x, H)], fill=(44, 46, 92))
    pts = [(108, 50), (116, 36), (121, 30), (124, 17), (127, 12), (129, 4), (132, 13), (135, 19), (138, 31), (146, 38), (153, 52)]  # the Spire
    d.polygon(pts, fill=(30, 28, 62))
    d.polygon([(129, 4), (132, 13), (135, 19), (138, 31), (146, 38), (153, 52), (136, 50), (131, 26)], fill=(76, 58, 124))
    for x, y in ((127, 20), (125, 30), (130, 36)):
        d.point((x, y), fill=(255, 206, 110))
    for x, y in ((170, 38), (166, 41), (178, 37)):  # what climbs down
        d.line([(x, y), (x + 1, y + 1)], fill=(18, 12, 34))
        d.point((x, y), fill=(126, 232, 224))
    for x in range(VW):
        y = 47 + 2.2 * math.sin(x / 27 + 1) + 1.2 * math.sin(x / 9.5)
        d.line([(x, y), (x, H)], fill=(24, 34, 58))
    for _ in range(34):  # the forest's edge
        x, h = r.randrange(VW), r.randint(8, 15)
        if 92 < x < 208:
            h = 6
        for i in range(h):
            d.line([(x - i * .32, 50 - h + i), (x + i * .32, 50 - h + i)], fill=(18, 32, 48) if i % 3 else (26, 46, 60))
    g = np.asarray(fs.GROUND).astype(float)[:, 300:300 + VW].copy()
    g[..., :3] *= np.array((.34, .42, .66))
    im.alpha_composite(Image.fromarray(g.clip(0, 255).astype(np.uint8), "RGBA"))
    d = ImageDraw.Draw(im)
    tent(d, 262, 51, 23, 28, ((58, 46, 62), (92, 74, 84), (128, 104, 104)))
    tent(d, 48, 50, 21, 26, ((44, 28, 48), (74, 42, 60), (108, 62, 72)))
    for x, b in ((262, 51), (48, 50)):
        d.polygon([(x - 5, b), (x, b - 20), (x + 5, b)], fill=(255, 196, 96))
        d.polygon([(x - 2, b), (x, b - 12), (x + 2, b)], fill=(255, 236, 170))
    return im


def shop(t=0.4):
    """The general store's counter at dusk."""
    im = Image.new("RGBA", (540, 290))
    spec("shop_living_dusk", im, t)
    return im.crop((110, 202, 110 + VW, 202 + H))


# step id -> (scene at t, the hour it falls on). x0 is where the shown part starts in a 960 px strip.
def scenes():
    cut = lambda f, x0: lambda t: f(t).crop((x0, 0, x0 + VW, H))  # noqa: E731

    def hearth(f, x, b, glow=1.0, reach=60):
        def draw(t):
            im = f(t)
            fire(im, x, b, t, glow, reach)
            return im
        return draw
    return {
        "camp": hearth(camp, 160, 60, .42, 46),
        "logs": cut(lambda t: strip("tree_normal", "dawn", t), 440),
        "ore": cut(mine, 470),
        "bars": cut(lambda t: strip("smithy", "day", t), 300),
        "food": cut(lambda t: strip("spot_shrimp", "day", t), 372),
        "sword": cut(lambda t: strip("smithy", "day", t), 480),
        "fight": cut(yard, 128),
        "sell": shop,
        "pen": cut(lambda t: strip("pen_small", "dusk", t), 290),
        "farewell": hearth(overlook, 160, 61, .8, 66),
    }


N, FPS = 24, 12
if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "art"), exist_ok=True)
    out = lambda n: os.path.join(HERE, "art", n + ".png")  # noqa: E731
    for name, f in scenes().items():
        f(.4).save(out("s_" + name))
    for name in ("camp", "logs", "farewell"):  # these move in the gifs: 24 frames side by side, 2 s
        st = Image.new("RGBA", (VW * N, H))
        for i in range(N):
            st.paste(scenes()[name](i / N if name != "logs" else i / FPS), (i * VW, 0))
        st.save(out("m_" + name))
    for a in ("ledger", "point", "take", "wave"):
        st = Image.new("RGBA", (96, 48))
        st.paste(hale(0, a), (0, 0))
        st.paste(hale(1, a), (48, 0))
        st.save(out("hale_" + a))
    y = Image.new("RGBA", (96, 48))
    y.paste(you(0), (0, 0))
    y.paste(you(1), (48, 0))
    y.save(out("you"))
    ns = list(scenes())
    sheet = Image.new("RGB", (VW * 3 * 2 + 10, (H * 3 + 10) * 5))
    for i, n in enumerate(ns):
        sheet.paste(Image.open(out("s_" + n)).convert("RGB").resize((VW * 3, H * 3), 0), (i % 2 * (VW * 3 + 10), i // 2 * (H * 3 + 10)))
    if len(sys.argv) > 1:
        sheet.save(os.path.join(sys.argv[1], "scenes.png"))
