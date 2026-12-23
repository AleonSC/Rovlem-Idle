"""Arcana in strip mode (WorkScene.cs; mockups/arcana-strip): the caster and what the spell works on. The places behind are
arcana_strip.py; the small rune circle (arcana.circle_clips) and the 7-frame "cast" stay as a fallback.

As Husbandry's barn chores (barn_poses.py, whose frames and counts these share), a spell is a job of STAGES casts, then a new one:
a parched bed rained into flower, cold coals to a fire, a sprout to a fruit tree, a sail raised and filled, the fog cleared from an
orb, a crate filled with what alchemy makes.
  "player_cast_strip"  the caster, 26 frames of 48 px: the wand raised, then thrown at the target; the other hand held behind them.
                       One clip for every spell, the wand's tip in the tool's metal
  "<spell>_job"        what's worked, FRAMES per stage, WIDE x 48 in a grid of COLS, standing AT px into the caster's frame (left of
                       it: the glyph the spell costs floats over the hand behind, and crumbles into light that streams to the wand).
                       The first 24 frames follow the hands; from the impact on they are played by the clock (WorkScene.JobFrame)
  "<spell>_burst"      a puff of sparks for a click
All are drawn on one canvas CW wide, the caster's frame starting PX in. You are seen at 3x, where only the lowest 42 px show."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import arms
from .arcana import ALCHEMY
from .barn_poses import COLS, FRAMES, HANDS, STAGES, keys
from .chore_poses import BURST, IMPACT, RECOVER, bits, lerp, outline, shade
from .core import ground
from .philters import RECIPES

CW, PX, TAU = 116, 12, math.tau
AT, WIDE = -2, 104  # WorkScene.cs SpellAt, SpellWide
VERB = "cast_strip"
WOODC, GOLD, WHITE = (150, 104, 66), (226, 178, 84), (255, 252, 236)
#   spell: the glyph it costs, its light, where it lands (None: over the plinth)
SPELLS = {"cast_hydrate_plots": ("water", (96, 184, 250), (75, 13)), "cast_kindle_forge": ("fire", (255, 142, 56), (76, 22)),
          "cast_quicken_roots": ("mud", (132, 232, 128), (76, 32)), "cast_fair_winds": ("air", (206, 244, 255), (82, 18)),
          "cast_scrying": ("storm", (120, 206, 255), (72, 20)),
          "transmute_copper_tin": ("earth", (150, 206, 120), None), "transmute_sand_glass": ("fire", (255, 150, 70), None),
          "transmute_logs_coal": ("fire", (255, 142, 56), None), "transmute_bones_compost": ("mud", (176, 214, 110), None),
          "transmute_iron_silver": ("steam", (190, 224, 250), None), "transmute_silver_gold": ("magma", (255, 206, 84), None),
          "distill_storm_philter": ("storm", (127, 176, 255), None), "distill_mist_philter": ("steam", (207, 226, 234), None),
          "distill_mirror_philter": ("smoke", (217, 178, 246), None), "distill_midas_philter": ("magma", (248, 200, 74), None),
          "distill_void_philter": ("void", (150, 96, 230), None), "distill_star_philter": ("soul", (111, 224, 208), None)}
NODES = tuple(SPELLS)
# How many pieces circle the plinth: what the recipe takes (ContentDb.Arcana.cs; a core test checks).
COUNT = {"transmute_copper_tin": 3, "transmute_sand_glass": 2, "transmute_logs_coal": 3, "transmute_bones_compost": 2,
         "transmute_iron_silver": 4, "transmute_silver_gold": 3,
         "distill_storm_philter": 1, "distill_mist_philter": 1, "distill_mirror_philter": 1, "distill_midas_philter": 1, "distill_void_philter": 1,
         "distill_star_philter": 1}  # one potion: its glyphs do the circling (distil)
RUNES = {"water": [(1, 1), (2, 2), (1, 3), (2, 4)], "fire": [(2, 1), (1, 2), (3, 2), (1, 3), (2, 3), (3, 3), (2, 4)], "mud": [(1, 1), (2, 2), (3, 1), (2, 3), (2, 4)],
         "air": [(1, 2), (2, 1), (3, 2), (1, 4), (2, 3), (3, 4)], "storm": [(3, 1), (2, 2), (1, 3), (2, 3), (3, 3), (2, 4), (1, 5)],
         "earth": [(1, 1), (2, 1), (3, 1), (2, 2), (2, 3), (1, 4), (2, 4), (3, 4)], "steam": [(1, 1), (3, 1), (2, 2), (1, 3), (3, 3), (1, 5), (3, 5)],
         "magma": [(1, 1), (3, 1), (2, 2), (2, 3), (1, 4), (3, 4)], "smoke": [(2, 1), (3, 2), (2, 3), (1, 4), (2, 5)],
         "void": [(1, 1), (2, 1), (3, 1), (1, 2), (3, 2), (1, 3), (3, 3), (1, 4), (2, 4), (3, 4)], "soul": [(2, 1), (1, 2), (2, 2), (3, 2), (2, 3), (2, 4), (2, 5)]}


def canvas():
    im = Image.new("RGBA", (CW, 48))
    return im, ImageDraw.Draw(im)


def lay(*fns):
    """Each drawn on one layer, outlined as one."""
    im, d = canvas()
    for f in fns:
        f(d)
    return outline(im)


def shadow(im, x0, x1):
    ground(im, (x0 + x1) / 2, (x1 - x0) / 2)


def star(d, x, y, r, c):
    d.line((x - r, y, x + r, y), fill=c)
    d.line((x, y - r, x, y + r), fill=c)
    d.point((x, y), fill=(255, 255, 255))


def burst(d, x, y, u, c, n=14, reach=15, up=5):
    """Sparks thrown from x, y; u 0-1."""
    for i in range(n):
        a = i * TAU / n + 0.4
        k = reach * (0.5 + (i * 7 % 5) / 8) * u ** 0.6
        q = (x + k * math.cos(a), y + k * math.sin(a) * 0.8 - up * u)
        if u < 0.55:
            d.rectangle((q[0], q[1], q[0] + 1, q[1] + 1), fill=c if i % 3 else WHITE)
        else:
            d.point(q, fill=c if i % 3 else WHITE)


# ---------------------------------------------------------------- the wells: (canvas, light, casts done of five, clock, seconds since the last landed or None)

def soil_bed(im, wet):
    def f(d):
        d.polygon([(56, 38), (106, 38), (103, 46), (59, 46)], fill=(178, 124, 80))
        d.line((56, 38, 106, 38), fill=(220, 166, 112))
        for x in (68, 81, 94):
            d.line((x, 39, x, 46), fill=(130, 86, 56))
        d.line((59, 42, 103, 42), fill=(146, 98, 64))
        c = [(196, 160, 112), (168, 128, 88), (138, 98, 68), (112, 78, 56), (96, 66, 50), (84, 58, 46)][wet]
        d.rectangle((58, 35, 104, 38), fill=c)
        d.line((58, 35, 104, 35), fill=shade(c, 1.2))
        if wet < 2:  # parched
            for x in (63, 72, 84, 97):
                d.line((x, 35, x + 2, 38), fill=shade(c, 0.6))
    im.alpha_composite(lay(f))


def plant(d, x, n):
    g, lt = (86, 152, 66), (136, 200, 88)
    if n == 0:  # wilted
        d.line([(x, 34), (x, 31), (x + 3, 30), (x + 4, 32)], fill=(170, 146, 82))
        return
    h = (0, 3, 6, 9, 11, 13)[n]
    d.line((x, 34, x, 34 - h), fill=g, width=2 if n > 3 else 1)
    for k in range(min(n, 4)):
        y, s = 33 - k * 3 - (n > 3), 1 + (n > 1) + (n > 3)
        d.polygon([(x, y), (x - 2 - s, y - 2), (x - 1 - s, y)], fill=lt if k % 2 else g)
        d.polygon([(x + 1, y - 1), (x + 3 + s, y - 3), (x + 2 + s, y - 1)], fill=g if k % 2 else lt)
    if n >= 4:
        r, c = 2 + (n > 4) * 2, (250, 200, 74)
        y = 34 - h
        d.ellipse((x - r, y - r, x + r + 1, y + r), fill=c)
        d.rectangle((x, y - 1, x + 1, y), fill=(146, 90, 48))


def hydrate(im, li, n, t, since):
    shadow(im, 55, 108)
    soil_bed(im, n)
    im.alpha_composite(lay(lambda d: [plant(d, x, max(0, min(5, n - (i == 1) + (n in (0, 5) and i == 1)))) for i, x in enumerate((65, 80, 95))]))
    raining = since is not None and since < 1.3
    b = round(math.sin(t * 2.2))
    c = (128, 156, 204) if raining else (226, 236, 248)
    s = 0.56 + 0.05 * n

    def cloud(d):
        for dx, dy, r in ((-15, 1, 6), (-6, -2, 8), (5, -1, 8), (15, 1, 6)):
            d.ellipse((81 + dx * s - r * s, 13 + b + (dy - r) * s, 81 + dx * s + r * s, 13 + b + (dy + r * .8) * s), fill=c)
        d.line((81 - 16 * s, 13 + b + 5 * s, 81 + 16 * s, 13 + b + 5 * s), fill=shade(c, 0.82), width=2)
        for dx in (-7, 4):
            d.line((81 + dx * s - 3, 13 + b - 7 * s, 81 + dx * s + 2, 13 + b - 7 * s), fill=shade(c, 1.15))
    im.alpha_composite(lay(cloud))
    if raining:
        d = ImageDraw.Draw(li)
        for i in range(22):
            x = 66 + i * 11 % 31
            y = 18 + (random.Random(i).random() * 18 + t * 45) % 18
            d.line((x, y, x - 1, y + 2), fill=(122, 200, 255))
        for i in range(5):
            p = (t * 3 + i / 5) % 1
            d.point((62 + i * 9 + p * 3, 35 - 4 * math.sin(p * math.pi)), fill=(214, 242, 255))


def kindle(im, li, n, t, since):
    shadow(im, 55, 107)
    r = random.Random(1)

    def hearth(d):
        d.polygon([(58, 46), (58, 27), (104, 27), (104, 46)], fill=(120, 108, 122))
        for y in range(29, 46, 4):
            for x in range(58 + (y // 4 % 2) * 4, 103, 9):
                d.rectangle((x, y, min(103, x + 7), y + 2), fill=shade((142, 128, 142), r.uniform(.88, 1.1)))
        d.rectangle((55, 25, 107, 28), fill=(172, 158, 168))
        d.line((55, 25, 107, 25), fill=(212, 200, 206))
        d.pieslice((68, 30, 94, 58), 180, 360, fill=(44, 26, 32))
    im.alpha_composite(lay(hearth))
    fl = ImageDraw.Draw(li)
    heat = [(120, 44, 40), (206, 72, 40), (250, 112, 44), (255, 146, 56), (255, 180, 76), (255, 214, 120)][n]
    for k in range(9):  # the coals in the mouth
        x = 71 + k * 2.4
        fl.ellipse((x - 1, 42 - k % 2, x + 2, 45), fill=heat if (k + int(t * 5)) % 3 else shade(heat, 0.7))
    H = (0, 4, 8, 12, 15, 18)[n] + (4 if since is not None and since < 0.5 else 0)
    if n:  # the fire over it, violet at heart
        for w, hh, c in ((17, 1.0, (232, 86, 42)), (12, 0.78, (255, 158, 54)), (7, 0.56, (255, 226, 128)), (3, 0.36, (206, 170, 255))):
            for x in range(-w, w + 1):
                h = H * hh * (1 - (abs(x) / (w + 1)) ** 1.6) * (0.78 + 0.22 * math.sin(x * 1.3 + t * 11 + w))
                if h >= 1:
                    fl.line((81 + x, 24, 81 + x, 24 - h), fill=c)
        for i in range(n * 2):
            p = (t * 0.9 + i * 0.29) % 1
            fl.point((70 + i * 13 % 24 + 2 * math.sin(p * 6 + i), 22 - p * 20), fill=(255, 204, 100))
    else:
        for i in range(3):
            p = (t * 0.5 + i / 3) % 1
            fl.ellipse((79 + p * 4, 20 - p * 14, 82 + p * 4, 23 - p * 14), fill=(150, 144, 156, int(170 * (1 - p))))
    im.alpha_composite(lay(lambda d: [d.line((x, 21, x - s, 25), fill=(92, 88, 102), width=2) for x, s in ((63, -2), (99, 2))] + [d.rectangle((62, 22, 100, 24), fill=(84, 80, 94))]))


def roots(im, li, n, t, since):
    shadow(im, 54, 108)

    def mound(d):
        d.polygon([(54, 46), (57, 39), (66, 35), (81, 33), (96, 35), (105, 39), (108, 46)], fill=(112, 78, 58))
        for x in range(56, 107):
            y = 33 + ((x - 81) / 26) ** 2 * 7
            d.line((x, y, x, y + 1 + x % 3), fill=(112, 168, 78))
        for x, y in ((61, 43), (72, 42), (90, 44), (101, 43), (84, 39)):
            d.rectangle((x, y, x + 2, y + 1), fill=(142, 106, 80))
    im.alpha_composite(lay(mound))
    d = ImageDraw.Draw(li)  # the roots, alight, further with each cast
    reach = 0.15 + 0.17 * n
    for i, (ex, ey) in enumerate(((58, 45), (67, 46), (77, 46), (86, 46), (96, 46), (104, 45))):
        for q in range(24):
            u = q / 23
            if u > reach:
                break
            x, y = lerp(81, ex, u) + 1.5 * math.sin(u * 9 + i), lerp(36, ey, u ** 0.7)
            on = (u * 2 - t * 1.4 + i * .2) % 1 < 0.35
            d.rectangle((x, y, x + (u < .5), y), fill=(226, 255, 196) if on else (112, 214, 118))
    bark = (140, 98, 68)

    def tree(d):
        h = (4, 7, 11, 14, 16, 17)[n]
        w = (1, 1, 2, 3, 4, 5)[n]
        d.line((81, 34, 81, 34 - h), fill=bark if n > 1 else (110, 160, 80), width=w)
        if n > 2:
            d.polygon([(81 - w, 35), (81 - w // 2, 30), (81 + w // 2, 30), (81 + w, 35)], fill=bark)
            d.line((81, 34 - h * .5, 74, 34 - h * .8), fill=bark, width=2)
            d.line((81, 34 - h * .45, 89, 34 - h * .75), fill=bark, width=2)
        top = 34 - h
        if n < 2:
            d.polygon([(81, top + 1), (76 - n, top - 2), (79, top + 2)], fill=(132, 200, 92))
            d.polygon([(82, top + 1), (87 + n, top - 3), (84, top + 2)], fill=(100, 172, 78))
            return
        R = (0, 0, 5, 8, 10, 12)[n]
        for dx, dy, k, c in ((-.8, .3, .7, (70, 134, 66)), (.8, .3, .7, (70, 134, 66)), (0, 0, .85, (92, 160, 72)), (-.35, -.25, .45, (134, 200, 90))):
            x, y = 81 + dx * R, top + 2 + dy * R
            d.ellipse((x - k * R, y - k * R * .8, x + k * R, y + k * R * .8), fill=c)
        if n >= 4:
            for i, (dx, dy) in enumerate(((-11, 4), (-4, 6), (4, 2), (11, 5), (0, -3), (-8, -1), (8, -2))):
                if n == 5 or i % 2:
                    d.rectangle((81 + dx, top + 2 + dy, 82 + dx, top + 3 + dy), fill=(246, 96, 84) if n == 5 else (255, 214, 226))
    im.alpha_composite(lay(tree))


def winds(im, li, n, t, since):
    shadow(im, 56, 108)
    gust = since is not None and since < 0.9
    b = round(math.sin(t * 3)) if n > 3 else 0
    im.alpha_composite(lay(lambda d: ([d.polygon([(x, 46), (x + 3, 38), (x + 6, 46)], fill=(120, 82, 56)) for x in (64, 91)], d.line((60, 45, 103, 45), fill=WOODC, width=2))))

    def boat(d):
        d.line((78, 34 + b, 78, 8 + b), fill=(126, 86, 58), width=2)
        d.polygon([(56, 31 + b), (108, 29 + b), (101, 40 + b), (65, 40 + b)], fill=(188, 78, 58))
        d.polygon([(58, 34 + b), (106, 33 + b), (105, 35 + b), (60, 36 + b)], fill=(244, 226, 190))
        d.line((56, 31 + b, 108, 29 + b), fill=(232, 178, 96))
        d.line((65, 40 + b, 101, 40 + b), fill=(134, 50, 44))
    im.alpha_composite(lay(boat))
    # the sail: rolled on its yard, then higher and fuller with each cast
    top, belly = (27, 23, 18, 14, 12, 11)[n] + b, (0, 5, 10, 15, 19, 23)[n] + (3 if gust else round(math.sin(t * 4)) if n else 0)
    cream, blue = (250, 240, 216), (92, 170, 220)

    def sail(d):
        if not n:
            d.rectangle((80, 24, 100, 28), fill=cream)
            for x in (84, 90, 96):
                d.line((x, 24, x, 28), fill=WOODC)
            return
        for y in range(top, 28 + b):
            u = (y - top) / max(1, 27 + b - top)
            w = 3 + 5 * u + belly * math.sin(math.pi * (0.12 + 0.8 * u)) ** 0.8
            d.line((80, y, 80 + w, y), fill=blue if 0.34 < u < 0.62 else cream)
            d.line((80 + w - 2 - w * 0.12, y, 80 + w, y), fill=shade(blue if 0.34 < u < 0.62 else cream, 0.82))
    im.alpha_composite(lay(sail))
    L = 5 + n
    im.alpha_composite(lay(lambda d: [d.line((79 + k, 7 + b + round(math.sin(k * .8 - t * 9) * min(1, n) + (0 if n else k * .7)), 79 + k, 9 + b + round(math.sin(k * .8 - t * 9) * min(1, n) + (0 if n else k * .7))), fill=(238, 84, 70)) for k in range(L)]))
    if gust:
        d = ImageDraw.Draw(li)
        for i in range(6):
            p = since / 0.9
            x, y = 48 + p * 46 - i * 5 % 12, 11 + i * 4
            d.line((x, y, x + 11, y), fill=(240, 252, 255))
            d.line([(x + 11, y), (x + 13, y - 1), (x + 12, y - 3)], fill=(240, 252, 255))


# the chart the fog clears from, 29x29: land by height
@functools.lru_cache(None)
def orb_map():
    out = {}
    for y in range(-14, 15):
        for x in range(-14, 15):
            if x * x + y * y <= 14.4 ** 2:
                v = math.sin(x * .42 + 1) + math.cos(y * .5 - .6) + .6 * math.sin((x + y) * .55) + .3 * math.sin(x * 1.7 + y)
                out[x, y] = (238, 214, 150) if .55 < v < .85 else (112, 186, 92) if .85 <= v < 1.7 else (74, 138, 78) if v >= 1.7 else (70, 154, 206) if v > -.4 else (46, 112, 176)
    return out


def scry(im, li, n, t, since):
    shadow(im, 58, 104)

    def base(d):
        d.polygon([(63, 46), (67, 40), (95, 40), (99, 46)], fill=(196, 146, 72))
        d.rectangle((66, 39, 96, 41), fill=(246, 206, 118))
        d.rectangle((72, 34, 90, 39), fill=(164, 114, 58))
        for s in (-1, 1):
            d.line([(81 + s * 8, 38), (81 + s * 16, 33), (81 + s * 17, 27), (81 + s * 14, 24)], fill=GOLD, width=2)
    im.alpha_composite(lay(base))

    def orb(d):
        fog = [(196, 202, 226), (168, 176, 210), (216, 220, 238)]
        for (x, y), c in orb_map().items():
            a = (math.atan2(y, x) / TAU + 0.25) % 1  # it clears like a clock's hand sweeps
            if a * 5 >= n:
                c = fog[int(math.sin(x * .35 + t * 1.6 + math.sin(y * .4 + t)) * 1.4 + 1.5) % 3]
            r = math.hypot(x, y)
            if r > 12.5:
                c = shade(c, 0.72)
            d.point((81 + x, 21 + y), fill=c)
        d.line((73, 13, 76, 10), fill=(255, 255, 255), width=2)
        d.point((71, 16), fill=(255, 255, 255))
    im.alpha_composite(lay(orb))
    d = ImageDraw.Draw(li)
    for i in range(3):  # stars round it
        a = t * 0.9 + i * TAU / 3
        if math.sin(a) > -.2:
            star(d, round(81 + 20 * math.cos(a)), round(22 + 5 * math.sin(a)), 1, (196, 232, 255))
    if n == 5:  # found: the place is marked
        k = int(t * 5) % 2
        d.line((78, 19, 84, 25), fill=(232, 56, 52), width=2)
        d.line((84, 19, 78, 25), fill=(232, 56, 52), width=2)
        d.arc((73 - k, 14 - k, 89 + k, 30 + k), 0, 360, fill=(255, 236, 160))


# ---------------------------------------------------------------- alchemy: what goes in circles over the plinth, the light takes it, and what comes out drops in the crate

@functools.lru_cache(None)
def small(item, px):
    """An item's own sprite, cut to what's drawn and shrunk to px."""
    from artgen import STYLES, SUBJECTS, render
    im = render(SUBJECTS[item][1], STYLES["pixel"])
    im = im.crop(im.getbbox())
    k = px / max(im.size)
    im = im.resize((max(1, int(im.width * k + 0.5)), max(1, int(im.height * k + 0.5))), Image.BOX)
    a = np.asarray(im).copy()
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    a[a[..., 3] == 0] = 0
    out = Image.new("RGBA", (im.width + 2, im.height + 2))
    out.paste(Image.fromarray(a, "RGBA"), (1, 1))
    return outline(out)


def put(im, s, x, y):
    x, y = round(x - s.width / 2), round(y - s.height / 2)
    if x > -s.width and y > -s.height:
        im.alpha_composite(s.crop((max(0, -x), max(0, -y), s.width, s.height)), (max(0, x), max(0, y)))


CRATE = [(94, 34), (103, 34), (98, 28), (107, 29), (102, 24)]


def crate(d):
    d.rectangle((90, 34, 111, 46), fill=(168, 116, 72))
    for y in (34, 38, 42):
        d.line((90, y, 111, y), fill=(210, 154, 100) if y == 34 else (122, 80, 52))
    for x in (90, 109):
        d.rectangle((x, 34, x + 2, 46), fill=(196, 146, 76))


def plinth(d):
    d.rectangle((58, 40, 82, 46), fill=(116, 100, 140))
    d.ellipse((53, 34, 87, 43), fill=(148, 130, 176))
    d.ellipse((53, 33, 87, 41), fill=(186, 170, 214))
    d.ellipse((56, 34, 84, 40), fill=(72, 54, 100))


def alchemy(im, li, n, t, since, u, node, col):
    before, after = ALCHEMY[node]
    shadow(im, 53, 112)
    flying = since is not None and since < 0.7
    for i in range(n - (1 if flying else 0)):
        put(im, small(after, 10), *CRATE[i])

    im.alpha_composite(lay(crate))
    im.alpha_composite(lay(plinth))
    d = ImageDraw.Draw(li)
    d.ellipse((57, 34, 83, 40), outline=shade(col, 0.9))
    for k in range(6):  # runes turning
        a = k * TAU / 6 + t * 0.9
        d.rectangle((70 + 10 * math.cos(a), 37 + 2 * math.sin(a), 71 + 10 * math.cos(a), 37 + 2 * math.sin(a)), fill=WHITE)
    count = COUNT[node]
    if since is None or since > 0.55:  # as many pieces as the recipe takes, drawn in and faster as the cast builds
        rad = 13 * (1 - u ** 3)
        ph = (since * 0.8 if since is not None else u * 4) + u * u * 5
        its = [(math.sin(ph + k * TAU / count), 70 + rad * math.cos(ph + k * TAU / count)) for k in range(count)]
        rise = min(1, ((since if since is not None else 9) - 0.55) * 3)
        if u > 0.5:
            k = (u - 0.5) * 14
            for q, c in ((1, col), (.6, WHITE)):
                d.ellipse((70 - k * q, 19 - k * q, 70 + k * q, 19 + k * q), fill=c + (int(150 * u),))
        for s, x in sorted(its):
            put(im, small(before, 11 if s > -.2 else 9), x, 34 - rise * 15 + 3.5 * s)
    if flying:
        pillar(d, since, col)
        p = max(0, (since - 0.15) / 0.55)
        ex, ey = CRATE[(n - 1) % 5]
        put(li, small(after, 15 - int(4 * p + 0.5)), lerp(70, ex, p), lerp(20, ey, p) - 5 * math.sin(math.pi * p))


def pillar(d, since, col):
    """The light the plinth goes up in."""
    for w, a in ((9, 90), (6, 140), (3, 220)):
        d.rectangle((70 - w * (1 - since), 0, 70 + w * (1 - since), 37), fill=(col if w > 3 else WHITE) + (int(a * (1 - since / 0.7)),))


def distil(node, im, li, n, t, since):
    """A philter: a potion glows over the plinth, its glyphs circling closer until the light makes them one; the crate fills."""
    potion, glyph, count = RECIPES[node]
    made, col = ALCHEMY[node][1], SPELLS[node][1]
    u = 0 if since is not None else (t % 7) / .2 / IMPACT
    shadow(im, 53, 112)
    flying = since is not None and since < .7
    for i in range(n - flying):
        put(im, small(made, 12), *CRATE[i])
    im.alpha_composite(lay(crate))
    im.alpha_composite(lay(plinth))
    d = ImageDraw.Draw(li)
    d.ellipse((57, 34, 83, 40), outline=col)
    if flying:
        pillar(d, since, col)
        put(li, small(made, 17), 70, 21)
        return
    ph, rad = u * 4 + u * u * 5, 14 * (1 - u ** 3)
    around = sorted((math.sin(ph + k * TAU / count), 70 + rad * math.cos(ph + k * TAU / count)) for k in range(count))

    def glyphs(front):
        for s, x in around:
            if (s > 0) == front:
                put(im, small("glyph_" + glyph, 8), x, 26 + 4 * s)
    glyphs(False)
    for r, a in ((11, 60), (8, 90)):
        halo, h = canvas()
        h.ellipse((70 - r, 18 - r, 70 + r, 18 + r), fill=col + (int(a * (.5 + u)),))
        im.alpha_composite(halo)
    put(im, small(potion, 16), 70, 18)
    glyphs(True)


TARGET = dict(cast_hydrate_plots=hydrate, cast_kindle_forge=kindle, cast_quicken_roots=roots, cast_fair_winds=winds, cast_scrying=scry,
              **{node: functools.partial(distil, node) for node in RECIPES})

# ---------------------------------------------------------------- the caster

#       wand hand  other hand  sink  the wand's tip from the hand
CAST = [(0, 31, 32, 4, 32, 0, 7, -4), (6, 31, 29, 4, 31, 0, 7, -5), (14, 32, 24, 4, 29, 0, 5, -8), (20, 30, 18, 4, 28, -1, 1, -9), (23, 28, 17, 4, 28, -1, -2, -9),
        (24, 36, 25, 6, 31, 1, 9, -1), (25, 35, 28, 5, 32, 1, 8, -3)]


def worker(f, body, skin, metal, bob=0, idle=False):
    """One 48 px frame. body(dy): draws the worker without arms, dy px lower."""
    wx, wy, ox, oy, dy, tx, ty = keys(0 if idle else f, CAST)
    im, _ = canvas()

    def hand(x, y, spread=False):
        px = arms.hand_pixels(x + PX, y + bob, skin, way=(x - 17, y - 29), spread=spread)  # floating hands, the crew's as yours
        im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
    hand(ox, oy, True)
    im.alpha_composite(body(dy + bob), (PX, 0))
    x, y = wx + PX, wy + bob
    im.alpha_composite(lay(lambda d: d.line((x - tx * .35, y - ty * .35, x + tx, y + ty), fill=(142, 94, 60), width=2),
                           lambda d: d.line((x + tx * .6, y + ty * .6, x + tx, y + ty), fill=metal, width=2)))
    hand(wx, wy)
    return im.crop((PX, 0, PX + 48, 48))


# ---------------------------------------------------------------- the job

def frame(node, stage, k):
    """Frame k (0-39) of the job's stage."""
    glyph, col, aim = SPELLS[node]
    aim = aim or (70, 22)
    if k < IMPACT:
        n, since, u, f, t = stage, None, k / IMPACT, k, stage * 7 + k * 0.2
    else:
        n, since = stage + 1, 0.05 if k == IMPACT else 0.16 if k == RECOVER else 0.22 + (k - HANDS) / 12
        u, f, t = 0.0, k if k < HANDS else 0, stage * 7 + 5 + since
    im, _ = canvas()
    li, d = canvas()  # light, over the rest
    if node in TARGET:
        TARGET[node](im, li, n, t, since)
    else:
        alchemy(im, li, n, t, since, u, node, col)
    wx, wy, ox, oy, _, tx, ty = keys(f, CAST)
    tip = (wx + tx + PX, wy + ty)
    if k < IMPACT or k >= HANDS + 3:  # the next glyph over the hand behind; it crumbles from the top
        gone = max(0, (u - .45) / .5)
        gx, gy = PX, oy - 12 + round(math.sin(t * 3))
        im.alpha_composite(lay(lambda q: [q.point((gx + x, gy + y), fill=(134, 128, 148) if y else (178, 172, 190)) for y in range(7) for x in range(6)
                                          if y >= gone * 8 and not (y in (0, 6) and x in (0, 5))]))
        for x, y in RUNES[glyph]:
            if y >= gone * 8:
                d.point((gx + x, gy + y), fill=col)
        for i in range(12):
            p = (t * 1.1 + i / 12) % 1
            if gone > 0 and i / 12 < gone * 1.6:
                d.point((int(lerp(gx + 3, tip[0], p) + 3 * math.sin(p * 6 + i)), int(lerp(gy + gone * 6, tip[1], p) - 9 * math.sin(p * math.pi))), fill=col if i % 2 else WHITE)
        if u > .3:
            star(d, tip[0], tip[1], 1 + int(u * 2.4) + k % 2, col)
    if since is not None and since < .3:  # the spell flies
        p = min(1, since / .2)
        for i in range(12):
            q = p * i / 11
            x, y = int(lerp(tip[0], aim[0], q)), int(lerp(tip[1], aim[1], q) - 5 * math.sin(q * math.pi))
            d.rectangle((x, y, x + 1 + (i > 8), y + 1 + (i > 8)), fill=col if i % 3 else WHITE)
        star(d, tip[0], tip[1], 3, WHITE)
    if since is not None and .12 <= since < .75:
        burst(d, aim[0] + 4, aim[1], (since - .12) / .63, col)
    im.alpha_composite(li)
    return im.crop((PX + AT, 0, PX + AT + WIDE, 48))


def job(node):
    """The whole job as one sheet, COLS to a row."""
    n = STAGES * FRAMES
    im = Image.new("RGBA", (COLS * WIDE, n // COLS * 48))
    for i in range(n):
        im.paste(frame(node, i // FRAMES, i % FRAMES), (i % COLS * WIDE, i // COLS * 48))
    return im


def burst_clip(node, at):
    """A click's puff, in the 48 px frame that starts `at` px into the caster's."""
    _, col, aim = SPELLS[node]
    x, y = aim or (70, 22)
    out = []
    for k in range(BURST):
        im = Image.new("RGBA", (48, 48))
        bits(im, [col, WHITE], x + 4 - PX - at, y + 4, k + 1, 9, 4)
        out.append(im)
    return out
