"""Construction (ContentDb.Construction.cs): planks, nails, bricks and panes, the carpenter's bench, saws, the skill
icon, the pet, the monster ribbons, and the furniture for the house (Home.cs).

Furniture sprites double as the in-room art in the side-on house view, so they are drawn side-on (front elevation):
floor pieces stand on the bottom edge, wall pieces sit in the upper part, the rug is a strip along the bottom rows and
doors fill the height. The house shows a piece at max(2, width) x 16 room pixels square, centred on its cells, so
width-1 pieces keep to the middle 16 px. Drawing is in whole pixels of the 32 px sprite (R, P below).

Also the house's rooms, wallpapers and floors (Art/Home, 272x208 a room: rooms()), hooked into sheets.build. The house
around them (sky, hill, roofs, timber) is house.py."""

import math
import os
import random

from PIL import Image, ImageDraw

from .core import ART, OUT, font, hexc, render, shade, STYLES

GOLD, GOLD_LT, GOLD_DK = hexc("#e0b040"), hexc("#fff0a0"), hexc("#9a7224")
IRON = hexc("#5a5e66")
DARK = (28, 20, 14, 255)


def R(c, x0, y0, x1, y1, col):
    """A filled box in sprite pixels (inclusive), whatever the canvas size."""
    s = c.n / 32
    c.d.rectangle([x0 * s, y0 * s, (x1 + 1) * s - 1, (y1 + 1) * s - 1], fill=col)


def P(c, x, y, col):
    R(c, x, y, x, y, col)


def POLY(c, pts, col):
    s = c.n / 32
    c.d.polygon([(x * s, y * s) for x, y in pts], fill=col)


def DISC(c, cx, cy, r, col):
    s = c.n / 32
    c.d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s - 1, (cy + r) * s - 1], fill=col)


# Wood by log (art/subjects.py logs): (bark, cut face) -> planks are the cut face, edges the bark.
WOODS = {
    "normal": ("#8a5a32", "#dcb47c"), "oak": ("#6e4a2a", "#c99a5c"), "willow": ("#7a7444", "#d6cc8a"),
    "maple": ("#7a4a2a", "#e0b070"), "yew": ("#5a3a28", "#c88a5a"), "ironwood": ("#4f5560", "#a8aeb8"),
    "elderwood": ("#4a3a5a", "#c8a8e0"),
}
METAL = {"copper": "#d06a3c", "bronze": "#c58a45", "iron": "#9aa0a8", "steel": "#c9d6e4"}


def _wood(name):
    """(face, mid, dark) of a furniture wood."""
    face = hexc(WOODS[name][1])
    return face, shade(face, 0.78), shade(face, 0.55)


# ---------------------------------------------------------------- materials

def plank(wood):
    """A stack of three sawn planks, tinted like the log they came from."""
    face = hexc(WOODS[wood][1])
    bark = hexc(WOODS[wood][0])

    def draw(c):
        for ox, y in ((4, 21), (7, 15), (3, 9)):
            R(c, ox + 1, y, ox + 23, y + 1, shade(face, 1.18))  # top face
            R(c, ox, y + 2, ox + 22, y + 5, face)  # front
            R(c, ox, y + 5, ox + 22, y + 5, shade(face, 0.78))
            R(c, ox + 23, y + 1, ox + 24, y + 5, shade(bark, 1.1))  # end grain
            P(c, ox + 23, y + 3, shade(bark, 0.8))
            R(c, ox + 4, y + 3, ox + 10, y + 3, shade(face, 0.86))  # grain
            R(c, ox + 13, y + 4, ox + 19, y + 4, shade(face, 0.86))
    return draw


def nails(metal):
    """A handful of nails in the bar's metal."""
    m = hexc(METAL[metal])

    def draw(c):
        for x, y in ((8, 7), (13, 4), (18, 8), (23, 5)):
            R(c, x - 1, y, x + 1, y, shade(m, 1.25))  # head
            R(c, x, y + 1, x, y + 12, m)
            P(c, x, y + 13, shade(m, 0.7))  # point
        R(c, 6, 24, 22, 24, m)  # one lying down
        R(c, 5, 23, 5, 25, shade(m, 1.25))
        P(c, 23, 24, shade(m, 0.7))
        R(c, 10, 28, 24, 28, shade(m, 0.85))
        R(c, 9, 27, 9, 29, shade(m, 1.1))
    return draw


def brick():
    """A fired clay brick, three-quarter view, with its frog on top."""
    red = hexc("#a8503a")

    def draw(c):
        POLY(c, [(8, 10), (28, 10), (25, 14), (5, 14)], shade(red, 1.25))  # top
        R(c, 5, 14, 24, 24, red)  # front
        POLY(c, [(25, 14), (28, 10), (28, 20), (25, 24)], shade(red, 0.7))  # end
        R(c, 11, 11, 20, 12, shade(red, 0.9))  # frog
        for x, y in ((8, 17), (15, 20), (20, 16), (11, 22)):
            P(c, x, y, shade(red, 0.82))
        R(c, 5, 24, 24, 24, shade(red, 0.75))
    return draw


def window_pane():
    """A square of clear glass with a gleam across it."""
    glass = hexc("#bfe0ec")

    def draw(c):
        R(c, 6, 6, 25, 25, shade(glass, 0.75))
        R(c, 7, 7, 24, 24, glass)
        for k in range(6):
            P(c, 10 + k, 15 - k, (255, 255, 255, 255))
            P(c, 11 + k, 15 - k, (255, 255, 255, 255))
        for k in range(3):
            P(c, 17 + k, 22 - k, (240, 250, 255, 255))
    return draw


def carpenters_bench():
    """Construction's workplace: a heavy bench with a vice, a saw hung on the side and a mallet on top."""
    face, mid, dark = _wood("oak")

    def draw(c):
        R(c, 2, 16, 29, 19, face)
        R(c, 2, 16, 29, 16, shade(face, 1.2))
        R(c, 2, 19, 29, 19, dark)
        for x in (4, 25):  # legs and a stretcher
            R(c, x, 20, x + 2, 30, mid)
        R(c, 6, 26, 24, 27, dark)
        R(c, 0, 14, 3, 21, hexc("#6a5a48"))  # the vice jaw
        R(c, 1, 15, 2, 20, hexc("#8a7a66"))
        R(c, 8, 20, 18, 24, hexc("#c9d6e4"))  # saw blade hung on the front
        for x in range(8, 19, 2):
            P(c, x, 24, shade(hexc("#c9d6e4"), 0.6))
        R(c, 19, 20, 22, 23, hexc("#7a5130"))
        R(c, 14, 10, 15, 15, hexc("#7a5130"))  # mallet
        R(c, 11, 8, 19, 11, mid)
        R(c, 22, 13, 27, 15, hexc("#e8d0a0"))  # an offcut
    return draw


# ---------------------------------------------------------------- icon, tools, pet, home button

def icon_construction():
    """Construction's skill icon: a claw hammer crossed over a handsaw."""
    steel = hexc("#c9d6e4")
    wood = hexc("#a8784a")

    def draw(c):
        POLY(c, [(6, 25), (21, 6), (26, 10), (11, 28)], steel)  # saw blade
        for k in range(8):
            x, y = 7 + k * 2, 26 - k * 2.4
            POLY(c, [(x, y), (x + 1.5, y + 1.5), (x - 0.5, y + 2)], shade(steel, 0.6))
        R(c, 18, 10, 20, 11, shade(steel, 1.3))
        POLY(c, [(21, 6), (26, 1), (30, 5), (26, 10)], wood)  # saw handle
        R(c, 25, 4, 26, 5, shade(wood, 0.5))
        c.line([(0.78, 0.94), (0.30, 0.30)], hexc("#6b4426"), 0.10)  # hammer handle
        c.line([(0.78, 0.94), (0.30, 0.30)], hexc("#9a6a3c"), 0.05)
        POLY(c, [(4, 12), (14, 3), (18, 7), (9, 15)], hexc("#7a828c"))  # head
        POLY(c, [(4, 12), (14, 3), (15, 4), (5, 13)], hexc("#b8c0ca"))
        POLY(c, [(14, 3), (12, 0), (16, 2)], hexc("#7a828c"))  # claw
    return draw


