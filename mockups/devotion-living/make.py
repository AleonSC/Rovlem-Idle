"""Mockup: Devotion in "living light": the temple behind the pyres (Tools/ArtGen backdrop_devotion.py), bare and dressed
for each of the 7 gods, drawn unlit and lit per pixel: a shaft of the god's light falls from the round window onto the
statue, the braziers' fires flicker and throw their light on the pillars and flagstones, the statue's halo breathes,
the window's sky glows. Ordered-dithered per channel (11 levels), 4 s loops at 12 fps, wide (432x150) and tall
(144x256).

What moves: dust motes drift in the shaft; the braziers' flames dance and their smoke curls up; the hangings sway.
Per god: Solenne's golden chaff drifts down, Aurel's coin stacks glint, Meridane's caustics ripple over the stones and
her shallows shimmer, Varkhul's cracks pulse with heat and embers rise, Pellwick's lanterns glow and fireflies
wander, Korrath's war banners stream and sparks fly from the braziers, Morvaine's grave-candles flicker cold green and
ash falls. Bare (no patron): cold braziers, grey light and dust.

Run: python3 mockups/devotion-living/make.py   (Pillow + numpy)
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
from art import backdrop_devotion as dv  # noqa: E402
from art.backdrop_kit import bricks  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import ART, hexc  # noqa: E402
import statues  # noqa: E402  (the detailed statues, mockups/devotion-living/statues.py)

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
W, H = dv.W, dv.H
CX, FLOOR = dv.CX, dv.FLOOR
GODS = ["none", "solenne", "aurel", "meridane", "varkhul", "pellwick", "korrath", "morvaine"]
NAMES = {"none": "No patron", "solenne": "Solenne, the Dawn Mother", "aurel": "Aurel, the Gilded Scale",
         "meridane": "Meridane, the Drowned Queen", "varkhul": "Varkhul, the Anvil-Father",
         "pellwick": "Pellwick, the Grinning Thief", "korrath": "Korrath, the Red Banner", "morvaine": "Morvaine, the Ash Widow"}
TW, TH, TOY = 144, 256, 106  # tall: the temple's middle (x 144..288) under more wall


def c(h):
    return np.array(hexc(h)[:3], np.float64) / 255


def blob(XX, YY, x, y, rx, ry):
    px, py = (XX - x) / rx, (YY - y) / ry
    g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
    return g * g


def unlit(theme):
    """The temple without its baked light: no glows, cold braziers, no hangings (they sway: their own layer)."""
    keep = dv.glow
    dv.glow = lambda *a, **k: None
    try:
        t = dict(theme, flame=None, motes_n=0, hanging=dv.nothing)
        base = dv.temple(t, random.Random("devotion"))
        hang = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for hx in dv.HANG:
            theme["hanging"](hang, ImageDraw.Draw(hang), hx)
    finally:
        dv.glow = keep
    return base, hang


class Temple:
    def __init__(self, god, tall=False):
        self.god, self.tall = god, tall
        self.t = dict(dv.NONE if god == "none" else dv.THEMES[god], statue=statues.STATUES[god])
        base, hang = unlit(self.t)
        self.w, self.h = (TW, TH) if tall else (W, H)
        self.ox, self.oy = (-144, TOY) if tall else (0, 0)
        if tall:  # more of the back wall above, with a frieze
            big = Image.new("RGBA", (TW, TH))
            d = ImageDraw.Draw(big)
            bricks(d, 0, 0, TW, TOY + 8, self.t["wall"], self.t["mortar"], random.Random("devotion-tall"), 16, 7)
            pcol = hexc(self.t["pillar"][2])
            d.rectangle([0, TOY - 2, TW, TOY + 3], fill=pcol)
            for x in range(4, TW, 12):
                d.rectangle([x, TOY + 4, x + 5, TOY + 7], fill=pcol)
            d.rectangle([0, 20, TW, 24], fill=pcol)
            big.alpha_composite(base.crop((144, 0, 288, H)), (0, TOY))
            base = big
            hb = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
            keep, dv.glow = dv.glow, (lambda *a, **k: None)
            try:
                for hx in (8, TW - 8):  # the hangings at the sides, above
                    self.t["hanging"](hb, ImageDraw.Draw(hb), hx)
            finally:
                dv.glow = keep
            hb2 = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
            hb2.alpha_composite(hb, (0, 28))
            hang = hb2
        self.base = np.asarray(base.convert("RGB")).astype(np.float64)
        self.hang = np.asarray(hang).astype(np.float64)
        w, h = self.w, self.h
        self.YY, self.XX = np.mgrid[0:h, 0:w].astype(np.float64)
        self.D = np.tile(BAYER - 0.5, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]
        P = self.P
        wx, wy, r = dv.WIN
        # The window's sky: self-lit.
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).ellipse([*P(wx - r, wy - r), *P(wx + r, wy + r)], fill=255)
        self.win = np.asarray(m).astype(np.float64) / 255
        # The shaft: from the window down onto the statue and the altar, slanting a little.
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon([P(wx - 14, wy + 8), P(wx + 14, wy + 8), P(wx + 34, FLOOR + 14), P(wx - 40, FLOOR + 14)], fill=255)
        self.shaft = np.asarray(m.filter(ImageFilter.GaussianBlur(7))).astype(np.float64) / 255
        self.light = np.array(self.t["light"] or (190, 200, 225), np.float64) / 255
        self.flame = self.t["flame"]
        self.flight = np.array(self.t["flame_light"] or (0, 0, 0), np.float64) / 255
        amb = {"none": 0.8, "varkhul": 0.72, "morvaine": 0.78, "pellwick": 0.78}.get(god, 0.86)
        self.amb = amb * (0.65 + 0.35 * self.light)
        # Self-lit bits found by colour in the drawing (cracks, lanterns, candle flames).
        self.emit = np.zeros((h, w))
        cols = {"varkhul": ["#ff7a2a", "#c8501a", "#ffb060"], "morvaine": ["#9af0c0"],
                "pellwick": []}.get(god, [])
        for col in cols:
            self.emit += (np.abs(self.base - np.array(hexc(col)[:3])).sum(axis=2) < 6)
        r = random.Random("dv-" + god + ("t" if tall else ""))
        self.motes = [(r.uniform(-1, 1), r.uniform(0, 1), r.random(), r.uniform(0.3, 1)) for _ in range(40)]
        self.parts = [(r.uniform(0, 1), r.uniform(0, 1), r.random(), r.random()) for _ in range(60)]
        self.glints = []
        if god == "aurel":
            gold = (np.abs(self.base - np.array(hexc("#f6d060")[:3])).sum(axis=2) < 6) & (self.YY > (FLOOR - 30 + self.oy))
            ys, xs = np.nonzero(gold)
            for _ in range(24):
                k = r.randrange(len(ys))
                self.glints.append((int(xs[k]), int(ys[k]), r.random()))
        self.candles = []
        if god == "morvaine":
            ys, xs = np.nonzero(np.abs(self.base - np.array(hexc("#9af0c0")[:3])).sum(axis=2) < 6)
            seen = set()
            for x, y in zip(xs, ys):
                key = (int(x) // 6, int(y) // 10)
                if key not in seen:
                    seen.add(key)
                    self.candles.append((int(x), int(y)))
        self.lanterns = []
        if god == "pellwick":
            hl = self.hang[..., :3]
            for col in ((122, 240, 122), (246, 208, 96), (240, 122, 208)):
                ys, xs = np.nonzero((np.abs(hl - np.array(col)).sum(axis=2) < 6) & (self.hang[..., 3] > 0))
                seen = set()
                for x, y in zip(xs, ys):
                    key = (int(x) // 5, int(y) // 8)
                    if key not in seen:
                        seen.add(key)
                        self.lanterns.append((int(x), int(y), col))

    def P(self, x, y):
        return (x + self.ox, y + self.oy)

    def braziers(self):
        return [self.P(bx, 112) for bx in dv.BRAZIERS if 0 <= bx + self.ox < self.w]

    def frame(self, t):
        w, h, XX, YY = self.w, self.h, self.XX, self.YY
        god = self.god
        breath = 0.85 + 0.15 * math.sin(TAU * t)
        # The hangings, swaying (rows shifted, more lower down), over the wall.
        sway = 2.6 if god == "korrath" else 1.2
        hang = np.zeros_like(self.hang)
        top = 14 + (28 if self.tall else 0) + (0 if self.tall else 0)
        for y in range(h):
            if self.hang[y, :, 3].any():
                k = max(0.0, (y - top) / 60.0)
                s = int(round(sway * k * math.sin(TAU * (t * (2 if god == "korrath" else 1) + y / 30.0))))
                hang[y] = np.roll(self.hang[y], s, axis=0)
        a = hang[..., 3:4] / 255
        alb = self.base * (1 - a) + hang[..., :3] * a
        # Light.
        L = np.zeros((h, w, 3)) + self.amb
        L += (self.shaft * 0.42 * breath)[..., None] * self.light
        sx, sy = self.P(CX, 56)
        L += (blob(XX, YY, sx, sy, 60, 70) * 0.25 * breath)[..., None] * self.light
        fl = []
        if self.flame:
            for j, (bx, by) in enumerate(self.braziers()):
                f = 0.8 + 0.12 * math.sin(TAU * (t * 3 + j * 0.4)) + 0.08 * math.sin(TAU * (t * 7 + j))
                fl.append(f)
                L += (blob(XX, YY, bx, by - 6, 150, 100) * 0.75 * f)[..., None] * self.flight
                L += (blob(XX, YY, bx, by - 6, 40, 30) * 0.5 * f)[..., None] * self.flight
        if god == "meridane":  # caustics rippling over the stones
            ca = np.array([math.sin(TAU * (t + x / 23.0)) for x in range(w)])[None, :]
            cb = np.array([math.sin(TAU * (y / 17.0 - t)) for y in range(h)])[:, None]
            cc = np.array([math.sin(TAU * (2 * t + (x * 0.6) / 11.0)) for x in range(w)])[None, :]
            pat = np.clip((ca * cb + cc * 0.6) - 0.6, 0, 1)
            L += (pat * 0.35)[..., None] * self.light
        if god == "varkhul":  # the cracks' heat
            L += (blob(XX, YY, *self.P(CX, FLOOR + 14), 220, 30) * 0.35 * (0.7 + 0.3 * math.sin(TAU * t)))[..., None] * self.flight
        for x, y in self.candles:
            f = 0.75 + 0.25 * math.sin(TAU * (t * 3 + x * 0.13))
            L += (blob(XX, YY, x, y, 14, 12) * 0.6 * f)[..., None] * np.array((0.6, 0.95, 0.75))
        for x, y, col in self.lanterns:
            f = 0.8 + 0.2 * math.sin(TAU * (t * 2 + x * 0.05))
            L += (blob(XX, YY, x, y, 16, 14) * 0.5 * f)[..., None] * (np.array(col) / 255)
        rgb = alb * L
        win = self.win[..., None]
        rgb = rgb * (1 - win) + alb * 1.15 * win
        pulse = 0.65 + 0.35 * math.sin(TAU * t)
        if self.emit.any():
            e = np.clip(self.emit, 0, 1)[..., None] * (pulse if god == "varkhul" else 1.0)
            rgb = rgb * (1 - e) + self.base * 1.2 * e
        if self.lanterns:
            ha = (hang[..., 3] > 0) & (np.abs(hang[..., :3] - hang[..., :3].max(axis=2, keepdims=True)).sum(axis=2) > 80)
            lit = ha[..., None] * (hang[..., :3].max(axis=2, keepdims=True) > 200)
            rgb = rgb * (1 - lit) + hang[..., :3] * lit
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
        lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        # Flames and their smoke.
        if self.flame:
            for j, (bx, by) in enumerate(self.braziers()):
                for col, hmax, shrink in zip(self.flame, (13, 9, 5), (0, 1, 3)):
                    for k in range(-6 + shrink + 1, 6 - shrink, 2):
                        hh = hmax * (0.65 + 0.35 * math.sin(TAU * (t * 4 + k * 0.17 + j * 0.3 + shrink * 0.1)))
                        lean = 1.2 * math.sin(TAU * (t * 2 + j))
                        d.polygon([(bx + k - 1, by), (bx + k + lean, by - hh), (bx + k + 2, by)], fill=hexc(col))
                for s in range(5):  # smoke curling up
                    p = (t + s / 5) % 1
                    yy = by - 14 - p * 70
                    xx = bx + 5 * math.sin(TAU * (p * 1.5 + s * 0.3 + j * 0.5))
                    rr = 2 + p * 5
                    d.ellipse([xx - rr, yy - rr * 0.7, xx + rr, yy + rr * 0.7], fill=(90, 84, 90, int(70 * (1 - p))))
        # Dust motes in the shaft.
        mote = tuple(int(255 * min(1, v * 0.4 + 0.65)) for v in self.light)
        wx, wy, _ = dv.WIN
        for u, v, ph, b in self.motes:
            p = (v + t * 0.25) % 1
            yy = wy + 12 + p * (FLOOR - wy - 6)
            xx = wx + u * (12 + p * 30) + 3 * math.sin(TAU * (t + ph))
            tw = 0.5 + 0.5 * math.sin(TAU * (t * 2 + ph * 3))
            if tw > 0.3:
                X, Y = self.P(xx, yy)
                d.point((X, Y), fill=mote + (int(220 * b * tw),))
        # Per god.
        r = self.parts
        if god == "solenne":  # golden chaff drifting down
            for u, v, ph, b in r[:30]:
                p = (v + t * 0.5) % 1
                X, Y = u * w + 6 * math.sin(TAU * (t + ph)), p * h
                d.line([X, Y, X + 1, Y + 1], fill=(246, 216, 120, 200))
        if god == "aurel":
            for x0, y0, ph in self.glints:
                k = math.sin(TAU * (t * 2 + ph * 5))
                if k > 0.7:
                    d.point((x0, y0), fill=(255, 255, 230, 255))
                    d.point((x0 - 1, y0), fill=(255, 246, 200, 160))
                    d.point((x0 + 1, y0), fill=(255, 246, 200, 160))
                    d.point((x0, y0 - 1), fill=(255, 246, 200, 160))
            for u, v, ph, b in r[:20]:
                p = (v - t * 0.2) % 1
                d.point((u * w, h * 0.15 + p * h * 0.7), fill=(255, 220, 120, int(150 * (0.5 + 0.5 * math.sin(TAU * (t * 3 + ph))))))
        if god == "meridane":  # the shallows shimmering
            fy = FLOOR + self.oy
            for u, v, ph, b in r:
                y = fy + 3 + v * (h - fy - 4)
                x0 = (u * w + t * w * 0.25 * (1 if ph > 0.5 else -1)) % w
                if math.sin(TAU * (t * 2 + ph * 4)) > -0.2:
                    d.line([x0, y, x0 + 3 + 4 * b, y], fill=(170, 230, 236, 170))
            for u, v, ph, b in r[:12]:  # bubbles rising
                p = (v + t) % 1
                d.point((u * w + 2 * math.sin(TAU * (t * 2 + ph)), h - p * h * 0.9), fill=(200, 240, 245, int(180 * (1 - p))))
        if god in ("varkhul", "korrath"):  # embers and sparks rising
            for j, (bx, by) in enumerate(self.braziers()):
                for u, v, ph, b in r[j * 15:(j + 1) * 15]:
                    p = (v + t * (1.5 if god == "korrath" else 1)) % 1
                    X = bx + (u - 0.5) * 10 + 8 * math.sin(TAU * (p + ph)) * p
                    Y = by - 6 - p * 80
                    d.point((X, Y), fill=(255, int(200 - 120 * p), 80, int(255 * (1 - p))))
            if god == "varkhul":
                for u, v, ph, b in r[30:]:
                    p = (v + t * 0.5) % 1
                    d.point((u * w, h - p * h), fill=(255, 140, 60, int(200 * (1 - p))))
        if god == "pellwick":  # fireflies wandering
            for u, v, ph, b in r[:14]:
                X = u * w + 14 * math.sin(TAU * (t + ph))
                Y = h * 0.2 + v * h * 0.6 + 8 * math.sin(TAU * (t * 2 + ph * 2))
                k = 0.5 + 0.5 * math.sin(TAU * (t * 2 + ph * 7))
                if k > 0.35:
                    d.point((X, Y), fill=(200, 255, 140, int(255 * k)))
                    d.point((X + 1, Y), fill=(160, 240, 110, int(120 * k)))
        if god == "morvaine":  # candle flames and ash falling
            for x0, y0 in self.candles:
                f = math.sin(TAU * (t * 3 + x0 * 0.13))
                d.line([x0 + (1 if f > 0.6 else 0), y0 - 2 - (1 if f > 0 else 0), x0, y0], fill=(220, 255, 236, 255))
            for u, v, ph, b in r:
                p = (v + t * 0.3) % 1
                d.point((u * w + 6 * math.sin(TAU * (t + ph)), p * h), fill=(170, 170, 176, int(170 * b)))
        if god == "none":  # cold: dust settling from the broken window
            for u, v, ph, b in r[:20]:
                p = (v + t * 0.15) % 1
                d.point((u * w, p * h), fill=(180, 184, 190, int(110 * b)))
        out.alpha_composite(lay)
        e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(w - 1 - XX, h - 1 - YY)) / 18, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return out


def flat(img):
    bg = Image.new("RGBA", img.size, (18, 16, 14, 255))
    bg.alpha_composite(img)
    return bg.convert("RGB")


def gif(frames, scale, name):
    big = [flat(f).resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)


def main():
    pad = 6
    sheet = Image.new("RGB", (2 * (W + pad) + pad, 8 * (H + pad) + pad), (13, 11, 9))
    tall = Image.new("RGB", (8 * (TW + pad) + pad, TH + pad * 2), (13, 11, 9))
    for i, god in enumerate(GODS):
        name = "devotion" if god == "none" else "devotion_" + god
        today = Image.open(os.path.join(ART, "Backdrops", name + ".png")).convert("RGB")
        sheet.paste(today, (pad, pad + i * (H + pad)))
        s = Temple(god)
        frames = [s.frame(k / N) for k in range(N)]
        sheet.paste(flat(frames[5]), (W + pad * 2, pad + i * (H + pad)))
        gif(frames, 2, "devotion-%s.gif" % god)
        ts = Temple(god, tall=True)
        tf = [ts.frame(k / N) for k in range(N)]
        tall.paste(flat(tf[5]), (pad + i * (TW + pad), pad))
        if god in ("solenne", "varkhul", "morvaine"):
            gif(tf, 2, "devotion-%s-tall.gif" % god)
    # Close-ups of the statues: today's, then the detailed one lit (4x).
    cu = Image.new("RGB", (8 * 112 + 8, 2 * 120 + 12), (13, 11, 9))
    for i, god in enumerate(GODS):
        name = "devotion" if god == "none" else "devotion_" + god
        today = Image.open(os.path.join(ART, "Backdrops", name + ".png")).convert("RGB")
        cu.paste(today.crop((CX - 56, 0, CX + 56, 120)), (4 + i * 112, 4))
        cu.paste(flat(Temple(god).frame(5 / N)).crop((CX - 56, 0, CX + 56, 120)), (4 + i * 112, 128))
    cu.resize((cu.width * 2, cu.height * 2), Image.NEAREST).save(os.path.join(OUT, "2-statues-today-vs-detailed.png"))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(OUT, "0-today-vs-living.png"))
    tall.resize((tall.width * 2, tall.height * 2), Image.NEAREST).save(os.path.join(OUT, "1-tall.png"))

    def b64(n):
        return base64.b64encode(open(os.path.join(OUT, n), "rb").read()).decode()
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>Devotion - living light</title><style>'
            'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
            'img{image-rendering:pixelated;margin:8px 8px 20px 0;max-width:100%}</style></head><body>']
    for god in GODS:
        html.append('<h3>%s (2x)</h3><img src="data:image/gif;base64,%s">' % (NAMES[god], b64("devotion-%s.gif" % god)))
        if os.path.exists(os.path.join(OUT, "devotion-%s-tall.gif" % god)):
            html.append('<img src="data:image/gif;base64,%s">' % b64("devotion-%s-tall.gif" % god))
    with open(os.path.join(OUT, "preview.html"), "w") as fh:
        fh.write("".join(html) + "</body></html>")


if __name__ == "__main__":
    main()
