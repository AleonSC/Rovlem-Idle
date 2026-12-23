"""Art for the title screen's wall and light (mockup). Run from the repo's root: python3 mockups/menu-bricks/make.py

Every picture is a stack UI Toolkit can draw with plain alpha: the wall in the dark, then for each ray the same wall lit, with the
ray's shape as its alpha. Fading a ray's opacity lights the stones themselves. A last faint layer goes over the adventurer."""
import base64
import io
import json
import math
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = "Assets/Resources/Art/"
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], float) + .5) / 16
LOOKS = {  # the light, the dark, what's outside the window (top, bottom), how far the light leans per row
    "night": dict(sun=(128, 162, 238), amb=(.34, .39, .58), sky=((28, 40, 92), (72, 104, 176)), lean=.50, power=.80),
    "dawn": dict(sun=(255, 188, 146), amb=(.50, .43, .47), sky=((120, 110, 176), (255, 190, 150)), lean=.80, power=.92),
    "day": dict(sun=(255, 226, 164), amb=(.50, .46, .44), sky=((132, 186, 222), (236, 238, 214)), lean=.58, power=1.0),
    "dusk": dict(sun=(255, 146, 74), amb=(.48, .38, .42), sky=((150, 70, 110), (255, 160, 80)), lean=.80, power=1.0),
}


