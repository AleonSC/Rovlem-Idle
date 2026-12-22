"""Arcana in strip mode (WorkScene.cs; mockups/arcana-strip): the six places its spells are cast at, "farmstrip_<spell>_living_<look>"
on the farm strips' 960x72 (art/farm_strip.py): one per well, and a laboratory the alchemy recipes share. At 3x the top 17 rows
are cut off (close-scene), and the middle 416 or so show on a PC, 125 on a phone. What the spells work on is art/arcana_poses.py.
Each place paints a base, lit for the time of day, and a glow layer (magic, fire, lit glass) that shines the same at every hour."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import farm_strip as fs
from . import pen_strip as ps
from .arcana import ALCHEMY
from .farm_chores import _boxes

W, H, CX, TAU = fs.W, fs.H, fs.W // 2, math.tau
L0, R0 = CX - 230, CX + 230  # all a wide bar shows, and a little more
shade = ps.shade
G = 51  # where the floor starts


def new():
    im = Image.new("RGBA", (W, H))
    return im, ImageDraw.Draw(im)


def ridge(d, y0, amp, seed, c, step=1, bottom=G):
    r = random.Random(seed)
    a, b, e = r.uniform(0, 6), r.uniform(0, 6), r.uniform(0, 6)
    for x in range(0, W, step):
        y = y0 - amp * (0.6 * math.sin(x / 41 + a) + 0.3 * math.sin(x / 17 + b) + 0.2 * math.sin(x / 7 + e))
        d.line((x, y, x, bottom), fill=c)
        d.point((x, y), fill=shade(c, 1.16))


def stones(d, x0, y0, x1, y1, c, r, bw=8, bh=4):
    d.rectangle((x0, y0, x1, y1), fill=shade(c, 0.8))
    for j, y in enumerate(range(y0, y1 + 1, bh)):
        for x in range(x0 - (j % 2) * bw // 2, x1 + 1, bw):
            a, b = max(x0, x), min(x1, x + bw - 2)
            if a <= b:
                k = shade(c, r.uniform(0.92, 1.1))
                d.rectangle((a, y, b, min(y1, y + bh - 2)), fill=k)
                d.line((a, y, b, y), fill=shade(k, 1.12))


def flags(d, a, b, r):
    """A paved floor, wider towards the front."""
    d.rectangle((0, G, W, H), fill=shade(a, 0.72))
    for i, (y, h, w) in enumerate(((G, 3, 14), (G + 4, 4, 19), (G + 9, 5, 25), (G + 15, 6, 31))):
        for x in range(-(i % 2) * w // 2, W, w):
            c = shade(a if r.random() < 0.6 else b, r.uniform(0.94, 1.06))
            d.rectangle((x, y, x + w - 2, y + h - 1), fill=c)
            d.line((x, y, x + w - 2, y), fill=shade(c, 1.12))


# ---------------------------------------------------------------- Hydrate Plots: the water gardens

@functools.lru_cache(None)
def _gardens():
    im = fs.land(12, 420, 5000).copy()
    d = ImageDraw.Draw(im)
    r = random.Random(3)
    c = (222, 210, 188)
    for x in range(16, W, 46):  # an aqueduct on arches
        stones(d, x, 27, x + 9, G, c, r, 5, 4)
        d.line((x + 9, 27, x + 9, G), fill=shade(c, 0.72))
        d.rectangle((x - 1, 45, x + 10, 47), fill=shade(c, 1.06))
    stones(d, 0, 21, W, 28, c, r, 9, 4)
    for x in range(16, W, 46):  # the arches' spandrels
        for k in range(8):
            d.line((x + 10 + k, 28, x + 10 + k, 36 - k * 0.8), fill=shade(c, 0.88))
            d.line((x + 45 - k, 28, x + 45 - k, 36 - k * 0.8), fill=shade(c, 0.94))
    d.rectangle((0, 19, W, 20), fill=shade(c, 1.1))
    d.line((0, 29, W, 29), fill=shade(c, 0.6))
    for x in range(8, W, 23):  # ivy over the lip
        for k in range(r.randint(2, 6)):
            y = 19 + r.randint(0, 8)
            d.rectangle((x + k * 2, 19, x + k * 2 + 1, y), fill=r.choice([(74, 128, 62), (96, 154, 72)]))
    for i, x in enumerate(range(26, W, 46)):  # beds under the arches
        d.rectangle((x, 47, x + 35, G), fill=(122, 84, 56))
        d.line((x, 47, x + 35, 47), fill=(160, 114, 76))
        col = [(238, 100, 96), (250, 206, 90), (168, 112, 216), (240, 240, 236)][i % 4]
        for k in range(1, 35, 3):
            h = (3, 5, 4, 6, 3, 4, 6, 5, 4, 6, 3, 5)[k // 3]
            d.line((x + k, 46, x + k, 46 - h), fill=(80, 140, 64))
            d.point((x + k + 1, 46 - h // 2), fill=(112, 176, 80))
            d.rectangle((x + k - 1, 44 - h, x + k + 1, 45 - h), fill=col)
    g = ps.ground((0.96, 1.06, 0.98))
    im.alpha_composite(g)
    return im


FALLS = (CX - 171, CX - 33, CX + 105)


def gardens(im, d, gl, g, t):
    im.alpha_composite(_gardens())
    for x in range(0, W, 9):  # water running along the top
        q = (x + int(t * 18)) % W
        d.line((q, 19, q + 4, 19), fill=(170, 224, 246))
    for fx in FALLS:  # a sheet of water down into a basin
        for k in range(14):
            for y in range(20, 48):
                v = (y * 3 - int(t * 24) * 3 + k * 5) % 12
                d.point((fx + k, y), fill=(214, 242, 252) if v < 3 else (132, 200, 236) if v < 8 else (98, 172, 220))
        d.ellipse((fx - 12, 44, fx + 26, 53), fill=(178, 166, 148))
        d.ellipse((fx - 10, 45, fx + 24, 51), fill=(96, 170, 216))
        for k in range(9):
            p = (t * 2 + k / 9) % 1
            x = fx + 7 + (k - 4) * (1.2 + p * 1.6)
            d.point((x, 46 - 5 * math.sin(p * math.pi)), fill=(240, 252, 255))
        d.arc((fx - 8 + int(t * 4) % 4, 46, fx + 20 - int(t * 4) % 4, 50), 0, 360, fill=(170, 220, 244))
    for wx in (CX - 102, CX + 174):  # water wheels
        cy = 34
        d.ellipse((wx - 15, cy - 15, wx + 15, cy + 15), outline=(104, 70, 46), width=2)
        d.ellipse((wx - 11, cy - 11, wx + 11, cy + 11), outline=(146, 102, 66))
        for k in range(8):
            a = k * TAU / 8 + t * TAU / 8
            x, y = wx + 14 * math.cos(a), cy + 14 * math.sin(a)
            d.line((wx, cy, x, y), fill=(146, 102, 66))
            d.rectangle((x - 2, y - 1, x + 2, y + 1), fill=(178, 128, 82))
        d.rectangle((wx - 2, cy - 2, wx + 2, cy + 2), fill=(82, 60, 48))
    for i in range(5):  # butterflies
        x = CX - 180 + i * 88 + 7 * math.sin(t * TAU + i)
        y = 38 + 3 * math.sin(t * TAU * 2 + i * 2)
        c = [(250, 214, 110), (240, 150, 190), (160, 210, 250)][i % 3]
        s = int(t * 16 + i) % 2
        d.rectangle((x - 1 - s, y - 1, x - 1, y), fill=c)
        d.rectangle((x + 1, y - 1, x + 1 + s, y), fill=c)


# ---------------------------------------------------------------- Kindle the Forge: the fire mountain

@functools.lru_cache(None)
def _forge():
    im, d = new()
    r = random.Random(8)
    ridge(d, 33, 7, 4, (112, 92, 108))
    for vx, w, top in ((CX + 78, 74, 19), (CX - 176, 62, 24)):  # the mountains of fire
        for y in range(top, G):
            k = (y - top) / (G - top)
            h = 9 + w * k ** 1.3
            d.line((vx - h, y, vx + h, y), fill=(88, 66, 78))
            d.line((vx + h * 0.2 + (y * 5 % 7), y, vx + h, y), fill=(68, 50, 64))
            d.point((vx - h + 1, y), fill=(128, 98, 104))
    ridge(d, 44, 3, 9, (70, 54, 62))
    for x, h in ((CX - 128, 25), (CX - 92, 19), (CX + 8, 22), (CX + 150, 25), (CX + 188, 20)):  # furnace towers
        y0 = G - h
        for y in range(y0, G):
            k = 7 + (y - y0) * 5 // h
            d.line((x - k, y, x + k, y), fill=(126, 88, 78))
            d.line((x + k - 3, y, x + k, y), fill=(94, 64, 62))
            if (y - y0) % 4 == 0:
                d.line((x - k, y, x + k, y), fill=(92, 62, 60))
            else:
                for q in range(-k + (y // 4 % 2) * 3, k, 6):
                    d.point((x + q, y), fill=(92, 62, 60))
        d.rectangle((x - 9, y0 - 3, x + 9, y0), fill=(156, 112, 92))
        d.line((x - 9, y0 - 3, x + 9, y0 - 3), fill=(196, 150, 120))
        d.rectangle((x - 13, G - 3, x + 13, G), fill=(104, 88, 92))
    for x in (CX - 60, CX + 110, CX - 210, CX + 218):  # racks of tools and blades
        d.rectangle((x, 33, x + 1, G), fill=(110, 74, 50))
        d.rectangle((x + 24, 33, x + 25, G), fill=(110, 74, 50))
        d.rectangle((x - 1, 35, x + 26, 36), fill=(146, 100, 66))
        for k in range(4):
            q = x + 4 + k * 6
            if k % 2:
                d.line((q, 37, q, 45), fill=(200, 206, 218))
                d.line((q + 1, 37, q + 1, 44), fill=(150, 156, 172))
                d.line((q - 1, 38, q + 2, 38), fill=(208, 164, 78))
            else:
                d.line((q, 37, q, 45), fill=(140, 96, 62))
                d.rectangle((q - 2, 43, q + 2, 46), fill=(130, 134, 148))
    flags(d, (112, 96, 100), (98, 84, 92), r)
    return im


def forge(im, d, gl, g, t):
    im.alpha_composite(_forge())
    for vx, w, top, s in ((CX + 78, 74, 19, 1), (CX - 176, 62, 24, 2)):  # lava in the crater and down the flanks
        g.rectangle((vx - 8, top - 1, vx + 8, top + 1), fill=(255, 170, 60))
        g.line((vx - 5, top - 1, vx + 5, top - 1), fill=(255, 236, 150))
        for arm in (-1, 0, 1):
            x = vx + arm * 5
            for y in range(top + 1, 43):
                x += arm * (0.7 + 0.2 * (y % 3)) + 0.7 * math.sin(y * 0.9 + s + arm)
                hot = (y - int(t * 16) + arm * 3) % 8 < 3
                g.line((x, y, x + (1 if y > 26 else 2), y), fill=(255, 226, 120) if hot else (244, 112, 44))
        for k in range(8):  # sparks thrown out
            p = (t + k / 8) % 1
            g.point((vx + (k - 3.5) * 5 * p, top - 2 - 16 * p + 22 * p * p), fill=(255, 206, 100))
        for k in range(7):  # and smoke
            p = (t + k / 7) % 1
            q = 2 + p * 5
            x, y = vx + p * 16 + 2 * math.sin(k * 2), top - 4 - p * 16
            d.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill=(116, 100, 114, int(200 * (1 - p))))
    for i, (x, h) in enumerate(((CX - 128, 25), (CX - 92, 19), (CX + 8, 22), (CX + 150, 25), (CX + 188, 20))):
        g.pieslice((x - 5, G - 14, x + 5, G + 4), 180, 360, fill=(120, 34, 26))
        g.rectangle((x - 5, G - 5, x + 5, G - 1), fill=(120, 34, 26))
        for k in range(-4, 5):
            q = 4 + 3 * math.sin(k * 1.9 + t * TAU * 2 + i) + (4 - abs(k)) * 0.8
            g.line((x + k, G - 1, x + k, G - 1 - q), fill=(250, 124, 44))
            g.line((x + k, G - 1, x + k, G - 1 - q * .5), fill=(255, 220, 110))
        fl = int(t * 8 + i) % 2
        g.polygon([(x - 6, G - h - 3), (x - 3, G - h - 8 - fl), (x, G - h - 6), (x + 3, G - h - 10 + fl), (x + 6, G - h - 3)], fill=(250, 130, 46))
        g.polygon([(x - 3, G - h - 3), (x - 1, G - h - 6), (x + 3, G - h - 7 + fl), (x + 4, G - h - 3)], fill=(255, 222, 116))


# ---------------------------------------------------------------- Quicken Roots: the elder grove

TREES = ((CX - 196, 15), (CX - 104, 19), (CX + 62, 21), (CX + 158, 16), (CX + 226, 14))


@functools.lru_cache(None)
def _grove():
    im, d = new()
    r = random.Random(6)
    ridge(d, 27, 4, 2, (104, 150, 142))
    for x in range(0, W, 7):  # the far wood
        h = r.randint(10, 19)
        c = r.choice([(74, 126, 106), (66, 114, 100), (84, 136, 104)])
        d.line((x, 50, x, 40 - h // 2), fill=(70, 84, 82), width=2)
        d.ellipse((x - 6, 38 - h, x + 6, 48 - h), fill=c)
        d.arc((x - 6, 38 - h, x + 6, 48 - h), 190, 290, fill=shade(c, 1.2))
    d.rectangle((0, 44, W, G), fill=(72, 112, 70))
    for x in range(0, W, 3):
        d.line((x, G, x + r.randint(-1, 1), 44 - r.randint(0, 5)), fill=r.choice([(82, 130, 72), (62, 102, 64), (100, 150, 80)]))
    bark, dk, lt = (118, 88, 70), (84, 60, 54), (156, 120, 92)
    for x, w in TREES:  # giants, their crowns out of sight
        for y in range(10, G + 1):
            k = max(0, (y - 32) / 19) ** 2
            a, b = x - w / 2 - k * 11, x + w / 2 + k * 11
            d.line((a, y, b, y), fill=bark)
            d.line((b - w * 0.3, y, b, y), fill=dk)
            d.line((a, y, a + 1, y), fill=lt)
        for q in range(-w // 2 + 2, w // 2, 3):
            d.line((x + q, 12 + q % 5, x + q + (q > 0) - (q < 0), 40), fill=dk if q % 2 else shade(bark, 1.12))
        for s in (-1, 1):  # roots arching over the ground
            d.arc((x + s * 22 - 15, 40, x + s * 22 + 15, 62), 180, 360, fill=dk, width=4)
            d.arc((x + s * 22 - 15, 40, x + s * 22 + 15, 62), 180, 360, fill=bark, width=3)
            d.arc((x + s * 22 - 15, 40, x + s * 22 + 15, 60), 200, 300, fill=(116, 160, 84))
    x = CX + 62  # a hollow in the greatest
    d.ellipse((x - 6, 27, x + 6, 42), fill=lt)
    d.ellipse((x - 5, 28, x + 5, 42), fill=(48, 34, 40))
    for x in range(-6, W, 11):  # the crowns' hem
        y = 17 + r.randint(0, 5)
        c = r.choice([(58, 112, 66), (76, 136, 72), (98, 156, 78)])
        d.ellipse((x - 10, y - 18, x + 10, y), fill=c)
        for _ in range(8):
            d.point((x + r.randint(-7, 7), y - r.randint(1, 8)), fill=shade(c, r.choice((1.25, 0.8))))
    im.alpha_composite(ps.ground((0.78, 0.98, 0.92)))
    return im


def grove(im, d, gl, g, t):
    im.alpha_composite(_grove())
    for i, (x, w) in enumerate(TREES):  # sap light climbing the bark from the roots
        for s in (-1, 0, 1):
            for y in range(20, G):
                k = max(0, (y - 32) / 19) ** 2
                p = (y / 32 + t + i * 0.3 + s * 0.2) % 1
                if p < 0.42 and not (x == CX + 62 and s == 0 and 26 < y < 43):
                    q = x + s * (w * 0.28 + k * 9) + 1.4 * math.sin(y * 0.5 + s)
                    g.point((q, y), fill=(214, 255, 190) if p > 0.34 else (122, 226, 134))
        for k in range(3):  # toadstools that shine
            mx = x - 32 + k * 31
            c = [(120, 230, 214), (196, 150, 250), (246, 206, 120)][(i + k) % 3]
            d.line((mx, 48, mx, 51), fill=(232, 224, 206))
            g.rectangle((mx - 2, 46, mx + 2, 47), fill=c)
            g.line((mx - 1, 45, mx + 1, 45), fill=shade(c, 1.25))
    g.ellipse((CX + 59, 31, CX + 65, 40), fill=(250, 214, 120))  # someone's home
    g.line((CX + 62, 31, CX + 62, 40), fill=(150, 90, 50))
    for i, x in enumerate(range(CX - 214, CX + 230, 37)):  # lanterns hung from the crowns
        sw = round(1.2 * math.sin(t * TAU + i))
        y = 24 + i * 5 % 7
        d.line((x, 10, x + sw, y), fill=(70, 60, 58))
        g.rectangle((x + sw - 1, y, x + sw + 1, y + 3), fill=(255, 220, 130))
        d.rectangle((x + sw - 2, y - 1, x + sw + 2, y - 1), fill=(90, 64, 48))
    for i in range(26):  # motes
        p = (t + i * 0.137) % 1
        x = L0 + i * 61 % 460 + 4 * math.sin(p * TAU + i)
        if math.sin(p * math.pi) > 0.3:
            g.point((x, 49 - p * 24), fill=(214, 255, 170))


# ---------------------------------------------------------------- Fair Winds: the windy cape

@functools.lru_cache(None)
def _cape():
    im, d = new()
    r = random.Random(5)
    d.rectangle((0, 34, W, G), fill=(74, 150, 184))
    d.line((0, 34, W, 34), fill=(160, 214, 226))
    ridge(d, 33, 3, 12, (122, 158, 170), bottom=34)
    for x0, x1, h in ((0, CX - 118, 14), (CX + 120, W, 16)):  # chalk headlands
        for x in range(x0, x1):
            e = min(x - x0 if x0 else 99, x1 - x if x1 < W else 99)
            y = G - h * min(1, e / 16) ** 0.5 + math.sin(x / 9)
            d.line((x, y, x, G), fill=(232, 226, 208) if (x // 3) % 4 else (206, 198, 184))
            d.line((x, y, x, y + 3 + x % 3), fill=(112, 172, 78))
            d.point((x, y), fill=(156, 206, 100))
    im.alpha_composite(ps.ground((1.04, 1.04, 0.86)))
    for k in range(0, W, 3):
        h = r.randint(2, 5)
        d.line((k, G + 1, k + 2, G + 1 - h), fill=r.choice([(124, 174, 76), (150, 192, 92), (96, 148, 64)]))
    return im


def ship(d, x, y, c, s, b):
    y += b
    d.polygon([(x - 13, y - 4), (x + 15, y - 5), (x + 10, y + 1), (x - 9, y + 1)], fill=(130, 84, 56))
    d.line((x - 13, y - 4, x + 15, y - 5), fill=(196, 146, 92))
    for m, h in ((-5, 16), (5, 19)):
        d.line((x + m, y - 5, x + m, y - h), fill=(92, 62, 46))
        for k in (0, 1):
            y0 = y - h + 1 + k * 7
            d.polygon([(x + m - 3, y0), (x + m + 3, y0), (x + m + 6 + s, y0 + 3), (x + m + 4, y0 + 6), (x + m - 3, y0 + 6)], fill=c)
            d.line((x + m - 3, y0 + 6, x + m + 4, y0 + 6), fill=shade(c, 0.78))
        d.line((x + m, y - h, x + m + 4 + s, y - h - 1 + s), fill=(222, 72, 60))


def cape(im, d, gl, g, t):
    base = _cape()
    im.alpha_composite(base)
    for i in range(70):  # the swell
        x = CX - 120 + i * 97 % 236 + round(3 * math.sin(t * TAU + i))
        y = 36 + i * 5 % 14
        d.line((x, y, x + 3 + i % 4, y), fill=(196, 232, 240) if i % 3 else (110, 184, 208))
    for i, (x, c) in enumerate(((CX - 92, (246, 238, 220)), (CX - 46, (240, 122, 92)), (CX + 86, (246, 224, 160)))):
        ship(d, x, 43 + i % 2 * 3, c, int(math.sin(t * TAU + i) > 0), round(math.sin(t * TAU + i * 2)))
    for i, (x, y) in enumerate(((CX - 188, 37), (CX - 142, 40), (CX + 152, 38), (CX + 200, 35))):  # windmills
        d.polygon([(x - 5, y - 15), (x + 5, y - 15), (x + 8, y + 3), (x - 8, y + 3)], fill=(246, 238, 222))
        d.polygon([(x + 1, y - 15), (x + 5, y - 15), (x + 8, y + 3), (x + 3, y + 3)], fill=(210, 200, 188))
        d.pieslice((x - 7, y - 22, x + 7, y - 9), 180, 360, fill=[(196, 82, 62), (72, 118, 160)][i % 2])
        d.rectangle((x - 2, y - 3, x + 1, y + 3), fill=(110, 72, 52))
        d.rectangle((x - 1, y - 9, x + 1, y - 7), fill=(82, 88, 104))
        for k in range(4):
            a = k * TAU / 4 + t * TAU / 2 + i
            ux, uy = math.cos(a), math.sin(a)
            hx, hy = x, y - 14
            d.polygon([(hx + ux * 4, hy + uy * 4), (hx + ux * 15, hy + uy * 15), (hx + ux * 15 - uy * 4, hy + uy * 15 + ux * 4), (hx + ux * 4 - uy * 4, hy + uy * 4 + ux * 4)], fill=(252, 246, 230))
            d.line((hx, hy, hx + ux * 15, hy + uy * 15), fill=(122, 84, 58))
        d.point((x, y - 14), fill=(60, 44, 40))
    for i, (x, c) in enumerate(((CX - 40, (240, 92, 84)), (CX + 44, (250, 200, 84)), (CX - 104, (120, 190, 240)))):  # kites
        kx, ky = x + 5 * math.sin(t * TAU + i), 24 + 2.5 * math.sin(t * TAU * 2 + i)
        d.polygon([(kx, ky - 5), (kx + 4, ky), (kx, ky + 6), (kx - 4, ky)], fill=c)
        d.polygon([(kx, ky - 5), (kx + 4, ky), (kx, ky)], fill=shade(c, 1.25))
        for k in range(1, 6):
            d.point((kx - k * 1.6, ky + 6 + k + math.sin(t * TAU * 2 + k)), fill=c)
    for i in range(9):  # the wind itself
        p = (t + i * 0.31) % 1
        x, y = L0 - 20 + ((i * 57 + p * 130) % 480), 20 + i * 7 % 24
        a = int(170 * math.sin(p * math.pi))
        d.line((x, y, x + 13, y), fill=(255, 255, 255, a))
        d.line((x + 13, y, x + 16, y - 2), fill=(255, 255, 255, a))
        d.point((x + 15, y - 3), fill=(255, 255, 255, a))
    im.alpha_composite(base.crop((0, 48, W, H)), (0, 48))


# ---------------------------------------------------------------- Scrying: the observatory above the clouds

@functools.lru_cache(None)
def _observatory():
    im, d = new()
    r = random.Random(11)
    for x0, h, c in ((CX - 190, 27, (128, 132, 172)), (CX - 70, 22, (138, 142, 180)), (CX + 24, 29, (122, 126, 168)), (CX + 190, 25, (134, 138, 176))):
        for y in range(G - h, G):  # peaks through the clouds
            k = (y - G + h) * 1.7
            d.line((x0 - k, y, x0 + k, y), fill=c)
            d.line((x0 + k * 0.1 + y % 4, y, x0 + k, y), fill=shade(c, 0.82))
            if y < G - h + 8:
                d.line((x0 - k, y, x0 + k * .3 - y % 3, y), fill=(240, 244, 252))
    c = (196, 190, 204)
    for x, w in ((CX - 128, 30), (CX + 112, 34)):  # two domes
        stones(d, x - w, 40, x + w, G, c, r, 9, 4)
        d.rectangle((x - w - 2, 38, x + w + 2, 40), fill=(232, 226, 232))
        d.pieslice((x - w + 2, 38 - w * 0.55, x + w - 2, 38 + w * 0.55), 180, 360, fill=(62, 112, 132))
        for q in range(-w + 8, w - 4, 9):
            yy = 38 - 0.55 * math.sqrt(max(0, (w - 3) ** 2 - q * q))
            d.line((x + q, yy, x + q * 1.1, 37), fill=(46, 88, 112))
        d.arc((x - w + 2, 38 - w * 0.55, x + w - 2, 38 + w * 0.55), 190, 262, fill=(140, 196, 200))
        for q in (-20, 12):
            d.rectangle((x + q, 42, x + q + 7, 48), fill=(240, 234, 236))
        d.rectangle((x - 5, 41, x + 5, G), fill=(94, 70, 92))
        d.line((x, 41, x, G), fill=(66, 48, 72))
        d.polygon([(x - 3, 37), (x + 5, 37), (x + 11, 25), (x + 5, 23)], fill=(40, 40, 66))  # the slit
        for a, b in (((x - 1, 35), (x + 13, 19)), ((x, 35), (x + 14, 20)), ((x + 1, 36), (x + 15, 21))):  # brass telescope
            d.line(a + b, fill=(236, 186, 96) if a[0] <= x else (176, 126, 62))
        d.line((x + 11, 17, x + 17, 23), fill=(250, 216, 130), width=2)
    for x in (CX - 214, CX - 78, CX - 52, CX + 48, CX + 66, CX + 176, CX + 200):  # standing stones
        h = 15 + x * 7 % 8
        d.polygon([(x, G), (x + 1, G - h + 2), (x + 4, G - h), (x + 9, G - h + 3), (x + 10, G)], fill=(142, 138, 158))
        d.polygon([(x + 6, G), (x + 6, G - h + 2), (x + 9, G - h + 3), (x + 10, G)], fill=(108, 104, 130))
    flags(d, (170, 164, 184), (150, 146, 172), r)
    return im


def observatory(im, d, gl, g, t):
    base = _observatory()
    im.alpha_composite(base)
    for i in range(20):  # a sea of cloud drifting in front of the peaks
        x = L0 - 30 + (i * 53 + t * 53) % 530
        y = 47 + 1.6 * math.sin(x / 19)
        if not any(abs(x - q) < 48 for q in (CX - 128, CX + 112)):
            d.ellipse((x - 17, y - 4, x + 17, y + 6), fill=(236, 238, 250, 215))
            d.ellipse((x - 9, y - 7, x + 7, y + 3), fill=(250, 250, 255, 225))
    im.alpha_composite(base.crop((0, G, W, H)), (0, G))
    for i, x in enumerate((CX - 214, CX - 78, CX - 52, CX + 48, CX + 66, CX + 176, CX + 200)):  # their runes
        h = 15 + x * 7 % 8
        b = 0.75 + 0.25 * math.sin(t * TAU + i * 1.3)
        c = shade((130, 226, 255), b)
        d.rectangle((x + 1, G - h + 5, x + 9, G), fill=(142, 138, 158))
        d.rectangle((x + 7, G - h + 5, x + 9, G), fill=(108, 104, 130))
        for k in range(2):
            y = G - h + 6 + k * 6
            g.line((x + 4, y, x + 4, y + 4), fill=c)
            g.line((x + 3 if (i + k) % 2 else x + 4, y + (k + i) % 3, x + 5 if not (i + k) % 2 else x + 4, y + 1 + (k + i) % 3), fill=c)
    ox, oy = CX - 64, 29  # a great orrery in the sky
    for k, (rx, ry, tilt) in enumerate(((27, 6, 0.12), (19, 9, -0.35), (10, 9, 0.6))):
        for q in range(80):
            a = q * TAU / 80
            x, y = rx * math.cos(a), ry * math.sin(a)
            d.point((ox + x * math.cos(tilt) - y * math.sin(tilt), oy + x * math.sin(tilt) + y * math.cos(tilt)), fill=(232, 184, 92))
        a = t * TAU + k * 2.1
        x, y = rx * math.cos(a), ry * math.sin(a)
        px, py = ox + x * math.cos(tilt) - y * math.sin(tilt), oy + x * math.sin(tilt) + y * math.cos(tilt)
        c = [(120, 210, 250), (246, 140, 110), (180, 240, 170)][k]
        g.rectangle((px - 1, py - 2, px + 1, py + 2), fill=c)
        g.rectangle((px - 2, py - 1, px + 2, py + 1), fill=c)
    g.ellipse((ox - 4, oy - 4, ox + 4, oy + 4), fill=(255, 226, 130))
    g.ellipse((ox - 3, oy - 3, ox + 1, oy + 1), fill=(255, 250, 220))


# ---------------------------------------------------------------- Alchemy: the open laboratory

@functools.lru_cache(None)
def _lab():
    im = fs.land(41, 900, 5000).copy()
    d = ImageDraw.Draw(im)
    r = random.Random(2)
    c = (150, 126, 176)
    lo, hi = 0, W
    for x in range(lo, hi):  # arches: stone above the curve
        q = (x - CX + 22) % 88
        top = 17
        if q < 44:  # an open arch
            y = 34 - 15 * math.sqrt(max(0, 1 - ((q - 21.5) / 22) ** 2))
            d.line((x, 0, x, y), fill=c)
            d.line((x, y - 1, x, y), fill=(222, 206, 238))
        else:
            d.line((x, 0, x, G), fill=c)
    for j, y in enumerate(range(14, G, 5)):  # its courses
        for x in range(lo, hi):
            q = (x - CX + 22) % 88
            if q >= 46 and q < 86:
                if y % 5 == 4 or (x + j * 5) % 11 == 0:
                    d.point((x, y), fill=shade(c, 0.86))
    for k in range(-6, 7):
        for a in (22, 65):  # columns
            x = CX + k * 88 + a - 1
            d.rectangle((x - 1, 32, x + 4, G), fill=(206, 190, 224))
            d.line((x + 4, 32, x + 4, G), fill=(150, 130, 176))
            d.line((x + 1, 34, x + 1, G), fill=(232, 220, 244))
            d.rectangle((x - 3, 30, x + 6, 32), fill=(228, 186, 98))
            d.rectangle((x - 3, 49, x + 6, G), fill=(228, 186, 98))
    d.rectangle((lo, 47, hi, 48), fill=(222, 206, 238))  # a balustrade across the arches
    for x in range(lo, hi, 4):
        if (x - CX + 22) % 88 < 44:
            d.rectangle((x, 49, x + 1, G), fill=(190, 172, 212))
    for k in range(-6, 7):  # between them: shelves, or a book wall
        x = CX + k * 88 + 28
        d.rectangle((x, 19, x + 34, 46), fill=(98, 66, 60))
        d.rectangle((x + 1, 20, x + 33, 45), fill=(64, 42, 50))
        for sy in (28, 37, 46):
            d.line((x, sy, x + 34, sy), fill=(156, 106, 74))
            q = x + 2
            while q < x + 30:
                if (k + sy) % 2:
                    w, h = r.randint(2, 3), r.randint(5, 7)
                    b = r.choice([(172, 62, 62), (66, 104, 164), (92, 142, 84), (206, 160, 76), (138, 88, 176)])
                    d.rectangle((q, sy - h, q + w - 1, sy - 1), fill=b)
                    d.line((q, sy - h + 1, q + w - 1, sy - h + 1), fill=shade(b, 1.4))
                    q += w
                else:
                    b = r.choice([(110, 214, 200), (240, 132, 120), (246, 206, 98), (182, 134, 240), (140, 206, 110)])
                    d.rectangle((q + 1, sy - 6, q + 2, sy - 4), fill=(226, 236, 240))
                    d.rectangle((q, sy - 4, q + 3, sy - 1), fill=b)
                    d.point((q, sy - 3), fill=(255, 255, 255))
                    q += 6
    flags(d, (132, 112, 158), (112, 96, 146), r)
    return im


def lab(im, d, gl, g, t):
    tone = (182, 134, 240)
    im.alpha_composite(_lab())
    for k, x in enumerate((CX - 175, CX - 88, CX + 88, CX + 174)):  # stills, one in each open arch
        d.rectangle((x - 16, 45, x + 16, 47), fill=(156, 106, 74))
        d.line((x - 16, 45, x + 16, 45), fill=(206, 152, 104))
        for q in (-14, 12):
            d.rectangle((x + q, 47, x + q + 2, G + 1), fill=(112, 74, 58))
        cop = (214, 128, 82)
        d.ellipse((x - 14, 33, x - 2, 45), fill=cop)  # a copper still
        d.arc((x - 14, 33, x - 2, 45), 170, 270, fill=(252, 194, 140))
        d.rectangle((x - 10, 29, x - 6, 34), fill=shade(cop, 0.86))
        d.line([(x - 8, 29), (x - 6, 27), (x + 3, 30), (x + 6, 35)], fill=cop, width=2)
        c = [tone, (110, 220, 206), (246, 170, 92), tone][k]
        d.polygon([(x + 5, 34), (x + 8, 34), (x + 13, 44), (x + 1, 44)], fill=(214, 230, 238))
        g.polygon([(x + 4, 39), (x + 10, 39), (x + 12, 43), (x + 2, 43)], fill=c)
        for b in range(3):
            p = (t * 2 + b / 3 + k * .2) % 1
            g.point((x + 5 + b * 2, 43 - p * 5), fill=(255, 255, 255))
        p = (t * 2 + k * .3) % 1
        g.point((x + 7, 34 + p * 5), fill=c)
        fl = int(t * 16 + k) % 2
        g.polygon([(x - 11, 47), (x - 8, 43 - fl), (x - 5, 47)], fill=(120, 190, 255))
        for b in range(4):  # its vapour
            p = (t + b / 4 + k * .1) % 1
            q = 1 + p * 2
            vx, vy = x + 7 + 3 * math.sin(p * 5 + b), 32 - p * 13
            gl_c = c + (int(130 * (1 - p)),)
            g.ellipse((vx - q, vy - q, vx + q, vy + q), fill=gl_c)
    for i, x in enumerate(range(CX - 198, CX + 230, 44)):  # floating candles
        y = 23 + i * 5 % 8 + round(math.sin(t * TAU + i * 1.7))
        d.rectangle((x, y, x + 1, y + 4), fill=(244, 234, 214))
        g.rectangle((x, y - 2 - (int(t * 16) + i) % 2, x + 1, y - 1), fill=(255, 208, 96))


#   place, lights that follow dusk (x, y, reach, colour), lights always on
FIRE, WARM = (1.0, 0.5, 0.2), (1.0, 0.66, 0.3)
PLACES = {
    "gardens": (gardens, [(f + 7, 40, 34, (0.2, 0.55, 0.9)) for f in FALLS], 0),
    "forge": (forge, [(x, 44, 32, FIRE) for x in (CX - 128, CX - 92, CX + 8, CX + 150, CX + 188)] + [(CX + 78, 22, 46, FIRE), (CX - 176, 26, 40, FIRE)], 0.45),
    "grove": (grove, [(x, 42, 34, (0.3, 0.9, 0.4)) for x, _ in TREES] + [(CX + 62, 36, 24, WARM)], 0.3),
    "cape": (cape, [(x, y - 4, 24, WARM) for x, y in ((CX - 188, 37), (CX - 142, 40), (CX + 152, 38), (CX + 200, 35))], 0),
    "observatory": (observatory, [(CX - 64, 29, 46, (1.0, 0.8, 0.4)), (CX - 128, 42, 28, WARM), (CX + 112, 42, 28, WARM)] + [(x + 5, 42, 20, (0.2, 0.6, 0.9)) for x in (CX - 214, CX - 78, CX - 52, CX + 48, CX + 66, CX + 176, CX + 200)], 0.12),
    "lab": (lab, [(x, 40, 34, (0.7, 0.5, 1.0)) for x in (CX - 175, CX - 88, CX + 88, CX + 174)] + [(x, 26, 30, WARM) for x in range(CX - 198, CX + 230, 44)], 0.12),
}
WINDOWS = {"cape": [(x - 1, y - 9, x + 1, y - 7) for x, y in ((CX - 188, 37), (CX - 142, 40), (CX + 152, 38), (CX + 200, 35))],
           "observatory": [(x + q + 1, 43, x + q + 6, 47) for x in (CX - 128, CX + 112) for q in (-20, 12)]}


SPELLS = {"cast_hydrate_plots": "gardens", "cast_kindle_forge": "forge", "cast_quicken_roots": "grove", "cast_fair_winds": "cape",
          "cast_scrying": "observatory", **{recipe: "lab" for recipe in ALCHEMY}}


def frame(place, look, painted):
    """One painted (base, glow) lit for the look (RGBA, the sky see-through)."""
    im, gl = painted
    _, lamps, least = PLACES[place]
    _, amb, (sx, sc, strength), on = fs.LOOKS[look]
    px = np.asarray(im).astype(np.float64)
    light = np.array(amb) + np.array(sc) * strength * np.clip(1 - fs._dist(sx, 26, 1.6) / 420, 0, 1)[..., None]
    for lx, ly, reach, c in lamps:
        q = np.clip(1 - fs._dist(lx, ly) / reach, 0, 1)[..., None]
        light = light + np.array(c) * max(on, least) * 0.85 * q * q
    lit = px[..., :3] * light
    for x0, y0, x1, y1 in WINDOWS.get(place, ()):
        lit[y0:y1 + 1, x0:x1 + 1] = (255, 214, 120) if on > 0.3 else (96, 104, 130)
    out = Image.fromarray(np.dstack([fs._dither(lit), px[..., 3].astype(np.uint8)]), "RGBA")
    out.alpha_composite(gl)
    a = np.asarray(out).copy()
    a[a[..., 3] == 0] = 0
    return a


def fx(places):
    """Spec name -> its BackdropFx loops, as farm_strip.fx(), for these places (backdrops.py draws one per job)."""
    out = {}
    for place in places:
        painted = []
        for i in range(fs.N):
            (im, d), (gl, g) = new(), new()
            PLACES[place][0](im, d, gl, g, i / fs.N)
            painted.append((im, gl))
        for look in fs.LOOKS:
            name = "farmstrip_%s_%s" % (place, look)
            fr = np.stack([frame(place, look, p) for p in painted])
            still, loops = fr[0].copy(), []
            for i, (x0, y0, x1, y1) in enumerate(_boxes((fr != fr[0]).any(axis=(0, 3)))):
                loops.append(("%s_%d" % (name, i), x0, y0, fs.FPS, [Image.fromarray(f[y0:y1, x0:x1].copy(), "RGBA") for f in fr]))
                still[y0:y1, x0:x1] = 0  # only the loops draw where it moves
            loops.insert(0, (name, 0, 0, fs.FPS, [Image.fromarray(still, "RGBA")]))
            for spell, at in SPELLS.items():
                if at == place:
                    out["farmstrip_%s_living_%s" % (spell, look)] = {"scene_w": W, "scene_h": H, "loops": loops}
    return out