def tool_saw(metal):
    """Construction's tool tiers: a handsaw, the blade in the tier's metal."""
    m = hexc(metal)

    def draw(c):
        POLY(c, [(4, 24), (22, 6), (27, 11), (10, 29)], m)
        POLY(c, [(4, 24), (22, 6), (23, 7), (5, 25)], shade(m, 1.4))
        for k in range(9):
            x, y = 5 + k * 2, 26 - k * 2
            POLY(c, [(x + 4, y + 3), (x + 6, y + 4), (x + 4, y + 5)], shade(m, 0.6))
        POLY(c, [(22, 6), (26, 1), (31, 6), (27, 11)], hexc("#8a5a32"))
        R(c, 25, 4, 27, 6, hexc("#3a2414"))
        P(c, 23, 9, shade(m, 0.6))
        P(c, 25, 11, shade(m, 0.6))
    return draw


def pet_badger():
    """Mortar the Badger: grey with the black-and-white striped face, a mason's trowel in its paws."""
    grey, black, white = hexc("#8a8a86"), hexc("#2a2826"), hexc("#efeae0")

    def draw(c):
        c.ellipse(0.14, 0.86, 0.90, 0.96, (0, 0, 0, 60))
        c.ellipse(0.30, 0.44, 0.92, 0.86, grey)
        c.ellipse(0.40, 0.48, 0.90, 0.66, shade(grey, 1.2))
        for x in (0.40, 0.54, 0.72, 0.84):
            c.rect(x, 0.78, x + 0.07, 0.92, black)
        c.poly([(0.90, 0.56), (0.98, 0.50), (0.96, 0.62)], grey)  # tail
        c.ellipse(0.06, 0.34, 0.46, 0.70, black)  # head
        c.poly([(0.08, 0.56), (0.20, 0.36), (0.30, 0.36), (0.20, 0.62)], white)  # the white stripe
        c.ellipse(0.02, 0.54, 0.14, 0.66, white)  # snout
        c.circle(0.04, 0.58, 0.025, black)
        c.ellipse(0.30, 0.30, 0.42, 0.40, white)  # ear
        c.circle(0.26, 0.48, 0.03, (20, 14, 10, 255))
        c.circle(0.255, 0.47, 0.01, (255, 255, 255, 255))
        c.line([(0.28, 0.80), (0.16, 0.90)], hexc("#7a5130"), 0.05)  # trowel
        c.poly([(0.16, 0.86), (0.02, 0.92), (0.14, 0.98)], hexc("#c9d6e4"))
    return draw


def icon_home():
    """The top-bar Home button: a small cosy house, red roof, a warm-lit window and a door."""
    wall, roof = hexc("#e8d8b4"), hexc("#c2483f")

    def draw(c):
        R(c, 21, 4, 24, 12, hexc("#7a6a5a"))  # chimney
        R(c, 20, 3, 25, 4, hexc("#5a4a3e"))
        R(c, 6, 15, 25, 28, wall)
        R(c, 6, 27, 25, 28, shade(wall, 0.8))
        POLY(c, [(2, 16), (16, 3), (30, 16), (27, 17), (16, 7), (5, 17)], roof)
        POLY(c, [(16, 3), (30, 16), (27, 17), (16, 7)], shade(roof, 0.78))
        POLY(c, [(5, 17), (16, 7), (27, 17)], shade(wall, 0.9))
        R(c, 9, 18, 14, 23, hexc("#3a2414"))  # window, lit
        R(c, 10, 19, 13, 22, hexc("#ffd27a"))
        R(c, 11, 19, 11, 22, hexc("#e8a040"))
        R(c, 10, 20, 13, 20, hexc("#e8a040"))
        R(c, 17, 19, 22, 28, hexc("#6b4426"))  # door
        R(c, 18, 20, 21, 28, hexc("#8a5a32"))
        P(c, 20, 24, GOLD)
        R(c, 4, 29, 27, 29, hexc("#6a8a3a"))  # a strip of grass
    return draw


# ---------------------------------------------------------------- ribbons

# Every monster's ribbon (ContentDb.Ribbons: ribbon_<monster id>, in content.MonsterList order): rosette, ring, tails.
RIBBONS = {
    "cave_hound": ("#6f6257", "#ffb13d"), "troll_digger": ("#8b8a6a", "#b9bec6"), "old_mossback": ("#4a7a2e", "#c2483f"),
    "straw_dummy": ("#d8b860", "#f4e2a0"), "wooden_dummy": ("#a8784a", "#e0c090"), "armoured_dummy": ("#8a96a8", "#dde4ec"),
    "chicken": ("#e8e4dc", "#e06a4a"), "goblin": ("#5a9a3a", "#c8e07a"), "bandit": ("#3a3a48", "#c2384a"),
    "skeleton": ("#d8d4c4", "#6a6a74"), "troll": ("#6a7a4a", "#b8a070"), "wyvern": ("#3a7a6a", "#e8a040"),
    "stone_golem": ("#7a746c", "#c8c0b0"), "wraith": ("#4a3a6a", "#a8e0d0"), "frost_giant": ("#6aa8d8", "#eef6ff"),
    "field_cow": ("#f0e6d8", "#8a4e3a"), "wild_ox": ("#5a3c34", "#d8c49a"), "barrow_viper": ("#8a7c34", "#3a2a2c"), "snow_wolf": ("#c4d6e8", "#3a6aa0"),
    "giant_spider": ("#46345c", "#ff5a4a"), "harpy": ("#a05a30", "#f4e6c4"), "gem_moth": ("#a84e90", "#6cacf8"), "will_o_wisp": ("#1f8a72", "#b2ffd2"), "phoenix": ("#cc3a26", "#ffce58"),
    "elder_drake": ("#a8302a", "#f0b03a"), "rift_stalker": ("#5a2a8a", "#e070e0"), "astral_titan": ("#2a2a6a", "#c9c4ff"),
}


def ribbon(monster_id):
    """A prize rosette in the monster's colours: a pleated ring, an inner ring, a gold button, two notched tails."""
    main, accent = (hexc(x) for x in RIBBONS[monster_id])

    def draw(c):
        for x0, dx in ((11, -3), (17, 3)):  # tails, notched at the end
            POLY(c, [(x0, 14), (x0 + 5, 14), (x0 + 5 + dx, 30), (x0 + 2.5 + dx, 27), (x0 + dx, 30)], shade(main, 0.8))
            POLY(c, [(x0 + 1, 16), (x0 + 3, 16), (x0 + 3 + dx, 27), (x0 + 1 + dx, 28)], accent)
        pts = []
        for k in range(24):  # pleated ring: the outline zig-zags
            a = math.radians(k * 15)
            r = 10.5 if k % 2 == 0 else 9
            pts.append((16 + math.cos(a) * r, 12 + math.sin(a) * r))
        POLY(c, pts, main)
        for k in range(0, 24, 2):  # pleat shadows
            a = math.radians(k * 15 + 7)
            P(c, int(16 + math.cos(a) * 8), int(12 + math.sin(a) * 8), shade(main, 0.72))
        DISC(c, 16, 12, 6.5, accent)
        DISC(c, 16, 12, 4, GOLD_DK)
        DISC(c, 16, 12, 3.5, GOLD)
        R(c, 14, 10, 15, 10, GOLD_LT)
    return draw


# ---------------------------------------------------------------- furniture (side-on)

def wooden_stool():
    face, mid, dark = _wood("normal")

    def draw(c):
        R(c, 10, 19, 21, 21, face)
        R(c, 10, 19, 21, 19, shade(face, 1.2))
        R(c, 11, 22, 12, 30, mid)
        R(c, 19, 22, 20, 30, mid)
        R(c, 15, 22, 16, 29, dark)  # the back leg
        R(c, 12, 26, 19, 26, dark)  # rung
    return draw


