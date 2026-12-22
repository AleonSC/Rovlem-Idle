"""Smithing's work scene (anim.py), approved from mockups/smithing-anims:
- smelt_* nodes (worker verb "smelt"): a stone furnace with a crucible of ore in its mouth and an ingot mould in front.
  The worker holds the crucible on long tongs; on completion it is poured into the mould, and the bar cools to its
  own colour and gleams.
- smith_* nodes (verb "smith"): the anvil with the piece being made on it, white-hot in the item's shape and held with
  tongs (player_pose draws them), a quench tub at the side. The strike flashes white with streak sparks; the piece
  cools to its real colours and gleams.
- The forge backdrop: shelves of bars and wall candles above the workers' heads, a lava vent in the floor; no
  hearth (each lane's furnace or anvil is the work).
All coordinates are in the 48x48 target frame (TREE_OFFSET right of the worker's frame) unless named otherwise.
"""
import math
import random

from PIL import Image, ImageDraw

from art import arms
from artgen import hexc, shade, OUTLINE

IRON = hexc("#5a5e66")
ANVIL = (18, 44)        # the anvil's base centre (anim.PIVOT)
FURN = (19, 44)         # the furnace's front-left foot
MOULD = (8, 43)         # the ingot mould's centre
IN_MOUTH = (22, 33)     # the crucible's centre while it heats in the furnace mouth
POUR = (11, 27)         # ...and while it pours over the mould
WORKER_SHIFT = 48 - 26  # target frame x in the worker's frame (anim.TREE_OFFSET)


def heat_col(h):
    """Metal glow: 1 white-hot, .75 yellow, .5 orange, .25 dull red, 0 dark."""
    stops = [(0.0, (120, 40, 30)), (0.25, (190, 50, 30)), (0.5, (245, 120, 40)), (0.75, (255, 200, 80)), (1.0, (255, 250, 220))]
    h = max(0.0, min(1.0, h))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if h <= b:
            t = (h - a) / (b - a)
            return tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3)) + (255,)
    return stops[-1][1] + (255,)


def heated(sprite, h, mix):
    """The sprite pulled towards the glow colour (mix 1: all glow), keeping its light and dark shading."""
    out = sprite.copy()
    if mix <= 0:
        return out
    px = out.load()
    g = heat_col(h)
    for y in range(out.height):
        for x in range(out.width):
            r, gg, b, a = px[x, y]
            if a == 0 or (r, gg, b) == tuple(OUTLINE[:3]):
                continue
            lum = (r + gg + b) / 765
            tgt = tuple(min(255, int(g[i] * (0.55 + 0.7 * lum))) for i in range(3))
            px[x, y] = tuple(int(c * (1 - mix) + t * mix) for c, t in zip((r, gg, b), tgt)) + (a,)
    return out


def glow(img, cx, cy, r, col, alpha):
    g = Image.new("RGBA", img.size)
    d = ImageDraw.Draw(g)
    for k in range(3):
        rr = r * (1 - k * 0.3)
        d.ellipse([cx - rr, cy - rr * 0.7, cx + rr, cy + rr * 0.7], fill=tuple(col[:3]) + (int(alpha * (0.35 + k * 0.25)),))
    img.alpha_composite(g)


def gleam(d, x, y):
    d.line([(x, y + 2), (x + 2, y)], fill=(255, 255, 255, 235))
    d.point((x + 5, y + 3), fill=(255, 255, 255, 200))


# ------------------------------------------------------------------ backdrop

# Everything on the wall sits in a band above the hired workers' heads (their lanes are drawn at 2x, so they stand 32
# px tall: y 16 and down); your own lane (3x) stands in front of all of it. Nothing stands on the floor (lanes stand
# anywhere). No hearth: each lane's furnace is the fire. Approved from mockups/forge-strip.
WALL_TOP, WALL_BAND = 5, 16
SHELF_METALS = {"bronze": "#b87a44", "iron": "#8c8f96", "steel": "#aab3c0", "gold": "#e0b640", "silver": "#d0d4dc"}


