"""Mining backdrops: a rough rock tunnel lit by lanterns, and one wall per rock showing how that ore really sits in
stone (anim.py writes them as bg_<rockId>, WorkScene shows a node's own backdrop):
  copper  - veins, mostly weathered brown and green (verdigris), green staining around them
  tin     - clumps of small blocky crystals (cassiterite)
  iron    - thin seams, the rock below stained rust-orange
  silver  - fine branching wires, tarnished dark with bright fresh breaks
  gold    - flecks and nuggets in white quartz veins, the rock around stained red
  coal    - flat horizontal beds with shale partings
  clay    - soft wet banks of grey and reddish clay in wavy beds, scooped by the pick, damp and dripping
  sand    - pale sandy strata crumbling out of the rock, trickles running down into heaps on the floor
  gems    - rough mottled clumps with a few crystal points (cut gems only look like gems after cutting)
  geode   - split hollows with a pale rind, clusters of all five gems growing in them
  fantasy - (duskite, starsteel) branching veins
  fallen star - an impact node in a crater, cracks radiating out with metal seeped into them, glowing. It pulses:
            the backdrop is the dim state and bgglow_rock_fallen_star the bright one (WorkScene fades it in and out).
Everything is seeded, so a rebuild draws the same pixels (check.py)."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from .core import hexc, shade
from .crafting import GEMS

def rough_wall(w=128, h=48, seed=8):
    """Rough-hewn tunnel: lumpy natural rock (periodic value noise, so it tiles), timber props, beam and floor.
    No lanterns: lanterns() adds them (and their light) last, over any ore drawn on the wall."""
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

def clay(wl):
    """Clay lies in soft banks: thick wavy beds of grey and reddish clay, smoothed and scooped by the pick, damp
    and glistening, with drips running down."""
    grey, red, wet = hexc("#5e524e"), hexc("#6e3e30"), hexc("#a8b4c0")
    beds = ((14, 6, grey), (22, 4, red), (28, 6, grey))
    m = set()
    for y0, th, col in beds:
        for x in range(wl.w):
            wav = int(round(math.sin(x * 2 * math.pi / wl.w * 2 + y0) * 1.5 + math.sin(x * .4 + y0) * .5))
            t = max(1, int(round(th + 1.5 * math.sin(x * 2 * math.pi / wl.w * 3 + y0))))
            for k in range(t):
                y = y0 + wav + k
                if not wl.ok(x, y): continue
                c = shade(col, 1.2 if k == 0 else .8 if k == t - 1 else 1)
                if (x * 7 + y * 3) % 11 == 0: c = shade(c, .9)
                wl.set(x, y, c); m.add((x % wl.w, y))
    for _ in range(9):                                   # scoops cut by the pick: a dark rim under a smooth hollow
        cx, cy = wl.rnd.randrange(wl.w), wl.rnd.randint(15, 31)
        for dx in range(-3, 4):
            dy = int(round(math.sqrt(max(0, 9 - dx * dx)) * .6))
            if (cx + dx) % wl.w in range(wl.w) and ((cx + dx) % wl.w, cy + dy) in m:
                wl.tint(cx + dx, cy + dy, hexc("#3a302c"), .5)
                wl.tint(cx + dx, cy + dy - 1, hexc("#ffffff"), .12)
    for (x, y) in sorted(m):                             # wet sheen
        if wl.rnd.random() < .04: wl.tint(x, y, wet, .4)
    for _ in range(7):                                   # drips running down from the lowest bed
        x = wl.rnd.randrange(wl.w)
        for d in range(wl.rnd.randint(2, 6)):
            wl.tint(x, 35 + d, hexc("#6a7680"), .4 - d * .05)

def sand(wl):
    """Soft sandstone crumbling into sand: pale banded strata in the wall, and fine trickles running down into
    heaps against the floor."""
    pale, gold, dark = hexc("#a08a5e"), hexc("#86683e"), hexc("#4a3c28")
    for y0, th, col in ((13, 4, gold), (20, 3, pale), (27, 5, gold)):
        for x in range(wl.w):
            wav = int(round(math.sin(x * 2 * math.pi / wl.w + y0 * .7) * 1.6 + math.sin(x * .3 + y0) * .7))
            t = int(round(th + 1.8 * math.sin(x * 2 * math.pi / wl.w * 3 + y0 * 1.3)))
            if t < 1: continue                                                 # the bed pinches out
            for k in range(t):
                c = shade(col, 1.15 if k == 0 else .85 if k == t - 1 else 1)
                if (x * 5 + (y0 + k) * 3) % 13 == 0: c = shade(c, .82)      # grains
                elif (x * 3 + k) % 17 == 0: c = shade(c, 1.2)
                wl.tint(x, y0 + wav + k, c, .8)
            if x % 11 == 3: wl.set(x, y0 + wav + t, dark)                     # crumbling lip
    for _ in range(8):                                   # trickles of sand running down
        x, y = wl.rnd.randrange(wl.w), wl.rnd.randint(18, 30)
        for yy in range(y, wl.h - 9):
            if (yy + x) % 3: wl.tint(x, yy, pale, .4)
    w, h = wl.w, wl.h
    for cx in (10, 52, 70, 112):                         # heaps on the floor
        r = wl.rnd.randint(6, 9)
        for x in range(cx - r, cx + r + 1):
            top = int(round((1 - abs(x - cx) / (r + 1)) * 5))
            for y in range(h - 8 - top, h - 6):
                xx = x % w
                c = shade(pale, 1.1) if y == h - 8 - top else shade(gold, .9) if x > cx else gold
                if (xx * 7 + y * 5) % 9 == 0: c = shade(c, .8)
                wl.px[xx, y] = c

def silver(wl):
    """Native silver grows in fine branching wires and sheets, tarnished dark; only fresh breaks shine."""
    m = set()
    for sx, sy, a in VEINS:
        wl.vein(m, sx, sy, a, wl.rnd.randint(30, 40), wl.rnd.uniform(.6, .9), branch=.16)
    bright, tarnish = hexc("#d4dae2"), hexc("#4a4c54")
    wl.paint(m, lambda x, y: bright if (x * 5 + y * 3) % 9 < 2 else shade(tarnish, 1.25 if (x + y) % 4 == 0 else 1), hexc("#1a1a1e"))
    for _ in range(10):                                  # bright fresh breaks
        x, y = wl.rnd.choice(sorted(m))
        wl.set(x, y, shade(bright, 1.3))


def gold(wl):
    """Gold sits in white quartz veins as flecks and small nuggets; the iron that comes with it stains the rock
    around the quartz rusty red."""
    m = set()
    for sx, sy, a in VEINS[1:]:
        wl.vein(m, sx, sy, a, wl.rnd.randint(30, 42), wl.rnd.uniform(1.2, 1.7))
    red = hexc("#8a3020")
    for (x, y) in m:                                     # red staining around and below the quartz
        for dx, dy in ((0, 1), (0, 2), (0, 3), (1, 1), (-1, 1), (0, -1), (1, -1)):
            if (x + dx, y + dy) not in m and wl.rnd.random() < .6:
                wl.tint(x + dx, y + dy, red, .45 if dy > 0 else .3)
    quartz, au = hexc("#d8d2c6"), hexc("#f0c848")
    wl.paint(m, lambda x, y: quartz, hexc("#3a2a22"))
    for (x, y) in sorted(m):                             # gold flecks and the odd nugget in the quartz
        r = wl.rnd.random()
        if r < .12:
            wl.set(x, y, au)
        elif r < .14:
            for dx, dy in ((0, 0), (1, 0), (0, 1)):
                if (x + dx, y + dy) in m:
                    wl.set(x + dx, y + dy, au)
            wl.set(x, y, shade(au, 1.4))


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

def geode(wl):
    """Split geodes: a pale banded rind round a dark hollow, clusters of every gem growing in towards its middle."""
    cols = [hexc(v) for v in GEMS.values()]
    for n, (cx, cy, a, b) in enumerate(((9, 25, 11, 10), (44, 28, 9, 8), (68, 22, 13, 11), (108, 25, 12, 10))):
        ph = wl.rnd.uniform(0, 6)
        rim = lambda g: 1 + .09 * math.sin(3 * g + ph) + .06 * math.sin(7 * g + ph * 2)  # a broken boulder's outline
        for y in range(cy - b - 4, cy + b + 5):
            for x in range(cx - a - 4, cx + a + 5):
                q = math.hypot((x - cx) / a, (y - cy) / b) / rim(math.atan2(y - cy, x - cx))
                if q < 1.2:
                    wl.set(x, y, hexc("#1e1230") if q < .82 else hexc("#efe6da") if q < .92 else hexc("#b7a698") if q < 1.04 else hexc("#4a4040"))
        k = 13 if a > 10 else 10
        for i in sorted(range(k), key=lambda i: math.sin(i / k * 2 * math.pi + math.pi / 2)):  # the roof's first, the floor's over them
            g = i / k * 2 * math.pi + math.pi / 2 + wl.rnd.uniform(-.1, .1)
            down = max(0, math.sin(g))
            col, ln = cols[(i // 2 + n) % len(cols)], (.36 + .34 * down * down) * wl.rnd.uniform(.8, 1.15) * b + 1
            x0, y0 = cx + math.cos(g) * a * .84 * rim(g), cy + math.sin(g) * b * .84 * rim(g)
            dx, dy = -math.cos(g) * .8, -math.sin(g)
            for j in range(int(ln * 2)):
                x, y, end = x0 + dx * j / 2, y0 + dy * j / 2, j > ln * 2 - 3
                if not end:
                    wl.set(x + 1, y, shade(col, .5))
                    wl.set(x - 1, y, shade(col, .78))
                wl.set(x, y, shade(col, 1.55) if end else shade(col, 1.2 if j % 5 else 1.5))

def fantasy(ore):
    def f(wl):
        m = set()
        for sx, sy, a in VEINS: wl.vein(m, sx, sy, a, wl.rnd.randint(34, 46), wl.rnd.uniform(.9, 1.2))
        c = hexc(ore)
        wl.paint(m, lambda x, y: c, shade(c, .5))
    return f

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
    for i in range(7):                                    # motes of light around the impact
        a, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(9, 20)
        mx, my = int(cx + math.cos(a) * r * 1.4), int(cy + math.sin(a) * r * .7)
        wl.set(mx, my, mix(hexc("#5a4a30"), hexc("#ffe9a8"), min(1, .3 + .7 * pulse)))


from .core import render, STYLES
from art.core import Canvas


WALLS = {"rock_copper": copper, "rock_tin": tin, "rock_iron": iron, "rock_silver": silver, "rock_coal": coal,
         "rock_gold": gold, "rock_deep_coal": coal, "rock_clay": clay, "rock_sand": sand, "rock_crystal_geode": geode}
# Ore colour of the rocks whose wall is drawn from it (gems and the fantasy metals).
ORE = {"rock_duskite": "#8a68c0", "rock_starsteel": "#7fe3e0", "rock_starsteel_vein": "#7fe3e0", "rock_aurorite": "#8ff0b0", "rock_skyshard": "#3f9fd8", "rock_rift_vein": "#c9c4ff", "rock_copper_seam": "#d0844a", "rock_starfall_seam": "#ffd27a", "rock_titanium": "#e4e0d8",
       **{"rock_" + g: c for g, c in GEMS.items()}}


def background_mining(w=128, h=48):
    """The skill's backdrop (a rock with no wall of its own, and the Deep Quarry combat area)."""
    return lanterns(rough_wall(w, h))


