"""Mockup: Devotion's work-scene backdrop shows your patron god. Run from the repo root:
python3 mockups/devotion-patron-scene/scenes.py

Today every patron shares one backdrop (bg_devotion: a dusk temple yard, a faceless statue). Here each god gets their
own 128x48 tile (the same contract as every skill backdrop, tiled across the strip), and the old yard stays for "no
patron". Uses the game's art code (Tools/ArtGen) for the sky bands, the praying player and the pyre.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import anim  # noqa: E402
from artgen import hexc, shade  # noqa: E402

ANIM = os.path.join(ROOT, "Assets", "Resources", "Art", "Anim")
GODS = os.path.join(ROOT, "Assets", "Resources", "Art", "Gods")
W, H = 128, 48
G = H - 8  # top of the ground band


def new(bands):
    img = Image.new("RGBA", (W, H))
    return img, anim._sky(img, bands)


def hills(d, y, amp, col, period=1, phase=0.0):
    """A tileable ridge (whole sine periods across the tile) filled down to the ground."""
    for x in range(W):
        top = int(round(y + amp * math.sin((x / W) * 2 * math.pi * period + phase)))
        d.line([(x, top), (x, G)], fill=hexc(col))


# ---------------------------------------------------------------- the gods

def bg_none():
    """No patron: today's backdrop, unchanged."""
    return Image.open(os.path.join(ANIM, "bg_devotion.png")).convert("RGBA")