def crate():
    face, mid, dark = _wood("normal")

    def draw(c):
        R(c, 9, 15, 22, 30, mid)
        for y in (16, 21, 26):
            R(c, 10, y, 21, y + 3, face)
        R(c, 9, 15, 10, 30, dark)  # corner posts
        R(c, 21, 15, 22, 30, dark)
        c.line([(11 / 32, 29 / 32), (20 / 32, 16 / 32)], dark, 1.5 / 32)  # the brace
        for x, y in ((9, 16), (22, 16), (9, 29), (22, 29)):
            P(c, x, y, IRON)
    return draw


def wall_shelf():
    face, mid, dark = _wood("normal")

    def draw(c):
        R(c, 8, 14, 23, 15, face)
        R(c, 8, 16, 23, 16, dark)
        for x in (10, 20):  # brackets
            POLY(c, [(x, 17), (x + 2, 17), (x + 1, 21)], dark)
        R(c, 9, 7, 11, 13, hexc("#a8302a"))  # books
        R(c, 12, 8, 13, 13, hexc("#3a5a8a"))
        R(c, 14, 9, 15, 13, hexc("#4a7a3a"))
        R(c, 18, 9, 21, 13, hexc("#9a8a78"))  # a jar
        R(c, 18, 8, 21, 8, hexc("#6a4a2a"))
        R(c, 19, 11, 20, 12, hexc("#c8b88a"))
    return draw


def plain_table():
    face, mid, dark = _wood("normal")

    def draw(c):
        R(c, 2, 16, 29, 18, face)
        R(c, 2, 16, 29, 16, shade(face, 1.2))
        R(c, 3, 19, 28, 20, dark)  # apron
        for x in (4, 26):
            R(c, x, 21, x + 1, 30, mid)
        R(c, 12, 13, 15, 15, hexc("#d8d0c0"))  # a cup
        R(c, 16, 14, 16, 14, hexc("#d8d0c0"))
    return draw


def oak_chair():
    face, mid, dark = _wood("oak")

    def draw(c):
        R(c, 9, 5, 11, 30, mid)  # back post and leg
        R(c, 11, 7, 12, 17, dark)
        for y in (8, 11, 14):  # back slats
            R(c, 9, y, 12, y, face)
        R(c, 9, 18, 22, 20, face)
        R(c, 9, 18, 22, 18, shade(face, 1.2))
        R(c, 20, 21, 21, 30, mid)
        R(c, 12, 26, 20, 26, dark)
        R(c, 9, 4, 12, 5, shade(face, 1.1))  # the top rail
    return draw


def _books(c, x0, x1, y, h, rng):
    cols = ["#a8302a", "#3a5a8a", "#4a7a3a", "#c8a040", "#6a3a6a", "#2a6a6a", "#8a5a32"]
    x = x0
    while x <= x1:
        w = rng.choice((1, 2, 2))
        hh = h - rng.choice((0, 0, 1, 2))
        R(c, x, y + h - hh, min(x + w - 1, x1), y + h - 1, hexc(rng.choice(cols)))
        x += w + (1 if rng.random() < 0.2 else 0)


def oak_bookshelf():
    face, mid, dark = _wood("oak")

    def draw(c):
        rng = random.Random("oak_bookshelf")
        R(c, 3, 3, 28, 30, mid)
        R(c, 5, 5, 26, 28, dark)
        R(c, 2, 2, 29, 3, face)
        for y in (11, 19, 27):
            R(c, 5, y, 26, y + 1, face)
        for y in (5, 13, 21):
            _books(c, 6, 25, y, 6, rng)
    return draw


def oak_door():
    face, mid, dark = _wood("oak")

    def draw(c):
        R(c, 5, 3, 26, 31, hexc("#6a6058"))  # stone frame
        POLY(c, [(5, 6), (10, 1), (21, 1), (26, 6)], hexc("#6a6058"))
        R(c, 7, 5, 24, 31, mid)
        POLY(c, [(7, 6), (11, 3), (20, 3), (24, 6)], mid)
        for x in (11, 15, 19):  # boards
            R(c, x, 4, x, 31, dark)
        for y in (9, 24):  # iron straps
            R(c, 7, y, 24, y + 1, IRON)
        R(c, 21, 16, 22, 17, GOLD)  # handle
        R(c, 7, 5, 7, 31, shade(face, 1.1))
    return draw


def _stone_wall(c, x0, y0, x1, y1, rng, col="#7a746c"):
    base = hexc(col)
    R(c, x0, y0, x1, y1, shade(base, 0.6))
    for row, y in enumerate(range(y0, y1 + 1, 3)):
        off = 2 * (row % 2)
        for x in range(x0 - off, x1 + 1, 5):
            R(c, max(x, x0), y, min(x + 3, x1), min(y + 1, y1), shade(base, rng.choice((0.9, 1.0, 1.1))))


def _fire(c, cx, base, w):
    R(c, cx - w, base - 1, cx + w, base, hexc("#5a1e0e"))
    POLY(c, [(cx - w, base - 1), (cx - w + 2, base - 7), (cx, base - 4), (cx + 2, base - 9), (cx + w - 1, base - 3), (cx + w, base - 1)], hexc("#e2512b"))
    POLY(c, [(cx - w + 2, base - 1), (cx - 1, base - 5), (cx + 1, base - 6), (cx + w - 2, base - 1)], hexc("#f59a2f"))
    R(c, cx - 1, base - 3, cx + 1, base - 1, hexc("#ffe27a"))


def stone_hearth():
    def draw(c):
        rng = random.Random("stone_hearth")
        _stone_wall(c, 3, 8, 28, 30, rng)
        R(c, 2, 7, 29, 9, hexc("#6b4426"))  # mantel
        R(c, 2, 7, 29, 7, hexc("#8a5a32"))
        R(c, 9, 17, 22, 30, hexc("#1a0e08"))
        POLY(c, [(9, 17), (15.5, 13), (22, 17)], hexc("#1a0e08"))
        _fire(c, 15, 29, 5)
        R(c, 6, 4, 7, 6, hexc("#d8c890"))  # candle
        P(c, 6, 3, hexc("#ffd27a"))
    return draw


def red_rug():
    red = hexc("#a8302a")

    def draw(c):
        R(c, 2, 28, 29, 30, red)
        R(c, 2, 28, 29, 28, shade(red, 1.25))
        for x in range(4, 28, 4):
            P(c, x, 29, GOLD)
        for x in (1, 30):  # fringe
            R(c, x, 28, x, 30, hexc("#e8d8b4"))
    return draw


# Ribbon boards: where the UI hangs a ribbon, in sprite pixels (the centre of each peg). RIBBON_PEGS is reported to the UI.
RIBBON_PEGS = {"ribbon_board": [(9, 6), (16, 6), (23, 6)],
               "grand_ribbon_board": [(7, 5), (16, 5), (25, 5), (7, 14), (16, 14), (25, 14)]}


def _board(c, x0, y0, x1, y1, wood, felt, pegs):
    face, mid, dark = _wood(wood)
    R(c, x0, y0, x1, y1, mid)
    R(c, x0, y0, x1, y0, shade(face, 1.1))
    R(c, x0 + 2, y0 + 2, x1 - 2, y1 - 2, hexc(felt))
    R(c, x0 + 2, y0 + 2, x1 - 2, y0 + 2, shade(hexc(felt), 0.75))
    for px, py in pegs:
        R(c, px - 1, py - 1, px, py, shade(GOLD, 0.8))
        P(c, px - 1, py - 1, GOLD_LT)


def ribbon_board():
    def draw(c):
        _board(c, 3, 2, 28, 18, "oak", "#2e4a3a", RIBBON_PEGS["ribbon_board"])
    return draw


