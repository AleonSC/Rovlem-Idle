"""The hidden places Cartography finds in the middle of the map (ContentDb.Cartography.cs) that have no kin among the other
nodes, and the honeycomb the wild hive gives. mockups/hidden-nodes has the ten the owner chose from."""

from .core import hexc, shade

SH = (0, 0, 0, 70)
LOGS = (("#8a5a32", "#dcb47c"), ("#d8d0be", "#f0e2c0"), ("#7a3a2a", "#e0905a"), ("#7a7444", "#d6cc8a"))  # bark, cut end: whatever the tide brings


def honeycomb(c):  # a broken slab of comb, honey running off it
    wall, wax, honey = hexc("#9a5410"), hexc("#d08420"), hexc("#ffbe34")
    c.poly([(0.10, 0.34), (0.26, 0.12), (0.72, 0.08), (0.92, 0.30), (0.88, 0.64), (0.68, 0.82), (0.28, 0.80), (0.08, 0.60)], wall)
    c.poly([(0.10, 0.60), (0.28, 0.73), (0.68, 0.75), (0.90, 0.56), (0.88, 0.64), (0.68, 0.82), (0.28, 0.80)], wax)
    u = 1 / 32
    for y0, xs, gone in ((5, (8, 13, 18, 23), 3), (10, (5, 10, 15, 20, 25), 1), (15, (8, 13, 18, 23), 2), (20, (10, 15, 20), 9)):
        for i, x0 in enumerate(xs):  # cells 4 px across, the wax showing between them
            cell = honey if i != gone else hexc("#5a2c0a")
            c.rect((x0 + 1) * u, y0 * u, (x0 + 3) * u, (y0 + 4) * u, cell)
            c.rect(x0 * u, (y0 + 1) * u, (x0 + 4) * u, (y0 + 3) * u, cell)
            if i != gone:
                c.rect((x0 + 1) * u, (y0 + 1) * u, (x0 + 2) * u, (y0 + 2) * u, hexc("#fff6c0"))
    c.line([(0.38, 0.78), (0.38, 0.90)], honey, 0.07)
    c.circle(0.38, 0.92, 0.045, honey)
    c.line([(0.60, 0.80), (0.60, 0.85)], honey, 0.06)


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
    for (x0, y0, x1, y1), (col, cut) in zip(((0.18, 0.62, 0.62, 0.46), (0.40, 0.70, 0.84, 0.60), (0.16, 0.80, 0.58, 0.74), (0.50, 0.86, 0.86, 0.78)), LOGS):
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


SUBJECTS = {"honeycomb": ("Items", honeycomb), "wild_hive": ("Nodes", wild_hive), "breakin_smugglers_stash": ("Nodes", smugglers_stash),
            "tree_driftwood_cove": ("Nodes", driftwood_cove), "rock_crystal_geode": ("Nodes", crystal_geode),
            "heist_dragons_hoard": ("Nodes", dragons_hoard)}
