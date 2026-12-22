"""Out of the workshop's window: hills, fields, a windmill, a cottage and a tree, at each time of day."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from art.library import Light
from kit import TAU, ramp, vn

HOURS = {"night": 22.0, "dawn": 7.0, "day": 11.4, "dusk": 18.3}
SKY = {  # from the top down
    "dawn": ("4a4a8c", "8464a0", "d0809c", "f6a884", "ffdc9c"), "day": ("3c84d0", "5aa2e2", "86c2f0", "b6def6", "e0f2f4"),
    "dusk": ("3a2a68", "70387c", "c04c70", "f0743e", "ffc058"), "night": ("0a1030", "101a44", "1a2a5c", "263c72", "34508a")}
TINT = {"dawn": (1.0, .80, .74), "day": (1.0, 1.0, .96), "dusk": (.94, .60, .52), "night": (.22, .30, .56)}
HAZE = {"dawn": (.34, (236, 164, 150)), "day": (.30, (176, 212, 234)), "dusk": (.36, (214, 104, 92)), "night": (.34, (38, 58, 106))}
CLOUD = {"dawn": ((255, 214, 190), (222, 142, 158)), "day": ((255, 255, 255), (196, 220, 240)), "dusk": ((255, 172, 110), (176, 76, 110)), "night": ((58, 78, 128), (36, 52, 98))}
SUN = {"dawn": ((255, 236, 176), (255, 178, 120)), "day": ((255, 252, 222), (255, 240, 170)), "dusk": ((255, 226, 140), (255, 130, 70)), "night": ((236, 242, 255), (120, 150, 220))}
ORB = {"dawn": (.20, .56), "day": (.50, .13), "dusk": (.80, .50), "night": (.36, .20)}  # where the sun or moon is, across and down


def view(look, t, w=45, h=47):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    sky = ramp(" ".join(SKY[look]))
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    k = np.clip(Y / (h * .68), 0, 1) * 4
    i = np.minimum(k.astype(int), 3)
    a = sky[i] + (sky[i + 1] - sky[i]) * (k - i)[..., None]
    ox, oy = ORB[look][0] * w, ORB[look][1] * h
    core, halo = SUN[look]
    q = np.clip(1 - np.sqrt((X - ox) ** 2 + (Y - oy) ** 2) / (22 if look != "night" else 13), 0, 1)
    a = a + (q * q * (.75 if look != "night" else .5))[..., None] * (np.array(halo, float) - a * .3)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if look == "night":
        r = random.Random(3)
        for j in range(26):
            tw = .5 + .5 * math.sin(TAU * (t * 2 + r.random()))
            v = int(90 + 150 * tw * r.random())
            d.point((r.randint(0, w - 1), r.randint(0, 25)), fill=(v, v, min(255, v + 30)))
        d.ellipse((ox - 4, oy - 4, ox + 4, oy + 4), fill=core)
        c = tuple(int(v) for v in a[int(oy) - 2, min(w - 1, int(ox) + 6)] * .8)
        d.ellipse((ox - 1.4, oy - 5, ox + 6, oy + 2.4), fill=c)
    else:
        d.ellipse((ox - 4, oy - 4, ox + 4, oy + 4), fill=core)
    top, low = CLOUD[look]
    for cx, cy, s in ((4, 9, 1.0), (30, 5, .7), (24, 18, .8)):  # clouds drift right round once a loop, the far ones as slowly as they can
        cx = (cx + t * (w + 26)) % (w + 26) - 13
        for px, py, r in ((-6, 1, 2.2), (-2, -1, 3.2), (3, 0, 2.8), (7, 1.4, 1.8)):
            r *= s
            d.ellipse((cx + px * s - r, cy + py * s - r + 1, cx + px * s + r, cy + py * s + r * .7 + 1), fill=low)
        for px, py, r in ((-6, 1, 2.0), (-2, -1, 3.0), (3, 0, 2.6), (7, 1.4, 1.6)):
            r *= s
            d.ellipse((cx + px * s - r, cy + py * s - r, cx + px * s + r - 1, cy + py * s + r * .2), fill=top)
    land = Image.new("RGBA", (w, h))
    g = ImageDraw.Draw(land)
    hk, hc = HAZE[look]
    tint = TINT[look]

    def col(c, haze=0.0):
        c = [int(c[j:j + 2], 16) * tint[n] for n, j in enumerate((0, 2, 4))] if isinstance(c, str) else c
        return tuple(int(v + (z - v) * haze) for v, z in zip(c, hc)) + (255,)

    def hill(y0, amp, f, ph, cols, haze, tex=0.0):
        for x in range(w):
            y = y0 - amp * math.sin(x * f + ph) - amp * .4 * math.sin(x * f * 2.3 + ph * 2)
            for yy in range(int(y), h):
                v = (yy - y) / 9 + (vn(x * .4, yy * .8, 3) - .5) * tex
                g.point((x, yy), fill=col(cols[0 if yy - y < 1 else 1 if v < .4 else 2 if v < 1.0 else 3], haze))
    for x in range(w):  # mountains
        y = 25 - 7 * abs(math.sin(x * .11 + .4)) - 3 * abs(math.sin(x * .27 + 1)) - vn(x * .6, 0.0, 2) * 2
        for yy in range(int(y), h):
            g.point((x, yy), fill=col("f0f0f8" if yy < 18 and yy - y < 2 + (x % 3) else "6c86a8" if (x + yy) % 9 < 5 else "5c769c", hk + .34))
    hill(28, 2.4, .13, 1.0, ("8cc070", "6aa45c", "5a9452", "4c844a"), hk + .12, .8)
    for x0, y0, c in ((25, 29, "e0c060"), (32, 28, "c8a848"), (39, 30, "a4c060")):  # strip fields
        for j in range(4):
            g.line((x0 - j, y0 + j, x0 + 5 - j, y0 + j), fill=col(c if j % 2 else "b89840", hk * .8))
    hill(33, 2.2, .10, 3.4, ("a8d868", "78b450", "5c9a42", "4a8238"), hk * .5, .9)
    # the windmill on its rise
    mx, my = 11, 32
    for j in range(15):
        ww = 2.4 + j * .16
        for x in range(int(mx - ww), int(mx + ww) + 1):
            u = (x - mx) / ww
            g.point((x, my - 14 + j), fill=col("f4e6cc" if u < -.3 else "d8c4a4" if u < .4 else "a48c74", hk * .25))
    g.polygon([(mx - 4, my - 14), (mx, my - 19), (mx + 4, my - 14)], fill=col("a84838", hk * .25))
    g.line((mx - 4, my - 14, mx - 1, my - 18), fill=col("d87050", hk * .25))
    lamp = look in ("night", "dusk")
    g.rectangle((mx, my - 9, mx + 1, my - 8), fill=(255, 210, 110, 255) if lamp else col("4a3a3a"))
    g.rectangle((mx - 1, my - 2, mx + 1, my + 1), fill=col("5a3424"))
    for q in range(4):  # its sails, cloth on a lattice
        b = TAU * (t + q / 4) + .5
        ca, sa = math.cos(b), math.sin(b)
        for j in range(2, 12):
            g.point((mx + ca * j - .5, my - 14 + sa * j), fill=col("5a4030"))
            if j > 3:
                for m in (1, 2):
                    g.point((mx + ca * j - sa * m - .5, my - 14 + sa * j + ca * m), fill=col("fff6e0" if (j + m) % 3 else "cdb898"))
    # a cottage, its chimney smoking
    hx, hy = 28, 33
    g.rectangle((hx - 4, hy - 4, hx + 4, hy + 1), fill=col("ecd8b4")); g.rectangle((hx + 2, hy - 4, hx + 4, hy + 1), fill=col("c4a884"))
    g.polygon([(hx - 6, hy - 4), (hx - 3, hy - 8), (hx + 3, hy - 8), (hx + 6, hy - 4)], fill=col("b8503c")); g.line((hx - 3, hy - 8, hx + 3, hy - 8), fill=col("e07c58"))
    g.rectangle((hx + 2, hy - 10, hx + 3, hy - 7), fill=col("8c7468"))
    g.rectangle((hx - 3, hy - 2, hx - 2, hy - 1), fill=(255, 214, 120, 255) if lamp or look == "dawn" else col("58688c")); g.rectangle((hx, hy - 2, hx + 1, hy + 1), fill=col("6a3c28"))
    for j in range(5):
        p = (t * 2 + j / 5) % 1
        r = .6 + p * 1.6
        g.ellipse((hx + 2.5 + p * 5 - r, hy - 11 - p * 9 - r, hx + 2.5 + p * 5 + r, hy - 11 - p * 9 + r), fill=col("dcdce4", hk) [:3] + (int(150 * (1 - p)),))
    hill(39, 1.8, .15, .6, ("b8e070", "80bc50", "609c40", "447a32"), 0, 1.1)
    for j in range(16):  # a path down from the mill
        x = 14 + j * .9 + 2.4 * math.sin(j * .5)
        g.line((x, 33 + j, x + .6 + j * .2, 33 + j), fill=col("d8bc88" if j % 3 else "b89868"))
    tx, ty = 38, 42  # the tree, stirring
    sw = .8 * math.sin(TAU * t)
    g.line((tx, ty, tx, ty - 12), fill=col("6a4430"), width=2); g.line((tx - 1, ty, tx - 1, ty - 10), fill=col("8c6040"))
    g.line((tx, ty - 9, tx - 4 + sw, ty - 14), fill=col("6a4430"))
    r = random.Random(9)
    pts = sorted(((r.random() * TAU, math.sqrt(r.random())) for _ in range(70)), key=lambda p: math.sin(p[0]) * p[1])
    for b, q in pts:
        x, y = tx - 1 + math.cos(b) * q * 8 + sw, ty - 17 + math.sin(b) * q * 7
        v = .55 - .45 * math.sin(b) * q - .25 * math.cos(b) * q + r.uniform(-.14, .14)
        g.ellipse((x - 1.4, y - 1, x + 1.4, y + 1), fill=col(("28502c", "3a6c34", "54903e", "78b44a", "a8d85c")[max(0, min(4, int(v * 5)))]))
    r = random.Random(2)
    for j in range(46):  # grass and flowers by the wall
        x, y = r.uniform(0, w), r.uniform(41, 47)
        lean = sw * .8 if r.random() < .5 else 0
        g.line((x, y, x + lean, y - r.uniform(1.5, 4)), fill=col(r.choice(("3a6c30", "4c8438", "7cb44a"))))
        if r.random() < .3:
            g.point((x + lean, y - 4), fill=col(r.choice(("ffffff", "ff9cb8", "ffe070", "d8a0f0"))))
    im.paste(land.convert("RGB"), (0, 0), land.getchannel("A"))
    d = ImageDraw.Draw(im)
    if look == "day" or look == "dawn":  # birds
        for j in range(3):
            x, y = (t * 40 + 6 * j) % 60 - 8, 13 + 2 * j + math.sin(TAU * t * 2 + j)
            f = 1 if math.sin(TAU * (t * 8 + j * .3)) > 0 else 0
            d.point([(x - 1, y - f), (x, y), (x + 1, y - f)], fill=(52, 60, 84))
    a = np.asarray(im).astype(float)
    for x0, n in ((7, 9), (9, 5), (30, 8)):  # the sky's shine on the glass
        for j in range(n):
            a[3 + j, max(0, x0 - j // 2)] += (np.array((255, 255, 255)) - a[3 + j, max(0, x0 - j // 2)]) * .28
    return a