def grand_ribbon_board():
    def draw(c):
        _board(c, 1, 1, 30, 25, "yew", "#5a1e2a", RIBBON_PEGS["grand_ribbon_board"])
        R(c, 13, 0, 18, 1, GOLD)  # a gold crest on top
        P(c, 15, 0, GOLD_LT)
    return draw


def window():
    face, mid, dark = _wood("oak")
    sky = hexc("#8ab4dc")

    def draw(c):
        R(c, 6, 2, 25, 20, mid)
        R(c, 8, 4, 23, 18, sky)
        R(c, 8, 13, 23, 18, hexc("#6a9a5a"))  # hills outside
        R(c, 8, 12, 14, 12, hexc("#6a9a5a"))
        DISC(c, 19, 7, 1.5, hexc("#fff0c4"))
        R(c, 15, 4, 16, 18, mid)
        R(c, 8, 10, 23, 11, mid)
        R(c, 4, 20, 27, 22, face)  # sill
        R(c, 4, 22, 27, 22, dark)
    return draw


def potted_fern():
    pot = hexc("#a8503a")
    leaf = hexc("#4e8a3e")

    def draw(c):
        for (x0, y0), (x1, y1) in (((16, 21), (9, 12)), ((16, 21), (22, 11)), ((16, 21), (16, 8)), ((16, 21), (11, 17)), ((16, 21), (21, 16))):
            c.line([(x0 / 32, y0 / 32), (x1 / 32, y1 / 32)], leaf, 2 / 32)
            DISC(c, x1, y1, 1.5, shade(leaf, 1.2))
        POLY(c, [(10, 21), (22, 21), (20, 30), (12, 30)], pot)
        R(c, 9, 20, 23, 22, shade(pot, 1.2))
        R(c, 12, 29, 20, 30, shade(pot, 0.7))
    return draw


def trapdoor():
    face, mid, dark = _wood("willow")

    def draw(c):
        R(c, 4, 4, 27, 31, hexc("#4a3a2a"))  # frame
        R(c, 6, 6, 25, 31, mid)
        for y in range(9, 31, 5):  # boards across
            R(c, 6, y, 25, y, dark)
        for x in (8, 22):  # iron straps
            R(c, x, 6, x + 1, 31, IRON)
        DISC(c, 15.5, 19, 3, IRON)  # ring pull
        DISC(c, 15.5, 19, 2, mid)
        R(c, 15, 15, 16, 16, IRON)
    return draw


def hill_painting():
    def draw(c):
        R(c, 4, 3, 27, 19, GOLD_DK)
        R(c, 4, 3, 27, 3, GOLD)
        R(c, 6, 5, 25, 17, hexc("#9ac4e8"))
        POLY(c, [(6, 14), (11, 9), (16, 13), (21, 8), (25, 12), (25, 17), (6, 17)], hexc("#5a8a3a"))
        POLY(c, [(6, 17), (6, 15), (14, 13), (25, 16), (25, 17)], hexc("#7aa84a"))
        DISC(c, 10, 7, 1.5, hexc("#fff0c4"))
        R(c, 14, 1, 17, 2, GOLD_DK)  # hook
    return draw


def willow_chest():
    face, mid, dark = _wood("willow")

    def draw(c):
        R(c, 8, 19, 23, 30, mid)
        POLY(c, [(8, 19), (9, 15), (12, 14), (19, 14), (22, 15), (23, 19)], face)  # domed lid
        R(c, 8, 19, 23, 19, dark)
        for x in (10, 20):
            R(c, x, 14, x + 1, 30, IRON)
        R(c, 15, 18, 16, 21, GOLD)  # lock
    return draw


def armchair():
    cloth = hexc("#7a3a4a")

    def draw(c):
        R(c, 8, 6, 12, 26, cloth)  # back
        R(c, 8, 6, 12, 6, shade(cloth, 1.3))
        R(c, 9, 19, 23, 24, shade(cloth, 1.1))  # seat cushion
        R(c, 18, 15, 23, 24, cloth)  # arm
        R(c, 18, 15, 23, 15, shade(cloth, 1.3))
        R(c, 8, 25, 23, 26, shade(cloth, 0.7))
        R(c, 9, 27, 10, 30, hexc("#5a3b1f"))
        R(c, 21, 27, 22, 30, hexc("#5a3b1f"))
    return draw


def four_poster_bed():
    face, mid, dark = _wood("maple")
    sheet, blanket = hexc("#efe8da"), hexc("#3a5a8a")

    def draw(c):
        R(c, 1, 2, 30, 4, hexc("#8a2a3a"))  # canopy
        R(c, 1, 5, 30, 5, shade(hexc("#8a2a3a"), 0.7))
        for x in (2, 4, 6, 8):  # its curtain fold at the head end
            R(c, x, 6, x, 6 + (x % 4) + 2, hexc("#8a2a3a"))
        R(c, 1, 2, 2, 30, mid)  # posts
        R(c, 29, 2, 30, 30, mid)
        R(c, 3, 13, 5, 23, face)  # headboard
        R(c, 3, 19, 28, 21, sheet)  # mattress
        R(c, 4, 17, 9, 19, hexc("#ffffff"))  # pillow
        R(c, 10, 18, 28, 22, blanket)
        R(c, 10, 18, 28, 18, shade(blanket, 1.3))
        R(c, 3, 23, 28, 25, face)  # bed frame
        R(c, 3, 25, 28, 25, dark)
        R(c, 0, 1, 2, 2, GOLD)
        R(c, 29, 1, 31, 2, GOLD)
    return draw


def staircase():
    face, mid, dark = _wood("maple")

    def draw(c):
        R(c, 2, 2, 29, 31, hexc("#2a1e16"))  # the stairwell behind
        for k in range(7):  # steps rising to the right
            x, y = 3 + k * 4, 27 - k * 4
            R(c, x, y, 29, y + 3, mid)
            R(c, x, y, 29, y, face)
            R(c, x, y + 3, 29, y + 3, dark)
        for k in range(7):  # banister spindles
            x = 4 + k * 4
            R(c, x, 20 - k * 4, x, 27 - k * 4, dark)
        c.line([(3 / 32, 19 / 32), (29 / 32, -5 / 32)], hexc("#5a3b1f"), 2 / 32)  # the handrail
        R(c, 2, 18, 4, 31, dark)  # newel post
        R(c, 2, 17, 4, 17, GOLD)
    return draw


def grand_bookcase():
    face, mid, dark = _wood("maple")

    def draw(c):
        rng = random.Random("grand_bookcase")
        R(c, 1, 2, 30, 30, mid)
        R(c, 0, 1, 31, 3, face)
        R(c, 15, 4, 16, 28, mid)  # the middle upright
        for x0, x1 in ((3, 14), (17, 28)):
            R(c, x0, 4, x1, 28, dark)
            for y in (10, 17, 24):
                R(c, x0, y, x1, y, face)
            for y in (4, 11, 18):
                _books(c, x0, x1, y, 6, rng)
            _books(c, x0, x1, 25, 3, rng)
        R(c, 0, 29, 31, 30, face)
        R(c, 14, 0, 17, 0, GOLD)
    return draw


def chandelier():
    def draw(c):
        R(c, 15, 0, 16, 7, hexc("#3a3028"))  # chain
        R(c, 6, 13, 25, 15, GOLD)
        R(c, 6, 13, 25, 13, GOLD_LT)
        R(c, 13, 8, 18, 13, GOLD_DK)  # the hub
        POLY(c, [(13, 15), (18, 15), (15.5, 19)], GOLD_DK)
        for x in (6, 11, 20, 25):  # arms and candles
            R(c, x, 10, x + 1, 12, hexc("#efe8da"))
            P(c, x, 8, hexc("#ffd27a"))
            P(c, x + 1, 9, hexc("#ff9a2a"))
        for x in (9, 15, 22):  # glass drops
            P(c, x, 17, hexc("#bfe0ec"))
    return draw


