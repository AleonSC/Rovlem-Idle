"""Fletching's "living light" backdrop (living_backdrops.py; mockups/fletching-detailed): the bowyer's workshop redrawn
in full, unlit, then lit per pixel by its own lights and ordered-dithered per channel (11 levels), as one 4 s loop.

- A mullioned window lets in the afternoon sun: slanting shafts that breathe, a bright pool on the floor boards, dust
  drifting in the light; outside, trees sway against the sky.
- On the wall: longbows (and a recurve) on pegs, quivers, a drying line of goose feathers that sway in the draught; now
  and then one slips loose and drifts to the floor.
- A heavy workbench: a stave in a vise, drawknife and spokeshave, shavings, a box of arrow shafts, a jar of feathers, a
  fletching jig, and a glue pot steaming over a little brazier whose embers flicker and throw a warm pool of light.
- A lantern swinging from the beam, a barrel of finished arrows, staves leaning on the wall, a target with arrows in it.

Drawn wide (432x150) and tall (144x256), each with its own layout. Only + - * / sqrt on numpy, so the art check
matches on any CPU.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

from .backdrop_kit import planks

TAU = math.tau
SUN = np.array((1.0, 0.9, 0.7))
FLETCH = ["#c84a3a", "#f0ece0", "#4a6a9a", "#e0b040", "#f0ece0"]
LEVELS = 11

# Each layout: floor, window glass (x0,y0,x1,y1), how far the shafts travel right on the way to the floor, posts, bows
# (x, top, bottom), the recurve's x, quivers, the feather line (x0, x1, y, count), the bench (x0, x1, top) and its items'
# x, the brazier's embers, the lantern's hook, the barrel (x0, x1, top), the staves' x and the target (x, y, r; on a stand or hung).
WIDE_LAYOUT = dict(
    floor=124, win=(38, 30, 86, 78), lean=70, posts=(24, 196, 408),
    bows=[(108 + 14 * k, 24, 92) for k in range(5)], recurve=180, quivers=(206, 226), quiver_y=40,
    line=(206, 300, 26, 10), bench=(146, 300, 100), box=244, jar=268, jig=286, tools=True, brazier=(276, 98),
    lantern=(338, 16), barrel=(314, 336, 102), staves=386, target=(372, 92, 16), stand=True)
TALL_LAYOUT = dict(
    floor=226, win=(14, 32, 56, 80), lean=60, posts=(4, 139),
    bows=[(78 + 16 * k, 26, 88) for k in range(3)], recurve=None, quivers=(30,), quiver_y=148,
    line=(12, 132, 102, 12), bench=(56, 138, 194), box=None, jar=90, jig=104, tools=False, brazier=(124, 192),
    lantern=(128, 15), barrel=(10, 32, 200), staves=None, target=(104, 140, 15), stand=False)


class Sky:
    """Through the window: sky, a far hill and trees that sway."""

    def __init__(self, t):
        self.t = t

    def draw(self, d, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            k = (y - y0) / (y1 - y0)
            c = tuple(int(a + (b - a) * k) for a, b in zip((150, 196, 232), (232, 228, 200)))
            d.line([x0, y, x1, y], fill=c)
        d.polygon([(x0, y1 - 14), (x0 + 20, y1 - 20), (x1, y1 - 12), (x1, y1), (x0, y1)], fill=(120, 150, 110))
        for k, (tx, r) in enumerate(((x0 + 8, 9), (x0 + 30, 11), (x1 - 4, 8))):
            sway = 1.5 * math.sin(TAU * self.t + k * 1.7)
            d.line([tx, y1, tx, y1 - 12], fill=(80, 60, 40))
            d.ellipse([tx - r + sway, y1 - 12 - 2 * r, tx + r + sway, y1 - 12], fill=(70, 110, 60))
            d.ellipse([tx - r // 2 + sway, y1 - 10 - 2 * r, tx + r // 3 + sway, y1 - 12 - r], fill=(110, 150, 80))


class Workshop:
    def __init__(self, g):
        self.g = g
        w, h = g.w, g.h
        self.L = WIDE_LAYOUT if w > h else TALL_LAYOUT
        rng = random.Random("fletching-living-%dx%d" % (w, h))
        self.base = self._wall(rng)
        d = ImageDraw.Draw(self.base)
        self._bows(d)
        self._bench(d, rng)
        self._right(d, rng)
        # backdrop_kit.finish's darkening towards the edges, as an array (its brightness and colour are per frame)
        dx, dy = (g.xx - w / 2) / (w / 2), (g.yy - h / 2) / (h / 2)
        a = np.clip((np.sqrt(dx * dx + dy * dy) - 0.55) / 0.85, 0, 1) * (80 / 255)
        self.vig = (1 - a)[..., None]
        self.vig_add = a[..., None] * np.array((10.0, 8.0, 6.0))
        self.dust = []
        r = random.Random(5)
        for _ in range(140 * w * h // (432 * 150)):
            self.dust.append((r.uniform(20, w - 20), r.uniform(18, self.L["floor"]), r.choice([1, 1, 2])))

    # ------------------------------------------------------------------------------------------------- the still parts
    def _wall(self, rng):
        w, h, L = self.g.w, self.g.h, self.L
        fl = L["floor"]
        img = Image.new("RGB", (w, h), (0, 0, 0))
        d = ImageDraw.Draw(img)
        planks(d, 0, 12, w, fl, ["#7a5a36", "#82603a", "#745532", "#7e5c38"], rng, 11)
        d.rectangle([0, fl - 14, w, fl], fill="#5a4026")  # wainscot
        d.line([0, fl - 14, w, fl - 14], fill="#8a6a44")
        for x in range(4, w, 16):
            d.line([x, fl - 13, x, fl - 1], fill="#4a3420")
        d.rectangle([0, 0, w, 11], fill="#3a2818")  # the roof beam and rafters
        d.rectangle([0, 11, w, 15], fill="#5a3e24")
        d.line([0, 15, w, 15], fill="#2a1c10")
        for x in range(10, w, 48):
            d.polygon([(x, 0), (x + 8, 0), (x + 24, 11), (x + 16, 11)], fill="#4a321c")
        for x in L["posts"]:
            d.rectangle([x - 3, 15, x + 3, fl], fill="#5e4228")
            d.line([x - 3, 15, x - 3, fl], fill="#3a2818")
            d.line([x + 3, 15, x + 3, fl], fill="#7a5a36")
        d.rectangle([0, fl, w, h], fill="#6a4a2c")  # floor boards, shavings and a feather or two
        for y in range(fl + 3, h, 5):
            d.line([0, y, w, y], fill="#4a321c")
            off = rng.randint(0, 30)
            for x in range(-off, w, 34):
                d.line([x, y - 4, x, y], fill="#4a321c")
        for _ in range(40 * w // 432):
            x, y = rng.randint(w // 4, w - w // 4), rng.randint(fl + 2, h - 4)
            c = rng.choice(["#e0c080", "#c8a060", "#f0d8a0"])
            d.line([x, y, x + 2, y - 1], fill=c)
            d.point((x + 3, y), fill=c)
        for k, c in enumerate(("#f0ece0", "#c84a3a", "#f0ece0")):
            x, y = w * (3 + 2 * k) // 10, fl + 6 + (k * 5) % (h - fl - 10)
            d.line([x, y, x + 5, y - 1], fill=c)
            d.point((x, y), fill="#8a7a60")
        return img

    def _bows(self, d):
        L = self.L
        for k, (x, y0, y1) in enumerate(L["bows"]):
            c = ("#e0963e", "#c87a34", "#f0a850", "#b86a2c", "#e89a48")[k % 5]
            d.line([x - 1, y0, x + 1, y0], fill="#6a6a6a")
            d.arc([x - 8, y0 + 1, x + 8, y1], 270, 90, fill=c, width=3)
            d.arc([x - 6, y0 + 2, x + 6, y1 - 1], 275, 85, fill="#ffd08a")
            d.line([x, y0 + 3, x, y1 - 2], fill="#f4ecd8")
            m = (y0 + y1) // 2
            d.rectangle([x + 5, m - 3, x + 7, m + 4], fill="#5a3a22")  # the grip's wrap
        if L["recurve"] is not None:
            x = L["recurve"]
            d.line([x, 30, x + 4, 46], fill="#6a3a1a", width=2)
            d.line([x + 4, 46, x + 4, 64], fill="#6a3a1a", width=2)
            d.line([x + 4, 64, x, 80], fill="#6a3a1a", width=2)
            d.line([x - 1, 30, x - 1, 80], fill="#e8e0c8")
        y = L["quiver_y"]
        for qx, col in zip(L["quivers"], ("#6a3e22", "#4a5a3a")):
            d.line([qx - 4, y, qx + 5, y], fill="#8a8a8a")
            d.polygon([(qx - 5, y + 8), (qx + 4, y + 4), (qx + 8, y + 38), (qx - 1, y + 42)], fill=col)
            d.line([qx - 5, y + 8, qx - 1, y + 42], fill="#2a1c10")
            for k in range(5):
                ax = qx - 3 + k * 2
                d.line([ax, y + 6 - k % 2, ax - 1, y - 6 - k], fill="#d8c090")
                d.line([ax - 2, y - 6 - k, ax, y - 4 - k], fill=FLETCH[k])

    def _bench(self, d, rng):
        L = self.L
        x0, x1, top = L["bench"]
        fl = L["floor"]
        d.rectangle([x0, top, x1, top + 7], fill="#b07a44")
        d.line([x0, top, x1, top], fill="#e0aa6a")
        d.line([x0, top + 7, x1, top + 7], fill="#3a2614")
        for lx in (x0 + 4, (x0 + x1) // 2 - 8, x1 - 8):
            d.rectangle([lx, top + 8, lx + 4, fl], fill="#5a3a20")
            d.line([lx, top + 8, lx, fl], fill="#7a5430")
        d.rectangle([x0 + 4, top + 16, x1 - 4, top + 18], fill="#4a3018")  # stretcher
        # the vise with a bow stave clamped in it
        d.rectangle([x0 + 10, top - 10, x0 + 18, top], fill="#5a5a60")
        d.rectangle([x0 + 8, top - 12, x0 + 20, top - 9], fill="#7a7a82")
        d.line([x0 + 14, top - 2, x0 + 14, top + 8], fill="#9a9aa2")
        se = x0 + 92 if L["tools"] else x0 + 30
        d.line([x0 - 6, top - 13, se, top - 9], fill="#c8945a", width=2)
        d.line([x0 - 6, top - 14, se, top - 10], fill="#e0b070")
        if L["tools"]:  # a drawknife and a spokeshave
            d.line([x0 + 30, top - 2, x0 + 46, top - 2], fill="#b8bcc4")
            d.rectangle([x0 + 27, top - 3, x0 + 29, top - 1], fill="#6a4a2a")
            d.rectangle([x0 + 47, top - 3, x0 + 49, top - 1], fill="#6a4a2a")
            d.line([x0 + 54, top - 2, x0 + 64, top - 2], fill="#4a4a50")
            d.point((x0 + 59, top - 3), fill="#b8bcc4")
        for _ in range(14 if L["tools"] else 5):  # shavings on the bench
            sx = rng.randint(x0 + 20, se - 2)
            d.arc([sx, top - 4, sx + 4, top], 180, 360, fill=rng.choice(["#f0d8a0", "#e0c080"]))
        if L["box"] is not None:  # a box of arrow shafts
            bx = L["box"]
            d.rectangle([bx, top - 8, bx + 18, top - 1], fill="#6a4a2a")
            d.line([bx, top - 8, bx + 18, top - 8], fill="#9a7448")
            for k in range(8):
                d.line([bx + 2 + k * 2, top - 8, bx + 5 + k * 2, top - 30 - (k % 3) * 2], fill="#d8c090")
        jx = L["jar"]  # a jar of feathers
        d.rectangle([jx, top - 9, jx + 7, top - 1], fill="#7a9aaa")
        d.line([jx, top - 9, jx, top - 1], fill="#b8d0d8")
        for k, c in enumerate(("#f0ece0", "#c84a3a", "#f0ece0", "#4a6a9a", "#e0b040")):
            d.line([jx + 1 + k, top - 9, jx - 2 + k * 2, top - 19 - (k % 2) * 3], fill=c)
        gx = L["jig"]  # the fletching jig: an arrow held upright in a clamp
        d.rectangle([gx - 3, top - 4, gx + 3, top - 1], fill="#4a3018")
        d.line([gx, top - 4, gx, top - 26], fill="#d8c090")
        d.polygon([(gx, top - 22), (gx - 3, top - 16), (gx, top - 14)], fill="#c84a3a")
        d.polygon([(gx, top - 22), (gx + 3, top - 16), (gx, top - 14)], fill="#f0ece0")
        ex, ey = L["brazier"]  # the brazier with the glue pot
        d.rectangle([ex - 6, ey, ex + 6, top - 1], fill="#3a3a3e")
        d.line([ex - 6, ey, ex + 6, ey], fill="#5a5a60")
        d.rectangle([ex - 5, ey - 7, ex + 5, ey - 1], fill="#4a3a2a")
        d.ellipse([ex - 5, ey - 9, ex + 5, ey - 5], fill="#6a4a1a")
        d.ellipse([ex - 3, ey - 8, ex + 3, ey - 6], fill="#a07a30")
        d.line([ex + 2, ey - 8, ex + 8, ey - 16], fill="#8a6a40")  # the glue brush

    def _right(self, d, rng):
        L = self.L
        fl = L["floor"]
        if L["staves"] is not None:  # staves leaning on the wall
            sx = L["staves"]
            for k in range(5):
                d.line([sx + k * 3, fl, sx + 8 + k * 4, fl - 72 + k * 3],
                       fill=rng.choice(["#a87a48", "#8a6038", "#c89a60"]), width=2)
            d.line([sx, fl - 24, sx + 18, fl - 24], fill="#8a7a5a")
        x0, x1, y0 = L["barrel"]  # the barrel of arrows
        d.rectangle([x0, y0, x1, fl], fill="#7a5430")
        for x in range(x0 + 3, x1, 5):
            d.line([x, y0, x, fl], fill="#5a3a20")
        for y in (y0 + 3, fl - 4):
            d.line([x0, y, x1, y], fill="#5a5a60")
        for k in range(9):
            ax = x0 + 3 + k * 2
            d.line([ax, y0, ax + rng.randint(-3, 3), y0 - 18 - rng.randint(0, 6)], fill="#d8c090")
        for k in range(9):
            ax = x0 + 3 + k * 2
            d.point((ax + (k % 3) - 1, y0 - 19 - (k * 7) % 6), fill=["#c84a3a", "#f0ece0", "#4a6a9a"][k % 3])
        tx, ty, R = L["target"]  # the target on its stand, arrows in it
        if L["stand"]:
            d.line([tx - 10, fl, tx - 3, ty + 4], fill="#5a3a20", width=2)
            d.line([tx + 10, fl, tx + 3, ty + 4], fill="#5a3a20", width=2)
        else:  # hung on a peg
            d.line([tx - 6, ty - R - 4, tx, ty - R - 8], fill="#2a2a2a")
            d.line([tx + 6, ty - R - 4, tx, ty - R - 8], fill="#2a2a2a")
        for r, c in ((R, "#d8c890"), (R - 3, "#c83a3a"), (R - 6, "#e8e0c8"), (R - 9, "#3a5a8a"), (4, "#c83a3a"),
                     (2, "#f0c040")):
            d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=c)
        for ax, ay, dx, dy in ((tx - 2, ty - 1, -9, -5), (tx + 4, ty + 3, -10, -2), (tx + 1, ty - 6, -8, -8)):
            d.line([ax, ay, ax + dx, ay + dy], fill="#d8c090")
            d.point((ax + dx, ay + dy), fill="#f0ece0")
            d.point((ax + dx + 1, ay + dy), fill="#c84a3a")

    # ------------------------------------------------------------------------------------------------- the moving parts
    def _window(self, d, t):
        x0, y0, x1, y1 = self.L["win"]
        d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill="#4a321c")  # frame
        d.rectangle([x0 - 6, y1 + 4, x1 + 6, y1 + 7], fill="#6a4a2c")  # sill
        d.line([x0 - 6, y1 + 4, x1 + 6, y1 + 4], fill="#9a7448")
        Sky(t).draw(d, x0, y0, x1, y1)
        d.line([(x0 + x1) // 2, y0, (x0 + x1) // 2, y1], fill="#3a2818", width=2)
        for y in (y0 + 16, y0 + 32):
            d.line([x0, y, x1, y], fill="#3a2818")
        d.rectangle([x1 - 12, y1, x1 - 4, y1 + 4], fill="#a85a3a")  # a pot of herbs on the sill
        for k in range(5):
            d.line([x1 - 8, y1, x1 - 11 + k * 2, y1 - 5 - (k % 2) * 2], fill="#4e7a3a")

    def _feathers(self, d, t):
        """The drying line: feathers pegged on it, swaying; one slips loose and spirals down to the floor."""
        x0, x1, y, n = self.L["line"]
        fl = self.L["floor"]
        step = (x1 - x0 - 12) / (n - 1)
        pts = [(x, y + 4 * math.sin(math.pi * (x - x0) / (x1 - x0))) for x in range(x0, x1 + 1, 2)]
        d.line(pts, fill="#c8b890")
        loose = n * 2 // 3
        for k in range(n):
            fx = x0 + 6 + k * step
            fy = y + 4 * math.sin(math.pi * (fx - x0) / (x1 - x0))
            if k == loose and (t % 1) < 0.75:
                continue
            sway = 2.2 * math.sin(TAU * t + k * 0.8) + 0.8 * math.sin(TAU * t * 2 + k)
            col = ["#f0ece0", "#c84a3a", "#e8e4d8", "#4a6a9a", "#f0ece0", "#e0b040"][k % 6]
            d.point((fx, fy + 1), fill="#6a4a2a")  # the peg
            d.line([fx, fy + 2, fx + sway, fy + 15], fill=col, width=3)
            d.line([fx, fy + 2, fx + sway, fy + 15], fill="#8a7a60")  # the quill
        p = t % 1
        if p < 0.75:
            q = p / 0.75
            fx = x0 + 6 + loose * step + 10 * math.sin(TAU * q * 2) + 18 * q
            fy = y + 6 + q * (fl - y - 8)
            tilt = 3 * math.sin(TAU * q * 2 + 1)
            d.line([fx, fy, fx + tilt, fy + 9], fill="#f0ece0", width=3)

    def _lantern(self, d, t):
        hx, hy = self.L["lantern"]
        lx = hx + 2.0 * math.sin(TAU * t)
        d.line([hx, hy, lx, hy + 14], fill="#2a2a2a")
        d.rectangle([lx - 4, hy + 14, lx + 4, hy + 26], fill="#3a3028")
        d.rectangle([lx - 3, hy + 16, lx + 3, hy + 24], fill="#ffd27a")
        d.line([lx, hy + 19, lx, hy + 23], fill="#fff4c0")
        d.line([lx - 5, hy + 14, lx + 5, hy + 14], fill="#5a4a3a")
        d.line([lx - 4, hy + 27, lx + 4, hy + 27], fill="#5a4a3a")
        return lx, hy + 20

    def _light(self, t, lpos):
        """Ambient, the sun through the window (glow on the wall, shafts, the pool on the floor), the brazier, the
        lantern. Also gives where the sun falls, for the dust."""
        g, L = self.g, self.L
        xx, yy = g.xx, g.yy
        x0, y0, x1, y1 = L["win"]
        fl, lean = L["floor"], L["lean"]
        out = np.zeros((g.h, g.w, 3)) + np.array([0.46, 0.42, 0.40])
        k = np.clip((yy - y0) / (fl - y0), 0, 1)
        shafts = np.zeros((g.h, g.w))
        for a, b, ph in ((x0, (x0 + x1) / 2 - 1, 0.0), ((x0 + x1) / 2 + 1, x1, 0.45)):
            lo, hi = a + lean * k, b + lean * k
            edge = np.clip(np.minimum(xx - lo, hi - xx) / 4, 0, 1)
            shafts += edge * (yy >= y0) * (0.55 + 0.12 * math.sin(TAU * (t + ph))) * (1.05 - k * 0.35)
        px, py = (xx - ((x0 + x1) / 2 + lean + 6)) / (46 * (x1 - x0) / 48), (yy - (fl + 10)) / 9
        pool = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        gx, gy = (xx - (x0 + x1) / 2) / 70, (yy - (y0 + y1) / 2) / 55
        wglow = np.clip(1 - np.sqrt(gx * gx + gy * gy), 0, 1)
        out += (shafts * 0.9 + pool * 1.1 + wglow * wglow * 0.6)[..., None] * SUN
        ex, ey = L["brazier"]
        f = 1 + 0.1 * math.sin(TAU * t * 3) + 0.06 * math.sin(TAU * t * 7 + 1)
        bx, by = (xx - ex) / 52, (yy - ey + 4) / 40
        p = np.clip(1 - np.sqrt(bx * bx + by * by), 0, 1)
        out += (p * p * f * 0.9)[..., None] * np.array([1.0, 0.6, 0.3])
        lx, ly = lpos
        ax, ay = (xx - lx) / 70, (yy - ly) / 60
        p = np.clip(1 - np.sqrt(ax * ax + ay * ay), 0, 1)
        out += (p * p * 0.75)[..., None] * np.array([1.0, 0.74, 0.42])
        return out, shafts + pool * 0.5

    def frame(self, t):
        g, L = self.g, self.L
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        self._window(d, t)
        self._feathers(d, t)
        lpos = self._lantern(d, t)
        img = ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.5)).enhance(1.25)  # as backdrop_kit.finish
        alb = np.asarray(img).astype(np.float64) * self.vig + self.vig_add
        light, sun = self._light(t, lpos)
        rgb = alb * light
        x0, y0, x1, y1 = L["win"]  # the view out is lit by the day itself
        rgb[y0:y1 + 1, x0:x1 + 1] = alb[y0:y1 + 1, x0:x1 + 1] * 1.15
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + g.dither
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB")
        out = out.convert("RGBA")
        d = ImageDraw.Draw(out)
        ex, ey = L["brazier"]  # embers flickering, steam curling off the glue
        for k in range(4):
            if math.sin(TAU * (t * 4 + k * 0.27)) > -0.2:
                d.point((ex - 3 + k * 2, ey + 1), fill=(255, 190, 80) if k % 2 else (255, 120, 40))
        steam = Image.new("RGBA", out.size)
        ds = ImageDraw.Draw(steam)
        for j in range(6):
            p = (t + j / 6) % 1
            sx, sy = ex + 3 * math.sin(TAU * (p + t) + j) - 2 * p, ey - 10 - p * 26
            rr = 1 + p * 2.5
            ds.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(230, 225, 215, int(120 * (1 - p))))
        out.alpha_composite(steam)
        d = ImageDraw.Draw(out)
        fl = L["floor"]
        for dx0, dy0, sp in self.dust:  # dust drifting; seen in the sun
            y = 18 + (dy0 - 18 + (fl - 18) * t) % (fl - 18)  # one fall per loop, so it loops
            x = dx0 + 4 * math.sin(TAU * t * sp + dy0)
            tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + dy0))
            if sun[int(y), int(x) % g.w] > 0.3 and tw > 0.3:
                d.point((x, y), fill=(255, 244, 210) if tw > 0.75 else (210, 180, 130))
        return out
