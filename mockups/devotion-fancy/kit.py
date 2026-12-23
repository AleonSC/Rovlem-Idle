"""What Devotion's temple is cut from, on Crafting's canvas (living_crafting_kit.py): masonry, columns, arches, carved bands,
folded cloth. Only + - * / sqrt floor on numpy arrays, as the art check needs."""

import math
import os
import random
import sys

import numpy as np

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "ArtGen")]
from art import living_crafting_props as P  # noqa: E402
from art import living_questing_props as Q  # noqa: E402
from art.living_crafting_kit import TAU, Cv, grain, lit, pick, ramp, vn  # noqa: E402,F401
from art.living_questing_props import wave  # noqa: E402

GOLD = ramp("4a2a0c 84541a c0862a e8b848 fce08a fffbd8")
SILVER = ramp("2c3440 56616e 8593a0 b4c1ca e0e9ec ffffff")
IRON = ramp("100e12 201e24 34323a 504e58 74737e a4a4ae d8d8de")
BONE = ramp("4a4038 7a6c5c a89a84 d0c4aa ece4cc fffcee")
SKIN = {}


def turn(X, Y):
    """The angle of (X, Y) in turns, 0..1, from the right and clockwise on the screen: a fraction, so any CPU agrees."""
    a, b = np.abs(X), np.abs(Y)
    k = np.minimum(a, b) / np.maximum(np.maximum(a, b), 1e-9)
    q = k * (.9724 - .1919 * k * k) / TAU  # atan, within a quarter of a degree
    q = np.where(b > a, .25 - q, q)
    q = np.where(X < 0, .5 - q, q)
    return np.where(Y < 0, 1 - q, q) % 1


def unit(n):
    return n / np.sqrt((n * n).sum(-1, keepdims=True))


def drape(c, prof, r, z=26, v=.58, folds=4.5, amp=.2, seed=0, hem=None, hemh=3, g=.08, fan=.25, tex=None, e=0.0, twist=0.0, foot=None):
    """Cloth hung on a body: prof is [(y, left, right), ...]; its folds open out towards the foot. foot(u): how far the hem hangs past the end."""
    ys = [p[0] for p in prof]
    y1 = ys[-1] + (6 if foot else 0)
    s = c.reg(min(p[1] for p in prof) - 1, ys[0], max(p[2] for p in prof) + 1, y1)
    if not s:
        return
    sl, X, Y = s
    xl, xr = np.interp(Y, ys, [p[1] for p in prof]), np.interp(Y, ys, [p[2] for p in prof])
    hw = np.maximum((xr - xl) / 2 + .5, .6)
    u = (X - (xl + xr) / 2) / hw
    k = np.clip((Y - ys[0]) / max(1, ys[-1] - ys[0]), 0, 1)
    on = (X >= xl - .3) & (X <= xr + .3)
    if foot:
        on &= Y <= ys[-1] + foot(u)
    a = u * folds * (1 - fan * k) + seed * .37 + (vn(Y * .06 + seed, u * 1.6 + 9, seed) - .5) * .9 + twist * k
    f = wave(a)
    d = amp * (.40 + .60 * k) * np.sqrt(np.clip(1 - u * u * .55, 0, 1))
    nz = np.sqrt(np.clip(1 - u * u * .92, .08, 1))
    t = v - .24 * u - .26 * u * u + d * f - .16 * amp / .2 * (wave(a * 2 + .3) > .82) * k + (vn(X * .9, Y * .9, seed + 3) - .5) * .10
    if tex is not None:
        t = t + tex(X, Y, u, k)
    n = unit(np.stack([u * .85 - d * 2.6 * wave(a + .25), -.10 + .25 * (1 - k) * 0 * u, nz], -1))
    col = pick(r, t)
    if hem is not None:
        end = ys[-1] + (foot(u) if foot else 0)
        band = (end - Y < hemh)
        col = np.where(band[..., None], pick(hem, t + .10), col)
        col = np.where(((end - Y >= hemh) & (end - Y < hemh + 1))[..., None], col * .62, col)
    c.put(sl, on, col, n, z + hw * .55 * nz + d * f * 4, g, e)


def stoneface(r):
    """A paler ramp for carved faces and hands, from a statue's own stone."""
    return np.concatenate([r[1:], np.clip(r[-1:] * 1.14 + 10, 0, 255)])


