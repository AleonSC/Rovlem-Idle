"""Edge-of-the-world (one sea gate, The Crack, on the east rim, rows 20-23) mockup art: the ice wall ringing the 60x45 world, the firmament beyond it, and 32x32 sprites.

rim.png is the world plus 4 tiles on every side (10 px a tile, like big_world.png): transparent over the world,
the ice wall on the ring of tiles just outside it, the firmament (a starry glass dome) beyond.
"""
import math, random
from PIL import Image

T, M, C, R = 10, 4, 60, 45
W, H = (C + 2 * M) * T, (R + 2 * M) * T
rnd = random.Random(7)


def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def h2(x, y, s):
    v = (x * 374761393 + y * 668265263 + s * 982451653) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0xFFFFFFFF) / 4294967295


def vn(x, y, cell, s):
    gx, gy = x / cell, y / cell
    x0, y0 = math.floor(gx), math.floor(gy)
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = h2(x0, y0, s), h2(x0 + 1, y0, s), h2(x0, y0 + 1, s), h2(x0 + 1, y0 + 1, s)
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


ICE = [hexc(c) for c in ("#5d86a6", "#8fb4cc", "#bcd8e8", "#dcedf6", "#f4fbff")]  # crack .. highlight
SKY = [hexc(c) for c in ("#070b1c", "#0c1630", "#16244a", "#243a6a")]