def rnd(*k):
    """0..1 from whole numbers."""
    h = 2166136261
    for v in k:
        h = ((h ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
        h ^= h >> 13
    return (h * 2654435761 & 0xffffffff) / 2 ** 32


def noise(h, w, cell, seed):
    """Smooth value noise, 0..1."""
    gy, gx = h // cell + 3, w // cell + 3
    g = np.array([[rnd(seed, y, x) for x in range(gx)] for y in range(gy)])
    yy, xx = np.mgrid[0:h, 0:w] / cell
    y0, x0 = yy.astype(int), xx.astype(int)
    fy, fx = yy - y0, xx - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return (g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx) * fy


def bay(h, w):
    return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]


class Wall:
    """Courses of stones: colour (alb) and how each pixel faces the light from the upper right (rel, -1..1)."""

    def __init__(self, w, h, kind, seed):
        self.w, self.h = w, h
        brick = kind == "brick"
        self.cols = [(98, 66, 50), (86, 58, 45), (110, 74, 55), (92, 60, 50), (78, 54, 44), (118, 84, 62)] if brick else \
            [(112, 100, 92), (100, 90, 84), (122, 110, 99), (104, 92, 90), (92, 83, 79), (126, 112, 96)]
        self.alb = np.zeros((h, w, 3)) + ((34, 25, 21) if brick else (38, 32, 30))
        self.rel = np.zeros((h, w)) - .55
        y, c = -int(rnd(seed) * 4), 0
        while y < h:
            ch = 8 if brick else 11 + int(rnd(seed, c, 1) * 4)
            x = -int(rnd(seed, c, 2) * 6) - (8 if c % 2 else 0)
            i = 0
            while x < w:
                if brick:
                    r = rnd(seed, c, i, 3)
                    bw = 16 if r < .74 else 9 if r < .88 else 15
                else:
                    bw = 15 + int(rnd(seed, c, i, 3) * 17)
                self.stone(x, y, bw - 1, ch - 1, brick, (seed, c, i))
                x += bw
                i += 1
            y += ch
            c += 1
        big, mid = noise(h, w, 46, seed + 5), noise(h, w, 17, seed + 6)
        self.alb *= (.80 + .30 * big + .14 * mid)[..., None]  # weather: no two patches of wall alike

    def stone(self, x0, y0, bw, bh, brick, key):
        r = lambda n: rnd(*key, n)
        col = np.array(self.cols[int(r(10) * len(self.cols))], float) * (.90 + .20 * r(11))
        out = r(12)  # some sit proud of the wall, some have sunk in
        set_ = .10 if out > .93 else -.16 if out < .06 else 0
        col *= 1 + set_ * 1.4
        chip = int(r(13) * 14)  # a corner gone, on some
        crack = r(14) < (.09 if brick else .16)
        cx, lean = 3 + r(15) * max(1, bw - 6), r(16) - .5
        for v in range(bh):
            if crack:
                cx += lean + (rnd(*key, 17, v) - .5) * 2.2
            for u in range(bw):
                x, y = x0 + u, y0 + v
                if not (0 <= x < self.w and 0 <= y < self.h):
                    continue
                du, dv = min(u, bw - 1 - u), min(v, bh - 1 - v)
                if du == 0 and dv == 0 and (not brick or r(20 + (u > 0) + 2 * (v > 0)) < .55):
                    continue  # a worn corner: the joint shows
                if chip < 4 and (u if chip & 1 else bw - 1 - u) + (v if chip & 2 else bh - 1 - v) < 3 + int(r(18) * 2):
                    if (u if chip & 1 else bw - 1 - u) + (v if chip & 2 else bh - 1 - v) < 2:
                        continue
                    self.alb[y, x], self.rel[y, x] = col * .74, -.25
                    continue
                g = rnd(*key, 30, u // 2, v)  # grain runs sideways
                p = rnd(*key, 31, u, v)
                k = 1 + (.07 if g > .72 else -.07 if g < .25 else 0)
                f = 0.0
                if v == 0:
                    f = .85
                elif u == bw - 1:
                    f = .55
                elif v == bh - 1:
                    f = -.70
                elif u == 0:
                    f = -.38
                elif p < .028:  # a pit, and the lip that catches the light under it
                    f = -.65
                elif rnd(*key, 31, u + 1, v - 1) < .028:
                    f = .45
                elif not brick:
                    f = .16 * (1 - 2 * v / bh)  # rough stones bulge
                if crack and abs(u - cx) < .7 and 0 < v:
                    k, f = .55, -.8
                self.alb[y, x], self.rel[y, x] = col * k, f + set_

    def moss(self, amount, seed, low):
        """Green in the joints and on the ledges, thicker towards the bottom row `low`."""
        n = noise(self.h, self.w, 13, seed) * .65 + noise(self.h, self.w, 5, seed + 1) * .35
        for y in range(self.h):
            up = max(0.0, (y - low * .45) / (low * .55))
            for x in range(self.w):
                t = n[y, x] + .20 * up * up + (.10 if self.rel[y, x] <= -.5 else .03 if self.rel[y, x] > .5 else -.05)
                if t > 1.0 - amount:
                    g = rnd(seed, x, y, 7)
                    self.alb[y, x] = (62, 74, 38) if g > .6 else (48, 60, 34) if g > .2 else (78, 88, 44)
                    self.rel[y, x] = .25 if g > .6 else -.1


def lit(alb, rel, light, strength):
    """Stones under a light: faces towards it shine, the others stay dim."""
    return alb * np.asarray(light) * (np.clip(1 + rel * strength, .1, 2.2))[..., None]


def rgba(rgb, a=None):
    a = np.full(rgb.shape[:2], 255.0) if a is None else a * 255
    return Image.fromarray(np.dstack([rgb, a]).clip(0, 255).astype(np.uint8), "RGBA")


def levels(m, n=9):
    """Alpha in n steps with an ordered dither between them, like the game's other rays."""
    h, w = m.shape
    return np.clip(np.floor(m * n + bay(h, w) * .96), 0, n) / n


def haze(m, sun):
    """The ray that passes in front of the adventurer: thin and undithered, so it doesn't speckle them."""
    h, w = m.shape
    return rgba(np.zeros((h, w, 3)) + sun, np.floor(np.clip(m, 0, 1) * 6 + .5) / 6 * .20)


def shade_corners(w, h, cx, cy, amount):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot((xx - cx) / w * 1.25, (yy - cy) / h)
    return 1 - amount * np.clip((d - .18) / .62, 0, 1) ** 1.2


# ------------------------------------------------------------------------------------------------ A: bricks, light from out of sight

def bricks(w, h, look, hero, tall=False):
    L = LOOKS[look]
    wall = Wall(w, h, "brick", 11)
    wall.moss(.17, 40, h)
    sun = np.array(L["sun"], float)
    corner = shade_corners(w, h, hero[0], h * .5, .55)[..., None]
    dark = lit(wall.alb, wall.rel, np.array(L["amb"]) * .74, .55) * corner
    layers = [("base", rgba(dark))]
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    lean = L["lean"]
    s = w / 267 if not tall else .9
    # where each ray's middle crosses the row of the adventurer's chest, half its width, its strength
    rays = [(-62, 9, .72), (-8, 19, 1.0), (47, 7, .62), (84, 14, .85)]
    chest, front = h * .55, np.zeros((h, w))
    for i, (off, half, power) in enumerate(rays):
        mid = hero[0] + off * s + (chest - yy) * lean * (1 + off * -.0016)
        spread = half * s * (.72 + .55 * yy / h)
        u = (xx - mid) / spread
        soft = .10 + .42 * yy / h  # sharp near the opening, softer further down
        edge = np.clip((1 - np.abs(u)) / soft, 0, 1)
        edge = edge * edge * (3 - 2 * edge)
        bars = .80 + .20 * np.sin(u * 5.2 + i * 2.1) * np.cos(u * 11 + i)  # lighter and darker threads along it
        far = np.clip(1.06 - .80 * (yy / h) ** 1.25, 0, 1)
        around = np.clip(1 - np.abs(u) / 2.6, 0, 1) ** 2 * .22
        m = np.maximum(edge * bars, around) * far * power * L["power"]
        air = sun * .20  # dust in the ray, over the stones
        stones = lit(wall.alb, wall.rel, sun / 255 * 1.28, .62)
        layers.append(("ray%d" % i, rgba(stones + air, levels(np.clip(m, 0, 1) * .92))))
        if i in (1,):
            front = np.maximum(front, m)
    layers.append(("front", haze(front, sun)))
    return layers


# ------------------------------------------------------------------------------------------------ B: the keep's hall, light through its windows

def window(w, h, x, top, ww, wh):
    """(opening, glass, lead): a tall window with a pointed arch."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    r = ww * .95
    cy = top + r * .82
    a = np.hypot(xx - (x + ww / 2 - r), yy - cy) <= r
    b = np.hypot(xx - (x - ww / 2 + r), yy - cy) <= r
    head = a & b & (yy <= cy)
    body = (np.abs(xx - x) <= ww / 2) & (yy > cy) & (yy < top + wh)
    return head | body


def grow(m, n):
    for _ in range(n):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


def hall(w, h, look, hero, tall=False):
    L = LOOKS[look]
    fl = hero[1] - 9  # where the wall meets the floor; the adventurer stands a little in front
    wall = Wall(w, h, "stone", 23)
    wall.moss(.15, 60, fl)
    alb, rel = wall.alb.copy(), wall.rel.copy()
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    sun, lean = np.array(L["sun"], float), L["lean"]
    ww, wh, top = (27, 74, 20) if not tall else (21, 62, 62)
    xs = [hero[0] - 82, hero[0] + 82] if not tall else [hero[0] - 74, hero[0] + 74]
    glow = np.zeros((h, w))
    glass = np.zeros((h, w), bool)
    panes = []
    for n, x in enumerate(xs):
        open_ = window(w, h, x, top, ww, wh)
        ring, reveal = grow(open_, 6), grow(open_, 2)
        frame = ring & ~reveal & (yy < top + wh + 1)
        ang = np.arctan2(yy - (top + ww * .8), (xx - x)) * 7 / math.pi
        joint = np.where(yy < top + ww * .8, np.abs(ang - np.round(ang)) < .10, (yy - top).astype(int) % 9 == 0)
        base = np.array((134, 121, 106), float)
        alb[frame] = base * .97
        rel[frame] = .15
        edge = frame & ~grow(open_, 5)
        rel[edge], rel[frame & grow(open_, 3)] = .55, -.35
        alb[frame & joint], rel[frame & joint] = (52, 44, 40), -.6
        inner = reveal & ~open_
        alb[inner], rel[inner] = (70, 60, 54), np.where(xx[inner] < x, .8, -.6)
        sill = (np.abs(xx - x) <= ww / 2 + 8) & (yy >= top + wh) & (yy < top + wh + 5)
        alb[sill], rel[sill] = base * 1.04, .1
        s0 = sill & (yy < top + wh + 1)
        rel[s0] = 1.0
        under = (np.abs(xx - x) <= ww / 2 + 8) & (yy >= top + wh + 5) & (yy < top + wh + 7)
        alb[under] *= .5
        u, v = xx - x, yy - top
        q = 13 if not tall else 10
        thin = open_ & (((u + v) % q < 1) | ((u - v) % q < 1))
        thick = open_ & ((np.abs(u) < 1.1) | (np.abs(v - wh * .52) < 1))
        lead = thin | thick
        glass |= open_
        panes.append((open_, lead, thick))
        glow = np.maximum(glow, np.clip(1 - np.hypot((xx - x) / (ww * 1.7), (yy - top - wh * .5) / (wh * .95)), 0, 1))

    # the floor: flagstones running back to the wall
    floor = yy >= fl
    depth = (yy - fl + 2.0) / (h - fl)
    row_edge = [0, .13, .32, .60, 1.05]
    f_alb, f_rel = np.zeros((h, w, 3)), np.zeros((h, w))
    for r in range(4):
        band = floor & (depth >= row_edge[r]) & (depth < row_edge[r + 1])
        z = 1 / (.55 + depth)  # further away is narrower
        col = (xx - hero[0]) * z / 32 + (r % 2) * .5 + 40
        i = np.floor(col).astype(int)
        tone = np.array([[rnd(77, r, q) for q in range(90)]])[0][np.clip(i, 0, 89)]
        c = np.array((104, 92, 83), float)[None, None] * (.84 + .30 * tone)[..., None]
        gap = i != np.roll(i, 1, 1)
        f_alb[band], f_rel[band] = c[band], .0
        f_alb[band & gap], f_rel[band & gap] = (40, 33, 30), -.5
        first = band & ~np.roll(band, 1, 0)
        f_alb[first], f_rel[first] = (44, 36, 32), -.4
        second = np.roll(first, 1, 0) & band & ~gap
        f_rel[second] = .5
    gr = np.array([[rnd(5, y, x // 2) for x in range(w)] for y in range(h)])
    f_alb *= (1 + np.where(gr > .82, .09, np.where(gr < .14, -.10, 0)))[..., None]
    alb[floor], rel[floor] = f_alb[floor], f_rel[floor]
    foot = (yy >= fl - 5) & (yy < fl)  # a plinth along the wall's foot
    alb[foot], rel[foot] = np.array((92, 80, 72), float), 0
    rel[(yy >= fl - 5) & (yy < fl - 4)] = .9
    seam = foot & (((xx + 7) % 34) < 1)
    alb[seam], rel[seam] = (44, 36, 32), -.5
    amb = np.array(L["amb"])
    corner = shade_corners(w, h, hero[0], h * .50, .50)
    near = np.where(floor, 1 - .25 * np.clip((yy - fl) / (h - fl), 0, 1), 1 - .22 * np.clip(1 - (fl - yy) / 14, 0, 1) - .28 * np.clip(1 - yy / 16, 0, 1))
    dark = lit(alb, rel, amb * .86, .55) * (corner * near)[..., None]
    halo = levels(glow ** 1.4 * .55, 7)  # daylight spilling round each window
    dark = dark * (1 + halo[..., None] * sun / 255 * 1.1)
    sky = np.array(L["sky"][0], float) + (np.array(L["sky"][1], float) - np.array(L["sky"][0], float)) * np.clip((yy - top) / wh + (bay(h, w) - .5) * .25, 0, 1)[..., None]
    for open_, lead, thick in panes:
        dark[open_] = sky[open_]
        dark[lead] = sky[lead] * .34
        dark[thick] = (40, 32, 32)
    layers = [("base", rgba(dark))]

    # each window's light: every bit of the glass sends a ray to its own spot on the floor (the top of the window lands
    # nearest to us), and the air it crosses glows
    front = np.zeros((h, w))
    stones = lit(alb, rel, sun / 255 * 1.22, .62)
    far, near_ = fl + 4, h - (5 if not tall else 6)
    for n, (open_, lead, thick) in enumerate(panes):
        x, wide = xs[n], 1.5
        px = x - lean * (fl - top - wh) - 8  # the patch's far edge
        slant = lean * wh * .62
        clear = open_ & ~lead
        gy, gx = np.nonzero(clear)
        gx, gy = np.repeat(gx, 4) + np.tile([-.25, .25, -.25, .25], len(gx)), np.repeat(gy, 4) + np.tile([-.25, -.25, .25, .25], len(gy))
        u, v = gx - x, 1 - (gy - top) / wh
        ex, ey = px + u * wide - v * slant, far + v * (near_ - far)
        vol = np.zeros(h * w)
        steps = 150
        for i in range(steps):
            t = (i + .5) / steps
            X, Y = np.round(gx + (ex - gx) * t).astype(int), np.round(gy + (ey - gy) * t).astype(int)
            ok = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
            vol += np.bincount(Y[ok] * w + X[ok], minlength=h * w) * (1 - .45 * t)
        vol = vol.reshape(h, w)
        p = np.pad(vol, 1, "edge")
        vol = (p[1:-1, :-2] + 2 * p[1:-1, 1:-1] + p[1:-1, 2:] + p[:-2, 1:-1] + p[2:, 1:-1]) / 6
        vol /= np.percentile(vol[vol > 0], 97)
        beam = np.clip(vol, 0, 1) ** .75 * .86
        beam[open_] *= .2
        v = (yy - far) / (near_ - far)  # the patch: the window's own shape, leads and all
        sx, sy = np.round((xx - px + v * slant) / wide + x).astype(int), np.round(top + (1 - v) * wh).astype(int)
        inside = (v >= 0) & (v <= 1) & (sx >= 0) & (sx < w)
        pool = np.zeros((h, w))
        pool[inside] = np.where(clear, 1.0, np.where(open_, .45, 0))[np.clip(sy, 0, h - 1), np.clip(sx, 0, w - 1)][inside]
        m = np.where(floor, np.maximum(beam * .55, pool), beam) * L["power"]
        air = sun * .22
        layers.append(("ray%d" % n, rgba(stones + np.where(floor, .10, 1)[..., None] * air, levels(np.clip(m, 0, 1) * .92))))
        if n == 1:
            front = beam * L["power"]
    layers.append(("front", haze(front, sun)))
    return layers


# ------------------------------------------------------------------------------------------------

def uri(im, fmt="WEBP"):
    b = io.BytesIO()
    im.save(b, fmt, **({"lossless": True, "quality": 90, "method": 6} if fmt == "WEBP" else {}))
    return "data:image/%s;base64,%s" % (fmt.lower(), base64.b64encode(b.getvalue()).decode())


# 5 px each at 1080p: half a pixel of the living places, a quarter of the adventurer's
SIZES = {"wide": dict(w=384, h=216, hero=(266, 186), tall=False), "tall": dict(w=192, h=233, hero=(96, 198), tall=True)}


def picture(key):
    name, size, look = key
    o = SIZES[size]
    return "%s_%s_%s" % key, [[k, uri(im)] for k, im in {"a": bricks, "b": hall}[name](o["w"], o["h"], look, o["hero"], o["tall"])]


def main():
    out = {}
    with ProcessPoolExecutor() as pool:
        out.update(pool.map(picture, [(name, size, look) for size in SIZES for name in "ab" for look in LOOKS]))
    art = {"tile": "Ui/tile_keep_wall", "hero": "Characters/player", "trash": "Ui/icon_trash", "gear": "Skills/settings", "plank": "Ui/plank_wood", "plank_s": "Ui/plank_wood_small",
           "face": "Ui/ribbon_face", "roll": "Ui/ribbon_roll", "fade": "Ui/fade_top", "p2": "Outfits/hooded/Characters/player", "p3": "Outfits/ranger/Characters/player_bow", "p4": "Outfits/knight/Characters/player_axe"}
    out["art"] = {k: uri(Image.open(A + p + ".png").convert("RGBA"), "PNG") for k, p in art.items() if os.path.exists(A + p + ".png")}
    # today's wall as the game shows it: tinted in linear light, which makes it nearly black
    t, tint = np.asarray(Image.open(A + "Ui/tile_keep_wall.png").convert("RGB")) / 255.0, np.array((58, 51, 48)) / 255
    out["art"]["tinted"] = uri(rgba((t ** 2.2 * tint ** 2.2) ** (1 / 2.2) * 255), "PNG")
    roll = np.asarray(Image.open(A + "Ui/ribbon_roll.png").convert("RGBA")).astype(float)
    out["art"]["gold_roll"] = uri(rgba(roll[..., :3] * np.array((243, 205, 117)) / 255, roll[..., 3] / 255), "PNG")
    out["art"].update({"glyph%d" % i: uri(Image.open(A + "Ui/title_glyph_%d.png" % i).convert("RGBA"), "PNG") for i in range(7)})
    with open(os.path.join(HERE, "assets.js"), "w") as fh:
        fh.write("const D=%s;\n" % json.dumps(out))
    print(sorted(out["art"]), os.path.getsize(os.path.join(HERE, "assets.js")) // 1024, "KB")


if __name__ == "__main__":
    main()