def armour_stand():
    steel = hexc("#b8c4d0")

    def draw(c):
        R(c, 15, 6, 16, 28, hexc("#5a3b1f"))  # post
        R(c, 10, 28, 21, 30, hexc("#5a3b1f"))  # foot
        POLY(c, [(12, 4), (15, 1), (19, 4), (19, 8), (12, 8)], steel)  # helmet
        R(c, 13, 5, 18, 5, DARK)
        R(c, 10, 9, 21, 19, steel)  # breastplate
        R(c, 10, 9, 21, 9, shade(steel, 1.3))
        R(c, 9, 9, 10, 13, shade(steel, 0.8))  # pauldrons
        R(c, 21, 9, 22, 13, shade(steel, 0.8))
        R(c, 15, 11, 16, 17, shade(steel, 0.75))
        R(c, 11, 20, 20, 23, shade(steel, 0.85))  # tassets
    return draw


def great_hearth():
    def draw(c):
        rng = random.Random("great_hearth")
        _stone_wall(c, 2, 4, 29, 30, rng, "#8a8278")
        R(c, 0, 3, 31, 6, hexc("#5a3b1f"))  # mantel
        R(c, 0, 3, 31, 3, hexc("#8a5a32"))
        R(c, 7, 13, 24, 30, hexc("#1a0e08"))
        POLY(c, [(7, 13), (15.5, 9), (24, 13)], hexc("#1a0e08"))
        R(c, 9, 27, 22, 28, hexc("#3a2a1a"))  # logs
        _fire(c, 15, 28, 7)
        for x in (4, 26):  # candlesticks
            R(c, x, 0, x + 1, 2, hexc("#efe8da"))
        R(c, 13, 1, 18, 2, GOLD)  # a gold plate on the mantel
    return draw


def ironwood_throne():
    face, mid, dark = _wood("ironwood")
    cush = hexc("#8a2a3a")

    def draw(c):
        R(c, 9, 2, 13, 30, mid)  # high back
        POLY(c, [(9, 2), (11, 0), (13, 2)], GOLD)
        R(c, 10, 5, 12, 18, cush)
        R(c, 9, 19, 22, 22, face)  # seat
        R(c, 10, 18, 21, 19, cush)
        R(c, 19, 14, 22, 15, face)  # arm
        R(c, 20, 16, 21, 18, mid)
        R(c, 20, 23, 21, 30, mid)
        R(c, 9, 29, 22, 30, dark)
        P(c, 22, 14, GOLD)
    return draw


def elder_wardrobe():
    face, mid, dark = _wood("elderwood")

    def draw(c):
        R(c, 4, 3, 27, 29, mid)
        R(c, 3, 1, 28, 3, face)  # cornice
        R(c, 6, 5, 15, 27, shade(mid, 1.1))  # two doors
        R(c, 16, 5, 25, 27, shade(mid, 1.1))
        R(c, 8, 7, 13, 25, mid)
        R(c, 18, 7, 23, 25, mid)
        R(c, 14, 15, 14, 17, GOLD)
        R(c, 17, 15, 17, 17, GOLD)
        R(c, 5, 30, 6, 30, dark)  # feet
        R(c, 25, 30, 26, 30, dark)
        R(c, 4, 28, 27, 29, dark)
    return draw


def golden_statue():
    def draw(c):
        R(c, 10, 25, 21, 30, hexc("#8a8278"))  # plinth
        R(c, 9, 24, 22, 25, hexc("#a8a094"))
        DISC(c, 15.5, 5, 2.5, GOLD)  # a figure with a raised arm
        POLY(c, [(13, 8), (18, 8), (19, 18), (12, 18)], GOLD)
        R(c, 13, 18, 14, 23, GOLD_DK)
        R(c, 17, 18, 18, 23, GOLD_DK)
        c.line([(18 / 32, 9 / 32), (21 / 32, 3 / 32)], GOLD, 1.5 / 32)
        R(c, 11, 9, 12, 15, GOLD_DK)
        R(c, 14, 9, 14, 16, GOLD_LT)
        P(c, 21, 2, GOLD_LT)
    return draw


FURNITURE = {
    "wooden_stool": wooden_stool, "crate": crate, "wall_shelf": wall_shelf, "plain_table": plain_table,
    "oak_chair": oak_chair, "oak_bookshelf": oak_bookshelf, "oak_door": oak_door, "stone_hearth": stone_hearth,
    "red_rug": red_rug, "ribbon_board": ribbon_board, "window": window, "potted_fern": potted_fern,
    "trapdoor": trapdoor, "hill_painting": hill_painting, "willow_chest": willow_chest, "armchair": armchair,
    "four_poster_bed": four_poster_bed, "staircase": staircase, "grand_bookcase": grand_bookcase,
    "grand_ribbon_board": grand_ribbon_board, "chandelier": chandelier, "armour_stand": armour_stand,
    "great_hearth": great_hearth, "ironwood_throne": ironwood_throne, "elder_wardrobe": elder_wardrobe,
    "golden_statue": golden_statue,
}

MATERIALS = {
    "plank": plank("normal"), **{"plank_" + w: plank(w) for w in WOODS if w != "normal"},
    "nails_copper": nails("copper"), "nails_bronze": nails("bronze"), "nails_iron": nails("iron"), "nails_steel": nails("steel"),
    "brick": brick(), "window_pane": window_pane(),
}

# Construction's recipes (ContentDb.BuildRows): build_<id> makes <id>.
BUILD_IDS = list(MATERIALS) + list(FURNITURE)

# Furniture widths in grid cells (ContentDb.BuildRows) and wall pieces: only for the preview (house.py).
_WIDTH = {"plain_table": 2, "oak_bookshelf": 2, "oak_door": 2, "stone_hearth": 2, "red_rug": 3, "ribbon_board": 2,
          "window": 2, "trapdoor": 2, "hill_painting": 2, "four_poster_bed": 3, "staircase": 2, "grand_bookcase": 3,
          "grand_ribbon_board": 3, "chandelier": 2, "great_hearth": 3, "elder_wardrobe": 2}
_WALL = {"wall_shelf", "ribbon_board", "window", "hill_painting", "chandelier", "grand_ribbon_board"}


# ---------------------------------------------------------------- rooms (Art/Home)

RW, RH = 272, 208  # 17 columns and 13 rows of 16 (Home.Columns, Home.Rows)
WALL_H = 95  # the wall's last row (Home.WallRows = 6 rows); the floor (7 rows) starts under it


def _floorboards(d, rng, cols, y0=WALL_H + 1):
    d.rectangle([0, y0, RW, RH], fill=hexc(cols[0]))
    for y in range(y0, RH, 3):
        d.line([0, y + 2, RW, y + 2], fill=hexc(cols[1]))
        off = rng.randint(0, 30)
        for x in range(-off, RW, 34):
            d.line([x, y, x, y + 1], fill=hexc(cols[1]))
    d.line([0, y0, RW, y0], fill=hexc(cols[2]))


def _skirting(d, col):
    d.rectangle([0, WALL_H - 2, RW, WALL_H], fill=hexc(col))
    d.line([0, WALL_H - 2, RW, WALL_H - 2], fill=shade(hexc(col), 1.3))


def floor_shade(img, y0=0):
    """The floor (from y0 down) is darker where it meets the wall, so it reads as lying flat."""
    o = Image.new("RGBA", img.size)
    d = ImageDraw.Draw(o)
    for i, a in enumerate((110, 80, 60, 45, 32, 22, 14, 8)):
        d.line([0, y0 + i, RW, y0 + i], fill=(10, 6, 4, a))
    return Image.alpha_composite(img, o)


