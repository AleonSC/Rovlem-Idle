"""Mockup: Devotion's skill backdrop (the scene behind the node list, Art/Backdrops/devotion) follows your patron.
Run from the repo root: python3 mockups/devotion-patron-backdrop/backdrops.py

One temple for everyone, the same layout every time: a round window high in the back wall, four pillars, hangings
between them, a statue on a plinth over an altar, two braziers, a flagstone floor. With no patron it is plain grey
stone, the braziers cold and the statue blank. Choosing a god re-dresses that same temple: the walls and light take
their colours, the window shows their sky, the statue becomes them, and their things fill the hangings and the floor.
Drawn with the game's backdrop kit (Tools/ArtGen/art/backdrop_kit.py) at its 432x150 and finished the same way.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402
from art.core import hexc  # noqa: E402
from art.backdrop_kit import H, W, bricks, finish, glow  # noqa: E402
from art.backdrop_workshops import _floor  # noqa: E402

GODS = os.path.join(ROOT, "Assets", "Resources", "Art", "Gods")
CX, FLOOR = W // 2, 128
PILLARS = (40, 140, W - 140, W - 40)
HANG = (90, W - 90)          # hangings, between the outer pillar pairs
BRAZIERS = (172, W - 172)
WIN = (CX, 26, 20)           # the round window: centre x, centre y, radius


# ---------------------------------------------------------------- the temple (shared)

def fire(img, cx, base, cols, light):
    glow(img, cx, base - 6, light, 0.9)
    d = ImageDraw.Draw(img)
    rng = random.Random(cx)
    for col, hmax, shrink in zip(cols, (12, 9, 5), (0, 1, 3)):
        for k in range(-6 + shrink + 1, 6 - shrink, 2):
            h = rng.randint(hmax // 2, hmax)
            d.polygon([(cx + k - 1, base), (cx + k, base - h), (cx + k + 2, base)], fill=hexc(col))


def temple(t, rng):
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    bricks(d, 0, 0, W, FLOOR, t["wall"], t["mortar"], rng, 16, 7)
    wx_, wy, r = WIN  # the window: the god's sky, framed in stone
    sky = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    t["sky"](sky, ImageDraw.Draw(sky), wx_, wy, r)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse([wx_ - r, wy - r, wx_ + r, wy + r], fill=255)
    img.paste(sky, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.ellipse([wx_ - r - 3, wy - r - 3, wx_ + r + 3, wy + r + 3], outline=hexc(t["pillar"][2]), width=3)
    d.line([wx_, wy - r, wx_, wy + r], fill=hexc(t["pillar"][2]), width=2)
    d.line([wx_ - r, wy, wx_ + r, wy], fill=hexc(t["pillar"][2]), width=2)
    if t["light"]:
        glow(img, wx_, wy + 30, t["light"], 1.3)  # light falling in on the statue
        d = ImageDraw.Draw(img)
    col, light, cap = t["pillar"]
    for px in PILLARS:
        d.rectangle([px - 7, 8, px + 7, FLOOR], fill=hexc(col))
        d.rectangle([px - 9, 4, px + 9, 10], fill=hexc(cap))
        d.rectangle([px - 9, FLOOR - 6, px + 9, FLOOR], fill=hexc(cap))
        for k in (-3, 2):
            d.line([px + k, 12, px + k, FLOOR - 8], fill=hexc(light))
    for hx in HANG:
        t["hanging"](img, ImageDraw.Draw(img), hx)
    d = ImageDraw.Draw(img)
    _floor(d, FLOOR, t["floor"], rng, 20)
    d.rectangle([CX - 22, 104, CX + 22, FLOOR], fill=hexc(t["plinth"][0]))  # plinth
    d.line([CX - 22, 104, CX + 22, 104], fill=hexc(t["plinth"][1]))
    t["statue"](img, ImageDraw.Draw(img))
    d = ImageDraw.Draw(img)
    d.rectangle([CX - 26, 118, CX + 26, 140], fill=hexc(t["plinth"][0]))  # altar
    d.line([CX - 26, 118, CX + 26, 118], fill=hexc(t["plinth"][1]))
    d.rectangle([CX - 4, 119, CX + 4, 140], fill=hexc(t["cloth"]))
    for bx in BRAZIERS:
        d.polygon([(bx - 8, 112), (bx + 8, 112), (bx + 4, 120), (bx - 4, 120)], fill=hexc("#3a3236"))
        d.rectangle([bx - 1, 120, bx + 1, 138], fill=hexc("#3a3236"))
        d.line([bx - 6, 138, bx + 6, 138], fill=hexc("#3a3236"), width=2)
        if t["flame"]:
            fire(img, bx, 112, t["flame"], t["flame_light"])
            d = ImageDraw.Draw(img)
    t["props"](img, ImageDraw.Draw(img), rng)
    d = ImageDraw.Draw(img)
    for _ in range(t.get("motes_n", 0)):
        d.point((rng.randint(60, W - 60), rng.randint(14, 110)), fill=hexc(rng.choice(t["motes"])))
    return img


def figure(d, col, hi, top=46, head=28, flare=15):
    """The statue's body: a robed figure on the plinth (every god's starts from this)."""
    d.rectangle([CX - 9, top, CX + 9, 104], fill=hexc(col))
    d.polygon([(CX - 9, 104), (CX - flare, 104), (CX - 9, top + 14)], fill=hexc(col))
    d.polygon([(CX + 9, 104), (CX + flare, 104), (CX + 9, top + 14)], fill=hexc(col))
    d.ellipse([CX - 8, head, CX + 8, head + 18], fill=hexc(col))
    d.line([CX + 6, top + 2, CX + 6, 102], fill=hexc(hi))


def nothing(*a):
    pass


# ---------------------------------------------------------------- no patron

def sky_plain(img, d, x, y, r):
    d.rectangle([0, 0, W, H], fill=hexc("#4a4e58"))
    d.ellipse([x - 8, y - 14, x + 14, y - 4], fill=hexc("#5a5e68"))


def statue_blank(img, d):
    figure(d, "#55504f", "#6a6564")  # blank: no face, arms at the sides, nothing in the hands


NONE = dict(wall=["#2e2c2e", "#333133", "#2a282a", "#302e30"], mortar="#161416", pillar=("#46424a", "#3a3640", "#56525a"),
            floor=("#2a2828", "#1c1a1a"), plinth=("#4e4a4a", "#6a6464"), cloth="#4a4648", light=None,
            flame=None, flame_light=None, sky=sky_plain, statue=statue_blank, hanging=nothing, props=nothing)


# ---------------------------------------------------------------- the gods

def banner(d, x, col, edge, emblem=None):
    d.rectangle([x - 14, 16, x + 14, 74], fill=hexc(col))
    d.polygon([(x - 14, 74), (x + 14, 74), (x, 84)], fill=hexc(col))
    d.line([x - 16, 16, x + 16, 16], fill=hexc(edge), width=2)
    d.line([x - 14, 20, x - 14, 74], fill=hexc(edge))
    d.line([x + 14, 20, x + 14, 74], fill=hexc(edge))
    if emblem:
        emblem(d, x, 42)


# Solenne, the Dawn Mother (Harvest)
def sky_dawn(img, d, x, y, r):
    for k in range(2 * r + 2):
        t = k / (2 * r)
        d.line([0, y - r + k, W, y - r + k], fill=(int(90 + 160 * t), int(100 + 90 * t), int(160 - 50 * t), 255))
    d.ellipse([x - 10, y + 2, x + 10, y + 22], fill=hexc("#fff0a0"))


def statue_solenne(img, d):
    glow(img, CX, 38, (255, 220, 130), 1.3)
    d = ImageDraw.Draw(img)
    figure(d, "#8a7458", "#b49a72")
    for a in range(12):  # sun crown
        ang = a * math.pi / 6
        d.line([CX + math.cos(ang) * 10, 37 + math.sin(ang) * 10, CX + math.cos(ang) * 15, 37 + math.sin(ang) * 15], fill=hexc("#f6c84a"), width=2)
    d.polygon([(CX - 13, 56), (CX + 3, 56), (CX + 1, 84), (CX - 11, 84)], fill=hexc("#e8c050"))  # a sheaf in her arms
    for k in range(-12, 3, 2):
        d.line([CX + k, 56, CX + k - 2, 48], fill=hexc("#f6dc7a"))
    d.line([CX - 13, 70, CX + 3, 70], fill=hexc("#8a5a2a"), width=2)


def sun(d, x, y):
    d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=hexc("#f6d060"))
    for a in range(8):
        ang = a * math.pi / 4
        d.line([x + math.cos(ang) * 9, y + math.sin(ang) * 9, x + math.cos(ang) * 12, y + math.sin(ang) * 12], fill=hexc("#f6d060"), width=2)


def props_solenne(img, d, rng):
    for sx in (60, 112, W - 112, W - 60):  # sheaves
        d.polygon([(sx - 8, FLOOR), (sx + 8, FLOOR), (sx + 3, 104), (sx - 3, 104)], fill=hexc("#d9b24a"))
        d.line([sx - 6, 116, sx + 6, 116], fill=hexc("#8a5a2a"), width=2)
        for k in (-6, -3, 0, 3, 6):
            d.line([sx, 104, sx + k, 97 + abs(k) // 2], fill=hexc("#f6dc7a"))
    for bx in (148, W - 148):  # baskets of fruit
        d.rectangle([bx - 8, FLOOR - 8, bx + 8, FLOOR], fill=hexc("#9a6a3a"))
        for k in (-5, 0, 5):
            d.ellipse([bx + k - 3, FLOOR - 13, bx + k + 3, FLOOR - 7], fill=hexc(rng.choice(["#e05040", "#f6c040", "#8ac040"])))


SOLENNE = dict(wall=["#6a5440", "#725c46", "#66503c", "#6e5842"], mortar="#3a2c1e", pillar=("#a08a6a", "#887258", "#c0a67e"),
               floor=("#5a4634", "#463626"), plinth=("#806a52", "#a89070"), cloth="#c88a30", light=(255, 210, 130),
               flame=("#c8601a", "#f6a02a", "#fff0a0"), flame_light=(255, 190, 90), sky=sky_dawn, statue=statue_solenne,
               hanging=lambda img, d, x: banner(d, x, "#a86a20", "#e8c050", sun), props=props_solenne,
               motes=["#fff0b0", "#f6d878"], motes_n=40)


# Aurel, the Gilded Scale (Trade)
def sky_gold(img, d, x, y, r):
    d.rectangle([0, 0, W, H], fill=hexc("#e8b850"))
    d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=hexc("#fff0b0"))


def statue_aurel(img, d):
    glow(img, CX, 30, (255, 210, 110), 1.4)
    d = ImageDraw.Draw(img)
    figure(d, "#9a7a30", "#c9a040")
    d.line([CX - 9, 52, CX - 16, 22], fill=hexc("#9a7a30"), width=5)  # both arms up, the balance's beam
    d.line([CX + 9, 52, CX + 16, 22], fill=hexc("#9a7a30"), width=5)
    d.line([CX - 50, 22, CX + 50, 18], fill=hexc("#f6d060"), width=3)
    for px, py, drop in ((CX - 48, 22, 26), (CX + 48, 18, 22)):
        d.line([px, py, px - 9, py + drop], fill=hexc("#c9a040"))
        d.line([px, py, px + 9, py + drop], fill=hexc("#c9a040"))
        d.chord([px - 12, py + drop - 6, px + 12, py + drop + 7], 0, 180, fill=hexc("#e8c050"))


def coin(d, x, y):
    d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=hexc("#f6d060"))
    d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=hexc("#a87a20"))


def props_aurel(img, d, rng):
    for sx, n in ((64, 6), (74, 3), (112, 4), (W - 112, 5), (W - 74, 2), (W - 64, 7), (150, 2), (W - 150, 3)):
        for k in range(n):
            d.rectangle([sx - 5, FLOOR - 3 - k * 3, sx + 5, FLOOR - 1 - k * 3], fill=hexc("#f6d060" if k % 2 else "#d9a838"))
    for x in range(0, W, 2):
        d.point((x, 12), fill=hexc("#e8c050"))


AUREL = dict(wall=["#4a3820", "#52402a", "#463422", "#4e3c26"], mortar="#2a1e12", pillar=("#c8bca8", "#a89c88", "#c9a040"),
             floor=("#8a7e68", "#6a604e"), plinth=("#a89c88", "#d8cdb8"), cloth="#7a1e22", light=(255, 210, 110),
             flame=("#d07020", "#f6b040", "#fff0b0"), flame_light=(255, 200, 100), sky=sky_gold, statue=statue_aurel,
             hanging=lambda img, d, x: banner(d, x, "#7a1e22", "#e8c050", coin), props=props_aurel,
             motes=["#fff0a0", "#f6d060"], motes_n=30)


# Meridane, the Drowned Queen (Sea)
def sky_sea(img, d, x, y, r):
    d.rectangle([0, 0, W, y + 4], fill=hexc("#1a3a54"))
    d.rectangle([0, y + 4, W, H], fill=hexc("#1e5a70"))
    d.ellipse([x + 2, y - 14, x + 12, y - 4], fill=hexc("#e8f6f0"))
    for k in range(y + 6, y + r, 3):
        d.line([x + 4, k, x + 10, k], fill=hexc("#8ad0d0"))


def statue_meridane(img, d):
    glow(img, CX, 36, (120, 230, 230), 1.4)
    d = ImageDraw.Draw(img)
    figure(d, "#3e7a80", "#6ab0b0")
    for k in (-8, -4):  # hair streaming down
        d.line([CX + k, 36, CX + k - 6, 66], fill=hexc("#2e6268"), width=2)
    d.polygon([(CX - 9, 30), (CX - 10, 18), (CX - 5, 25), (CX, 14), (CX + 5, 25), (CX + 10, 18), (CX + 9, 30)], fill=hexc("#5ad0d8"))
    d.ellipse([CX - 2, 21, CX + 2, 25], fill=hexc("#ff6a8a"))
    d.line([CX + 9, 52, CX + 26, 36], fill=hexc("#3e7a80"), width=5)  # trident
    d.line([CX + 28, 6, CX + 28, 102], fill=hexc("#9ac8c0"), width=3)
    d.line([CX + 20, 14, CX + 36, 14], fill=hexc("#9ac8c0"), width=2)
    for k in (-8, 0, 8):
        d.line([CX + 28 + k, 4 if k == 0 else 8, CX + 28 + k, 14], fill=hexc("#9ac8c0"), width=2)


def net(img, d, x):
    for k in range(0, 60, 8):
        d.line([x - 16, 16 + k, x + 16, 16 + k + 4], fill=hexc("#6a9a8a"))
        d.line([x - 16 + k // 2, 16, x - 16 + k // 2, 76], fill=hexc("#5a8a7a"))
    for sx in (x - 8, x + 6):
        d.ellipse([sx - 3, 50, sx + 3, 56], fill=hexc("#e8d0b0"))  # shells caught in it


def props_meridane(img, d, rng):
    for y in range(FLOOR + 2, H, 3):  # shallow water over the flagstones
        for x in range(rng.randint(0, 20), W, rng.randint(16, 28)):
            d.line([x, y, x + rng.randint(4, 10), y], fill=hexc("#4a8a98"))
    for px in PILLARS:  # kelp up the pillars
        for k in range(rng.randint(10, 18)):
            d.point((px - 6 + (k % 3), FLOOR - 7 - k * 2), fill=hexc("#3a8a4a"))
    for sx in (70, W - 70):
        d.ellipse([sx - 7, FLOOR - 6, sx + 7, FLOOR], fill=hexc("#e8b0a0"))  # a big shell
        for k in range(-5, 6, 3):
            d.line([sx, FLOOR, sx + k, FLOOR - 6], fill=hexc("#c08070"))


MERIDANE = dict(wall=["#1e3a40", "#224046", "#1a363c", "#203c42"], mortar="#0c1c20", pillar=("#3e6a70", "#2e5a60", "#5a9090"),
                floor=("#2e4a50", "#1e3238"), plinth=("#3e6a70", "#6aa0a0"), cloth="#2a8aa0", light=(120, 220, 230),
                flame=("#1a7a9a", "#4ac0d8", "#c0f6ff"), flame_light=(100, 210, 230), sky=sky_sea, statue=statue_meridane,
                hanging=net, props=props_meridane, motes=["#a0e8f0", "#6ac0d0"], motes_n=36)


# Varkhul, the Anvil-Father (Forge)
def sky_lava(img, d, x, y, r):
    d.rectangle([0, 0, W, H], fill=hexc("#3a1a10"))
    d.rectangle([0, y + 6, W, H], fill=hexc("#e8641e"))
    for k in range(x - r, x + r, 6):
        d.line([k, y + 8, k + 3, y + 8], fill=hexc("#ffc050"))


def statue_varkhul(img, d):
    glow(img, CX, 44, (255, 140, 50), 1.6)
    d = ImageDraw.Draw(img)
    figure(d, "#4e4246", "#7a6a6a", flare=18)
    d.polygon([(CX - 8, 40), (CX + 8, 40), (CX + 4, 62), (CX, 66), (CX - 4, 62)], fill=hexc("#7a6e70"))  # beard
    d.line([CX + 9, 52, CX + 26, 22], fill=hexc("#4e4246"), width=6)  # hammer raised
    d.line([CX + 26, 26, CX + 26, 8], fill=hexc("#7a5030"), width=3)
    d.rectangle([CX + 16, 2, CX + 36, 10], fill=hexc("#6a7078"))
    d.polygon([(CX - 40, 92), (CX + 4, 92), (CX + 4, 98), (CX - 6, 98), (CX - 10, 104), (CX - 30, 104), (CX - 26, 98), (CX - 34, 98)],
              fill=hexc("#6e7680"))  # his anvil at his feet
    d.line([CX - 40, 92, CX + 4, 92], fill=hexc("#ffb060"))


def chains(img, d, x):
    for cx in (x - 10, x + 10):
        for y in range(0, 70, 6):
            d.rectangle([cx - 1, y, cx + 2, y + 3], outline=hexc("#6a625e"))
        d.polygon([(cx - 4, 70), (cx + 5, 70), (cx + 1, 78)], fill=hexc("#7a726e"))


def props_varkhul(img, d, rng):
    for _ in range(16):  # glowing cracks in the floor and the walls
        x, y = rng.randint(0, W - 12), rng.randint(FLOOR + 3, H - 2)
        d.line([x, y, x + 5, y + 1, x + 11, y], fill=hexc("#ff7a2a"))
    for _ in range(8):
        x, y = rng.randint(0, W - 8), rng.randint(20, 100)
        d.line([x, y, x + 3, y + 5, x + 1, y + 10], fill=hexc("#c8501a"))
    for sx in (66, W - 66):  # ingots stacked
        for k in range(3):
            d.rectangle([sx - 9 + k * 2, FLOOR - 4 - k * 4, sx + 9 - k * 2, FLOOR - 1 - k * 4], fill=hexc(("#8a929c", "#c87a3a", "#e8c050")[k]))


VARKHUL = dict(wall=["#2a2020", "#30241f", "#261c1c", "#2e221e"], mortar="#120a08", pillar=("#3e3434", "#2e2626", "#5a4a44"),
               floor=("#2a2020", "#1a1414"), plinth=("#3a2e2c", "#7a4a2a"), cloth="#c8501a", light=(255, 130, 50),
               flame=("#c8401a", "#f07a24", "#ffd060"), flame_light=(255, 130, 50), sky=sky_lava, statue=statue_varkhul,
               hanging=chains, props=props_varkhul, motes=["#ffd060", "#ff8a2a"], motes_n=40)


# Pellwick, the Grinning Thief (Luck)
def sky_night(img, d, x, y, r):
    d.rectangle([0, 0, W, H], fill=hexc("#1c1230"))
    d.ellipse([x - 12, y - 12, x + 8, y + 8], fill=hexc("#f4f0c8"))
    d.ellipse([x - 14, y - 16, x + 8, y + 4], fill=hexc("#1c1230"))  # a grinning crescent
    for sx, sy in ((x + 10, y - 10), (x + 6, y + 12), (x - 12, y + 10)):
        d.point((sx, sy), fill=hexc("#e8d8ff"))


def statue_pellwick(img, d):
    glow(img, CX, 38, (130, 240, 110), 1.4)
    d = ImageDraw.Draw(img)
    figure(d, "#4a3e5a", "#6a5a7a", head=40)
    d.ellipse([CX - 15, 20, CX + 15, 50], fill=hexc("#5ab84a"))  # the horned mask for a head
    d.polygon([(CX - 12, 26), (CX - 20, 8), (CX - 5, 22)], fill=hexc("#e8b840"))
    d.polygon([(CX + 12, 26), (CX + 20, 8), (CX + 5, 22)], fill=hexc("#e8b840"))
    d.rectangle([CX - 9, 30, CX - 4, 33], fill=hexc("#1a1a14"))
    d.rectangle([CX + 4, 30, CX + 9, 33], fill=hexc("#1a1a14"))
    d.chord([CX - 10, 32, CX + 10, 46], 0, 180, fill=hexc("#1a1a14"))
    d.line([CX - 7, 39, CX + 7, 39], fill=hexc("#f4f0e0"))
    d.line([CX + 9, 60, CX + 20, 50], fill=hexc("#4a3e5a"), width=4)  # a coin flipped off the thumb
    d.ellipse([CX + 18, 40, CX + 24, 46], fill=hexc("#f6d060"))


def lanterns(img, d, x):
    for k in range(2):
        pts = [(xx, 20 + k * 14 + int(8 * math.sin(math.pi * (xx - x + 40) / 80))) for xx in range(x - 40, x + 41, 2)]
        d.line(pts, fill=hexc("#4a3a5a"))
        for i, (lx, ly) in enumerate(pts[2::8]):
            c = [(122, 240, 122), (246, 208, 96), (240, 122, 208)][(i + k) % 3]
            glow(img, lx, ly + 6, c, 0.22)
            d = ImageDraw.Draw(img)
            d.rectangle([lx - 2, ly + 2, lx + 2, ly + 8], fill=c + (255,))


def props_pellwick(img, d, rng):
    for dx, dy, pips in ((56, 110, 5), (80, 116, 2), (W - 84, 110, 6)):  # dice
        d.rectangle([dx, dy, dx + 16, dy + 16], fill=hexc("#f4f0e0"))
        spots = {5: [(4, 4), (12, 4), (8, 8), (4, 12), (12, 12)], 2: [(4, 4), (12, 12)], 6: [(4, 4), (4, 8), (4, 12), (12, 4), (12, 8), (12, 12)]}[pips]
        for ox, oy in spots:
            d.rectangle([dx + ox - 1, dy + oy - 1, dx + ox + 1, dy + oy + 1], fill=hexc("#c23a3a" if pips == 5 else "#2a1a30"))
    for i in range(4):  # a fanned hand of cards
        x, top = W - 64 + i * 8, 108 + abs(i - 1.5) * 3
        d.rectangle([x, top, x + 11, top + 18], fill=hexc("#f4f0e0"), outline=hexc("#8a8098"))
        d.point((x + 5, top + 9), fill=hexc("#c23a3a" if i % 2 else "#2a1a30"))
    for _ in range(18):  # coins in the cobbles
        x, y = rng.randint(0, W - 4), rng.randint(FLOOR + 3, H - 4)
        d.ellipse([x, y, x + 3, y + 2], fill=hexc("#f6d060"))


PELLWICK = dict(wall=["#2c2040", "#322446", "#281c3a", "#302242"], mortar="#140c20", pillar=("#4a3e5a", "#3a2e4a", "#6a5a7a"),
                floor=("#3a3048", "#2a2238"), plinth=("#4a3e5a", "#7a6a8a"), cloth="#5ab84a", light=(150, 240, 120),
                flame=("#3a9a3a", "#7ae05a", "#e0ffb0"), flame_light=(130, 240, 110), sky=sky_night, statue=statue_pellwick,
                hanging=lanterns, props=props_pellwick, motes=["#a8f090", "#f07ad0", "#f6d060"], motes_n=30)


# Korrath, the Red Banner (War)
def sky_war(img, d, x, y, r):
    for k in range(2 * r + 2):
        t = k / (2 * r)
        d.line([0, y - r + k, W, y - r + k], fill=(int(60 + 120 * t), int(16 + 40 * t), int(18 + 10 * t), 255))
    d.ellipse([x - 8, y, x + 8, y + 16], fill=hexc("#e8783a"))
    for k in range(x - r, x + r, 3):
        d.line([k, y + 12 + (k % 4), k, y + r], fill=hexc("#2a0a0a"))  # spears of an army


def statue_korrath(img, d):
    glow(img, CX, 36, (255, 90, 60), 1.4)
    d = ImageDraw.Draw(img)
    figure(d, "#5a4a4a", "#8a7470")
    d.rectangle([CX - 13, 46, CX + 13, 54], fill=hexc("#6a5a5a"))  # pauldrons
    d.rectangle([CX - 6, 36, CX + 6, 38], fill=hexc("#1a1010"))  # helm slit
    d.polygon([(CX - 3, 28), (CX + 3, 28), (CX + 12, 14), (CX - 2, 20)], fill=hexc("#c8302a"))  # crest
    d.line([CX + 12, 50, CX + 24, 28], fill=hexc("#5a4a4a"), width=6)
    d.line([CX + 24, 28, CX + 34, -4], fill=hexc("#c8d0d8"), width=4)  # sword raised
    d.line([CX + 16, 28, CX + 30, 34], fill=hexc("#e8c050"), width=3)
    d.ellipse([CX - 30, 54, CX - 6, 84], fill=hexc("#8a2622"))  # shield
    d.ellipse([CX - 22, 64, CX - 14, 74], fill=hexc("#e8c050"))


def war_banner(img, d, x):
    d.line([x, 8, x, 90], fill=hexc("#3a2414"), width=3)
    d.polygon([(x + 2, 12), (x + 30, 14), (x + 22, 28), (x + 30, 42), (x + 2, 40)], fill=hexc("#c8302a"))
    d.polygon([(x - 2, 12), (x - 30, 14), (x - 22, 28), (x - 30, 42), (x - 2, 40)], fill=hexc("#a82420"))
    d.ellipse([x - 3, 4, x + 3, 10], fill=hexc("#e8c050"))


def props_korrath(img, d, rng):
    for sx in (60, 78, W - 78, W - 60):  # stacked shields
        d.ellipse([sx - 11, FLOOR - 22, sx + 11, FLOOR], fill=hexc(rng.choice(["#7a2420", "#5a4a3a", "#6a2a22"])))
        d.point((sx, FLOOR - 11), fill=hexc("#e8c050"))
    for rx in (112, W - 112):  # a rack of spears
        d.line([rx - 8, FLOOR - 2, rx + 8, FLOOR - 2], fill=hexc("#4a3020"), width=2)
        for k in (-6, -2, 2, 6):
            d.line([rx + k, FLOOR - 2, rx + k, FLOOR - 40], fill=hexc("#6a4a2a"))
            d.polygon([(rx + k - 1, FLOOR - 40), (rx + k + 1, FLOOR - 40), (rx + k, FLOOR - 45)], fill=hexc("#c8d0d8"))


KORRATH = dict(wall=["#3a2020", "#42241f", "#361c1c", "#3e2220"], mortar="#1a0a0a", pillar=("#5a3a34", "#4a2e2a", "#7a4a40"),
               floor=("#4a2e22", "#341e16"), plinth=("#3a2a28", "#6a4a40"), cloth="#c8302a", light=(255, 100, 60),
               flame=("#a82010", "#e8501a", "#ffb040"), flame_light=(255, 100, 50), sky=sky_war, statue=statue_korrath,
               hanging=war_banner, props=props_korrath, motes=["#ff8a4a", "#e0603a"], motes_n=30)


# Morvaine, the Ash Widow (Death)
def sky_ash(img, d, x, y, r):
    d.rectangle([0, 0, W, H], fill=hexc("#5a5a64"))
    d.ellipse([x - 8, y - 10, x + 10, y + 8], fill=hexc("#c8c8d0"))
    for k in range(x - r, x + r, 5):  # bare branches across it
        d.line([k, y + r, k + 4, y + 4 + (k % 7)], fill=hexc("#2a2a30"))


def statue_morvaine(img, d):
    glow(img, CX, 36, (160, 140, 220), 1.3)
    d = ImageDraw.Draw(img)
    d.polygon([(CX - 18, 104), (CX + 18, 104), (CX + 12, 36), (CX, 16), (CX - 12, 36)], fill=hexc("#4a3a64"))  # veiled
    d.line([CX, 16, CX + 12, 36, CX + 18, 104], fill=hexc("#6a5a8a"), width=2)
    d.ellipse([CX - 7, 28, CX + 7, 44], fill=hexc("#e8e4d8"))  # skull in the hood
    d.rectangle([CX - 4, 33, CX - 2, 35], fill=hexc("#1a1a1e"))
    d.rectangle([CX + 2, 33, CX + 4, 35], fill=hexc("#1a1a1e"))
    d.line([CX - 2, 41, CX + 2, 41], fill=hexc("#8a8478"))
    d.line([CX - 12, 52, CX - 28, 64], fill=hexc("#4a3a64"), width=5)  # a lantern of cold fire
    d.line([CX - 28, 64, CX - 28, 70], fill=hexc("#2a2a30"), width=2)
    glow(img, CX - 28, 78, (150, 240, 190), 0.6)
    d = ImageDraw.Draw(img)
    d.rectangle([CX - 33, 70, CX - 23, 84], fill=hexc("#3a3a42"))
    d.rectangle([CX - 31, 73, CX - 25, 81], fill=hexc("#9af0c0"))


def veil(img, d, x):
    d.polygon([(x - 18, 14), (x + 18, 14), (x + 14, 70), (x + 8, 62), (x + 2, 78), (x - 4, 64), (x - 10, 74), (x - 16, 60)], fill=(70, 62, 90, 200))
    d.line([x - 20, 14, x + 20, 14], fill=hexc("#6a6a70"), width=2)


def props_morvaine(img, d, rng):
    for kx in (58, 66, 74, 112, W - 112, W - 74, W - 64):  # grave-candles
        h = rng.randint(6, 14)
        d.rectangle([kx - 1, FLOOR - h, kx + 2, FLOOR], fill=hexc("#d8d4c8"))
        d.ellipse([kx - 1, FLOOR - h - 5, kx + 2, FLOOR - h], fill=hexc("#9af0c0"))
    d.ellipse([W - 56, FLOOR - 10, W - 44, FLOOR], fill=hexc("#e8e4d8"))  # a skull and a bone
    d.line([90, FLOOR - 2, 100, FLOOR - 4], fill=hexc("#d8d4c8"), width=2)
    for _ in range(140):  # ash in the air
        d.point((rng.randint(0, W), rng.randint(0, H)), fill=(150, 150, 156, 170))


MORVAINE = dict(wall=["#34343a", "#3a3a40", "#303036", "#38383e"], mortar="#1a1a1e", pillar=("#4a4a52", "#3a3a42", "#5e5e66"),
                floor=("#3e3e44", "#2e2e34"), plinth=("#4a4a52", "#6e6e76"), cloth="#4a3a64", light=(170, 150, 220),
                flame=("#2a8a6a", "#6ad8a8", "#d8fff0"), flame_light=(150, 240, 190), sky=sky_ash, statue=statue_morvaine,
                hanging=veil, props=props_morvaine, motes=["#9a9aa0"], motes_n=0)


PATRONS = [  # (god id, name, title, temple dressing)
    (None, "No patron", "the bare temple", NONE),
    ("solenne", "Solenne", "the Dawn Mother", SOLENNE),
    ("aurel", "Aurel", "the Gilded Scale", AUREL),
    ("meridane", "Meridane", "the Drowned Queen", MERIDANE),
    ("varkhul", "Varkhul", "the Anvil-Father", VARKHUL),
    ("pellwick", "Pellwick", "the Grinning Thief", PELLWICK),
    ("korrath", "Korrath", "the Red Banner", KORRATH),
    ("morvaine", "Morvaine", "the Ash Widow", MORVAINE),
]


# ---------------------------------------------------------------- presentation

def font(size):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def caption(img, name, title, gid, scale=2):
    big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    cap = 44
    out = Image.new("RGBA", (big.width, big.height + cap), hexc("#1c1815"))
    out.alpha_composite(big)
    d = ImageDraw.Draw(out)
    d.line([0, big.height, big.width, big.height], fill=hexc("#d9ad55"), width=2)
    x = 12
    if gid:
        out.alpha_composite(Image.open(os.path.join(GODS, "god_%s.png" % gid)).convert("RGBA").resize((32, 32), Image.NEAREST), (x, big.height + 6))
        x += 42
    d.text((x, big.height + 7), name.upper(), font=font(16), fill=hexc("#f0d58a"))
    d.text((x, big.height + 26), title, font=font(12), fill=hexc("#b8a88a"))
    return out


PANEL, CARD, EDGE, GOLD, TEXT, DIM = (hexc(c) for c in ("#1c1815", "#1c1815", "#8a6a2c", "#d9ad55", "#efe3cc", "#a8987c"))
PYRES = [("Kindling Pyre", "pyre_normal", 1), ("Oak Pyre", "pyre_oak", 15), ("Willow Pyre", "pyre_willow", 30),
         ("Maple Pyre", "pyre_maple", 45), ("Yew Pyre", "pyre_yew", 60), ("Ironwood Pyre", "pyre_ironwood", 75)]


def in_panel(scene, name, title, gid, pw=960, ph=420, opacity=0.2):
    """The node area as the game draws it: the scene behind (cover, bottom-aligned, at .node-backdrop's 20%), the group
    header and pyre cards over it, each card showing the blurred scene through it (.node-blur, also 20%)."""
    s = max(pw / W, (ph - 14) / H)
    sw, sh = int(W * s), int(H * s)
    big = scene.resize((sw, sh), Image.NEAREST)
    blur = scene.filter(ImageFilter.GaussianBlur(4)).resize((sw, sh), Image.BILINEAR)
    ox, oy = (pw - sw) // 2, (ph - 14) - sh

    def faded(src, a):
        src = src.copy()
        src.putalpha(src.getchannel("A").point(lambda v: int(v * a)))
        return src

    out = Image.new("RGBA", (pw, ph), PANEL)
    out.alpha_composite(faded(big, opacity), (ox, oy))
    d = ImageDraw.Draw(out)
    hdr = "PYRES"
    tw = d.textlength(hdr, font=font(14))
    d.text(((pw - tw) / 2, 16), hdr, font=font(14), fill=GOLD)
    d.line([pw / 2 - 150, 25, pw / 2 - tw / 2 - 12, 25], fill=EDGE)
    d.line([pw / 2 + tw / 2 + 12, 25, pw / 2 + 150, 25], fill=EDGE)
    cw, chh, gap = 212, 150, 12
    cols = (pw - 28 + gap) // (cw + gap)
    x0 = (pw - (cols * cw + (cols - 1) * gap)) // 2
    soft = faded(blur, opacity)
    for i, (n, nid, lvl) in enumerate(PYRES[:cols * 2]):
        cx, cy = x0 + (i % cols) * (cw + gap), 44 + (i // cols) * (chh + gap)
        card = Image.new("RGBA", (cw, chh), CARD)
        card.alpha_composite(soft.crop((cx - ox, cy - oy, cx - ox + cw, cy - oy + chh)))
        out.alpha_composite(card, (cx, cy))
        d.rectangle([cx, cy, cx + cw - 1, cy + chh - 1], outline=EDGE)
        icon = os.path.join(ROOT, "Assets", "Resources", "Art", "Nodes", nid + ".png")
        if os.path.exists(icon):
            out.alpha_composite(Image.open(icon).convert("RGBA").resize((64, 64), Image.NEAREST), (cx + (cw - 64) // 2, cy + 14))
        tw = d.textlength(n, font=font(14))
        d.text((cx + (cw - tw) / 2, cy + 88), n, font=font(14), fill=TEXT)
        sub = "Lv %d" % lvl
        tw = d.textlength(sub, font=font(11))
        d.text((cx + (cw - tw) / 2, cy + 110), sub, font=font(11), fill=DIM)
    return caption(out, name, title, gid, 1)


def main():
    scenes = [(gid, n, t, finish(temple(theme, random.Random("devotion")))) for gid, n, t, theme in PATRONS]
    for gid, n, t, img in scenes:
        img.save(os.path.join(HERE, "devotion_%s.png" % (gid or "none")))

    pad = 14  # every temple at full strength, 2x
    cells = [caption(img, n, t, gid) for gid, n, t, img in scenes]
    cw, ch = cells[0].width, cells[0].height
    sheet = Image.new("RGBA", (2 * cw + 3 * pad, 4 * ch + 5 * pad), hexc("#0e0b08"))
    for i, c in enumerate(cells):
        sheet.alpha_composite(c, (pad + (i % 2) * (cw + pad), pad + (i // 2) * (ch + pad)))
    sheet.save(os.path.join(HERE, "patron-backdrops.png"))

    panels = [in_panel(img, n, t, gid) for gid, n, t, img in scenes]  # as in game: 20% behind the cards
    cw, ch = panels[0].width, panels[0].height
    sheet = Image.new("RGBA", (2 * cw + 3 * pad, 4 * ch + 5 * pad), hexc("#0e0b08"))
    for i, c in enumerate(panels):
        sheet.alpha_composite(c, (pad + (i % 2) * (cw + pad), pad + (i // 2) * (ch + pad)))
    sheet.save(os.path.join(HERE, "patron-backdrops-in-panel.png"))

    frames = []  # picking each patron in turn (the eye button's view: the scene with the cards hidden, at 2x)
    for gid, n, t, img in scenes:
        frames.append(caption(img, n, t, gid).convert("P", palette=Image.ADAPTIVE, colors=255))
    frames[0].save(os.path.join(HERE, "patron-cycle.gif"), save_all=True, append_images=frames[1:], duration=1400, loop=0)
    print("wrote", HERE)


if __name__ == "__main__":
    main()
