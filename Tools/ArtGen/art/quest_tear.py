"""Quests (Beyond the Tear)"""

from .core import hexc, shade
from .late_monsters import astral_titan

VOID, RIFT, EDGE, SOUL = "#1a1a3a", "#7a4ad8", "#7ff0e0", "#bfe8f4"


def quest_beyond_the_tear():
    """Quest icon: the tear in the night sky, a hooded figure with a scythe standing in it."""
    robe, steel = hexc("#2a2430"), hexc("#b8c0c8")

    def draw(c):
        c.circle(0.50, 0.50, 0.46, hexc(VOID))
        c.circle(0.50, 0.50, 0.40, hexc("#24205a"))
        for x, y in ((0.24, 0.30), (0.76, 0.26), (0.28, 0.74), (0.78, 0.70)):
            c.circle(x, y, 0.022, hexc("#fff0c4"))
        c.poly([(0.50, 0.10), (0.66, 0.34), (0.62, 0.62), (0.52, 0.90), (0.38, 0.62), (0.34, 0.34)], hexc(RIFT))  # the tear
        c.poly([(0.50, 0.16), (0.61, 0.36), (0.58, 0.60), (0.51, 0.82), (0.42, 0.60), (0.39, 0.36)], hexc("#b48cf0"))
        c.line([(0.50, 0.10), (0.66, 0.34), (0.62, 0.62), (0.52, 0.90)], hexc(EDGE), 0.02)
        c.line([(0.60, 0.78), (0.58, 0.30)], hexc("#6a4a2e"), 0.025)  # scythe
        c.poly([(0.58, 0.30), (0.60, 0.34), (0.48, 0.34), (0.40, 0.40), (0.46, 0.32)], steel)
        c.poly([(0.44, 0.44), (0.56, 0.44), (0.60, 0.78), (0.40, 0.78)], robe)  # robe
        c.ellipse(0.42, 0.34, 0.58, 0.52, robe)  # hood
        c.ellipse(0.46, 0.39, 0.54, 0.48, hexc("#e6dcc4"))  # skull
        c.circle(0.48, 0.43, 0.012, (20, 14, 18, 255))
        c.circle(0.52, 0.43, 0.012, (20, 14, 18, 255))
    return draw


def threshold_titan():
    """Quest boss: the Astral Titan's kind, but cracked with rift light, souls drifting from the cracks."""
    titan = astral_titan()
    rift, edge, soul = hexc(RIFT), hexc(EDGE), hexc(SOUL)

    def draw(c):
        c.ellipse(0.04, 0.50, 0.96, 0.98, (122, 74, 216, 60))  # rift glow behind it
        titan(c)
        for pts in (((0.26, 0.34), (0.32, 0.48), (0.28, 0.60)), ((0.70, 0.34), (0.66, 0.46), (0.72, 0.58)),
                    ((0.40, 0.62), (0.46, 0.70), (0.42, 0.76))):
            c.line(list(pts), rift, 0.03)  # cracks
            c.line(list(pts), edge, 0.012)
        c.circle(0.50, 0.50, 0.09, rift)  # its heart burns violet
        c.circle(0.50, 0.50, 0.05, edge)
        for x, y in ((0.20, 0.14), (0.80, 0.12), (0.12, 0.26)):  # souls drifting up
            c.circle(x, y, 0.03, soul)
            c.line([(x, y + 0.02), (x - 0.01, y + 0.08)], shade(soul, 0.8), 0.015)
    return draw