def background(w=128, h=48):
    """The forge over the lava works: stone walls under a timber beam, shelves of finished bars and candles on
    sconces, flagstones with an iron vent glowing with the lava below. Tiles seamlessly (every period divides 128)."""
    rng = random.Random("forge_strip")
    img = Image.new("RGBA", (w, h))
    floor_y = h - 8
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, floor_y], fill=hexc("#221815"))
    for row in range(8):  # stone blocks, sooty towards the ceiling
        y = 4 + row * 5
        for x in range(-(row % 2) * 8, w, 16):
            c = shade(hexc(rng.choice(["#3e2c24", "#44302a", "#3a2a22", "#48342c"])), max(0.55, min(1.0, 0.55 + y / 60)))
            d.rectangle([x + 1, y, x + 14, y + 3], fill=c)
            d.line([(x + 1, y), (x + 14, y)], fill=shade(c, 1.15))  # lit top edge
            if rng.random() < 0.25:  # chips
                d.point(((x + rng.randint(3, 12)) % w, y + rng.randint(1, 3)), fill=shade(c, 0.7))
    d.rectangle([0, 0, w, 3], fill=hexc("#3a2616"))  # ceiling beam and joist ends
    d.line([(0, 3), (w, 3)], fill=hexc("#1c120a"))
    d.line([(0, 0), (w, 0)], fill=hexc("#5a3e24"))
    for x in range(6, w, 32):
        d.rectangle([x, 0, x + 3, 4], fill=hexc("#4a3220"))
        d.point((x + 1, 1), fill=hexc("#6a4a2e"))
    _shelf(d, 32, (("bronze", 3), ("iron", 2), ("gold", 1)))
    _shelf(d, 96, (("steel", 2), ("silver", 3), ("bronze", 1)))
    for x in (16, 80):
        _candle(img, x, 13)
    d = ImageDraw.Draw(img)
    d.rectangle([0, floor_y, w, h], fill=hexc("#3a3532"))  # flagstones, soot and coal
    d.line([(0, floor_y), (w, floor_y)], fill=hexc("#5a524a"))
    for y, off in ((floor_y + 1, 0), (floor_y + 4, 8)):
        d.line([(0, y + 2), (w, y + 2)], fill=hexc("#2c2826"))
        for x in range(off, w, 16):
            d.line([(x, y), (x, y + 2)], fill=hexc("#2c2826"))
    for _ in range(22):
        d.point((rng.randrange(w), rng.randint(floor_y + 1, h - 1)), fill=hexc(rng.choice(["#2a2624", "#4a443e"])))
    for k in range(6):
        d.point((70 + k * 3 + k % 2, floor_y + 1 + k % 3), fill=hexc("#1a1816"))
    vx = 44  # iron vent over the lava works (the Smithing skill backdrop)
    d.rectangle([vx - 6, floor_y + 2, vx + 6, floor_y + 5], fill=hexc("#1a0c06"))
    for x in range(vx - 5, vx + 6, 2):
        d.line([(x, floor_y + 3), (x, floor_y + 4)], fill=hexc("#e2512b"))
        d.point((x, floor_y + 3), fill=hexc("#ffb050"))
    d.rectangle([vx - 6, floor_y + 2, vx + 6, floor_y + 5], outline=hexc("#3e424a"))
    glow(img, vx, floor_y + 2, 10, (245, 110, 40), 55)
    return img


def _shelf(d, x0, stock):
    """A shelf of finished bars and a jar of rivets, in the wall band."""
    x1, y = x0 + 20, WALL_BAND - 3
    d.rectangle([x0, y, x1, y + 1], fill=hexc("#6a4a2a"))
    d.line([(x0, y), (x1, y)], fill=hexc("#8a6440"))
    for bx in (x0 + 2, x1 - 2):
        d.line([(bx, y + 2), (bx - 1, y + 3)], fill=hexc("#4a3018"))
    for k, (m, n) in enumerate(stock):
        for j in range(n):
            bx, by = x0 + 1 + k * 6 + j % 2 * 2, y - 2 - (j == 1) * 2
            col = hexc(SHELF_METALS[m])
            d.rectangle([bx, by, bx + 4, by + 1], fill=col)
            d.line([(bx, by), (bx + 4, by)], fill=shade(col, 1.3))
    d.rectangle([x1 - 4, y - 4, x1 - 1, y - 1], fill=hexc("#3a3e44"))
    d.point((x1 - 3, y - 3), fill=hexc("#8c929c"))


def _candle(img, x, y):
    """A candle on an iron wall sconce: drip plate at y, the flame above it."""
    glow(img, x, y - 5, 8, (255, 190, 90), 65)
    d = ImageDraw.Draw(img)
    d.line([(x - 2, y + 1), (x + 2, y + 1)], fill=hexc("#3e424a"))
    d.line([(x, y + 2), (x, y + 4)], fill=hexc("#2c2f35"))
    d.point((x - 1, y + 4), fill=hexc("#2c2f35"))
    d.rectangle([x - 1, y - 3, x, y], fill=hexc("#efe8da"))
    d.point((x - 1, y - 3), fill=hexc("#ffffff"))
    d.point((x + 1, y), fill=hexc("#d8cfbe"))
    d.point((x, y - 5), fill=hexc("#ffd36a"))
    d.point((x, y - 4), fill=hexc("#ff8a2a"))
    d.point((x, y - 6), fill=hexc("#fff2b0"))


