"""What Cooking's living pantry (living_pantry.py) holds. Each thing is drawn on its own pad standing on `b` (the row below its foot) with its left at x."""

import math
import random

import numpy as np

from .living_pantry_kit import c, grain, mix

CREAM, INK, STRING = "#efe4c8", "#6a5238", "#c9a876"
FRUIT = {  # what is in the glass: juice, pieces (dark, light), how they lie
    "strawberry": ("#8e1c22", "#b42a2c", "#e4574a", "lumps"), "peach": ("#c8741e", "#e08a2a", "#ffc05a", "slices"),
    "pickle": ("#8a9438", "#4f7a2c", "#8fb548", "sticks"), "honey": ("#d08a1c", "#e09a24", "#ffd267", "clear"),
    "plum": ("#4a1c46", "#6a2a5e", "#9c5a94", "lumps"), "olive": ("#6e7a30", "#7c8a34", "#b4c060", "lumps"),
    "beet": ("#6a1434", "#8e1e48", "#c2487a", "slices"), "lemon": ("#d2b03a", "#e6c840", "#fff08a", "slices"),
    "cream": ("#d8cdb2", "#e4dac0", "#fff8e2", "clear"), "tomato": ("#a83018", "#c8401e", "#f27a48", "lumps"),
    "pea": ("#5a8a34", "#6a9e3c", "#a4d064", "beads"), "corn": ("#c89a28", "#dcae34", "#ffe27a", "beads"),
}
CLOTHS = {"red": ("#b0342e", "#e8d8bc"), "blue": ("#35578c", "#dfe0d8"), "green": ("#4a7440", "#e4dcc0"), "plain": ("#dccba4", "#efe2c4"), "gold": ("#c08a2c", "#efdcae")}


