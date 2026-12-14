"""Quests (The Hollow Star)"""

from .core import hexc, shade

STAR, GLOW, VOID = "#fff0c4", "#f0a040", "#1a1a3a"


def _star(c, x, y, r, col):
    """A four-pointed twinkle."""
    c.poly([(x, y - r), (x + r * 0.3, y), (x, y + r), (x - r * 0.3, y)], col)
    c.poly([(x - r, y), (x, y - r * 0.3), (x + r, y), (x, y + r * 0.3)], col)


def quest_hollow_star():
    """Quest icon: a dark disc of sky with a tear in it and a star falling in."""
    def draw(c):
        c.circle(0.50, 0.50, 0.46, hexc(VOID))
        c.circle(0.50, 0.50, 0.40, hexc("#24205a"))
        for x, y in ((0.26, 0.30), (0.70, 0.24), (0.32, 0.72), (0.76, 0.66)):
            c.circle(x, y, 0.025, hexc(STAR))
        c.poly([(0.56, 0.16), (0.62, 0.36), (0.54, 0.52), (0.64, 0.80), (0.48, 0.56), (0.54, 0.38)], hexc("#7a4ad8"))
        c.line([(0.58, 0.20), (0.58, 0.36), (0.54, 0.52), (0.60, 0.74)], hexc("#7ff0e0"), 0.025)
        _star(c, 0.36, 0.44, 0.12, hexc(STAR))
        c.circle(0.36, 0.44, 0.04, hexc(GLOW))
    return draw


def chart_rift():
    """Quest node: Seren's star chart, the rift's edge traced across a constellation."""
    paper = hexc("#e6dcc4")

    def draw(c):
        c.rect(0.10, 0.16, 0.90, 0.86, paper)
        c.rect(0.10, 0.16, 0.90, 0.22, shade(paper, 0.8))
        c.rect(0.10, 0.80, 0.90, 0.86, shade(paper, 0.8))
        pts = [(0.22, 0.34), (0.40, 0.30), (0.52, 0.46), (0.70, 0.36), (0.78, 0.60), (0.56, 0.70), (0.30, 0.64)]
        c.line(pts, hexc("#5a5ab8"), 0.02)
        for x, y in pts:
            c.circle(x, y, 0.03, hexc("#3a3a78"))
        c.poly([(0.48, 0.40), (0.56, 0.48), (0.50, 0.58), (0.58, 0.68), (0.44, 0.58), (0.50, 0.48)], hexc("#7a4ad8"))  # the tear
        c.line([(0.20, 0.76), (0.36, 0.72)], hexc("#8a5a32"), 0.02)  # a pencil note
    return draw


def mine_starstone():
    """Quest node: a starstone boulder, cracked and humming, shards glowing."""
    rock = hexc("#3a3a5a")

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.96, (0, 0, 0, 70))
        c.poly([(0.14, 0.88), (0.20, 0.46), (0.40, 0.24), (0.66, 0.26), (0.84, 0.50), (0.88, 0.88)], rock)
        c.poly([(0.52, 0.25), (0.66, 0.26), (0.84, 0.50), (0.88, 0.88), (0.52, 0.88)], shade(rock, 0.8))
        c.line([(0.30, 0.40), (0.44, 0.58), (0.38, 0.78)], hexc("#7ff0e0"), 0.03)
        c.line([(0.62, 0.36), (0.56, 0.56), (0.70, 0.74)], hexc("#7ff0e0"), 0.03)
        for x, y in ((0.44, 0.58), (0.56, 0.56), (0.30, 0.70)):
            _star(c, x, y, 0.06, hexc(STAR))
    return draw


def star_binding():
    """Quest node: a starstone shard written over with soul glyphs."""
    def draw(c):
        c.poly([(0.50, 0.06), (0.80, 0.40), (0.62, 0.94), (0.34, 0.90), (0.20, 0.44)], hexc("#3a3a78"))
        c.poly([(0.50, 0.06), (0.80, 0.40), (0.62, 0.94), (0.50, 0.92)], hexc("#2a2a5a"))
        for x, y in ((0.42, 0.34), (0.56, 0.48), (0.40, 0.62), (0.54, 0.76)):  # soul glyphs
            c.rect(x, y, x + 0.08, y + 0.04, hexc("#f06a9a"))
            c.rect(x + 0.03, y - 0.03, x + 0.05, y + 0.07, hexc("#f06a9a"))
        _star(c, 0.66, 0.24, 0.08, hexc(STAR))
    return draw


