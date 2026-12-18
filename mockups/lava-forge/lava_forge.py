"""Mockup: Smithing backdrop - an underground forge harnessing a lava stream.
Lava pours from a crack in the cave wall into a basin, an iron sluice gate lets it into a stone channel that runs
behind the work area; its flow turns an iron wheel that drives the bellows, and a spout feeds the furnace's firebox.
Drawn at the game's backdrop size (128x48), shown scaled up. Run: python3 lava_forge.py"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ANIM = os.path.join(ROOT, "Assets", "Resources", "Art", "Anim")
W, H = 128, 48
FLOOR = H - 8
CH_TOP, CH_BOT = 21, 27          # the channel's lava band
LAVA = ["#7a1a0c", "#c2361a", "#e8602a", "#f59a2f", "#ffd36a", "#fff2b0"]


def hx(s, a=255):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3],)


def glow(img, cx, cy, r, col, alpha):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (alpha,))
    g = g.filter(ImageFilter.GaussianBlur(r / 2.2))
    img.alpha_composite(g)


def rock(img, seed=3):
    """Dark basalt cave wall: blocky value noise, lit tops, a lip of stalactites."""
    px = img.load()
    rnd = random.Random(seed)
    g = [[rnd.random() for _ in range(17)] for _ in range(7)]
    g2 = [[rnd.random() for _ in range(33)] for _ in range(13)]

    def n(x, y):
        def s(grid, nx, ny):
            fx, fy = x / W * nx, y / H * ny
            x0, y0 = int(fx) % nx, min(int(fy), ny - 1)
            tx, ty = fx - int(fx), fy - int(fy)
            x1 = (x0 + 1) % nx
            a = grid[y0][x0] * (1 - tx) + grid[y0][x1] * tx
            b = grid[y0 + 1][x0] * (1 - tx) + grid[y0 + 1][x1] * tx
            return a * (1 - ty) + b * ty
        return .7 * s(g, 16, 6) + .3 * s(g2, 32, 12)
    shades = [hx(c) for c in ("#140f0e", "#1b1413", "#231a18", "#2c211d", "#352722")]
    N = [[n(x, y) for x in range(W)] for y in range(H)]
    for y in range(H):
        for x in range(W):
            k = max(0, min(4, int((N[y][x] - .2) / .6 * 5)))
            if y < 8:
                k = max(0, k - 1)
            c = shades[k]
            if y and N[y][x] - N[y - 1][x] > .03:
                c = shade(c, 1.2)
            if y < H - 1 and N[y + 1][x] - N[y][x] > .035:
                c = shade(c, .72)
            px[x, y] = c
    d = ImageDraw.Draw(img)
    for x in range(0, W, 9):  # stalactites
        ln = 2 + (x * 7) % 5
        d.polygon([(x, 0), (x + 4, 0), (x + 2, ln)], fill=hx("#100c0b"))
        d.point((x + 1, 1), fill=hx("#3a2b25"))


def cracks(d, seed=5):
    """Hairline cracks in the wall with lava light seeping through."""
    rnd = random.Random(seed)
    for sx, sy in ((30, 6), (62, 9), (118, 30), (8, 31)):
        x, y = sx, sy
        for _ in range(rnd.randint(5, 9)):
            d.point((x, y), fill=hx("#c2361a"))
            x += rnd.choice((-1, 0, 1))
            y += 1


def falls(img, d, t):
    """Lava pouring from a cleft in the right wall into a stone basin."""
    d.polygon([(104, 0), (118, 0), (116, 6), (106, 6)], fill=hx("#0c0908"))  # the cleft
    for y in range(4, 21):
        half = 1 if y < 9 else 2
        wob = int(round(math.sin((y + t * 3) * 0.9) * 0.6))
        for x in range(111 - half, 112 + half + 1):
            edge = x in (111 - half, 112 + half)
            k = (y * 2 - t * 4 + x * 5) % 11
            col = LAVA[1] if edge else (LAVA[5] if k == 0 else LAVA[4] if k < 4 else LAVA[3])
            d.point((x + (wob if edge else 0), y), fill=hx(col))
    for k, (sx, sy) in enumerate(((107, 18), (116, 17), (105, 16), (118, 19))):  # splash crown
        if (k + t) % 3:
            d.point((sx, sy), fill=hx(LAVA[4]))
    # basin: rough stone lip
    d.rectangle([100, 16, 124, 30], fill=hx("#3a3532"))
    d.line([(100, 16), (124, 16)], fill=hx("#6a625a"))
    d.rectangle([102, 18, 122, 27], fill=hx(LAVA[2]))
    d.rectangle([96, CH_TOP, 126, CH_BOT], fill=hx(LAVA[2]))  # opens into the channel both ways
    for k in range(4):
        bx = 104 + ((k * 5 + t * 3) % 17)
        d.point((bx, 22 + k % 3), fill=hx(LAVA[4]))
    d.point((112, 21), fill=hx(LAVA[5]))
    d.point((111, 21), fill=hx(LAVA[5]))
    for x in range(100, 125, 6):  # stone blocks
        d.line([(x, 28), (x, 30)], fill=hx("#2a2624"))


def channel(img, d, t):
    """Stone-lined channel running left from the basin, lava sliding along it."""
    d.rectangle([0, CH_TOP - 2, W, CH_BOT + 3], fill=hx("#3a3532"))  # stonework
    d.line([(0, CH_TOP - 2), (W, CH_TOP - 2)], fill=hx("#6a625a"))
    for x in range(0, W, 8):
        d.line([(x, CH_BOT + 1), (x, CH_BOT + 3)], fill=hx("#2a2624"))
    d.line([(0, CH_BOT + 3), (W, CH_BOT + 3)], fill=hx("#24201e"))
    for y in range(CH_TOP, CH_BOT + 1):  # lava, banded deep at the walls, bright mid-stream
        mid = abs(y - (CH_TOP + CH_BOT) / 2) / ((CH_BOT - CH_TOP) / 2)
        base = LAVA[3] if mid < .4 else LAVA[2] if mid < .8 else LAVA[1]
        d.line([(0, y), (W, y)], fill=hx(base))
    rnd = random.Random(11)
    for _ in range(14):  # flow streaks moving left
        x0, y0, ln = rnd.randrange(0, 160), rnd.randint(CH_TOP + 1, CH_BOT - 1), rnd.randint(3, 7)
        for x in ((x0 - t * 4) % W, (x0 - t * 4) % W - W):  # wraps, so the tiles meet
            d.line([(x, y0), (x + ln, y0)], fill=hx(LAVA[4]))
            d.point((x, y0), fill=hx(LAVA[5]))
    for _ in range(6):  # cooled crust plates drifting on top
        x0, y0 = rnd.randrange(0, 160), rnd.choice((CH_TOP, CH_BOT))
        for x in ((x0 - t * 4) % W, (x0 - t * 4) % W - W):
            d.line([(x, y0), (x + 2, y0)], fill=hx("#4a1a10"))


def sluice(d):
    """Iron sluice gate between basin and channel, raised on its rack so the lava runs under it."""
    gx = 92
    for x in (gx - 1, gx + 6):  # posts standing in the channel walls
        d.rectangle([x, 8, x + 1, CH_TOP - 2], fill=hx("#24262b"))
        d.rectangle([x, CH_BOT + 1, x + 1, CH_BOT + 3], fill=hx("#24262b"))
    d.rectangle([gx - 2, 7, gx + 8, 8], fill=hx("#3e424a"))  # header
    d.rectangle([gx + 1, 10, gx + 5, CH_TOP - 3], fill=hx("#5c616b"))  # gate plate, raised
    d.line([(gx + 1, CH_TOP - 3), (gx + 5, CH_TOP - 3)], fill=hx("#8a2a14"))  # its hot lower edge
    d.point((gx + 3, 12), fill=hx("#8c929c"))
    d.line([(gx + 3, 2), (gx + 3, 7)], fill=hx("#4a4e56"))  # rack
    d.ellipse([gx + 6, 1, gx + 10, 5], outline=hx("#6a707a"))  # crank wheel
    d.point((gx + 8, 3), fill=hx("#8c929c"))


def wheel(d, t, cx=78, cy=CH_TOP - 2, r=8):
    """Iron paddle wheel whose lower paddles dip into the flow: it turns a belt up to the overhead shaft."""
    a0 = -t * math.pi / 8
    d.line([(cx, cy), (cx, 6)], fill=hx("#5a3b25"))  # belt up to the shaft pulley
    d.line([(cx + 2, cy), (cx + 2, 6)], fill=hx("#3e2a19"))
    d.ellipse([cx - 2, 3, cx + 4, 9], fill=hx("#4a4e56"))
    d.point((cx + 1, 6), fill=hx("#8c929c"))
    d.line([(cx - 2, 6), (26, 6)], fill=hx("#24262b"), width=2)  # overhead shaft to the bellows
    for bx in (36, 56):  # hangers
        d.line([(bx, 0), (bx, 5)], fill=hx("#24262b"))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=hx("#3e424a"), width=2)
    for k in range(8):
        a = a0 + k * math.pi / 4
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([(cx, cy), (ex, ey)], fill=hx("#4a4e56"))
        qx, qy = cx + (r + 2) * math.cos(a), cy + (r + 2) * math.sin(a)
        d.line([(ex, ey), (qx, qy)], fill=hx("#6a707a"), width=2)
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=hx("#8c929c"))
    d.point((cx, cy), fill=hx("#24262b"))
    for y in range(CH_TOP + 2, CH_BOT + 1):  # the flow closes over the lower paddles
        mid = abs(y - (CH_TOP + CH_BOT) / 2) / ((CH_BOT - CH_TOP) / 2)
        d.line([(cx - r - 3, y), (cx + r + 3, y)], fill=hx(LAVA[3] if mid < .4 else LAVA[2] if mid < .8 else LAVA[1]))
    for k in range(5):  # splash where the paddles bite
        sx = cx - 6 + ((k * 5 + t * 3) % 13)
        d.point((sx, CH_TOP + 1 - (k + t) % 2), fill=hx(LAVA[4]))
    d.point((cx - r - 2, CH_TOP), fill=hx(LAVA[5]))


def bellows(d, t):
    """Great leather bellows worked by the shaft, nozzle down toward the furnace."""
    open_ = 2 + int(2 * (1 + math.sin(t * math.pi / 2)) / 2)
    bx, by = 18, 10
    d.line([(26, 6), (bx + 6, by - 1)], fill=hx("#24262b"))  # crank arm
    d.polygon([(bx - 8, by - open_), (bx + 7, by - 1), (bx + 7, by + 1), (bx - 8, by + open_ + 2)],
              fill=hx("#6b3f24"))
    d.line([(bx - 8, by - open_), (bx + 7, by - 1)], fill=hx("#8a5a32"))
    d.rectangle([bx - 10, by - open_ - 1, bx - 8, by + open_ + 3], fill=hx("#4a3220"))
    d.line([(bx + 7, by), (bx + 11, by + 7)], fill=hx("#4a4e56"), width=2)  # nozzle
    d.point((bx + 11, by + 8), fill=hx("#8c929c"))


def spout(img, d, t):
    """The channel ends in an iron spout pouring into a firebox grate set in the floor (feeds the furnace)."""
    # iron feed pipes from the channel's underside down into the floor
    for x in (24, 40):
        d.rectangle([x, CH_BOT + 4, x + 3, FLOOR], fill=hx("#3e424a"))
        d.line([(x, CH_BOT + 4), (x, FLOOR)], fill=hx("#5c616b"))
        d.rectangle([x - 1, CH_BOT + 4, x + 4, CH_BOT + 5], fill=hx("#24262b"))
        d.rectangle([x - 1, FLOOR - 2, x + 4, FLOOR - 1], fill=hx("#24262b"))
        d.point((x + 2, CH_BOT + 10 + (t % 3) * 3), fill=hx("#c2361a"))  # hot seam showing
    d.rectangle([4, FLOOR - 1, 60, FLOOR], fill=hx("#24262b"))  # floor duct cover


def floor(img, d, t):
    d.rectangle([0, FLOOR, W, H], fill=hx("#2a2422"))
    d.line([(0, FLOOR), (W, FLOOR)], fill=hx("#4a403a"))
    for x in range(0, W, 16):
        d.line([(x + (x // 16) % 2 * 4, FLOOR + 1), (x + (x // 16) % 2 * 4, H)], fill=hx("#1c1817"))
    rnd = random.Random(21)
    for _ in range(5):  # cooled lava veins in the floor, faintly glowing
        x, y = rnd.randrange(W), rnd.randint(FLOOR + 2, H - 1)
        for _ in range(rnd.randint(4, 8)):
            d.point((x % W, y), fill=hx("#8a2a14" if (x + t) % 4 else "#c2361a"))
            x += 1
            y = max(FLOOR + 2, min(H - 1, y + rnd.choice((-1, 0, 1))))
    for k in range(3):  # embers drifting up
        ex = (20 + k * 41 + t * 2) % W
        ey = CH_TOP - 3 - ((t * 2 + k * 7) % 14)
        d.point((ex, ey), fill=hx(LAVA[4]))


def backdrop(t=0):
    img = Image.new("RGBA", (W, H))
    rock(img)
    d = ImageDraw.Draw(img)
    cracks(d)
    channel(img, d, t)
    falls(img, d, t)
    sluice(d)
    bellows(d, t)
    wheel(d, t)
    spout(img, d, t)
    floor(img, d, t)
    flick = 1 + 0.08 * math.sin(t * 1.7)
    glow(img, 112, 18, 16, (245, 110, 40), int(70 * flick))
    glow(img, 50, 24, 30, (230, 90, 30), int(45 * flick))
    glow(img, 10, 24, 18, (230, 90, 30), int(35 * flick))
    return img


def scene(bg, s=6):
    """The new backdrop with the smelting furnace and the smith in front, as the work scene puts them."""
    c = bg.copy()
    try:
        fur = Image.open(os.path.join(ANIM, "smelt_bronze_idle.png")).convert("RGBA").crop((0, 0, 48, 48))
        pl = Image.open(os.path.join(ANIM, "..", "Outfits", "knight", "Anim", "player_smith_idle.png")).convert(
            "RGBA").crop((0, 0, 48, 48))
        c.alpha_composite(fur, (40, 0))
        c.alpha_composite(pl, (30, 0))
    except OSError as e:
        print("no sprites:", e, file=sys.stderr)
    return c.resize((W * s, H * s), Image.NEAREST)


if __name__ == "__main__":
    s = 6
    bg = backdrop(0)
    bg.save(os.path.join(HERE, "bg_smithing_lava.png"))
    bg.resize((W * s, H * s), Image.NEAREST).save(os.path.join(HERE, "backdrop.png"))
    scene(bg, s).save(os.path.join(HERE, "scene.png"))
    frames = [backdrop(t).resize((W * 4, H * 4), Image.NEAREST) for t in range(8)]
    frames[0].save(os.path.join(HERE, "flow.gif"), save_all=True, append_images=frames[1:], duration=140, loop=0)
    old = Image.open(os.path.join(ANIM, "bg_smithing.png")).convert("RGBA")
    pair = Image.new("RGBA", (W * 4, H * 8 + 12), hx("#1b1410"))
    pair.alpha_composite(old.resize((W * 4, H * 4), Image.NEAREST), (0, 0))
    pair.alpha_composite(bg.resize((W * 4, H * 4), Image.NEAREST), (0, H * 4 + 12))
    pair.save(os.path.join(HERE, "before_after.png"))


def fullscreen(bg, width=1600, s=3):
    """The scene as a wide (fullscreen) skill panel shows it: the 128x48 backdrop repeats every 384px."""
    big = bg.resize((W * s, H * s), Image.NEAREST)
    out = Image.new("RGBA", (width, H * s))
    for x in range(0, width, W * s):
        out.alpha_composite(big, (x, 0))
    fg = Image.new("RGBA", (W, H))
    try:
        fur = Image.open(os.path.join(ANIM, "smelt_bronze_idle.png")).convert("RGBA").crop((0, 0, 48, 48))
        pl = Image.open(os.path.join(ANIM, "..", "Outfits", "knight", "Anim", "player_smith_idle.png")).convert(
            "RGBA").crop((0, 0, 48, 48))
        fg.alpha_composite(fur, (40, 0))
        fg.alpha_composite(pl, (30, 0))
    except OSError:
        pass
    out.alpha_composite(fg.resize((W * s, H * s), Image.NEAREST), (12, 0))
    return out


if __name__ == "__main__":
    fullscreen(backdrop(0)).save(os.path.join(HERE, "fullscreen.png"))
    if len(sys.argv) > 1:  # an older backdrop PNG, for comparison
        fullscreen(Image.open(sys.argv[1]).convert("RGBA")).save(os.path.join(HERE, "fullscreen_v1.png"))
