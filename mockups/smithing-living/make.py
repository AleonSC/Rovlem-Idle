"""Mockup: Smithing's lava works (backdrop_lava.py) redrawn in "living light": the same cavern under the forge (lava
falls feeding a river, a paddle wheel driving a chain of buckets up a timber shaft to the furnace above), drawn unlit
and lit per pixel by the lava itself, ordered-dithered per channel (11 levels), as one 4 s loop. Wide is the same
864x150 as today's (twice the others, so SkillPanel.AlignLavaShaft can still slide the shaft under your furnace) and
tall for portrait (144x256, the lava works upright, in place of today's forge wall).

What moves: the river flows, dark crust plates drifting on it and cracking to show the glow, bubbles swelling and
popping; the falls pour with bright cores and splash, throwing steam; the light pulses with the lava and ripples up the
cavern walls; glowing veins in the rock throb; the wheel turns in the current; the bucket chain climbs, full buckets
glowing, empty ones coming back down; drips of lava fall from the buckets; embers and sparks drift up; heat shimmer
wavers over the river; smoke curls under the roof.

Run: python3 mockups/smithing-living/make.py   (Pillow + numpy)
"""

import base64
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.backdrop_kit import finish  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import hexc  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
HOT = np.array((1.0, 0.52, 0.22))
LAVA = [(106, 22, 10), (176, 48, 26), (224, 88, 42), (245, 154, 47), (255, 211, 106), (255, 242, 176)]

# The wide layout keeps today's: the shaft at x 432 (SkillPanel.LavaShaftX), the falls and the wheel where they were.
WIDE = {"size": (864, 150), "roof": 4, "river": (124, 134), "lift": 432, "falls": [293, 628], "wheel": 358,
        "columns": [(150, 40), (520, 34), (760, 46)], "veins": 10}
TALL = {"size": (144, 256), "roof": 4, "river": (224, 236), "lift": 72, "falls": [118], "wheel": 32,
        "columns": [(12, 28)], "veins": 4}


def c(h):
    return hexc(h)[:3]


