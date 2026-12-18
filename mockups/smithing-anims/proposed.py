"""Smithing animation rework mockup: storyboards (current vs proposed) and GIFs.

Proposed: smelting gets its own station (furnace, crucible on tongs, ingot mould: the bar is poured, then cools), and
gear is worked hot on the anvil (a glowing blank in the item's shape held with tongs, a white-hot strike, streak sparks,
the piece cools to its real colours and gleams). A fuller forge backdrop with a quench tub.
Run: python3 mockups/smithing-anims/proposed.py   (writes PNGs/GIFs next to this file)
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../Tools/ArtGen"))
from PIL import Image, ImageDraw  # noqa: E402

import anim  # noqa: E402
from artgen import hexc, shade, OUTLINE  # noqa: E402
import current  # noqa: E402

W = 100         # scene crop width
X0 = 8          # worker frame x in the crop
OFF = 22        # target frame x relative to the worker (TREE_OFFSET)
SKIN = hexc(anim.LOOKS["player"]["skin"])
IRON = hexc("#3a3d44")


def heat_col(h):
    """Metal glow: 1 white-hot, .75 yellow, .5 orange, .25 dull red, 0 none."""
    stops = [(0.0, (120, 40, 30)), (0.25, (190, 50, 30)), (0.5, (245, 120, 40)), (0.75, (255, 200, 80)), (1.0, (255, 250, 220))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if h <= b:
            t = (h - a) / (b - a)
            return tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3)) + (255,)
    return stops[-1][1] + (255,)


def heated(sprite, h, mix):
    """The sprite with its pixels pulled towards the glow colour (mix 1: pure glow, keeps light/dark shading)."""
    out = sprite.copy()
    px = out.load()
    g = heat_col(h)
    for y in range(out.height):
        for x in range(out.width):
            r, gg, b, a = px[x, y]
            if a == 0 or (r, gg, b) == OUTLINE[:3]:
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
        d.ellipse([cx - rr, cy - rr * 0.7, cx + rr, cy + rr * 0.7], fill=col[:3] + (int(alpha * (0.35 + k * 0.25)),))
    img.alpha_composite(g)


# ------------------------------------------------------------------ backdrop

def background(w=128, h=48, hearth=True):
    """Forge: brick wall, a hooded hearth with a chimney (Smithing's anvil scene; the smelting furnace is its own node), tools on a rack."""
    img = Image.new("RGBA", (w, h))
    d = anim._sky(img, ["#241915", "#2a1d18", "#2f211b", "#33241d"])
    for row in range(7):
        y = row * 6
        for x in range(-((row % 2) * 6), w, 12):
            d.rectangle([x + 1, y + 1, x + 10, y + 4], fill=hexc("#452b22" if (x // 12 + row) % 3 else "#4e3127"))
    # hearth far left-of-centre, behind the station: hood, chimney, coals
    fx = 110
    if hearth:
      d.polygon([(fx - 16, 14), (fx + 16, 14), (fx + 8, 4), (fx - 8, 4)], fill=hexc("#3a3532"))
      d.rectangle([fx - 6, 0, fx + 6, 4], fill=hexc("#332e2b"))
      d.line([(fx - 16, 14), (fx + 16, 14)], fill=hexc("#57504a"))
      d.rectangle([fx - 14, 30, fx + 14, h - 8], fill=hexc("#2e2a28"))
      d.rectangle([fx - 12, 26, fx + 12, 30], fill=hexc("#1a1210"))
      for i, c in enumerate(("#e2512b", "#f59a2f", "#ffe27a")):
        d.ellipse([fx - 10 + i * 3, 25 + i, fx + 10 - i * 3, 31], fill=hexc(c))
    # tool rack: tongs, hammers, a file
    d.line([(70, 10), (92, 10)], fill=hexc("#5a3b25"), width=2)
    for tx, kind in ((73, "tongs"), (79, "hammer"), (85, "tongs"), (90, "file")):
        if kind == "tongs":
            d.line([(tx - 1, 11), (tx - 2, 24)], fill=hexc("#2c2f35")); d.line([(tx + 1, 11), (tx + 2, 24)], fill=hexc("#2c2f35"))
        elif kind == "hammer":
            d.line([(tx, 11), (tx, 22)], fill=hexc("#6a4a30")); d.rectangle([tx - 2, 21, tx + 2, 24], fill=hexc("#8c8a86"))
        else:
            d.line([(tx, 11), (tx, 23)], fill=hexc("#8c8a86"))
    # coal heap and a rack of finished bars by the right wall
    for x, y in ():
        d.ellipse([x - 2, y - 1, x + 2, y + 2], fill=hexc("#1d1b1a"))
        d.point((x, y), fill=hexc("#4a4744"))
    d.rectangle([0, h - 8, w, h], fill=hexc("#3a3532"))
    d.line([(0, h - 8), (w, h - 8)], fill=hexc("#57504a"))
    for x in range(0, w, 16):
        d.line([(x, h - 7), (x, h)], fill=hexc("#2c2826"))
    if hearth:
        glow(img, fx, 30, 34, (245, 130, 50), 60)
    return img


# ------------------------------------------------------------------ workers

def worker_body(bob=0):
    return anim.render48(anim.player_pose(0, bob, "player", None, "smith", arm=False))


def arm_to(d, sx, sy, tx, ty, reach=7):
    """Draw an arm from the shoulder towards (tx, ty); returns the hand position."""
    a = math.atan2(ty - sy, tx - sx)
    hx, hy = sx + math.cos(a) * reach, sy + math.sin(a) * reach
    d.line([(sx, sy), (hx, hy)], fill=OUTLINE, width=4)
    d.line([(sx, sy), (hx, hy)], fill=SKIN, width=2)
    d.ellipse([hx - 1.5, hy - 1.5, hx + 1.5, hy + 1.5], fill=SKIN, outline=OUTLINE)
    return hx, hy


def tongs(d, hx, hy, tx, ty):
    d.line([(hx, hy), (tx, ty)], fill=OUTLINE, width=3)
    d.line([(hx, hy), (tx, ty)], fill=hexc("#5a5e66"), width=1)


def crucible(img, x, y, tilt, melt, ore, fill=1.0):
    """Clay crucible centred at (x, y), tilted (degrees, + towards the right/forward). melt 0 lumps .. 1 molten."""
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


# ------------------------------------------------------------------ smelting station

FURN = (58, 44)  # furnace's front-left foot (scene coords)
MOULD = (42, 43)  # mould's centre (scene coords)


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
    # mouth (on the left face, facing the worker)
    d.rectangle([x - 2, b - 18, x + 8, b - 8], fill=OUTLINE)
    d.rectangle([x - 1, b - 17, x + 7, b - 9], fill=hexc("#1a1210"))
    for i, col in enumerate(("#e2512b", "#f59a2f", "#ffe27a")):
        hh = 4 + i * 1 + flame
        d.rectangle([x + i, b - 9 - max(1, hh - i * 2), x + 7 - i, b - 9], fill=hexc(col))
    glow(img, x + 3, b - 13, 10 + 4 * heat, (255, 150, 60), 40 + 60 * heat)
    # smoke from the chimney
    d.point((x + 9, b - 34 - flame), fill=(160, 150, 140, 140))


def mould(img, fill=0.0, h=0.0, bar=None, steam=0):
    d = ImageDraw.Draw(img)
    x, y = MOULD
    d.rectangle([x - 8, y - 1, x + 8, y + 1], fill=hexc("#6a625a"))  # stone block
    d.rectangle([x - 7, y - 5, x + 7, y - 1], fill=OUTLINE)
    d.rectangle([x - 6, y - 4, x + 6, y - 2], fill=hexc("#5a5e66"))
    d.line([(x - 6, y - 4), (x + 6, y - 4)], fill=hexc("#8a8e96"))
    if bar is not None:
        img.alpha_composite(bar, (x - 7, y - 11))
    elif fill > 0:
        d.rectangle([x - 5, y - 2 - int(fill), x - 5 + int(10 * min(1, fill * 1.4)), y - 2], fill=heat_col(h))
    for k in range(steam):
        sx = x - 3 + k * 3
        d.point((sx, y - 8 - k * 2), fill=(230, 225, 220, 170 - k * 40))
        d.point((sx + 1, y - 10 - k * 3), fill=(230, 225, 220, 120 - k * 30))


def smelt_frames(bar_item, ore):
    """(worker+target scene frames) for one smelt: 5 progress frames, then 4 on completion, then 2 rest."""
    bg = background(hearth=False)
    bar = anim.item_small(bar_item, 14)
    frames = []
    # progress: the crucible sits in the furnace mouth; the ore melts, the furnace roars
    for i in range(5):
        img = bg.crop((24, 0, 24 + W, 48))
        furnace(img, (0, 1, 2, 1, 2)[i], i / 4)
        mould(img)
        body = worker_body((0, 0, 1, 1, 0)[i])
        img.alpha_composite(body, (X0, 0))
        d = ImageDraw.Draw(img)
        sx, sy = X0 + 17, 29
        tip = (FURN[0] + 1, 34 + (i % 2))
        hx, hy = arm_to(d, sx, sy, *tip)
        tongs(d, hx, hy, tip[0] - 1, tip[1])
        crucible(img, tip[0] + 2, tip[1] - 1, 0, melt=i / 4, ore=ore)
        x, b = FURN
        for k, col in enumerate(("#e2512b", "#f59a2f", "#ffe27a")):  # flames in front of the crucible's foot
            for fx in range(x - 1 + k, x + 8 - k, 2):
                fh = 2 + ((fx + i) % 3) - k
                d.line([(fx, b - 9), (fx, b - 9 - max(0, fh))], fill=hexc(col))
        frames.append(img)
    # completion: lift out, pour, fill, cool
    seq = [((46, 27), 10, 0.0, 0.0), ((40, 29), 70, 0.5, 0.95), ((40, 29), 95, 1.0, 0.85), ((44, 28), 5, 1.0, 0.6)]
    for k, (tip, tilt, fill, h) in enumerate(seq):
        img = bg.crop((24, 0, 24 + W, 48))
        furnace(img, 1, 0.5)
        mould(img, fill=fill * 3, h=h, steam=3 if k == 3 else 0)
        if k == 3:  # the poured bar, still glowing
            mould(img, bar=heated(bar, 0.5, 0.75), steam=3)
        img.alpha_composite(worker_body(), (X0, 0))
        d = ImageDraw.Draw(img)
        hx, hy = arm_to(d, X0 + 17, 29, *tip)
        tongs(d, hx, hy, tip[0] - 1, tip[1])
        crucible(img, tip[0] + 2, tip[1] - 1, tilt, melt=1.0, ore=ore, fill=1 - fill * 0.9)
        if 1 <= k <= 2:  # the molten stream
            lx, ly = tip[0] + 5, tip[1] + 2
            d.line([(lx, ly), (lx - 1, MOULD[1] - 3)], fill=heat_col(0.9), width=2 if k == 1 else 1)
            d.point((lx - 2, MOULD[1] - 4), fill=heat_col(1.0))
            anim.burst(img, MOULD[0], MOULD[1] - 3, k + 1, [heat_col(1.0), heat_col(0.7)], n=6, speed=1.6, grav=0.5, size=1, seed=4 + k)
        frames.append(img)
    # rest: the bar cools to its own colour and gleams (the loot rises from here)
    for k, (h, mix) in enumerate(((0.3, 0.4), (0.0, 0.0))):
        img = bg.crop((24, 0, 24 + W, 48))
        furnace(img, k, 0.4)
        b = heated(bar, h, mix)
        if k == 1:
            dd = ImageDraw.Draw(b)
            dd.line([(4, 5), (6, 3)], fill=(255, 255, 255, 230))
        mould(img, bar=b, steam=2 - k)
        body = worker_body(k)
        img.alpha_composite(body, (X0, 0))
        d = ImageDraw.Draw(img)
        hx, hy = arm_to(d, X0 + 17, 29, X0 + 24, 40)
        tongs(d, hx, hy, X0 + 22, 43)
        frames.append(img)
    return frames


# ------------------------------------------------------------------ smithing at the anvil

ANV = (X0 + OFF + anim.PIVOT[0], 44)  # anvil base centre (scene coords)


def anvil(img):
    d = ImageDraw.Draw(img)
    cx, base = ANV
    iron, dark = hexc("#4b4f57"), hexc("#2c2f35")
    d.rectangle([cx - 6, base - 6, cx + 5, base], fill=OUTLINE)
    d.rectangle([cx - 5, base - 5, cx + 4, base - 1], fill=hexc("#6a4a30"))  # wooden stump
    d.line([(cx - 3, base - 5), (cx - 3, base - 1)], fill=hexc("#5a3b25"))
    d.polygon([(cx - 14, base - 14), (cx + 12, base - 14), (cx + 9, base - 9), (cx - 7, base - 9), (cx - 9, base - 11)], fill=OUTLINE)
    d.polygon([(cx - 13, base - 13), (cx + 11, base - 13), (cx + 8, base - 10), (cx - 7, base - 10), (cx - 9, base - 12)], fill=iron)
    d.line([(cx - 12, base - 13), (cx + 10, base - 13)], fill=shade(iron, 1.5))
    d.rectangle([cx - 4, base - 9, cx + 3, base - 6], fill=dark)
    # quench tub at the right, a wisp of steam over it
    tx = cx + 16
    d.rectangle([tx - 5, base - 9, tx + 5, base], fill=OUTLINE)
    d.rectangle([tx - 4, base - 8, tx + 4, base - 1], fill=hexc("#7a5130"))
    d.line([(tx - 4, base - 5), (tx + 4, base - 5)], fill=hexc("#4b4f57"))
    d.line([(tx - 4, base - 8), (tx + 4, base - 8)], fill=hexc("#3a6a8a"))


def tub_steam(img, t, big=False):
    d = ImageDraw.Draw(img)
    tx, y = ANV[0] + 16, ANV[1] - 10
    n = 5 if big else 2
    for k in range(n):
        x = tx - 3 + (k * 7 + t * 3) % 7
        yy = y - (t * 2 + k * 3) % 10
        a = 200 if big else 110
        d.point((x, yy), fill=(230, 228, 225, a - k * 20))
        if big:
            d.point((x + 1, yy - 1), fill=(230, 228, 225, a - k * 30))


def workpiece(img, item, h, mix, squash=0):
    spr = anim.item_small(item, 14)
    if squash:
        spr = spr.resize((spr.width + 2, spr.height - 2), Image.NEAREST)
    p = heated(spr, h, mix)
    cx, base = ANV
    img.alpha_composite(p, (cx - 7 - squash, base - 25 + squash * 2))
    if mix > 0.3:
        glow(img, cx, base - 17, 9, heat_col(h), 50 + 60 * h)


def streaks(img, t, seed=9, n=12):
    """Spark streaks: short lines flying out and falling (bigger and brighter than the current 1px dots)."""
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    cx, cy = ANV[0] - 4, ANV[1] - 17
    for k in range(n):
        ang = math.radians(rnd.uniform(195, 345))
        sp = rnd.uniform(2.2, 4.2)
        x0 = cx + math.cos(ang) * sp * t
        y0 = cy + math.sin(ang) * sp * t + 0.55 * t * t
        x1 = cx + math.cos(ang) * sp * (t - 0.7)
        y1 = cy + math.sin(ang) * sp * (t - 0.7) + 0.55 * (t - 0.7) ** 2
        col = heat_col(1.0 - t * 0.18 - (k % 3) * 0.08)
        d.line([(x1, y1), (x0, y0)], fill=col)


def flash(img, r):
    d = ImageDraw.Draw(img)
    cx, cy = ANV[0] - 4, ANV[1] - 17
    for a in range(0, 360, 45):
        ln = r if a % 90 == 0 else r * 0.6
        d.line([(cx, cy), (cx + math.cos(math.radians(a)) * ln, cy + math.sin(math.radians(a)) * ln)], fill=(255, 250, 220, 255))
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(255, 255, 255, 255))


def smith_frames(item):
    bg = background()
    body = anim.player_clips("player", None, "smith")["smith"]
    frames = []
    # progress: the hammer rises; the blank glows white-hot and dims a little as it waits
    for i in range(5):
        img = bg.crop((24, 0, 24 + W, 48))
        anvil(img)
        tub_steam(img, i)
        workpiece(img, item, 0.95 - i * 0.08, 0.9)
        img.alpha_composite(body[i], (X0, 0))
        d = ImageDraw.Draw(img)
        tongs(d, X0 + 22, 34, ANV[0] - 11, ANV[1] - 16)  # off hand holds the piece
        frames.append(img)
    # completion: strike flash + streaks, the piece takes its shape and cools, a quench hiss, a gleam
    for k in range(4):
        img = bg.crop((24, 0, 24 + W, 48))
        anvil(img)
        tub_steam(img, k + 5, big=k >= 2)
        h, mix = ((1.0, 1.0), (0.6, 0.75), (0.3, 0.4), (0.0, 0.0))[k]
        workpiece(img, item, h, mix, squash=1 if k == 0 else 0)
        img.alpha_composite(body[min(5 + k, 6)], (X0, 0))
        d = ImageDraw.Draw(img)
        tongs(d, X0 + 22, 34, ANV[0] - 11, ANV[1] - 16)
        if k == 0:
            flash(img, 6)
        streaks(img, k + 1)
        if k == 3:
            cx, base = ANV
            d.line([(cx - 4, base - 22), (cx - 1, base - 25)], fill=(255, 255, 255, 240))
            d.point((cx + 3, base - 21), fill=(255, 255, 255, 220))
        frames.append(img)
    return frames


# ------------------------------------------------------------------ output

def label_strip(rows, out):
    """rows: [(title, [frames])] at 3x, frames 80x48, with progress/completion markers."""
    S = 3
    fw = W * S + 6
    ncol = max(len(f) for _, f in rows)
    head = 22
    sheet = Image.new("RGBA", (fw * ncol + 8, sum(head + 48 * S + 10 for _ in rows) + 4), (27, 20, 16, 255))
    d = ImageDraw.Draw(sheet)
    y = 4
    for title, fr in rows:
        d.text((8, y + 4), title, fill=(226, 184, 90, 255))
        for i, f in enumerate(fr):
            x = 4 + i * fw
            sheet.alpha_composite(f.resize((W * S, 48 * S), Image.NEAREST), (x, y + head))
            d.rectangle([x - 1, y + head - 1, x + W * S, y + head + 48 * S], outline=(138, 106, 44, 255))
            tag = "progress %d" % (i + 1) if i < 5 else ("done %d" % (i - 4) if i < 9 else "rest")
            d.text((x + 4, y + head + 48 * S - 12), tag, fill=(232, 220, 196, 200))
        y += head + 48 * S + 10
    sheet.save(out)
    print(out)


def gif(frames, out, holds=None):
    S = 4
    big = [f.resize((W * S, 48 * S), Image.NEAREST).convert("RGB") for f in frames]
    holds = holds or [140] * len(big)
    big[0].save(out, save_all=True, append_images=big[1:], duration=holds, loop=0)
    print(out)


def current_frames(node):
    bg = Image.open(os.path.join(current.A, "bg_smithing.png")).convert("RGBA")
    w, idle, hit = current.strip("player_smith"), current.strip(node + "_idle"), current.strip(node + "_hit")
    return [current.scene(bg, idle[i % 2], w[i], w=W) for i in range(5)] + [current.scene(bg, hit[i], w[min(5 + i, 6)], w=W) for i in range(4)]


if __name__ == "__main__":
    smelt = smelt_frames("bar_iron", "#a5624d")
    smith = smith_frames("steel_sword")
    plate = smith_frames("bronze_platebody")
    label_strip([("CURRENT  -  Smelt Iron Bar (a bar hammered on the anvil)", current_frames("smelt_iron")),
                 ("PROPOSED  -  Smelt Iron Bar: furnace, crucible on tongs, pour into a mould, the bar cools", smelt)],
                os.path.join(HERE, "smelt.png"))
    label_strip([("CURRENT  -  Steel Sword (the finished sword glows on the anvil)", current_frames("smith_steel_sword")),
                 ("PROPOSED  -  Steel Sword: a white-hot blank held in tongs, strike flash, streak sparks, cools to steel and gleams", smith),
                 ("PROPOSED  -  Bronze Platebody (same, any item)", plate)],
                os.path.join(HERE, "smith.png"))
    gif(smelt, os.path.join(HERE, "smelt.gif"), [160] * 5 + [140, 220, 220, 260, 300, 400])
    gif(smith, os.path.join(HERE, "smith.gif"), [150] * 4 + [90] + [120, 160, 200, 400])
    gif(current_frames("smith_steel_sword"), os.path.join(HERE, "current.gif"), [150] * 4 + [90] + [120, 160, 200, 400])