# ------------------------------------------------------------------ smelting

def crucible(img, x, y, tilt, melt, ore, fill=1.0):
    """Clay crucible centred at (x, y), tilted (degrees, + forward). melt: 0 lumps of ore .. 1 all molten."""
    c = Image.new("RGBA", (16, 16))
    d = ImageDraw.Draw(c)
    d.polygon([(3, 4), (12, 4), (11, 12), (4, 12)], fill=OUTLINE)
    d.polygon([(4, 5), (11, 5), (10, 11), (5, 11)], fill=hexc("#9a6a52"))
    d.line([(5, 6), (5, 10)], fill=hexc("#b88a6a"))
    if fill > 0:
        top = 5 + int(3 * (1 - fill))
        if melt < 1:
            for k, (lx, ly) in enumerate(((6, top), (8, top - 1), (9, top))):
                if k / 3 >= melt:
                    d.rectangle([lx, ly - 1, lx + 1, ly], fill=hexc(ore))
        if melt > 0:
            d.rectangle([5, top + 1, 10, top + 1 + int(2 * melt)], fill=heat_col(0.55 + 0.4 * melt))
    c = c.rotate(-tilt, resample=Image.NEAREST, center=(8, 8))
    img.alpha_composite(c, (int(x - 8), int(y - 8)))


def furnace(img, flame, heat):
    d = ImageDraw.Draw(img)
    x, b = FURN
    d.rectangle([x - 1, b - 25, x + 19, b], fill=OUTLINE)
    d.rectangle([x, b - 24, x + 18, b - 1], fill=hexc("#5a524c"))
    for row in range(4):
        y = b - 24 + row * 6
        d.line([(x, y), (x + 18, y)], fill=hexc("#3f3934"))
        for cx in range(x + (row % 2) * 4, x + 18, 8):
            d.line([(cx, y), (cx, y + 5)], fill=hexc("#3f3934"))
    d.rectangle([x + 5, b - 32, x + 13, b - 25], fill=OUTLINE)  # chimney
    d.rectangle([x + 6, b - 31, x + 12, b - 25], fill=hexc("#4a433e"))
    d.rectangle([x - 2, b - 18, x + 8, b - 8], fill=OUTLINE)  # the mouth, facing the worker
    d.rectangle([x - 1, b - 17, x + 7, b - 9], fill=hexc("#1a1210"))
    for i, col in enumerate(("#e2512b", "#f59a2f", "#ffe27a")):
        hh = 4 + i + flame
        d.rectangle([x + i, b - 9 - max(1, hh - i * 2), x + 7 - i, b - 9], fill=hexc(col))
    glow(img, x + 3, b - 13, 10 + 4 * heat, (255, 150, 60), 40 + 60 * heat)
    d.point((x + 9, b - 34 - flame), fill=(160, 150, 140, 140))  # smoke


def flames_front(img, t):
    """Flames licking up in front of the crucible's foot, so it sits in the fire."""
    d = ImageDraw.Draw(img)
    x, b = FURN
    for k, col in enumerate(("#e2512b", "#f59a2f", "#ffe27a")):
        for fx in range(x - 1 + k, x + 8 - k, 2):
            fh = 2 + ((fx + t) % 3) - k
            if fh > 0:
                d.line([(fx, b - 9), (fx, b - 9 - fh)], fill=hexc(col))


def mould(img, fill=0.0, h=0.0, bar=None, steam=0):
    d = ImageDraw.Draw(img)
    x, y = MOULD
    d.rectangle([x - 8, y - 1, x + 8, y + 1], fill=hexc("#6a625a"))  # stone block
    d.rectangle([x - 7, y - 5, x + 7, y - 1], fill=OUTLINE)
    d.rectangle([x - 6, y - 4, x + 6, y - 2], fill=IRON)
    d.line([(x - 6, y - 4), (x + 6, y - 4)], fill=hexc("#8a8e96"))
    if bar is not None:
        img.alpha_composite(bar, (x - 7, y - 11))
    elif fill > 0:
        d.rectangle([x - 5, y - 2 - int(fill), x - 5 + int(10 * min(1, fill * 1.4)), y - 2], fill=heat_col(h))
    for k in range(steam):
        sx = x - 3 + k * 3
        d.point((sx, y - 8 - k * 2), fill=(230, 225, 220, 170 - k * 40))
        d.point((sx + 1, y - 10 - k * 3), fill=(230, 225, 220, 120 - k * 30))