def head(c, x, y, r, z=40, s=1.0, eyes="shut", brow=0, v=.66, jaw=1.0):
    """A carved head, its middle at (x, y): 11 px across and 14 tall at s 1."""
    p = [(y - 7 * s, 2.4 * s), (y - 6 * s, 4.2 * s), (y - 3.5 * s, 5.4 * s), (y, 5.5 * s), (y + 2.6 * s, 5.0 * s * jaw), (y + 4.8 * s, 3.8 * s * jaw), (y + 6.4 * s, 2.2 * s * jaw)]
    c.lathe(x, p, r, z, v, .10, 0, "x", .06, 3)
    d, m, h = r[1], r[2], r[-1]
    c.dots([(x - 3, y - 1.4 + brow), (x - 2, y - 2), (x + 2, y - 2), (x + 3, y - 1.4 + brow)], m)  # brows
    if eyes == "shut":
        c.dots([(x - 3, y), (x - 2, y), (x + 2, y), (x + 3, y)], d)
    elif eyes:
        c.dots([(x - 3, y), (x - 2, y), (x + 2, y), (x + 3, y)], h)
        c.dots([(x - 2, y), (x + 3, y)], eyes)
    c.dots([(x, y - 1), (x, y), (x, y + 1)], h); c.dots([(x + 1, y), (x + 1, y + 1), (x + 1, y + 2), (x, y + 2)], m)  # the nose and its shade
    c.dots([(x - 1, y + 4), (x, y + 4), (x + 1, y + 4)], d); c.dots([(x, y + 5)], m)
    c.dots([(x - 3, y + 2)], h)


def arm(c, pts, r, skin, w=(6, 5, 3.4), z=38, hand=True, v=.6, cuff=None):
    """A sleeve from the shoulder down to the wrist, and the hand at its end."""
    c.tube(pts, list(w), r, z, v, .08, 0, .22, int(pts[0][0]), 0)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    ln = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2) or 1
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    if cuff is not None:
        c.tube([(bx - ux - uy * 2, by - uy + ux * 2), (bx - ux + uy * 2, by - uy - ux * 2)], 1.6, cuff, z + 3, .66, .8)
    if hand:
        c.ball(bx + ux * 2, by + uy * 2, 2.4, 2.2, skin, z + 3, .72)
        c.dots([(bx + ux * 3 + uy, by + uy * 3 - ux), (bx + ux * 3 - uy, by + uy * 3 + ux)], skin[1])


def slab(c, x0, x1, y0, y1, r, z, back=4, v=.62, seed=1, joints=None, g=.2, lip=None):
    """A step or a table of stone: its top y0..y1 seen from a little above, narrowing by `back` px at the far edge."""
    s = c.reg(x0, y0, x1, y1)
    sl, X, Y = s
    k = (y1 - Y) / max(1, y1 - y0)
    on = (X >= x0 + back * k) & (X <= x1 - back * k)
    t = v + .10 + (vn(X * .22, Y * .7, seed) - .5) * .24 + (vn(X * .8, Y * .9, seed + 2) - .5) * .12
    if joints:
        m = (x0 + x1) / 2
        u = (X - m) / (1 - back * k / ((x1 - x0) / 2))
        t = np.where(np.abs((u + joints / 2) % joints - .5) < .55, t - .26, t)
    c.put(sl, on, pick(r, t), (0, -.84, .54), z + (Y - y0) * 2.0, g)


def riser(c, x0, x1, y0, y1, r, z, v=.50, seed=1, joints=None, g=.1):
    """The front of a step."""
    c.box(x0, y0, x1, y1, r, z, v, "x" if False else None, 0, 0, .3, g)
    s = c.reg(x0, y0, x1, y1)
    sl, X, Y = s
    c.a[sl] *= (1 + (vn(X * .4, Y * .5, seed) - .5) * .34)[..., None]
    if joints:
        m = np.abs((X - (x0 + x1) / 2 + joints / 2) % joints - .5) < .55
        c.a[sl][m] *= .62


def ring(c, cx, cy, r0, r1, rmp, z, v=.58, joints=0, half=False, ry=1.0, g=.15, cut=None, seed=4):
    """A round moulding between two radii; joints: how many stones make it; ry squashes it; half: only what is above cy."""
    s = c.reg(cx - r1 - 1, cy - r1 * ry - 1, cx + r1 + 1, cy if half else cy + r1 * ry + 1)
    if not s:
        return
    sl, X, Y = s
    dx, dy = X - cx, (Y - cy) / ry
    dd = np.sqrt(dx * dx + dy * dy) + 1e-6
    q = (dd - r0) / (r1 - r0)
    on = (q >= 0) & (q <= 1)
    b = (q * 2 - 1)
    nx, ny = dx / dd * b * .75, dy / dd * b * .75
    t = v - nx * .34 - ny * .52 - .10 * (np.abs(b) > .8) + (vn(X * .5, Y * .5, seed) - .5) * .20
    if joints:
        a = turn(dx, dy) * joints
        f = a % 1
        t = t + ((np.floor(a) * 5) % 3 - 1) * .05 - .30 * (f * dd * TAU / joints < 1.0)
    c.put(sl, on if cut is None else on & cut(X, Y), pick(rmp, t), unit(np.stack([nx, ny, np.sqrt(np.clip(1 - nx * nx - ny * ny, .1, 1))], -1)), z + (1 - b * b) * 2.5, g)


