"""Mockup: Inscription's mystical library (library.py) in "living light": the same room (shelves floor to ceiling round
three tall arched windows, the gallery rail, the ladder, the rune rug), drawn unlit and lit per pixel by its own
lights: the windows at the hour (their sky, the sun or moon crossing them, the shafts they throw leaning with it),
floating candles, the rug's runes and the magic in the air. Ordered-dithered per channel (11 levels), a 4 s loop per
look (night, dawn, day, dusk) like the other skills that follow the time of day, wide (432x150) and tall (144x256).

What moves: books fly across the room flapping their covers; an open grimoire floats over the rug turning its pages,
letters of light lifting off it; the rug's rune ring turns and glows; floating candles bob and flicker; dust drifts
down the window shafts; motes of magic glint and drift; rune-marked spines twinkle on the shelves; stars twinkle in the
windows at night.

Run: python3 mockups/inscription-living/make.py   (Pillow + numpy)
"""

import base64
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import library as lib  # noqa: E402
from art.backdrop_kit import finish  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import hexc  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
HOURS = {"night": 23.0, "dawn": 6.5, "day": 12.0, "dusk": 19.0}
LOOKS = {  # ambient, the windows' strength, the candles'
    "night": ((0.42, 0.44, 0.64), 0.6, 1.0), "dawn": ((0.72, 0.66, 0.74), 0.9, 0.5),
    "day": ((1.0, 0.98, 0.94), 1.0, 0.25), "dusk": ((0.72, 0.62, 0.66), 0.9, 0.7)}
CANDLE = np.array((1.0, 0.76, 0.46))
ARC = np.array((0.5, 0.6, 1.0))

WIDE = {"size": (432, 150), "floor": 132, "windows": lib.WINDOWS, "ladder": 155, "rug": (216, 60),
        "grimoire": (216, 116), "candles": [(36, 34), (128, 26), (176, 44), (268, 30), (300, 48), (396, 36)],
        "lanes": [(30, 0, 0.0), (58, 1, 0.45), (80, 2, 0.75)]}
TALL = {"size": (144, 256), "floor": 226, "windows": [(58, 40, 86, 150)], "ladder": 28, "rug": (72, 50),
        "grimoire": (72, 190), "candles": [(20, 60), (124, 80), (40, 120), (110, 160)],
        "lanes": [(70, 0, 0.0), (130, 1, 0.5)]}


def c(h):
    return hexc(h)[:3]