def smelt_clips(frame, bar, ore, burst):
    """frame(): a blank target frame; bar: the bar's 14px sprite; ore: the ore's colour; burst: anim.burst.
    idle (4): the crucible heats in the furnace mouth. hit (6): it's poured (while the worker's tongs hold it over the
    mould: player frames 5 and 6), goes back in, and the bar cools and gleams."""
    idle = []
    for t in range(4):
        f = frame()
        furnace(f, (0, 1, 2, 1)[t], 0.5 + 0.15 * (t % 2))
        mould(f)
        crucible(f, IN_MOUTH[0], IN_MOUTH[1], 0, melt=(0.35, 0.5, 0.65, 0.5)[t], ore=ore)
        flames_front(f, t)
        idle.append(f)
    hit = []
    for k in range(6):
        f = frame()
        furnace(f, k % 2, 0.5)
        d = ImageDraw.Draw(f)
        if k < 3:  # held over the mould: pour, pour, upright
            tilt, fill, h = ((70, 0.5, 0.95), (95, 1.0, 0.85), (5, 1.0, 0.7))[k]
            if k < 2:
                mould(f, fill=fill * 3, h=h)
            else:
                mould(f, bar=heated(bar, 0.65, 0.85), steam=1)
            crucible(f, POUR[0], POUR[1], tilt, melt=1.0, ore=ore, fill=1 - fill * 0.9)
            if k < 2:  # the molten stream
                lx, ly = POUR[0] + 4, POUR[1] + 3
                d.line([(lx, ly), (lx - 1, MOULD[1] - 3)], fill=heat_col(0.9), width=2 if k == 0 else 1)
                burst(f, MOULD[0], MOULD[1] - 3, k + 1, [heat_col(1.0), heat_col(0.7)], n=6, speed=1.6, grav=0.5, size=1, seed=4 + k)
        else:  # back in the fire; the bar cools in the mould
            h, mix = ((0.5, 0.75), (0.3, 0.4), (0.0, 0.0))[k - 3]
            b = heated(bar, h, mix)
            if k == 5:
                gleam(ImageDraw.Draw(b), 4, 3)
            mould(f, bar=b, steam=6 - k)
            crucible(f, IN_MOUTH[0], IN_MOUTH[1], 0, melt=0.0, ore=ore)
            flames_front(f, k)
        hit.append(f)
    return {"idle": idle, "hit": hit}


def smelt_tip(i, idle=False):
    """Where the worker's tongs end (worker frame, px) in smelt frame i (anim.VERB_POSES order: 0-4 heating,
    5-6 pouring), or at rest."""
    if idle:
        return (15, 44)
    if i >= 5:
        return (POUR[0] + WORKER_SHIFT - 2, POUR[1] + (1 if i == 6 else 0))
    return (IN_MOUTH[0] + WORKER_SHIFT - 3, IN_MOUTH[1] + 1 + (i % 2))


def smelt_pose(player_pose, i, bob=0, who="player", metal=None, idle=False, skin=None, cloth=None, steel=None):
    """The worker holding long tongs (the tool tier's metal) out to the crucible (art for verb "smelt")."""
    body = player_pose(0, bob, who, metal, "smith", arm=False)
    tx, ty = smelt_tip(i, idle)

    def draw(c):
        body(c)
        b = bob / 48
        sx, sy = 0.36, 0.60 + b
        ex, ey = tx / 48, ty / 48
        a = math.atan2(ey - sy, ex - sx)
        hx, hy = sx + math.cos(a) * 0.14, sy + math.sin(a) * 0.14
        arms.arm(c, [(sx, sy), (hx, hy)], skin, cloth)
        c.line([(hx, hy), (ex, ey)], OUTLINE, 0.05)
        c.line([(hx, hy), (ex, ey)], steel, 0.022)
        arms.hand(c, hx, hy, skin, cloth)
    return draw


# ------------------------------------------------------------------ the anvil