def room_hall(rng):
    """Upright wooden planks, a beam along the top."""
    img = Image.new("RGBA", (RW, RH))
    d = ImageDraw.Draw(img)
    cols = ["#4a3424", "#46311f", "#4e3626"]
    for i, x in enumerate(range(0, RW, 8)):
        c = hexc(cols[i % 3])
        d.rectangle([x, 0, x + 6, WALL_H], fill=c)
        d.line([x + 7, 0, x + 7, WALL_H], fill=hexc("#2a1c12"))
        for _ in range(3):
            gx, gy = x + rng.randint(1, 5), rng.randint(3, WALL_H - 8)
            d.line([gx, gy, gx, gy + rng.randint(3, 6)], fill=shade(c, 0.85))
    d.rectangle([0, 0, RW, 2], fill=hexc("#3a281a"))
    d.line([0, 3, RW, 3], fill=hexc("#221810"))
    _skirting(d, "#3a281a")
    _floorboards(d, rng, ("#5a4030", "#3e2c20", "#1e140c"))
    return img


def room_workshop(rng):
    """Rough horizontal boards of uneven widths, a few knots and patches, a rail of pegs."""
    img = Image.new("RGBA", (RW, RH))
    d = ImageDraw.Draw(img)
    y = 0
    while y < WALL_H - 2:
        h = rng.choice((4, 5, 6))
        c = hexc(rng.choice(["#4a3e30", "#443828", "#504232", "#3e3428"]))
        d.rectangle([0, y, RW, y + h - 1], fill=c)
        d.line([0, y + h - 1, RW, y + h - 1], fill=hexc("#221a12"))
        x = rng.randint(0, 40)
        while x < RW:  # butt joints and knots
            d.line([x, y, x, y + h - 2], fill=hexc("#2a2016"))
            if rng.random() < 0.5:
                d.point((x + rng.randint(4, 30), y + h // 2), fill=shade(c, 0.7))
            x += rng.randint(40, 90)
        y += h
    _skirting(d, "#2e261c")
    _floorboards(d, rng, ("#4e4232", "#342c20", "#1a140c"))
    return img


def room_cellar(rng):
    """Rough stone blocks, damp and dark, a flagstone floor."""
    img = Image.new("RGBA", (RW, RH))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, RW, WALL_H], fill=hexc("#1c1a1c"))
    for row, y in enumerate(range(0, WALL_H - 2, 6)):
        off = 7 * (row % 2)
        for x in range(-off, RW, 14):
            c = hexc(rng.choice(["#36343a", "#3a383c", "#323034", "#3e3a3c"]))
            d.rectangle([x, y, x + 12, y + 4], fill=c)
            d.line([x, y, x + 11, y], fill=shade(c, 1.15))
            if rng.random() < 0.15:
                d.point((x + rng.randint(2, 10), y + 3), fill=hexc("#2e4a34"))  # moss
    d.rectangle([0, WALL_H - 1, RW, WALL_H], fill=hexc("#262428"))
    d.rectangle([0, WALL_H + 1, RW, RH], fill=hexc("#38363a"))
    for y in range(WALL_H + 1, RH, 4):
        off = rng.randint(0, 16)
        d.line([0, y + 3, RW, y + 3], fill=hexc("#222024"))
        for x in range(-off, RW, 18):
            d.line([x, y, x, y + 2], fill=hexc("#222024"))
    d.line([0, WALL_H + 1, RW, WALL_H + 1], fill=hexc("#141214"))
    return img


def room_upstairs(rng):
    """Papered wall (soft stripes and a small motif), a dado rail, polished boards."""
    img = Image.new("RGBA", (RW, RH))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, RW, WALL_H], fill=hexc("#3e3446"))
    for x in range(0, RW, 8):
        d.line([x, 0, x, WALL_H], fill=hexc("#463c4e"))
        d.line([x + 1, 0, x + 1, WALL_H], fill=hexc("#463c4e"))
    for row, y in enumerate(range(5, WALL_H - 10, 8)):
        for x in range(4 + 4 * (row % 2), RW, 8):
            d.point((x, y), fill=hexc("#6a5a5a"))
            d.point((x - 1, y + 1), fill=hexc("#5a4a50"))
            d.point((x + 1, y + 1), fill=hexc("#5a4a50"))
    d.rectangle([0, WALL_H - 10, RW, WALL_H - 9], fill=hexc("#4a3424"))  # dado rail
    d.rectangle([0, WALL_H - 8, RW, WALL_H - 3], fill=hexc("#352c3a"))
    _skirting(d, "#4a3424")
    _floorboards(d, rng, ("#6a4a30", "#4a3220", "#24180e"))
    return img


# ---------------------------------------------------------------- the Abandoned Shack (Shack.cs)
# Where Construction is learned. Its four repairs are one-time recipes (sprites in Art/Nodes, drawn on the sawhorse in
# the work scene); the shack's room backdrop shows them: Art/Home/room_shack_<repairs done> (0..3), the Hall after.

def repair_floor():
    """New floorboards and a few nails."""
    face, mid, dark = _wood("normal")

    def draw(c):
        for i, y in enumerate((14, 19, 24)):
            R(c, 4 + i * 2, y, 27 - i, y + 3, face if i % 2 == 0 else mid)
            R(c, 4 + i * 2, y + 3, 27 - i, y + 3, dark)
        for x, y in ((9, 9), (13, 7), (17, 9)):
            R(c, x, y, x, y + 4, IRON)
            R(c, x - 1, y, x + 1, y, shade(IRON, 1.4))
    return draw


def repair_walls():
    """A wall patch: two fresh upright planks nailed across an old dark gap."""
    face, mid, dark = _wood("normal")

    def draw(c):
        R(c, 6, 4, 25, 29, hexc("#3a281a"))
        R(c, 13, 8, 18, 25, hexc("#1a2438"))  # the gap onto the night
        R(c, 11, 6, 15, 28, face)
        R(c, 16, 6, 20, 28, mid)
        R(c, 15, 6, 15, 28, dark)
        for y in (9, 24):
            P(c, 13, y, IRON)
            P(c, 18, y, IRON)
    return draw


def repair_roof():
    """A stack of roof shingles."""
    sh, shd = hexc("#7a5a44"), hexc("#4e3626")

    def draw(c):
        for i, y in enumerate((22, 17, 12, 7)):
            x = 5 + (i % 2) * 2
            POLY(c, [(x, y + 5), (x + 20, y + 5), (x + 22, y), (x + 2, y)], sh if i % 2 == 0 else shade(sh, 0.88))
            R(c, x, y + 5, x + 20, y + 5, shd)
            for k in range(x + 5, x + 20, 5):
                P(c, k, y + 3, shd)
    return draw


def repair_door():
    """A new plank door on iron hinges."""
    face, mid, dark = _wood("normal")

    def draw(c):
        R(c, 9, 3, 22, 29, mid)
        for x in (12, 16, 19):
            R(c, x, 3, x, 29, dark)
        R(c, 9, 3, 22, 4, face)
        for y in (8, 23):
            R(c, 7, y, 15, y + 1, IRON)
        P(c, 20, 16, GOLD)
    return draw


REPAIRS = {"repair_floor": repair_floor, "repair_walls": repair_walls, "repair_roof": repair_roof, "repair_door": repair_door}