def star_anchor():
    """Quest node: the Star Anchor, a great astralite anchor with aurorite flukes and a socket for a heart."""
    metal, light = hexc("#5a5ab8"), hexc("#8ff0b0")

    def draw(c):
        c.ellipse(0.10, 0.88, 0.90, 0.97, (0, 0, 0, 70))
        c.circle(0.50, 0.12, 0.08, metal)  # ring
        c.circle(0.50, 0.12, 0.04, (0, 0, 0, 0))
        c.rect(0.46, 0.18, 0.54, 0.84, metal)  # shank
        c.rect(0.50, 0.18, 0.54, 0.84, shade(metal, 0.8))
        c.rect(0.28, 0.30, 0.72, 0.36, metal)  # stock
        c.line([(0.16, 0.60), (0.30, 0.82), (0.50, 0.88), (0.70, 0.82), (0.84, 0.60)], metal, 0.07)  # arms
        c.poly([(0.10, 0.62), (0.18, 0.50), (0.24, 0.66)], light)  # flukes
        c.poly([(0.90, 0.62), (0.82, 0.50), (0.76, 0.66)], light)
        c.circle(0.50, 0.52, 0.07, hexc(VOID))  # empty socket for the heart
        c.circle(0.50, 0.52, 0.03, hexc(GLOW))
    return draw


def hollow_star():
    """Quest boss: a burned-out star turned inside out: a ring of dark spikes around a void with a burning heart."""
    rim, void, heart = hexc("#3a2a5a"), hexc("#0a0a18"), hexc(GLOW)

    def draw(c):
        c.ellipse(0.16, 0.88, 0.84, 0.97, (0, 0, 0, 70))
        import math
        pts = []
        for k in range(16):  # spiky outline
            a = math.pi * 2 * k / 16
            r = 0.44 if k % 2 == 0 else 0.30
            pts.append((0.50 + math.cos(a) * r, 0.48 + math.sin(a) * r))
        c.poly(pts, rim)
        c.circle(0.50, 0.48, 0.26, hexc("#7a4ad8"))
        c.circle(0.50, 0.48, 0.21, void)
        for x, y in ((0.40, 0.40), (0.60, 0.42), (0.44, 0.60), (0.58, 0.58)):  # swallowed stars
            c.circle(x, y, 0.015, hexc(STAR))
        c.circle(0.50, 0.50, 0.08, heart)
        c.circle(0.50, 0.50, 0.04, hexc(STAR))
        c.circle(0.42, 0.36, 0.03, hexc("#7ff0e0"))  # eyes in the dark
        c.circle(0.58, 0.36, 0.03, hexc("#7ff0e0"))
    return draw


def starward_aegis():
    """Quest reward: a kite shield of astralite with the Hollow Star's heart burning in its boss."""
    metal = hexc("#3a3a78")

    def draw(c):
        c.poly([(0.20, 0.12), (0.80, 0.12), (0.80, 0.50), (0.50, 0.92), (0.20, 0.50)], metal)
        c.poly([(0.50, 0.12), (0.80, 0.12), (0.80, 0.50), (0.50, 0.92)], shade(metal, 0.8))
        c.line([(0.20, 0.12), (0.80, 0.12), (0.80, 0.50), (0.50, 0.92), (0.20, 0.50), (0.20, 0.12)], hexc("#8ff0b0"), 0.03)
        c.circle(0.50, 0.42, 0.12, hexc(GLOW))
        c.circle(0.50, 0.42, 0.06, hexc(STAR))
        for x, y in ((0.30, 0.22), (0.70, 0.24), (0.50, 0.72)):
            c.circle(x, y, 0.02, hexc(STAR))
    return draw