class Library:
    def __init__(self, lay):
        self.L = lay
        self.w, self.h = lay["size"]
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        self.D = np.tile(BAYER - 0.5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        self.books = lib.book_strips()
        self._draw()

    def blob(self, x, y, rx, ry):
        px, py = (self.xx - x) / rx, (self.yy - y) / ry
        g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        return g * g

    def _draw(self):
        """The room unlit, as library.backdrop draws it, without its rays, motes and night dimming."""
        L, w, h = self.L, self.w, self.h
        fl = L["floor"]
        rng = random.Random(7)
        img = Image.new("RGBA", (w, h))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w, h], fill=c("#241e2c"))
        edges = [0] + [v for b in L["windows"] for v in (b[0] - 6, b[2] + 6)] + [w]
        self.spines = []
        for a, b in zip(edges[::2], edges[1::2]):
            lib._shelf(d, a, b, 6, fl, rng)
        px = img.load()
        for y in range(6, fl):  # the rune-marked spines (the shelf's blue points), to twinkle
            for x in range(w):
                if px[x, y][:3] == c("#a8b8f0"):
                    self.spines.append((x, y))
        for b in L["windows"]:  # stone wall round each window
            d.rectangle([b[0] - 6, 0, b[2] + 6, fl], fill=c("#2e2838"))
            for yy in range(2, fl, 8):
                d.line([(b[0] - 6, yy), (b[2] + 6, yy)], fill=c("#262030"))
        d.rectangle([0, 4, w, 6], fill=c("#6a4426"))  # gallery rail
        lx = L["ladder"]
        for x in (lx - 5, lx + 5):
            d.line([(x, 8), (x - 8, fl)], fill=c("#7a5430"), width=2)
        for k in range((fl - 14) // 12 + 1):
            y = 14 + k * 12
            off = 8 * (y - 8) / (fl - 8)
            d.line([(lx - 5 - off, y), (lx + 5 - off, y)], fill=c("#7a5430"))
        d.rectangle([0, fl, w, h], fill=c("#2a2230"))  # floorboards and the rug
        for x in range(0, w + 40, 18):
            d.line([(x, fl), (x - 6 - (h - fl) // 3, h)], fill=c("#1e1824"))
        d.line([(0, fl), (w, fl)], fill=c("#4a3e4e"))
        rx, rw = L["rug"]
        ry = fl + (h - fl) // 2 - 1
        d.ellipse([rx - rw, ry - 6, rx + rw, ry + 6], fill=c("#3a2e58"))
        d.ellipse([rx - rw + 4, ry - 4, rx + rw - 4, ry + 4], outline=c("#5a4a88"))
        self.rug = (rx, ry, rw)
        self.base = img
        self.glass = np.zeros((h, w))
        for b in L["windows"]:
            self.glass = np.maximum(self.glass, np.asarray(lib._arch((w, h), b)).astype(np.float64) / 255.0)
        r = random.Random(3)
        self.motes = [(r.uniform(8, w - 8), r.uniform(12, fl - 10), r.random()) for _ in range(w // 16)]

    # ------------------------------------------------------------------

    def shafts(self, li):
        """The windows' shafts (three panes each) leaning from the sun or moon, to the floor, a soft mask 0..1."""
        L, w, h = self.L, self.w, self.h
        fl = L["floor"]
        m = Image.new("L", (w, h))
        d = ImageDraw.Draw(m)
        lean = 0.9 * (0.5 - li.p) * 2
        for x0, y0, x1, y1 in L["windows"]:
            top = y0 + (x1 - x0) // 2
            drop = fl + 4 - top
            dx = drop * lean
            for a, b, al in ((0.0, 0.33, 150), (0.38, 0.62, 200), (0.67, 1.0, 140)):
                ax, bx = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b
                sp = (bx - ax) * 0.6
                d.polygon([(ax, top), (bx, top), (bx + dx + sp, fl + 4), (ax + dx - sp, fl + 4)], fill=al)
            cx = (x0 + x1) / 2 + dx
            ww = (x1 - x0) * 1.4
            d.ellipse([cx - ww, fl, cx + ww, fl + 8], fill=170)
        return np.asarray(m.filter(ImageFilter.GaussianBlur(2))).astype(np.float64) / 255.0

    def frame(self, look, t):
        L, w, h = self.L, self.w, self.h
        fl = L["floor"]
        amb, win, cand = LOOKS[look]
        li = lib.Light(HOURS[look])
        img = self.base.copy()
        for b in L["windows"]:
            lib.window(img, b, li, random.Random(b[0] + int(t * 4)))  # stars change every second
        d = ImageDraw.Draw(img)
        rx, ry, rw = self.rug
        for j in range(12):  # the rug's rune ring turning
            a = TAU * (j / 12 + t / 4)
            x, y = rx + (rw - 10) * math.cos(a), ry + 3 * math.sin(a)
            d.point((x, y), fill=c("#9ab0ff"))
        gx, gy = L["grimoire"]
        gy += 3 * math.sin(TAU * t)  # the grimoire floating, bobbing
        d.polygon([(gx - 17, gy - 1), (gx, gy + 4), (gx + 17, gy - 1), (gx + 17, gy + 3), (gx, gy + 8), (gx - 17, gy + 3)], fill=c("#6a2a3a"))
        d.polygon([(gx - 16, gy - 3), (gx, gy + 2), (gx, gy + 5), (gx - 16, gy)], fill=c("#f0e8d0"))
        d.polygon([(gx + 16, gy - 3), (gx, gy + 2), (gx, gy + 5), (gx + 16, gy)], fill=c("#ddd4bc"))
        d.line([gx, gy + 2, gx, gy + 7], fill=c("#3a1a20"))
        p = (t * 2) % 1  # a page turning, twice a loop
        a = math.pi * p
        tx = gx + 15 * math.cos(a)
        tyy = gy - 3 - 9 * math.sin(a)
        d.polygon([(gx, gy + 2), (tx, tyy), (tx, tyy + 3), (gx, gy + 5)], fill=c("#fff8e4"))
        for k in range(3):
            d.line([gx - 13, gy - 1 + k * 1.5, gx - 4, gy + 2 + k * 1.5], fill=c("#8aa0f0"))
            d.line([gx + 4, gy + 2 + k * 1.5, gx + 13, gy - 1 + k * 1.5], fill=c("#8a7a6a"))
        alb = np.asarray(img.convert("RGB")).astype(np.float64) * 1.25
        Lf = np.zeros((h, w, 3)) + np.array(amb)
        sh = self.shafts(li)
        ray = np.array(li.ray) / 255.0
        breathe = 1 + 0.07 * math.sin(TAU * t)
        Lf += (sh * 1.5 * li.k * win * breathe)[..., None] * ray
        for x0, y0, x1, y1 in L["windows"]:
            Lf += (self.blob((x0 + x1) / 2, (y0 + y1) / 2, 46, 60) * 0.5 * li.k * win)[..., None] * ray
        cands = []
        for j, (x, y) in enumerate(L["candles"]):  # floating candles, bobbing
            yb = y + 2 * math.sin(TAU * (t + j * 0.17))
            cands.append((x, yb))
            fk = 1 + 0.14 * math.sin(TAU * (t * 3 + j * 0.4)) + 0.06 * math.sin(TAU * (t * 7 + j))
            Lf += (self.blob(x, yb, 54, 46) * (0.25 + 0.75 * cand) * 0.9 * fk)[..., None] * CANDLE
        rp = 1 + 0.15 * math.sin(TAU * t * 2)
        Lf += (self.blob(rx, ry, rw + 20, 14) * 0.8 * rp + self.blob(gx, gy, 30, 26) * 0.7 * rp)[..., None] * ARC
        sel = self.glass[..., None] * 0.9
        rgb = alb * Lf * (1 - sel) + alb * sel
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
        self.post(out, look, t, sh, li, cands, (gx, gy))
        e = np.clip(np.minimum(np.minimum(self.xx, self.yy), np.minimum(w - 1 - self.xx, h - 1 - self.yy)) / 18, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return out

    def post(self, out, look, t, sh, li, cands, grim):
        L, w = self.L, self.w
        fl = L["floor"]
        d = ImageDraw.Draw(out)
        for j, (x, y) in enumerate(cands):  # the candles: wax and flame
            d.rectangle([x - 1, y + 1, x + 1, y + 6], fill=(240, 232, 214))
            fl_ = math.sin(TAU * (t * 3 + j * 0.4))
            d.point((x, y), fill=(255, 240, 180))
            d.point((x, y - 1), fill=(255, 200, 90))
            if fl_ > -0.3:
                d.point((x + (1 if fl_ > 0.6 else 0), y - 2), fill=(255, 150, 50))
        for j, (x, y) in enumerate(self.spines):  # rune-marked spines twinkling
            if math.sin(TAU * (t * 2 + j * 0.37)) > 0.7:
                d.point((x, y), fill=(220, 230, 255))
        r = random.Random(5)  # dust drifting down the shafts
        if li.k * LOOKS[look][1] > 0.25:
            for _ in range(w // 3):
                xa, ya = r.uniform(0, w), r.uniform(10, fl)
                y = 10 + (ya - 10 + (fl - 10) * t * 0.5) % (fl - 10)
                xx = xa + 3 * math.sin(TAU * t + ya)
                if 0 <= xx < w and sh[int(y), int(xx)] > 0.35 and math.sin(TAU * (t * 3 + ya)) > -0.2:
                    d.point((xx, y), fill=li.ray)
        for x, y, ph in self.motes:  # motes of magic drifting
            mx = x + 4 * math.sin(TAU * (t + ph))
            my = y - 3 * math.sin(TAU * (t * 2 + ph))
            b = math.sin(TAU * (t * 2 + ph))
            if b > -0.2:
                d.point((mx, my), fill=(200, 214, 255) if b > 0.6 else (130, 150, 230))
        gx, gy = grim  # letters of light lifting off the grimoire
        for j in range(6):
            p = (t * 1.5 + j / 6) % 1
            x = gx - 6 + j * 2.4 + 3 * math.sin(TAU * (p + j * 0.2))
            y = gy - 2 - p * 34
            if p < 0.9:
                col = (220, 230, 255) if p < 0.4 else (140, 160, 240)
                d.point((x, y), fill=col)
                if j % 2 == 0:
                    d.point((x + 1, y), fill=col)
        for lane_y, n, ph in L["lanes"]:  # books flying across, flapping
            p = (t + ph) % 1
            bx = -24 + p * (w + 24)
            by = lane_y + 3 * math.sin(TAU * (t * 2 + ph))
            f = self.books[n % len(self.books)][int(t * N / 3) % 4]
            out.alpha_composite(f, (int(bx), int(by)))


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def gif(frames, scale, name):
    big = [f.resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)


def main():
    wide, tall = Library(WIDE), Library(TALL)
    W, H = WIDE["size"]
    pad = 8
    order = ["day", "dusk", "night", "dawn"]
    sheet = Image.new("RGB", (W * 2 + pad * 2, (H * 2 + pad) * 5 + pad), (13, 11, 9))
    sheet.paste(flat(finish(lib.backdrop(12.0, W, H))).resize((W * 2, H * 2), Image.NEAREST), (pad, pad))
    tsheet = Image.new("RGB", ((144 * 2 + pad) * 4 + pad, 256 * 2 + pad * 2), (13, 11, 9))
    for k, look in enumerate(order):
        wf = [flat(wide.frame(look, i / N)) for i in range(N)]
        tf = [flat(tall.frame(look, i / N)) for i in range(N)]
        gif(wf, 2, "inscription-%s.gif" % look)
        gif(tf, 2, "inscription-%s-tall.gif" % look)
        sheet.paste(wf[6].resize((W * 2, H * 2), Image.NEAREST), (pad, pad + (H * 2 + pad) * (k + 1)))
        tsheet.paste(tf[6].resize((288, 512), Image.NEAREST), (pad + (288 + pad) * k, pad))
    sheet.save(os.path.join(OUT, "0-today-then-day-dusk-night-dawn.png"))
    tsheet.save(os.path.join(OUT, "1-tall-day-dusk-night-dawn.png"))

    def b64(n):
        return base64.b64encode(open(os.path.join(OUT, n), "rb").read()).decode()
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>Inscription - living light</title><style>'
            'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
            'img{image-rendering:pixelated;margin:8px 8px 20px 0;max-width:100%}</style></head><body>']
    for look in order:
        html.append('<h3>%s (2x)</h3><img src="data:image/gif;base64,%s"><img src="data:image/gif;base64,%s">'
                    % (look.capitalize(), b64("inscription-%s.gif" % look), b64("inscription-%s-tall.gif" % look)))
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write("".join(html) + "</body></html>")


if __name__ == "__main__":
    main()
