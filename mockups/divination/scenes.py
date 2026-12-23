"""The Divination mockup's big pictures, in art pixels (shown at 3x): the work scene at a Deep Spring at dusk, the page's backdrop
(a stone circle, one stone lit per energy) and an omen paying off in the mine. Placeholders. Run from the repo's root after
sprites.py: python3 mockups/divination/scenes.py"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [os.path.join(ROOT, "Tools", "ArtGen"), HERE]
from art.arcana_strip import ridge, shade  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from sprites import TONES  # noqa: E402

A, OUT = os.path.join(ROOT, "Assets", "Resources", "Art") + "/", os.path.join(HERE, "art") + "/"
INK, TAU = (26, 18, 12, 255), math.tau
RGB = {k: [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in v] for k, v in TONES.items()}
CYAN, CYAN_L = (79, 211, 216), (200, 251, 250)
op = lambda p: Image.open(A + p + ".png").convert("RGBA")


def outlined(im):
    a = im.getchannel("A").point(lambda v: 255 if v > 0 else 0)
    o = Image.new("RGBA", im.size)
    o.paste(Image.new("RGBA", im.size, INK), (0, 0), a.filter(ImageFilter.MaxFilter(3)))
    o.alpha_composite(im)
    return o


def glow(im, x, y, rx, ry, c, k):
    """Adds soft light in dithered steps."""
    a = np.asarray(im).astype(float)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    f = np.clip(1 - np.sqrt(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2), 0, 1) ** 1.6 * k
    b = np.tile(BAYER - 0.5, (h // 4 + 1, w // 4 + 1))[:h, :w]
    f = np.clip(np.floor(f * 9 + b + 0.5) / 9, 0, 1)[..., None]
    a[..., :3] = np.clip(a[..., :3] + np.array(c) * f, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def stone(im, x, base, w, h, c, rune, lean=0):
    """A standing stone with its energy's marks lit."""
    d, r = ImageDraw.Draw(im), random.Random(x)
    t = RGB[rune]
    d.polygon([(x, base), (x + 1 + lean, base - h + 3), (x + w // 2 + lean, base - h), (x + w - 1 + lean, base - h + 2), (x + w, base)], fill=shade(c, 0.62))
    d.polygon([(x + 1, base), (x + 2 + lean, base - h + 4), (x + w // 2 + lean, base - h + 1), (x + w - 3 + lean, base - h + 4), (x + w - 3, base)], fill=c)
    d.line((x + 2 + lean, base - h + 4, x + w // 2 + lean, base - h + 1), fill=shade(c, 1.3))
    for _ in range(w * h // 26):
        px, py = r.randint(x + 2, x + w - 4), r.randint(base - h + 6, base - 2)
        d.line((px, py, px + 1, py), fill=shade(c, r.choice((0.85, 1.12))))
    m, y = x + w // 2 - 1 + lean // 2, base - h + 7
    while y < base - 4:  # the runes
        q = r.randrange(3)
        d.line((m - 1, y, m + 1, y + (2 if q == 0 else 0)), fill=t[2])
        d.line((m, y, m, y + 2), fill=t[1] if q else t[2])
        y += 5
    return glow(im, m, base - h // 2, w * 1.5, h * 0.9, t[1], 0.42)


def big_spring(w=58, h=42):
    """The Deep Spring a worker dowses at 3x: a split copper rock with light standing out of it."""
    t = RGB["deep"]
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    d.polygon([(2, h - 3), (4, 26), (11, 17), (22, 12), (36, 11), (47, 18), (54, 28), (56, h - 3)], fill=(92, 56, 40))
    d.polygon([(4, h - 4), (6, 27), (13, 18), (23, 14), (34, 13), (33, h - 4)], fill=(140, 88, 60))
    d.polygon([(6, 27), (13, 18), (23, 14), (24, 20), (12, 27)], fill=(178, 118, 80))
    d.polygon([(42, 20), (47, 19), (53, 29), (46, 30)], fill=(116, 72, 50))
    r = random.Random(4)
    for _ in range(26):
        x, y = r.randint(8, 50), r.randint(22, h - 6)
        d.line((x, y, x + r.randint(1, 3), y), fill=r.choice([(116, 72, 50), (92, 170, 140), (104, 64, 46)]))
    crack = [(31, 7), (27, 14), (32, 21), (25, 28), (30, h - 3)]
    for k, c in ((9, t[0]), (6, t[1]), (4, t[2]), (1, t[3])):
        d.line(crack, fill=c, width=k)
    d.line([(32, 21), (40, 25), (43, 32)], fill=t[1], width=2)
    d.line([(25, 28), (17, 31), (14, 36)], fill=t[1], width=2)
    for x, y, q in ((9, h - 3, 11), (14, h - 3, 7), (48, h - 3, 13), (43, h - 3, 7), (53, h - 3, 6)):
        d.polygon([(x - 3, y), (x, y - q), (x + 3, y)], fill=t[1])
        d.polygon([(x - 3, y), (x, y - q), (x - 1, y)], fill=t[3])
    im = outlined(im)
    d = ImageDraw.Draw(im)
    for i in range(9):  # light breaking into motes
        x, y = 31 + round(6 * math.sin(i * 2.1)), 9 - i
        if y >= 0:
            d.rectangle((x, y, x + (i < 5), y + (i < 4)), fill=t[2 + (i % 2)])
    return im


def dowser():
    """You with the rod in both hands: the game's own figure, his wand taken away."""
    f = op("Anim/player_cast_strip_idle_iron").crop((0, 0, 48, 48))
    hand = f.crop((1, 27, 9, 35))
    im = Image.new("RGBA", (64, 48))
    im.paste(f.crop((9, 0, 26, 48)), (9, 0))
    sh = f.crop((0, 44, 48, 48))
    im.paste(sh, (0, 44))
    rod = Image.new("RGBA", (64, 48))
    d = ImageDraw.Draw(rod)
    for a, b in (((25, 27), (40, 28)), ((31, 34), (40, 28)), ((40, 28), (50, 26))):
        d.line((*a, *b), fill=(110, 70, 38), width=2)
        d.line((*a, *b), fill=(185, 131, 80))
    d.ellipse((49, 23, 53, 27), fill=CYAN)
    d.rectangle((50, 24, 51, 25), fill=CYAN_L)
    rod = outlined(rod)
    im.alpha_composite(rod)
    hand = hand.transpose(Image.FLIP_LEFT_RIGHT)
    im.alpha_composite(hand, (22, 23))
    im.alpha_composite(hand, (28, 30))
    return im


def tinted(im, c):
    a = np.asarray(im).astype(float)
    a[..., :3] *= np.array(c) / 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def work(w=460, h=48):
    """The strip: copper hills at dusk, an old stone circle, a spring in the middle."""
    x0 = 480 - w // 2
    im = op("FarmStrip/sky_dusk").crop((x0, 12, x0 + w, 12 + h))
    cl = tinted(op("FarmStrip/clouds_light"), (255, 190, 178))
    im.alpha_composite(cl.crop((x0, 10, x0 + w, 10 + h)))
    d = ImageDraw.Draw(im)
    ridge(d, 22, 5, 7, (150, 86, 92), bottom=36)
    ridge(d, 27, 4, 21, (128, 70, 66), bottom=38)
    r = random.Random(11)
    for _ in range(70):  # copper showing in the slopes
        x, y = r.randint(0, w), r.randint(29, 35)
        d.line((x, y, x + r.randint(1, 4), y), fill=r.choice([(168, 98, 78), (104, 56, 56), (110, 128, 112)]))
    d.rectangle((0, 35, w, h), fill=(104, 78, 48))
    for x in range(w):  # dry grass
        q = 35 + int(1.2 * math.sin(x / 13) + 1.2 * math.sin(x / 5.3))
        d.line((x, q, x, h), fill=(132, 100, 54))
        if r.random() < 0.5:
            d.line((x, q - r.randint(1, 2), x, q), fill=(170, 130, 66))
    for _ in range(240):
        x, y = r.randint(0, w), r.randint(38, h)
        d.line((x, y, x + r.randint(1, 3), y), fill=r.choice([(118, 88, 48), (150, 114, 60), (106, 78, 46)]))
    keys = ["verdant", "tidal", "shade", "feral", "astral", "deep"]
    for i, (x, sw, sh, ln) in enumerate(((22, 13, 30, 1), (74, 11, 24, -1), (122, 13, 31, 0), (312, 13, 30, 1), (362, 11, 25, 0), (412, 14, 32, -1))):
        im = stone(im, x, 39, sw, sh, (126, 108, 116), keys[i % 6], ln)
    im = glow(im, w // 2 + 32, 34, 96, 40, RGB["deep"][1], 0.55)
    im.alpha_composite(big_spring(), (w // 2 + 4, 4))
    you = tinted(dowser(), (240, 206, 196))
    im.alpha_composite(you, (w // 2 - 62, 0), (0, 4))
    d = ImageDraw.Draw(im)
    for i in range(4):  # the pull: motes from the spring to the tip
        x = w // 2 - 6 + i * 6
        d.rectangle((x, 20 - i % 2, x + 1, 21 - i % 2), fill=(CYAN_L if i % 2 else CYAN) + (255,))
    im = glow(im, w // 2 - 11, 21, 15, 12, CYAN, 0.5)
    im.save(OUT + "scene_dowse.png")


def mine(w=460, h=48):
    """Mining's own strip, as the omen pays off."""
    x0, top = 480 - w // 2, 17
    full = op("MineStrip/rock_copper")
    for ln in open(A + "BackdropFx/minestrip.txt"):
        q = ln.split()
        if q and q[0] == "loop":
            g, n, cols = op("BackdropFx/" + q[1]), int(q[5]), int(q[6])
            cw, ch = g.width // cols, g.height // ((n + cols - 1) // cols)
            full.alpha_composite(g.crop((0, 0, cw, ch)), (int(q[2]), int(q[3])))
    im = full.crop((x0, top, x0 + w, top + h))
    im = im.resize((w * 3, h * 3), 0)  # in screen pixels: you're drawn at 3x, a hired miner at 2x (WorkScene.PlaceLanes)
    warm = (246, 228, 210)
    for who, x, k, lift, pose in (("player", 300, 3, 14, 4), ("worker2", 940, 2, 26, 2)):
        for a, dx in ((op("Nodes/rock_copper"), 34), (op("Anim/%s_mine_iron" % who).crop((pose * 48, 0, pose * 48 + 48, 48)), 0)):
            a = tinted(a, warm).resize((a.width * k, a.height * k), 0)
            y = h * 3 - lift - a.height
            im.alpha_composite(a, (x + dx * k, max(0, y)), (0, max(0, -y)))
    im.save(OUT + "scene_mine.png")


def backdrop(w, h, name):
    """Behind the cards: the circle by night, a stone lit in each energy's colour, light rising to a slow swirl of stars."""
    a = np.zeros((h, w, 4))
    yy, xx = np.mgrid[0:h, 0:w]
    p = (yy / h)[..., None]
    a[..., :3] = np.array((10, 16, 40)) * (1 - p) + np.array((38, 78, 104)) * p
    b = np.tile(BAYER - 0.5, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]
    for i, k in enumerate(RGB):  # ribbons of the six colours across the sky
        y0 = h * (0.13 + 0.055 * i) + h * 0.05 * np.sin(xx / (w * 0.09) + i * 0.7)
        f = np.exp(-(((yy - y0) / (h * 0.03)) ** 2)) * (0.45 + 0.3 * np.sin(xx / (w * 0.05) + i * 2))
        a[..., :3] += np.array(RGB[k][1]) * np.clip(f, 0, 1)[..., None] * 0.6
    a[..., :3] = np.clip(np.floor(a[..., :3] / 10 + b + 0.5) * 10, 0, 255)
    a[..., 3] = 255
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    d, r = ImageDraw.Draw(im), random.Random(3)
    for _ in range(w * h // 260):
        x, y = r.randrange(w), r.randrange(int(h * 0.55))
        d.point((x, y), fill=r.choice([(230, 236, 255), (170, 190, 230), (255, 240, 200)]))
    base = int(h * 0.72)
    for q, amp, c in ((0.56, 9, (34, 62, 88)), (0.64, 7, (26, 50, 70))):
        ridge(d, int(h * q), amp, int(q * 100), c, bottom=h)
    d.rectangle((0, base, w, h), fill=(24, 48, 52))
    for _ in range(w * 3):
        x, y = r.randrange(w), r.randrange(base, h)
        d.line((x, y, x + r.randint(1, 4), y), fill=r.choice([(30, 60, 60), (20, 40, 46), (40, 76, 68)]))
    n = 6
    for i, k in enumerate(("verdant", "tidal", "deep", "astral", "feral", "shade")):
        u = (i + 0.5) / n
        x = int(w * (0.04 + 0.92 * u)) - 12
        hh = int(h * (0.42 + 0.1 * math.cos((u - 0.5) * 2.4)))
        im = stone(im, x, int(base + h * 0.1 * (abs(u - 0.5) * 2)), max(12, w // 18), hh, (92, 106, 122), k, (-1) ** i)
    im = glow(im, w // 2, base + 8, w * 0.28, h * 0.3, CYAN, 0.6)
    im.save(OUT + name + ".png")
    im.convert("RGB").filter(ImageFilter.GaussianBlur(5)).save(OUT + name + "_blur.png")


if __name__ == "__main__":
    work()
    mine()
    backdrop(432, 150, "backdrop")
    backdrop(144, 256, "backdrop_tall")