def rim():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    x0, y0, x1, y1 = M * T, M * T, M * T + C * T, M * T + R * T  # the world's own rectangle
    for y in range(H):
        for x in range(W):
            # distance outside the world rectangle (0 inside)
            dx = max(x0 - x, x - (x1 - 1), 0)
            dy = max(y0 - y, y - (y1 - 1), 0)
            d = max(dx, dy)
            # the wall's inner face juts into the world by a few px, broken up by noise into ice spikes
            jag = vn(x, y, 4, 3) * 5 + (2 if h2(x // 3, y // 3, 9) > 0.7 else 0)
            inside = min(x - x0, x1 - 1 - x, y - y0, y1 - 1 - y)
            if d == 0 and inside >= jag:
                if inside < jag + 3:  # the wall's shadow on the ground or sea at its foot
                    r0, g0, b0, a0 = 0, 0, 0, 0
                    px[x, y] = (8, 16, 30, 120 if inside < jag + 2 else 60)
                continue
            gap = x >= x1 and y0 + 20 * T <= y < y0 + 24 * T  # The Crack: a sea gate in the east wall
            if gap and d <= 22:
                n = vn(x, y, 4, 61)
                col = hexc("#2c5c7c") if n < 0.55 else hexc("#1e4260")
                if h2(x, y, 62) > 0.95: col = hexc("#588ca8")
                if d >= 21: col = hexc("#e8f6ff") if h2(x, y, 63) > 0.3 else hexc("#9fe0ff")  # where sea meets sky
                elif d >= 19: col = hexc("#9fe0ff") if h2(x, y, 64) > 0.5 else hexc("#588ca8")
                px[x, y] = col
                continue
            edge = x >= x1 and (y0 + 20 * T - 3 <= y < y0 + 20 * T or y0 + 24 * T <= y < y0 + 24 * T + 3)
            if edge and d <= 11:
                px[x, y] = ICE[4]
                continue
            if d <= 11:  # the wall (a tile and a bit thick)
                n = vn(x, y, 5, 11) * 0.6 + vn(x, y, 2, 12) * 0.4
                t = 1 - d / 11 if d > 0 else 1.0  # brighter at its inner (sunlit) face
                k = min(4, max(0, int(n * 3 + t * 2.2)))
                # vertical cracks and ledges: lines that run along the wall
                along = y if dx >= dy else x
                if h2(along // 2, 0, 21) > 0.86 and 2 < d < 10:
                    k = 0 if h2(along, d, 22) > 0.3 else 1
                if d in (4, 8) and h2(x + y, d, 23) > 0.55:
                    k = max(0, k - 1)
                if d == 0 or d == 1:
                    k = 4 if h2(x, y, 24) > 0.5 else 3
                col = ICE[k]
                if d >= 10:  # its outer edge glows faintly where it meets the sky
                    col = hexc("#9fe0ff")
                px[x, y] = col
                continue
            # the firmament: darker further out, with a glassy sheen and stars
            f = min(1, (d - 11) / 28)
            base = SKY[3] if f < 0.12 else SKY[2] if f < 0.35 else SKY[1] if f < 0.75 else SKY[0]
            if f < 0.35 and h2(x, y, 31) < 0.25:
                base = SKY[2] if base == SKY[3] else SKY[1]
            col = base
            # diagonal glass glints
            g = (x + y) % 90
            if g < 2 and vn(x, y, 14, 33) > 0.55:
                col = hexc("#5a78b0")
            # the dome's seam: a thin bright line a little out from the wall
            if d == 16 and h2(x, y, 34) > 0.25:
                col = hexc("#3e5c96")
            s = h2(x, y, 35)
            if s > 0.993:
                col = hexc("#fff6d8")
            elif s > 0.985:
                col = hexc("#9db4e8")
            px[x, y] = col
    # a few bigger four-point stars
    for _ in range(40):
        side = rnd.randrange(4)
        if side == 0: x, y = rnd.randrange(W), rnd.randrange(2, 22)
        elif side == 1: x, y = rnd.randrange(W), rnd.randrange(H - 22, H - 2)
        elif side == 2: x, y = rnd.randrange(2, 22), rnd.randrange(H)
        else: x, y = rnd.randrange(W - 22, W - 2), rnd.randrange(H)
        for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + ox < W and 0 <= y + oy < H:
                px[x + ox, y + oy] = hexc("#fff6d8") if (ox, oy) == (0, 0) else hexc("#b8c8f0")
    img.save("rim.png")


def sprite(name, draw):
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw(im.load())
    im.save(name + ".png")


def ice_wall(p):
    # a tall ice cliff with jagged tops, snow at its foot, a tiny surveyor's flag planted in front
    for x in range(32):
        top = 4 + int(h2(x // 3, 0, 41) * 6) + (2 if x % 7 == 3 else 0)
        for y in range(top, 27):
            k = 2 + (1 if h2(x, y, 42) > 0.6 else 0)
            if x < 4 or (x > 26): k -= 1
            if h2(x // 2, 0, 43) > 0.82: k = 0 if y > top + 2 else 1
            if y == top: k = 4
            if y in (14, 21) and h2(x, y, 44) > 0.5: k = max(0, k - 1)
            p[x, y] = ICE[max(0, min(4, k))]
        for y in range(27, 32):
            p[x, y] = hexc("#e9f1f6") if h2(x, y, 45) > 0.3 else hexc("#c6d6e2")
    for y in range(20, 29): p[8, y] = hexc("#5a3e26")
    for y in range(20, 24):
        for x in range(9, 9 + (24 - y)): p[x, y] = hexc("#c2483f")


def firmament(p):
    # a slice of the dome: dark glass, stars, and a crack where something bonked it
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - 16, y - 34)
            if d > 31: continue
            f = d / 31
            col = SKY[3] if f > 0.9 else SKY[2] if f > 0.6 else SKY[1]
            if (x + y) % 11 == 0 and f < 0.85: col = hexc("#3e5c96")
            if h2(x, y, 51) > 0.96: col = hexc("#fff6d8")
            if f > 0.96: col = hexc("#9fe0ff")
            p[x, y] = col
    for (x, y) in ((16, 6), (15, 7), (17, 7), (14, 8), (18, 9), (13, 9), (19, 10), (12, 11), (16, 8), (16, 9), (17, 11), (15, 10)):
        p[x, y] = hexc("#e8f4ff")


def flat_pebble(p):
    # a perfectly, suspiciously flat pebble: a disc with a dead-level top and a ruler-straight edge
    for y in range(32):
        for x in range(32):
            e = ((x - 16) / 12.5) ** 2 + ((y - 14) / 6.5) ** 2
            if e <= 1:
                p[x, y] = hexc("#b4ad9e") if e < 0.55 else hexc("#9a9488")
                if h2(x, y, 71) > 0.9: p[x, y] = hexc("#8a8478")
            elif ((x - 16) / 12.5) ** 2 <= 1 and 14 <= y <= 17 + 0 and y - 14 <= 3 and (((x - 16) / 12.5) ** 2 + ((y - 3 - 14) / 6.5) ** 2) <= 1:
                p[x, y] = hexc("#6e695f")
    for x in range(9, 13): p[x, 11] = hexc("#d6d0c2")


def firm_chip(p):
    # a shard of firmament glass, stars still in it
    pts = [(16, 3), (26, 12), (20, 28), (8, 22), (6, 11)]
    def inside(x, y):
        s = 0
        for i in range(len(pts)):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % len(pts)]
            if (bx - ax) * (y - ay) - (by - ay) * (x - ax) < 0: return False
        return True
    for y in range(32):
        for x in range(32):
            if inside(x, y):
                col = SKY[2] if (x + y) % 9 > 1 else hexc("#5a78b0")
                if x - y > 5: col = SKY[1]
                if h2(x, y, 61) > 0.93: col = hexc("#fff6d8")
                p[x, y] = col
    for i in range(len(pts)):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % len(pts)]
        for t in range(40):
            x, y = round(ax + (bx - ax) * t / 40), round(ay + (by - ay) * t / 40)
            p[x, y] = hexc("#9fe0ff")


rim()
sprite("ice_wall", ice_wall)
sprite("firmament", firmament)
sprite("flat_pebble", flat_pebble)
sprite("firmament_chip", firm_chip)
# contact sheet
sheet = Image.new("RGBA", (4 * 32 * 4 + 5 * 8, 32 * 4 + 16), hexc("#1c1815"))
for i, n in enumerate(["ice_wall", "firmament", "flat_pebble", "firmament_chip"]):
    sheet.paste(Image.open(n + ".png").resize((128, 128), Image.NEAREST), (8 + i * 136, 8), Image.open(n + ".png").resize((128, 128), Image.NEAREST))
sheet.save("art-sheet.png")
