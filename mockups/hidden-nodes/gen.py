"""Placeholder sprites for the hidden-node ideas (the real ones go through Tools/ArtGen)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Tools', 'ArtGen'))
from art.core import hexc, shade, render, STYLES

SH = (0, 0, 0, 70)


def wild_hive(c):  # a hollow trunk with golden comb showing, bees round it
    bark, comb = hexc("#6e4a2c"), hexc("#f0b030")
    c.ellipse(0.16, 0.86, 0.84, 0.97, SH)
    c.poly([(0.24, 0.92), (0.30, 0.10), (0.42, 0.04), (0.64, 0.08), (0.72, 0.20), (0.76, 0.92)], bark)
    c.poly([(0.60, 0.08), (0.72, 0.20), (0.76, 0.92), (0.62, 0.92)], shade(bark, 0.65))
    c.line([(0.34, 0.16), (0.32, 0.84)], shade(bark, 1.2), 0.03)
    c.ellipse(0.36, 0.26, 0.66, 0.72, hexc("#2a180c"))
    c.ellipse(0.40, 0.32, 0.63, 0.68, shade(comb, 0.8))
    for x, y in ((0.46, 0.40), (0.56, 0.40), (0.51, 0.49), (0.46, 0.58), (0.57, 0.58)):
        c.circle(x, y, 0.035, comb)
    c.line([(0.52, 0.66), (0.52, 0.80)], hexc("#ffd35a"), 0.05)  # honey running down
    c.circle(0.52, 0.82, 0.035, hexc("#ffd35a"))
    c.poly([(0.72, 0.24), (0.92, 0.12), (0.88, 0.30)], hexc("#5c9a3c"))  # a leafy twig
    for x, y in ((0.12, 0.30), (0.88, 0.50), (0.14, 0.62), (0.22, 0.06)):
        c.ellipse(x - 0.05, y - 0.035, x + 0.05, y + 0.035, hexc("#f4c430"))
        c.rect(x - 0.012, y - 0.03, x + 0.018, y + 0.03, hexc("#2a1c10"))
        c.ellipse(x - 0.03, y - 0.08, x + 0.03, y - 0.02, hexc("#e8f4ff"))


def cold_forge(c):  # a dwarven forge cut into the rock, its fire still lit
    rock = hexc("#6a6e78")
    c.ellipse(0.04, 0.84, 0.96, 0.98, SH)
    c.poly([(0.05, 0.92), (0.08, 0.40), (0.24, 0.14), (0.50, 0.05), (0.76, 0.14), (0.92, 0.40), (0.95, 0.92)], shade(rock, 0.75))
    c.poly([(0.10, 0.90), (0.14, 0.42), (0.28, 0.20), (0.50, 0.11), (0.60, 0.13), (0.50, 0.90)], rock)
    c.ellipse(0.24, 0.30, 0.76, 0.84, hexc("#1a1210"))
    c.rect(0.24, 0.57, 0.76, 0.90, hexc("#1a1210"))
    c.poly([(0.28, 0.88), (0.34, 0.60), (0.42, 0.70), (0.50, 0.44), (0.58, 0.68), (0.66, 0.58), (0.72, 0.88)], hexc("#3a78d8"))  # blue fire
    c.poly([(0.36, 0.88), (0.42, 0.72), (0.50, 0.58), (0.58, 0.74), (0.64, 0.88)], hexc("#7ac8ff"))
    c.poly([(0.44, 0.88), (0.50, 0.72), (0.56, 0.88)], hexc("#eafaff"))
    for x in (0.30, 0.50, 0.70):  # glowing runes over the arch
        c.rect(x - 0.025, 0.20 + abs(x - 0.5) * 0.3, x + 0.025, 0.27 + abs(x - 0.5) * 0.3, hexc("#8ad8ff"))
    c.rect(0.18, 0.86, 0.82, 0.93, shade(rock, 1.2))


def smugglers_stash(c):  # crates and a keg under a cave mouth on the shore
    rock, wood = hexc("#5a5048"), hexc("#a8743c")
    c.ellipse(0.02, 0.82, 0.98, 0.98, hexc("#2f6f9a"))
    c.poly([(0.04, 0.86), (0.06, 0.40), (0.24, 0.12), (0.58, 0.06), (0.86, 0.24), (0.96, 0.86)], rock)
    c.poly([(0.58, 0.06), (0.86, 0.24), (0.96, 0.86), (0.80, 0.86)], shade(rock, 0.65))
    c.ellipse(0.16, 0.26, 0.82, 1.06, hexc("#120e0c"))
    c.ellipse(0.10, 0.80, 0.90, 0.94, hexc("#d8bc84"))
    c.rect(0.24, 0.56, 0.52, 0.84, wood)
    c.line([(0.24, 0.56), (0.52, 0.84)], shade(wood, 0.6), 0.04)
    c.rect(0.24, 0.56, 0.52, 0.61, shade(wood, 1.2))
    c.rect(0.24, 0.79, 0.52, 0.84, shade(wood, 0.7))
    c.ellipse(0.54, 0.54, 0.78, 0.86, hexc("#7a4a2a"))
    c.rect(0.54, 0.62, 0.78, 0.65, hexc("#c8ccd4"))
    c.rect(0.54, 0.74, 0.78, 0.77, hexc("#c8ccd4"))
    c.rect(0.32, 0.36, 0.36, 0.56, hexc("#7a7a80"))  # a lantern on the crate
    c.circle(0.36, 0.46, 0.065, hexc("#ffcf5a"))
    for x in (0.40, 0.48, 0.44):
        c.circle(x, 0.87, 0.03, hexc("#f3cd75"))


def driftwood_cove(c):  # logs of every colour washed up on a beach
    c.ellipse(0.02, 0.30, 0.98, 0.98, hexc("#2f7fae"))
    c.poly([(0.02, 0.76), (0.20, 0.52), (0.60, 0.44), (0.96, 0.58), (0.98, 0.80), (0.70, 0.96), (0.26, 0.96)], hexc("#e2c88c"))
    c.line([(0.04, 0.72), (0.22, 0.50), (0.60, 0.42), (0.94, 0.55)], hexc("#d8f0fa"), 0.04)
    for (x0, y0, x1, y1, col, cut) in ((0.18, 0.62, 0.62, 0.46, "#8a5a32", "#dcb47c"), (0.40, 0.70, 0.84, 0.60, "#7a7444", "#d6cc8a"),
                                       (0.16, 0.80, 0.58, 0.74, "#7a3a2a", "#e0905a"), (0.50, 0.86, 0.86, 0.78, "#5a4a6a", "#c8a8e0")):
        c.line([(x0, y0), (x1, y1)], hexc(col), 0.13)
        c.line([(x0, y0 - 0.03), (x1, y1 - 0.03)], shade(hexc(col), 1.25), 0.03)
        c.circle(x0, y0, 0.065, hexc(cut))
        c.circle(x0, y0, 0.03, shade(hexc(cut), 0.7))
    c.line([(0.70, 0.44), (0.76, 0.14)], hexc("#7a5a34"), 0.05)  # a palm
    for dx, dy in ((-0.24, 0.04), (-0.16, -0.08), (0.18, 0.06), (0.12, -0.08)):
        c.line([(0.76, 0.14), (0.76 + dx * 0.6, 0.12 + dy), (0.76 + dx, 0.20 + dy)], hexc("#4f9a3a"), 0.055)


def crystal_geode(c):  # a split boulder full of five colours of crystal
    rock = hexc("#6d6762")
    c.ellipse(0.04, 0.84, 0.96, 0.97, SH)
    c.poly([(0.04, 0.90), (0.06, 0.46), (0.26, 0.16), (0.54, 0.10), (0.82, 0.24), (0.96, 0.56), (0.94, 0.90)], rock)
    c.poly([(0.54, 0.10), (0.82, 0.24), (0.96, 0.56), (0.94, 0.90), (0.74, 0.90)], shade(rock, 0.7))
    c.ellipse(0.16, 0.28, 0.84, 0.90, hexc("#d8ccc0"))
    c.ellipse(0.20, 0.33, 0.80, 0.86, hexc("#2a1838"))
    for x, top, col in ((0.29, 0.50, "#a05ad8"), (0.39, 0.40, "#3a78e0"), (0.51, 0.36, "#e8f6ff"), (0.62, 0.43, "#e03a4a"), (0.72, 0.54, "#38b860")):
        k = hexc(col)
        c.poly([(x - 0.07, 0.80), (x - 0.06, top + 0.10), (x, top), (x + 0.06, top + 0.10), (x + 0.07, 0.80)], k)
        c.poly([(x, 0.80), (x, top), (x + 0.06, top + 0.10), (x + 0.07, 0.80)], shade(k, 0.7))
    c.rect(0.49, 0.44, 0.52, 0.47, (255, 255, 255, 255))
    c.rect(0.36, 0.50, 0.39, 0.53, (255, 255, 255, 255))


def ice_hole(c):  # a hole sawn in lake ice, a rod over it, a shoal below
    c.poly([(0.02, 0.62), (0.18, 0.36), (0.82, 0.34), (0.98, 0.60), (0.84, 0.94), (0.16, 0.94)], hexc("#d8ecf8"))
    c.poly([(0.02, 0.62), (0.16, 0.94), (0.84, 0.94), (0.98, 0.60), (0.82, 0.82), (0.18, 0.82)], hexc("#9cc4e0"))
    c.line([(0.12, 0.52), (0.26, 0.46)], hexc("#a8d0ea"), 0.03)
    c.line([(0.74, 0.42), (0.88, 0.52)], hexc("#a8d0ea"), 0.03)
    c.ellipse(0.24, 0.48, 0.76, 0.78, hexc("#7ab0d4"))
    c.ellipse(0.27, 0.52, 0.73, 0.77, hexc("#10304e"))
    for x, y in ((0.36, 0.62), (0.50, 0.70), (0.60, 0.61)):
        c.ellipse(x - 0.07, y - 0.03, x + 0.05, y + 0.03, hexc("#9ad0e8"))
        c.poly([(x + 0.03, y), (x + 0.09, y - 0.04), (x + 0.09, y + 0.04)], hexc("#5a98c0"))
    c.line([(0.94, 0.36), (0.52, 0.06)], hexc("#8a5a32"), 0.045)
    c.line([(0.52, 0.06), (0.50, 0.58)], hexc("#f0f0f0"), 0.02)
    c.circle(0.50, 0.50, 0.04, hexc("#d8402a"))
    for x, y in ((0.10, 0.16), (0.30, 0.22), (0.80, 0.10), (0.18, 0.04)):
        c.rect(x, y, x + 0.03, y + 0.03, hexc("#ffffff"))


def dragons_hoard(c):  # a red dragon asleep round a hill of gold
    red, gold = hexc("#b83a2a"), hexc("#f0c040")
    c.ellipse(0.02, 0.82, 0.98, 0.98, SH)
    c.poly([(0.06, 0.92), (0.24, 0.62), (0.50, 0.46), (0.76, 0.62), (0.96, 0.92)], shade(gold, 0.75))
    c.poly([(0.12, 0.90), (0.28, 0.64), (0.50, 0.50), (0.66, 0.62), (0.70, 0.90)], gold)
    c.ellipse(0.26, 0.22, 0.90, 0.68, red)  # body
    c.ellipse(0.34, 0.26, 0.76, 0.48, shade(red, 1.2))
    c.poly([(0.46, 0.34), (0.60, 0.02), (0.72, 0.12), (0.86, 0.08), (0.80, 0.40)], shade(red, 0.7))  # folded wing
    c.line([(0.60, 0.04), (0.62, 0.38)], shade(red, 1.15), 0.03)
    c.line([(0.86, 0.50), (0.95, 0.66), (0.86, 0.80), (0.66, 0.82)], red, 0.08)  # tail
    c.ellipse(0.06, 0.48, 0.42, 0.72, red)  # head on the gold
    c.ellipse(0.04, 0.56, 0.24, 0.71, shade(red, 1.2))
    c.line([(0.32, 0.50), (0.42, 0.38)], hexc("#f0e2c0"), 0.045)
    c.line([(0.17, 0.57), (0.26, 0.57)], hexc("#2a0c08"), 0.03)  # shut eye
    c.line([(0.08, 0.50), (0.06, 0.38), (0.11, 0.28)], (210, 210, 210, 200), 0.035)  # a wisp of smoke
    for x, y, k in ((0.34, 0.80, "#e03a4a"), (0.52, 0.72, "#38b860"), (0.22, 0.86, "#8ad8ff")):
        c.rect(x - 0.035, y - 0.035, x + 0.035, y + 0.035, hexc(k))
    for x, y in ((0.44, 0.86), (0.60, 0.88), (0.80, 0.88), (0.30, 0.72)):
        c.circle(x, y, 0.03, shade(gold, 1.5))


def ghost_ship(c):  # a glowing green wreck under torn sails
    g, d = hexc("#7ae0b8"), hexc("#2f6e62")
    c.ellipse(0.02, 0.76, 0.98, 0.97, hexc("#173a4a"))
    c.poly([(0.08, 0.60), (0.92, 0.56), (0.80, 0.86), (0.22, 0.86)], d)
    c.poly([(0.08, 0.60), (0.92, 0.56), (0.90, 0.64), (0.12, 0.68)], shade(d, 1.35))
    c.poly([(0.40, 0.72), (0.54, 0.72), (0.50, 0.84), (0.42, 0.82)], hexc("#0c2026"))  # hole in the hull
    for x in (0.34, 0.64):
        c.line([(x, 0.60), (x, 0.08)], shade(d, 0.8), 0.04)
    c.poly([(0.18, 0.14), (0.50, 0.12), (0.52, 0.44), (0.42, 0.36), (0.36, 0.50), (0.28, 0.38), (0.16, 0.46)], g)
    c.poly([(0.54, 0.20), (0.80, 0.18), (0.84, 0.50), (0.74, 0.40), (0.66, 0.54), (0.56, 0.42)], shade(g, 0.8))
    c.circle(0.30, 0.25, 0.035, hexc("#143a34"))  # a skull's eyes in the sail
    c.circle(0.40, 0.25, 0.035, hexc("#143a34"))
    c.rect(0.31, 0.32, 0.39, 0.35, hexc("#143a34"))
    for x, y in ((0.10, 0.50), (0.90, 0.40), (0.70, 0.08)):
        c.circle(x, y, 0.035, hexc("#c8fff0"))
    c.line([(0.06, 0.88), (0.30, 0.91), (0.60, 0.88), (0.94, 0.91)], g, 0.025)


def forgotten_garden(c):  # an overgrown walled plot with giant crops
    wall = hexc("#8c8a80")
    c.ellipse(0.02, 0.80, 0.98, 0.98, SH)
    c.poly([(0.04, 0.88), (0.06, 0.34), (0.20, 0.34), (0.20, 0.22), (0.38, 0.30), (0.62, 0.30), (0.80, 0.18), (0.80, 0.34), (0.94, 0.34), (0.96, 0.88)], shade(wall, 0.7))
    for x, y in ((0.10, 0.42), (0.28, 0.38), (0.50, 0.36), (0.70, 0.40), (0.86, 0.44)):
        c.rect(x, y, x + 0.12, y + 0.07, wall)
    c.poly([(0.06, 0.94), (0.14, 0.62), (0.86, 0.62), (0.94, 0.94)], hexc("#5a3a22"))
    c.line([(0.12, 0.78), (0.88, 0.78)], hexc("#3e2614"), 0.025)
    c.ellipse(0.28, 0.48, 0.74, 0.88, hexc("#e07a1e"))  # a giant pumpkin
    c.ellipse(0.42, 0.48, 0.60, 0.88, hexc("#f49a3a"))
    c.line([(0.51, 0.50), (0.56, 0.36)], hexc("#4a7a2a"), 0.06)
    c.ellipse(0.54, 0.32, 0.78, 0.46, hexc("#5c9a3c"))
    for x, y in ((0.10, 0.30), (0.18, 0.52), (0.88, 0.32), (0.84, 0.56)):  # ivy
        c.circle(x, y, 0.065, hexc("#4a8a34"))
        c.circle(x + 0.02, y - 0.02, 0.03, hexc("#7ab84a"))
    c.circle(0.17, 0.80, 0.07, hexc("#8ac85a"))
    c.circle(0.84, 0.82, 0.07, hexc("#d84a3a"))


def _beast(c, x, y, k, coat):  # a small horned grazer facing left, its feet at y, k times life size
    coat, dark, horn = hexc(coat), shade(hexc(coat), 0.6), hexc("#f0e6cc")
    for dx in (0.10, 0.18, 0.36, 0.44):
        c.rect(x + dx * k, y - 0.20 * k, x + (dx + 0.05) * k, y, dark)
    c.ellipse(x + 0.04 * k, y - 0.46 * k, x + 0.54 * k, y - 0.12 * k, coat)
    c.ellipse(x + 0.06 * k, y - 0.52 * k, x + 0.32 * k, y - 0.20 * k, shade(coat, 1.15))
    c.ellipse(x - 0.12 * k, y - 0.40 * k, x + 0.12 * k, y - 0.14 * k, dark)
    c.line([(x - 0.08 * k, y - 0.36 * k), (x - 0.14 * k, y - 0.46 * k), (x - 0.10 * k, y - 0.54 * k)], horn, 0.04)
    c.line([(x + 0.06 * k, y - 0.38 * k), (x + 0.10 * k, y - 0.50 * k), (x + 0.05 * k, y - 0.56 * k)], horn, 0.04)
    c.line([(x + 0.53 * k, y - 0.34 * k), (x + 0.58 * k, y - 0.16 * k)], dark, 0.03)


def wild_herd(c):  # three wild cattle on a windy hill
    c.ellipse(0.00, 0.52, 1.00, 1.02, hexc("#4f8a36"))
    c.ellipse(0.02, 0.62, 0.86, 1.02, hexc("#6aa844"))
    _beast(c, 0.60, 0.56, 0.62, "#8a5a38")
    _beast(c, 0.14, 0.52, 0.62, "#b8a488")
    _beast(c, 0.26, 0.92, 1.06, "#c07a3c")


ALL = [wild_hive, cold_forge, smugglers_stash, driftwood_cove, crystal_geode, ice_hole, dragons_hoard, ghost_ship, forgotten_garden, wild_herd]
if __name__ == "__main__":
    for f in ALL:
        render(f, STYLES["pixel"]).save(os.path.join(HERE, f.__name__ + ".png"))
