"""Smithing's work scene (anim.py), approved from mockups/smithing-anims:
- smelt_* nodes (worker verb "smelt"): a stone furnace with a crucible of ore in its mouth and an ingot mould in front.
  The worker holds the crucible on long tongs; on completion it is poured into the mould, and the bar cools to its
  own colour and gleams.
- smith_* nodes (verb "smith"): the anvil with the piece being made on it, white-hot in the item's shape and held with
  tongs (player_pose draws them), a quench tub at the side. The strike flashes white with streak sparks; the piece
  cools to its real colours and gleams.
- The forge backdrop: a hooded hearth at the side and a tool rack; the smelting scene leaves the hearth out (the
  furnace is the node).
All coordinates are in the 48x48 target frame (TREE_OFFSET right of the worker's frame) unless named otherwise.
"""
import math
import random

from PIL import Image, ImageDraw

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

def background(sky, hearth=True, w=128, h=48):
    """Forge: brick wall, a tool rack, a hooded hearth with a chimney (left out behind the smelting furnace).
    sky: anim._sky."""
    img = Image.new("RGBA", (w, h))
    d = sky(img, ["#241915", "#2a1d18", "#2f211b", "#33241d"])
    for row in range(7):
        y = row * 6
        for x in range(-((row % 2) * 6), w, 12):
            d.rectangle([x + 1, y + 1, x + 10, y + 4], fill=hexc("#452b22" if (x // 12 + row) % 3 else "#4e3127"))
    fx = 110
    if hearth:
        d.polygon([(fx - 16, 14), (fx + 16, 14), (fx + 8, 4), (fx - 8, 4)], fill=hexc("#3a3532"))
        d.rectangle([fx - 6, 0, fx + 6, 4], fill=hexc("#332e2b"))
        d.line([(fx - 16, 14), (fx + 16, 14)], fill=hexc("#57504a"))
        d.rectangle([fx - 14, 30, fx + 14, h - 8], fill=hexc("#2e2a28"))
        d.rectangle([fx - 12, 26, fx + 12, 30], fill=hexc("#1a1210"))
        for i, c in enumerate(("#e2512b", "#f59a2f", "#ffe27a")):
            d.ellipse([fx - 10 + i * 3, 25 + i, fx + 10 - i * 3, 31], fill=hexc(c))
    d.line([(70, 10), (92, 10)], fill=hexc("#5a3b25"), width=2)  # tool rack: tongs, a hammer, a file
    for tx, kind in ((73, "tongs"), (79, "hammer"), (85, "tongs"), (90, "file")):
        if kind == "tongs":
            d.line([(tx - 1, 11), (tx - 2, 24)], fill=hexc("#2c2f35"))
            d.line([(tx + 1, 11), (tx + 2, 24)], fill=hexc("#2c2f35"))
        elif kind == "hammer":
            d.line([(tx, 11), (tx, 22)], fill=hexc("#6a4a30"))
            d.rectangle([tx - 2, 21, tx + 2, 24], fill=hexc("#8c8a86"))
        else:
            d.line([(tx, 11), (tx, 23)], fill=hexc("#8c8a86"))
    d.rectangle([0, h - 8, w, h], fill=hexc("#3a3532"))
    d.line([(0, h - 8), (w, h - 8)], fill=hexc("#57504a"))
    for x in range(0, w, 16):
        d.line([(x, h - 7), (x, h)], fill=hexc("#2c2826"))
    if hearth:
        glow(img, fx, 30, 34, (245, 130, 50), 60)
    return img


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


def smelt_pose(player_pose, i, bob=0, who="player", metal=None, idle=False, skin=None, steel=None):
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
        c.line([(sx, sy), (hx, hy)], skin, 0.06)
        c.line([(hx, hy), (ex, ey)], OUTLINE, 0.05)
        c.line([(hx, hy), (ex, ey)], steel, 0.022)
        c.circle(hx, hy, 0.03, skin)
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
