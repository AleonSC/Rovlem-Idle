"""Mockup: ore veins in the mine wall, rough rock, lanterns, a pulsing fallen star and restyled rock nodes.
Not wired into the game. Run: python3 Mockups/mining_veins/mockup.py (needs Pillow)."""
import sys, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from PIL import Image, ImageDraw
import anim, artgen
from artgen import hexc, shade


import math
def rough_wall(w=128, h=48, seed=8):
    """Rough-hewn tunnel: lumpy natural rock instead of blocks; same props, lanterns and floor."""
    img = Image.new("RGBA", (w, h))
    px = img.load()
    rnd = random.Random(seed)
    # periodic value noise (tiles in x)
    def grid(n, m):
        return [[rnd.random() for _ in range(n)] for _ in range(m)]
    layers = [(grid(8, 5), 8, 5, .6), (grid(16, 9), 16, 9, .3), (grid(32, 17), 32, 17, .1)]
    def noise(x, y):
        v = 0
        for g, n, m, a in layers:
            fx, fy = x / w * n, y / h * (m - 1)
            x0, y0 = int(fx) % n, min(int(fy), m - 2)
            tx, ty = fx - int(fx), fy - int(fy)
            tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
            x1 = (x0 + 1) % n
            top = g[y0][x0] * (1 - tx) + g[y0][x1] * tx
            bot = g[y0 + 1][x0] * (1 - tx) + g[y0 + 1][x1] * tx
            v += a * (top * (1 - ty) + bot * ty)
        return v
    shades = [hexc(c) for c in ("#191614", "#201c1a", "#272220", "#2f2926", "#37302c")]
    N = [[noise(x, y) for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            v = N[y][x]
            k = max(0, min(4, int((v - .2) / .6 * 5)))
            if y < 10: k = max(0, k - 1)           # darker up by the ceiling
            c = shades[k]
            if y > 0 and N[y][x] - N[y - 1][x] > .025: c = shade(c, 1.18)   # lit upper faces
            if y < h - 1 and N[y + 1][x] - N[y][x] > .03: c = shade(c, .75)   # shadowed undersides
            px[x, y] = c
    d = ImageDraw.Draw(img)
    for _ in range(9):                             # cracks
        x, y = rnd.randrange(w), rnd.randint(9, h - 14)
        for _ in range(rnd.randint(4, 9)):
            px[x % w, y] = hexc("#1b1716")
            x += rnd.choice((-1, 1)); y += rnd.choice((0, 1, 1))
            if y > h - 10: break
    for _ in range(40):                            # grit
        x, y = rnd.randrange(w), rnd.randint(8, h - 10)
        px[x, y] = shade(px[x, y], 1.25)
    for p in (20, 84):
        d.rectangle([p, 6, p + 3, h - 8], fill=hexc("#3e2a19"))
        d.line([(p, 6), (p, h - 8)], fill=hexc("#5a3d24"))
        d.line([(p + 3, 6), (p + 3, h - 8)], fill=hexc("#2a1c11"))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 4, w, 6], fill=hexc("#36251a"))
    d.line([(0, 6), (w, 6)], fill=hexc("#22170f"))
    d.rectangle([0, 0, w, 3], fill=hexc("#121010"))
    d.rectangle([0, h - 8, w, h], fill=hexc("#2a2522"))
    d.rectangle([0, h - 8, w, h - 7], fill=hexc("#3d3631"))
    for x in range(0, w, 4):
        d.point((x + (x * 3) % 4, h - 5 + (x % 3)), fill=hexc("#4a433e"))
    return img

from PIL import ImageFilter
def add_light(img, cx, cy, r, col, strength, ry=1.0, steps=5):
    """Additive light with stepped falloff (pixel-art bands); wraps horizontally so tiles still match."""
    px = img.load(); w, h = img.size
    for y in range(max(0, int(cy - r * ry) - 1), min(h, int(cy + r * ry) + 2)):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            d = math.hypot(x - cx, (y - cy) / ry) / r
            if d >= 1: continue
            a = strength * math.ceil((1 - d) ** 2 * steps) / steps
            o = px[x % w, y]
            px[x % w, y] = (min(255, int(o[0] + col[0] * a)), min(255, int(o[1] + col[1] * a)), min(255, int(o[2] + col[2] * a)), 255)