def anvil_frame(item, h, mix, squash=0, steam_t=0, steam_big=False):
    """The anvil on its stump with the piece (item: 14px sprite) on it at heat h, and the quench tub."""
    f = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(f)
    cx, base = ANVIL
    iron, dark = hexc("#4b4f57"), hexc("#2c2f35")
    d.rectangle([cx - 6, base - 6, cx + 5, base], fill=OUTLINE)
    d.rectangle([cx - 5, base - 5, cx + 4, base - 1], fill=hexc("#6a4a30"))  # wooden stump
    d.line([(cx - 3, base - 5), (cx - 3, base - 1)], fill=hexc("#5a3b25"))
    d.polygon([(cx - 14, base - 14), (cx + 12, base - 14), (cx + 9, base - 9), (cx - 7, base - 9), (cx - 9, base - 11)], fill=OUTLINE)
    d.polygon([(cx - 13, base - 13), (cx + 11, base - 13), (cx + 8, base - 10), (cx - 7, base - 10), (cx - 9, base - 12)], fill=iron)
    d.line([(cx - 12, base - 13), (cx + 10, base - 13)], fill=shade(iron, 1.5))
    d.rectangle([cx - 4, base - 9, cx + 3, base - 6], fill=dark)
    tx = cx + 16  # quench tub
    d.rectangle([tx - 5, base - 9, tx + 5, base], fill=OUTLINE)
    d.rectangle([tx - 4, base - 8, tx + 4, base - 1], fill=hexc("#7a5130"))
    d.line([(tx - 4, base - 5), (tx + 4, base - 5)], fill=hexc("#4b4f57"))
    d.line([(tx - 4, base - 8), (tx + 4, base - 8)], fill=hexc("#3a6a8a"))
    for k in range(5 if steam_big else 2):
        x = tx - 3 + (k * 7 + steam_t * 3) % 7
        y = base - 10 - (steam_t * 2 + k * 3) % 10
        a = (200 if steam_big else 110) - k * 20
        d.point((x, y), fill=(230, 228, 225, a))
        if steam_big:
            d.point((x + 1, y - 1), fill=(230, 228, 225, a - 10))
    spr = item.resize((item.width + 2, item.height - 2), Image.NEAREST) if squash else item
    f.alpha_composite(heated(spr, h, mix), (cx - 7 - squash, base - 25 + squash * 2))
    if mix > 0.3:
        glow(f, cx, base - 17, 9, heat_col(h), 50 + 60 * h)
    return f


def streaks(f, t, seed=9, n=12):
    """Spark streaks from the strike: short lines flying out and falling, cooling as they go."""
    d = ImageDraw.Draw(f)
    rnd = random.Random(seed)
    cx, cy = ANVIL[0] - 4, ANVIL[1] - 17
    for k in range(n):
        ang = math.radians(rnd.uniform(195, 345))
        sp = rnd.uniform(2.2, 4.2)
        x0 = cx + math.cos(ang) * sp * t
        y0 = cy + math.sin(ang) * sp * t + 0.55 * t * t
        x1 = cx + math.cos(ang) * sp * (t - 0.7)
        y1 = cy + math.sin(ang) * sp * (t - 0.7) + 0.55 * (t - 0.7) ** 2
        d.line([(x1, y1), (x0, y0)], fill=heat_col(1.0 - t * 0.18 - (k % 3) * 0.08))


def flash(f, r=6):
    d = ImageDraw.Draw(f)
    cx, cy = ANVIL[0] - 4, ANVIL[1] - 17
    for a in range(0, 360, 45):
        ln = r if a % 90 == 0 else r * 0.6
        d.line([(cx, cy), (cx + math.cos(math.radians(a)) * ln, cy + math.sin(math.radians(a)) * ln)], fill=(255, 250, 220, 255))
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(255, 255, 255, 255))


def anvil_clips(item):
    """idle (2): the piece white-hot on the anvil. hit (5): strike flash and streaks, then it cools to its colours and
    gleams while the tub hisses."""
    idle = [anvil_frame(item, h, 0.9, steam_t=t) for t, h in enumerate((0.9, 0.8))]
    hit = []
    for k, (h, mix) in enumerate(((1.0, 1.0), (0.7, 0.8), (0.45, 0.55), (0.2, 0.3), (0.0, 0.0))):
        f = anvil_frame(item, h, mix, squash=1 if k == 0 else 0, steam_t=k + 2, steam_big=k >= 3)
        if k == 0:
            flash(f)
        streaks(f, k + 1)
        if k == 4:
            gleam(ImageDraw.Draw(f), ANVIL[0] - 4, ANVIL[1] - 25)
        hit.append(f)
    return {"idle": idle, "hit": hit}