def jar(o, x, b, w, h, what, cloth="red", label=False, tall=False):
    """A preserve jar: shoulders, the fruit pressed against the glass, a gingham cap tied with string."""
    juice, dk, lt, how = FRUIT[what]
    rng = random.Random("%s%d%d" % (what, x, w))
    y0, x1 = b - h, x + w - 1
    o.cyl(x, y0, x1, b - 1, juice, gl=.8, curve=.9, cut=1, top=2)
    col = o.rgb
    yy, xx = np.mgrid[0:h, 0:w]
    glow = 1 + .35 * np.clip(1 - np.abs((xx + .5) / w - .5) * 2.4, 0, 1) * (yy / h)  # light through the juice
    o.rgb[y0:b, x:x1 + 1] *= glow[..., None]
    ins = lambda px, py: x < px < x1 and y0 + 3 < py < b - 1  # noqa: E731
    if how == "lumps":
        r, k = 2.3, 0
        for yy in range(b - 3, y0 + 4, -4):
            for px in range(x + 2 + (k % 2) * 2, x1 - 1, 5):
                o.ball(px + rng.random() - .3, yy, r, r - .2, mix(dk, lt, rng.random() * .45), gl=.8)
                o.dot(px - 1, yy - 1, lt, gl=.8)
            k += 1
    elif how == "slices":
        k = 0
        for yy in range(b - 3, y0 + 4, -4):
            for px in range(x + 2 + (k % 2) * 3, x1 - 1, 6):
                o.line([(px - 2, yy), (px, yy - 2), (px + 2, yy)], lt, gl=.8)
                o.line([(px - 1, yy + 1), (px + 1, yy + 1)], dk, gl=.8)
            k += 1
    elif how == "sticks":
        for px in range(x + 1, x1, 3):
            t = y0 + 4 + rng.randint(0, 2)
            o.line([(px, t), (px, b - 2)], lt, nx=-.4, gl=.8)
            o.line([(px + 1, t), (px + 1, b - 2)], dk, nx=.4, gl=.8)
            for yy in range(t + 1, b - 2, 3):
                o.dot(px + rng.randint(0, 1), yy, mix(dk, lt, .6), gl=.8)
    elif how == "beads":
        for yy in range(b - 2, y0 + 3, -2):
            for px in range(x + 1 + yy % 4 // 2, x1, 2):
                o.dot(px, yy, mix(dk, lt, rng.random()), gl=.8)
    else:
        for _ in range(3):
            px, py = rng.randint(x + 2, x1 - 2), rng.randint(y0 + 5, b - 3)
            o.dot(px, py, lt, gl=.8)
    for px in (x, x1):  # what spilled past the glass's edge
        o.a[:, px + (1 if px == x1 else -1)] = False
    o.rect(x + 1, y0 + 2, x1 - 1, y0 + 3, mix(juice, "#fff4d8", .45), gl=.8)  # the air under the lid
    if label and w > 9:
        m = (x + x1) / 2
        o.rect(m - 3, b - h * .52, m + 3, b - h * .52 + 5, CREAM)
        o.rect(m - 3, b - h * .52 + 5, m + 3, b - h * .52 + 5, mix(CREAM, INK, .35))
        o.line([(m - 2, b - h * .52 + 2), (m + 2, b - h * .52 + 2)], INK)
        o.line([(m - 1, b - h * .52 + 4), (m + 1, b - h * .52 + 4)], mix(INK, CREAM, .3))
    o.rect(x + 1, y0 + 4, x + 1, b - 4, mix(juice, "#ffffff", .62), nx=-.3, gl=1)  # glass
    o.dot(x + 2, y0 + 4, mix(juice, "#ffffff", .5), gl=1)
    o.rect(x1 - 1, y0 + 5, x1 - 1, b - 6, mix(juice, "#ffffff", .28), nx=.3, gl=1)
    a, bb = (c(v) for v in CLOTHS[cloth])  # the cap
    for yy in range(-4, 4):
        half = {-4: w / 2 - 2.5, -3: w / 2 - 1, -2: w / 2 - .3, -1: w / 2 - .3, 0: w / 2 - .5}.get(yy, w / 2 + .6 + yy * .5)
        xa, xb = int(round(x + w / 2 - half)), int(round(x + w / 2 + half)) - 1
        for px in range(xa, xb + 1):
            if yy == 3 and (px + x) % 3 == 0:
                continue
            chk = ((px - x) // 2 + (yy + 4) // 2) % 2 == 0
            k = a if chk else (mix(a, bb, .75) if cloth != "plain" else bb)
            u = (px - x - w / 2 + .5) / (w / 2)
            fold = .82 if yy > 0 and (px * 2 + x) % 5 < 2 else 1.0
            o.dot(px, y0 + yy, k * fold, nx=u * abs(u) * .8, ny=-.55 if yy < -2 else .2 if yy > 0 else 0)
    o.rect(x, y0, x1, y0, STRING)
    m = int(x + w / 2)
    for px, py in ((m - 1, 1), (m + 1, 1), (m - 2, 2), (m + 2, 2), (m, 1)):
        o.dot(px, y0 + py, STRING)
    return w


def bottle(o, x, b, w, h, col, label="#eadfc2", wax=None, band=None):
    """A wine or oil bottle: sloped shoulders, a long neck, a cork or a wax seal, a label."""
    n = 3 if w > 6 else 2
    nx0 = x + (w - n) // 2
    body = int(h * .60)
    y1, ys = b - 1, b - body
    k = c(col)
    o.cyl(x, ys, x + w - 1, y1, k, gl=1, cut=1)
    sh = max(3, int(h * .12))
    for i in range(sh):  # shoulders
        q = (i + 1) / (sh + 1)
        half = n / 2 + (w / 2 - n / 2) * math.sqrt(q)
        o.cyl(x + w / 2 - half, ys - sh + i, x + w / 2 + half - 1, ys - sh + i, k, gl=1)
    top = b - h
    o.cyl(nx0, top + 3, nx0 + n - 1, ys - sh, k, gl=1)
    o.rect(nx0, top + 4, nx0 + n - 1, top + 4, k * 1.5, gl=1)
    if wax:
        o.cyl(nx0 - (n > 2), top, nx0 + n - 1 + (n > 2), top + 4, wax, gl=.9)
        o.dot(nx0, top + 5, wax, gl=.9)
    else:
        o.rect(nx0, top, nx0 + n - 1, top + 2, "#c8a068")
        o.dot(nx0, top + 1, "#a87e4a")
    o.rect(x + 1, ys + 1, x + 1, y1 - 2, np.minimum(k * 2.1 + 34, 255), nx=-.35, gl=1)  # the glass's shine
    o.rect(x + w - 2, ys + 2, x + w - 2, y1 - 3, k * 1.45 + 10, nx=.35, gl=1)
    o.rect(x + 2, y1 - 1, x + w - 3, y1 - 1, k * 1.5 + 12, gl=1)
    if label:
        ly = b - int(body * .74)
        lh = max(5, int(body * .42))
        o.cyl(x, ly, x + w - 1, ly + lh, label, curve=.8)
        o.rect(x, ly, x + w - 1, ly, mix(label, band or "#9a7434", .7))
        o.rect(x, ly + lh, x + w - 1, ly + lh, mix(label, band or "#9a7434", .55))
        m = x + w // 2
        o.dot(m, ly + 2, band or "#8a2a2a")
        if w > 6:
            for d in (-1, 1):
                o.dot(m + d, ly + 3, band or "#8a2a2a")
            o.dot(m, ly + 4, band or "#8a2a2a")
    return w


def wheel(o, x, b, w, h, rind="#e8b044", paste="#fae098", cut=True, holes=True):
    """A wheel of cheese seen a little from above, a wedge out of it."""
    e = max(2.6, w * .13)
    m, rx = x + w / 2 - .5, w / 2 - .3
    yt = b - h + e  # the top face's middle line
    r = random.Random(w * 7 + x)
    for xx in range(x, x + w):  # the side, its foot curving with the wheel
        u = (xx - m) / rx
        if abs(u) > 1:
            continue
        s = math.sqrt(1 - u * u)
        foot = b - 1 - e * .6 * (1 - s)
        for yy in range(int(yt), int(round(foot)) + 1):
            k = 1 - .26 * (yy - yt) / max(1, foot - yt) + r.uniform(-.05, .05)
            o.dot(xx, yy, c(rind) * k, nx=u * abs(u) ** .5 * .95, gl=.4)
    o.ball(m, yt, rx, e, mix(rind, "#fff0c8", .34), gl=.25, flat=.15)
    o.ny[int(yt - e):int(yt + e) + 1, x:x + w] -= .25
    for i in range(int(w * 1.6)):  # its rim, and the cloth's print on top
        a = math.tau * i / (w * 1.6)
        o.dot(m + math.cos(a) * rx, yt + math.sin(a) * e, mix(rind, "#fff4d0", .55) if a < math.pi else mix(rind, "#fff0c8", .15), ny=-.4, gl=.4)
        if i % 3 == 0:
            o.dot(m + math.cos(a) * rx * .6, yt + math.sin(a) * e * .6, mix(rind, "#fff0c8", .12), ny=-.3)
    if cut:
        z, a = m + rx * .72, m + rx * .05
        yz, ya = yt + e * .70, yt + e * 1.0
        d = h - e - 1.5
        o.poly([(m, yt), (z, yz), (a, ya)], mix(rind, "#2a1408", .55))  # looking down into the gap
        o.poly([(m, yt), (a, ya), (a, ya + d - 1), (m, yt + d)], mix(paste, "#8a5a20", .42), nx=.5)
        o.poly([(m, yt), (z, yz), (z, yz + d - 1), (m, yt + d)], paste, nx=-.2, ny=.1)
        o.line([(m, yt), (z, yz)], mix(paste, "#ffffff", .5), ny=-.5)
        o.line([(m, yt), (m, yt + d)], mix(paste, "#8a5a20", .3))
        if holes:
            for i, (q, v) in enumerate(((.25, .35), (.62, .30), (.45, .66), (.80, .68))):
                px, py = m + (z - m) * q, yt + (yz - yt) * q + v * d
                o.dot(px, py, mix(paste, "#9a6420", .62), ny=.4)
                if i % 2 == 0 and w > 23:
                    o.dot(px + 1, py, mix(paste, "#9a6420", .40), ny=.4)
    return w


def wedge(o, x, b, w=13, h=9, paste="#f2cf6a", rind="#c8862c"):
    o.poly([(x, b - 1), (x + w - 1, b - 1), (x + w - 1, b - h), (x + 2, b - 3)], paste, ny=-.1)
    o.poly([(x, b - 3), (x + w - 1, b - h), (x + w - 3, b - h - 2), (x + 1, b - 4)], mix(paste, "#ffffff", .35), ny=-.7)
    o.rect(x + w - 1, b - h, x + w - 1, b - 1, rind, nx=.6)
    for px, py, r in ((.35, .28, 1), (.62, .42, 2), (.78, .72, 1), (.80, .2, 1)):
        o.ball(x + px * w, b - 1 - py * h, r * .7, r * .7, mix(paste, "#8a5a1c", .5))
    return w


def loaf(o, x, b, w=24, h=11, flour=True):
    """A scored batard: a crust that browns to its foot, pale ears where it was cut."""
    m = x + w / 2 - .5
    o.ball(m, b - h * .48, w / 2 - .3, h * .54, "#c67e34", gl=.15, y1=b - 1)
    y, xx = np.mgrid[0:o.h, 0:o.w]
    k = 1.18 - .55 * np.clip((y - (b - h)) / h, 0, 1) ** 2
    k = k * (.90 + .2 * grain(o.w, o.h, x + w, 2, 2))
    o.tint(o.a & (y >= b - h - 1) & (y < b) & (xx >= x) & (xx < x + w), k)
    n = max(3, w // 6)
    for i in range(n):
        px = x + w * (.18 + .66 * i / (n - 1))
        d = abs(px - m) / (w / 2)
        t = b - h + 1 + d * d * h * .42
        o.line([(px + 2, t), (px - 1, t + h * .36)], "#f6d89a", ny=-.4)
        o.line([(px + 3, t + 1), (px, t + h * .36 + 1)], "#8a4a1a", ny=.4)
    if flour:
        r = random.Random(x)
        for _ in range(w // 3):
            px = r.randint(x + 3, x + w - 4)
            d = abs(px - m) / (w / 2)
            o.dot(px, b - h + 1 + d * d * h * .5 + r.randint(0, 2), "#f4e6c8", ny=-.5)
    return w


def basket(o, x, b, w, h, col="#a87a40", flare=1):
    for yy in range(h):
        k = 1 - yy / h
        xa, xb = int(round(x + flare * (1 - k))), int(round(x + w - 1 - flare * (1 - k)))
        for xx in range(xa, xb + 1):
            u = (xx - x + .5) / w * 2 - 1
            t = 1.12 if (xx // 3 + yy // 2) % 2 else .74
            if xx % 3 == 0:
                t *= .78
            o.dot(xx, b - h + yy, c(col) * t, nx=u * abs(u) * .9)
    for xx in range(int(x) - 1, int(x + w) + 1):
        o.dot(xx, b - h, c(col) * (1.5 if xx % 2 else 1.15), ny=-.5)
        o.dot(xx, b - h + 1, c(col) * (.8 if xx % 2 else 1.1))


def eggs(o, x, b, w=22, h=9):
    basket_top = b - h
    for px, py, col in ((4, -1, "#e8c8a0"), (9, -2, "#f2e2cc"), (14, -1, "#d8a878"), (18, 0, "#f2e2cc"), (7, -4, "#d8a878"), (12, -5, "#f6ead6"), (16, -3, "#e8c8a0")):
        o.ball(x + px, basket_top + py, 2.5, 3, col, gl=.25)
    basket(o, x, b, w, h)
    return w


def crock(o, x, b, w=17, h=18, col="#cdbd9c", motif="flower", lid=True, spoons=False):
    """Salt-glazed stoneware: two ears, cobalt bands and a painted flower."""
    y0 = b - h
    if spoons:
        for px, t, s in ((4, 11, "#c89a5a"), (8, 14, "#a87440"), (12, 10, "#d8ae70")):
            o.line([(x + px, y0), (x + px + (px - 8) * .3, y0 - t + 4)], s, width=1)
            o.ball(x + px + (px - 8) * .3, y0 - t + 2, 1.8, 2.6, s)
            o.dot(x + px + (px - 8) * .3, y0 - t + 3, c(s) * .65)
    o.cyl(x, y0 + 1, x + w - 1, b - 1, col, gl=.7, cut=1, top=1)
    yy, xx = np.mgrid[0:h, 0:w]
    o.rgb[y0:b, x:x + w] *= (.90 + .18 * grain(w, h, x + h, 1.5, 1.5))[..., None]
    o.cyl(x + 1, y0 - 1, x + w - 2, y0, c(col) * 1.06, gl=.7)
    blue = "#34508c"
    o.rect(x, y0 + 3, x + w - 1, y0 + 3, blue, gl=.7)
    o.rect(x, b - 4, x + w - 1, b - 4, blue, gl=.7)
    for px in (x, x + w - 1):
        o.rect(px - (px == x), y0 + 5, px + (px != x), y0 + 7, c(col) * .85, gl=.6)
    m, k = x + w // 2, y0 + 3 + (h - 7) // 2
    if motif == "flower" and h > 13:
        for dx, dy in ((0, -2), (-2, 0), (2, 0), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            o.dot(m + dx, k + dy + 1, blue if abs(dx) + abs(dy) == 2 and dx * dy == 0 else "#5a78b4", gl=.7)
        o.dot(m, k + 1, "#e0a83a", gl=.7)
        for s in (-1, 1):
            o.line([(m + s * 3, k + 3), (m + s * 5, k + 1)], blue, gl=.7)
    elif h > 11:
        for px in range(x + 2, x + w - 2, 3):
            o.dot(px, k + (px // 3) % 2 + 1, blue, gl=.7)
    if lid and not spoons:
        o.cyl(x + 1, y0 - 3, x + w - 2, y0 - 2, c(col) * .92, gl=.7, top=1)
        o.rect(m - 1, y0 - 5, m + 1, y0 - 4, c(col) * 1.1, ny=-.5, gl=.8)
    return w


def plate(o, x, b, r=11):
    """A blue and white plate standing on its edge."""
    cx, cy = x + r, b - r - 1
    y, xx = np.mgrid[0:o.h, 0:o.w].astype(np.float64)
    d = np.sqrt((xx - cx) ** 2 + (y - cy) ** 2)
    m = d <= r + .3
    o.a |= m
    o.rgb[m] = c("#dcdcd4")
    o.gl[m] = .8
    o.nx[m] = ((xx - cx) / r * np.where(d > r * .66, .55, .12))[m]
    o.ny[m] = ((y - cy) / r * np.where(d > r * .66, .55, .12))[m]
    for lo, hi, col in ((r - 1.1, r + .4, "#3a5a98"), (r * .62, r * .62 + .9, "#6a86ba")):
        o.rgb[m & (d >= lo) & (d < hi)] = c(col)
    for i in range(12):
        a = math.tau * i / 12
        o.dot(cx + math.cos(a) * r * .80, cy + math.sin(a) * r * .80, "#4a6aa8", gl=.8)
    for dx, dy, col in ((0, 0, "#3a5a98"), (-1, -1, "#4a6aa8"), (1, -1, "#4a6aa8"), (-1, 1, "#4a6aa8"), (1, 1, "#4a6aa8"), (0, -3, "#4a6aa8"), (-3, 0, "#6a86ba"), (3, 0, "#6a86ba"), (0, 3, "#4a6aa8"),
                        (-3, 2, "#6a86ba"), (3, -2, "#6a86ba")):
        o.dot(cx + dx, cy + dy, col, gl=.8)
    o.box = [int(cx - r - 1), int(cy - r - 1), int(cx + r + 2), int(cy + r + 2)]
    return 2 * r + 1


def mould(o, x, b, w=17, h=13, col="#c87038"):
    """A fluted copper jelly mould, upside down."""
    for i in range(h):
        q = i / (h - 1)
        half = w / 2 * (.42 + .58 * math.sqrt(q))
        xa, xb = int(round(x + w / 2 - half)), int(round(x + w / 2 + half)) - 1
        for xx in range(xa, xb + 1):
            u = (xx - x - w / 2 + .5) / half
            f = math.sin(u * 9.5)
            o.dot(xx, b - h + i, c(col) * (1 + .16 * f), nx=max(-.95, min(.95, u * .7 + f * .35)), ny=-.45 + .4 * q, gl=1)
    o.rect(x - 1, b - 2, x + w, b - 1, c(col) * 1.1, ny=-.3, gl=1)
    o.rect(x + w // 2 - 2, b - h - 1, x + w // 2 + 1, b - h, c(col) * 1.15, ny=-.7, gl=1)
    return w


def sack(o, x, b, w=20, h=20, col="#cbb68c"):
    """A tied sack of flour."""
    m = x + w / 2 - .5
    o.ball(m, b - h * .42, w / 2 - .3, h * .46, col, y1=b - 1)
    o.rect(x + 1, b - 5, x + w - 2, b - 1, col, ny=.3)
    o.poly([(m - 3, b - h + 4), (m - 5, b - h), (m - 1, b - h + 1), (m + 2, b - h - 1), (m + 5, b - h + 1), (m + 3, b - h + 4)], mix(col, "#ffffff", .18), ny=-.4)
    y, xx = np.mgrid[0:o.h, 0:o.w]
    s = o.a & (y < b) & (xx >= x) & (xx < x + w)
    o.tint(s, .84 + .30 * grain(o.w, o.h, x + 5, 2.4, 5))
    o.rect(m - 3, b - h + 4, m + 3, b - h + 5, "#8a5a2a")
    for s1 in (-1, 1):
        o.line([(m + s1 * 2, b - h + 7), (m + s1 * 4, b - h + 11)], c(col) * .66)
    k = "#8a5230"  # a wheat ear stamped on it
    o.line([(m, b - 3), (m, b - 11)], k)
    for i in range(3):
        for s1 in (-1, 1):
            o.line([(m + s1, b - 5 - i * 2), (m + s1 * 2, b - 6 - i * 2)], k)
    return w


def spices(o, x, b, w=25, h=21):
    """A little chest of spice drawers."""
    o.wood(x, b - h + 2, x + w - 1, b - 1, "#7a4a26", seed=x)
    o.rect(x - 1, b - h, x + w, b - h + 1, "#a87040", ny=-.5, gl=.3)
    cw, ch = (w - 1) // 3, (h - 3) // 3
    for i in range(3):
        for j in range(3):
            a, t = x + 1 + i * cw, b - h + 3 + j * ch
            o.rect(a, t, a + cw - 2, t + ch - 2, mix("#a4683a", "#c88a50", ((i * 5 + j * 3) % 4) / 5), gl=.2)
            o.rect(a, t, a + cw - 2, t, "#c8905a", ny=-.5)
            o.rect(a, t + ch - 2, a + cw - 2, t + ch - 2, "#5a3218", ny=.4)
            o.dot(a + (cw - 2) // 2, t + ch // 2 - 1, "#f0c860", gl=1)
            o.dot(a + (cw - 2) // 2 + 1, t + ch // 2 - 1, "#a87a28", gl=1)
    return w


def teapot(o, x, b, w=23, h=15, col="#54789a"):
    m = x + 11
    o.line([(m - 6, b - 9), (m - 10, b - 9), (m - 10, b - 5), (m - 7, b - 3)], c(col) * .9, gl=1)
    o.line([(m + 6, b - 4), (m + 9, b - 8), (m + 11, b - 10)], c(col), ny=-.3, gl=1, width=2)
    o.ball(m, b - 6, 7.5, 6, col, gl=1, y1=b - 1)
    o.ball(m, b - 12, 4, 1.8, c(col) * 1.15, gl=1)
    o.ball(m, b - 14, 1.2, 1.2, "#e8c060", gl=1)
    for dx, dy in ((-3, -6), (0, -5), (3, -6), (-1, -8), (2, -8)):
        o.dot(m + dx, b + dy, "#f0ece0", gl=1)
    o.dot(m, b - 6, "#e8c060", gl=1)
    return w


def lantern(o, x, b, lit, w=12, h=22):
    """A brass lantern; lit 0..1. Its flame is at (x + 5.5, b - 8)."""
    br = c("#a87a2a")
    m = x + w // 2 - 1
    o.line([(m - 2, b - h + 3), (m - 2, b - h), (m + 3, b - h), (m + 3, b - h + 3)], br * .8, gl=1)
    o.poly([(m - 1, b - h + 3), (m + 2, b - h + 3), (x + w - 1, b - h + 7), (x, b - h + 7)], br, ny=-.4, gl=1)
    o.line([(m - 1, b - h + 4), (x + 1, b - h + 6)], "#f0c868", ny=-.4, nx=-.3, gl=1)
    o.rect(x + 1, b - h + 8, x + w - 2, b - 4, mix("#2c2620", "#c8741e", lit), gl=.9, em=.62 * lit)
    if lit > 0:
        o.ball(m + .5, b - 9, 3.4, 4.6, "#f0a038", em=.75)
    o.rect(m - 1, b - 7, m + 2, b - 4, "#e8dcc0", em=.5 * lit)
    o.dot(m, b - 8, "#2a1c10")
    if lit > 0:
        o.ball(m + .5, b - 10, 1.3, 2.7, "#fff4c0", em=1)
    else:
        o.line([(x + 2, b - 6), (x + 5, b - 13)], "#7c8a8a", gl=1)
    for px in (x, x + 3, x + w - 4, x + w - 1):
        o.rect(px, b - h + 8, px, b - 4, br if px in (x, x + w - 1) else br * .62, gl=.8)
    o.rect(x - 1, b - 3, x + w, b - 1, br, gl=1)
    o.rect(x - 1, b - 3, x + w, b - 3, "#e8bc5a", ny=-.5, gl=1)
    o.rect(x, b - h + 7, x + w - 1, b - h + 7, "#e8bc5a", ny=-.5, gl=1)
    return w