def rock_wall(rock_id, pulse=1.0):
    """The backdrop while mining rock_id."""
    if rock_id == "rock_fallen_star":
        wl = Wall(seed=27)
        fallen_star(wl, pulse=pulse)
        return lanterns(wl.img)
    wl = Wall()
    fn = WALLS.get(rock_id)
    if fn is None:
        ore = ORE[rock_id]
        fn = gem_clumps(ore) if rock_id[5:] in GEMS else fantasy(ore)
    fn(wl)
    return lanterns(wl.img)


def rock_wall_glow(rock_id):
    """For a pulsing wall: the bright state, only where it differs from the dim backdrop (else None)."""
    if rock_id != "rock_fallen_star":
        return None
    dim, bright = rock_wall(rock_id, PULSE_LOW), rock_wall(rock_id, 1.0)
    out = Image.new("RGBA", dim.size, (0, 0, 0, 0))
    a, b, o = dim.load(), bright.load(), out.load()
    for y in range(dim.height):
        for x in range(dim.width):
            if a[x, y] != b[x, y]:
                o[x, y] = b[x, y]
    return out


PULSE_LOW = 0.1  # the backdrop's (dim) glow; WorkScene fades bgglow_ in over it
ROCK_WALLS = ["rock_copper", "rock_tin", "rock_clay", "rock_sand", "rock_iron", "rock_silver", "rock_coal", "rock_gold", "rock_deep_coal", "rock_duskite", "rock_starsteel", "rock_skyshard", "rock_aurorite", "rock_rift_vein", "rock_copper_seam", "rock_starfall_seam",
              "rock_starsteel_vein", "rock_titanium", "rock_fallen_star"] + ["rock_" + g for g in GEMS] + ["rock_crystal_geode"]
