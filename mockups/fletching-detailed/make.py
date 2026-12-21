"""Mockup: Fletching's backdrop redone as a detailed bowyer's workshop in "living light", as a 4 s loop.

A new, fuller scene in place of today's (art/backdrop_workshops.py "fletching"), drawn unlit and then lit per pixel by
its own lights and ordered-dithered per channel, like the other living light backdrops:
- A mullioned window on the left lets in the afternoon sun: slanting shafts that breathe, a bright pool on the floor
  boards, dust drifting in the light; outside, trees sway against the sky.
- On the wall: a rack of longbows and a recurve on pegs, quivers of arrows, a drying line of goose feathers that sway in
  the draught (now and then one slips loose and drifts down).
- At the middle a heavy workbench: a bow stave clamped in a vise, a drawknife and spokeshave, curls of shavings, a box
  of arrow shafts, a jar of feathers, a fletching jig, and a glue pot steaming over a little brazier whose embers
  flicker and throw a warm pool of light.
- To the right: a lantern swinging gently from the beam, a barrel of finished arrows, staves leaning on the wall and
  a straw target with arrows in it.
Run: python3 mockups/fletching-detailed/make.py   (Pillow + numpy)
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.backdrop_kit import finish, planks  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
W, H, FLOOR = 432, 150, 124
OUT = os.path.dirname(os.path.abspath(__file__))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
WIN = (38, 30, 86, 78)          # the window's glass
SUN = (1.0, 0.9, 0.7)
LEAN = 70                        # how far the shafts travel right on their way to the floor
BRAZIER = (276, 98)              # its embers
LANTERN = (338, 16)              # its hook
TARGET = (372, 92)
LINE = (206, 300, 26)            # the feather line: x0, x1, y


def wall(rng):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    planks(d, 0, 12, W, FLOOR, ["#7a5a36", "#82603a", "#745532", "#7e5c38"], rng, 11)
    d.rectangle([0, FLOOR - 14, W, FLOOR], fill="#5a4026")  # wainscot
    d.line([0, FLOOR - 14, W, FLOOR - 14], fill="#8a6a44")
    for x in range(4, W, 16):
        d.line([x, FLOOR - 13, x, FLOOR - 1], fill="#4a3420")
    d.rectangle([0, 0, W, 11], fill="#3a2818")  # the roof beam and rafters
    d.rectangle([0, 11, W, 15], fill="#5a3e24")
    d.line([0, 15, W, 15], fill="#2a1c10")
    for x in range(10, W, 48):
        d.polygon([(x, 0), (x + 8, 0), (x + 24, 11), (x + 16, 11)], fill="#4a321c")
    for x in (24, 196, 408):  # posts
        d.rectangle([x - 3, 15, x + 3, FLOOR], fill="#5e4228")
        d.line([x - 3, 15, x - 3, FLOOR], fill="#3a2818")
        d.line([x + 3, 15, x + 3, FLOOR], fill="#7a5a36")
    # the floor: boards running away, shavings and a feather or two
    d.rectangle([0, FLOOR, W, H], fill="#6a4a2c")
    for y in range(FLOOR + 3, H, 5):
        d.line([0, y, W, y], fill="#4a321c")
        off = rng.randint(0, 30)
        for x in range(-off, W, 34):
            d.line([x, y - 4, x, y], fill="#4a321c")
    for _ in range(40):
        x, y = rng.randint(100, 310), rng.randint(FLOOR + 2, H - 4)
        c = rng.choice(["#e0c080", "#c8a060", "#f0d8a0"])
        d.line([x, y, x + 2, y - 1], fill=c)
        d.point((x + 3, y), fill=c)
    for x, y, c in ((132, 138, "#f0ece0"), (250, 142, "#c84a3a"), (300, 136, "#f0ece0")):
        d.line([x, y, x + 5, y - 1], fill=c)
        d.point((x, y), fill="#8a7a60")
    return img


def window(d, sky):
    x0, y0, x1, y1 = WIN
    d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], fill="#4a321c")  # frame
    d.rectangle([x0 - 6, y1 + 4, x1 + 6, y1 + 7], fill="#6a4a2c")  # sill
    d.line([x0 - 6, y1 + 4, x1 + 6, y1 + 4], fill="#9a7448")
    sky.paste_into(d, x0, y0, x1, y1)
    for x in ((x0 + x1) // 2,):
        d.line([x, y0, x, y1], fill="#3a2818", width=2)
    for y in (y0 + 16, y0 + 32):
        d.line([x0, y, x1, y], fill="#3a2818")
    # a pot of herbs on the sill
    d.rectangle([x1 - 12, y1, x1 - 4, y1 + 4], fill="#a85a3a")
    for k in range(5):
        d.line([x1 - 8, y1, x1 - 11 + k * 2, y1 - 5 - (k % 2) * 2], fill="#4e7a3a")


class Sky:
    """Through the window: sky, a far hill and trees that sway."""

    def __init__(self, t):
        self.t = t

    def paste_into(self, d, x0, y0, x1, y1):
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


def bows(d, rng):
    for k, (x, c) in enumerate(((108, "#e0963e"), (122, "#c87a34"), (136, "#f0a850"), (150, "#b86a2c"), (164, "#e89a48"))):
        d.point((x, 24), fill="#9a9a9a")
        d.line([x - 1, 24, x + 1, 24], fill="#6a6a6a")
        d.arc([x - 8, 25, x + 8, 92], 270, 90, fill=c, width=3)
        d.arc([x - 6, 26, x + 6, 91], 275, 85, fill="#ffd08a")
        d.line([x, 27, x, 90], fill="#f4ecd8")
        d.rectangle([x + 5, 55, x + 7, 62], fill="#5a3a22")  # the grip's wrap
    x = 180  # a recurve
    d.line([x, 30, x + 4, 46], fill="#6a3a1a", width=2)
    d.line([x + 4, 46, x + 4, 64], fill="#6a3a1a", width=2)
    d.line([x + 4, 64, x, 80], fill="#6a3a1a", width=2)
    d.line([x - 1, 30, x - 1, 80], fill="#e8e0c8")
    for qx, col in ((206, "#6a3e22"), (226, "#4a5a3a")):  # quivers on the wall
        d.line([qx - 4, 40, qx + 5, 40], fill="#8a8a8a")
        d.polygon([(qx - 5, 48), (qx + 4, 44), (qx + 8, 78), (qx - 1, 82)], fill=col)
        d.line([qx - 5, 48, qx - 1, 82], fill="#2a1c10")
        for k in range(5):
            ax = qx - 3 + k * 2
            d.line([ax, 46 - k % 2, ax - 1, 34 - k], fill="#d8c090")
            d.line([ax - 2, 34 - k, ax, 36 - k], fill=["#c84a3a", "#f0ece0", "#4a6a9a", "#e0b040", "#f0ece0"][k])


def bench(d, rng):
    x0, x1, top = 146, 300, 100
    d.rectangle([x0, top, x1, top + 7], fill="#b07a44")
    d.line([x0, top, x1, top], fill="#e0aa6a")
    d.line([x0, top + 7, x1, top + 7], fill="#3a2614")
    for lx in (x0 + 4, x0 + 70, x1 - 8):
        d.rectangle([lx, top + 6, lx + 4, FLOOR], fill="#5a3a20")
        d.line([lx, top + 6, lx, FLOOR], fill="#7a5430")
    d.rectangle([x0 + 4, top + 16, x1 - 4, top + 18], fill="#4a3018")  # stretcher
    # the vise with a bow stave clamped in it
    d.rectangle([x0 + 10, top - 10, x0 + 18, top], fill="#5a5a60")
    d.rectangle([x0 + 8, top - 12, x0 + 20, top - 9], fill="#7a7a82")
    d.line([x0 + 14, top - 2, x0 + 14, top + 8], fill="#9a9aa2")
    d.line([x0 - 6, top - 13, x0 + 92, top - 9], fill="#c8945a", width=2)
    d.line([x0 - 6, top - 14, x0 + 92, top - 10], fill="#e0b070")
    # tools: a drawknife and a spokeshave
    d.line([x0 + 30, top - 2, x0 + 46, top - 2], fill="#b8bcc4")
    d.rectangle([x0 + 27, top - 3, x0 + 29, top - 1], fill="#6a4a2a")
    d.rectangle([x0 + 47, top - 3, x0 + 49, top - 1], fill="#6a4a2a")
    d.line([x0 + 54, top - 2, x0 + 64, top - 2], fill="#4a4a50")
    d.point((x0 + 59, top - 3), fill="#b8bcc4")
    # shavings on the bench
    for _ in range(14):
        sx = rng.randint(x0 + 20, x0 + 90)
        d.arc([sx, top - 4, sx + 4, top], 180, 360, fill=rng.choice(["#f0d8a0", "#e0c080"]))
    # a box of arrow shafts
    bx = x0 + 98
    d.rectangle([bx, top - 8, bx + 18, top - 1], fill="#6a4a2a")
    d.line([bx, top - 8, bx + 18, top - 8], fill="#9a7448")
    for k in range(8):
        d.line([bx + 2 + k * 2, top - 8, bx + 5 + k * 2, top - 30 - (k % 3) * 2], fill="#d8c090")
    # a jar of feathers
    jx = bx + 24
    d.rectangle([jx, top - 9, jx + 7, top - 1], fill="#7a9aaa")
    d.line([jx, top - 9, jx, top - 1], fill="#b8d0d8")
    for k, c in enumerate(("#f0ece0", "#c84a3a", "#f0ece0", "#4a6a9a", "#e0b040")):
        d.line([jx + 1 + k, top - 9, jx - 2 + k * 2, top - 19 - (k % 2) * 3], fill=c)
    # the fletching jig: an arrow held upright in a clamp
    gx = jx + 18
    d.rectangle([gx - 3, top - 4, gx + 3, top - 1], fill="#4a3018")
    d.line([gx, top - 4, gx, top - 26], fill="#d8c090")
    d.polygon([(gx, top - 22), (gx - 3, top - 16), (gx, top - 14)], fill="#c84a3a")
    d.polygon([(gx, top - 22), (gx + 3, top - 16), (gx, top - 14)], fill="#f0ece0")
    # the brazier with the glue pot
    ex, ey = BRAZIER
    d.rectangle([ex - 6, ey, ex + 6, top - 1], fill="#3a3a3e")
    d.line([ex - 6, ey, ex + 6, ey], fill="#5a5a60")
    d.rectangle([ex - 5, ey - 7, ex + 5, ey - 1], fill="#4a3a2a")
    d.ellipse([ex - 5, ey - 9, ex + 5, ey - 5], fill="#6a4a1a")
    d.ellipse([ex - 3, ey - 8, ex + 3, ey - 6], fill="#a07a30")
    d.line([ex + 2, ey - 8, ex + 8, ey - 16], fill="#8a6a40")  # the glue brush


def right_side(d, rng):
    # staves leaning on the wall
    for k in range(5):
        d.line([386 + k * 3, FLOOR, 394 + k * 4, 52 + k * 3], fill=rng.choice(["#a87a48", "#8a6038", "#c89a60"]), width=2)
    d.line([386, 100, 404, 100], fill="#8a7a5a")
    # the barrel of arrows
    x0, x1, y0 = 314, 336, 102
    d.rectangle([x0, y0, x1, FLOOR], fill="#7a5430")
    for x in range(x0 + 3, x1, 5):
        d.line([x, y0, x, FLOOR], fill="#5a3a20")
    for y in (y0 + 3, FLOOR - 4):
        d.line([x0, y, x1, y], fill="#5a5a60")
    for k in range(9):
        ax = x0 + 3 + k * 2
        d.line([ax, y0, ax + rng.randint(-3, 3), y0 - 18 - rng.randint(0, 6)], fill="#d8c090")
    for k in range(9):
        ax = x0 + 3 + k * 2
        d.point((ax + (k % 3) - 1, y0 - 19 - (k * 7) % 6), fill=["#c84a3a", "#f0ece0", "#4a6a9a"][k % 3])
    # the target on its stand, arrows in it
    tx, ty = TARGET
    d.line([tx - 10, FLOOR, tx - 3, ty + 4], fill="#5a3a20", width=2)
    d.line([tx + 10, FLOOR, tx + 3, ty + 4], fill="#5a3a20", width=2)
    for r, c in ((16, "#d8c890"), (13, "#c83a3a"), (10, "#e8e0c8"), (7, "#3a5a8a"), (4, "#c83a3a"), (2, "#f0c040")):
        d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=c)
    for ax, ay, dx, dy in ((tx - 2, ty - 1, -9, -5), (tx + 4, ty + 3, -10, -2), (tx + 1, ty - 6, -8, -8)):
        d.line([ax, ay, ax + dx, ay + dy], fill="#d8c090")
        d.point((ax + dx, ay + dy), fill="#f0ece0")
        d.point((ax + dx + 1, ay + dy), fill="#c84a3a")


def feathers(d, t):
    """The drying line: feathers pegged on it, swaying in the draught; one slips loose and drifts down now and then."""
    x0, x1, y = LINE
    pts = [(x, y + 4 * math.sin(math.pi * (x - x0) / (x1 - x0))) for x in range(x0, x1 + 1, 2)]
    d.line(pts, fill="#c8b890")
    for k in range(10):
        fx = x0 + 6 + k * 9
        fy = y + 4 * math.sin(math.pi * (fx - x0) / (x1 - x0))
        if k == 6 and (t % 1) < 0.75:
            continue  # the loose one, drifting
        sway = 2.2 * math.sin(TAU * t + k * 0.8) + 0.8 * math.sin(TAU * t * 2 + k)
        col = ["#f0ece0", "#c84a3a", "#e8e4d8", "#4a6a9a", "#f0ece0", "#e0b040"][k % 6]
        d.point((fx, fy + 1), fill="#6a4a2a")  # the peg
        d.line([fx, fy + 2, fx + sway, fy + 15], fill=col, width=3)
        d.line([fx, fy + 2, fx + sway, fy + 15], fill="#8a7a60")  # the quill
    p = t % 1
    if p < 0.75:  # the loose feather spiralling down to the floor
        q = p / 0.75
        fx = x0 + 6 + 6 * 9 + 10 * math.sin(TAU * q * 2) + 18 * q
        fy = y + 6 + q * (FLOOR - y - 8)
        tilt = 3 * math.sin(TAU * q * 2 + 1)
        d.line([fx, fy, fx + tilt, fy + 9], fill="#f0ece0", width=3)


def lantern(d, t):
    hx, hy = LANTERN
    sway = 2.0 * math.sin(TAU * t)
    lx = hx + sway
    d.line([hx, hy, lx, hy + 14], fill="#2a2a2a")
    d.rectangle([lx - 4, hy + 14, lx + 4, hy + 26], fill="#3a3028")
    d.rectangle([lx - 3, hy + 16, lx + 3, hy + 24], fill="#ffd27a")
    d.line([lx, hy + 19, lx, hy + 23], fill="#fff4c0")
    d.line([lx - 5, hy + 14, lx + 5, hy + 14], fill="#5a4a3a")
    d.line([lx - 4, hy + 27, lx + 4, hy + 27], fill="#5a4a3a")
    return lx, hy + 20


def scene(t, base):
    img = base.copy()
    d = ImageDraw.Draw(img)
    window(d, Sky(t))
    feathers(d, t)
    lpos = lantern(d, t)
    return img, lpos


def light(t, lpos):
    """Ambient, the sun through the window (glow on the wall, shafts, the pool on the floor), the brazier, the lantern."""
    x0, y0, x1, y1 = WIN
    L = np.zeros((H, W, 3)) + np.array([0.46, 0.42, 0.40])
    sun = np.array(SUN)
    k = np.clip((YY - y0) / (FLOOR - y0), 0, 1)
    shafts = np.zeros((H, W))
    for m, (a, b, ph) in enumerate(((x0, (x0 + x1) / 2 - 1, 0.0), ((x0 + x1) / 2 + 1, x1, 0.45))):
        lo, hi = a + LEAN * k, b + LEAN * k
        edge = np.clip(np.minimum(XX - lo, hi - XX) / 4, 0, 1)
        shafts += edge * (YY >= y0) * (0.55 + 0.12 * math.sin(TAU * (t + ph))) * (1.05 - k * 0.35)
    px, py = (XX - ((x0 + x1) / 2 + LEAN + 6)) / 46, (YY - (FLOOR + 10)) / 9
    pool = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
    gx, gy = (XX - (x0 + x1) / 2) / 70, (YY - (y0 + y1) / 2) / 55
    wglow = np.clip(1 - np.sqrt(gx * gx + gy * gy), 0, 1)
    L += ((shafts * 0.9 + pool * 1.1 + wglow * wglow * 0.6))[..., None] * sun
    ex, ey = BRAZIER
    f = 1 + 0.1 * math.sin(TAU * t * 3) + 0.06 * math.sin(TAU * t * 7 + 1)
    p = np.clip(1 - np.sqrt(((XX - ex) / 52) ** 2 + ((YY - ey + 4) / 40) ** 2), 0, 1)
    L += (p * p * f * 0.9)[..., None] * np.array([1.0, 0.6, 0.3])
    lx, ly = lpos
    p = np.clip(1 - np.sqrt(((XX - lx) / 70) ** 2 + ((YY - ly) / 60) ** 2), 0, 1)
    L += (p * p * 0.75)[..., None] * np.array([1.0, 0.74, 0.42])
    return L, shafts + pool * 0.5


def frame(base, i):
    t = i / N
    img, lpos = scene(t, base)
    alb = np.asarray(finish(img).convert("RGB")).astype(np.float64)
    L, sh = light(t, lpos)
    rgb = alb * L
    x0, y0, x1, y1 = WIN  # the view out is lit by the day itself
    rgb[y0:y1 + 1, x0:x1 + 1] = alb[y0:y1 + 1, x0:x1 + 1] * 1.15
    x = np.clip(rgb, 0, 255) / 255 * 11 + D
    out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, 11) * 255 / 11).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(out)
    ex, ey = BRAZIER  # embers flickering, steam curling off the glue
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
    r = random.Random(5)  # dust drifting; seen in the sun
    for _ in range(140):
        dx0, dy0, sp = r.uniform(20, W - 20), r.uniform(18, FLOOR), r.choice([1, 1, 2])
        y = 18 + (dy0 - 18 + sp * 12 * t * 4) % (FLOOR - 18)
        x = dx0 + 4 * math.sin(TAU * t * sp + dy0)
        tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + dy0))
        if sh[int(y), int(x) % W] > 0.3 and tw > 0.3:
            d.point((x, y), fill=(255, 244, 210) if tw > 0.75 else (210, 180, 130))
    e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
    out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
    return out


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def main():
    rng = random.Random("fletching-living")
    base = wall(rng)
    d = ImageDraw.Draw(base)
    bows(d, rng)
    bench(d, rng)
    right_side(d, rng)
    frames = [flat(frame(base, i)) for i in range(N)]
    big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, "fletching.gif"), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)
    frames[10].resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(OUT, "fletching-closeup.png"))
    cur = flat(Image.open(os.path.join(ROOT, "Assets", "Resources", "Art", "Backdrops", "fletching.png")))
    pad = 8
    cmp = Image.new("RGB", (W * 2 + 2 * pad, H * 4 + 3 * pad), (13, 11, 9))
    cmp.paste(cur.resize((W * 2, H * 2), Image.NEAREST), (pad, pad))
    cmp.paste(big[10], (pad, 2 * pad + H * 2))
    cmp.save(os.path.join(OUT, "0-current-vs-detailed.png"))
    import base64
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Fletching — living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;display:block;margin:8px 0 20px;max-width:100%}</style></head><body>'
                '<h3>Fletching (2x)</h3><img src="data:image/gif;base64,' + base64.b64encode(open(os.path.join(OUT, "fletching.gif"), "rb").read()).decode() + '"></body></html>')


if __name__ == "__main__":
    main()