def bg_solenne():
    """The Dawn Mother (Harvest): the sun rising over ripe wheat, a sun-disc standing stone, sheaves."""
    img, d = new(["#4a5a94", "#8a6c9c", "#d88a7a", "#f2b46e"])
    d.rectangle([0, 22, W, 28], fill=hexc("#f8cc7a"))
    cx = 104
    for k in range(16):  # long rays
        a = math.pi + k * math.pi / 15
        x1, y1 = cx + math.cos(a) * 15, 29 + math.sin(a) * 15
        x2, y2 = cx + math.cos(a) * 40, 29 + math.sin(a) * 40
        if k % 2 == 0:
            d.line([(x1, y1), (x2, y2)], fill=hexc("#fbd88e"))
    d.ellipse([cx - 13, 16, cx + 13, 42], fill=hexc("#ffe7a0"))
    d.ellipse([cx - 10, 19, cx + 10, 39], fill=hexc("#fff4c8"))
    hills(d, 30, 2, "#a8924e", 2, 1.0)
    hills(d, 33, 1, "#c9a84a", 3, 0.3)
    for y in range(34, G, 2):  # wheat rows
        for x in range((y // 2) % 3, W, 3):
            d.point((x, y), fill=hexc("#f0cf62" if (x + y) % 5 else "#fff0a0"))
            d.point((x, y + 1), fill=hexc("#b8902a"))
    for sx in (8, 34):  # sheaves
        d.polygon([(sx - 4, 39), (sx + 4, 39), (sx + 1, 31), (sx - 1, 31)], fill=hexc("#d9b24a"))
        d.line([(sx - 4, 35), (sx + 4, 35)], fill=hexc("#8a5a2a"))
        for k in (-3, -1, 1, 3):
            d.point((sx + k, 29 + abs(k) // 2), fill=hexc("#f6dc7a"))
    stone = 20  # the sun stone, off to the side so the pyre doesn't hide it
    d.rectangle([stone - 2, 22, stone + 2, G], fill=hexc("#8a7a6a"))
    d.line([(stone + 2, 23), (stone + 2, G - 1)], fill=hexc("#b8a690"))
    d.ellipse([stone - 6, 12, stone + 6, 24], fill=hexc("#e8b84a"))
    d.ellipse([stone - 3, 15, stone + 3, 21], fill=hexc("#fff0a0"))
    for a in range(8):
        r = a * math.pi / 4
        d.point((stone + round(math.cos(r) * 8), 18 + round(math.sin(r) * 8)), fill=hexc("#f6d070"))
    d.rectangle([0, G, W, H], fill=hexc("#7a5a32"))
    d.line([(0, G), (W, G)], fill=hexc("#a07a42"))
    for x in range(0, W, 6):
        d.line([(x, G + 3), (x + 3, G + 3)], fill=hexc("#5e4426"))
        d.line([(x + 3, G + 6), (x + 6, G + 6)], fill=hexc("#5e4426"))
    return img


def bg_aurel():
    """The Gilded Scale (Trade): a lamplit counting hall, marble columns with gold caps, a great balance overhead,
    banners with the coin, stacks of coins, a chequered marble floor."""
    img, d = new(["#2e2418", "#3a2c1c", "#463420", "#523e24"])
    for x in range(0, W, 4):  # panelled back wall
        d.line([(x, 8), (x, G)], fill=hexc("#4a3820"))
    d.rectangle([0, 6, W, 8], fill=hexc("#c9a040"))
    for px in (24, 82):  # columns
        d.rectangle([px, 9, px + 8, G], fill=hexc("#e6dccb"))
        d.line([(px + 2, 10), (px + 2, G - 1)], fill=hexc("#fff8ea"))
        d.line([(px + 6, 10), (px + 6, G - 1)], fill=hexc("#bfb3a0"))
        d.rectangle([px - 2, 8, px + 10, 10], fill=hexc("#e8c050"))
        d.rectangle([px - 2, G - 2, px + 10, G], fill=hexc("#e8c050"))
    for bx in (10, 52):  # banners with a coin
        d.rectangle([bx - 6, 10, bx + 6, 28], fill=hexc("#7a1e22"))
        d.polygon([(bx - 6, 28), (bx + 6, 28), (bx, 32)], fill=hexc("#7a1e22"))
        d.line([(bx - 6, 10), (bx + 6, 10)], fill=hexc("#e8c050"))
        d.ellipse([bx - 3, 15, bx + 3, 21], fill=hexc("#f6d060"))
        d.point((bx, 18), fill=hexc("#a87a20"))
    cx = 106  # the great balance, hanging from the beam above the pyre
    d.line([(cx, 8), (cx, 13)], fill=hexc("#e8c050"))
    d.line([(cx - 12, 14), (cx + 12, 12)], fill=hexc("#f6d060"), width=2)
    d.polygon([(cx - 2, 13), (cx + 2, 13), (cx, 10)], fill=hexc("#fff0a0"))
    for pxx, py in ((cx - 12, 14), (cx + 12, 12)):
        d.line([(pxx, py), (pxx - 4, py + 8)], fill=hexc("#c9a040"))
        d.line([(pxx, py), (pxx + 4, py + 8)], fill=hexc("#c9a040"))
        d.chord([pxx - 5, py + 5, pxx + 5, py + 11], 0, 180, fill=hexc("#e8c050"))
    for kx in (cx - 12,):
        d.point((kx - 1, 19), fill=hexc("#fff0a0"))
        d.point((kx + 1, 19), fill=hexc("#fff0a0"))
    for sx, n in ((96, 4), (100, 2), (118, 5), (114, 3)):  # coin stacks
        for k in range(n):
            d.rectangle([sx - 2, G - 2 - k * 2, sx + 2, G - 1 - k * 2], fill=hexc("#f6d060" if k % 2 else "#d9a838"))
    for lx in (38, 70):  # hanging lamps
        d.line([(lx, 8), (lx, 14)], fill=hexc("#6a5030"))
        d.rectangle([lx - 1, 14, lx + 1, 16], fill=hexc("#ffe08a"))
    for y in range(G, H, 4):  # marble chequers
        for x in range(0, W, 8):
            c = "#d8cdb8" if ((x // 8) + (y // 4)) % 2 else "#9a8c74"
            d.rectangle([x, y, x + 7, y + 3], fill=hexc(c))
    d.line([(0, G), (W, G)], fill=hexc("#e8c050"))
    return img


def bg_meridane():
    """The Drowned Queen (Sea): a moonlit sea at the foot of a sunken shrine, her crowned statue rising from the waves,
    toppled pillars, kelp, a wet stone jetty."""
    img, d = new(["#0f2436", "#143044", "#1a3c52", "#204a60"])
    d.ellipse([16, 4, 24, 12], fill=hexc("#dff2ee"))
    for (sx, sy) in ((14, 4), (30, 9), (52, 3), (82, 7), (124, 14)):
        d.point((sx, sy), fill=hexc("#bfe0e8"))
    d.rectangle([0, 24, W, G], fill=hexc("#1c5266"))  # the sea
    for y in range(25, G, 3):
        for x in range((y * 5) % 9, W, 9):
            d.line([(x, y), (x + 3, y)], fill=hexc("#2e7488" if y < 32 else "#286a7e"))
    for y in range(25, G, 2):  # the moon's path on the water
        w = 1 + (y - 24) // 4
        d.line([(20 - w, y), (20 + w, y)], fill=hexc("#8ad0d0" if y % 4 else "#5aa8b0"))
    for px, tilt, tall in ((6, 3, 16), (86, -2, 12)):  # toppled pillars standing in the sea
        d.polygon([(px - 3, 36), (px + 3, 36), (px + 3 + tilt, 36 - tall), (px - 3 + tilt, 36 - tall)], fill=hexc("#3e6a70"))
        d.line([(px + 3, 35), (px + 3 + tilt, 37 - tall)], fill=hexc("#6aa0a0"))
        d.line([(px - 3, 33), (px + 3, 33)], fill=hexc("#7ac0b0"))  # foam where the waves break on it
    cx = 104  # the queen, waist-deep: crown, face, raised trident hand
    d.polygon([(cx - 7, 34), (cx + 7, 34), (cx + 4, 16), (cx - 4, 16)], fill=hexc("#3e7a80"))
    d.ellipse([cx - 4, 9, cx + 4, 17], fill=hexc("#3e7a80"))
    d.polygon([(cx - 5, 9), (cx - 5, 4), (cx - 3, 7), (cx, 3), (cx + 3, 7), (cx + 5, 4), (cx + 5, 9)], fill=hexc("#5ad0d8"))
    d.point((cx, 6), fill=hexc("#ff6a8a"))
    d.line([(cx + 4, 19), (cx + 12, 12)], fill=hexc("#3e7a80"), width=2)
    d.line([(cx + 12, 4), (cx + 12, 26)], fill=hexc("#8ab8b0"))  # trident
    d.line([(cx + 10, 4), (cx + 10, 7)], fill=hexc("#8ab8b0"))
    d.line([(cx + 14, 4), (cx + 14, 7)], fill=hexc("#8ab8b0"))
    d.line([(cx + 10, 7), (cx + 14, 7)], fill=hexc("#8ab8b0"))
    d.line([(cx + 3, 11), (cx + 3, 33)], fill=hexc("#6ab0b0"))
    d.line([(cx - 10, 34), (cx + 10, 34)], fill=hexc("#8ad0c8"))  # foam ring
    for kx in (6, 40, 88, 124):  # kelp at the waterline
        for k in range(5):
            d.point((kx + (k % 2), 38 - k), fill=hexc("#3a7a4a"))
    d.rectangle([0, G, W, H], fill=hexc("#2e3e44"))  # wet jetty stones
    d.line([(0, G), (W, G)], fill=hexc("#5a7a80"))
    for x in range(0, W, 12):
        d.line([(x, G + 1), (x, H)], fill=hexc("#1e2a30"))
        d.line([(x + 4, G + 4), (x + 7, G + 4)], fill=hexc("#4a7080"))  # puddle glints
    return img


def bg_varkhul():
    """The Anvil-Father (Forge): a cavern forge, a river of molten metal behind, the god's great anvil on a basalt
    plinth with a hammer at rest, chains from the dark, glowing cracks in the floor."""
    img, d = new(["#140e0e", "#1c1210", "#261612", "#321a12"])
    for x in range(0, W, 2):  # jagged cave roof
        d.line([(x, 0), (x, 2 + (x * 7) % 5)], fill=hexc("#0c0808"))
    hills(d, 26, 3, "#2a1c18", 2, 0.4)  # far rock
    d.rectangle([0, 31, W, 34], fill=hexc("#e8641e"))  # molten river
    for x in range(0, W, 5):
        d.line([(x, 32), (x + 2, 32)], fill=hexc("#ffb040"))
    d.line([(0, 30), (W, 30)], fill=hexc("#7a2a12"))
    d.rectangle([0, 35, W, G], fill=hexc("#241614"))
    for cx in (8, 30):  # chains
        for y in range(0, 22, 3):
            d.rectangle([cx, y, cx + 1, y + 1], fill=hexc("#5a5250"))
        d.rectangle([cx - 2, 22, cx + 3, 24], fill=hexc("#6a625e"))
    ax = 106  # the anvil on its plinth
    d.rectangle([ax - 10, 30, ax + 10, G], fill=hexc("#2e2624"))
    d.line([(ax - 10, 30), (ax + 10, 30)], fill=hexc("#5a3a2a"))
    d.polygon([(ax - 16, 14), (ax + 12, 14), (ax + 12, 19), (ax + 6, 19), (ax + 4, 24), (ax + 8, 29), (ax - 8, 29), (ax - 4, 24),
               (ax - 6, 19), (ax - 12, 19)], fill=hexc("#6e7680"))
    d.line([(ax - 15, 14), (ax + 12, 14)], fill=hexc("#c0ccd8"))
    d.line([(ax - 12, 15), (ax - 4, 15)], fill=hexc("#ffb060"))  # heat on the face
    d.line([(ax + 4, 6), (ax + 14, 12)], fill=hexc("#7a5030"), width=2)  # hammer leaning on it
    d.rectangle([ax + 1, 3, ax + 7, 7], fill=hexc("#5a6068"))
    for vx in (20, 86):  # vents breathing light
        d.polygon([(vx - 3, G), (vx + 3, G), (vx + 1, 34), (vx - 1, 34)], fill=hexc("#3a201a"))
        d.point((vx, 33), fill=hexc("#ff9a3a"))
    d.rectangle([0, G, W, H], fill=hexc("#2a2020"))
    d.line([(0, G), (W, G)], fill=hexc("#4a3430"))
    rnd = random.Random(4)
    for _ in range(9):  # cracks with fire in them
        x, y = rnd.randrange(0, W - 6), rnd.randrange(G + 2, H - 1)
        d.line([(x, y), (x + 3, y + 1), (x + 6, y)], fill=hexc("#ff7a2a"))
    return img


def bg_pellwick():
    """The Grinning Thief (Luck): a night fair, a grinning moon, strings of lanterns, the god's horned mask on a
    pedestal, oversized dice and a fanned hand of cards, coins in the cobbles."""
    img, d = new(["#1c1230", "#24163c", "#2c1a46", "#361e50"])
    d.ellipse([22, 3, 36, 17], fill=hexc("#f4f0c8"))  # moon with a grin cut into it
    d.ellipse([20, 1, 34, 13], fill=hexc("#1c1230"))
    for (sx, sy) in ((40, 5), (72, 2), (96, 8), (118, 4), (56, 10)):
        d.point((sx, sy), fill=hexc("#e8d8ff"))
    for k in range(2):  # lantern strings, sagging between posts
        y0 = 8 + k * 6
        pts = [(x, y0 + int(4 * math.sin(math.pi * (x % 64) / 64))) for x in range(W)]
        d.line(pts, fill=hexc("#4a3a5a"))
        for i, x in enumerate(range(4 + k * 8, W, 16)):
            y = pts[x][1]
            d.rectangle([x - 1, y + 1, x + 1, y + 3], fill=hexc(("#7af07a", "#f6d060", "#f07ad0")[(i + k) % 3]))
    hills(d, 28, 2, "#2a1e3a", 2, 0.0)  # tents in the dark
    for tx in (14, 46, 82, 114):
        d.polygon([(tx - 9, 34), (tx + 9, 34), (tx, 22)], fill=hexc("#5a2a5a" if tx % 3 else "#2a4a5a"))
        d.line([(tx, 22), (tx, 34)], fill=hexc("#7a4a7a"))
    d.rectangle([0, 34, W, G], fill=hexc("#241a30"))
    cx = 106  # the mask on its pedestal
    d.rectangle([cx - 6, 30, cx + 6, G], fill=hexc("#4a3e5a"))
    d.line([(cx - 6, 30), (cx + 6, 30)], fill=hexc("#7a6a8a"))
    d.ellipse([cx - 8, 12, cx + 8, 29], fill=hexc("#5ab84a"))
    d.polygon([(cx - 8, 15), (cx - 11, 7), (cx - 4, 13)], fill=hexc("#e8b840"))
    d.polygon([(cx + 8, 15), (cx + 11, 7), (cx + 4, 13)], fill=hexc("#e8b840"))
    d.rectangle([cx - 4, 18, cx - 2, 19], fill=hexc("#1a1a14"))
    d.rectangle([cx + 2, 18, cx + 4, 19], fill=hexc("#1a1a14"))
    d.chord([cx - 6, 18, cx + 6, 27], 0, 180, fill=hexc("#1a1a14"))
    d.line([(cx - 4, 23), (cx + 4, 23)], fill=hexc("#f4f0e0"))
    d.point((cx + 6, 15), fill=hexc("#a8f090"))
    for (dx, dy, pips) in ((26, 33, (1, 4)), (86, 34, (6,))):  # dice
        d.rectangle([dx, dy, dx + 6, dy + 6], fill=hexc("#f4f0e0"))
        d.line([(dx, dy + 6), (dx + 6, dy + 6)], fill=hexc("#b8b0c8"))
        p = pips[0]
        spots = {1: [(3, 3)], 4: [(1, 1), (5, 1), (1, 5), (5, 5)], 6: [(1, 1), (1, 3), (1, 5), (5, 1), (5, 3), (5, 5)]}[p]
        for (ox, oy) in spots:
            d.point((dx + ox, dy + oy), fill=hexc("#c23a3a" if p == 1 else "#2a1a30"))
    for i, a in enumerate((-20, 0, 20)):  # a fanned hand of cards
        x = 4 + i * 3
        d.rectangle([x, 28 + abs(a) // 10, x + 4, 34 + abs(a) // 10], fill=hexc("#f4f0e0"))
        d.point((x + 2, 31 + abs(a) // 10), fill=hexc("#c23a3a" if i % 2 else "#2a1a30"))
    d.rectangle([0, G, W, H], fill=hexc("#3a3048"))
    d.line([(0, G), (W, G)], fill=hexc("#5a4a6a"))
    for x in range(0, W, 7):
        d.arc([x, G + 1, x + 6, G + 6], 0, 180, fill=hexc("#2a2238"))
    for x in (9, 51, 77, 120):
        d.point((x, G + 3), fill=hexc("#f6d060"))
    return img


def bg_korrath():
    """The Red Banner (War): a blood-red dusk over a battlefield, smoke, spears and banners, the god in armour with a
    raised sword, shields stacked against his plinth, arrows in the mud."""
    img, d = new(["#3a1214", "#58181a", "#7a261c", "#9a3a22"])
    d.ellipse([18, 16, 32, 30], fill=hexc("#e8783a"))  # low sun
    for (sx, w) in ((4, 6), (40, 8), (76, 7)):  # smoke columns
        for y in range(4, 30, 2):
            d.line([(sx + int(3 * math.sin(y / 4)), y), (sx + w + int(3 * math.sin(y / 4)), y)], fill=hexc("#5a2a28"))
    hills(d, 30, 2, "#4a1a18", 2, 1.0)
    for x in range(2, W, 6):  # spears of a distant army
        d.line([(x, 25 + (x * 3) % 4), (x, 31)], fill=hexc("#2a0e0e"))
    for bx in (6, 82):  # banners on tall poles
        d.line([(bx, 4), (bx, G)], fill=hexc("#3a2414"))
        d.polygon([(bx + 1, 5), (bx + 12, 6), (bx + 9, 10), (bx + 12, 14), (bx + 1, 14)], fill=hexc("#c8302a"))
        d.line([(bx + 1, 5), (bx + 12, 6)], fill=hexc("#e85a4a"))
        d.point((bx, 3), fill=hexc("#e8c050"))
    cx = 106  # the warrior: helmeted, sword raised, shield on the arm
    d.rectangle([cx - 9, 34, cx + 9, G], fill=hexc("#3a2a28"))
    d.line([(cx - 9, 34), (cx + 9, 34)], fill=hexc("#6a4a40"))
    d.polygon([(cx - 5, 34), (cx + 5, 34), (cx + 4, 16), (cx - 4, 16)], fill=hexc("#5a4a4a"))
    d.ellipse([cx - 4, 8, cx + 4, 17], fill=hexc("#5a4a4a"))
    d.line([(cx, 5), (cx, 9)], fill=hexc("#c8302a"), width=2)  # crest
    d.line([(cx + 4, 19), (cx + 9, 11)], fill=hexc("#5a4a4a"), width=2)
    d.line([(cx + 9, 11), (cx + 12, 0)], fill=hexc("#c8d0d8"), width=2)  # sword
    d.line([(cx + 7, 11), (cx + 11, 12)], fill=hexc("#e8c050"))
    d.ellipse([cx - 10, 18, cx - 2, 28], fill=hexc("#8a2622"))  # shield
    d.point((cx - 6, 23), fill=hexc("#e8c050"))
    d.line([(cx + 3, 17), (cx + 3, 33)], fill=hexc("#8a7470"))
    for sx in (28, 122):  # stacked shields
        d.ellipse([sx - 4, G - 8, sx + 4, G], fill=hexc("#7a2420"))
        d.ellipse([sx - 1, G - 7, sx + 7, G + 1], fill=hexc("#5a4a3a"))
    d.rectangle([0, G, W, H], fill=hexc("#4a2e22"))
    d.line([(0, G), (W, G)], fill=hexc("#6a4030"))
    for x in (6, 24, 50, 78, 104, 122):  # arrows in the mud
        d.line([(x, G + 4), (x + 2, G - 2)], fill=hexc("#8a6a4a"))
        d.point((x + 2, G - 3), fill=hexc("#e8e0d0"))
    return img


def bg_morvaine():
    """The Ash Widow (Death): a grey ashen graveyard, a pale moon in the haze, dead trees, the veiled widow with a
    skull face, grave-candles burning cold green, ash falling."""
    img, d = new(["#24242a", "#2c2c34", "#34343c", "#3e3e46"])
    d.ellipse([44, 3, 56, 15], fill=hexc("#8a8a94"))
    d.ellipse([46, 5, 54, 13], fill=hexc("#b0b0b8"))
    for tx, flip in ((8, 1), (30, -1)):  # dead trees
        d.line([(tx, G), (tx + flip * 2, 12)], fill=hexc("#1a1a1e"), width=2)
        d.line([(tx + flip * 1, 22), (tx + flip * 9, 14)], fill=hexc("#1a1a1e"))
        d.line([(tx + flip * 2, 16), (tx - flip * 5, 8)], fill=hexc("#1a1a1e"))
        d.line([(tx + flip * 6, 16), (tx + flip * 8, 10)], fill=hexc("#1a1a1e"))
    hills(d, 32, 1, "#2a2a30", 1, 0.0)
    for gx in (18, 42, 84, 124):  # gravestones
        d.rectangle([gx - 3, 30, gx + 3, G], fill=hexc("#5a5a64"))
        d.pieslice([gx - 3, 27, gx + 3, 33], 180, 360, fill=hexc("#5a5a64"))
        d.line([(gx - 1, 32), (gx + 1, 32)], fill=hexc("#3a3a42"))
        d.line([(gx, 31), (gx, 34)], fill=hexc("#3a3a42"))
    cx = 106  # the widow: a veiled robe, a skull in the hood
    d.polygon([(cx - 9, G), (cx + 9, G), (cx + 5, 12), (cx, 6), (cx - 5, 12)], fill=hexc("#4a3a64"))
    d.line([(cx, 6), (cx + 5, 12), (cx + 9, G)], fill=hexc("#6a5a8a"))
    d.ellipse([cx - 3, 11, cx + 3, 18], fill=hexc("#e8e4d8"))
    d.point((cx - 1, 14), fill=hexc("#1a1a1e"))
    d.point((cx + 1, 14), fill=hexc("#1a1a1e"))
    d.line([(cx - 1, 17), (cx + 1, 17)], fill=hexc("#8a8478"))
    d.line([(cx - 9, 20), (cx - 14, 26)], fill=hexc("#4a3a64"), width=2)  # arm out, a lantern of cold fire
    d.line([(cx - 14, 26), (cx - 14, 29)], fill=hexc("#2a2a30"))
    d.rectangle([cx - 16, 29, cx - 12, 33], fill=hexc("#3a3a42"))
    d.point((cx - 14, 31), fill=hexc("#9af0c0"))
    for kx in (26, 90, 120):  # grave-candles
        d.rectangle([kx, G - 4, kx + 1, G - 1], fill=hexc("#d8d4c8"))
        d.point((kx, G - 5), fill=hexc("#9af0c0"))
        d.point((kx + 1, G - 6), fill=hexc("#d8fff0"))
    rnd = random.Random(7)
    for _ in range(22):  # ash in the air
        d.point((rnd.randrange(W), rnd.randrange(0, G)), fill=hexc("#8a8a90"))
    d.rectangle([0, G, W, H], fill=hexc("#4a4a50"))
    d.line([(0, G), (W, G)], fill=hexc("#6a6a70"))
    for x in range(2, W, 5):
        d.point((x, G + 2 + (x * 3) % 5), fill=hexc("#6e6e74"))
    d.line([(12, G + 4), (18, G + 3)], fill=hexc("#d8d4c8"))  # a bone
    d.point((11, G + 4), fill=hexc("#d8d4c8"))
    d.point((19, G + 2), fill=hexc("#d8d4c8"))
    return img


PATRONS = [  # (id, name, title, backdrop)
    (None, "No patron", "today's backdrop", bg_none),
    ("solenne", "Solenne", "the Dawn Mother", bg_solenne),
    ("aurel", "Aurel", "the Gilded Scale", bg_aurel),
    ("meridane", "Meridane", "the Drowned Queen", bg_meridane),
    ("varkhul", "Varkhul", "the Anvil-Father", bg_varkhul),
    ("pellwick", "Pellwick", "the Grinning Thief", bg_pellwick),
    ("korrath", "Korrath", "the Red Banner", bg_korrath),
    ("morvaine", "Morvaine", "the Ash Widow", bg_morvaine),
]


# ---------------------------------------------------------------- the scene

def frames(name, n=None):
    sheet = Image.open(os.path.join(ANIM, name + ".png")).convert("RGBA")
    k = sheet.width // 48
    return [sheet.crop((i * 48, 0, i * 48 + 48, 48)) for i in range(k)]


PRAY = frames("player_pray")
PRAY_IDLE = frames("player_pray_idle")
PYRE_IDLE = frames("pyre_oak_idle")
PYRE_HIT = frames("pyre_oak_hit")


def strip(bg, t, tiles=1):
    """The work-scene strip at 1x: the backdrop tiled, one lane (player + pyre, 48 units, target 22 units in) in the
    middle, as WorkScene.PlaceLanes puts a single lane. t: frame counter (praying loop, pyre flickering)."""
    w = W * tiles
    s = Image.new("RGBA", (w, H))
    for i in range(tiles):
        s.alpha_composite(bg, (i * W, 0))
    x = (w - 48) // 2 - 4
    cyc = t % 11
    if cyc < 7:
        p, pyre = PRAY[cyc], PYRE_HIT[min(cyc, 3)] if cyc >= 5 else PYRE_IDLE[t % 4]
    else:
        p, pyre = PRAY_IDLE[(t // 2) % len(PRAY_IDLE)], PYRE_IDLE[t % 4]
    s.alpha_composite(pyre, (x + 22, 0))
    s.alpha_composite(p, (x, 0))
    return s


def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def labelled(img, name, title, gid, scale):
    """A strip at `scale` with a banner-style caption (god portrait, name, title) under it."""
    big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    cap = 40
    out = Image.new("RGBA", (big.width, big.height + cap), hexc("#1a1410"))
    out.paste(big, (0, 0))
    d = ImageDraw.Draw(out)
    d.rectangle([0, big.height, big.width - 1, big.height + 1], fill=hexc("#c9a040"))
    x = 10
    if gid:
        icon = Image.open(os.path.join(GODS, "god_%s.png" % gid)).convert("RGBA").resize((32, 32), Image.NEAREST)
        out.alpha_composite(icon, (x, big.height + 5))
        x += 40
    d.text((x, big.height + 6), name.upper(), font=font(15), fill=hexc("#f0d58a"))
    d.text((x, big.height + 23), title, font=font(11), fill=hexc("#b8a88a"))
    return out


def main():
    out = HERE
    for gid, name, title, fn in PATRONS:
        if gid:
            fn().save(os.path.join(out, "bg_devotion_%s.png" % gid))

    # The sheet: every patron in a phone-width strip (one tile) at the game's 3x, two columns.
    cells = [labelled(strip(fn(), 3), name, title, gid, 3) for gid, name, title, fn in PATRONS]
    cw, ch, pad = cells[0].width, cells[0].height, 12
    sheet = Image.new("RGBA", (2 * cw + 3 * pad, 4 * ch + 5 * pad), hexc("#0e0b08"))
    for i, c in enumerate(cells):
        sheet.alpha_composite(c, (pad + (i % 2) * (cw + pad), pad + (i // 2) * (ch + pad)))
    sheet.save(os.path.join(out, "patron-scenes.png"))

    # A wide (desktop) strip: three tiles, so you see how a god's tile repeats.
    wide = [labelled(strip(fn(), 3, tiles=3), name, title, gid, 2) for gid, name, title, fn in PATRONS[1:]]
    sheet = Image.new("RGBA", (wide[0].width + 2 * pad, len(wide) * (wide[0].height + pad) + pad), hexc("#0e0b08"))
    for i, c in enumerate(wide):
        sheet.alpha_composite(c, (pad, pad + i * (c.height + pad)))
    sheet.save(os.path.join(out, "patron-scenes-wide.png"))

    # Switching patron: each god's scene in turn, the prayer loop playing (as the strip would after picking a patron).
    gif = []
    for gid, name, title, fn in PATRONS:
        bg = fn()
        for t in range(22):
            gif.append(labelled(strip(bg, t), name, title, gid, 3).convert("P", palette=Image.ADAPTIVE, colors=255))
    gif[0].save(os.path.join(out, "patron-cycle.gif"), save_all=True, append_images=gif[1:], duration=110, loop=0, disposal=2)
    print("wrote", out)


if __name__ == "__main__":
    main()