def lanterns(img):
    """Iron-framed lanterns hung from a bracket on each prop, lighting the wall, the prop and the floor."""
    w, h = img.size
    d = ImageDraw.Draw(img)
    iron, iron_hi = hexc("#1e1a18"), hexc("#4a423c")
    warm = (255, 170, 80)
    for p in (20, 84):
        fx, fy = p + 9, 15                                # flame
        add_light(img, fx, fy, 30, warm, .20, .75)        # wide wash
        add_light(img, fx, fy, 14, warm, .22, .9)
        add_light(img, fx, h - 7, 16, warm, .18, .25)     # pool on the floor
        add_light(img, p + 1, 22, 6, warm, .25, 3)        # lit face of the prop
        d = ImageDraw.Draw(img)
        d.line([(p + 3, 8), (p + 9, 8)], fill=iron)       # bracket
        d.point((p + 9, 8), fill=iron_hi)
        d.line([(p + 4, 9), (p + 5, 8)], fill=iron)
        d.point((p + 9, 9), fill=iron)                    # hook
        d.line([(p + 7, 10), (p + 11, 10)], fill=iron)    # cap
        d.line([(p + 8, 9), (p + 10, 9)], fill=iron)
        d.point((p + 8, 10), fill=iron_hi)
        d.rectangle([p + 7, 11, p + 11, 17], fill=hexc("#e8963a"))   # glass
        d.rectangle([p + 8, 12, p + 10, 16], fill=hexc("#ffc45a"))
        d.line([(p + 9, 13), (p + 9, 16)], fill=hexc("#fff0b0"))     # flame
        d.point((p + 9, 12), fill=hexc("#ffd77a"))
        d.point((p + 9, 15), fill=hexc("#ffffff"))
        d.line([(p + 7, 11), (p + 7, 17)], fill=iron)     # frame bars
        d.line([(p + 11, 11), (p + 11, 17)], fill=iron)
        d.line([(p + 7, 18), (p + 11, 18)], fill=iron)    # base
        d.point((p + 9, 19), fill=iron)
    return img

def luminesce(img, mask, col, node=None, k=1.0):
    """Glow around every lit pixel (blurred mask, stepped), plus a strong halo on the node."""
    w, h = img.size
    L = Image.new("L", (w * 3, h))
    for (x, y) in mask:
        for j in range(3): L.putpixel((x + j * w, y), 255)
    px = img.load()
    for rad, st in ((1.5, .32), (5, .26)):
        b = L.filter(ImageFilter.GaussianBlur(rad)).crop((w, 0, 2 * w, h)).load()
        for y in range(h):
            for x in range(w):
                v = b[x, y] / 255
                if v < .02: continue
                a = k * st * math.ceil(min(1, v * 2.2) * 4) / 4
                o = px[x, y]
                px[x, y] = (min(255, int(o[0] + col[0] * a)), min(255, int(o[1] + col[1] * a)), min(255, int(o[2] + col[2] * a)), 255)
    if node: add_light(img, node[0], node[1], 22, col, .2 * k, .8)


def lum(c): return 0.3*c[0]+0.59*c[1]+0.11*c[2]

def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)

class Wall:
    def __init__(self, w=128, h=48, seed=3):
        self.w, self.h = w, h
        self.img = rough_wall(w, h)
        self.px = self.img.load()
        self.rnd = random.Random(seed)
    def ok(self, x, y):
        xx = x % self.w
        if y < 17 and (19 <= xx <= 31 or 83 <= xx <= 95): return False
        return 8 <= y <= self.h - 10 and not (19 <= xx <= 24 or 83 <= xx <= 88)
    def set(self, x, y, c):
        if self.ok(x, y): self.px[x % self.w, y] = c
    def tint(self, x, y, c, t):
        if self.ok(x, y): self.px[x % self.w, y] = mix(self.px[x % self.w, y], c, t)
    def stamp(self, mask, x, y, r):
        for dy in range(-int(r), int(r) + 1):
            for dx in range(-int(r), int(r) + 1):
                if dx * dx + dy * dy <= r * r + .3:
                    xx, yy = int(round(x + dx)) % self.w, int(round(y + dy))
                    if self.ok(xx, yy): mask.add((xx, yy))
    def vein(self, mask, x, y, ang, length, width, depth=0, branch=.05):
        rnd = self.rnd
        for i in range(int(length)):
            t = i / length
            self.stamp(mask, x, y, max(0.0, width * math.sin(math.pi * min(1, t * 1.1 + .05)) * (0.7 + 0.5 * rnd.random())))
            ang = max(-1.1, min(1.1, ang + rnd.uniform(-.45, .45)))
            x += math.cos(ang); y += math.sin(ang) * .8
            if y < 10: ang += .3
            if y > self.h - 14: ang -= .3
            if depth < 1 and rnd.random() < branch:
                self.vein(mask, x, y, ang + rnd.choice((-1, 1)) * rnd.uniform(.6, 1.2), length * rnd.uniform(.2, .35), width * .5, depth + 1)
    def paint(self, mask, colour_at, rim):
        for (x, y) in mask:
            c = colour_at(x, y)
            up, dn = (x, y - 1) in mask, (x, y + 1) in mask
            self.px[x, y] = shade(c, 1.35) if not up else shade(c, .85) if not dn else c
        for (x, y) in mask:
            if (x, y + 1) not in mask: self.set(x, y + 1, rim)
    def blob(self, cx, cy, n, spread, rmin=.8, rmax=1.8):
        m = set()
        for _ in range(n):
            self.stamp(m, cx + self.rnd.uniform(-spread, spread), cy + self.rnd.uniform(-spread * .6, spread * .6), self.rnd.uniform(rmin, rmax))
        return m