class Works:
    def __init__(self, lay):
        self.L = lay
        self.w, self.h = lay["size"]
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        self.D = np.tile(BAYER - 0.5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        self.r = random.Random("smithing-living-%d" % self.w)
        self._draw()

    def blob(self, x, y, rx, ry):
        px, py = (self.xx - x) / rx, (self.yy - y) / ry
        g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        return g * g

    # ------------------------------------------------------------------ the still room, unlit

    def _draw(self):
        L, w, h, r = self.L, self.w, self.h, self.r
        rt, rb = L["river"]
        img = Image.new("RGBA", (w, h))
        d = ImageDraw.Draw(img)
        for y in range(h):  # the cavern's back wall, darker high up
            k = y / h
            d.line([0, y, w, y], fill=(int(40 + 20 * k), int(30 + 12 * k), int(28 + 8 * k)))
        for _ in range(w * h // 200):  # rock: angular slabs, a lit facet on top, cracks between
            x, y = r.randint(-10, w + 10), r.randint(0, rt + 6)
            sw, sh = r.randint(8, 18), r.randint(6, 12)
            col = c(r.choice(["#4a3a32", "#54423a", "#463630", "#503e36", "#3e302a"]))
            j = [r.randint(-2, 2) for _ in range(6)]
            pts = [(x + j[0], y), (x + sw * 0.6, y - 2 + j[1]), (x + sw, y + sh * 0.3 + j[2]), (x + sw - 1 + j[3], y + sh),
                   (x + 2 + j[4], y + sh + 1), (x - 2, y + sh * 0.5 + j[5])]
            d.polygon(pts, fill=tuple(int(v * 0.55) for v in col))
            inner = [(px + (x + sw / 2 - px) * 0.12, py + (y + sh / 2 - py) * 0.12) for px, py in pts]
            d.polygon(inner, fill=col)
            d.polygon([inner[0], inner[1], inner[2], (x + sw / 2, y + sh * 0.35)], fill=tuple(min(255, v + 14) for v in col))
            d.line([inner[3], inner[4]], fill=tuple(min(255, v + 24) for v in col))  # the underside catches the lava light
        for x0, cw in L["columns"]:  # basalt columns standing out from the wall
            for k in range(cw // 7):
                x = x0 + k * 7
                top = r.randint(20, 60)
                d.rectangle([x, top, x + 6, rt - 2], fill=c(r.choice(["#3a3036", "#343038", "#3e343a"])))
                d.line([x, top, x, rt - 2], fill=c("#5a5058"))
                d.line([x + 6, top, x + 6, rt - 2], fill=c("#201a1e"))
                d.polygon([(x, top), (x + 3, top - 3), (x + 6, top)], fill=c("#4a4048"))
                for y in range(top + r.randint(6, 14), rt - 4, r.randint(10, 18)):
                    d.line([x + 1, y, x + 5, y], fill=c("#28222a"))
        self.veins = []  # glowing cracks in the rock: polylines that throb
        for _ in range(L["veins"]):
            x, y = r.randint(10, w - 10), r.randint(L["roof"] + 18, rt - 20)
            pts = [(x, y)]
            for _ in range(r.randint(6, 12)):
                x += r.choice((-1, 0, 1, 1))
                y += r.choice((1, 1, 2))
                pts.append((x, y))
            self.veins.append((pts, r.random()))
            d.line(pts, fill=c("#2a1410"))
        roof = L["roof"]  # the roof: strata, then rough teeth and stalactites
        d.rectangle([0, 0, w, roof + 6], fill=c("#241c18"))
        for x in range(0, w, 5):
            ln = r.randint(2, 8) + (r.randint(6, 14) if r.random() < 0.12 else 0)
            d.polygon([(x, roof + 6), (x + r.randint(4, 7), roof + 6), (x + 3, roof + 6 + ln)], fill=c("#2a201c"))
        for x in L["falls"]:  # the fissures the falls pour from, with lips of cooled rock
            d.polygon([(x - 10, roof + 14), (x + 10, roof + 12), (x + 6, roof + 24), (x - 6, roof + 24)], fill=c("#0c0807"))
            d.polygon([(x - 13, roof + 24), (x + 12, roof + 24), (x + 9, roof + 28), (x - 10, roof + 28)], fill=c("#3a2c26"))
        lx = L["lift"]  # the shaft cut up through the rock, timber-lined, iron-banded
        d.rectangle([lx - 14, 0, lx + 14, rt - 6], fill=c("#1c1410"))
        for x in (lx - 16, lx + 14):
            d.rectangle([x, 0, x + 2, rt - 6], fill=c("#6a4a2c"))
            d.line([x, 0, x, rt - 6], fill=c("#8a6640"))
            for y in range(4, rt - 6, 10):
                d.rectangle([x - 1, y, x + 3, y + 1], fill=c("#6a707a"))
        for y in range(10, rt - 10, 22):  # cross braces
            d.line([lx - 14, y, lx + 14, y + 10], fill=c("#4a3220"))
        for sy in (8, rt - 2):  # sprockets
            d.ellipse([lx - 8, sy - 8, lx + 8, sy + 8], outline=c("#6a707a"), width=2)
            d.ellipse([lx - 2, sy - 2, lx + 2, sy + 2], fill=c("#9aa0aa"))
        d.rectangle([0, rt - 3, w, rt - 1], fill=c("#4a3c32"))  # far bank
        d.line([0, rt - 3, w, rt - 3], fill=c("#6a5a4c"))
        d.rectangle([0, rb + 1, w, h], fill=c("#3a2e28"))  # near bank: scree and cooled crust
        d.line([0, rb + 1, w, rb + 1], fill=c("#5a4a3e"))
        for _ in range(w // 3):
            x, y = r.randint(0, w), r.randint(rb + 3, h)
            d.point((x, y), fill=c(r.choice(["#4a3c32", "#2a201c", "#5a4840"])))
        self.base = img
        self.crust = [(r.randint(0, w), r.randint(rt + 1, rb - 2), r.randint(6, 16), r.randint(2, 3)) for _ in range(w // 20)]
        self.embers = [(r.random(), r.random(), r.random()) for _ in range(w // 16)]

    # ------------------------------------------------------------------ the moving parts and the lava mask

    def lava(self, d, m, t):
        """Draws the lava (the falls, the river with its crust, the bubbles) and marks it in the emission mask m."""
        L, w = self.L, self.w
        rt, rb = L["river"]
        roof = L["roof"]
        md = ImageDraw.Draw(m)
        for y in range(rt, rb + 1):  # the river's bands, brightest mid-stream, pulsing in streaks that flow right
            mm = abs(y - (rt + rb) / 2) / ((rb - rt) / 2)
            base = 3 if mm < 0.35 else 2 if mm < 0.75 else 1
            d.line([0, y, w, y], fill=LAVA[base])
            md.line([0, y, w, y], fill=150 + 30 * base)
        r = random.Random(4)
        for _ in range(w // 10):  # bright streaks flowing right, a pattern that repeats every 96 px
            sx, sy, ln = r.randrange(96), r.randint(rt + 1, rb - 1), r.randint(3, 9)
            for x in range(int(sx + t * 96) - 192, w + 96, 96):
                d.line([x, sy, x + ln, sy], fill=LAVA[4])
                d.point((x + ln, sy), fill=LAVA[5])
        for x0, y, ln, th in self.crust:  # crust plates drifting on the current, cracked
            x = (x0 + t * 96) % (w + 40) - 20
            d.rectangle([x, y, x + ln, y + th - 1], fill=(58, 34, 26))
            d.line([x + ln // 2, y, x + ln // 2 + 1, y + th - 1], fill=LAVA[3])
            md.rectangle([x, y, x + ln, y + th - 1], fill=60)
        for j in range(w // 40):  # bubbles swelling and popping
            ph = r.random()
            bx = r.randint(4, w - 4)
            p = (t * 2 + ph) % 1
            if p < 0.7:
                rr = 1 + p * 2.5
                d.ellipse([bx - rr, rt + 2 - rr, bx + rr, rt + 2 + rr * 0.5], fill=LAVA[4], outline=LAVA[2])
            elif p < 0.8:
                for k in (-2, 2):
                    d.point((bx + k, rt - 1 - (p - 0.7) * 30), fill=LAVA[5])
        for x in L["falls"]:  # the falls: a bright core sliding down over a darker sheet
            for y in range(roof + 22, rt + 2):
                half = 3 if y < (roof + rt) / 2 else 4
                ys = (y - t * 144) % 48
                for k in range(-half, half + 1):
                    edge = abs(k) == half
                    hot = ((int(ys) * 73856093) ^ ((k + 3) * 19349663) ^ (x * 83492791)) % 1000 < 110
                    col = LAVA[1] if edge else LAVA[5] if hot else LAVA[4] if k == 0 else LAVA[3]
                    wob = int(round(math.sin(ys * TAU / 16))) if edge else 0
                    d.point((x + k + wob, y), fill=col)
                md.line([x - half, y, x + half, y], fill=255)
            for k in range(10):  # the splash where it meets the river
                p = (t * 3 + k / 10) % 1
                a = math.pi + math.pi * (k + 0.5) / 10
                sx, sy = x + math.cos(a) * 9 * p, rt + math.sin(a) * 8 * p + 14 * p * p
                if sy < rt + 1:
                    d.point((sx, sy), fill=LAVA[5] if p < 0.4 else LAVA[3])

    def machine(self, d, t):
        """The paddle wheel turning in the current, its chain to the lift, and the buckets climbing."""
        L = self.L
        rt, rb = L["river"]
        lx, cx = L["lift"], L["wheel"]
        cy, rr = rt - 6, 13
        d.line([cx, cy, lx, rt - 10], fill=c("#2e3036"), width=2)
        d.line([cx, cy - 2, lx, rt - 12], fill=c("#4a4e56"))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=c("#4a4448"), width=2)
        for k in range(10):
            a = k * TAU / 10 + TAU * t / 2  # turns half round a loop (5 paddles: it matches)
            ex, ey = cx + rr * math.cos(a), cy + rr * math.sin(a)
            d.line([cx, cy, ex, ey], fill=c("#3e3a40"))
            qx, qy = cx + (rr + 3) * math.cos(a), cy + (rr + 3) * math.sin(a)
            d.line([ex, ey, qx, qy], fill=c("#5a5258"), width=3)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=c("#5a5e66"))
        gap = 12
        off = (t * N / 2) % gap  # the chain climbs half a px a frame: 2 buckets a loop
        for x in (lx - 5, lx + 5):
            for y in range(8, rt - 2, 2):
                if (y + int(off) * (1 if x < lx else -1)) % 4 < 2:
                    d.point((x, y), fill=c("#8a909a"))
        self.buckets = []
        for y in np.arange(8 + (gap - off) % gap, rt - 8, gap):  # full ones up the left run
            d.rectangle([lx - 11, y, lx - 5, y + 4], fill=c("#34363c"))
            d.line([lx - 10, y, lx - 6, y], fill=LAVA[4])
            d.point((lx - 8, y + 1), fill=LAVA[5])
            self.buckets.append((lx - 8, y))
        for y in np.arange(8 + off % gap, rt - 8, gap):  # empty ones down the right
            d.rectangle([lx + 5, y, lx + 11, y + 4], fill=c("#2e3036"))
            d.line([lx + 6, y + 4, lx + 10, y + 4], fill=c("#2a2c32"))
        for k in range(3):  # drips falling from the full buckets
            p = (t * 2 + k / 3) % 1
            d.point((lx - 8 + (k - 1), 20 + k * 30 + p * 24), fill=LAVA[3])
        d.rectangle([lx - 5, 0, lx + 5, 3], fill=c("#4a4e56"))  # the chute up to the furnace
        d.rectangle([lx - 3, 0, lx + 3, 2], fill=LAVA[4])

    # ------------------------------------------------------------------ the light and the frame

    def frame(self, t):
        L, w, h = self.L, self.w, self.h
        rt, rb = L["river"]
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        vk = []
        for pts, ph in self.veins:  # veins throbbing
            g = 0.5 + 0.5 * math.sin(TAU * (t + ph))
            vk.append(g)
            d.line(pts, fill=tuple(int(a + (b - a) * g) for a, b in zip(LAVA[1], LAVA[4])))
        m = Image.new("L", (w, h))
        self.lava(d, m, t)
        self.machine(d, t)
        alb = np.asarray(img.convert("RGB")).astype(np.float64) * 1.25
        Lf = np.zeros((h, w, 3)) + np.array((0.22, 0.17, 0.2))
        # the river's light up the walls, rippling with the flow
        dist = np.clip((rt - self.yy) / (rt + 10), 0, 1)
        ripple = 1 + 0.12 * np.sin(self.xx / 23 - TAU * t * 2) + 0.06 * np.sin(self.xx / 9 + TAU * t * 3)
        Lf += ((1 - dist) * (1 - dist) * 1.3 * ripple)[..., None] * HOT
        Lf += (np.clip(1 - (self.yy - rb) / 30, 0, 1) * (self.yy > rb))[..., None] * HOT * 0.8
        for x in L["falls"]:  # each fall lights a column of the wall
            pulse = 1 + 0.1 * math.sin(TAU * (t * 2 + x / 97))
            Lf += (self.blob(x, (rt + L["roof"]) / 2, 60, rt * 0.75) * 1.4 * pulse)[..., None] * HOT
        for (pts, ph), g in zip(self.veins, vk):
            x, y = pts[len(pts) // 2]
            Lf += (self.blob(x, y, 16, 16) * 0.6 * g)[..., None] * HOT
        lx = L["lift"]
        Lf += (self.blob(lx - 8, rt * 0.5, 22, rt * 0.6) * 0.7)[..., None] * HOT
        Lf += (self.blob(lx, 0, 40, 18) * 0.9)[..., None] * HOT
        sel = (np.asarray(m).astype(np.float64) / 255.0)[..., None]
        rgb = alb * Lf * (1 - sel) + alb * 0.85 * sel
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        q = (np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8)
        y0 = max(0, rt - 28)  # heat shimmer: rows over the river waver
        for y in range(y0, rt - 2):
            s = int(round(math.sin(TAU * (t * 2 + y / 7)) * (y - y0) / (rt - y0)))
            if s:
                q[y] = np.roll(q[y], s, axis=0)
        out = Image.fromarray(q, "RGB").convert("RGBA")
        self.post(out, t)
        e = np.clip(np.minimum(np.minimum(self.xx, self.yy), np.minimum(w - 1 - self.xx, h - 1 - self.yy)) / 18, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return out

    def post(self, out, t):
        """Steam off the falls, smoke under the roof, embers and sparks rising."""
        L, w = self.L, self.w
        rt, rb = L["river"]
        sm = Image.new("RGBA", out.size)
        sd = ImageDraw.Draw(sm)
        for x in L["falls"]:
            for j in range(6):
                p = (t + j / 6) % 1
                sx, sy = x + (j - 3) * 3 + 6 * math.sin(TAU * (p + t) + j), rt - 2 - p * 40
                rr = 2 + p * 6
                sd.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(170, 150, 140, int(70 * (1 - p) * min(1, p * 5))))
        for j in range(w // 60):  # smoke drifting under the roof
            p = (t + j * 0.37) % 1
            sx = (j * 61 + p * 60) % w
            sy = L["roof"] + 12 + 3 * math.sin(TAU * (p + j * 0.2))
            sd.ellipse([sx - 10, sy - 3, sx + 10, sy + 3], fill=(60, 44, 40, int(60 * math.sin(math.pi * p))))
        out.alpha_composite(sm)
        d = ImageDraw.Draw(out)
        for xa, ya, ph in self.embers:  # embers rising off the river, swaying, fading
            p = (ya + t) % 1
            x = xa * w + 5 * math.sin(TAU * (p * 2 + ph))
            y = rt - 2 - p * (rt - L["roof"] - 10)
            if p < 0.85 and math.sin(TAU * (t * 4 + ph)) > -0.5:
                d.point((x, y), fill=LAVA[5] if p < 0.3 else LAVA[4] if p < 0.6 else LAVA[2])


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def today():
    from art import backdrop_lava as lava
    return finish(lava.smithing(random.Random("smithing")))


def gif(frames, scale, name):
    big = [f.resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)


def main():
    wide, tall = Works(WIDE), Works(TALL)
    wf = [flat(wide.frame(i / N)) for i in range(N)]
    tf = [flat(tall.frame(i / N)) for i in range(N)]
    W, H = WIDE["size"]
    pad = 8
    cmp = Image.new("RGB", (W + pad * 2, H * 2 + pad * 3), (13, 11, 9))
    cmp.paste(flat(today()), (pad, pad))
    cmp.paste(wf[0], (pad, H + pad * 2))
    cmp.resize((cmp.width * 2, cmp.height * 2), Image.NEAREST).save(os.path.join(OUT, "0-today-vs-new.png"))
    wf[0].crop((232, 0, 632, 150)).resize((1200, 450), Image.NEAREST).save(os.path.join(OUT, "1-closeup.png"))
    gif([f.crop((216, 0, 648, 150)) for f in wf], 2, "smithing-middle.gif")
    gif(wf, 1, "smithing-whole.gif")
    gif(tf, 2, "smithing-tall.gif")

    def b64(n):
        return base64.b64encode(open(os.path.join(OUT, n), "rb").read()).decode()
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Smithing - living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;margin:8px 8px 20px 0;max-width:100%}</style></head><body>'
                '<h3>The middle, as it shows under the furnace (2x)</h3><img src="data:image/gif;base64,' + b64("smithing-middle.gif") + '">'
                '<h3>The whole 864 px scene (1x)</h3><img src="data:image/gif;base64,' + b64("smithing-whole.gif") + '">'
                '<h3>Portrait (2x)</h3><img src="data:image/gif;base64,' + b64("smithing-tall.gif") + '"></body></html>')


if __name__ == "__main__":
    main()
