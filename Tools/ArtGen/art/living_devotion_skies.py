"""Devotion's living temple (living_devotion.py): what each god's round window looks out on, n x n px at a time t in the loop. The statue's head stands in the middle of it, so
what matters keeps to the sides and the top."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from .living_crafting_kit import TAU, ramp, vn
from .living_devotion_kit import turn
from .living_questing_props import wave


def mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def grad(n, cols, top=0.0, bot=1.0):
    Y, X = np.mgrid[0:n, 0:n].astype(float)
    sky = ramp(cols)
    k = np.clip((Y / n - top) / (bot - top), 0, 1) * (len(sky) - 1)
    i = np.minimum(k.astype(int), len(sky) - 2)
    return X, Y, sky[i] + (sky[i + 1] - sky[i]) * (k - i)[..., None]


def glow(a, X, Y, x, y, r, col, k):
    q = np.clip(1 - np.sqrt((X - x) ** 2 + (Y - y) ** 2) / r, 0, 1) ** 2 * k
    return a + q[..., None] * (np.array(col, float) - a * .35)


def clouds(a, X, Y, n, t, lo, hi, col, seed=1, k=.7, dy=.16, dx=.07, fr=1.0):
    """Drift once round the loop: two copies of the noise cross-fade, so the end meets the start."""
    def at(q):
        return .62 * vn((X + q * n * .5) * dx, Y * dy, seed) + .38 * vn((X + q * n * .5) * dx * 2.4, Y * dy * 2.2, seed + 3)
    f = at(t) * (1 - t) + at(t - 1) * t
    m = np.clip((f - .50) * 5, 0, 1) * np.clip((Y / n - lo) * 9, 0, 1) * np.clip((hi - Y / n) * 5, 0, 1) * k * fr
    lit = np.clip((f - at_shift(X, Y, n, t, seed, dx, dy)) * 3 + .5, 0, 1)
    c0, c1 = np.array(col[0], float), np.array(col[1], float)
    return a + m[..., None] * (c1 + (c0 - c1) * lit[..., None] - a)


def at_shift(X, Y, n, t, seed, dx, dy):
    def at(q):
        return .62 * vn((X + q * n * .5) * dx, (Y - 2.5) * dy, seed) + .38 * vn((X + q * n * .5) * dx * 2.4, (Y - 2.5) * dy * 2.2, seed + 3)
    return at(t) * (1 - t) + at(t - 1) * t


def pic(a):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return im, ImageDraw.Draw(im)


def birds(d, n, t, col, m=3, y0=.24, sp=1):
    for j in range(m):
        x, y = (t * (n + 20) * sp + 11 * j + n * .3) % (n + 20) - 10, n * y0 + 4 * j * (1 if j % 2 else -.7) + math.sin(TAU * t * 2 + j)
        f = 1 if math.sin(TAU * (t * 8 + j * .3)) > 0 else 0
        d.point([(x - 2, y - f), (x - 1, y - f * .5), (x, y), (x + 1, y - f * .5), (x + 2, y - f)], fill=col)


def hill(d, n, y0, amp, f, ph, top, body, low):
    for x in range(n):
        y = y0 * n - amp * math.sin(x / n * f * TAU + ph) - amp * .4 * math.sin(x / n * f * TAU * 2.3 + ph * 2)
        for yy in range(int(y), n):
            q = min(1, (yy - y) / (n * .3))
            d.point((x, yy), fill=top if yy - y < 1 else mix(body, low, min(1, max(0, q + (float(vn(x * .4, yy * .8, 3)) - .5) * .5))))


def solenne(t, n):
    """Sunrise over the wheat."""
    X, Y, a = grad(n, "5068b0 8c7cb8 d8909c f8b07c ffd890 fff0b8", 0, .72)
    x, y = n * .5, n * .60
    ang = turn(X - x, Y - y)
    dd = np.sqrt((X - x) ** 2 + (Y - y) ** 2) / n
    ray = np.clip(wave(ang * 14 + t) * 1.4 - .2, 0, 1) * np.clip(1.15 - dd * 1.5, 0, 1)
    a = clouds(a, X, Y, n, t, .02, .48, ((255, 226, 180), (226, 132, 130)), 4, .8)
    a = a + (ray * .42)[..., None] * (np.array((255, 244, 190.)) - a * .2)
    a = glow(a, X, Y, x, y, n * .56, (255, 226, 140), .9)
    im, d = pic(a)
    hill(d, n, .66, n * .035, 1.1, .8, (220, 190, 120), (170, 140, 96), (150, 128, 84))
    hill(d, n, .74, n * .03, .8, 2.4, (255, 222, 120), (222, 160, 56), (168, 104, 36))
    r = random.Random(3)
    for _ in range(int(n * n * .10)):  # the ears, bowing in the wind
        px, py = r.uniform(0, n), r.uniform(.76, 1.0) * n
        q = math.sin(TAU * (t * 2 + px * .02))
        d.line((px + q * .8, py - 2, px, py), fill=mix((255, 232, 140), (196, 124, 40), r.random()))
    hx = int(n * .16)  # a farmhouse, a cypress
    for j in range(5):
        d.line((hx - j, n * .60 + j, hx + j, n * .60 + j), fill=(178, 74, 52))
    d.rectangle((hx - 3, n * .60 + 5, hx + 3, n * .60 + 9), fill=(246, 214, 170)); d.point((hx, n * .60 + 7), fill=(120, 70, 50))
    for q in (-6, 6, 9):
        d.line((hx + q, n * .56, hx + q, n * .70), fill=(74, 104, 62)); d.line((hx + q + 1, n * .60, hx + q + 1, n * .70), fill=(52, 78, 54))
    birds(d, n, t, (104, 74, 96), 3, .20)
    return np.asarray(im).astype(float)


def aurel(t, n):
    """The golden city at noon, its domes and its harbour."""
    X, Y, a = grad(n, "e09a30 f0b850 f8d078 fce6a4 fff4cc", 0, .7)
    x, y = n * .5, n * .40
    ray = np.clip(wave(turn(X - x, Y - y) * 16 - t) * 1.2 - .1, 0, 1) * np.clip(1.1 - np.sqrt((X - x) ** 2 + (Y - y) ** 2) / n * 1.4, 0, 1)
    a = clouds(a, X, Y, n, t, .02, .55, ((255, 250, 222), (236, 176, 92)), 9, .85)
    a = a + (ray * .34)[..., None] * (np.array((255, 252, 214.)) - a * .2)
    a = glow(a, X, Y, x, y, n * .5, (255, 250, 200), .8)
    im, d = pic(a)
    for far in (1, 0):
        r = random.Random(5 + far)
        px = -2
        while px < n:
            w = r.randint(4, 8)
            top = n * (.60 if far else .72) - r.uniform(0, n * .16) * (1.3 if abs(px - n / 2) > n * .28 else .5)
            c0, c1 = ((236, 196, 128), (206, 156, 92)) if far else ((255, 236, 190), (196, 138, 80))
            d.rectangle((px, top, px + w, n), fill=c0); d.line((px + w, top, px + w, n), fill=c1); d.line((px + w - 1, top, px + w - 1, n), fill=mix(c0, c1, .5))
            kind = r.random()
            if kind < .42:  # a dome
                rr = w / 2
                d.chord((px, top - rr * 1.5, px + w, top + rr * 1.5), 180, 360, fill=(226, 168, 50) if not far else (222, 172, 84)); d.line((px + 1, top - rr * .8, px + w * .4, top - rr * 1.3), fill=(255, 236, 150))
                d.line((px + rr, top - rr * 1.5 - 3, px + rr, top - rr * 1.5), fill=(255, 220, 110))
            elif kind < .7:
                for j in range(4):
                    d.line((px + w / 2 - j, top - 4 + j, px + w / 2 + j, top - 4 + j), fill=(190, 88, 56) if not far else (200, 126, 84))
            if not far:
                for yy in range(int(top) + 3, n, 4):
                    for xx in range(px + 1, px + w - 1, 2):
                        d.point((xx, yy), fill=(128, 82, 62))
            px += w + r.choice((0, 0, 1))
    birds(d, n, t, (150, 100, 54), 4, .18)
    return np.asarray(im).astype(float)


def meridane(t, n):
    """Moonlight over the sea she drowned the towers in; something goes by out there."""
    X, Y, a = grad(n, "0c1c40 12325c 1a4c78 2c7090 58a0aa", 0, .56)
    mx, my = n * .76, n * .24
    a = glow(a, X, Y, mx, my, n * .5, (130, 210, 224), .7)
    a = clouds(a, X, Y, n, t, .02, .5, ((150, 206, 216), (48, 96, 128)), 6, .6)
    im, d = pic(a)
    r = random.Random(8)
    for _ in range(16):
        px, py = r.uniform(0, n), r.uniform(0, n * .34)
        if math.sin(TAU * (t * 2 + r.random())) > -.3:
            d.point((px, py), fill=(206, 236, 240))
    d.ellipse((mx - 5.5, my - 5.5, mx + 5.5, my + 5.5), fill=(236, 252, 246)); d.ellipse((mx - 2, my - 3, mx, my - 1), fill=(200, 230, 228)); d.point([(mx + 2, my + 2), (mx + 3, my + 1)], fill=(200, 230, 228))
    hz = int(n * .56)
    for x0, h, w in ((.10, 17, 5), (.22, 10, 4), (.90, 12, 4)):  # drowned towers
        px = int(n * x0)
        d.rectangle((px - w // 2, hz - h, px + w // 2, hz), fill=(26, 62, 84)); d.line((px + w // 2, hz - h, px + w // 2, hz), fill=(70, 130, 146))
        for j in range(5):
            d.line((px - j * .6, hz - h - 5 + j, px + j * .6, hz - h - 5 + j), fill=(30, 74, 96))
        if math.sin(TAU * t + px) > -.6:
            d.point((px, hz - h + 4), fill=(160, 255, 236))
    for yy in range(hz, n):  # the sea
        q = (yy - hz) / (n - hz)
        for px in range(n):
            w = math.sin(TAU * (px / n * (5 - 2 * q) + t + yy * .23)) + .6 * math.sin(TAU * (px / n * 9 - 2 * t + yy * .41))
            col = mix((40, 118, 140), (12, 50, 78), q)
            if w > .9:
                col = mix(col, (110, 196, 204), .7)
            if abs(px - mx) < 2 + q * 7 and math.sin(TAU * (yy * .37 + t * 2) + px) > -.1:
                col = (206, 244, 240) if w > -.2 else (120, 200, 206)
            d.point((px, yy), fill=col)
    if .15 < t < .75:  # a whale's back and tail
        q = (t - .15) / .6
        px, h = n * (.10 + .26 * q), math.sin(math.pi * q) * 4.5
        yy = hz + n * .16
        d.chord((px - 7, yy - h, px + 7, yy + h), 180, 360, fill=(22, 52, 74)); d.arc((px - 7, yy - h, px + 7, yy + h), 200, 320, fill=(110, 180, 190))
        if q > .5:
            d.line((px - 9, yy, px - 11, yy - h - 1), fill=(22, 52, 74)); d.line((px - 13, yy - h - 2, px - 9, yy - h - 2), fill=(60, 112, 130))
    return np.asarray(im).astype(float)


def varkhul(t, n):
    """The mountain he works under, never quite asleep."""
    X, Y, a = grad(n, "1c0a10 40141a 7c2418 c84c1c f88830 ffc860", .05, .75)
    b = .5 + .5 * math.sin(TAU * t)
    x, y = n * .20, n * .26
    a = clouds(a, X, Y, n, t, 0, .62, ((226, 96, 44), (46, 22, 26)), 7, .95)
    a = glow(a, X, Y, x, y, n * .46, (255, 170, 70), .8 + .2 * b)
    im, d = pic(a)
    for px in range(n):  # two mountains
        ya = y + abs(px - x) * 1.02 + (float(vn(px * .5, 0, 3)) - .5) * 4 if abs(px - x) > 3 else y + 1
        yb = n * .50 + abs(px - n * .92) * .8 + (float(vn(px * .5, 4, 5)) - .5) * 4
        for yy in range(int(min(ya, yb)), n):
            v = float(vn(px * .3, yy * .3, 6))
            near = yy >= ya
            left = px < (x if near else n * .92)
            d.point((px, yy), fill=mix((74, 36, 34), (32, 16, 20), min(1, max(0, (.25 if not left else .65) + (v - .5) * .8 + (yy - n * .5) / n))) if yy - min(ya, yb) > 1 else (196, 84, 44))
    for ph, sl, w in ((0, .7, 1.6), (.4, -.55, 1.3), (.7, 1.15, 1)):  # lava down its sides
        for j in range(int(n * .7)):
            px, py = x + sl * j * .72 + 1.6 * math.sin(j * .35 + ph * 9), y + 1 + j
            if abs(px - x) <= (py - y) * .98 + 3:
                hot = math.sin(TAU * (j * .06 - t * 2 + ph))
                d.line((px, py, px + w, py), fill=(255, 226, 120) if hot > .3 else (255, 140, 40) if hot > -.5 else (214, 70, 24))
    r = random.Random(4)
    for _ in range(22):  # what it throws up
        p = (r.random() + t) % 1
        u = r.uniform(-1, 1)
        px, py = x + u * p * n * .42, y - 18 * math.sin(math.pi * min(1, p * 1.1)) * (1 - abs(u) * .3) + p * p * 14
        d.point((px, py), fill=(255, 220, 130) if p < .4 else (255, 130, 50))
    return np.asarray(im).astype(float)


def pellwick(t, n):
    """A grinning moon over crooked roofs."""
    X, Y, a = grad(n, "140c34 24164e 3a2470 5a3a90 9058a8", 0, .85)
    mx, my = n * .24, n * .27
    a = glow(a, X, Y, mx, my, n * .5, (226, 220, 150), .55)
    a = clouds(a, X, Y, n, t, .30, .8, ((190, 120, 196), (66, 40, 110)), 3, .7)
    im, d = pic(a)
    r = random.Random(6)
    for _ in range(38):
        px, py, ph = r.uniform(0, n), r.uniform(0, n * .7), r.random()
        k = math.sin(TAU * (t * 2 + ph))
        if k > -.4:
            d.point((px, py), fill=(255, 246, 214) if k > .5 else (180, 160, 226))
    R = n * .165
    for yy in range(int(my - R) - 1, int(my + R) + 2):  # the moon: a crescent lying on its back, with an eye that winks
        for px in range(int(mx - R) - 1, int(mx + R) + 2):
            if (px - mx) ** 2 + (yy - my) ** 2 <= R * R and (px - mx - R * .22) ** 2 + (yy - my + R * .62) ** 2 > (R * .92) ** 2:
                d.point((px, yy), fill=(255, 250, 206) if px < mx else (244, 224, 150))
    if .30 < t < .62:  # a falling star
        q = (t - .30) / .32
        px, py = n * (.62 + .34 * q), n * (.06 + .24 * q)
        for j in range(8):
            d.point((px - j * 1.0, py - j * .72), fill=mix((255, 255, 236), (90, 60, 150), j / 8))
    px = -2
    r = random.Random(12)
    while px < n:  # roofs, none of them straight
        w, h = r.randint(6, 10), r.uniform(.12, .30) * n * (1.25 if abs(px - n / 2) > n * .28 else .7)
        top, lean = n - h, r.uniform(-2.4, 2.4)
        for yy in range(int(top), n):
            o = lean * (n - yy) / h
            d.line((px + o, yy, px + w + o, yy), fill=(38, 22, 62)); d.point((px + w + o, yy), fill=(84, 56, 124))
        for j in range(7):
            d.line((px + lean + w / 2 - j * .9, top - 7 + j, px + lean + w / 2 + j * .9, top - 7 + j), fill=(28, 16, 50) if j % 3 else (70, 44, 106))
        for yy in range(int(top) + 3, n - 1, 5):
            if r.random() < .8:
                on = math.sin(TAU * (t + r.random())) > -.75
                d.rectangle((px + 2 + lean * (n - yy) / h, yy, px + 3 + lean * (n - yy) / h, yy + 1), fill=(255, 214, 104) if on else (70, 44, 90))
        px += w + 1
    return np.asarray(im).astype(float)


def korrath(t, n):
    """A red sun behind an army on the march."""
    X, Y, a = grad(n, "2a0c14 58141a 98281e d8502a f88840 ffc070", 0, .8)
    x, y = n * .74, n * .40
    a = clouds(a, X, Y, n, t, 0, .7, ((255, 140, 80), (82, 24, 28)), 5, .85)
    a = glow(a, X, Y, x, y, n * .6, (255, 170, 90), .7)
    im, d = pic(a)
    d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(255, 210, 130)); d.ellipse((x - 7, y - 7, x + 5, y + 5), fill=(255, 232, 170))
    hill(d, n, .70, n * .03, 1.0, .5, (180, 70, 50), (112, 34, 32), (70, 20, 24))
    for row, (y0, col, sp) in enumerate(((.74, (86, 24, 28), 1), (.86, (44, 12, 18), 1))):  # ranks: helms, spears, colours
        gap = 4 + row
        for j in range(-2, n // gap + 3):
            px = j * gap + (t * gap * 2 * sp) % gap
            bob = 1 if math.sin(TAU * (t * 4 * 1 + j * .5)) > 0 else 0
            py = n * y0 + bob + (j * 7 % 3)
            d.ellipse((px - 1.4 - row * .5, py - 1.6, px + 1.4 + row * .5, py + 2), fill=col); d.rectangle((px - 2 - row * .4, py + 2, px + 2 + row * .4, n), fill=col)
            ln = n * (.17 + .05 * ((j * 5) % 3) / 2)
            d.line((px + 2, py - ln, px + 2, py + 3), fill=col); d.point([(px + 2, py - ln - 1)], fill=(255, 190, 120))
    for j, px in enumerate((n * .10, n * .30, n * .90)):  # their banners
        top = n * (.34 + .06 * (j % 2))
        d.line((px, top, px, n * .9), fill=(40, 12, 16))
        for q in range(9):
            o = 1.1 * math.sin(TAU * (t * 2 - q * .13 + j * .3)) * q / 6
            d.line((px + 1 + q, top + 1 + o, px + 1 + q, top + 6 + o - (q > 6)), fill=(206, 40, 34) if math.sin(TAU * (t * 2 - q * .13 + j * .3)) > 0 else (150, 22, 26))
    birds(d, n, t, (40, 10, 16), 4, .20)
    return np.asarray(im).astype(float)


def branch(d, x, y, a, ln, w, r, col):
    if ln < 2.2:
        return
    x1, y1 = x + math.cos(a) * ln, y + math.sin(a) * ln
    d.line((x, y, x1, y1), fill=col, width=max(1, int(w)))
    for q in ((-.5, .74), (.42, .68)) if ln > 4 else ((.2, .7),):
        branch(d, x1, y1, a + q[0] + r.uniform(-.2, .2), ln * q[1], w * .62, r, col)


def morvaine(t, n):
    """A pale moon, bare trees and the stones under them."""
    X, Y, a = grad(n, "2a2a3c 42425a 5c5c78 7c7c94 a4a4b4", 0, .9)
    mx, my = n * .26, n * .30
    a = glow(a, X, Y, mx, my, n * .55, (222, 218, 246), .7)
    im, d = pic(a)
    R = n * .16
    d.ellipse((mx - R, my - R, mx + R, my + R), fill=(236, 234, 246))
    for px, py, s in ((-2, -2, 2), (3, 1, 1.6), (-1, 4, 1.2)):
        d.ellipse((mx + px - s, my + py - s, mx + px + s, my + py + s), fill=(206, 204, 222))
    a = clouds(np.asarray(im).astype(float), X, Y, n, t, .05, .7, ((176, 172, 200), (88, 86, 112)), 5, .55)
    im, d = pic(a)
    hill(d, n, .80, n * .02, 1.1, 1.2, (110, 108, 128), (62, 62, 78), (44, 44, 58))
    r = random.Random(4)
    s = .03 * math.sin(TAU * t)
    branch(d, n * .92, n * .92, -1.75 + s, n * .24, 3.4, r, (30, 28, 40))
    branch(d, n * .03, n * .95, -1.35 + s, n * .17, 2.6, random.Random(9), (36, 34, 48))
    for px, h, k in ((.16, 7, 0), (.30, 5, 1), (.70, 6, 0), (.60, 4, 1)):  # gravestones
        x, y = n * px, n * .86
        d.rectangle((x - 2, y - h, x + 2, y + 2), fill=(92, 92, 110)); d.line((x - 2, y - h, x - 2, y + 2), fill=(140, 140, 160)); d.point((x, y - h - 1), fill=(120, 120, 140))
        if k:
            d.line((x, y - h - 4, x, y - h), fill=(110, 110, 130)); d.line((x - 1, y - h - 3, x + 1, y - h - 3), fill=(110, 110, 130))
    x, y = n * .80, n * .40  # a crow, looking about
    f = 1 if t % .5 > .3 else -1
    d.ellipse((x - 2, y - 1, x + 2, y + 2), fill=(18, 16, 26)); d.point([(x + f * 2, y - 2), (x + f, y - 2), (x + f * 3, y - 2), (x - f * 3, y + 2)], fill=(18, 16, 26))
    a = np.asarray(im).astype(float)
    fog = np.clip((Y / n - .72) * 4, 0, 1) * (.35 + .5 * vn(X * .10 + 3 * math.sin(TAU * t), Y * .2, 8))
    return a + fog[..., None] * (np.array((170, 170, 190.)) - a) * .8


def none(t, n):
    """Rain clouds going over an empty moor."""
    X, Y, a = grad(n, "5c6474 727c8c 8e98a4 aab2b8 c0c6c6", 0, .85)
    a = clouds(a, X, Y, n, t, 0, .8, ((206, 212, 216), (88, 96, 110)), 3, .8)
    im, d = pic(a)
    hill(d, n, .72, n * .05, 1.0, .5, (126, 136, 132), (92, 102, 100), (70, 80, 78))
    hill(d, n, .84, n * .03, .8, 2.8, (104, 114, 98), (74, 84, 72), (56, 64, 58))
    branch(d, n * .13, n * .90, -1.4 + .02 * math.sin(TAU * t), n * .17, 2, random.Random(2), (54, 56, 58))
    birds(d, n, t, (66, 72, 84), 2, .30)
    return np.asarray(im).astype(float)


SKY = {"none": none, "solenne": solenne, "aurel": aurel, "meridane": meridane, "varkhul": varkhul, "pellwick": pellwick, "korrath": korrath, "morvaine": morvaine}


if __name__ == "__main__":
    import sys
    sheet = Image.new("RGB", (4 * 270, 2 * 270))
    for i, g in enumerate(SKY):
        im = Image.fromarray(np.clip(SKY[g](.4, 52), 0, 255).astype(np.uint8)).resize((260, 260), 0)
        sheet.paste(im, (i % 4 * 270, i // 4 * 270))
    sheet.save(sys.argv[1])