VEINS = ((0, 14, .4), (30, 30, -.3), (50, 22, .15), (70, 11, .35))

def copper(wl):
    """Native copper veins, mostly weathered: brown tarnish and green verdigris, bright metal only in patches,
    with green staining bleeding into the rock around them."""
    m = set()
    for sx, sy, a in VEINS: wl.vein(m, sx, sy, a, wl.rnd.randint(34, 46), wl.rnd.uniform(1.2, 1.6))
    cu, brown, green, pale = hexc("#d0844a"), hexc("#7a4a2c"), hexc("#3f8f6e"), hexc("#7cc4a0")
    seeds = [(wl.rnd.randrange(wl.w), wl.rnd.randrange(wl.h), wl.rnd.choice((cu, brown, brown, green, green, green))) for _ in range(26)]
    def at(x, y):
        best = min(seeds, key=lambda s: min(abs(s[0] - x), wl.w - abs(s[0] - x)) + abs(s[1] - y) * 1.5)
        return best[2]
    for (x, y) in m:                                     # verdigris halo
        for dx, dy in ((0, 1), (0, 2), (1, 1), (-1, 1), (0, -1)):
            if (x + dx, y + dy) not in m and wl.rnd.random() < .7: wl.tint(x + dx, y + dy, green, .45 if dy > 0 else .3)
    wl.paint(m, at, hexc("#2a201a"))
    for (x, y) in list(m):
        if at(x, y) == green and wl.rnd.random() < .12: wl.set(x, y, pale)   # chalky crust

def tin(wl):
    """Cassiterite: little blocky crystals packed together in clumps, not veins."""
    c, rim = hexc("#c9ccd2"), hexc("#3a3634")
    for cx, cy in ((6, 18), (36, 29), (52, 15), (70, 27), (104, 20), (118, 31)):
        n = wl.rnd.randint(5, 9)
        for _ in range(n):
            x, y = cx + wl.rnd.randint(-5, 5), cy + wl.rnd.randint(-3, 3)
            s = wl.rnd.choice((1, 1, 2))
            for dy in range(-s, s + 1):                  # tiny diamond crystal: lit top-left, dark bottom-right
                for dx in range(-s + abs(dy), s - abs(dy) + 1):
                    k = 1.4 if dx + dy < 0 else .65 if dx + dy > 0 else 1
                    wl.set(x + dx, y + dy, shade(c, k))
            wl.set(x + 1, y + s + 1, rim)
        for _ in range(4):
            wl.set(cx + wl.rnd.randint(-8, 8), cy + wl.rnd.randint(-5, 5), shade(c, .8))

def iron(wl):
    """Thin dark iron seams, but mostly the rock is stained rust-orange, running down the wall below them."""
    m = set()
    for sx, sy, a in VEINS[::2]: wl.vein(m, sx, sy + 2, a, wl.rnd.randint(28, 40), .7)
    rust, deep = hexc("#b5612a"), hexc("#7a3a1e")
    for (x, y) in list(m):                               # rust bleeding and dripping downward
        for dy in range(1, wl.rnd.randint(3, 6)):
            wl.tint(x, y + dy, rust, .5 - dy * .06)
            if wl.rnd.random() < .25: wl.tint(x + wl.rnd.choice((-1, 1)), y + dy, rust, .3)
        wl.tint(x, y - 1, rust, .35)
    for _ in range(6):                                   # soft stain washes, streaking down unevenly
        cx, cy = wl.rnd.randrange(wl.w), wl.rnd.randint(11, 24)
        rx = wl.rnd.randint(4, 8)
        for x in range(cx - rx, cx + rx + 1):
            edge = 1 - abs(x - cx) / (rx + 1)
            run = int(edge * wl.rnd.randint(6, 16))
            for y in range(cy - int(edge * 3), cy + run):
                fade = 1 - (y - cy) / max(1, run + 1) if y >= cy else .8
                wl.tint(x, y, rust, .42 * edge * fade + (.08 if (x * 3 + y) % 7 == 0 else 0))
    wl.paint(m, lambda x, y: hexc("#5a2c1c"), deep)

