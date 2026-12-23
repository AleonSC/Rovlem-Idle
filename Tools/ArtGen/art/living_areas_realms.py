"""The furthest combat areas, in detail: Frostreach, Drake's Spire and the Astral Rift."""

import math
import random

import numpy as np

from .living_areas_kit import (BLUE, COL, FIRE, GOLD, H, P, RED, STONE, TAU, V, W, WARM, WATER, WOOD, Area, arr, beam,
                               blank, cells, datan2, dexp, dhyp, dlog, dots, dsin, fbm, fir, flow, full, ground, h2, mist,
                               mixc, noise, peaks, pick, pw, ramp, ridge, sh, shaded, sin, smooth, sparks)


class Frostreach(Area):
    """Snowfields under the aurora, mirrored in a frozen lake. A longship lies fast in the ice, somebody keeps a fire in the lodge,
    a wolf sings on the ridge, and a giant is walking home behind the mountains."""
    body, moon = None, (120, 16, 9)
    skyc, far = ("#080e30", "#122658", "#245084", "#4c88b0", "#8cc4d0"), 96
    cloud, stars_n, ray, low = ("#000000", "#000000", 1, 0), 130, 0, None
    fall, fallk, smokec = (.60, .95, 1.0), .30, "#c0d4ec"
    amb, rim, rimk = (.62, .72, .96), "#d8fcf4", .5
    shore, water = 112, ("#8cb8dc", .34)
    SNOW = ramp("5878b0 88a8d8 b8d4f0 e0f0ff ffffff")
    ICE = ramp("1c5890 3c94cc 7cd0f0 c4f4ff ffffff")
    walks, wades = 300, 78                  # where the giant sets out from, and how deep behind the range
    tall = {"cx": 224, "walks": 270, "wades": 91, "stars_n": 100}

    def paint(self, p):
        far = peaks(3, 100, ((44, 36, 60), (112, 58, 40), (176, 30, 50), (222, 44, 40), (304, 18, 60)) if self.up else ((44, 36, 60), (112, 58, 40), (176, 44, 50), (262, 30, 70), (340, 54, 46), (400, 34, 60)), 5)
        self.farm = far
        self.crag(p, far, ramp("2c4878 40649c 6c94c4 a0c4e4"), 3, (17, 16), .92, ("#6ca0cc", .22, .7), .16, 1.9, snow=(ramp("5c84bc 8cb4e0 c4e0f8 ecfaff"), 26, 2.6))
        self.crag(p, peaks(5, 108, ((-10, 60, 60), (74, 80, 46), (330, 84, 40), (384, 62, 50), (440, 56, 50)), 4), ramp("243c68 385888 5c80b4 90b4dc"), 5, (14, 13), .95, ("#5c8cbc", .05, .5), .4, 1.8, snow=(ramp("6c90c8 9cc0e8 d4e8fc ffffff"), 22, 2.4))
        for i, (x, h) in enumerate(((12, 40), (28, 32), (44, 46), (62, 30), (318, 28), (398, 44), (416, 36), (430, 48))):
            self.pine(p, x, 110 + i % 2, h, i, .5)
        c = np.where(np.abs(COL - 172) < 17, 79 + .10 * (COL - 172) ** 2 * (np.abs(COL - 172) > 7) - 4.9 * (np.abs(COL - 172) > 7), 999.0)
        self.crag(p, c, ramp("243c68 385888 5c80b4 90b4dc"), 15, (9, 9), .95, None, .4, 1.6, snow=(ramp("6c90c8 9cc0e8 d4e8fc ffffff"), 8, 1.4))
        ground(p, ridge(9, 107, (7, 3), (40, 1)), "#7c9cd0", "#dcecfc", 9, "#ffffff", lit=.7, tex=(40, 5), rough=.6, sun=-1)
        X, Y = V.X, V.Y
        # the lake: black ice, wind-swept, cracked
        wat = (Y > 112 + 1.4 * dsin(X * .06)) & (Y < 134 + 3 * dsin(X * .021 + 1)) & (X > 26 + (Y - 112) * -.4)
        p.paste(wat, full(WATER), 0, 1); self.lake = wat
        self.ship(p, 118, 121)
        self.lodge(p, 356, 113)
        # the great ice, in the middle as ever
        for x, w, h, l in ((190, 11, 24, -7), (243, 12, 30, 8), (201, 14, 44, -9), (230, 15, 52, 8), (216, 20, 72, -2), (252, 8, 17, 7), (182, 8, 14, -6), (222, 11, 34, 4), (208, 10, 28, -5)):
            self.shard(p, x, 119, w, h, l, self.ICE, .16)
        m = ((X - 216) / 46) ** 2 + ((Y - 120) / 5) ** 2 < 1
        p.paste(m & (Y >= 116), shaded(self.SNOW, 2.8 + 1.6 * (fbm(5, X, Y, 60, 4, 2) - .5) - .5 * (Y - 118)), 0, 1)
        self.light(216, 98, 90, 50, (.4, .9, 1.0), .45, .08, .2)
        for x, w, h, l in ((292, 6, 13, 3), (300, 7, 18, 4), (286, 5, 8, -2)):
            self.shard(p, x, 122, w, h, l, self.ICE, .14)
        # near drifts, prints far too big, bones of something larger
        top = 135 + ridge(17, 0, (7, 3), (40, 1)) - 9 * dexp(-((COL - 20) / 46.0) ** 2) - 10 * dexp(-((COL - 412) / 54.0) ** 2)
        ground(p, top, "#7090c8", "#f0f8ff", 17, "#ffffff", tex=(36, 4), rough=.55, sun=-1, slope=.8)
        for i in range(6):
            x, y = 214 + i * 30, 143 - i * 1.2 - (i % 2) * 5
            p.ell(x - 9, y - 2, x + 8, y + 3, "#6484c0"); p.ell(x - 8, y - 2, x + 7, y + 1, "#4c6cac"); p.line([(x - 7, y + 3), (x + 7, y + 3)], "#ffffff")
            for j in range(3):
                p.ell(x + 9, y - 3 + j * 2.4, x + 11, y - 2 + j * 2.4, "#5474b4")
        self.tusks(p, 52, 138)
        for x, h, i in ((8, 62, 21), (424, 66, 22)):
            self.pine(p, x, 146, h, i, 1.0)
        r = random.Random(3)
        for i in range(18):  # dead grass through the snow
            x, y = r.randint(90, 400), r.randint(140, 147)
            p.line([(x, y), (x + r.randint(-2, 2), y - r.randint(2, 5))], "#6c7490")

    def pine(self, p, x, y, h, seed, lit):
        im, half = fir(h, "142c44 1c4050 2c5c64 4c8480", "1c2434 2c3444 44485c", seed, .24)
        a = np.asarray(im).copy()
        hh, ww = a.shape[:2]
        s = a[..., 3] > 0
        up = np.zeros_like(s)
        lum = a[..., :3].astype(int).sum(-1)
        yy, xx = np.mgrid[0:hh, 0:ww]
        bright = s & (lum > np.roll(lum, 2, 0) + 20)
        for k in range(3):  # snow lies on the boughs
            up |= np.roll(bright, -k, 0) & s
        n = up & (h2(xx // 2, yy, seed) < .80)
        cols = np.array(self.SNOW)
        a[n, :3] = cols[np.clip(3 - (xx[n] > half) * 1 + (h2(xx[n], yy[n], 2) > .6), 0, 4)]
        from PIL import Image
        p.tree((Image.fromarray(a, "RGBA"), half), x, y, lit)

    def ship(self, p, x, g):
        """A longship, down by the stern and frozen in, shields still along her side, rime on her ropes."""
        w = ramp("241c28 40303c 64484c 8c6c60 b89880")
        for i in range(-52, 47):
            q = (i + 52) / 98
            sheer = 13 * abs(q - .52) ** 2.2 * 4.2 + 3
            y0 = g - 9 - sheer + q * 5
            for j in range(int(sheer * .55 + 15)):
                if y0 + j > g + 1:
                    break
                p.dot(x + i, y0 + j, w[4] if j == 0 else pick(w, 3.0 - (j % 4 == 3) * 1.4 - j * .09 + .4 * (h2(i // 7, j // 4, 3) - .5)))
            if h2(i, 1, 1) < .7:
                p.rect(x + i, y0 - 1, x + i, y0 - 1 + h2(i, 4, 4) * 1.6, "#f0f8ff")
        for z in range(24):  # the dragon on her prow
            q = z / 23
            a, b = x - 52 - 5 * math.sin(q * 2.4), g - 25 - 24 * q
            p.line([(a - 2.6 + q, b), (a + 2.6 - q, b)], w[2]); p.dot(a - 2.6 + q, b, w[4])
        dots(p, x - 65, g - 56, ["....h.h...", "...hhhh...", "..hhhhhh..", ".hhehhhhm.", "hhhhhhhmm.", "h.hhhhmmm.", "..t.hhmm..", "..hhhhmm.."], {"h": w[4], "m": w[2], "e": "#f04838", "t": "#fff8e0"})
        for z in range(14):
            q = z / 13
            p.line([(x + 46 + 3 * q - 1, g - 12 - 14 * q), (x + 46 + 3 * q + 1, g - 12 - 14 * q)], w[3])
        for i, a in enumerate(range(-36, 34, 10)):
            col = (RED, BLUE, GOLD)[i % 3]
            y = g - 11 + (a + 52) * .05 - 13 * abs((a + 52) / 98 - .52) ** 2.2 * 2
            p.ell(x + a - 5, y - 5, x + a + 5, y + 5, col[0]); p.ell(x + a - 4, y - 5, x + a + 3, y + 3, col[2]); p.ell(x + a - 1, y - 1, x + a + 1, y + 1, "#dce4f4"); p.line([(x + a - 4, y - 4), (x + a + 2, y - 5)], "#ffffff")
        beam(p, x - 4, g - 66, x + 1, g - 14, 3)
        p.line([(x - 27, g - 58), (x + 18, g - 53)], w[4], w=2)
        for i in range(-22, 16):  # what is left of the sail
            l = 19 + 8 * math.sin(i * .5) + 6 * math.sin(i * 1.3) - abs(i) * .3
            for j in range(int(l)):
                if (i + 3 * math.sin(j * .3)) % 17 < 2 and j > 7:
                    continue
                y = g - 56 + (i + 27) * .11 + j
                p.dot(x + i, y, pick(ramp("5c2c40 984050 d0686c f0a8a0") if (i + 22) // 7 % 2 else ramp("6c7ca4 a0b0d0 d4e0f4 ffffff"), 2.2 + .9 * math.sin(i * .7 + 1) - j * .03))
            p.dot(x + i, g - 59 + (i + 27) * .11, "#ffffff")
        for a, b in ((-50, -28), (46, -22)):
            p.line([(x - 4, g - 65), (x + a, g + b)], "#c8dcf4")
        for i in range(-52, 48):  # ice heaped along her
            hh = 2 + 3 * h2(i // 4, 1, 7)
            p.line([(x + i, g + 1 - hh), (x + i, g + 2)], pick(self.SNOW, 2 + 2 * h2(i // 4, 2, 7)))

    def lodge(self, p, x, g):
        self.stack(p, x + 14, g - 52, g - 36, 7, STONE, 1)
        for j in range(6):  # logs
            y = g - 3 - j * 4
            for i in range(-26, 27):
                for z in range(4):
                    p.dot(x + i, y + z - 1, pick(WOOD, 3.3 - z * 1.0 - (i > 14) * .4 + .5 * (h2(i // 5, j, 3) - .5)))
            for s in (-27, 27):
                p.ell(x + s - 2, y - 1, x + s + 2, y + 2, WOOD[2]); p.dot(x + s, y, WOOD[4])
        for j in range(24):  # a steep roof under deep snow
            q = j / 23
            hw = 2 + 33 * q
            for i in range(-int(hw), int(hw) + 1):
                snow = j < 20 + 2.5 * math.sin(i * .5) + 1.5 * math.sin(i * 1.1)
                p.dot(x + i, g - 48 + j, pick(self.SNOW, 3.4 - 1.2 * (i / hw) - .9 * (j > 17) + .5 * (h2(i // 4, j // 3, 5) - .5)) if snow else WOOD[1])
        for i in range(-32, 33, 5):
            p.line([(x + i, g - 25), (x + i, g - 22 + (i * 7) % 4)], "#d8f4ff")
        self.door(p, x - 2, g, 6, 19, "#7c4c30", True, WOOD, 2)
        self.sash(p, x - 21, g - 18, 9, 9, True, 0, WOOD, (2, 2), cur=False); self.sash(p, x + 12, g - 18, 9, 9, True, 0, WOOD, (2, 2), cur=False)
        self.light(x, g - 6, 72, 40, WARM, .85, .05, .3); self.light(x, g + 4, 60, 14, WARM, .8, 0, .3)
        self.hanglamp(p, x + 27, g - 22, 1, .4, .8)
        for s in (-1, 1):  # crossed beams at the ridge
            p.line([(x - s * 5, g - 43), (x + s * 6, g - 56)], WOOD[4], w=2)
        for i in range(4):  # firewood, a sledge
            for j in range(4 - i):
                p.ell(x - 44 + j * 4 + i * 2, g - 3 - i * 3, x - 41 + j * 4 + i * 2, g - i * 3, WOOD[3]); p.dot(x - 43 + j * 4 + i * 2, g - 2 - i * 3, WOOD[4])
        p.line([(x - 46, g - 13), (x - 38, g - 15), (x - 30, g - 13)], "#ffffff", w=2)

    def tusks(self, p, x, g):
        for s, a in ((-1, -8), (1, 10)):
            for z in range(40):
                q = z / 39
                xx = x + a + s * (13 * math.sin(q * 2.2)) * 1.0
                yy = g - 30 * q ** .85
                w = 2.6 * (1 - q) + .5
                p.line([(xx - w, yy), (xx + w, yy)], "#c0c8dc"); p.dot(xx - w, yy, "#ffffff"); p.dot(xx + w, yy, "#7c88ac")
        p.ell(x - 9, g - 13, x + 11, g + 1, "#c8d0e4"); p.ell(x - 8, g - 13, x + 7, g - 4, "#f4f8ff"); p.ell(x - 5, g - 8, x - 1, g - 4, "#24304c"); p.ell(x + 3, g - 8, x + 7, g - 4, "#24304c"); p.rect(x, g - 3, x + 2, g, "#4c5c80")

    def curtain(self, t, X, Y):
        x = X / W * TAU
        out = np.zeros(X.shape + (3,))
        hi, big = (-34, 2.6) if self.up else (0, 1.0)  # the upright view: higher, with far longer rays
        for k, (y0, col, col2, a) in enumerate(((54 + hi * .2, "#30f0a0", "#3878f0", 1.0), (38 + hi, "#48f0c8", "#a050f0", .95), (66 + hi * .2, "#60f088", "#30b0e0", .7))):
            w = TAU * t
            base = y0 + 11 * dsin(x * (1 + k) + w + k * 2) + 5 * dsin(x * (3 + k) - w + k)
            up = base - Y
            ray = .55 + .45 * dsin(x * (31 + 8 * k) + 2.6 * dsin(x * 3 + w) + w * (1 if k % 2 else -1))
            sweep = .5 + .5 * dsin(x * (1 + k % 2) - w + k * 2.1)
            v = np.where(up > 0, dexp(-np.abs(up) / (24 * big)), dexp(-np.abs(up) / (9 if self.up else 2.4))) * ray * (.28 + .72 * sweep) * a
            m = np.clip(up / (40 * big), 0, 1)[..., None]
            out = out + v[..., None] * (arr(col) * (1 - m) + arr(col2) * m)
        return out * .92

    def heaven(self, rgb, t):
        return rgb + self.curtain(t, V.X, V.Y)

    def move(self, p, t):
        # the giant, half hidden by the range, one stride a loop
        x = self.walks - 22 * (t - sin(t * 2) * .06)
        k = min(1.0, 8 * t, 8 * (1 - t))
        lay = P()
        self.giant(lay, x, self.wades + 1.5 * abs(sin(t)), t)
        m = (np.asarray(lay.ca) > 0) & (V.Y < np.interp(V.X, COL, self.farm))
        sky = self.sky(t)
        a = np.asarray(lay.img).astype(np.float64)
        p.paste(m, (a * .62 + arr("#3c6ca0") * .38) * k + sky / np.array(self.amb) * (1 - k), 0, .004)  # / amb: unlit, it is the sky again
        # the wolf
        up = float(smooth(.15, .28, np.array(t)) * (1 - smooth(.78, .92, np.array(t))))
        x, y = 172, 78
        c0, c1 = "#1c2c50", "#4c6ca0"
        p.poly([(x - 6, y), (x - 6, y - 6), (x - 1, y - 11), (x + 3, y - 10), (x + 4, y), (x + 1, y), (x, y - 5), (x - 3, y - 4), (x - 3, y)], c0, 0, .4); p.line([(x - 6, y - 5), (x - 11, y - 1)], c0, 0, .4, 2); p.line([(x - 6, y - 6), (x - 1, y - 11)], c1, 0, .4)
        if up > .5:
            p.poly([(x - 1, y - 11), (x + 3, y - 9), (x + 8, y - 18), (x + 4, y - 16)], c0, 0, .4); p.line([(x, y - 12), (x + 7, y - 18)], c1, 0, .4); p.line([(x + 1, y - 14), (x - 1, y - 16)], c0, 0, .4)
        else:
            p.poly([(x - 1, y - 11), (x + 3, y - 15), (x + 10, y - 11), (x + 3, y - 8)], c0, 0, .4); p.line([(x + 1, y - 15), (x + 1, y - 17)], c0, 0, .4); p.dot(x + 5, y - 13, "#ffe890", .9)
        self.howl = up

    def giant(self, p, x, y, t):
        """A frost giant from the waist up: beard, horned helm, an axe on his shoulder."""
        g = ramp("1c3058 34548c 5c84bc 90b8e0 d0ecff")
        s = sin(t)
        p.line([(x + 20, y - 20), (x + 4, y - 58)], ramp("40303c 64484c")[1], w=3)
        p.poly([(x - 8, y - 64), (x + 8, y - 68), (x + 14, y - 56), (x + 5, y - 52), (x - 4, y - 50)], g[3]); p.line([(x - 8, y - 64), (x - 4, y - 50)], g[4])
        self.blob(p, x, y - 16, 21, 22, g, base=2.2); self.blob(p, x - 18, y - 24 + s, 8, 9, g); self.blob(p, x + 18, y - 24 - s, 8, 9, g, base=1.8)
        p.line([(x + 18, y - 22), (x + 25, y - 10), (x + 17, y - 18)], g[1], w=7)
        p.line([(x - 20, y - 22), (x - 24 - 5 * s, y - 2)], g[2], w=7)
        self.blob(p, x - 4, y - 41, 9, 10, g, base=2.6)
        for i in range(-9, 8):
            l = 15 - abs(i) * 1.1
            p.line([(x - 5 + i, y - 38), (x - 6 + i * .7, y - 38 + l)], ("#f0faff", "#c8e0f4", "#ffffff")[i % 3])
        p.poly([(x - 14, y - 44), (x + 6, y - 44), (x + 4, y - 52), (x - 4, y - 55), (x - 12, y - 52)], g[1]); p.line([(x - 14, y - 44), (x + 6, y - 44)], g[4])
        for q in (-1, 1):
            p.poly([(x - 4 + q * 9, y - 48), (x - 4 + q * 17, y - 58), (x - 4 + q * 11, y - 45)], "#f0f8ff")
        p.dot(x - 9, y - 41, "#b0ffff", 1); p.dot(x - 3, y - 41, "#b0ffff", 1)

    def glow(self, t):
        return [(110 + 60 * sin(t), 104, 260, 70, (.35, 1.0, .74), .34 + .12 * sin(t + .2), 0), (330 - 50 * sin(t), 104, 240, 70, (.50, .74, 1.0), .34 - .10 * sin(t), 0)]

    def ripple(self, rgb, t):
        X, Y = V.X, V.Y  # ice, not water: veins and swept snow over the reflection
        _, e, _, _ = cells(X, Y * 3.0, 77, 34, 34)
        rgb = rgb * .92 + arr("#24507c") * .10
        rgb = np.where((e < .045)[..., None], rgb * .5 + arr("#e8f8ff") * .5, rgb)
        k = smooth(.56, .74, fbm(78, X, Y * 3, 12, 14, 3))[..., None] * .72
        return rgb * (1 - k) + arr("#c8e0f8") * k

    def breath(self, rgb, L, t):
        rgb = mist(rgb, L, t, 113, "#c0dcf4", 110, 9, .34, 90)
        return mist(rgb, L, t, 114, "#e8f4ff", 138, 7, .34, 130)

    def spark(self, d, t):
        for i in range(323 if self.up else 190):  # snow, three depths
            z = i % 3
            q = (t * (1 + (z == 2)) + i * .6180339) % 1
            x = (i * 53.7) % W + (40 + 26 * z) * q + 4 * sin(t + i * .17)
            y = V.top + q * (H + 6 - V.top) - 3
            col = ((132, 164, 214), (196, 220, 248), (255, 255, 255))[z]
            d.point((int(x) % W, int(y)), fill=col)
            if z == 2 and i % 2:
                d.point((int(x + 1) % W, int(y)), fill=col)
        for i, (x, y) in enumerate(((214, 58), (232, 80), (199, 84), (243, 96), (300, 110), (190, 104))):
            if abs(((t - i * .17) % 1) - .5) < .05:
                d.line([x - 3, y, x + 3, y], fill=(255, 255, 255)); d.line([x, y - 3, x, y + 3], fill=(255, 255, 255))
        if self.howl > .8:
            for i in range(3):
                q = (t * 5 + i / 3) % 1
                if q < .8:
                    x, y = 182 + q * 9, 57 - q * 8
                    d.arc([x - 2 - q * 4, y - 3 - q * 4, x + 2 + q * 4, y + 3 + q * 4], 270, 30, fill=(160, 200, 236))


class DrakesSpire(Area):
    """The volcano, awake: lava down its flanks and over the cliff into the lake, the plume lit from under and flickering with its own
    lightning. A black keep stands on the shoulder. One drake suns itself on the skull of a bigger one, another
    stands on the volcano's shoulder, looking into the crater."""
    body, moon = None, (216, 34, 9)
    skyc, far = ("#160a18", "#380f24", "#7c2424", "#d05428", "#ffa048"), 100
    cloud, cy, v = ("#24101c", "#b0482c", .45, .90), 12, 34
    stars_n, ray, low, fall, fallk = 0, 0, ("#c0603c", .14), (1.0, .48, .20), .42
    amb, rim, rimk = (.58, .44, .54), "#ff9c54", .55
    R = ramp("180f18 32222c 543a42 7c5852 ac8068")
    LAVA = (1.0, .44, .15)
    rise, rests, perch = 1.0, 100, 266  # how tall the cone stands; where the skull lies; where on the cone the other drake stands
    tall = {"cx": 214, "rise": 1.5, "rests": 186, "perch": 253}

    def lift(self, y):
        """A height on the cone, whose foot stays put."""
        return 116 - (116 - y) * self.rise

    def paint(self, p):
        self.mouth = self.lift(36)
        self.crag(p, peaks(3, 104, ((24, 58, 50), (80, 74, 40), (352, 56, 54), (420, 66, 50)), 6), ramp("381828 542430 7c3838 a85440"), 3, (13, 13), .95, ("#b04428", .15, .7), .10, 1.6)
        x = COL
        q = np.abs(x - 216) / 158
        top = self.lift(32) + 84 * self.rise * np.array([min(1.0, v) ** .74 for v in q.tolist()]) + (noise(5, x, 0, 90, 1) - .5) * 6
        top = np.where(np.abs(x - 216) < 17, self.mouth + 1 - np.abs(x - 216) * .16 + 2 * noise(8, x, 0, 120, 1), top)
        self.cone_ = top = np.where(q < 1, top, 999.0)
        self.crag(p, top, self.R, 7, (13, 12), .95, ("#a04430", .0, .25), .85, 1.6)
        # lava's beds, down from the rim
        self.beds = (((216, 38), (212, 48), (219, 58), (209, 72), (215, 86), (206, 100), (208, 116)), ((221, 39), (232, 50), (240, 60), (252, 72), (257, 86), (272, 100), (280, 116)),
                     ((210, 39), (200, 50), (188, 58), (178, 72), (171, 84), (167, 99), (170, 116)), ((257, 86), (250, 98), (252, 116)))
        self.beds = tuple(tuple((a, self.lift(b)) for a, b in bed) for i, bed in enumerate(self.beds) if i != 2 or not self.up)  # the drake lies before that one
        self.keep(p, 330, 98)
        # the cliff's edge, the lake below
        edge = 116 + ridge(11, 0, (9, 3), (44, 1.5))
        ground(p, edge, "#2c1c24", "#7c5048", 11, "#d87848", tex=(60, 5), sun=1, haze=("#a84c30", .15))
        X, Y = V.X, V.Y
        self.lake = (Y > 124 + 1.6 * dsin(X * .045) + 1.5 * noise(9, X, Y * 0, 50, 1)) & (Y < 143 + 3 * dsin(X * .03 + 2))
        # near rock, basalt columns
        near = 142 + ridge(17, 0, (8, 4), (44, 2)) - 12 * dexp(-((COL - 24) / 50.0) ** 2) - 13 * dexp(-((COL - 408) / 50.0) ** 2)
        self.nearm = Y >= np.interp(X, COL, near)
        self.crag(p, near, self.R, 17, (11, 7), .9, None, 1, .8)
        for a, n, h in ((28, 7, 42), (394, 8, 50)):
            for i in range(n):
                w = 7
                xx = a - n * w / 2 + i * w
                hh = h * (.45 + .55 * h2(i, a, 5)) * (1 - .35 * abs(i - n / 2 + .5) / n * 2)
                for z in range(w):
                    p.line([(xx + z, 140), (xx + z, 140 - hh)], pick(self.R, (2.9 if (z < 3) == (a > 216) else 1.3) - (z == w - 1) * 1.4))
                p.poly([(xx, 140 - hh), (xx + 2, 138 - hh), (xx + w - 2, 138 - hh), (xx + w - 1, 140 - hh)], self.R[4])
                for y in range(int(140 - hh) + 9, 138, 13):
                    p.line([(xx, y), (xx + w - 1, y)], self.R[0])
        bare = np.asarray(p.img)
        self.skull(p, self.rests, 138)
        a = np.asarray(p.img)
        self.bones = (a != bare).any(-1), a.astype(np.float64)
        # stepping stones over the lake, a broken bridge of them
        for x_, y_, w in ((190, 131, 20), (214, 135, 18), (238, 131, 22), (264, 136, 18), (290, 131, 20)):
            p.ell(x_ - w / 2, y_ - 3, x_ + w / 2, y_ + 3, self.R[0]); p.ell(x_ - w / 2 + 1, y_ - 4, x_ + w / 2 - 1, y_ + 1, self.R[2]); p.line([(x_ - w / 2 + 3, y_ - 3), (x_ + w / 2 - 3, y_ - 3)], self.R[4]); p.line([(x_ - 2, y_ - 3), (x_ + 2, y_)], self.R[0])
        # spears and helms of those who tried
        for x_, y_, l in ((154, 141, 3), (166, 143, -2), (318, 141, 2), (330, 143, -4)):
            p.line([(x_, y_), (x_ + l, y_ - 26)], WOOD[2], w=1); p.poly([(x_ + l - 2, y_ - 25), (x_ + l, y_ - 32), (x_ + l + 2, y_ - 25)], "#5c5058")
        p.ell(158, 136, 166, 143, "#5c5464"); p.ell(159, 136, 164, 140, "#6c6070"); p.rect(160, 140, 165, 141, "#180f18")

    def keep(self, p, x, g):
        """The black keep: thorned towers, a lit gate, a bridge of chains to nowhere."""
        b = ramp("140c16 281a26 443040 684a54 94706c")
        self.crag(p, np.where(np.abs(COL - x) < 40, g + 2 - 5 * np.sqrt(np.clip(1 - ((COL - x) / 40.0) ** 2, 0, 1)), 999), self.R, 19, (9, 8), .9, None, 1, 1.0, bottom=g + 20)
        for a, h, w in ((-22, 38, 11), (0, 60, 14), (22, 44, 11)):
            self.rounded(p, x + a - w / 2, x + a + w / 2, g - h, g, b, 21 + a, 6, 5, 1.15, 2, 1, -1)
            for z in range(-3, 4):  # crowns of thorns
                p.poly([(x + a + z * w / 6 - 1.5, g - h), (x + a + z * w / 6 + 1.5, g - h), (x + a + z * w / 4.6, g - h - 9 + abs(z) * 1.5)], b[1]); p.line([(x + a + z * w / 6 - 1, g - h), (x + a + z * w / 4.6, g - h - 9 + abs(z) * 1.5)], b[3])
            p.line([(x + a, g - h), (x + a, g - h - 17)], b[2], w=2); p.dot(x + a, g - h - 18, "#ff8040", 1)
            for y in range(int(g - h) + 9, g - 16, 15):
                p.poly([(x + a - 1.5, y + 7), (x + a - 1.5, y + 2), (x + a, y - 1), (x + a + 1.5, y + 2), (x + a + 1.5, y + 7)], "#ffa040", .95); p.line([(x + a, y + 1), (x + a, y + 6)], "#fff0b0", 1)
        self.wall(p, x - 28, g - 22, x + 28, g, b, 25, 8, 5, lit=1.15); self.merlons(p, x - 28, x + 28, g - 22, 4, 4, 5, b, 1.15)
        self.door(p, x, g, 7, 17, "#5c2c20", True, b, 3)
        for z in range(-5, 6):
            y0 = g - 15 + abs(z) * .5 + (abs(z) > 3) * 1.5
            p.line([(x + z, y0), (x + z, g)], "#ff9c3c" if z % 3 else b[0], .8 if z % 3 else 0)
        p.line([(x - 5, g - 6), (x + 5, g - 6)], b[0]); p.line([(x - 5, g - 11), (x + 5, g - 11)], b[0])
        self.light(x, g - 14, 60, 46, FIRE, .6, .05, .4)

    def skull(self, p, x, g):
        """The old drake's skull, horns and all, big as a barn."""
        b = ramp("4c3838 846860 bc9c84 e8ccac fff4d8")
        X, Y = V.X, V.Y
        for z in range(80):  # its horn, swept back and up
            q = z / 79
            xx, yy = x + 24 + 34 * math.sin(q * 1.9), g - 26 + 6 * math.sin(q * 3) - 30 * q ** 2.4
            w = 5 * (1 - q) ** .8 + .6
            p.ell(xx - w, yy - w, xx + w, yy + w, pick(b, 2.3 - (z % 9 < 2) * 1.2)); p.line([(xx - w * .7, yy - w * .7), (xx - w * .2, yy - w)], b[4])
        u = (X - x) / 40
        topl = np.interp(X, (x - 48, x - 38, x - 14, x - 2, x + 12, x + 26, x + 32), (g - 13, g - 19, g - 24, g - 35, g - 40, g - 36, g - 22))
        botl = np.interp(X, (x - 48, x - 40, x - 6, x + 10, x + 32), (g - 10, g - 9, g - 11, g - 6, g - 10))
        m = (X >= x - 48) & (X <= x + 32) & (Y >= topl) & (Y <= botl)
        v = 3.0 - 1.9 * (Y - topl) / np.maximum(3, botl - topl) + 1.2 * (fbm(3, X, Y, 70, 7, 3) - .5) + (Y < topl + 1.4) * 1.0 + .5 * u
        p.paste(m, shaded(b, v), 0, 1)
        j = np.interp(X, (x - 44, x - 10, x + 14, x + 28), (g - 2, g + 1, g - 2, g - 9))
        p.paste((X >= x - 44) & (X <= x + 28) & (Y >= j - 3.4) & (Y <= j + 1), shaded(b, 2.8 - .7 * (Y - j + 3)), 0, 1)
        for a in range(-42, 8, 6):  # teeth
            y0 = float(np.interp(x + a, (x - 48, x - 40, x - 6, x + 10), (g - 10, g - 9, g - 11, g - 6)))
            p.poly([(x + a - 2, y0), (x + a + 2, y0), (x + a, y0 + (6 if a % 12 else 8))], b[4]); p.line([(x + a + 1, y0), (x + a, y0 + 5)], b[2])
        p.poly([(x + 1, g - 30), (x + 13, g - 32), (x + 15, g - 23), (x + 6, g - 20)], "#1c0c10"); p.line([(x, g - 31), (x + 13, g - 33)], b[4], w=2); p.ell(x - 40, g - 17, x - 35, g - 14, "#1c0c10")
        p.poly([(x + 18, g - 27), (x + 26, g - 25), (x + 24, g - 14), (x + 17, g - 16)], b[0])
        self.socket = (x + 8, g - 26)

    def pulse(self, t, ph=0.0):
        return .86 + .14 * sin(t + ph) + .05 * sin(t * 3 + ph)

    def hot(self, v):
        return (255, 244, 170) if v > .86 else (255, 196, 76) if v > .62 else (255, 134, 38) if v > .32 else (226, 74, 26) if v > .08 else (150, 34, 22)

    def flash(self, t):
        a = lambda c0, w: max(0.0, 1 - abs(t - c0) / w)
        return a(.62, .05) + .7 * a(.70, .04)

    def near(self, rgb, t):
        """The plume, lit from under, with lightning in it."""
        n = flow(124, t, 16, -46, 26, 15, 4)
        foot = self.mouth + 2
        up = np.clip(foot - V.Y, 0, 120 if self.up else 60)
        wid = 15 + up * (.62 if self.up else 1.35)
        lean = 216 + up * (.12 if self.up else .9)
        u = np.abs(V.X - lean) / wid
        k = (np.clip((1.18 - u) * 2.4, 0, 1) * smooth(.26, .50, n + (1 - u) * .16) * (V.Y < foot + 3))[..., None]
        g = pw(np.clip((V.Y - foot + 36) / 38, 0, 1), 1.4)[..., None]
        col = (arr("#30202c") * (1 - g) + arr("#ff8c3c") * g * self.pulse(t)) * (.55 + .95 * n[..., None])
        f = self.flash(t) * dexp(-(((V.X - 236) / 40) ** 2 + ((V.Y - foot + 24) / 18) ** 2))[..., None]
        return rgb * (1 - k) + (col + arr("#ffd0c0") * f * .8) * k

    def move(self, p, t):
        X, Y = V.X, V.Y
        y = self.mouth
        p.ell(201, y - 2, 231, y + 5, "#ff9034", 1); p.ell(205, y - 1, 227, y + 3, "#ffe48c", 1)
        for i, pts in enumerate(self.beds):
            s = i * 7
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                n = int(y1 - y0) * 2
                for z in range(n):
                    q = z / n
                    x, y = x0 + (x1 - x0) * q + 1.0 * math.sin(s * .5), y0 + (y1 - y0) * q
                    w = (1.2 + (y - self.mouth) / (19 * self.rise)) * (.6 if i == len(self.beds) - 1 else 1) * (1 + .22 * math.sin(s * .33 + i))
                    p.line([(x - w - 1.4, y), (x + w + 1.4, y)], "#8c2414", .75)
                    for a in range(-int(w + .5), int(w + .5) + 1):
                        v = .45 + .32 * math.sin(TAU * (s / 23 - t * 3) + a * .5) + .22 * math.sin(TAU * (s / 9.0 - t * 5) - a * .8) - .30 * abs(a) / (w + 1)
                        p.dot(x + a, y, self.hot(v + .10), 1)
                    s += .5
        for x, w in ((208, 6), (280, 5), (252, 3)) + (() if self.up else ((170, 6),)):  # over the cliff
            for a in range(-w, w + 1):
                for y in range(115, 127):
                    v = .55 + .3 * math.sin(TAU * (y / 11 - t * 5) + a * 1.3) + .2 * math.sin(a * 2.1) - .25 * abs(a) / w
                    p.dot(x + a, y, self.hot(v), 1)
        if self.up:  # the lava comes down behind the skull
            p.paste(*self.bones, 0, 1)
        n = flow(134, t, 46, 0, 26, 7, 3, X, Y * 2.2)  # the lake: skin and cracks
        tone, e, _, _ = cells(X + 4 * dsin(TAU * t + Y * .2), Y * 2.6 + 3 * dsin(TAU * t + X * .05), 31, 19, 17)
        v = 1.1 - 3.2 * np.clip(e - .05, 0, .5) + 1.5 * (n - .5) + .25 * dsin(TAU * t * 2 + tone * 6)
        cols = np.array([(74, 22, 24), (150, 38, 22), (232, 84, 26), (255, 150, 48), (255, 214, 110), (255, 248, 190)], np.float64)
        free = self.lake & ~self.nearm & (np.asarray(self.p.img).astype(int) == self.base()).all(-1)
        p.paste(free, cols[np.clip(np.floor(v * 3.6 + V.dither[..., 0] * .6 + .5), 0, 5).astype(int)], .82, 1)
        for i in range(5):  # bubbles in it
            q = (t * 2 + i * .23) % 1
            x, y = (176, 226, 302, 252, 328)[i], (138, 128, 139, 140, 129)[i]
            if q < .6:
                p.ell(x - 5 * q - 1, y - 4 * q, x + 5 * q + 1, y + 1, "#ff9834", 1); p.ell(x - 3 * q, y - 4 * q, x + 1, y - 1, "#fff0a8", 1)
            elif q < .8:
                for a in (-6, -2, 3, 7):
                    p.dot(x + a, y - 6 - (q - .6) * 30 + abs(a), "#ffd060", 1)
        sx, sy = self.socket
        b = self.pulse(t, .4)
        p.ell(sx - 2, sy - 2, sx + 3, sy + 3, sh("#ff7830", b), .8); p.dot(sx, sy, "#ffe890", 1)
        # the drake asleep on it, one wing easing out
        cols = ("#48141c", "#8c2828", "#f07848", "#d8a45c")
        self.perched(p, self.perch, t)
        self.resting(p, self.rests + 4, 100, t, cols)

    def perched(self, p, x, t):
        """The drake that stands on the volcano, dark against the sky with the crater's light on its edges: it breathes, its
        raised wing eases, its tail sways."""
        k, m, l, e = "#200c14", "#54202a", "#ff8c4c", "#a4583c"
        g = ramp("200c14 3c141c 642630 94403c d07048")
        q, s = .5 + .5 * sin(t), sin(t)
        y = float(self.cone_[x]) + 1
        up = float(self.cone_[x - 13]) + 1 - y  # its forefeet stand higher
        self.wing(p, x + 4, y - 19, [(x, y - 51 - 2 * q), (x + 10, y - 48 - 2 * q), (x + 16, y - 36 - q), (x + 12, y - 20)], k, m, sh(k, .7), 0, .6)
        for z in range(64):  # tail, down the slope and up at the tip
            a = z / 63
            xx, yy = x + 9 + 27 * a, y - 8 + 21 * a - 15 * a * a * a + 2.4 * s * a * a
            w = 3.6 * (1 - a) + .8
            p.line([(xx, yy - w), (xx, yy + w)], g[1], 0, .7); p.dot(xx, yy - w, l, .45, .7)
        p.poly([(xx - 1, yy - 1), (xx + 4, yy - 6), (xx + 7, yy - 1), (xx + 3, yy + 3)], g[3], .2, .7)
        for a, b, h in ((9, 0, 9), (-7, up * .55, 12)):  # the far legs
            p.line([(x + a, y + b - h), (x + a + 2, y + b - h / 2), (x + a, y + b)], k, 0, .7, 3)
        for z in range(30):  # body: rump to chest
            a = z / 29
            self.disc(p, x + 9 - 18 * a, y - 10 + (up - 6) * a * .72, 5.2 + 2.0 * math.sin(math.pi * a) + .5 * q * a, g, 1.9)
        cy = y - 10 + (up - 6) * .72
        for a in range(5):  # belly plates, lit by the lava
            p.line([(x - 13 + a * 3, cy + 5 - a * .1 + a), (x - 11 + a * 3, cy + 6 + a)], e, .25, .8)
        for a, b, h in ((5, 0, 8), (-13, up, 13)):  # the near legs and their claws
            p.line([(x + a + 1, y + b - h), (x + a + 3, y + b - h / 2), (x + a, y + b)], g[2], 0, .8, 4); p.line([(x + a - 1, y + b - h), (x + a + 1, y + b - h / 2), (x + a - 2, y + b - 1)], l, .4, .8)
            p.line([(x + a - 4, y + b), (x + a + 2, y + b)], g[3], .2, .8); p.dot(x + a - 4, y + b + 1, "#f4d8a8", .3); p.dot(x + a - 1, y + b + 1, "#f4d8a8", .3)
        nx, ny = x - 11, cy - 3
        for z in range(44):  # neck, a long S
            a = z / 43
            xx, yy = nx - 9 * a - 3.4 * math.sin(a * 5.2), ny - (17 + q) * a
            w = 4.4 - 2.3 * a
            p.line([(xx - w, yy), (xx + w, yy)], g[2], 0, .8); p.line([(xx + w * .2, yy), (xx + w, yy)], g[1], 0, .8); p.dot(xx - w, yy, l, .5, .8)
            if z % 9 == 4:
                p.poly([(xx + w, yy - 1.5), (xx + w, yy + 1.5), (xx + w + 3, yy - 2)], g[3], .1, .8)
        hx, hy = xx - 1, yy - 1
        for a, b in ((13, -6), (11, -2)):  # horns
            p.line([(hx + 2, hy - 2), (hx + a, hy + b)], "#d8b088", .2, .9, 2)
        p.poly([(hx + 4, hy - 4), (hx - 4, hy - 4), (hx - 14, hy + 1), (hx - 13, hy + 3), (hx - 4, hy + 4), (hx + 4, hy + 3)], g[2], 0, .8)
        p.line([(hx + 4, hy - 4), (hx - 4, hy - 4), (hx - 14, hy + 1), (hx - 13, hy + 3)], l, .5, .9); p.line([(hx - 11, hy + 3), (hx - 3, hy + 2)], k)
        p.rect(hx - 4, hy - 2, hx - 3, hy - 1, "#fff080", 1)
        self.wing(p, x - 3, cy - 1, [(x + 9, y - 56 - 3 * q), (x + 23 + q, y - 48 - 3 * q), (x + 30 + q, y - 34 - 2 * q), (x + 27, y - 20 - q), (x + 11, y - 9)], m, l, k, .5, .75)
        p.line([(x - 4, cy - 2), (x + 8, y - 56 - 3 * q)], l, .5, .8)

    def disc(self, p, x, y, r, cols, base):
        """One slice of a round body, lit from below left, where the crater is."""
        for j in range(-int(r), int(r) + 1):
            hw = math.sqrt(max(0, r * r - j * j))
            for i in range(-int(hw), int(hw) + 1):
                p.dot(x + i, y + j, pick(cols, base - 1.0 * i / r - .8 * j / r), 0, .8)

    def resting(self, p, x, y, t, cols):
        k, m, l, e = cols
        q = .5 + .5 * sin(t)
        g = ramp("30101a 6c2024 a83c34 e07448 ffb878")
        self.wing(p, x + 6, y - 8, [(x + 18 + 4 * q, y - 34 - 5 * q), (x + 36 + 5 * q, y - 25 - 4 * q), (x + 42 + 3 * q, y - 10 - 2 * q), (x + 30, y)], sh(k, .8), m, sh(k, .6), 0, 1)
        for z in range(70):  # tail, hung down the back of the skull
            a = z / 69
            xx, yy = x + 13 + 15 * math.sin(a * 2.3) - 9 * a * a + 2 * math.sin(a * 4 + TAU * t) * a, y - 4 + 34 * a
            w = 4.4 * (1 - a) + .8
            p.line([(xx - w, yy), (xx + w, yy)], g[1]); p.line([(xx + w * .1, yy), (xx + w, yy)], g[2]); p.dot(xx + w, yy, g[3])
            if z % 7 == 0 and 8 < z < 60:
                p.poly([(xx + w, yy - 1.5), (xx + w, yy + 1.5), (xx + w + 3, yy - 1)], g[4])
        p.poly([(xx - 3, yy - 1), (xx + 3, yy - 1), (xx, yy + 5)], g[4])
        self.blob(p, x + 4, y - 5, 17, 8 + .6 * q, g, base=2.5)
        for z in range(40):  # neck, up and round
            a = z / 39
            xx, yy = x - 9 - 9 * math.sin(a * 2.2), y - 6 - 20 * a
            w = 4.8 - 2.2 * a
            p.line([(xx - w, yy), (xx + w, yy)], g[2]); p.line([(xx + w * .2, yy), (xx + w, yy)], g[3]); p.line([(xx - w, yy), (xx - w * .4, yy)], "#d8a060"); p.dot(xx + w, yy, g[4])
        hx, hy = x - 18, y - 28 + 1.2 * q
        p.poly([(hx + 4, hy - 5), (hx - 5, hy - 5), (hx - 17, hy + 1), (hx - 16, hy + 3), (hx - 5, hy + 5), (hx + 5, hy + 3)], g[2]); p.line([(hx + 4, hy - 5), (hx - 5, hy - 5), (hx - 17, hy + 1)], g[4]); p.line([(hx - 16, hy + 3), (hx - 5, hy + 5), (hx + 4, hy + 3)], g[0]); p.line([(hx - 14, hy + 2), (hx - 4, hy + 2)], g[0])
        for a, b in ((14, -12), (12, -7)):
            p.line([(hx + 2, hy - 4), (hx + a, hy + b)], "#f4d8a8", w=2)
        p.rect(hx - 6, hy - 2, hx - 5, hy - 1, "#fff080", 1)
        near = [(x - 2 + 6 * q, y - 38 - 7 * q), (x + 20 + 9 * q, y - 32 - 6 * q), (x + 32 + 8 * q, y - 16 - 4 * q), (x + 24 + 3 * q, y - 1)]
        self.wing(p, x + 1, y - 9, near, m, l, k, .25, 1)
        for a in (-8, 10):
            p.poly([(x + a - 4, y + 3), (x + a + 5, y + 3), (x + a + 3, y - 4), (x + a - 2, y - 4)], g[2]); p.line([(x + a - 5, y + 4), (x + a + 4, y + 4)], "#f4d8a8")
        self.snout = (hx - 17, hy + 1)

    _base = None

    def base(self):
        if self._base is None:
            m = Drake_base(self)
            self._base = m
        return self._base

    def glow(self, t):
        b = self.pulse(t)
        y = self.mouth + 2
        out = [(216, y, 190, 70, self.LAVA, .95 * b, .13), (216, y, 60, 34, self.LAVA, .5 * b, .20)]
        out += [(x, 104, 92, 62, self.LAVA, .75 * self.pulse(t, i * .3), .05) for i, x in enumerate((170, 208, 268))]
        out += [(x, 134, 120, 50, self.LAVA, .85 * self.pulse(t, x * .0031), .04) for x in range(30, W, 74)]
        return out + [(232, y - 28, 240, 120, (.9, .8, 1.0), .6 * self.flash(t), 0)]

    def breath(self, rgb, L, t):
        k = np.clip((V.Y - 96) / 20, 0, 1) * (V.Y < 124) * np.clip((V.X - 150) / 20, 0, 1) * np.clip((366 - V.X) / 20, 0, 1)  # heat shimmer
        s = np.floor(1.2 * dsin(V.Y * .9 - TAU * t * 3 + V.X * .05) * k + .5).astype(int)
        rgb = rgb[V.Y.astype(int) - V.y0, np.clip(V.X.astype(int) + s - V.x0, 0, V.w - 1)]
        return mist(rgb, L, t, 127, "#c05c38", 112, 12, .26, 36)

    def spark(self, d, t):
        y0 = self.mouth
        sparks(d, 216, y0, t, 40, 30, 40, ["#fff4b0", "#ffb040", "#ff6a20", "#a02c18"], .1, 2)
        for i in range(14):  # bombs thrown out of the crater
            q = (t * 2 + i * .29) % 1
            vx = (i * 37 % 60 - 30) * 1.5
            x, y = 216 + vx * q, y0 - 74 * q + 96 * q * q
            if q < .85:
                d.point((x, y), fill=(255, 220, 120)); d.point((x - vx * .02, y + (1 if q < .4 else -1)), fill=(240, 110, 40))
        for i in range(12):
            sparks(d, 14 + i * 37, 142, t, 5, 34, 110, ["#ffe080", "#ff9a30", "#e04a18", "#7a2414"], i * .137)
        if .60 < t < .64 or .685 < t < .715:
            pts = [(232, 30), (238, 23), (233, 17), (243, 10), (240, 3)] if t < .65 else [(250, 24), (246, 16), (254, 10), (252, 2)]
            d.line([(a, b - 36 + y0) for a, b in pts], fill=(255, 236, 240))
        x, y = self.snout
        for i in range(6):  # smoke and a spark on its breath
            q = (t * 2 + i / 6) % 1
            d.point((x - 3 - q * 12, y + 1 - q * 5 + math.sin(i * 2) * 2), fill=(255, 200, 110) if q < .3 else (190, 90, 60) if q < .6 else (110, 60, 60))


def Drake_base(s):
    """The still picture's own floor under the lake: what isn't it (skull, stones, spears) stays in front."""
    img = np.asarray(s.p.img).astype(int)
    q = P()
    edge = 116 + ridge(11, 0, (9, 3), (44, 1.5))
    ground(q, edge, "#2c1c24", "#7c5048", 11, "#d87848", tex=(60, 5), sun=1, haze=("#a84c30", .15))
    b = np.asarray(q.img).astype(int)
    return np.where((img == b).all(-1)[..., None], img, -1)


class AstralRift(Area):
    """The sky torn open over broken ground: the rift turns and pours light into a ring of standing stones. Islands of a drowned
    temple hang round it, a stair climbs toward it and stops, stars fall in."""
    body, moon = None, (216, 60, 9)
    skyc, far = ("#080618", "#140e40", "#2c1c70", "#58349c", "#a05cc0"), 112
    cloud, stars_n, ray, low = ("#000000", "#000000", 1, 0), 190, 0, ("#8c60d8", .18)
    fall, fallk = (.66, .56, 1.0), .50
    amb, rim, rimk = (.56, .52, .88), "#c8a8ff", .6
    S = ramp("1c163c 382c68 5c4c98 8c78cc c8b4f8")
    C = ramp("1c5cb0 2ca0dc 64e0f0 c0ffff ffffff")
    R = (216, 60)
    long, lean, world = 62, 13, (336, 20, 12)  # half the tear's length, how it leans; the ringed world: x, y, how big
    isles = ((66, 52, 74, 0.0, "temple"), (380, 52, 66, .35, "arch"), (140, 26, 26, .6, "tree"), (284, 24, 22, .15, "bare"), (30, 90, 24, .8, "crystal"), (338, 78, 20, .5, "tree"), (118, 78, 14, .3, "bare"), (312, 72, 14, .75, "crystal"))
    tall = {"R": (216, 10), "long": 106, "lean": -13, "world": (268, -66, 14), "isles": ((175, -40, 66, 0.0, "temple"), (263, 0, 50, .35, "arch"), (164, 34, 28, .6, "tree"), (276, 52, 16, .15, "bare"), (160, 80, 16, .8, "crystal"), (262, 78, 22, .5, "tree"), (272, -30, 12, .3, "bare"), (160, -4, 14, .75, "crystal"))}

    def paint(self, p):
        self.crag(p, peaks(3, 118, ((20, 70, 40), (74, 88, 44), (136, 96, 36), (300, 92, 36), (356, 74, 48), (420, 82, 44)), 7), ramp("20164c 34246c 54409c 7c64c8"), 3, (13, 12), .95, ("#7c4cb8", .1, .65), .2, 1.6)
        g = 122 + ridge(11, 0, (9, 3), (44, 1.5))
        self.crag(p, g, self.S, 13, (17, 8), .95, None, 1, .8)
        X, Y = V.X, V.Y
        # the pool the light falls in, cut round with a paved ring
        r_ = np.sqrt(((X - 216) / 74) ** 2 + ((Y - 134) / 11) ** 2)
        ang = datan2((Y - 134) * 6.7, X - 216) / TAU % 1
        m = (r_ < 1) & (Y > 121)
        p.paste(m, shaded(self.S, 2.7 + 1.0 * (h2(np.floor(ang * 26), np.floor(r_ * 5), 3) - .5) - 1.7 * ((ang * 26 % 1 < .07) | (np.abs(r_ * 5 % 1 - .04) < .05)) + .7 * (r_ > .95)), 0, 1)
        self.pool = r_ < .50
        # cracks, running out from under it
        self.cracks = []
        rr = random.Random(5)
        for i in range(12):
            q = TAU * i / 12 + .2
            x, y = 216 + 76 * math.cos(q), 134 + 11 * math.sin(q)
            if y < 128:
                continue
            pts = [(x, y)]
            for j in range(5):
                x += math.cos(q) * rr.uniform(9, 22) + rr.uniform(-4, 4); y += abs(math.sin(q)) * rr.uniform(1, 3) + rr.uniform(-1, 1.6)
                pts.append((x, y))
            self.cracks.append(pts)
        # the ring of stones
        self.ringst = []
        for i, (x, y, w, h, l) in enumerate(((130, 126, 13, 44, .06), (156, 122, 11, 34, .03), (276, 122, 11, 34, -.03), (302, 126, 13, 46, -.07), (108, 138, 15, 34, .10), (326, 138, 15, 28, -.12))):
            self.pillar(p, x, y, w, h, l, i)
        # the stair that stops
        for i in range(9):
            x, y = 330 + i * 9, 126 - i * 7
            if i in (6,):
                continue
            yy = y - (3 if i > 6 else 0)
            p.poly([(x - 12, yy), (x + 6, yy), (x + 9, yy + 3), (x - 9, yy + 3)], self.S[4]); p.poly([(x - 9, yy + 3), (x + 9, yy + 3), (x + 9, yy + 7), (x - 9, yy + 7)], self.S[2]); p.poly([(x - 12, yy), (x - 9, yy + 3), (x - 9, yy + 7), (x - 12, yy + 4)], self.S[1])
            if i < 6:
                p.rect(x - 7, yy + 8, x + 7, yy + 11 + (i * 5) % 6, self.S[1]); p.poly([(x - 5, yy + 12 + (i * 5) % 6), (x + 5, yy + 12 + (i * 5) % 6), (x + (i * 3) % 5 - 2, yy + 20 + (i * 5) % 6)], self.S[0])
        # crystals
        for x, y, s in ((62, 134, 1.15), (386, 138, 1.3), (30, 142, .8), (246, 146, .5), (172, 146, .55), (410, 128, .8)):
            for a, w, h, l in ((-9, 6, 13, -5), (9, 6, 15, 6), (-4, 7, 22, -3), (4, 7, 18, 3), (0, 9, 30, 1)):
                self.shard(p, x + a * s, y + 1, w * s, h * s, l * s, self.C, .30, .6)
            self.light(x, y - 10 * s, 50 * s, 34 * s, (.4, .85, 1.0), .7, .08, x * .003)
        self.art = [self.isle(w, kind, i) for i, (x, y, w, ph, kind) in enumerate(self.isles)]

    def pillar(self, p, x, g, w, h, lean, i):
        X, Y = V.X, V.Y
        up = g - Y
        cx = x + up * lean
        hw = w / 2 * (1 - .22 * np.clip(up / h, 0, 1)) + .6 * (noise(50 + i, Y * 5, X * 0, 40, 9) - .5)
        m = (np.abs(X - cx) <= hw) & (up >= 0) & (up <= h - np.abs(X - cx - 2) * .9)
        s = -1 if x > 216 else 1  # lit by the rift
        self.stone(p, m, self.S, 60 + i, (17, 20), 2.2, 1.0, 1, 1.5 * s * (X - cx) / hw - .7 * (up < 3), .6)
        self.ringst.append((x, g, h, lean, i))

    def isle(self, w, kind, seed):
        """A floating island as a sprite: turf of violet grass, hanging rock, what stands on it."""
        im, d = blank(w + 24, w + 70)
        cx, y0 = (w + 24) // 2, 50
        r = random.Random(seed + 3)
        a = np.zeros((im.height, im.width, 4), np.uint8)
        yy, xx = np.mgrid[0:im.height, 0:im.width].astype(np.float64)
        u = (xx - cx) / (w / 2)
        dep = w * .52 * np.clip(1 - pw(np.abs(u), 1.5), 0, 1) * (.62 + .7 * h2(np.floor((u + 2) * 5.3), seed, 3)) + 2
        m = (np.abs(u) < 1) & (yy >= y0) & (yy <= y0 + dep)
        tone, e, ox, oy = cells(xx + seed * 31, yy, 61 + seed, 9, 8)
        side = 1 if self.isles[seed][0] < 216 else -1
        v = 2.0 + 1.5 * (tone - .5) + 1.4 * side * u + .8 * side * ox - .8 * oy - 1.2 * (e < .1) - .8 * (yy - y0) / w
        v = np.where(yy < y0 + 2, 4, v)
        a[m, :3] = np.array(self.S)[np.clip(np.floor(v + .5), 0, 4).astype(int)][m]
        a[m, 3] = 255
        from PIL import Image, ImageDraw
        im = Image.fromarray(a, "RGBA"); d = ImageDraw.Draw(im)
        for _ in range(int(w * 1.6)):
            x = cx + r.uniform(-.5, .5) * w
            d.line((x, y0 + 1, x + r.choice((-1, 0, 1)), y0 - r.randint(1, 4)), fill=r.choice(("#6c4cc0", "#9c78ec", "#4c78c8", "#58c8d8")))
        S = ["#%02x%02x%02x" % tuple(k) for k in self.S]
        def col(x, h, broken=False):
            for i in range(5):
                d.line((x + i, y0 - h, x + i, y0), fill=S[(4, 3, 2, 3, 1)[i if side < 0 else 4 - i]])
            d.rectangle((x - 1, y0 - 2, x + 5, y0), fill=S[3])
            if not broken:
                d.rectangle((x - 1, y0 - h - 2, x + 5, y0 - h), fill=S[4])
        if kind == "temple":
            for i in range(3):
                d.rectangle((cx - 30 + i * 2, y0 - 1 - i, cx + 30 - i * 2, y0 - i), fill=S[4 - i % 2])
            for i, x in enumerate((-26, -14, -2, 10, 22)):
                col(cx + x, (24, 24, 24, 15, 9)[i], i > 2)
            d.rectangle((cx - 29, y0 - 31, cx + 5, y0 - 27), fill=S[3]); d.line((cx - 29, y0 - 31, cx + 5, y0 - 31), fill=S[4])
            d.polygon([(cx - 30, y0 - 32), (cx - 4, y0 - 44), (cx + 3, y0 - 41), (cx + 1, y0 - 36), (cx + 6, y0 - 32)], fill=S[2]); d.line((cx - 30, y0 - 32, cx - 4, y0 - 44), fill=S[4]); d.ellipse((cx - 13, y0 - 39, cx - 7, y0 - 33), fill="#68e4f0")
        elif kind == "arch":
            col(cx - 18, 26, True); col(cx + 12, 26, True)
            for z in range(50):
                q = math.pi * z / 49
                x, y = cx - 1 + 17 * math.cos(q), y0 - 26 - 14 * math.sin(q)
                if not 22 < z < 27:
                    d.rectangle((x - 2, y - 2, x + 2, y + 1), fill=S[3 if z % 5 else 1]); d.line((x - 2, y - 2, x + 2, y - 2), fill=S[4])
            for x, y in ((-6, -8), (4, -14), (-2, -20)):
                d.rectangle((cx + x, y0 + y, cx + x + 2, y0 + y + 2), fill="#a0f8ff")
        elif kind == "tree":
            d.line((cx, y0, cx + 1, y0 - 12), fill="#4c2c5c", width=3); d.line((cx, y0 - 8, cx - 6, y0 - 15), fill="#4c2c5c", width=2)
            from .living_areas_kit import leaves
            leaves(d, [(cx + 2, y0 - 19, 11, 7), (cx - 7, y0 - 17, 6, 4), (cx + 9, y0 - 15, 6, 4)], ramp("5c2c88 8c44b8 c070e0 f0a8f8 ffe0ff"), r, (1.6, 2.6))
        elif kind == "crystal":
            for x, h in ((-3, 8), (3, 9), (0, 14)):
                d.polygon([(cx + x - 2, y0), (cx + x, y0 - h), (cx + x + 2, y0)], fill="#48c8e8"); d.line((cx + x, y0 - h, cx + x - 1, y0), fill="#d8ffff")
        return im, cx, y0

    def pulse(self, t):
        return .86 + .14 * sin(t) + .05 * sin(t * 3)

    def field(self, t):
        """Signed 'inside' of the tear."""
        x, y = self.R
        z = self.long / 62
        v = (V.Y - y + 4) / self.long
        mid = x + self.lean * dsin(v * 3.1) + 5 * dsin(v * 8 * z + 1) + 2 * dsin(v * 19 * z)
        keep = np.clip(1 - v * v, 0, 1)
        wid = 19 * np.sqrt(keep) * (.9 + .1 * sin(t)) + 2.6 * dsin(V.Y * .34 + TAU * t) * keep + 1.6 * dsin(V.Y * .9 - TAU * t * 2) * keep
        return wid - np.abs(V.X - mid), mid, np.abs(v) < 1

    def heaven(self, rgb, t):
        X, Y = V.X, V.Y
        n, m = flow(132, t, 30, 8, 6, 34, 4)[..., None], flow(140, t, -26, 5, 5, 40, 4)[..., None]
        rgb = rgb + arr("#8c34d0") * smooth(.46, .80, n) * .72 + arr("#1c98b8") * smooth(.50, .84, m) * .62
        # a ringed world, low on the left
        px, py, pr = self.world
        q = np.sqrt((X - px) ** 2 + (Y - py) ** 2) / pr
        sh_ = np.clip(.95 + .5 * (X - px) / pr - .2 * (Y - py) / pr, .15, 1.4)[..., None]
        body = (arr("#7c50c8") + (arr("#e098e8") - arr("#7c50c8")) * (.5 + .5 * dsin((Y - py) * .9 + 1.4 * dsin(X * .10)))[..., None]) * sh_
        u, w = (X - px) + (Y - py) * .35, (Y - py) - (X - px) * .28
        ring = np.sqrt((u / (23 * pr / 12)) ** 2 + (w / (5.0 * pr / 12)) ** 2)
        band = (ring > .72) & (ring < 1) & (np.abs(ring - .86) > .03)
        rgb = np.where((band & (w < 0))[..., None], arr("#c8a0e8") * .8, rgb)
        rgb = np.where((q < 1)[..., None], body, rgb)
        rgb = np.where((band & (w >= 0))[..., None], arr("#f0d0ff") * (.75 + .25 * (ring > .86))[..., None], rgb)
        x, y = self.R
        dx, dy = X - x, (Y - y) * 1.3  # arms winding in
        rr = dhyp(dx, dy) + 1
        a = datan2(dy, dx)
        arm = np.clip(dsin(a * 3 + dlog(rr) * 5 + TAU * t), 0, 1) ** 2 * dexp(-rr / 86)
        arm2 = pw(np.clip(dsin(a * 5 + dlog(rr) * 7 + TAU * t * 2 + 1), 0, 1), 4) * dexp(-rr / 70)
        rgb = rgb + arr("#b068ff") * arm[..., None] * 1.0 + arr("#60d8ff") * arm2[..., None] * .55
        f, mid, ok = self.field(t)
        rgb = rgb + arr("#8a50ff") * (dexp(-np.clip(-f, 0, 99) / 13) * ok)[..., None] * .9 * self.pulse(t)
        k = np.clip(f / 18, 0, 1)[..., None]
        w1 = flow(141, t, 0, -80, 50, 16, 4)[..., None]
        s = pw(np.clip(dsin((V.X - mid) * .55 + V.Y * .16 - TAU * t * 2 + 5 * w1[..., 0]), 0, 1), 3)[..., None]
        core = (arr("#1c74d8") * (1 - k) + arr("#7cf4f8") * k) * (.55 + .85 * w1) + arr("#ffffff") * (s * .45 + np.clip(k - .72, 0, 1) * 1.6)
        rgb = np.where(((f > 0) & ok)[..., None], core, rgb)
        rgb = np.where(((np.abs(f) < 1.5) & ok)[..., None], arr("#f0d0ff"), rgb)
        return np.where(((np.abs(f + 2.6) < .8) & ok)[..., None], arr("#a868ff"), rgb)

    def move(self, p, t):
        for (x, y, w, ph, kind), (im, cx, y0) in zip(self.isles, self.art):
            yy = y + 3.2 * sin(t + ph)
            p.stamp(im, x - cx, yy - y0, .85)
            for i in range(4 if w > 20 else 2):  # crumbs beneath
                a, b = x + (i - 1.5) * w * .16, yy + w * .56 + 3 + 3 * sin(t + ph + i * .3) + (i % 2) * 4
                p.poly([(a - 2, b), (a, b - 2), (a + 2, b), (a, b + 3)], self.S[2 + i % 2], 0, .85)
        # stars falling off the temple's lip
        (x, y, w, ph, _) = self.isles[0]
        yy = y + 3.2 * sin(t + ph)
        for i in range(60):
            q = (t * 2 + i * .618) % 1
            a = x + 25 + (i % 5) - 2 + q * 3
            b = yy + 1 + q * q * 64
            if b < 122:
                p.dot(a, b, ("#ffffff", "#a0f4ff", "#6cb0ff")[i % 3], 1 - q * .7)
        b = self.pulse(t)
        n = flow(150, t, 20, 0, 40, 8, 2)
        p.paste(self.pool, arr("#38b8e8") * (.55 + .8 * n[..., None]) * b + arr("#c0ffff") * (np.clip(1 - np.sqrt(((V.X - 216) / 30) ** 2 + ((V.Y - 134) / 4.4) ** 2), 0, 1) ** .5)[..., None] * .7, .85, 1)
        for i, pts in enumerate(self.cracks):
            q = .55 + .45 * sin(t * 2 - i * .2)
            p.line(pts, mixc("#6040c0", "#90f0ff", q), .45 + .5 * q)
        self.rk = []
        for x, g, h, lean, i in self.ringst:  # runes round the ring
            k = max(0.0, sin(t - i * .165)) ** 1.5
            self.rk.append(k)
            for j in range(3 if h > 32 else 2):
                rune = ("#.##..#.#", ".#.#.#.#.", "##..#..##", "#.#.#.###", ".####.#..", "#...#.###")[(i + j * 2) % 6]
                cy = g - h * .78 + j * 10
                cx = x + (g - cy) * lean
                for z, ch in enumerate(rune):
                    if ch == "#":
                        p.rect(cx - 1 + z % 3, cy + z // 3 * 2, cx - 1 + z % 3, cy + z // 3 * 2 + 1, mixc("#4c3c84", "#c0ffff", k), .9 * k)

    def glow(self, t):
        b = self.pulse(t)
        out = [(216, 70, 260, 130, (.66, .46, 1.0), .95 * b, .03), (216, 122, 150, 60, (.36, .92, 1.0), .95 * b, .07)]
        return out + [(x, g - h * .55, 26, 32, (.4, .95, 1.0), .8 * k, .08 * k) for (x, g, h, l, i), k in zip(self.ringst, self.rk) if k > .05]

    def breath(self, rgb, L, t):
        q = np.clip(1 - np.abs(V.X - 216) / (13 + np.clip(V.Y - 74, 0, 70) * .34), 0, 1) * smooth(84, 116, V.Y) * (V.Y < 139)
        s = .75 + .25 * dsin(V.X * .8 + TAU * t) * dsin(V.Y * .22 - TAU * t * 2)
        rgb = rgb + arr("#58dcf4") * (q * s * .55 * self.pulse(t))[..., None]
        return mist(rgb, L, t, 83, "#a078f0", 118, 9, .34, 40, 8)

    def spark(self, d, t):
        x0, y0 = self.R
        for i in range(56):  # stars drawn in, round and round
            q = (1 - (t + i * .618)) % 1
            r = 12 + 150 * q ** 1.3
            a = TAU * (i * .381966 + (1 - q) * .9)
            x, y = x0 + r * math.cos(a), y0 + r * .55 * math.sin(a)
            if V.top <= y < 118 and q > .06:
                c_ = (255, 255, 255) if q > .55 else (196, 168, 255)
                d.point((x, y), fill=c_)
                if i % 4 == 0:
                    a2 = a - .05
                    d.line([x, y, x0 + (r + 4) * math.cos(a2), y0 + (r + 4) * .55 * math.sin(a2)], fill=(150, 130, 240))
        if .12 < t < .19 or .62 < t < .69:  # an arc, earthing on an island
            tx, ty = ((198, -52) if t < .4 else (246, -20)) if self.up else (92, 44) if t < .4 else (346, 30)
            pts = [(x0 + (tx - x0) * i / 11, y0 - 8 + (ty - y0 + 8) * i / 11 + (0 if i in (0, 11) else ((i * 37 + int(t * 48)) % 11) - 5)) for i in range(1, 12)]
            d.line([(a, b + 1) for a, b in pts], fill=(110, 150, 255)); d.line(pts, fill=(216, 255, 255))
        for i in range(30):  # motes lifting off the ring
            q = (t + i * .41) % 1
            d.point((216 + ((i * 43) % 170 - 85) + 4 * sin(q + i * .2), 142 - q * 62), fill=(170, 250, 255) if q < .5 else (140, 110, 230))
        q = (t * 1.0 + .3) % 1  # a comet
        if q < .35:
            x, y = (300 - q * 420, -92 + q * 90) if self.up else (420 - q * 330, 8 + q * 44)
            for i in range(14):
                d.point((x + i * 1.4, y - i * .5), fill=tuple(int(v * (1 - i / 15)) for v in (230, 240, 255)))