def column(c, x, hw, y0, y1, r, trim, z=16, flutes=5, v=.62, seed=1, spiral=0.0, bands=(), tex=None):
    """A fluted shaft with a carved capital (its top y0) and a moulded base (its foot y1)."""
    s = c.reg(x - hw, y0 + 10, x + hw, y1 - 6)
    sl, X, Y = s
    k = (Y - y0) / (y1 - y0)
    w = hw * (.94 + .06 * k)
    u = np.clip((X - x) / (w + .5), -1, 1)
    a = u * (1 + .28 * u * u) / 1.28 * flutes * .5 + spiral * Y + .25
    f = wave(a) if flutes else 0 * u
    nz = np.sqrt(np.clip(1 - u * u, .05, 1))
    t = v - .30 * u - .24 * u * u + .13 * f + (vn(X * .35, Y * .16, seed) - .5) * .26 + (vn(X * .9, Y * .8, seed + 4) - .5) * .12
    t = np.where((Y - y0 - 10 + seed * 7) % 26 < 1, t - .26, t)  # the drums' joints
    if tex is not None:
        t = t + tex(X, Y, u)
    c.put(sl, np.abs(X - x) <= w, pick(r, t), unit(np.stack([u - .5 * wave(a + .25) * (flutes > 0), 0 * u, nz], -1)), z + nz * hw * .8, .12)
    c.lathe(x, [(y0, hw + 5), (y0 + 1.4, hw + 5)], r, z + 3, .78, .2, 0, "x", .2, seed)
    c.lathe(x, [(y0 + 2, hw + 4), (y0 + 5, hw + 2.4), (y0 + 8, hw + .6), (y0 + 9, hw + .8), (y0 + 10, hw + .8)], trim, z + 3, .60, .5, 0, "x", .1, seed)
    for q in range(-3, 4):  # leaves carved round the capital
        lx = x + q * (hw + 2.4) / 3.4
        c.dots([(lx, y0 + 3), (lx, y0 + 4)], trim[-2], None, .02, .8); c.dots([(lx + .5, y0 + 5), (lx, y0 + 6)], trim[2]); c.dots([(lx + 1, y0 + 4), (lx + 1, y0 + 6)], trim[0])
    c.lathe(x, [(y1 - 7, hw + .8), (y1 - 6, hw + 2.2), (y1 - 5, hw + 1.6), (y1 - 4, hw + 1.2), (y1 - 3, hw + 3), (y1 - 1, hw + 3.4), (y1, hw + 3.4)], r, z + 3, .60, .2, 0, "x", .16, seed)
    for y in bands:
        c.lathe(x, [(y, hw + .8), (y + 1, hw + 1.2), (y + 2, hw + .8)], trim, z + 2, .60, .8)