def coal(wl):
    """Coal lies in flat beds: long horizontal seams with shaly partings, running right across the wall."""
    beds = ((18, 3), (30, 4))
    for y0, th in beds:
        for x in range(wl.w):
            wav = int(round(math.sin(x * 2 * math.pi / wl.w * 2 + y0) * .8))
            t = int(round(th + 1.3 * math.sin(x * 2 * math.pi / wl.w * 3 + y0) + .6 * math.sin(x * .9 + y0)))
            for k in range(max(1, t)):
                c = hexc("#0b0a0a") if k else hexc("#3a3634")
                if k and (x + k * 3 + y0) % 17 == 0: c = hexc("#6a6662")   # glossy glint
                wl.set(x, y0 + wav + k, c)
            wl.set(x, y0 + wav - 1, hexc("#5a524c"))                     # shale parting above
            wl.set(x, y0 + wav + max(1, t), hexc("#1d1918"))
    for x in range(0, wl.w, 9):                          # cleat cracks across the beds
        wl.set(x + 2, beds[1][0] + 1, hexc("#3a3532"))

def gem_clumps(ore):
    def f(wl):
        """Rough gem: lumpy masses in the rock, mottled and dull, with only a few crystal faces catching light."""
        c = hexc(ore)
        for cx, cy in ((8, 26), (44, 28), (66, 20), (108, 25)):
            m = wl.blob(cx, cy, wl.rnd.randint(8, 12), 6, 1, 2.2)
            shades = (shade(c, .55), shade(c, .75), shade(c, .9), c)
            wl.paint(m, lambda x, y: shades[(x * 7 + y * 13 + (x * y) % 5) % 4], hexc("#1a1615"))
            for _ in range(3):                           # stubby crystal points sticking out
                x, y = cx + wl.rnd.randint(-5, 5), cy - 4 - wl.rnd.randint(0, 2)
                for t in range(wl.rnd.randint(1, 3)):
                    wl.set(x + (t if wl.rnd.random() < .3 else 0), y - t, shade(c, 1.4))
            for _ in range(5):
                wl.set(cx + wl.rnd.randint(-8, 8), cy + wl.rnd.randint(-6, 5), shade(c, .7))
    return f

def fantasy(ore):
    def f(wl):
        m = set()
        for sx, sy, a in VEINS: wl.vein(m, sx, sy, a, wl.rnd.randint(34, 46), wl.rnd.uniform(.9, 1.2))
        c = hexc(ore)
        wl.paint(m, lambda x, y: c, shade(c, .5))
    return f

STYLES = {"rock_copper": copper, "rock_tin": tin, "rock_iron": iron, "rock_coal": coal}

def wall_for(rock):
    wl = Wall()
    fn = STYLES.get(rock) or (gem_clumps(anim.ROCKS[rock]) if rock[5:] in artgen.GEMS else fantasy(anim.ROCKS[rock]))
    fn(wl)
    return wl.img

def scene(bg, rock):
    bg = lanterns(bg.copy())
    img = Image.new("RGBA", (256, 48))
    img.alpha_composite(bg, (0, 0)); img.alpha_composite(bg, (128, 0))
    pose = anim.player_clips("player", "iron", "mine")["mine"][3]
    tgt = anim.target_clips("mining", rock)["idle"][0]
    img.alpha_composite(pose, (8, 0)); img.alpha_composite(tgt, (8 + anim.TREE_OFFSET, 0))
    return img


