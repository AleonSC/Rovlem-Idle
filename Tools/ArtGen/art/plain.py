"""The look of every item and gear icon (the owner's standard, 2026-12-24: DECISIONS.md, mockups/shop-icons): shaded, but read
at a glance. One object that fills the frame, big shapes, three flat tones a colour, no texture, one accent. No signs floating
over it (plus, star, arrow) and nothing drawn smaller than 2 px that has to be seen.

Built on the beasts' clay (beasts/clay.py): x to the right of the middle, y UP from the shelf, in pixels; draw within x -14..14,
y 2..30 (the outline takes one more), standing on y 2. `plain(draw)` is the SUBJECTS entry."""
import colorsys

import numpy as np

from .beasts.clay import CX, GROUND, Clay, ramp, rgb
from .hunter import Icon

DARK = "#1c120e"
INK = ramp(*[DARK] * 5)
WOOD = ramp("#3a2014", "#74451f", "#a86a34", "#cf9450", "#f0c484")
PALE = ramp("#50321c", "#96632f", "#cb9048", "#ebbd78", "#fbe2b0")
GOLD = ramp("#5a3410", "#b0741c", "#e8b038", "#ffdc74", "#fff6c8")
RED = ramp("#4a0e14", "#8c1f24", "#c83c38", "#ee7058", "#ffc0a4")
SEA = ramp("#142450", "#264a8c", "#3f78c4", "#74acec", "#c4e2ff")
LEAF = ramp("#123420", "#26663a", "#44984e", "#7cc868", "#c4f0a0")
PLUM = ramp("#2a1244", "#542880", "#8448b4", "#b47ce0", "#e8c8ff")
CREAM = ramp("#7a6040", "#c8a874", "#f0dcac", "#fff4d4", "#ffffff")
SACK = ramp("#5a4024", "#a07a46", "#d0a868", "#ecd09a", "#fff0cc")
HIDE = ramp("#321c12", "#6c4228", "#9c6640", "#c89062", "#ecc49c")
EMBER = ramp("#5c2008", "#b04c1c", "#ec7c34", "#ffb06c", "#ffe0bc")
STONE = ramp("#3a342e", "#6e655a", "#9a9082", "#c4bcae", "#ece6da")
GREY = ramp("#2c2c38", "#5c5e70", "#8e92a4", "#c0c4d0", "#f0f2f6")
WHITE = ramp("#6c6c7c", "#b4b6c4", "#e8e8ee", "#ffffff", "#ffffff")
SLATE = ramp("#1e2436", "#3c4860", "#62748e", "#94a8c0", "#ccdcea")
GLASS = ramp("#1c4c6c", "#4c98bc", "#8cd4ec", "#ccf2fc", "#ffffff")
METAL = {"bronze": ramp("#4a2412", "#94541f", "#d08a3a", "#f4c070", "#ffeabc"), "iron": ramp("#2a2e38", "#646c7a", "#9ca4b0", "#d4dae0", "#ffffff"),
         "steel": ramp("#2a3c5c", "#6484ac", "#a4c0dc", "#e0eefa", "#ffffff"), "duskite": ramp("#2a1650", "#5c3a9c", "#9068d8", "#c4a0f8", "#f0e0ff"),
         "starsteel": ramp("#0e4454", "#249098", "#5cd8d0", "#b0f8ec", "#ffffff")}
K = .7071


def tones(colour):
    """An icon's ramp from one colour: never so dark that its shape is lost on a dark page, the shade cooler, the light warmer."""
    h, s, v = colorsys.rgb_to_hsv(*(q / 255 for q in rgb(colour)))
    v = min(.94, max(.46, v * 1.12))
    to = lambda dh, ds, dv: "#%02x%02x%02x" % tuple(int(round(q * 255)) for q in colorsys.hsv_to_rgb((h + dh) % 1, min(1, s * ds), min(1, v * dv)))
    return ramp(to(.03, 1.2, .34), to(.02, 1.12, .64), to(0, 1, 1), to(-.01, .74, 1.34), to(-.02, .36, 1.7))


class Plain(Clay):
    """Clay in three flat tones."""
    def _lay(self, m, n, col, **k):
        k["tex"] = 0
        k.setdefault("tones", (-9, .08, .82, 9))
        return super()._lay(m, n, col, **k)


def plain(draw):
    def make(px=32):
        """px: smaller for a work scene, with its outline still 1 px."""
        c = Plain(seed=3, scale=px / 32)
        draw(c)
        im = c.finish(under=False)
        x0, y0, x1, y1 = im.getbbox()
        assert px < 32 or x1 - x0 <= 32 and y1 - y0 <= 32, "%s is %d x %d px: it doesn't fit its frame" % (getattr(draw, "__name__", draw), x1 - x0, y1 - y0)
        x, y = max(x1 - px, min(x0, CX - px // 2)), max(y1 - px, min(y0, GROUND - px))  # moved just enough that no edge cuts it
        return im.crop((x, y, x + px, y + px))
    return Icon(make, make)


# ---- Shapes ----

def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def slant(x, y):
    """Points turned 45 degrees about (x, y), for a tool leaning right: a is across it (down to the right), b along it (up)."""
    return lambda a, b: (x + K * (a + b), y + K * (b - a))


def shaped(c, pts, nx, ny, col, **k):
    """A polygon with a normal of its own: nx, ny are numbers or f(X, Y), so a drum or a book's spine is round one way only."""
    m = c._cover(np.asarray(c._mask(pts)) > 127)
    X, Y = c._mid(c.X), c._mid(c.Y)
    a, b = (np.asarray(q(X, Y) if callable(q) else np.full(X.shape, float(q))) for q in (nx, ny))
    return c._lay(m, np.stack([a, b, np.sqrt(np.clip(1 - a * a - b * b, .02, 1))], -1), col, **k)


def roll(x, r, k=.95):
    """For shaped: an upright tube round x."""
    return lambda X, Y: np.clip((X - x) / r, -1, 1) * k


def flat(c, pts, col, tone=2, edge=0):
    """A polygon in one tone (0 dark to 4 light)."""
    shaped(c, pts, 0, 0, col, lift=tone - 2, edge=edge)


def oval(c, x, y, rx, ry, col, tone=2):
    """An ellipse in one tone (it doesn't follow c.xf)."""
    m = ((c._mid(c.X) - x) / rx) ** 2 + ((c._mid(c.Y) - y) / ry) ** 2 <= 1
    c._lay(m, np.dstack([np.zeros(m.shape), np.zeros(m.shape), np.ones(m.shape)]), col, lift=tone - 2, edge=0)
