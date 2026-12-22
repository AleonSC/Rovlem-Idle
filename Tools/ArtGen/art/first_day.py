"""The tutorial's scenes (Core ContentDb.Tutorial.cs; TutorialScene.cs; mockups/first-day-living): each step of First Day
plays out where it happens, at its own hour, dawn to night.

- fx(done): "firstday_<scene>" (BackdropFx), a 4 s loop, VW x 72 at the strips' 2x pixels. The forest, mine, forge, shore,
  yard, shop and pen are cut from the game's own strips (done: what backdrops.py has drawn so far); Hale's camp at dawn
  and at night, under the tear, are drawn here. It also writes Art/FirstDay: a still of each (the sidebar's card) and Hale
  on his feet, a strip per pose: rest, breath, talking, blink; and the trail's sun and moon.
A new step needs a scene in SCENES (CONTENT_RULES.md).
Only + - * / sqrt floor on numpy and python's math, so the art check matches on any CPU."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw

from . import arms, farm_strip as fs, wardrobe
from .core import ART, Style, hexc, render, shade

VW, H, N, FPS, TAU = 320, 72, 24, 6, math.tau
FIRE_N, FIRE_FPS = 24, 12

# ------------------------------------------------------------------------------------------------ the strips' places

CLOUDS = {"dawn": (1, .84, .8, .9), "day": (1, 1, 1, .9), "dusk": (1, .66, .62, .9), "night": (.36, .42, .62, .5)}


def sky(look):
    im = Image.open(os.path.join(ART, "FarmStrip", "sky_%s.png" % look)).convert("RGBA")
    if look == "night":
        im.alpha_composite(Image.open(os.path.join(ART, "FarmStrip", "stars_0.png")).convert("RGBA"))
    a = np.asarray(Image.open(os.path.join(ART, "FarmStrip", "clouds_light.png")).convert("RGBA")).astype(np.float64)
    im.alpha_composite(Image.fromarray((a * np.array(CLOUDS[look])).clip(0, 255).astype(np.uint8), "RGBA"))
    return im


def play(im, spec, t):
    """A BackdropFx spec's loops over im, t seconds in."""
    for _, x, y, fps, frames, *_ in spec["loops"]:
        im.alpha_composite(frames[int(t * fps) % len(frames)], (x, y))
    return im


def strip(done, sid, look, x0):
    """A strip's place at one look, from scene x0."""
    base = sky(look)
    return lambda t: play(base.copy(), done["farmstrip_%s_living_%s" % (sid, look)], t).crop((x0, 0, x0 + VW, H))


def mine(done, x0):
    base = Image.open(os.path.join(ART, "MineStrip", "rock_copper.png")).convert("RGBA")
    return lambda t: play(base.copy(), done["minestrip"], t).crop((x0, 0, x0 + VW, H))


def whole(done, name, size, x0, y0):
    """A piece of a scene whose loops cover it."""
    return lambda t: play(Image.new("RGBA", size), done[name], t).crop((x0, y0, x0 + VW, y0 + H))


# ------------------------------------------------------------------------------------------------ Hale's camp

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