def fallen_star(wl, cx=118, cy=23, pulse=1.0):
    """Impact: a lump of star metal in a shattered crater; cracks radiate out and the metal has seeped into them,
    thick near the node and thinning out, drifting downward as if carried by water. Cracks run on past the metal."""
    rnd = wl.rnd
    star, core, crack = hexc("#ffd27a"), hexc("#fffbe8"), hexc("#0e0c0b")
    for y in range(cy - 9, cy + 10):                     # crater: dark scorched ring, crushed lighter rim
        for x in range(cx - 13, cx + 14):
            d = math.hypot((x - cx) / 1.4, y - cy)
            if d < 7.5: wl.tint(x, y, hexc("#100d0c"), .75 * (1 - d / 7.5) + .25)
            elif d < 9 and rnd.random() < .75: wl.tint(x, y, hexc("#6a625b"), .55 if y < cy else .3)
    m, cracks = set(), []
    n = rnd.randint(6, 8)
    for i in range(n):
        ang = i / n * 2 * math.pi + rnd.uniform(-.25, .25)
        length = rnd.randint(16, 32) * (1.25 if math.sin(ang) > 0 else .9)   # longer downward
        x, y = cx + math.cos(ang) * 6, cy + math.sin(ang) * 4
        fill = rnd.uniform(.5, .8)                        # how far along the crack the metal reaches
        def walk(x, y, ang, length, w0, fill, depth):
            for k in range(int(length)):
                t = k / length
                ang += rnd.uniform(-.35, .35)
                ang += .06 * math.cos(ang)  * (1 if math.sin(ang) >= -.2 else 0)   # bend toward down
                x += math.cos(ang); y += math.sin(ang) * .8 + .12   # water carries it down
                if t < fill: wl.stamp(m, x, y, max(0, w0 * (1 - t / fill)))
                else: cracks.append((int(round(x)), int(round(y))))
                if depth < 1 and rnd.random() < .08:
                    walk(x, y, ang + rnd.choice((-1, 1)) * rnd.uniform(.5, 1), length * .4 * (1 - t), w0 * .5 * (1 - t), fill, 1)
            if fill >= 1 or rnd.random() < .4:            # little pool where it collected
                wl.stamp(m, x, y + 1, .9)
        walk(x, y, ang, length, rnd.uniform(.8, 1.1), fill, 0)
    for x, y in cracks: wl.set(x, y, crack)
    node = wl.blob(cx, cy, 12, 3.2, 1.8, 3.2)
    for (x, y) in node:                                   # dark seat around the node so it reads as a lump
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (1, 1), (-1, 1)):
            if ((x + dx) % wl.w, y + dy) not in node: wl.set(x + dx, y + dy, hexc("#2a1e10"))
    m |= node
    def at(x, y):
        d = math.hypot(x - cx, (y - cy) * 1.3)
        return core if d < 2 else shade(star, 1.1) if d < 3.5 else star if d < 5.5 else star if (x + y) % 3 else shade(star, .8)
    wl.paint(m, at, hexc("#6a4a20"))
    for _ in range(14):                                   # glints along the metal
        x, y = rnd.choice(list(m))
        wl.set(x, y, core)
    for (x, y) in m:                                      # the metal itself dims and brightens with the pulse
        wl.px[x, y] = mix(hexc("#7a5420"), wl.px[x, y], .45 + .55 * pulse)
    luminesce(wl.img, m, (255, 200, 110), (cx, cy), pulse)
    for i in range(7):                                    # drifting motes of light, rising slowly with the pulse
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(9, 20)
        mx, my = int(cx + math.cos(a) * r * 1.4), int(cy + math.sin(a) * r * .7 - (pulse * 3 + i) % 4)
        wl.set(mx, my, mix(hexc("#5a4a30"), hexc("#ffe9a8"), min(1, .3 + .7 * pulse)))


from artgen import render, STYLES
from art.core import Canvas

BASE = {"rock_copper": "#6d6762", "rock_tin": "#6d6762", "rock_iron": "#6d6762", "rock_coal": "#55504b",
        "rock_deep_coal": "#5a554f", "rock_duskite": "#4f4a55", "rock_starsteel": "#3f4650", "rock_starsteel_vein": "#3f4650",
        "rock_geode": "#6a6470", "rock_fallen_star": "#2a2530"}

