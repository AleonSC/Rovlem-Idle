"""Rock nodes drawn as their ore really sits in stone (matching the mine walls in mine_walls.py): copper veins gone
brown and green, tin in crystal clumps, iron seams with rust running down, silver wires, gold in red-stained quartz, coal in flat beds, gems as rough
clumps, a geode's crystal-lined hollow, a fallen star's impact node with cracks of metal, and veins for the
fantasy metals. Drawn at pixel level on the 32-grid (scaled up for bigger styles) over a rough boulder."""
import math
import random

from .core import hexc, shade
from .crafting import GEMS


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,)


# Each rock's stone colour.
BASE = {"rock_copper": "#6d6762", "rock_tin": "#6d6762", "rock_iron": "#6d6762", "rock_silver": "#6d6762", "rock_gold": "#6d6762", "rock_coal": "#55504b",
        "rock_deep_coal": "#5a554f", "rock_duskite": "#4f4a55", "rock_starsteel": "#3f4650", "rock_starsteel_vein": "#3f4650", "rock_aurorite": "#3d4a48", "rock_rift_vein": "#24223a",
        "rock_copper_seam": "#6a6058", "rock_starfall_seam": "#33303e",
        "rock_geode": "#6a6470", "rock_fallen_star": "#2a2530"}


class Px:
    """Pixel access to a node canvas on the 32-grid (one cell = n/32 canvas pixels), clipped to the rock body
    (1 cell in from its edge, so the outline stays clean)."""
    def __init__(self, c, seed):
        self.p, self.u = c.img.load(), max(1, c.n // 32)
        self.rnd = random.Random(seed)
        h = self.u // 2
        self.body = {(x, y) for y in range(32) for x in range(32) if self.p[x * self.u + h, y * self.u + h][3] == 255}
    def inside(self, x, y):
        return all((x + dx, y + dy) in self.body for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
    def put(self, x, y, c):
        for dy in range(self.u):
            for dx in range(self.u):
                self.p[x * self.u + dx, y * self.u + dy] = c
    def set(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if self.inside(x, y): self.put(x, y, c)
    def get(self, x, y):
        return self.p[int(x) * self.u, int(y) * self.u]
    def tint(self, x, y, c, t):
        x, y = int(round(x)), int(round(y))
        if self.inside(x, y): self.put(x, y, mix(self.get(x, y), c, t))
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
            if r < .06: px.put(x, y, shade(px.get(x, y), .9))
            elif r < .09: px.put(x, y, shade(px.get(x, y), 1.12))
        for pts in (px.walk(17, 7, 1.6, 6, turn=.5), px.walk(25, 11, 2.2, 5, turn=.5)):   # cracks
            for x, y in pts: px.put(x, y, shade(rock, .6))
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

def node_silver(c):
    px = rough_base(BASE["rock_silver"])(c)
    bright, tarnish = hexc("#e4e8ee"), hexc("#2e3036")
    for x, y, a in ((5, 16, -.1), (9, 24, -.3), (13, 11, .35)):
        for i, (vx, vy) in enumerate(px.walk(x, y, a, 18, w=2, turn=.5)):
            px.set(vx, vy, bright if i % 3 == 0 else tarnish)
            if i % 4 == 2:                                 # fine wire branches
                for k, (bx, by) in enumerate(px.walk(vx, vy, a + px.rnd.choice((-1.2, 1.2)), 3, turn=.3)):
                    px.set(bx, by, bright if k == 2 else tarnish)


def node_gold(c):
    px = rough_base(BASE["rock_gold"])(c)
    quartz, au, red = hexc("#d8d2c6"), hexc("#f0c848"), hexc("#8a3020")
    for x, y, a in ((5, 14, .2), (7, 22, -.2)):
        pts = px.walk(x, y, a, 22, w=2, turn=.3)
        for vx, vy in pts:
            for d in (1, 2, 3):
                px.tint(vx, vy + d + 1, red, .5 - d * .12)
            px.tint(vx, vy - 1, red, .3)
        for i, (vx, vy) in enumerate(pts):
            px.set(vx, vy, au if i % 5 == 1 else quartz)
            if i % 9 == 4: px.set(vx, vy, shade(au, 1.4))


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
    col = hexc("#4f7fd8")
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

ROCK_DRAW = {"rock_copper": node_copper, "rock_tin": node_tin, "rock_iron": node_iron, "rock_silver": node_silver,
             "rock_gold": node_gold,
             "rock_coal": node_coal("rock_coal"), "rock_deep_coal": node_coal("rock_deep_coal"),
             "rock_duskite": node_fantasy("rock_duskite", "#8a68c0"), "rock_starsteel": node_fantasy("rock_starsteel", "#7fe3e0"),
             "rock_aurorite": node_fantasy("rock_aurorite", "#8ff0b0"),
             "rock_rift_vein": node_fantasy("rock_rift_vein", "#c9c4ff"),
             "rock_copper_seam": node_fantasy("rock_copper_seam", "#d0844a"), "rock_starfall_seam": node_fantasy("rock_starfall_seam", "#ffd27a"),
             "rock_starsteel_vein": node_fantasy("rock_starsteel_vein", "#7fe3e0"), "rock_geode": node_geode,
             "rock_fallen_star": node_star, **{"rock_" + g: node_gem(col) for g, col in GEMS.items()}}