def _dither(rgb, levels):
    h, w = rgb.shape[:2]
    d = np.tile(fs.DITHER[:4, :4], (h // 4 + 1, w // 4 + 1, 1))[:h, :w]
    return (np.floor(rgb.clip(0, 255) / 255 * levels + d + .5).clip(0, levels) * 255 / levels).astype(np.uint8)


def firelight(im, x, b, glow, reach):
    """What a campfire at (x, b) throws on the ground round it."""
    a = np.asarray(im).astype(np.float64)
    yy, xx = np.mgrid[0:im.height, 0:im.width].astype(np.float64)
    q = np.clip(1 - np.sqrt((xx - x) * (xx - x) + (yy - b + 4) * (yy - b + 4) * 2.25) / reach, 0, 1)
    q = (q * np.sqrt(q))[..., None] * glow
    lit = a[..., :3] * (1 + q * np.array((1.5, .8, .3))) + q * np.array((52, 24, 6))
    return Image.fromarray(np.dstack([np.where(q > 0, _dither(lit, 20), a[..., :3]).astype(np.uint8), np.full((im.height, im.width), 255, np.uint8)]), "RGBA")


FIRE_W, FIRE_H = 32, 46


def fire():
    """The campfire in its ring of stones with sparks rising: its foot at (16, 43)."""
    out, spots = [], [(p.random(), p.uniform(-7, 7)) for p in [random.Random(3)] for _ in range(9)]
    x, b = 16, 43
    for i in range(FIRE_N):
        t = i / FIRE_N
        im = Image.new("RGBA", (FIRE_W, FIRE_H))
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
        for ph, dx in spots:
            u = (t + ph) % 1
            d.point((round(x + dx + 4 * math.sin(TAU * u)), round(b - 12 - 26 * u)), fill=(255, 190, 90, int(255 * (1 - u))))
        out.append(im)
    return out


CREAM, RUST, BLUE = ((150, 112, 84), (206, 164, 120), (246, 208, 158)), ((108, 48, 44), (158, 74, 58), (208, 112, 84)), ((56, 66, 104), (84, 102, 146), (134, 152, 190))


def camp(done):
    """The camp at the forest's edge as the sun comes up: tents, bunting, the first logs."""
    wood = strip(done, "tree_normal", "dawn", 500)

    def at(t):
        im = wood(t)
        d = ImageDraw.Draw(im)
        tent(d, 250, 50, 22, 27, BLUE)
        tent(d, 206, 51, 25, 31, CREAM)
        tent(d, 62, 50, 20, 25, RUST)
        for x0, x1 in ((62, 134), (134, 206)):  # bunting from tent to post to tent
            for q in range(13):
                u = q / 12
                x = round(x0 + (x1 - x0) * u)
                y = round(21 + 36 * u * (1 - u) + math.sin(TAU * (t / 4 + u)) * .8 - (3 if x0 > 100 else 0) * u)
                d.point((x, y), fill=(236, 216, 170))
                if q % 2:
                    d.polygon([(x - 2, y), (x + 2, y), (x, y + 4)], fill=[(196, 62, 50), (240, 200, 110), (76, 124, 160)][q // 2 % 3])
        d.rectangle([133, 16, 135, 52], fill=(104, 68, 42))
        d.line([(133, 16), (133, 52)], fill=(152, 104, 64))
        return firelight(im, 160, 60, .42, 46)
    return at


def tear(im, x, y0, y1, t):
    """The rift: a jagged slit of violet with a pale heart, its glow on the sky."""
    h, w = im.height, im.width
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    mid = (y0 + y1) / 2
    lean = np.array([x + (y - mid) * .22 + 2.2 * math.sin(y * .55) + 1.1 * math.sin(y * 1.3 + 1) for y in range(h)])[:, None]
    half = 4.6 * np.sqrt(np.clip(1 - ((yy - mid) / ((y1 - y0) / 2)) ** 2, 0, 1))
    q = np.abs(xx - lean)
    a = np.asarray(im).astype(np.float64)
    halo = np.clip(1 - np.sqrt((xx - x) * (xx - x) + (yy - mid) * (yy - mid) * 1.44) / 78, 0, 1)
    rays = np.array([[.84 + .16 * math.sin(math.atan2(j - mid, i - x) * 9 + 1.2 * math.sin(TAU * t)) for i in range(w)] for j in range(h)])
    a[..., :3] += (halo * halo * rays * (.88 + .12 * math.sin(TAU * t)))[..., None] * np.array((150, 78, 214))
    a[q < half, :3] = (150, 96, 240)
    a[q < half * .62, :3] = (196, 170, 255)
    a[q < half * (.3 + .08 * math.sin(TAU * t * 2)), :3] = (236, 255, 250)
    a[(q >= half) & (q < half + 1.2) & (half > .4), :3] = (126, 232, 224)
    return Image.fromarray(np.dstack([_dither(a[..., :3], 15), np.full((h, w), 255, np.uint8)]), "RGBA")


SPIRE = [(108, 50), (116, 36), (121, 30), (124, 17), (127, 12), (129, 4), (132, 13), (135, 19), (138, 31), (146, 38), (153, 52)]


def overlook():
    """Night at the camp: the Spire, the tear beside it, things climbing down, the tents' lamps lit."""
    base = sky("night").crop((300, 0, 300 + VW, H))
    land = Image.new("RGBA", (VW, H))
    d, r = ImageDraw.Draw(land), random.Random(5)
    for x in range(VW):
        y = round(40 + 4 * math.sin(x / 19) + 2.4 * math.sin(x / 7.3) + 2 * math.sin(x / 41 + 2))
        d.line([(x, y), (x, H)], fill=(44, 46, 92))
    d.polygon(SPIRE, fill=(30, 28, 62))
    d.polygon(SPIRE[5:] + [(136, 50), (131, 26)], fill=(76, 58, 124))
    for x, y in ((127, 20), (125, 30), (130, 36)):
        d.point((x, y), fill=(255, 206, 110))
    for x in range(VW):
        y = round(47 + 2.2 * math.sin(x / 27 + 1) + 1.2 * math.sin(x / 9.5))
        d.line([(x, y), (x, H)], fill=(24, 34, 58))
    for _ in range(34):  # the forest's edge
        x, h = r.randrange(VW), r.randint(8, 15)
        if 92 < x < 208:
            h = 6
        for i in range(h):
            d.line([(round(x - i * .32), 50 - h + i), (round(x + i * .32), 50 - h + i)], fill=(18, 32, 48) if i % 3 else (26, 46, 60))
    g = np.asarray(fs.GROUND).astype(np.float64)[:, 300:300 + VW] * np.array((.34, .42, .66, 1))
    land.alpha_composite(Image.fromarray(g.clip(0, 255).astype(np.uint8), "RGBA"))
    d = ImageDraw.Draw(land)
    tent(d, 262, 51, 23, 28, ((58, 46, 62), (92, 74, 84), (128, 104, 104)))
    tent(d, 48, 50, 21, 26, ((44, 28, 48), (74, 42, 60), (108, 62, 72)))
    for x, b in ((262, 51), (48, 50)):
        d.polygon([(x - 5, b), (x, b - 20), (x + 5, b)], fill=(255, 196, 96))
        d.polygon([(x - 2, b), (x, b - 12), (x + 2, b)], fill=(255, 236, 170))

    def at(t):
        im = tear(base, 176, 3, 35, t / 4)
        im.alpha_composite(land)
        d = ImageDraw.Draw(im)
        for k, (x, y) in enumerate(((170, 36), (178, 35), (174, 35))):  # what climbs down, one after the other
            u = (t / 4 + k / 3) % 1
            X, Y = round(x - 6 * u), round(y + 7 * u)
            if u < .8:
                d.line([(X, Y), (X + 1, Y + 1)], fill=(18, 12, 34))
                d.point((X, Y), fill=(126, 232, 224))
        return firelight(im, 160, 61, .8, 66)
    return at


# Scene -> (what draws it from the scenes done so far, where its campfire burns or None). TutorialStep.Scene names one.
SCENES = {
    "camp": (camp, (160, 60)),
    "forest": (lambda done: strip(done, "tree_normal", "dawn", 440), None),
    "mine": (lambda done: mine(done, 470), None),
    "forge": (lambda done: strip(done, "smithy", "day", 300), None),
    "shore": (lambda done: strip(done, "spot_shrimp", "day", 372), None),
    "anvil": (lambda done: strip(done, "smithy", "day", 480), None),
    "yard": (lambda done: whole(done, "combat_bar_training_yard", (576, H), 128, 0), None),
    "shop": (lambda done: whole(done, "shop_living_dusk", (540, 290), 110, 202), None),
    "pen": (lambda done: strip(done, "pen_small", "dusk", 290), None),
    "night": (lambda done: overlook(), (160, 61)),
}


# ------------------------------------------------------------------------------------------------ Hale

SKIN, BEARD, COAT, CAP = "#d8a47c", "#a8a094", "#8a6438", "#5a4028"
POSES = ("ledger", "point", "take", "wave")


def hale(arm, bob=0, talk=False, blink=False):
    """Foreman Hale side on, facing right (npc_hale's colours): a long tan coat over a shirt, flat cap, a full grey beard."""
    b = bob / 48
    coat, cap, skin, beard = (hexc(x) for x in (COAT, CAP, SKIN, BEARD))
    up = .025 if talk else 0  # the hand moves as he talks

    def draw(c):
        c.ellipse(0.08, 0.90, 0.54, 0.98, (0, 0, 0, 70))
        for x0, y0, x1, col in ((.205, .77, .29, "#4e4a52"), (.325, .77, .41, "#3c3840"), (.205, .87, .295, "#33241a"), (.325, .87, .435, "#281b13")):
            c.rect(x0, y0, x1, 0.94, hexc(col))
        # the coat, a little broader than a worker's, its skirt to the knee
        c.poly([(0.13, 0.86 + b), (0.165, 0.70 + b), (0.165, 0.56 + b), (0.22, 0.53 + b), (0.41, 0.53 + b), (0.445, 0.58 + b), (0.45, 0.70 + b), (0.46, 0.84 + b)], coat)
        c.poly([(0.36, 0.55 + b), (0.44, 0.57 + b), (0.45, 0.70 + b), (0.46, 0.84 + b), (0.40, 0.85 + b)], shade(coat, 1.22))
        c.poly([(0.13, 0.86 + b), (0.165, 0.70 + b), (0.165, 0.56 + b), (0.215, 0.55 + b), (0.21, 0.86 + b)], shade(coat, 0.72))
        c.line([(0.40, 0.56 + b), (0.41, 0.85 + b)], hexc("#e8dcc0"), 0.022)  # the shirt between the lapels
        c.rect(0.165, 0.70 + b, 0.45, 0.735 + b, hexc("#3e2818"))
        c.rect(0.38, 0.70 + b, 0.42, 0.735 + b, hexc("#e0b050"))
        c.line([(0.13, 0.86 + b), (0.46, 0.845 + b)], shade(coat, 0.55), 0.02)
        c.rect(0.20, 0.745 + b, 0.27, 0.80 + b, shade(coat, 0.88))  # a pocket
        c.circle(0.31, 0.45 + b, 0.105, skin)
        c.rect(0.19, 0.42 + b, 0.245, 0.51 + b, beard)  # hair at the back
        jaw = .015 if talk else 0
        c.poly([(0.25, 0.49 + b), (0.42, 0.485 + b), (0.435, 0.55 + b + jaw), (0.40, 0.63 + b + jaw), (0.34, 0.66 + b + jaw), (0.28, 0.60 + b)], beard)
        c.poly([(0.34, 0.49 + b), (0.42, 0.485 + b), (0.435, 0.55 + b + jaw), (0.40, 0.60 + b + jaw)], shade(beard, 1.2))
        c.line([(0.35, 0.505 + b), (0.43, 0.505 + b)], shade(beard, 1.35), 0.022)  # moustache
        if talk:
            c.rect(0.375, 0.525 + b, 0.42, 0.545 + b, hexc("#5a2a22"))
        c.rect(0.405, 0.455 + b, 0.43, 0.485 + b, shade(skin, 0.86))  # nose
        c.poly([(0.19, 0.415 + b), (0.20, 0.35 + b), (0.27, 0.315 + b), (0.37, 0.32 + b), (0.42, 0.37 + b), (0.42, 0.41 + b)], cap)
        c.poly([(0.21, 0.36 + b), (0.27, 0.32 + b), (0.36, 0.325 + b), (0.34, 0.35 + b)], shade(cap, 1.35))
        c.rect(0.28, 0.395 + b, 0.485, 0.42 + b, shade(cap, 0.7))
        c.line([(0.35, 0.44 + b), (0.39, 0.44 + b)], shade(beard, 0.8), 0.02)  # brow
        c.circle(0.375, 0.462 + b, 0.014, shade(skin, 0.8) if blink else (20, 14, 10, 255))
        s, sleeve = (0.31, 0.60 + b), shade(coat, 0.9)
        if arm == "point":
            e, h = (0.45, 0.61 + b - up), (0.60, 0.55 + b - up)
        elif arm == "take":
            e, h = (0.41, 0.70 + b), (0.56, 0.67 + b - up)
        elif arm == "wave":
            e, h = (0.45, 0.58 + b), (0.58 if talk else 0.52, 0.43 + b if talk else 0.41 + b)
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
    return render(draw, Style("pixel48", 48, 1, 1, False))


SUN = (".g.gg.g.", "..oooo..", "goooooog", ".oooooo.", ".oooooo.", "goooooog", "..oooo..", ".g.gg.g.")
MOON = ("...mm...", "..mm....", ".mmm....", ".mmm....", ".mmmm...", "..mmmmm.", "...mmm..", "........")
INKS = {"o": (255, 214, 110, 255), "g": (217, 173, 85, 255), "m": (185, 200, 238, 255)}


def orb(rows):
    """The trail's ends: a sun where the day starts, a moon where it's over."""
    im = Image.new("RGBA", (8, 8))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in INKS:
                im.putpixel((x, y), INKS[c])
    return im


def build():
    """Art/FirstDay: the trail's sun and moon, and Hale's poses, four frames each: at rest, breathing, talking, blinking (TutorialScene.cs)."""
    d = os.path.join(ART, "FirstDay")
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):  # all generated: clear renamed ones
        if old.endswith(".png"):
            os.remove(os.path.join(d, old))
    orb(SUN).save(os.path.join(d, "sun.png"))
    orb(MOON).save(os.path.join(d, "moon.png"))
    for pose in POSES:
        st = Image.new("RGBA", (48 * 4, 48))
        for k, kw in enumerate(({}, {"bob": 1}, {"talk": True}, {"blink": True})):
            st.paste(hale(pose, **kw), (k * 48, 0))
        st.save(os.path.join(d, "hale_%s.png" % pose))


def fx(done):
    """Spec name -> its BackdropFx loops; draws Art/FirstDay on the way."""
    build()
    out, flames = {}, fire()
    for name, (make, hearth) in SCENES.items():
        at = make(done)
        frames = [at(i / FPS) for i in range(N)]
        loops = [("firstday_" + name, 0, 0, FPS, frames)]
        still = frames[0].copy()
        if hearth:
            x, y = hearth[0] - 16, hearth[1] - 43
            loops.append(("firstday_fire", x, y, FIRE_FPS, flames))
            still.alpha_composite(flames[0], (x, y))
        still.convert("RGB").save(os.path.join(ART, "FirstDay", name + ".png"))
        out["firstday_" + name] = {"scene_w": VW, "scene_h": H, "loops": loops}
    return out