def room_shack(repairs):
    """The Hall's planks in ruins: holes in the floor (fixed by repair 1), gaps onto the night in the walls (2), a hole in
    the roof with moonlight falling in (3), cobwebs, dirt, and an empty doorway at the right end (the door, repair 4)."""
    rng = random.Random("shack")
    img = room_hall(random.Random("room_hall"))
    d = ImageDraw.Draw(img)
    night, star = hexc("#1a2438"), hexc("#c8d4f0")
    for _ in range(1300):  # grime
        x, y = rng.randrange(RW), rng.randrange(WALL_H)
        d.point((x, y), fill=shade(img.getpixel((x, y)), 0.75))
    gaps = ((40, 14, 70), (48, 28, 60), (136, 8, 46), (184, 34, 80), (192, 18, 66), (16, 40, 74))
    for x, top, bot in gaps:
        if repairs < 2:
            d.rectangle([x, top, x + 6, bot], fill=night)
            d.polygon([(x, bot), (x + 6, bot), (x + 3, bot + 5)], fill=night)
            d.polygon([(x, top), (x + 6, top), (x + 4, top - 4)], fill=night)
            for _ in range(4):
                d.point((x + rng.randint(1, 5), rng.randint(top + 1, bot - 1)), fill=star)
        else:
            d.rectangle([x, 4, x + 6, WALL_H - 3], fill=hexc("#6a4a30"))  # fresh planks, paler than the old
            d.line([x + 7, 4, x + 7, WALL_H - 3], fill=hexc("#2a1c12"))
            for y in (7, 48, WALL_H - 6):
                d.point((x + 3, y), fill=IRON)
    if repairs < 2:
        d.line([(154, 12), (170, 72)], fill=hexc("#2a1c12"), width=7)  # a plank hanging loose
        d.line([(155, 12), (171, 72)], fill=hexc("#4e3626"), width=5)
    if repairs < 3:
        d.polygon([(92, 0), (124, 0), (118, 7), (111, 4), (104, 9), (97, 5)], fill=night)
        for x, y in ((99, 2), (108, 1), (117, 3)):
            d.point((x, y), fill=star)
        shaft = Image.new("RGBA", (RW, RH))
        ImageDraw.Draw(shaft).polygon([(94, 0), (122, 0), (166, RH - 20), (96, RH - 20)], fill=(200, 215, 255, 34))
        ImageDraw.Draw(shaft).ellipse([96, RH - 32, 166, RH - 8], fill=(200, 215, 255, 26))
        img.alpha_composite(shaft)
    d = ImageDraw.Draw(img)
    web = Image.new("RGBA", (RW, RH))
    wd = ImageDraw.Draw(web)
    for cx, sx in ((0, 1), (RW - 1, -1)):
        for i in range(0, 26, 5):
            wd.line([(cx, 4 + i), (cx + sx * (26 - i), 4)], fill=(200, 200, 210, 90))
        wd.line([(cx, 4), (cx + sx * 22, 26)], fill=(200, 200, 210, 90))
    img.alpha_composite(web)
    d = ImageDraw.Draw(img)
    for x, y, w, h in ((58, 120, 30, 11), (182, 150, 24, 14), (112, 180, 34, 11), (228, 114, 18, 8)):  # holes in the floor
        if repairs < 1:
            d.rectangle([x, y, x + w, y + h], fill=hexc("#0e0a06"))
            d.line([x, y, x + w, y], fill=hexc("#241810"))
            for k in range(0, w, 5):  # splintered ends
                d.line([x + k, y + h, x + k + 1, y + h - rng.randint(1, 4)], fill=hexc("#5a4030"))
            d.line([(x - 5, y + h + 2), (x + w // 2, y + 3)], fill=hexc("#2a1c12"), width=4)
            d.line([(x - 5, y + h + 1), (x + w // 2, y + 2)], fill=hexc("#6a4a32"), width=2)
        else:
            d.rectangle([x, y, x + w, y + h], fill=hexc("#7a5a3a"))  # new boards
            for yy in range(y + 2, y + h + 1, 3):
                d.line([x, yy, x + w, yy], fill=hexc("#5a4030"))
            for xx in (x + 2, x + w - 2):
                d.point((xx, y + 1), fill=IRON)
                d.point((xx, y + h - 1), fill=IRON)
    # the doorway at the right end: open onto the night until the door is hung (the Hall's own art after that)
    d.rectangle([232, 45, 259, WALL_H], fill=hexc("#2a1c12"))
    d.rectangle([235, 48, 256, WALL_H], fill=night)
    d.rectangle([235, WALL_H - 14, 256, WALL_H], fill=hexc("#1c2c22"))
    for _ in range(7):
        d.point((rng.randint(236, 255), rng.randint(49, 76)), fill=star)
    for _ in range(170):  # leaves and dirt on the floor
        x = rng.randrange(RW)
        d.line([x, rng.randint(WALL_H + 4, RH - 3)] * 2, fill=rng.choice([hexc("#6a5a3a"), hexc("#7a6a4a"), hexc("#5a6a2a"), hexc("#3e2c20")]))
    return img


ROOMS = {"room_hall": room_hall, "room_workshop": room_workshop, "room_cellar": room_cellar, "room_upstairs": room_upstairs}

# ---------------------------------------------------------------- decor (Art/Home/decor_<id>.png, Decor.cs)
# Bought with coins on the Home panel. A wall is 272x96 (the wall rows with the skirting), a floor 272x112 (the rows
# under it); the house draws them over the room's own. A floor's painter draws a strip of 8 rows under a dark line; the
# strip repeats down the floor.

DW_H, DF_H = WALL_H + 1, RH - WALL_H - 1
STRIP_H = 9


def _wall(fn):
    def make(rng):
        img = Image.new("RGBA", (RW, DW_H))
        d = ImageDraw.Draw(img)
        skirt = fn(d, rng)
        _skirting(d, skirt)
        return img
    return make


def _floor(fn, slide=True):
    """The strip repeated down the floor, slid sideways so the seams don't line up (not the ones that tile)."""
    def make(rng):
        img = Image.new("RGBA", (RW, DF_H))
        for y in range(0, DF_H, STRIP_H - 1):
            strip = Image.new("RGBA", (RW, STRIP_H))
            fn(ImageDraw.Draw(strip), rng)
            strip = strip.crop((0, 1, RW, STRIP_H))
            off = rng.randrange(0, 24, 6) if slide else 0
            img.paste(strip, (-off, y))
            img.paste(strip.crop((0, 0, off, STRIP_H - 1)), (RW - off, y))
        return floor_shade(img)
    return make


def _whitewash(d, rng):
    d.rectangle([0, 0, RW, WALL_H], fill=hexc("#cfc6b2"))
    for _ in range(260):  # brush streaks and plaster flecks
        x, y = rng.randint(0, RW), rng.randint(0, WALL_H - 3)
        d.line([x, y, x + rng.randint(2, 6), y], fill=hexc(rng.choice(["#c4baa4", "#d8d0be", "#bcb29c"])))
    d.rectangle([0, 0, RW, 2], fill=hexc("#5a4030"))
    return "#5a4030"


def _green_stripes(d, rng):
    d.rectangle([0, 0, RW, WALL_H], fill=hexc("#2e4a34"))
    for x in range(0, RW, 8):
        d.rectangle([x, 0, x + 2, WALL_H], fill=hexc("#3c5e42"))
        d.line([x + 5, 0, x + 5, WALL_H], fill=hexc("#284030"))
    d.rectangle([0, WALL_H - 10, RW, WALL_H - 9], fill=hexc("#5a4030"))  # dado rail
    d.rectangle([0, WALL_H - 8, RW, WALL_H - 3], fill=hexc("#243a2a"))
    return "#4a3424"


def _red_damask(d, rng):
    d.rectangle([0, 0, RW, WALL_H], fill=hexc("#5a1e22"))
    for row, y in enumerate(range(3, WALL_H - 6, 9)):
        for x in range(4 + 8 * (row % 2), RW, 16):  # a small diamond flower
            c = hexc("#7a3036")
            d.point((x, y - 2), fill=c); d.point((x, y + 2), fill=c)
            d.line([x - 2, y, x + 2, y], fill=c)
            d.point((x - 1, y - 1), fill=c); d.point((x + 1, y - 1), fill=c)
            d.point((x - 1, y + 1), fill=c); d.point((x + 1, y + 1), fill=c)
            d.point((x, y), fill=hexc("#b0704a"))
    d.rectangle([0, 0, RW, 1], fill=hexc("#c49a3a"))
    return "#3a1a14"


def _oak_panels(d, rng):
    d.rectangle([0, 0, RW, WALL_H], fill=hexc("#6a4a2a"))
    for x in range(0, RW, 16):  # framed panels, three rows
        for y0, y1 in ((3, 26), (30, 53), (57, WALL_H - 6)):
            d.rectangle([x + 2, y0, x + 13, y1], fill=hexc("#7a5632"))
            d.line([x + 2, y0, x + 13, y0], fill=hexc("#8e6a40"))
            d.line([x + 2, y0, x + 2, y1], fill=hexc("#8e6a40"))
            d.line([x + 13, y0, x + 13, y1], fill=hexc("#4a3018"))
            d.line([x + 2, y1, x + 13, y1], fill=hexc("#4a3018"))
    d.rectangle([0, 0, RW, 1], fill=hexc("#4a3018"))
    return "#4a3018"


def _marble_wall(d, rng):
    d.rectangle([0, 0, RW, WALL_H], fill=hexc("#d8d4cc"))
    for _ in range(40):  # grey veins
        x, y = rng.randint(0, RW), rng.randint(0, WALL_H - 4)
        for _ in range(rng.randint(4, 10)):
            d.point((x, y), fill=hexc(rng.choice(["#a8a4a0", "#b8b4ae"])))
            x += 1; y += rng.choice((-1, 0, 1))
    for y in range(0, WALL_H - 2, 12):  # big slabs
        d.line([0, y, RW, y], fill=hexc("#bcb8b0"))
        off = 24 if (y // 12) % 2 else 0
        for x in range(off, RW, 48):
            d.line([x, y, x, y + 11], fill=hexc("#bcb8b0"))
    return "#8a8680"


def _gilded(d, rng):
    d.rectangle([0, 0, RW, WALL_H], fill=hexc("#2a1e3a"))
    for x in range(0, RW, 16):  # gold pilasters and lozenges
        d.rectangle([x, 0, x + 1, WALL_H], fill=GOLD_DK)
        d.line([x, 0, x, WALL_H], fill=GOLD)
        cx = x + 8
        for cy in (16, 38, 60, 80):
            d.polygon([(cx, cy - 5), (cx + 4, cy), (cx, cy + 5), (cx - 4, cy)], fill=GOLD_DK)
            d.polygon([(cx, cy - 3), (cx + 2, cy), (cx, cy + 3), (cx - 2, cy)], fill=GOLD)
            d.point((cx, cy - 2), fill=GOLD_LT)
    d.rectangle([0, 0, RW, 2], fill=GOLD_DK)
    d.line([0, 1, RW, 1], fill=GOLD)
    d.rectangle([0, WALL_H - 6, RW, WALL_H - 5], fill=GOLD_DK)
    return "#9a7224"


def _flagstone(d, rng):
    d.rectangle([0, 0, RW, STRIP_H], fill=hexc("#5a5650"))
    for y in (0, 4):
        off = rng.randint(0, 10)
        d.line([0, y + 4, RW, y + 4], fill=hexc("#3a3632"))
        for x in range(-off, RW, rng.choice((11, 13))):
            d.line([x, y, x, y + 3], fill=hexc("#3a3632"))
            d.point((x + 3, y + 1), fill=hexc("#6a6660"))
    d.line([0, 0, RW, 0], fill=hexc("#24201c"))


def _checker(d, rng):
    for i, x in enumerate(range(0, RW, 4)):
        for j, y in enumerate(range(1, STRIP_H, 4)):
            d.rectangle([x, y, x + 3, y + 3], fill=hexc("#e4dccc" if (i + j) % 2 else "#2a2624"))
    d.line([0, 0, RW, 0], fill=hexc("#1a1612"))


def _parquet(d, rng):
    d.rectangle([0, 0, RW, STRIP_H], fill=hexc("#8a5a32"))
    for i, x in enumerate(range(0, RW, 6)):  # herringbone-ish blocks
        for j, y in enumerate(range(1, STRIP_H, 4)):
            c = "#9a6a3a" if (i + j) % 2 else "#7a4e2a"
            if (i + j) % 2:
                d.rectangle([x, y, x + 5, y + 1], fill=hexc(c))
            else:
                d.rectangle([x, y, x + 1, y + 3], fill=hexc(c))
    d.line([0, 0, RW, 0], fill=hexc("#2a180c"))


def _marble_floor(d, rng):
    d.rectangle([0, 0, RW, STRIP_H], fill=hexc("#e8e4dc"))
    for x in range(0, RW, 12):
        d.line([x, 1, x, STRIP_H], fill=hexc("#b8b4ac"))
    d.line([0, 5, RW, 5], fill=hexc("#b8b4ac"))
    for _ in range(30):
        x, y = rng.randint(0, RW), rng.randint(1, STRIP_H - 1)
        d.line([x, y, x + rng.randint(1, 3), y], fill=hexc("#c8c4bc"))
    d.line([0, 0, RW, 0], fill=hexc("#6a6660"))


def _royal_carpet(rng):
    """One carpet over the whole floor: deep blue, small gold flowers, a gold border."""
    img = Image.new("RGBA", (RW, DF_H), hexc("#1e2a6a"))
    d = ImageDraw.Draw(img)
    for y in range(0, DF_H, 8):
        for x in range(4 + 4 * (y // 8 % 2), RW, 8):
            d.point((x, y + 4), fill=hexc("#5a5a8a"))
            d.point((x, y + 3), fill=hexc("#2e3c86"))
            d.point((x, y + 5), fill=hexc("#2e3c86"))
    for i, col in ((4, GOLD_DK), (6, GOLD), (9, GOLD_DK)):
        d.rectangle([i, i, RW - 1 - i, DF_H - 1 - i], outline=col)
    return floor_shade(img)


DECOR = {
    "decor_wall_whitewash": _wall(_whitewash), "decor_wall_green_stripes": _wall(_green_stripes),
    "decor_wall_red_damask": _wall(_red_damask), "decor_wall_oak_panels": _wall(_oak_panels),
    "decor_wall_marble": _wall(_marble_wall), "decor_wall_gilded": _wall(_gilded),
    "decor_floor_flagstone": _floor(_flagstone), "decor_floor_checker": _floor(_checker, False),
    "decor_floor_parquet": _floor(_parquet, False), "decor_floor_marble": _floor(_marble_floor),
    "decor_floor_royal_carpet": _royal_carpet,
}


def rug_flat():
    """The red rug lying on the deep floor, 3 cells wide and 2 deep (its item sprite shows it side-on)."""
    r = Image.new("RGBA", (48, 32))
    d = ImageDraw.Draw(r)
    red, thread = hexc("#8a2822"), hexc("#e8d8b0")
    d.rectangle([1, 3, 46, 28], fill=hexc("#1c140e"))
    d.rectangle([2, 4, 45, 27], fill=red)
    for y in range(4, 28, 2):  # the fringe
        for x, col in ((0, hexc("#c8b890")), (1, thread), (46, thread), (47, hexc("#c8b890"))):
            d.point((x, y), fill=col)
    d.rectangle([4, 6, 43, 25], outline=GOLD_DK)
    d.rectangle([6, 8, 41, 23], fill=hexc("#a8342c"))
    for cx in (13, 24, 35):
        d.polygon([(cx, 11), (cx + 5, 15.5), (cx, 20), (cx - 5, 15.5)], fill=GOLD_DK)
        d.polygon([(cx, 13), (cx + 3, 15.5), (cx, 18), (cx - 3, 15.5)], fill=red)
        d.point((cx, 15), fill=GOLD)
        d.point((cx, 16), fill=GOLD)
    return r


def rooms():
    """Art/Home: room_<id>.png, the shack before each repair (room_shack_<n>, Shack.Stage), decor_<id>.png, rugs lying flat
    (flat_<item id>), then the house and its preview sheet (house.py)."""
    dest = os.path.join(ART, "Home")
    os.makedirs(dest, exist_ok=True)
    for k in range(4):
        floor_shade(room_shack(k), DW_H).save(os.path.join(dest, "room_shack_%d.png" % k))
    for rid, fn in ROOMS.items():
        floor_shade(fn(random.Random(rid)), DW_H).save(os.path.join(dest, rid + ".png"))
    for did, fn in DECOR.items():
        fn(random.Random(did)).save(os.path.join(dest, did + ".png"))
    rug_flat().save(os.path.join(dest, "flat_red_rug.png"))
    from . import house
    house.build(dest)