class Px:
    """Pixel access to a node canvas, clipped to the rock body (1px in from its edge)."""
    def __init__(self, c, seed):
        self.c, self.p, self.n = c, c.img.load(), c.n
        self.rnd = random.Random(seed)
        self.body = {(x, y) for y in range(self.n) for x in range(self.n) if self.p[x, y][3] == 255}
    def inside(self, x, y):
        return all((x + dx, y + dy) in self.body for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
    def set(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if self.inside(x, y): self.p[x, y] = c
    def get(self, x, y): return self.p[int(x), int(y)]
    def tint(self, x, y, c, t):
        x, y = int(round(x)), int(round(y))
        if self.inside(x, y): self.p[x, y] = mix(self.p[x, y], c, t)
    def walk(self, x, y, ang, n, w=1, turn=.4, down=0.0):
        pts = []
        for i in range(n):
            pts.append((int(round(x)), int(round(y))))
            if w > 1 and i < n * .7: pts.append((int(round(x)), int(round(y)) + 1))
            ang += self.rnd.uniform(-turn, turn)
            x += math.cos(ang); y += math.sin(ang) + down
        return [p for p in pts if self.inside(*p)]

def rough_base(rock):
    rock = hexc(rock)
    def base(c):
        c.ellipse(0.06, 0.82, 0.94, 0.96, (0, 0, 0, 70))
        c.poly([(0.06, 0.88), (0.08, 0.66), (0.14, 0.50), (0.22, 0.38), (0.34, 0.27), (0.46, 0.22), (0.58, 0.18),
                (0.70, 0.24), (0.82, 0.32), (0.88, 0.46), (0.95, 0.60), (0.92, 0.88)], rock)
        c.poly([(0.06, 0.88), (0.22, 0.78), (0.40, 0.80), (0.62, 0.76), (0.80, 0.70), (0.92, 0.66), (0.92, 0.88)], shade(rock, 0.70))
        c.poly([(0.14, 0.50), (0.22, 0.38), (0.34, 0.27), (0.46, 0.22), (0.58, 0.18), (0.50, 0.30), (0.36, 0.36), (0.24, 0.48)], shade(rock, 1.22))
        px = Px(c, 5)
        for (x, y) in list(px.body):                  # mottling + grit: natural stone, not a smooth block
            r = px.rnd.random()
            if r < .06: px.p[x, y] = shade(px.p[x, y], .9)
            elif r < .09: px.p[x, y] = shade(px.p[x, y], 1.12)
        for pts in (px.walk(17, 7, 1.6, 6, turn=.5), px.walk(25, 11, 2.2, 5, turn=.5)):   # cracks
            for x, y in pts: px.p[x, y] = shade(rock, .6)
        return px
    return base

def node_copper(c):
    px = rough_base(BASE["rock_copper"])(c)
    cu, brown, green, pale = hexc("#d0844a"), hexc("#7a4a2c"), hexc("#3f8f6e"), hexc("#8fd4ae")
    for x, y, a in ((5, 17, -.2), (9, 24, -.35), (12, 12, .3)):
        run, colr = 0, cu
        for i, (vx, vy) in enumerate(px.walk(x, y, a, 20, w=2, turn=.3)):
            if run <= 0:
                colr, run = px.rnd.choice((cu, brown, green, green)), px.rnd.randint(3, 6)
            run -= 1
            px.set(vx, vy, colr)
            if colr == cu and i % 3 == 0: px.set(vx, vy, shade(cu, 1.35))
            if colr == green and px.rnd.random() < .3: px.set(vx, vy - 1, pale)
            px.tint(vx, vy + 2, green, .3)

def node_tin(c):
    px = rough_base(BASE["rock_tin"])(c)
    t = hexc("#cfd6de")
    for cx, cy in ((11, 16), (20, 12), (19, 22), (9, 24)):
        for _ in range(px.rnd.randint(3, 5)):
            x, y = cx + px.rnd.randint(-2, 2), cy + px.rnd.randint(-2, 2)
            px.set(x, y - 1, shade(t, 1.35)); px.set(x - 1, y, shade(t, 1.15)); px.set(x, y, t)
            px.set(x + 1, y, shade(t, .7)); px.set(x, y + 1, shade(t, .55))

def node_iron(c):
    px = rough_base(BASE["rock_iron"])(c)
    rust, seam = hexc("#c0662a"), hexc("#5a2c1c")
    for x, y, a in ((6, 15, .1), (10, 22, -.25)):
        for vx, vy in px.walk(x, y, a, 20, turn=.22):
            for d in range(1, px.rnd.randint(3, 6)):
                px.tint(vx, vy + d, rust, .75 - d * .12)
            px.tint(vx, vy - 1, rust, .45)
            px.set(vx, vy, seam)
    for x in range(6, 28, 5):                         # streaks down the face
        for d in range(px.rnd.randint(3, 7)):
            px.tint(x, 15 + d + x % 3, rust, .5 - d * .06)

def node_coal(rock):
    def draw(c):
        px = rough_base(BASE[rock])(c)
        for y0, th in ((13, 2), (19, 3), (25, 2)):
            for x in range(32):
                y = y0 + int(round(math.sin(x * .35 + y0) * .6))
                for k in range(th):
                    px.set(x, y + k, hexc("#121010") if k else hexc("#2e2a28"))
                if x % 6 == 2: px.set(x, y + th - 1, hexc("#6a6662"))
                px.set(x, y - 1, shade(hexc(BASE[rock]), 1.25))
    return draw

def node_gem(col):
    col = hexc(col)
    def draw(c):
        px = rough_base("#5f5a60")(c)
        shades = (shade(col, .5), shade(col, .72), shade(col, .9), col)
        for cx, cy, r in ((12, 18, 4), (21, 21, 3.2), (17, 11, 2.6)):
            for y in range(int(cy - r), int(cy + r) + 1):
                for x in range(int(cx - r - 1), int(cx + r) + 2):
                    if math.hypot((x - cx) / 1.2, y - cy) + px.rnd.uniform(-.6, .6) < r:
                        px.set(x, y, shade(col, 1.25) if y <= cy - r + 1 or (x < cx and y < cy and px.rnd.random() < .3) else px.rnd.choice(shades[1:] + shades[2:]) if y < cy + r - 1 else shades[0])
            for _ in range(2):                         # stubby crystal points
                x = cx + px.rnd.randint(-2, 2)
                for t in range(px.rnd.randint(2, 3)):
                    px.set(x, cy - r - t + 1, shade(col, 1.45 - t * .1))
                px.set(x + 1, cy - r + 1, shade(col, .6))
    return draw

def node_geode(c):
    px = rough_base(BASE["rock_geode"])(c)
    col = hexc(anim.ROCKS["rock_geode"])
    cx, cy = 16, 18
    for y in range(32):
        for x in range(32):
            d = math.hypot((x - cx) / 1.3, y - cy)
            if d < 1.8: px.set(x, y, hexc("#141020"))                       # deep middle
            elif d < 5.2:                                                     # crystals lining the hollow
                lit = y > cy                                                  # light falls on the far (lower) wall
                px.set(x, y, px.rnd.choice((shade(col, 1.45), col, col)) if lit else px.rnd.choice((shade(col, .55), shade(col, .75))))
            elif d < 6.2: px.set(x, y, hexc("#d8d4dc"))   # pale rind

def node_fantasy(rock, col):
    col = hexc(col)
    def draw(c):
        px = rough_base(BASE[rock])(c)
        for x, y, a in ((6, 16, -.15), (10, 25, -.3), (14, 10, .4)):
            for i, (vx, vy) in enumerate(px.walk(x, y, a, 20, w=2)):
                px.set(vx, vy, col if (vx + vy) % 4 else shade(col, 1.4))
                px.set(vx, vy + 2, shade(col, .5))
    return draw

def node_star(c):
    px = rough_base(BASE["rock_fallen_star"])(c)
    star, core = hexc("#ffd27a"), hexc("#fffbe8")
    cx, cy = 16, 17
    for y in range(32):                                 # crater
        for x in range(32):
            d = math.hypot((x - cx) / 1.2, y - cy)
            if d < 6.5: px.tint(x, y, hexc("#0c0a0e"), .6)
            elif d < 7.6 and y < cy: px.tint(x, y, hexc("#6a6470"), .5)
    for i in range(6):
        ang = i / 6 * 2 * math.pi + .3
        for k, (vx, vy) in enumerate(px.walk(cx + math.cos(ang) * 3, cy + math.sin(ang) * 2.5, ang, 10, turn=.35, down=.1)):
            px.set(vx, vy, star if k < 6 else shade(star, .65))
    for y in range(cy - 3, cy + 4):
        for x in range(cx - 3, cx + 4):
            d = math.hypot(x - cx, (y - cy) * 1.15)
            if d < 3.3: px.set(x, y, core if d < 1.3 else shade(star, 1.15) if d < 2.3 else star)

NODE_DRAW = {"rock_copper": node_copper, "rock_tin": node_tin, "rock_iron": node_iron,
             "rock_coal": node_coal("rock_coal"), "rock_deep_coal": node_coal("rock_deep_coal"),
             "rock_duskite": node_fantasy("rock_duskite", "#8a68c0"), "rock_starsteel": node_fantasy("rock_starsteel", "#7fe3e0"),
             "rock_starsteel_vein": node_fantasy("rock_starsteel_vein", "#7fe3e0"), "rock_geode": node_geode,
             "rock_fallen_star": node_star, **{"rock_" + g: node_gem(col) for g, col in artgen.GEMS.items()}}

def new_node(rock): return render(NODE_DRAW[rock], STYLES["pixel"])

STYLES_WALL = dict(STYLES)
def wall_for2(rock, pulse=1.0):
    if rock == "rock_fallen_star":
        wl = Wall(seed=27); fallen_star(wl, pulse=pulse); return wl.img
    if rock in ("rock_deep_coal",): rock = "rock_coal"
    wl = Wall()
    if rock == "rock_geode": gem_clumps(anim.ROCKS["rock_geode"])(wl)
    elif rock == "rock_starsteel_vein": fantasy(anim.ROCKS[rock])(wl)
    else:
        fn = STYLES.get(rock) if False else None
        wall_fn = {"rock_copper": copper, "rock_tin": tin, "rock_iron": iron, "rock_coal": coal}.get(rock) \
            or (gem_clumps(anim.ROCKS[rock]) if rock[5:] in artgen.GEMS else fantasy(anim.ROCKS[rock]))
        wall_fn(wl)
    return wl.img

def scene2(bg, rock, pulse=1.0):
    bg = lanterns(bg.copy())
    img = Image.new("RGBA", (256, 48))
    img.alpha_composite(bg, (0, 0)); img.alpha_composite(bg, (128, 0))
    if rock == "rock_fallen_star":                      # the node lights the floor and you
        add_light(img, 8 + anim.TREE_OFFSET + 18, 34, 20, (255, 200, 110), .22 * pulse, .7)
    pose = anim.player_clips("player", "iron", "mine")["mine"][3]
    img.alpha_composite(pose, (8, 0))
    img.alpha_composite(anim.place(new_node(rock)), (8 + anim.TREE_OFFSET, 0))
    if rock == "rock_fallen_star":
        add_light(img, 8 + anim.TREE_OFFSET + 18, 32, 7, (255, 210, 130), .35 * pulse, 1)
    return img

def labelled(rows, S, out):
    sheet = Image.new("RGBA", (rows[0][1].width * S, len(rows) * (rows[0][1].height * S + 6)), (18, 16, 14, 255))
    d = ImageDraw.Draw(sheet); y = 0
    for name, im in rows:
        sheet.alpha_composite(im.resize((im.width * S, im.height * S), Image.NEAREST), (0, y))
        d.rectangle([4, y + 4, 8 + 7 * len(name), y + 16], fill=(0, 0, 0, 170))
        d.text((6, y + 5), name, fill=(240, 230, 210, 255))
        y += im.height * S + 6
    sheet.save(out); print(out)

ALL = list(anim.ROCKS)
# 1) icons: old vs new
cell = 32 * 4 + 8
icons = Image.new("RGBA", (len(ALL) * 2 // 2 * 0 + 6 * (cell * 2 + 16), ((len(ALL) + 5) // 6) * (cell + 22)), (18, 16, 14, 255))
d = ImageDraw.Draw(icons)
for i, r in enumerate(ALL):
    x, y = (i % 6) * (cell * 2 + 16), (i // 6) * (cell + 22)
    old = render(artgen.SUBJECTS[r][1], STYLES["pixel"]).resize((128, 128), Image.NEAREST)
    new = new_node(r).resize((128, 128), Image.NEAREST)
    icons.alpha_composite(old, (x + 4, y + 18)); icons.alpha_composite(new, (x + cell + 4, y + 18))
    d.text((x + 6, y + 3), r[5:] + "   (old -> new)", fill=(240, 230, 210, 255))
icons.save(os.path.join(HERE, "mockup_rocks_icons.png"))
# 2) scenes with new rocks
labelled([(r[5:], scene2(wall_for2(r, .8), r, .8)) for r in ALL], 3, os.path.join(HERE, "mockup_rocks_scenes.png"))
# 3) pulsing fallen star
frames = []
N = 20
for i in range(N):
    p = .1 + .9 * (0.5 - 0.5 * math.cos(i / N * 2 * math.pi))
    frames.append(scene2(wall_for2("rock_fallen_star", p), "rock_fallen_star", p).resize((256 * 3, 48 * 3), Image.NEAREST).convert("RGB"))
frames[0].save(os.path.join(HERE, "mockup_fallen_star_pulse.gif"), save_all=True, append_images=frames[1:], duration=110, loop=0)
print("gif")