def crest(c, x, y, rows, r, z=None, e=0.0, k=1.0, g=.8):
    """A small device by hand, its middle at (x, y): '1'..'6' pick from the ramp, 'k' is the dark cut round it."""
    h, w = len(rows), max(len(q) for q in rows)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in ". ":
                continue
            col = r[0] * .5 if ch == "k" else r[min(len(r) - 1, int(ch) - 1)]
            c.dots([(x - w // 2 + i, y - h // 2 + j)], np.clip(col * k, 0, 255), z, 0 if ch == "k" else e, 0 if ch == "k" else g)


CREST = {
    "none": ("...4...", "..454..", ".45.54.", "45...53", ".43.32.", "..332..", "...2..."),
    "solenne": ("....5....", ".5..5..4.", "..55555..", "..56665..", "555666544", "..56654..", "..45544..", ".4..4..3.", "....4...."),
    "aurel": ("..55555..", ".5kkkkk5.", "5kk666kk5", "5k66k66k5", "5k6kkk6k4", "5k66k55k4", "5kk655kk4", ".5kkkkk4.", "..54444.."),
    "meridane": ("6...6...5", "66.666.55", "656656544", "555555544", ".........", "5..55..54", "55555544.", ".........", ".44..443."),
    "varkhul": ("....6....", "...66....", "...565...", "..56655..", ".........", "555555555", ".4555544.", "...444...", "..44444.."),
    "pellwick": ("5.......5", "66.....55", ".6555554.", ".5555554.", ".5k55k44.", ".5555544.", ".4kkkkk4.", "..4k4k4..", "...444..."),
    "korrath": ("....6....", "....65...", "....65...", "....65...", "....65...", ".4455544.", "....4....", "....3....", "....5...."),
    "morvaine": ("..55555..", ".5666654.", ".5666654.", ".5kk5kk4.", ".5kk5kk4.", ".555k544.", "..55554..", "..5k5k4..", "........."),
}


def frieze(c, x0, x1, y, rows, r, z, step=13, k=1.0, g=.3):
    """The god's sign, cut over and over along a band."""
    for i, x in enumerate(range(int(x0), int(x1) + 1, step)):
        crest(c, x, y, rows, r, z, 0, k * (.9 if i % 2 else 1), g)
        c.dots([(x + step // 2, y - 1), (x + step // 2, y), (x + step // 2, y + 1)], r[2] * k)


def cloth(c, x, y, w, h, r, trim, t, ph, sign=None, amp=2.4, foot="point", z=9, seed=1, tear=0.0, rod=True, sc=None, k_=1.0):
    """A hanging on its rod, stirring: folds travel down it. foot: point, tails or rags."""
    s = c.reg(x - w / 2 - 6, y, x + w / 2 + 6, y + h + 9)
    if not s:
        return
    sl, X, Y = s
    k = np.clip((Y - y) / h, 0, 1.2)
    sway = math.sin(TAU * (t + ph))
    off = amp * k * k * sway * .7 + amp * .45 * k * wave(t - k * .9 + ph)
    u = (X - x - off) / (w / 2)
    au = np.abs(u)
    end = h + (7 * (1 - au) if foot == "point" else 7 * au if foot == "tails" else 7 * (vn(u * 4 + seed * 3, 0 * u, seed) - .5) * 2.2 - 3)
    on = (au <= 1) & (Y - y <= end)
    if tear:  # moth and time have been at it
        on &= ~((vn(X * .24 + seed * 5, Y * .13, seed) > 1 - tear * (.35 + .9 * k)) & (Y - y > 6))
    a = u * .85 + .24 * k * math.sin(TAU * t + ph * 5) + ph * .5 + (vn(u * 2 + 5, Y * .03, seed) - .5) * .5
    f = wave(a)
    v = .56 + .19 * f - .10 * u - .06 * k + (vn(X * .9, Y * .9, 6) - .5) * .12
    n = unit(np.stack([-.42 * wave(a + .25), 0 * u - .05, np.ones_like(u)], -1))
    col = pick(r, v)
    if trim is not None:
        edge = (au * w / 2 > w / 2 - 2.2) | (end - (Y - y) < 2.4)
        inner = (au * w / 2 > w / 2 - 4.4) & (au * w / 2 < w / 2 - 3.4) & (end - (Y - y) > 4.4)
        col = np.where((edge | inner)[..., None], pick(trim, v + .02), col)
        col = np.where(((au * w / 2 > w / 2 - 3.2) & ~edge)[..., None], pick(r, v - .24), col)
    c.put(sl, on, col * k_, n, z + f, .10)
    if sign:
        q = (len(sign) / 2 + h * .40) / h
        o = amp * .2 * sway * .7 + amp * .45 * .42 * math.sin(TAU * (t - .4 + ph))
        sg = trim if sc is None else sc
        rows = sign
        hh, ww = len(rows), len(rows[0])
        S = 2 if w >= 26 and len(rows) < 12 else 1
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in ". ":
                    continue
                cc = r[0] if ch == "k" else sg[min(len(sg) - 1, int(ch) - 1)]
                for a_ in range(S):
                    for b_ in range(S):
                        px, py = math.floor(x + o + .5) + math.floor((i - ww / 2) * S + .5) + a_, math.floor(y + h * .42) + math.floor((j - hh / 2) * S) + b_
                        if 0 <= px < c.w and 0 <= py < c.h:
                            lum = .80 + .32 * float(wave(np.array((px - x - o) / (w / 2) * .85 + .24 * .42 * math.sin(TAU * t + ph * 5) + ph * .5)))
                            c.dots([(px, py)], np.clip(cc * lum, 0, 255), None, 0, .5)
        del q
    if rod:
        c.tube([(x - w / 2 - 3, y - 1), (x + w / 2 + 3, y - 1)], 2.6, trim if trim is not None else IRON, z + 4, .60, .5)
        for q in (-1, 1):
            c.ball(x + q * (w / 2 + 4), y - 1, 2, 2, trim if trim is not None else IRON, z + 5, .7, 1)
        c.tube([(x - w / 2 + 1, y - 2), (x, y - 8), (x + w / 2 - 1, y - 2)], 1, Q.LINEN, z, .4)


def rnd(*a):
    return random.Random("-".join(str(v) for v in a))
