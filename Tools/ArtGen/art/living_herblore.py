"""Herblore's living light cellar, as detailed as Woodcutting's places and drawn with their kit (living_trees_kit.py;
mockups/herblore-fancy): a vault on two pillars, the cauldron on its hearth under a copper hood, a moonlit window on the
garden, potion shelves, an apothecary's chest, the still, drying herbs, a glowcap grotto through an arch, Bubbles the toad.

Two 4 s loops of the one room, wide (432x150) and upright for phones (144x256): idle, and brewing (the ladle stirs itself,
the brew goes green, violet and gold and lights the room, finds circle over it, runes ring the pot). living_backdrops.py
hands on the idle one as "herblore_living", backdrops.py the other as "herblore_living_brew", which SkillPanel.Living
fades in over it while a Herblore recipe is worked. It shows at 45% (SkillPanel.LivingStrength).

Only + - * / sqrt floor on numpy arrays (sines and angles from the kit), so the art check matches on any CPU."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from .living_trees_kit import *  # noqa: F401,F403
from .living_trees_kit import N, P, Scene, V, arr, c, feather, fir, flow, hazed, lc, mist, mixc, ramp, sin, smooth

TAU = math.tau
FIRE, CANDLE, MOON, GLOW = (1.0, .58, .26), (1.0, .76, .44), (.52, .70, 1.0), (.36, .92, 1.0)
GREEN, BREW = "#5aee78", ("#5aee78", "#b46cff", "#ffc446")  # idle; brewing goes round these three
STONE = "2a2638 3b364c 4c4660 5d5672 6f6884 857e98"
FRONT = "201c2c 2e2a3e 3e384f 4f4862 625a74 7a718a"
SOOT = "1e1210 34201a 4a2e24 60402e 7a5238 966a46"
FLAG = "262230 353042 453f54 565066 6a647a 807a90"
COPPER = "4a2018 743420 9c4c28 c46c38 e49854 ffd090"
OAK = "2a1810 422616 5c3820 7a4e2c 9a683e c08a54"
IRON = "14141f 222434 343850 4c526e 6c7698 a4b2d4"
GLASS, GLASS_LT = "#6c8494", "#d8f0fc"
POTIONS = ("#ff4c74", "#38c8ff", "#7ce64c", "#ffb83c", "#b878ff", "#48ecc0", "#ff8a3c", "#e8f4ff")


class Wide:
    size, floor, vault = (432, 150), 114, (216, 56)
    pillars, spring, crown = (92, 340), 46, 3
    window = (129, 27, 88, 24)               # middle, top, sill, half width
    shelves = (46, 23, 112, 31, 4)           # middle, top, foot, half width, boards
    hearth = (216, 60, 47)                   # middle, the opening's top, half width
    hood = (216, 55, 24, 0, 55)              # middle, half width at the foot, at the top, its top; half the mantel
    pot = (216, 134, 29)
    cabinet = (104, 157, 95)                 # left, right, top
    bench = (272, 333, 97)
    grotto = (387, 41, 118, 31)              # middle, top, foot, half width
    rails = ((102, 158, 15), (274, 330, 15))
    charts, chart_w = ((285, 37), (308, 42)), 18
    toad, tall_plant, crates, ladder = (160, 137), (118, 140), (302, 140), (62, 118, 76, 31)
    shaft, beam = 1.0, .30


class Tall:
    size, floor, vault = (144, 256), 204, (72, 134)
    pillars, spring, crown = (5, 139), 76, 14
    window = (27, 70, 124, 14)
    shelves = (117, 64, 131, 15, 3)
    hearth = (72, 140, 44)
    hood = (72, 30, 14, 14, 47)
    pot = (72, 227, 29)
    cabinet = None
    bench = None
    grotto = None
    rails = ((14, 50, 44), (94, 130, 44))
    charts, chart_w = (), 20
    toad, tall_plant, crates, ladder = (25, 234), (122, 240), None, None
    shaft, beam = .8, .15


# ------------------------------------------------------------------------------------------------ surfaces (numpy)
def shade(pal, v):
    """Palette steps by v (0..1), so everything keeps a pixel artist's few tones."""
    a = np.array(ramp(pal), np.float64)
    return a[np.clip(np.floor(v * len(a)), 0, len(a) - 1).astype(int)]


def masonry(pal, seed, bw=18, bh=9, base=.46, rough=.26, x=None, y=None):
    """Dressed stone: each block its own tone and grain, a lit top and left edge, a dark joint; some run two long."""
    X, Y = (V.X if x is None else x), (V.Y if y is None else y)
    g = np.random.RandomState(seed).rand(97, 97)
    row = np.floor(Y / bh).astype(int)
    xx = X + g[row % 97, 5] * bw * 2 + (row % 2) * bw * .5 + 999 * bw
    col = np.floor(xx / bw).astype(int)
    fx, fy = xx - col * bw, Y - row * bh
    join = g[row % 97, col % 97] > .72                      # this block runs on into the one before it
    own = np.where(join, col - 1, col)
    tone = g[(row * 3 + 1) % 97, (own * 5) % 97]
    v = base + (tone - .5) * rough + (lc.fbm(seed, X, Y, 90, 5, 3) - .5) * .42
    v = v + .15 * (fy < 2) + .08 * ((fx < 2) & ~join) - .10 * (fy >= bh - 1)
    chip = lc.noise(seed + 9, X, Y, 150, 4) > .80
    v = np.where(chip, v - .12, v)
    rgb = shade(pal, np.clip(v, .17, .99))
    joint = (fy < 1) | ((fx < 1) & ~join) | ((fx < 2) & ~join & (fy < 2))
    return np.where(joint[..., None], arr("#" + pal.split()[0]), rgb)


def moss(rgb, seed, y0, y1, cover=.56):
    """Moss creeping up the stone from y1 (thick) to y0 (none)."""
    n = lc.fbm(seed, V.X, V.Y, 60, 7, 3)
    k = smooth(y0, y1, V.Y) * .34
    m = n + k > cover + .14
    v = np.clip((n + k - cover) * 2.2 + .1, 0, .99)
    return np.where(m[..., None], shade("1c3426 2a5030 40703a 5c9244 82b450", v), rgb)


def gothic(mid, top, foot, hw, k=1.5):
    """A pointed arch, as a mask."""
    rad = hw * k
    spring = top + hw * math.sqrt(2 * k - 1)
    a, b = V.X - (mid + rad - hw), V.X - (mid - rad + hw)
    q = (V.Y - spring) ** 2
    head = (a * a + q <= rad * rad) & (b * b + q <= rad * rad) & (V.Y <= spring)
    return (head | ((np.abs(V.X - mid) <= hw) & (V.Y > spring))) & (V.Y <= foot) & (V.Y >= top - 1)


def rounded(mid, top, foot, hw, rise):
    """A round-headed opening (rise: the head's height)."""
    u = (V.X - mid) / hw
    e = top + rise - rise * np.sqrt(np.clip(1 - u * u, 0, 1))
    return (np.abs(u) <= 1) & (V.Y >= e) & (V.Y <= foot)


def frame_of(mask_in, mask_out, pal, mid, cy, n, seed):
    """A ring of cut stones round an opening: rgb and mask."""
    ring = mask_out & ~mask_in
    a = lc.datan2(cy - V.Y, V.X - mid) / TAU % 1 * n
    k = np.floor(a).astype(int)
    low = V.Y > cy
    row = np.floor(V.Y / 9).astype(int)
    g = np.random.RandomState(seed).rand(200)
    fy = V.Y - row * 9
    tone = np.where(low, g[row % 200], g[(k + 60) % 200])
    joint = np.where(low, fy < 1, (a - k) < .10)
    v = .56 + (tone - .5) * .24 + (lc.fbm(seed, V.X, V.Y, 120, 4, 2) - .5) * .4
    edge = ring & ~np.roll(mask_out, 1, 0)                       # its top edge catches light
    v = v + .18 * edge
    rgb = shade(pal, np.clip(v, .2, .99))
    return np.where(joint[..., None], arr("#" + pal.split()[0]), rgb), ring


def grow(m, n):
    """A mask n px fatter."""
    for _ in range(n):
        q = m.copy()
        q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]
        m = q
    return m


# ------------------------------------------------------------------------------------------------ props
def bottle(p, x, y, kind, col, lit=1.0, em=0.0, s=0):
    """Glass on a shelf, foot at (x, y); s: how much bigger. Returns its width and its middle."""
    dk, hi = mixc(col, "#100c1c", .45), mixc(col, "#ffffff", .5)
    if kind == 0:                                            # a round flask
        r = 4 + s
        p.rect(x + r - 1, y - 2 * r - 5, x + r + 1, y - 2 * r + 1, GLASS, 0, lit)
        p.rect(x + r - 1, y - 2 * r - 7, x + r + 1, y - 2 * r - 5, "#a87848", 0, lit)
        p.ell(x, y - 2 * r, x + 2 * r, y, GLASS, 0, lit)
        p.ell(x + 1, y - 2 * r + 2, x + 2 * r - 1, y - 1, col, em, lit)
        p.line([(x + 2, y - 2), (x + r, y - 1), (x + 2 * r - 2, y - 2)], dk, em * .6, lit)
        p.line([(x + 2, y - r - 1), (x + 2 * r - 2, y - r - 1)], hi, em, lit)
        p.dot(x + 2, y - 2 * r + 2, GLASS_LT, .5, lit); p.dot(x + 2, y - 2 * r + 3, GLASS_LT, .3, lit)
        return 2 * r + 1, (x + r, y - r)
    if kind == 1:                                            # a corked jar, labelled
        w, h = 7 + s, 11 + s
        p.rect(x, y - h, x + w, y, GLASS, 0, lit)
        p.rect(x + 1, y - h + 3, x + w - 1, y - 1, col, em, lit); p.line([(x + 1, y - h + 3), (x + w - 1, y - h + 3)], hi, em, lit)
        p.line([(x + w - 1, y - h + 4), (x + w - 1, y - 1)], dk, em * .6, lit)
        p.rect(x + 1, y - h - 2, x + w - 1, y - h, "#a87848", 0, lit); p.line([(x + 1, y - h - 2), (x + w - 1, y - h - 2)], "#d8a868", 0, lit)
        p.rect(x + 2, y - 6, x + w - 2, y - 3, "#ecdcb4", 0, lit); p.line([(x + 3, y - 5), (x + w - 3, y - 5)], "#8c7450", 0, lit)
        p.line([(x + 1, y - h + 1), (x + 1, y - 7)], GLASS_LT, .3, lit)
        return w + 1, (x + w / 2, y - h / 2)
    if kind == 2:                                            # a tall bottle
        h = 13 + s
        p.rect(x + 1, y - h - 3, x + 3, y - h + 3, GLASS, 0, lit); p.rect(x + 1, y - h - 5, x + 3, y - h - 3, "#a87848", 0, lit)
        p.rect(x, y - h + 4, x + 4, y, GLASS, 0, lit); p.rect(x + 1, y - h + 6, x + 4, y - 1, col, em, lit)
        p.line([(x + 4, y - h + 6), (x + 4, y - 1)], dk, em * .6, lit); p.line([(x + 1, y - h + 5), (x + 1, y - 2)], GLASS_LT, .3, lit)
        return 5, (x + 2, y - h / 2)
    r = 5 + s                                                # an earthen crock, its cloth tied down
    p.ell(x, y - 2 * r + 1, x + 2 * r - 1, y, "#8c5c44", 0, lit); p.rect(x + 1, y - 2, x + 2 * r - 2, y, "#6c4434", 0, lit)
    p.line([(x + 1, y - r), (x + 2 * r - 2, y - r)], "#c89468", 0, lit); p.line([(x + 1, y - r + 2), (x + 2 * r - 2, y - r + 2)], "#c89468", 0, lit)
    p.ell(x, y - 2 * r - 2, x + 2 * r - 1, y - 2 * r + 3, col, 0, lit); p.line([(x + 1, y - 2 * r + 2), (x + 2 * r - 2, y - 2 * r + 2)], "#ecdcb4", 0, lit)
    return 2 * r, None


def book(p, x, y, w, h, col, lit=1.0):
    p.rect(x, y - h, x + w - 1, y, col, 0, lit); p.line([(x, y - h), (x, y)], mixc(col, "#ffffff", .28), 0, lit)
    p.line([(x + w - 1, y - h), (x + w - 1, y)], mixc(col, "#000000", .4), 0, lit)
    for q in (.25, .75):
        p.line([(x, y - h * q), (x + w - 1, y - h * q)], "#d8a850", 0, lit)


def candle(p, x, y, h, lit=1.2):
    """Wax only: the flame is flames()."""
    p.ell(x - 4, y - 2, x + 4, y, "#a87c34", 0, lit)
    p.rect(x - 1, y - h, x + 2, y - 1, "#f8ecd0", .12, lit); p.line([(x + 2, y - h), (x + 2, y - 1)], "#c8ac84", 0, lit)
    p.dot(x - 2, y - h + 2, "#f8ecd0", 0, lit); p.line([(x - 2, y - h + 1), (x - 2, y - h + 4)], "#e8d8b4", 0, lit)


def flame(p, x, y, t, ph=0.0):
    """A candle's flame, its foot at (x, y)."""
    s = 1 if sin(t * 3 + ph) > .5 else 0
    h = 4 + (sin(t * 4 + ph * 2) > -.2)
    p.line([(x, y - 1), (x + s, y - h)], "#ff9c30", 1); p.rect(x, y - 3, x + 1, y, "#ffd860", 1); p.rect(x, y - 1, x + 1, y, "#fffbe0", 1)


HERBS = {"sage": ("#3c5c3c", "#64905c", "#9cc084"), "lavender": ("#4c6c44", "#8c60c0", "#c8a0f4"), "yarrow": ("#506c34", "#c89030", "#ffdc68"),
         "mint": ("#2c6c44", "#48a45c", "#94e08c"), "rose": ("#48643c", "#b43c54", "#ff8898"), "moonleaf": ("#2c6470", "#48b4c4", "#b4f8ff")}


def bunch(p, x, y, kind, ln, sw, lit=1.0):
    """A bunch of herbs hung head down from (x, y): stems tied, then a fan of leaves or blooms."""
    a, b, e = HERBS[kind]
    p.line([(x, y), (x + sw * .2, y + 4)], "#d8bc84", 0, lit)
    for j in (-4, 4, -3, 3, -2, 2, -1, 1, 0):
        ex, ey = x + sw + j * 1.55, y + 5 + ln - abs(j) * 1.3
        p.line([(x + sw * .2 + j * .25, y + 5), (x + sw * .6 + j * 1.0, y + 5 + ln * .45), (ex, ey)], a, 0, lit)
        if kind in ("sage", "mint", "moonleaf"):
            for q in (.45, .7, 1):
                lx, ly = x + sw * q + j * (.4 + 1.2 * q), y + 5 + (ln - abs(j) * 1.3) * q
                p.line([(lx - 1, ly - 1), (lx + 1, ly)], b, 0, lit); p.dot(lx - (j < 1), ly - 1, e, .10 if kind == "moonleaf" else 0, lit)
        else:
            p.line([(ex, ey - 5), (ex, ey)], b, 0, lit); p.dot(ex - 1, ey - 3, b, 0, lit); p.dot(ex + 1, ey - 1, b, 0, lit); p.dot(ex, ey - 4 + (j & 1) * 2, e, 0, lit)
    p.rect(x - 2 + sw * .2, y + 4, x + 2 + sw * .2, y + 6, "#b84c3c", 0, lit); p.line([(x - 2 + sw * .2, y + 4), (x + 2 + sw * .2, y + 4)], "#f08c68", 0, lit)


def cap(p, x, y, h, r, col, hi, em=.85, lit=1.0):
    """A glowcap, foot at (x, y)."""
    p.rect(x, y - h, x + (r > 4), y, "#7cb8c8", em * .30, lit * .6)
    p.poly([(x - r, y - h), (x - r * .7, y - h - r * .6), (x, y - h - r * .95), (x + r * .7 + 1, y - h - r * .6), (x + r + 1, y - h)], col, em, lit)
    p.line([(x - r * .6, y - h - r * .5), (x, y - h - r * .8)], hi, em, lit); p.line([(x - r, y - h), (x + r + 1, y - h)], hi, em, lit)
    if r > 3:
        p.dot(x + r * .4, y - h - r * .45, "#ffffff", em, lit)


class Cellar(Scene):
    amb = (.52, .50, .72)
    bloom = .62

    def __init__(self, at, brew):
        self.at, self.brew = at, brew
        self.sparks = []                                         # potions that glow: x, y, colour, phase
        Scene.__init__(self, "cellar-" + at.__name__)

    def col(self, t):
        """The brew's colour: green while idle, round the three once a loop while brewing."""
        if not self.brew:
            return c(GREEN)
        q = (t % 1) * 3
        i = int(q)
        k = q - i
        return mixc(BREW[i % 3], BREW[(i + 1) % 3], k * k * (3 - 2 * k))

    # ==================================================================== what stands still
    def build(self, p):
        A = self.at
        w, h = A.size
        fl = A.floor
        self.garden(p)
        wall = moss(masonry(STONE, 11), 12, fl - 40, fl)
        dark = 1 - .38 * smooth(44, 0, V.Y) - .20 * smooth(fl - 10, fl, V.Y)   # shade under the vault and along the floor
        for x in A.pillars:                                       # and behind the pillars
            dark = dark - .30 * np.clip(1 - np.abs(V.X - x) / 22, 0, 1)
        wall = wall * np.clip(dark, .3, 1)[..., None]
        solid = np.ones((h, w), bool)
        self.pane = gothic(*A.window)
        solid &= ~self.pane
        p.paste(solid & (V.Y < fl), wall, 0, .9)
        self.paving(p)
        if A.grotto:
            self.cave(p)
        self.window(p)
        self.potions(p)
        self.hearth(p)
        if A.cabinet:
            self.cabinet(p)
        if A.bench:
            self.bench(p)
        self.vaulting(p)
        for x0, x1, y in A.rails:                                # the drying rails
            p.rect(x0 - 3, y - 1, x1 + 3, y + 1, "#7a4e2c", 0, .8); p.line([(x0 - 3, y - 1), (x1 + 3, y - 1)], "#b88450", 0, .8); p.line([(x0 - 3, y + 2), (x1 + 3, y + 2)], "#22140e", 0, .8)
        kinds = ("sage", "lavender", "yarrow", "mint", "rose", "moonleaf")
        r = random.Random(3)
        self.herbs = []
        for x0, x1, y in A.rails:
            n = max(2, (x1 - x0) // 13)
            for i in range(n):
                self.herbs.append((x0 + (i + .5) * (x1 - x0) / n, y + 1, kinds[(len(self.herbs) * 5 + 1) % 6], r.randint(11, 16), r.random()))
        self.dais(p)
        self.front(p)
        self.pot_art = self.pot()

    def garden(self, p):
        """Outside the window: hills, pines, a glasshouse and rows of lavender under the moon (the sky is sky())."""
        x, top, sill, hw = self.at.window
        x0, x1 = x - hw - 2, x + hw + 2
        hz = sill - (sill - top) * .26
        i = 0
        for q in range(int(x0), int(x1) + 1):                    # far hills
            p.line([(q, hz - 9 - 5 * math.sin(q * .11 + 1) - 2 * math.sin(q * .31)), (q, sill + 2)], "#33507c", 0, .01)
        for q in range(int(x0), int(x1) + 6, 7):                 # pines
            hh = (13, 20, 24, 15, 11, 9, 17, 22)[i % 8]
            if abs(q - x - 3) > 7 or hw < 18:
                p.tree((hazed(fir(hh, "10283c 1c4054 2c6470 4c8c90 84c4bc 84c4bc", "10182c 1c2840 2c3c58", 1 + i % 4)[0], "#33507c", .30), fir(hh, "10283c 1c4054 2c6470 4c8c90 84c4bc 84c4bc", "10182c 1c2840 2c3c58", 1 + i % 4)[1]), q, hz + 1, .01)
            i += 1
        for q in range(int(hz), int(sill) + 2):
            p.line([(x0, q), (x1, q)], mixc("#24505c", "#183848", (q - hz) / max(1, sill - hz)), 0, .01)
        for k in range(1, 6):                                    # rows of lavender running away from you
            y = hz + 1 + (sill - hz) * (k / 5) ** 1.4
            for q in range(int(x0), int(x1) + 1, 2):
                if abs(q - x) > 1 + k * .8:
                    p.dot(q + k % 2, y - 1, "#a488f0" if (q * 3 + k) % 5 < 3 else "#7060c0", .25, .01); p.dot(q + k % 2, y, "#3c5c80", 0, .01)
        for k in range(int(sill - hz) + 1):                      # the path to the door
            p.line([(x - 1 - k * .16, hz + k), (x + 1 + k * .16, hz + k)], "#7c90b4", 0, .01)
        if hw > 18:                                              # the glasshouse, lamplit
            gx, gy = x + 11, hz + 2
            p.rect(gx - 8, gy - 9, gx + 8, gy, "#ffd078", .75, .01); p.poly([(gx - 9, gy - 9), (gx, gy - 15), (gx + 9, gy - 9)], "#e8a850", .6, .01)
            for q in (-8, -3, 3, 8):
                p.line([(gx + q, gy - 10), (gx + q, gy)], "#2c3c50", 0, .01)
            p.line([(gx - 8, gy - 5), (gx + 8, gy - 5)], "#2c3c50", 0, .01); p.line([(gx - 9, gy - 9), (gx, gy - 15), (gx + 9, gy - 9)], "#2c3c50", 0, .01)
            for q in (-5, 0, 6):
                p.line([(gx + q, gy - 1), (gx + q, gy - 4)], "#4c7c3c", .3, .01)

    def window(self, p):
        x, top, sill, hw = self.at.window
        wide = hw > 18
        rgb, ring = frame_of(self.pane, grow(self.pane, 5 if wide else 4), STONE.replace("2a2638", "322e42"), x, top + hw * 1.35, 26, 31)
        ring &= V.Y <= sill
        p.paste(ring, rgb * 1.12, 0, 1)
        inner = grow(self.pane, 1) & ~self.pane
        p.paste(inner & (V.Y <= sill), np.zeros(rgb.shape) + arr("#a8c0ec"), 0, 1)
        lead, stone = "#2a2c44", "#8088ac"
        spring = top + hw * 1.414
        if wide:                                                 # stone tracery: a mullion, two lancets, a round
            for m in (x - hw / 2, x + hw / 2):
                r0 = gothic(m, spring - 9, sill, hw / 2 - 1)
                edge = grow(r0, 1) & ~r0 & self.pane & (V.Y < sill)
                p.paste(edge, np.zeros(rgb.shape) + arr(stone), 0, .8)
        p.rect(x - 1, spring - 3 if wide else top + 4, x, sill, stone, 0, .8); p.line([(x + 1, spring if wide else top + 6), (x + 1, sill)], lead, 0, .8)
        p.rect(x - hw - 6, sill, x + hw + 6, sill + 3, "#9890ac", 0, 1); p.line([(x - hw - 6, sill), (x + hw + 6, sill)], "#d0d8f4", 0, 1); p.line([(x - hw - 6, sill + 4), (x + hw + 6, sill + 4)], "#242034", 0, 1)
        r = random.Random(12)
        for s in (-1, 1):                                        # ivy round the frame
            for k in range(26 if wide else 14):
                y = top + 10 + k * (sill - top - 8) / (26 if wide else 14)
                gap = hw + 4 - (max(0, spring - y) ** 1.5) * .10
                for _ in range(3 if (k * 7 + s) % 5 else 1):
                    q, u = x + s * (gap + r.uniform(-2, 5)), y + r.uniform(-2, 2)
                    p.line([(q, u), (q + 1, u)], r.choice(("#2c5c38", "#3f7c40", "#64a44c", "#8cc45c")), 0, .9); p.dot(q, u + 1, "#1c3c2c", 0, .9)

    def paving(self, p):
        """Flagstones running away from you, worn and a little wet (air() mirrors the light in them)."""
        A = self.at
        vx, vy = A.vault
        fl, h = A.floor, A.size[1]
        dep = np.maximum(V.Y - vy, 1)
        z = (fl - vy) * 100.0 / dep                              # 100 at the wall, less nearer you
        near = (fl - vy) * 100.0 / (h - vy)
        n = 4 if A is Wide else 6
        rv = (z - near) / (100 - near) * n
        row = np.floor(rv).astype(int)
        u = (V.X - vx) * (fl - vy) / dep
        g = np.random.RandomState(5).rand(64, 128)
        bw = 21.0
        uu = u + (row % 2) * bw * .5 + g[row % 64, 3] * 6 + bw * 40
        col = np.floor(uu / bw).astype(int)
        fx, fy = (uu - col * bw) * dep / (fl - vy), rv - row
        v = .46 + (g[row % 64, col % 128] - .5) * .30 + (lc.fbm(21, V.X, V.Y * 2, 80, 6, 3) - .5) * .5
        px = np.abs(np.roll(rv, -1, 0) - rv) + 1e-6              # one pixel in rows
        v = v + .16 * (fy > 1 - 2.2 * px)
        rgb = shade(FLAG, np.clip(v, .17, .99))
        joint = (fy < px * 1.1) | (fx < 1.2)
        rgb = np.where(joint[..., None], arr("#1a1624"), rgb)
        green = joint & (lc.noise(33, V.X, V.Y, 60, 6) > .60)
        rgb = np.where(green[..., None], arr("#3c6438"), rgb)
        rgb = rgb * (1 - .45 * smooth(fl + 7, fl, V.Y))[..., None]
        p.paste(V.Y >= fl, rgb, 0, 1)
        self.floor_rgb = np.clip(rgb, 0, 255).astype(np.uint8)

    def cave(self, p):
        """Through the arch: a grotto of glowcaps round a spring, its walls hung with roots."""
        A = self.at
        x, top, foot, hw = A.grotto
        m = gothic(x, top, foot, hw, 1.25)
        q = P()
        n = lc.fbm(61, V.X, V.Y, 50, 14, 3)
        d = np.sqrt(((V.X - x) / hw) ** 2 + ((V.Y - (foot - 34)) / 40) ** 2)
        v = np.clip(.80 - d * .62 + (n - .5) * .7, 0, .99)
        q.paste(m, shade("0c1830 122844 1a4060 24607c 348c98 5cc0bc", v), .16, .8)
        r = random.Random(61)
        for i in range(9):                                       # stalactites and roots
            a = x - hw + 4 + i * (2 * hw - 6) / 8
            ln = r.randint(7, 15) + 9 * abs(i - 4) / 4
            y0 = top + 4 + abs(i - 4) ** 1.8 * 1.6
            q.poly([(a - 3, y0), (a + 3, y0), (a + .5, y0 + ln)], "#102440" if i % 2 else "#183454", 0, .6); q.line([(a - 2, y0), (a - 1, y0 + ln * .6)], "#1f4a6c", 0, .6)
        for a, b, hh, rr in ((x - 14, foot - 26, 9, 5), (x - 4, foot - 28, 6, 4), (x + 7, foot - 27, 12, 6), (x + 17, foot - 25, 7, 4)):  # far caps, in the haze
            cap(q, a, b, hh, rr, "#3c98b4", "#8ce0e8", .6)
        for y in range(int(foot) - 26, int(foot) + 1):           # the spring
            q.line([(x - hw, y), (x + hw, y)], mixc("#2c8ca0", "#0c3450", (y - foot + 26) / 26), .30, .6)
        for a, b, w_ in ((x - 8, foot - 22, 9), (x + 9, foot - 17, 12), (x - 13, foot - 11, 8), (x + 4, foot - 8, 14)):
            q.line([(a - w_ / 2, b), (a + w_ / 2, b)], "#8cecec", .7, 1)
        for a, w_, h_ in ((x - 24, 24, 15), (x + 25, 26, 17), (x - 12, 12, 6)):   # banks
            lc.boulder(q, a, foot, w_, h_, "#142c44", "#24506c", "#4c90a0", .9, sun=1 if a < x else -1)
        for a, b, hh, rr, k in ((x - 23, foot - 12, 9, 8, 0), (x - 13, foot - 8, 5, 5, 1), (x + 23, foot - 14, 12, 8, 1), (x + 13, foot - 7, 5, 5, 0), (x + 29, foot - 10, 4, 4, 0)):
            cap(q, a, b, hh, rr, ("#30c0f0", "#a070ff")[k], ("#b8f8ff", "#e4ccff")[k])
        p.paste(m, np.asarray(q.img).astype(np.float64), 0, 1)
        for name in ("em", "ca"):
            a = np.asarray(getattr(p, name)).copy(); a[m] = np.asarray(getattr(q, name))[m]
            setattr(p, name, Image.fromarray(a))
        p.ds = [ImageDraw.Draw(o) for o in (p.img, p.em, p.ca)]
        rgb, ring = frame_of(m, gothic(x, top - 7, foot, hw + 7, 1.25), STONE, x, top + hw * 1.1, 30, 63)
        p.paste(ring, moss(rgb, 64, foot - 50, foot + 10), 0, .9)
        p.paste(grow(m, 1) & ~m & (V.Y <= foot), np.zeros(rgb.shape) + arr("#5cb4c4"), .15, 1)
        r = random.Random(8)
        for k in range(15):                                      # ferns and creepers over the lip
            a = x - hw - 4 + k * (2 * hw + 8) / 14
            e = abs(a - x) / (hw + 4)
            y = top - 4 + 34 * e ** 2.2
            for j in range(r.randint(4, 13)):
                p.line([(a + math.sin(j * .8 + k) * 1.2, y + j), (a + math.sin(j * .8 + k) * 1.2 + 1, y + j)], ("#6cac4c", "#4c8c44", "#2f6038", "#24482f")[min(3, j // 3)], 0, .9)

    def potions(self, p):
        """The potion wall: an arched niche, boards of glass, some of it glowing."""
        A, r = self.at, random.Random(17)
        x, top, foot, hw, n = A.shelves
        m = rounded(x, top, foot, hw, hw * .55)
        rgb, ring = frame_of(m, rounded(x, top - 5, foot, hw + 5, hw * .55 + 5), STONE, x, top + hw * .6, 34, 41)
        p.paste(ring, rgb, 0, .9)
        back = shade(OAK, np.clip(.20 + .16 * ((V.X - x + 200) % 9 < 1) * -1 + (lc.fbm(43, V.X, V.Y * .25, 200, 5, 2) - .5) * .5, 0, .5))
        p.paste(m, back * .62, 0, .8)
        gap = (foot - top - 13) / n
        for k in range(n):
            y = int(foot - 1 - (n - 1 - k) * gap)
            e = np.nonzero(m[y - 15])[0]
            q, end = e[0] + 3, e[-1] - 2
            last = -1
            while q < end - 5:
                kind = r.choice([i for i in (0, 0, 0, 1, 1, 1, 2, 2, 2, 3) if i != last]); last = kind
                col = POTIONS[r.randrange(8)]
                big = 1 if gap > 20 and r.random() < .5 else 0
                shine = kind != 3 and r.random() < .50
                wd = (9 + 2 * big, 8 + big, 5, 10)[kind]
                if q + wd > end:
                    break
                _, mid = bottle(p, q, y - 1, kind, col, .95, .85 if shine else .10, big if kind < 3 else 0)
                if shine:
                    self.sparks.append((mid[0], mid[1], arr(col) / 255, r.random()))
                q += wd + r.choice((1, 2, 2, 3))
            e = np.nonzero(m[y])[0]
            p.rect(e[0], y, e[-1], y + 2, "#8c5c34", 0, 1); p.line([(e[0], y), (e[-1], y)], "#d09c60", 0, 1); p.line([(e[0], y + 3), (e[-1], y + 3)], "#1c100c", 0, 1)
            for u in range(e[0] + 6, e[-1], 13):
                p.line([(u, y + 1), (u + 5, y + 1)], "#70462a", 0, 1)
        p.paste(grow(m, 1) & ~m & (V.Y < foot), np.zeros(rgb.shape) + arr("#2a1e2c"), 0, .8)
        if A.ladder:
            a, b, e, f = A.ladder
            for i in range(9):                                   # rungs, then the rails over them
                k = (i + .6) / 9
                q, y = a + (e - a) * k, b + (f - b) * k
                p.line([(q, y), (q + 12, y)], "#a87444", 0, 1, 2); p.line([(q, y), (q + 12, y)], "#dca86c", 0, 1)
            for d in (0, 12):
                p.line([(a + d + 1, b), (e + d + 1, f)], "#4c2e1a", 0, 1, 2); p.line([(a + d, b), (e + d, f)], "#c08a54", 0, 1, 2); p.line([(a + d - 1, b), (e + d - 1, f)], "#e8b878", 0, 1)

    def hearth(self, p):
        """A copper hood over a deep brick hearth, its mantel crowded."""
        A = self.at
        x, top, hw = A.hearth
        fl = A.floor
        hx, w0, w1, y1, mw = A.hood
        my = top - 8                                             # the mantel's top
        jamb = (np.abs(V.X - x) <= hw + 9) & (V.Y >= my) & (V.Y < fl)
        p.paste(jamb, masonry(STONE, 71, 13, 8, .56), 0, 1)
        hole = rounded(x, top + 1, fl + 1, hw, hw * .30)
        rgb, ring = frame_of(hole, rounded(x, top - 4, fl + 1, hw + 6, hw * .30 + 5), STONE, x, top + hw * .55, 40, 73)
        p.paste(ring & (V.Y < fl), rgb * 1.1, 0, 1)
        bricks = masonry(SOOT, 75, 10, 5, .50, .4)
        dep = np.clip(1 - np.abs(V.X - x) / hw, 0, 1)
        soot = .35 + .65 * smooth(top - 6, fl - 14, V.Y)
        p.paste(hole, bricks * soot[..., None] * (.75 + .35 * dep)[..., None], 0, 1)
        p.paste(hole & (V.Y >= fl - 1), np.zeros(bricks.shape) + arr("#1c1014"), 0, 1)
        for s in (-1, 1):                                        # hooks on the jambs: ladle, skimmer
            q = x + s * (hw + 6)
            p.line([(q, my + 14), (q, my + 34)], "#b8723c", 0, 1); p.line([(q + 1, my + 14), (q + 1, my + 34)], "#5c2c1c", 0, 1)
            p.ell(q - 3, my + 33, q + 4, my + 39, "#c87c40", 0, 1); p.ell(q - 1, my + 34, q + 2, my + 37, "#f4b470" if s < 0 else "#6c3420", 0, 1)
        k = np.clip((V.Y - y1) / (my - y1), 0, 1)                # the hood
        half = w1 + (w0 - w1) * k * np.sqrt(k)
        u = (V.X - hx) / half
        hood = (np.abs(u) <= 1) & (V.Y >= y1) & (V.Y < my)
        seam = np.abs(np.abs(u) - .36) < .8 / half
        dent = lc.fbm(77, V.X, V.Y, 110, 6, 2)
        v = .40 + .30 * lc.dsin((u + .55) * 2.4) + (dent - .5) * .55 - .25 * smooth(.75, 1, np.abs(u)) + .10 * k
        rows = np.floor(V.Y).astype(int)
        band = ((rows - my) % 18 == -9 % 18)
        rgb = shade(COPPER, np.clip(v, .02, .80))
        rgb = np.where((seam | band)[..., None], arr("#5a2618"), rgb)
        up = np.roll(band, 1, 0)
        rgb = np.where((up & ~seam)[..., None], arr("#f0b070"), rgb)
        p.paste(hood, rgb, 0, 1)
        for y in range(int(y1) + 4, int(my) - 1, 5):             # rivets down the seams
            kk = max(0, (y - y1) / (my - y1)); hh = w1 + (w0 - w1) * kk * math.sqrt(kk)
            for s in (-1, 1):
                p.dot(hx + s * hh * .36 + s * 3, y, "#ffd8a0", 0, 1); p.dot(hx + s * hh * .36 + s * 3, y + 1, "#5a2618", 0, 1)
        p.rect(hx - mw - 7, my, hx + mw + 7, my + 5, "#8c5c34", 0, 1)       # the mantel beam
        for y, col in ((0, "#e0ac70"), (1, "#b07c48"), (4, "#5c3820"), (5, "#2c1a12")):
            p.line([(hx - mw - 7, my + y), (hx + mw + 7, my + y)], col, 0, 1)
        for q in range(int(hx - mw), int(hx + mw), 17):
            p.line([(q, my + 3), (q + 8, my + 3)], "#6c4426", 0, 1)
        for s in (-1, 1):                                        # corbels
            q = hx + s * (mw + 2)
            p.poly([(q - 4, my + 6), (q + 4, my + 6), (q + s * -1 + 2, my + 13), (q + s * -1 - 2, my + 13)], "#8c84a0", 0, 1); p.line([(q - 4, my + 6), (q - 2, my + 12)], "#c0b8d0", 0, 1)
        cx, cy = hx, y1 + (my - y1) * .47                         # the guild's mark: a leaf in a ring, lit while brewing
        em, e2 = (.9, "#fff0b0") if self.brew else (0, "#ffd890")
        self.crest = (cx, cy)
        p.ell(cx - 9, cy - 9, cx + 9, cy + 9, "#5a2618", 0, 1); p.ell(cx - 8, cy - 8, cx + 8, cy + 8, "#e49854", em * .5, 1); p.ell(cx - 6, cy - 6, cx + 6, cy + 6, "#743420", 0, 1)
        p.poly([(cx, cy - 6), (cx + 4, cy - 1), (cx + 2, cy + 3), (cx, cy + 5), (cx - 2, cy + 3), (cx - 4, cy - 1)], e2, em, 1)
        p.line([(cx, cy - 4), (cx, cy + 6)], "#743420", 0, 1); p.line([(cx - 2, cy), (cx, cy + 2), (cx + 2, cy)], "#743420", 0, 1)
        self.wicks = []
        for q, hgt in ((-mw + 3, 9), (-mw + 10, 6), (mw - 4, 8)):    # what stands on the mantel
            candle(p, hx + q, my - 1, hgt); self.wicks.append((hx + q, my - 2 - hgt))
        s0 = hx - mw + 19                                       # a skull
        p.ell(s0 - 4, my - 9, s0 + 5, my - 2, "#e8dcc0", 0, 1); p.rect(s0 - 2, my - 4, s0 + 3, my - 1, "#c8b890", 0, 1)
        p.rect(s0 - 2, my - 6, s0 - 1, my - 5, "#2a1c1c"); p.rect(s0 + 2, my - 6, s0 + 3, my - 5, "#2a1c1c"); p.line([(s0 - 3, my - 9), (s0 + 1, my - 9)], "#fff8e0", 0, 1)
        s1 = hx + mw - 14                                       # an hourglass
        p.rect(s1 - 4, my - 2, s1 + 4, my - 1, "#b07c48", 0, 1); p.rect(s1 - 4, my - 13, s1 + 4, my - 12, "#d8a868", 0, 1)
        p.poly([(s1 - 3, my - 11), (s1 + 3, my - 11), (s1, my - 7)], "#88a8b8", 0, 1); p.poly([(s1 - 3, my - 3), (s1 + 3, my - 3), (s1, my - 7)], "#ffd080", .2, 1)
        s2 = hx + mw - 24
        for j, (w_, col) in enumerate(((11, "#8c3440"), (9, "#38648c"))):   # two books lying down
            p.rect(s2 - w_ / 2, my - 4 - j * 3, s2 + w_ / 2, my - 2 - j * 3, col, 0, 1); p.line([(s2 - w_ / 2 + 1, my - 3 - j * 3), (s2 + w_ / 2, my - 3 - j * 3)], "#e8dcb8", 0, 1)

    def cabinet(self, p):
        """An apothecary's chest of little drawers under the window, pots growing on it."""
        x0, x1, y = self.at.cabinet
        fl = self.at.floor + 3
        p.rect(x0 - 2, fl - 1, x1 + 2, fl + 1, "#120e18", 0, .6)
        p.rect(x0, y + 3, x1, fl - 1, "#5c3820", 0, 1)
        cols = 5
        w = (x1 - x0 - 2) / cols
        for j in range(2):
            for i in range(cols):
                a, b = x0 + 2 + i * w, y + 5 + j * 8
                p.rect(a, b, a + w - 3, b + 6, ("#8c5c34", "#7c502c", "#946438")[(i + j * 2) % 3], 0, 1)
                p.line([(a, b), (a + w - 3, b)], "#c48c54", 0, 1); p.line([(a, b + 6), (a + w - 3, b + 6)], "#3c2214", 0, 1)
                p.rect(a + 1, b + 2, a + 3, b + 4, "#ecdcb4", 0, 1); p.rect(a + w / 2, b + 3, a + w / 2 + 1, b + 4, "#ffd070", .1, 1)
        p.rect(x0 - 2, y, x1 + 2, y + 2, "#a87444", 0, 1); p.line([(x0 - 2, y), (x1 + 2, y)], "#e8b878", 0, 1); p.line([(x0 - 2, y + 3), (x1 + 2, y + 3)], "#2a1810", 0, 1)
        r = random.Random(5)
        for q, kind in ((x0 + 8, 0), (x0 + 25, 1), (x0 + 44, 2)):       # lavender, a glowing moonleaf, a red bloom
            p.poly([(q - 5, y - 7), (q + 5, y - 7), (q + 4, y - 1), (q - 4, y - 1)], "#b86840", 0, 1); p.rect(q - 6, y - 9, q + 6, y - 7, "#d88858", 0, 1); p.line([(q - 5, y - 6), (q - 4, y - 1)], "#e8a070", 0, 1)
            for i in range(9):
                a = (i - 4) * .27
                h = (13, 8, 10)[kind] * r.uniform(.75, 1.1)
                ex, ey = q + math.sin(a) * h * 1.0, y - 9 - math.cos(a) * h
                p.line([(q + i * .4 - 1.6, y - 9), ((q + ex) / 2, y - 9 - h * .6), (ex, ey)], ("#4c7c44", "#2c7c74", "#3f7c40")[kind], 0, 1)
                if kind == 0:
                    p.line([(ex, ey), (ex, ey + 4)], "#a880f0", .15, 1); p.dot(ex, ey, "#dcc4ff", .2, 1)
                elif kind == 1:
                    p.ell(ex - 1, ey - 1, ex + 1, ey + 1, "#7cf0f4", .7, 1)
                elif i % 2 == 0:
                    p.ell(ex - 2, ey - 2, ex + 1, ey + 1, "#f04c5c", .05, 1); p.dot(ex - 1, ey - 1, "#ffc060", .2, 1)
                else:
                    p.line([(ex - 1, ey + 2), (ex + 1, ey + 2)], "#7cb850", 0, 1)

    def bench(self, p):
        """The still room: a copper pot still running through a coil into a flask, scales, a herbal, charts on the wall."""
        A = self.at
        x0, x1, y = A.bench
        fl = A.floor + 5
        for i, (x, y0) in enumerate(A.charts):                   # botanical drawings
            w, h = A.chart_w, 27
            p.rect(x - w / 2 + 1, y0 + 2, x + w / 2 + 1, y0 + h + 1, "#1c1826", 0, .8)
            p.rect(x - w / 2, y0, x + w / 2, y0 + h, "#dcc898", 0, .95); p.line([(x - w / 2, y0), (x + w / 2, y0)], "#f4e8c4", 0, 1); p.line([(x + w / 2, y0 + 1), (x + w / 2, y0 + h)], "#a88c5c", 0, 1)
            p.poly([(x + w / 2 - 4, y0 + h), (x + w / 2, y0 + h - 4), (x + w / 2, y0 + h)], "#a88c5c", 0, 1)
            p.dot(x, y0 + 1, "#e84c4c", .2, 1)
            stem = "#4c7040"
            p.line([(x, y0 + 5), (x + 1, y0 + 14), (x, y0 + 20)], stem, 0, 1)
            if i == 0:
                for s in (-1, 1):
                    for k in (8, 12, 16):
                        p.line([(x, y0 + k + 2), (x + s * 4, y0 + k), (x + s * 5, y0 + k - 1)], "#5c9048", 0, 1)
                p.ell(x - 2, y0 + 3, x + 3, y0 + 7, "#a860d0", 0, 1)
            else:
                p.poly([(x - 5, y0 + 9), (x - 3, y0 + 5), (x + 3, y0 + 5), (x + 5, y0 + 9)], "#c84438", 0, 1); p.dot(x - 1, y0 + 7, "#fff0dc", 0, 1); p.dot(x + 2, y0 + 7, "#fff0dc", 0, 1)
            for s in (-1, 0, 1):
                p.line([(x, y0 + 20), (x + s * 3, y0 + 23)], "#8c6840", 0, 1)
            p.line([(x - w / 2 + 3, y0 + h - 2), (x + w / 2 - 6, y0 + h - 2)], "#a88c5c", 0, 1)
        p.rect(x0, fl - 1, x1, fl + 1, "#120e18", 0, .6)
        p.rect(x0 + 3, y + 5, x1 - 3, fl - 4, "#1c1420", 0, .7)    # shade under it
        for q, col in ((x0 + 9, "#9c7448"), (x0 + 23, "#7c5c8c")):    # sacks of roots under the bench
            p.ell(q - 7, fl - 13, q + 7, fl, col, 0, .8); p.ell(q - 5, fl - 12, q + 2, fl - 3, mixc(col, "#ffffff", .22), 0, .8); p.rect(q - 2, fl - 16, q + 2, fl - 12, mixc(col, "#ffffff", .10), 0, .8); p.line([(q - 3, fl - 12), (q + 3, fl - 12)], "#e0c488", 0, .8)
        for q in range(3):                                       # and a crate of corked bottles
            a = x1 - 22 + q * 6
            p.rect(a + 1, fl - 14, a + 3, fl - 8, ("#7ce64c", "#ff4c74", "#38c8ff")[q], .25, .9); p.rect(a + 1, fl - 16, a + 3, fl - 14, "#a87848", 0, .9)
        p.rect(x1 - 24, fl - 9, x1 - 5, fl, "#7a4e2c", 0, .9); p.line([(x1 - 24, fl - 9), (x1 - 5, fl - 9)], "#b88450", 0, .9); p.line([(x1 - 24, fl - 5), (x1 - 5, fl - 5)], "#3c2214", 0, .9)
        for q in (x0 + 1, x1 - 5):
            p.rect(q, y + 4, q + 4, fl, "#7a4e2c", 0, 1); p.line([(q, y + 4), (q, fl)], "#b88450", 0, 1); p.line([(q + 4, y + 4), (q + 4, fl)], "#3c2214", 0, 1)
        p.rect(x0 - 2, y, x1 + 2, y + 4, "#9a683e", 0, 1)
        for d, col in ((0, "#f0c080"), (1, "#c08a54"), (4, "#3c2214")):
            p.line([(x0 - 2, y + d), (x1 + 2, y + d)], col, 0, 1)
        sx = x0 + 12                                             # the still
        p.rect(sx - 7, y - 4, sx + 7, y - 1, "#3c3c4c", 0, 1); p.line([(sx - 7, y - 4), (sx + 7, y - 4)], "#7c7c94", 0, 1)
        p.ell(sx - 9, y - 19, sx + 9, y - 4, "#9c4c28", 0, 1); p.ell(sx - 8, y - 18, sx + 5, y - 6, "#c46c38", 0, 1); p.ell(sx - 6, y - 17, sx + 1, y - 10, "#e49854", 0, 1); p.ell(sx - 5, y - 16, sx - 2, y - 13, "#ffe0ac", .1, 1)
        p.line([(sx - 9, y - 11), (sx + 9, y - 11)], "#743420", 0, 1)
        p.poly([(sx - 4, y - 18), (sx + 4, y - 18), (sx + 2, y - 25), (sx - 2, y - 25)], "#c46c38", 0, 1); p.ell(sx - 4, y - 29, sx + 4, y - 23, "#c46c38", 0, 1); p.ell(sx - 3, y - 28, sx, y - 25, "#ffc888", 0, 1)
        gx = x0 + 34                                             # its neck, down into a glass worm tub
        p.line([(sx + 3, y - 27), (sx + 12, y - 28), (gx, y - 21)], "#c46c38", 0, 1, 2); p.line([(sx + 3, y - 28), (sx + 12, y - 29), (gx, y - 22)], "#ffc888", 0, 1)
        p.rect(gx - 5, y - 20, gx + 6, y - 2, "#4c7484", .12, 1)
        for k in range(4):
            p.line([(gx - 4, y - 18 + k * 4), (gx + 5, y - 16 + k * 4)], "#e49854", .1, 1); p.line([(gx + 5, y - 16 + k * 4), (gx - 4, y - 14 + k * 4)], "#9c4c28", 0, 1)
        p.line([(gx - 5, y - 20), (gx - 5, y - 2)], "#c8e8f4", .25, 1); p.line([(gx + 6, y - 20), (gx + 6, y - 2)], "#7ca4b4", .1, 1); p.line([(gx - 5, y - 21), (gx + 6, y - 21)], "#d8f0fc", .3, 1); p.rect(gx - 6, y - 2, gx + 7, y - 1, "#7a4e2c", 0, 1)
        fx = x0 + 49                                             # the flask it drips into
        p.line([(gx + 6, y - 14), (fx, y - 14)], "#c46c38", 0, 1); p.line([(fx, y - 14), (fx, y - 12)], "#c46c38", 0, 1)
        bottle(p, fx - 5, y - 1, 0, "#b878ff", 1, .8, 1)
        self.still = (sx, y - 3, gx, fx, y)
        self.sparks.append((fx, y - 6, arr("#b878ff") / 255, .2))
        candle(p, x1 - 3, y - 1, 9); self.wicks.append((x1 - 3, y - 11))

    def vaulting(self, p):
        """The front of the room: two pillars and the arches they carry, in shade, their edges catching the fire."""
        A = self.at
        (a, b), sp, cr = A.pillars, A.spring, A.crown
        h, w = A.size[1], A.size[0]
        hw, fl = 7, A.floor + 9
        stone = masonry(FRONT, 91, 15, 9, .44, .3)
        spans = [(a + hw, b - hw)]
        if A is Wide:
            spans += [(a - hw - (b - a - 2 * hw), a - hw), (b + hw, b + hw + (b - a - 2 * hw))]
        solid = np.zeros((h, w), bool)
        ring, lip = solid.copy(), solid.copy()
        ang = np.zeros((h, w))
        for x0, x1 in spans:
            m, r = (x0 + x1) / 2, (x1 - x0) / 2
            u = (V.X - m) / r
            here = np.abs(u) <= 1
            e = sp - (sp - cr) * np.sqrt(np.clip(1 - u * u, 0, 1))
            uo = (V.X - m) / (r + 7)
            eo = sp - (sp - cr + 9) * np.sqrt(np.clip(1 - uo * uo, 0, 1))
            solid |= here & (V.Y < e)
            ring |= here & (V.Y < e) & (V.Y >= eo)
            lip |= here & (V.Y < e) & (V.Y >= e - 1.6)
            ang = np.where(here, lc.datan2((sp + 4 - V.Y) * r / (sp - cr) * .55, V.X - m) / TAU * 74 + 200, ang)
        p.paste(solid, stone * .80, 0, .55)
        k = np.floor(ang).astype(int)
        g = np.random.RandomState(93).rand(400)
        vs = shade(FRONT, np.clip(.74 + (g[k % 400] - .5) * .3 + (lc.fbm(94, V.X, V.Y, 120, 4, 2) - .5) * .4, .2, .99))
        vs = np.where((ang - k < .12)[..., None], arr("#181420"), vs)
        p.paste(ring & solid, vs, 0, .85)
        p.paste(lip & solid, np.zeros(vs.shape) + arr("#b48c78"), 0, .9)
        for i, x in enumerate((a, b)):                            # the pillars
            s = 1 if i == 0 else -1                              # which side the hearth is on
            u = (V.X - x) / hw
            m = (np.abs(u) <= 1) & (V.Y >= sp - 2) & (V.Y < fl - 6)
            drum = (V.Y - sp) % 17
            v = .60 + .26 * u * s - .30 * u * u + (lc.fbm(95 + i, V.X, V.Y, 130, 5, 3) - .5) * .42 + .14 * (drum < 2) - .22 * (drum >= 16)
            rgb = shade(FRONT, np.clip(v, .05, .97))
            rgb = np.where((np.abs(u - s * .92) < .10)[..., None], arr("#d89870"), rgb)     # firelight down its edge
            rgb = np.where((np.abs(u + s * .92) < .10)[..., None], arr("#6478b0" if i == 0 else "#4898a8"), rgb)
            p.paste(m, rgb, 0, .9)
            for y0, y1, e0, e1 in ((sp - 10, sp - 3, 6, 1), (fl - 6, fl, 1, 5)):   # leafy capital, base
                for y in range(int(y0), int(y1) + 1):
                    q = (y - y0) / (y1 - y0)
                    e = hw + e0 + (e1 - e0) * q
                    p.line([(x - e, y), (x + e, y)], mixc("#6a627c", "#3e384f", q), 0, .75)
                    p.rect(x + s * e - (s > 0), y, x + s * e + (s < 0), y, "#d89870", 0, .8)
            p.rect(x - hw - 7, sp - 12, x + hw + 7, sp - 10, "#7a718a", 0, .8); p.line([(x - hw - 7, sp - 12), (x + hw + 7, sp - 12)], "#b0a4b8", 0, .8)
            for q in range(-hw - 3, hw + 4, 5):                    # carved leaves
                p.line([(x + q, sp - 9), (x + q * .8, sp - 4)], "#9a90ac", 0, .8); p.line([(x + q + 1, sp - 9), (x + q * .8 + 1, sp - 4)], "#2e2a3e", 0, .8)
            p.rect(x - hw - 5, fl, x + hw + 5, fl + 2, "#4f4862", 0, .8); p.line([(x - hw - 5, fl), (x + hw + 5, fl)], "#9a90ac", 0, .8); p.line([(x - hw - 4, fl + 3), (x + hw + 4, fl + 3)], "#120e18", 0, .5)
        self.sconces = []
        if A is Wide:                                            # an iron lantern on each pillar
            for i, x in enumerate((a, b)):
                s = 1 if i == 0 else -1
                self.sconces.append((x + s * 14, sp + 16))
                p.line([(x + s * 6, sp + 8), (x + s * 14, sp + 8)], "#1c1826", 0, .8, 2); p.line([(x + s * 6, sp + 13), (x + s * 11, sp + 8)], "#1c1826", 0, .8)

    def dais(self, p):
        """The round step the cauldron stands on, runes cut in its edge."""
        x, y, rx = self.at.pot
        r0 = rx + 21
        self.ring = (x, y - 1, r0 - 5, 6.0)
        p.ell(x - r0 - 2, y - 7, x + r0 + 2, y + 11, "#14101c", 0, 1)
        p.ell(x - r0, y - 7, x + r0, y + 8, "#3e384f", 0, 1); p.ell(x - r0, y - 9, x + r0, y + 6, "#857e98", 0, 1); p.ell(x - r0 + 1, y - 8, x + r0 - 1, y + 5, "#5d5672", 0, 1)
        p.ell(x - r0 + 9, y - 6, x + r0 - 9, y + 3, "#3b364c", 0, 1); p.ell(x - r0 + 10, y - 5, x + r0 - 10, y + 2, "#4c4660", 0, 1)
        r = random.Random(2)
        for _ in range(60):
            a, q = r.random() * TAU, math.sqrt(r.random())
            p.dot(x + math.cos(a) * q * (r0 - 3), y - 1.5 + math.sin(a) * q * 6, r.choice(("#6f6884", "#4c4660", "#3b364c")), 0, 1)
        for i in range(14):                                      # joints of the kerb
            a = TAU * (i + .5) / 14
            if math.sin(a) > .1:
                q, u = x + math.cos(a) * r0, y - 1.5 + math.sin(a) * 7.5
                p.line([(q, u), (q, u + 2)], "#1c1826", 0, 1)
        for i in range(-3, 4):                                  # the fire's bed: logs and ash
            p.ell(x + i * 6 - 5, y - 3 + abs(i) % 2, x + i * 6 + 5, y + 2 + abs(i) % 2, "#2a1c1c", 0, 1)
        for a, b, e, f in ((-21, 1, 12, -3), (-12, -3, 21, 2), (-17, 3, 17, 3)):
            p.line([(x + a, y + b), (x + e, y + f)], "#5c3420", 0, 1, 3); p.line([(x + a, y + b - 1), (x + e, y + f - 1)], "#b06c3c", 0, 1)
            p.ell(x + a - 2, y + b - 2, x + a + 1, y + b + 1, "#e0a868", 0, 1)

    def front(self, p):
        """Nearest you: a great glazed pot of moonleaf, Bubbles' cushion of books, crates of finds."""
        A = self.at
        x, y = A.toad
        for j, (w, col, o) in enumerate(((26, "#7c3448", 0), (22, "#2f6c64", 2), (24, "#8c6430", -1))):
            b = y - j * 5
            p.rect(x - w / 2 + o, b - 4, x + w / 2 + o, b, col, 0, 1); p.line([(x - w / 2 + o, b - 4), (x + w / 2 + o, b - 4)], mixc(col, "#ffffff", .35), 0, 1)
            p.rect(x - w / 2 + o + 3, b - 3, x + w / 2 + o, b - 1, "#e8dcb8", 0, 1); p.line([(x - w / 2 + o + 3, b - 2), (x + w / 2 + o, b - 2)], "#b8a478", 0, 1)
            p.rect(x - w / 2 + o, b - 4, x - w / 2 + o + 2, b, mixc(col, "#ffffff", .12), 0, 1)
        self.perch = (x, y - 15)
        x, y = A.tall_plant
        p.ell(x - 13, y - 3, x + 14, y + 3, "#120e18", 0, .6)
        for i in range(17):                                      # the pot, round and glazed
            w = 7 + 5.5 * math.sin((i + 3) / 21 * math.pi)
            for q in range(int(-w), int(w) + 1):
                k = .66 - .40 * (q / w) - .22 * (q / w) ** 2 + (.16 if i in (4, 11) else 0)
                p.dot(x + q, y - i, ramp("1c2c4c 243c68 2c5088 3c70a8 5090c4 7cc0e8 c8f0ff")[max(0, min(6, int(k * 7 + (.35 if (q + i) % 2 else -.05))))], 0, .9)
        p.rect(x - 11, y - 18, x + 11, y - 16, "#3c70a8", 0, .9); p.line([(x - 11, y - 18), (x + 11, y - 18)], "#a8dcf8", 0, .9)
        r = random.Random(31)
        for i in range(15):                                      # broad pale leaves arching over
            a = (i - 7) * .24
            ln = (28 - abs(i - 7) * .9) * r.uniform(.72, 1.05)
            px, py = x + (i - 7) * .8, y - 18
            for j in range(1, int(ln) + 1):
                k = j / ln
                nx = x + (i - 7) * .8 + math.sin(a) * ln * k * 1.15
                ny = y - 18 - math.cos(a) * ln * (1.35 * k - .72 * k * k)
                w = 2.6 * math.sin(math.pi * min(1, k * .92 + .06)) + .4
                col = ("#1c5c58", "#2c8478", "#48b098")[i % 3]
                p.ell(nx - w * .55, ny - w * .55, nx + w * .55, ny + w * .55, col, 0, .9)
                p.dot(nx - w * .4, ny, "#a4f4d8" if k > .4 else "#68cca8", .16, .9)
                px, py = nx, ny
        if A.crates:
            x, y = A.crates
            p.ell(x - 20, y - 3, x + 22, y + 3, "#120e18", 0, .6)
            for a, b, w, h in ((x - 17, y, 34, 13),):
                p.rect(a, b - h, a + w, b, "#7a4e2c", 0, .95)
                for q in range(3):
                    p.line([(a, b - h + q * 4 + 4), (a + w, b - h + q * 4 + 4)], "#3c2214", 0, .95); p.line([(a, b - h + q * 4 + (q > 0)), (a + w, b - h + q * 4 + (q > 0))], "#c08a54", 0, .95)
                for q in (a, a + w - 3):
                    p.rect(q, b - h - 1, q + 3, b, "#a87444", 0, .95); p.dot(q + 1, b - h + 2, "#2a1810", 0, 1); p.dot(q + 1, b - 2, "#2a1810", 0, 1)
            r = random.Random(6)
            for i in range(9):                                   # sunfruit and mushrooms heaped in it
                q, u = x - 13 + (i % 5) * 6 + (i > 4) * 3, y - 14 - (i > 4) * 5
                if i % 3 == 1:
                    p.rect(q - 1, u - 2, q + 1, u + 3, "#f0e0c0", 0, 1); p.poly([(q - 5, u - 1), (q - 3, u - 5), (q + 3, u - 5), (q + 5, u - 1)], "#c84438", 0, 1); p.dot(q - 1, u - 4, "#fff0dc", 0, 1); p.dot(q + 2, u - 3, "#fff0dc", 0, 1)
                else:
                    p.ell(q - 4, u - 4, q + 3, u + 3, "#c06818", 0, 1); p.ell(q - 3, u - 4, q + 2, u + 1, "#f8a030", 0, 1); p.dot(q - 2, u - 3, "#fff0a0", .2, 1); p.line([(q, u - 5), (q + 2, u - 6)], "#6cac4c", 0, 1)

    # ==================================================================== the cauldron (a sprite, for the fire goes both sides)
    def pot(self):
        x, y, rx = self.at.pot
        im = Image.new("RGBA", (rx * 2 + 24, 62))
        a = np.asarray(im).copy()
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
        cx, top, foot = w / 2, 10.0, 54.0
        k = np.clip((yy - top) / (foot - top), 0, 1)
        half = np.sqrt(np.clip(1 - ((k - .40) / .605) ** 2, 0, 1)) * rx
        half = np.where(k < .16, np.maximum(half, rx * .84), half)
        u = np.where(half > 0, (xx - cx) / np.maximum(half, 1), 9)
        body = (np.abs(u) <= 1) & (yy >= top) & (yy <= foot)
        g = lc.fbm(7, xx, yy, 130, 5, 2)
        v = .50 - .30 * k + (g - .5) * .30 - .10 * np.abs(u)
        v = v + .42 * np.clip(1 - np.sqrt(((u + .48) / .30) ** 2 + ((k - .30) / .26) ** 2), 0, 1)        # the moon's sheen
        rgb = shade(IRON, np.clip(v, .02, .97))
        warm = np.clip((k - .52) * 1.7, 0, 1) * (.55 + .45 * np.abs(u)) + np.clip(np.abs(u) - .82, 0, 1) * 3.2 * smooth(.2, .6, k)   # the fire up its belly
        w4 = np.floor(np.clip(warm, 0, 1) * 5) / 5
        rgb = rgb + (arr("#d8602c") - rgb) * (w4 * .75)[..., None]
        for q in (.17, .22):
            band = np.abs(k - q) < .012
            rgb = np.where(band[..., None], arr("#646a88" if q < .2 else "#12121c"), rgb)
        a[body, :3] = np.clip(rgb, 0, 255)[body]
        a[body, 3] = 255
        im = Image.fromarray(a)
        d = ImageDraw.Draw(im)
        for i in range(-3, 4):                                   # rivets round the band
            q = cx + math.sin(i * .42) * rx * .96
            d.point((q, top + 12), fill=c("#98a2c0") + (255,)); d.point((q, top + 13), fill=c("#12121c") + (255,))
        for s in (-1, 1):                                        # legs, ring handles
            d.polygon([(cx + s * rx * .66, foot - 11), (cx + s * rx * .82, foot - 14), (cx + s * rx * .86, foot + 5), (cx + s * rx * .72, foot + 5)], fill=c("#1e1f2c") + (255,))
            d.line([(cx + s * rx * .70, foot - 9), (cx + s * rx * .74, foot + 4)], fill=c("#e08048") + (255,))
            q = cx + s * (rx + 2)
            d.ellipse((q - 4, top + 7, q + 4, top + 17), outline=c("#646a88") + (255,)); d.ellipse((q - 3, top + 8, q + 3, top + 16), outline=c("#2e3040") + (255,))
            d.rectangle((q - 2, top + 5, q + 2, top + 9), fill=c("#444860") + (255,))
        d.ellipse((cx - rx - 2, top - 7, cx + rx + 2, top + 6), fill=c("#2e3040") + (255,))        # the rim
        d.arc((cx - rx - 2, top - 7, cx + rx + 2, top + 6), 0, 180, fill=c("#646a88") + (255,), width=2); d.arc((cx - rx - 2, top - 7, cx + rx + 2, top + 6), 180, 360, fill=c("#98a2c0") + (255,))
        self.mouth = (x, y - 54 + 9, rx - 1, 4.6)                 # the brew's surface
        self.pot_at = (x - w / 2, y - 54)
        self.badge = (x, y - 54 + 34)
        return im

    # ==================================================================== what moves
    def sky(self, t):
        x, top, sill, hw = self.at.window
        rgb = self.grad("#0c1440", "#182660", "#304888", "#6480b8", bottom=sill - (sill - top) * .2)
        r = random.Random(4)
        for _ in range(26 if hw > 18 else 12):                   # stars
            q, y, ph = int(r.uniform(x - hw, x + hw)), int(r.uniform(top, sill - 20)), r.random()
            b = .55 + .45 * sin(t * 2 + ph)
            if 0 <= y < V.h:
                rgb[y, q] = rgb[y, q] + arr("#dce8ff") * b * .8
        mx, my, mr = (x + 11, top + 23, 7.5) if hw > 18 else (x + 6, top + 19, 5)
        q = np.sqrt((V.X - mx) ** 2 + (V.Y - my) ** 2)
        rgb = rgb + arr("#a8c4ff") * (np.clip(1 - q / (mr * 4), 0, 1) ** 2)[..., None] * .34
        sea = (lc.noise(3, V.X, V.Y, 130, 4) > .60)[..., None]
        rgb = np.where((q < mr)[..., None], np.where(sea, arr("#c4cce4"), arr("#f4f0dc")), rgb)
        n = flow(5, t, 10, 0, 22, 9, 3)
        k = (smooth(.52, .72, n) * smooth(top + 8, top + 24, V.Y) * .40)[..., None]
        return rgb * (1 - k) + arr("#8ca0d0") * k

    def fire(self, p, x, y, half, tall, t, seed, em=1.0):
        """Tongues of flame along the hearth, hottest at the foot; they lick up and break off, and loop."""
        cols = ("#fff8d0", "#ffe070", "#ffb038", "#f87424", "#d04018", "#8c2414")
        for i in range(-half, half + 1):
            e = 1 - (abs(i) / (half + 1)) ** 2.4
            n = .56 + .22 * sin(t * 3 + i * .071 + seed) + .20 * sin(t * 4 - i * .113 + seed * 2) + .16 * sin(t * 2 + i * .23 + seed * 3) + .10 * sin(t * 7 + i * .37)
            hh = tall * e * max(.10, n)
            for j in range(int(hh) + 1):
                q = j / max(1.0, tall * .92)
                k = min(5, int((q * .62 + (j / max(1.0, hh)) * .44 + .24 * (1 - e)) * 5.4))
                p.dot(x + i + .6 * math.sin(j * .4 + TAU * (t * 2 + i * .05)), y - j, cols[k], em)

    def dyn(self, p, t):
        A = self.at
        for x, y, kind, ln, ph in self.herbs:
            bunch(p, x, y, kind, ln, 1.7 * sin(t + ph * .5), .95)
        x, y, rx = A.pot
        self.fire(p, x, y - 1, rx + 5, 38, t, .3)                 # behind the pot
        for s in (-1, 1):
            self.fire(p, x + s * (rx - 1), y, 9, 30, t, .3 + s * .21)
        p.stamp(self.pot_art, self.pot_at[0], self.pot_at[1], .30)
        self.fire(p, x, y + 2, rx - 7, 15, t, .7)
        for i in range(9):                                       # coals
            if sin(t * 2 + i * .37) > -.3:
                p.rect(x - 22 + i * 5.4, y + 2 + i % 2, x - 21 + i * 5.4, y + 2 + i % 2, "#ff7c30", 1)
        self.surface(p, t)
        self.bubbles(p, *self.perch, t)
        for x, y in self.wicks:
            flame(p, x, y, t, (x * .37) % 1)
        for i, (x, y) in enumerate(self.sconces):                # the lanterns swing a little
            s = .9 * sin(t + i * .4)
            p.line([(x, y - 7), (x + s, y - 3)], "#2c2838", 0, .8)
            p.poly([(x - 4 + s, y), (x + s, y - 5), (x + 4 + s, y)], "#1c1826", 0, 1); p.rect(x - 4 + s, y, x + 4 + s, y + 9, "#1c1826", 0, 1)
            p.rect(x - 3 + s, y + 1, x + 3 + s, y + 8, "#ffb850", 1); p.rect(x - 1 + s, y + 3, x + 1 + s, y + 7, "#fff4c4", 1); p.line([(x + s, y + 1), (x + s, y + 2)], "#1c1826", 0, 1)
            p.line([(x - 5 + s, y + 9), (x + 5 + s, y + 9)], "#5c5870", 0, 1)
        if A.bench:
            sx, sy, gx, fx, by = self.still                       # the burner, drops off the worm
            for i in (-3, 0, 3):
                p.line([(sx + i, sy), (sx + i, sy - 1 - (sin(t * 4 + i * .2) > 0))], "#64b4ff", 1)
            q = (t * 3) % 1
            if q < .7:
                p.dot(fx, by - 12 + q * 5, "#e4c8ff", 1)
            for i in range(4):
                u = (t * 2 + i / 4) % 1
                p.dot(gx - 2 + i * 1.6 + sin(u * 2 + i * .3), by - 3 - u * 15, "#d8f8ff", .8)
        if self.brew:
            self.conjure(p, t)
        self.wet = (np.asarray(p.img) == self.floor_rgb).all(-1) & (V.Y >= A.floor)

    def surface(self, p, t):
        """The brew in the pot: it wells up, bubbles swell and pop; brewing, it turns in a spiral."""
        x, y, rx, ry = self.mouth
        col = self.col(t)
        hi, dk = mixc(col, "#ffffff", .55), mixc(col, "#0c1430", .50)
        p.ell(x - rx, y - ry, x + rx, y + ry, dk, .7); p.ell(x - rx + 1, y - ry + 1.4, x + rx - 1, y + ry, col, .92)
        n = 3 if self.brew else 0
        for arm in range(n):
            for j in range(26):
                q = (j + 3) / 29
                a = TAU * (q * .9 - t * 2 + arm / 3)
                p.dot(x + rx * .93 * q * math.cos(a), y + .6 + ry * .85 * q * math.sin(a), hi if j > 6 else "#ffffff", 1)
        if not self.brew:                                        # slow slicks of light
            for i in range(4):
                a = TAU * (t + i / 4)
                q = rx * (.35 + .13 * i)
                p.line([(x + q * math.cos(a) - 4, y + ry * .55 * math.sin(a)), (x + q * math.cos(a) + 4, y + ry * .55 * math.sin(a))], hi, .9)
        r = random.Random(9)
        for i in range(11 if self.brew else 8):
            bx, by, ph = x + r.uniform(-.84, .84) * rx, r.uniform(-.4, .6) * ry, r.random()
            q = (t * r.choice((2, 3)) + ph) % 1
            s = 1 + 3.2 * q
            if q < .86:
                p.ell(bx - s, y + by - s * .95, bx + s, y + by + s * .5, col, .9); p.line([(bx - s * .6, y + by - s * .8), (bx + s * .3, y + by - s * .95)], hi, 1); p.dot(bx - s * .5, y + by - s * .4, "#ffffff", 1)
            else:
                for g in (-1, 0, 1):
                    p.dot(bx + g * 4, y + by - 5 - (g == 0) * 2, hi, 1)
        for i, (o, ln) in enumerate(((-19, 10), (-7, 6), (12, 12), (21, 7))):    # it has run over and down the side
            q = o / rx
            y0 = y + ry * math.sqrt(1 - q * q)
            ln = ln + 1.5 * sin(t + i * .3)
            p.line([(x + o, y0), (x + o, y0 + ln)], col, .8); p.line([(x + o + 1, y0), (x + o + 1, y0 + ln - 3)], dk, .6); p.rect(x + o - (i % 2), y0 + ln, x + o + 1, y0 + ln + 1, mixc(col, "#ffffff", .22), .8)
        bx, by = self.badge                                     # a leaf cast in the iron
        em = .9 if self.brew else 0
        a = mixc(col, "#ffffff", .3) if self.brew else "#8490b0"
        p.poly([(bx, by - 7), (bx + 5, by - 1), (bx + 3, by + 3), (bx, by + 5), (bx - 3, by + 3), (bx - 5, by - 1)], a, em, .35)
        p.line([(bx, by - 5), (bx, by + 7)], "#1e1f2c", 0, .5); p.line([(bx - 3, by - 1), (bx, by + 2), (bx + 3, by - 1)], "#1e1f2c", 0, .5)

    def bubbles(self, p, x, y, t):
        """Bubbles the Toad on his books: his throat goes, he blinks, and he looks round at the pot."""
        a, b, e, w = "#5c9c3c", "#8ccc54", "#2f5c2c", "#ecf0b4"
        s = self.at.pot[0] > x and 1 or -1
        th = 1.2 * max(0, sin(t * 3))
        p.ell(x - 11, y - 2, x + 11, y + 2, "#1c2c1c", 0, .8)
        p.ell(x - 11, y - 9, x - 2, y + 1, e); p.ell(x + 2, y - 9, x + 11, y + 1, e)                 # haunches
        p.ell(x - 9, y - 13, x + 9, y, a); p.ell(x - 8, y - 13, x + 5, y - 5, b)
        p.ell(x - 6, y - 7 - th, x + 6, y + 1, w); p.line([(x - 4, y - 1), (x + 4, y - 1)], "#c4cc80")
        p.line([(x - 7, y - 8), (x - 3, y - 6), (x + 3, y - 6), (x + 7, y - 8)], e)                    # the mouth
        for q in (-10, 7):
            p.rect(x + q, y - 1, x + q + 4, y + 1, b); p.dot(x + q + 1, y + 1, e); p.dot(x + q + 3, y + 1, e)
        for q, u in ((-7, -4), (8, -5), (0, -12), (-2, -10), (6, -9)):
            p.dot(x + q, y + u, e)
        shut = .86 < t % 1 < .93 or .40 < t % 1 < .45
        look = s if t % 1 > .5 else 0
        for q in (-6, 5):
            p.ell(x + q - 3, y - 18, x + q + 3, y - 11, a); p.ell(x + q - 3, y - 18, x + q + 1, y - 13, b)
            if shut:
                p.line([(x + q - 2, y - 14), (x + q + 2, y - 14)], e)
            else:
                p.ell(x + q - 2, y - 17, x + q + 2, y - 12, "#ffd84c", .35); p.rect(x + q + look - 1, y - 15, x + q + look + 1, y - 14, "#141018"); p.dot(x + q - 1, y - 16, "#ffffff", .6)

    def conjure(self, p, t):
        """Brewing: the runes of the step wake, the ladle stirs itself, the recipe circles and drops in."""
        col = self.col(t)
        hi = mixc(col, "#ffffff", .5)
        x, y, rx, ry = self.ring
        for i in range(90):                                      # the ring's line, round the foot of the pot
            a = TAU * i / 90
            if math.sin(a) > -.25:
                p.dot(x + rx * math.cos(a), y + ry * math.sin(a), col, .8)
        px, py, prx = self.at.pot
        for i in range(120):
            a = TAU * i / 120
            if math.sin(a) > -.1 and (i - int(t * 120)) % 5:
                p.dot(px + (prx + 15) * math.cos(a), py - 36 + 6.5 * math.sin(a), col, .9)
        for i in range(12):
            a = TAU * (i / 12 + t / 2)                            # half a turn a loop: the runes alternate
            if math.sin(a) > -.15:
                self.rune(p, px + (prx + 15) * math.cos(a), py - 36 + 6.5 * math.sin(a), i % 6, hi)
        mx, my, mrx, mry = self.mouth
        a = TAU * t * 2                                          # the ladle
        lx, ly = mx + mrx * .52 * math.cos(a), my + mry * .5 * math.sin(a)
        tx, ty = mx + 17 + 5 * math.cos(a), my - 32 + 1.5 * math.sin(a)
        p.line([(lx, ly), (tx, ty)], "#5c3420", 0, 1, 3); p.line([(lx, ly), (tx, ty)], "#d89c5c", .1, 1); p.ell(tx - 2, ty - 3, tx + 2, ty + 1, "#e8b878", .15); p.ell(lx - 3, ly - 1, lx + 3, ly + 1.5, hi, 1)
        for i in range(5):                                       # what goes in, circling over the pot
            q = TAU * (t + i / 5)
            ox, oy = mx + (mrx + 13) * math.cos(q), my - 20 + 7 * math.sin(q) + 2 * sin(t * 2 + i * .2)
            front = math.sin(q) > 0
            self.find(p, ox, oy, i, 1.0 if front else .6)
            for j in range(1, 6):                                # a trail of its own light
                u = q - j * .10
                p.dot(mx + (mrx + 13) * math.cos(u), my - 20 + 7 * math.sin(u) + 2 * sin(t * 2 + i * .2) + 1, hi if j < 3 else col, .9 if j < 3 else .55)

    def rune(self, p, x, y, k, col):
        for a, b, e, f in (((-1, -2, -1, 2), (-1, -2, 1, 0), (1, 0, -1, 1)), ((0, -2, 0, 2), (-2, -2, 0, 0), (2, -2, 0, 0)), ((-2, 2, 0, -2), (0, -2, 2, 2)),
                           ((-1, -2, 1, 0), (1, 0, -1, 2)), ((0, -2, 0, 2), (-1, 0, 2, -1)), ((-1, -2, -1, 2), (1, -2, 1, 2), (-1, 0, 1, 0)))[k]:
            p.line([(x + a, y + b), (x + e, y + f)], col, 1)

    def find(self, p, x, y, k, b):
        em = .45 * b
        if k == 0:                                               # a sprig
            p.line([(x - 3, y + 3), (x + 3, y - 4)], "#4c8c44", em)
            for q in (-1, 1, 3):
                p.line([(x + q - 1, y - q), (x + q - 3, y - q - 1)], "#8ce05c", em); p.line([(x + q, y - q), (x + q + 1, y - q + 2)], "#64b84c", em)
        elif k == 1:                                             # a glowcap
            cap(p, x, y + 4, 4, 4, "#30c0f0", "#b8f8ff", .8)
        elif k == 2:                                             # berries
            for a, e in ((-2, 1), (2, 1), (0, -2)):
                p.ell(x + a - 2, y + e - 2, x + a + 2, y + e + 2, "#e83c58", em); p.dot(x + a - 1, y + e - 1, "#ffc0c8", .8)
            p.line([(x, y - 4), (x + 2, y - 6)], "#64b84c", em)
        elif k == 3:                                             # a starbloom
            p.poly([(x, y - 5), (x + 1.5, y - 1.5), (x + 5, y), (x + 1.5, y + 1.5), (x, y + 5), (x - 1.5, y + 1.5), (x - 5, y), (x - 1.5, y - 1.5)], "#fff4b0", .9); p.dot(x, y, "#ff9c40", 1)
        else:                                                    # a drop of something violet in a vial
            p.rect(x - 1, y - 5, x + 1, y - 2, GLASS_LT, .4); p.ell(x - 3, y - 2, x + 3, y + 4, "#c08cff", .8); p.dot(x - 1, y, "#ffffff", .9)

    # ==================================================================== light, air, sparks
    def lights(self, t):
        A = self.at
        x, y, rx = A.pot
        mx, my, _, _ = self.mouth
        f = 1 + .08 * sin(t * 3) + .05 * sin(t * 7 + .3)
        col = tuple(v / 255 for v in self.col(t))
        g = (1.15 + .18 * sin(t * 2)) if self.brew else (.95 + .06 * sin(t * 2))
        out = [(x, y - 10, 120, 74, FIRE, 1.75 * f, .10), (x, y - 16, 56, 44, FIRE, 1.2 * f, .12),
               (mx, my - 10, 150 if self.brew else 118, 96, col, g, .10), (mx, my - 4, rx + 26, 30, col, 1.0 * g, .14)]
        if self.brew:
            out += [(x, y + 2, rx + 60, 20, col, 1.0, .05), (mx, my - 50, 60, 70, col, .35 * g, .05)]
        wx, top, sill, hw = A.window
        out += [(wx, (top + sill) / 2, hw * 2.6, (sill - top) * .95, MOON, .85, .02)]
        for i, (a, b) in enumerate(self.sconces):
            k = 1 + .08 * sin(t * 3 + i * .4) + .05 * sin(t * 5 + i)
            out.append((a, b + 4, 62, 50, CANDLE, 1.25 * k, .20))
        for i, (a, b) in enumerate(self.wicks):
            k = 1 + .10 * sin(t * 4 + i * .3) + .06 * sin(t * 7 + i)
            out.append((a, b - 2, 34, 28, CANDLE, .75 * k, .16))
        for a, b, col2, ph in self.sparks:
            k = .55 + .30 * sin(t + ph) + (.35 if self.brew else 0)
            out.append((a, b, 13, 11, tuple(col2), 1.0 * k, .26 * k))
        if A.grotto:
            a, top, foot, hw = A.grotto
            k = 1 + .14 * sin(t * 2)
            out += [(a, foot - 28, 62, 62, GLOW, 1.0 * k, .10), (a - 14, foot + 8, 66, 22, GLOW, .8 * k, 0), (a + 20, foot - 30, 30, 30, (.70, .48, 1.0), .7 * k, .10)]
        a, b = A.tall_plant
        return out + [(a, b - 34, 36, 30, (.45, 1.0, .80), .55 * (1 + .1 * sin(t)), .04)]

    def air(self, rgb, L, t):
        A = self.at
        fl, (w, h) = A.floor, A.size
        X, Y = V.X, V.Y
        wob = np.floor(1.1 * lc.dsin(Y * .9 + X * .05 - TAU * t) + .5).astype(int)      # the wet flags mirror the room
        up = np.clip(fl - 2 - (Y - fl) * 1.6, 0, h - 1).astype(int)
        ref = rgb[up, np.clip(X.astype(int) + wob, 0, w - 1)]
        k = self.wet * (.20 + .24 * smooth(.45, .75, lc.fbm(35, X, Y * 1.6, 46, 9, 2))) * smooth(fl + 1, fl + 8, Y)
        rgb = rgb + np.clip(ref - 40, 0, 255) * k[..., None]
        wx, top, sill, hw = A.window                             # moonlight, two lancets of it, down to the floor
        beams = 0
        spots = 0
        for m, q in ((wx - hw * .5, hw * .40), (wx + hw * .5, hw * .40)):
            d = Y - (top + hw)
            mid = m + d * .52 * A.shaft
            b = np.clip((q * (1 + d / 260) - np.abs(X - mid)) / 6, 0, 1) * smooth(top + 6, top + 26, Y) * np.clip((fl + 14 - Y) / 24, 0, 1)
            beams = beams + b * (.62 + .38 * flow(41, t, 6, 4, 40, 14, 2))
            e = m + (fl + 9 - top - hw) * .52 * A.shaft
            spots = spots + np.clip(1.6 - np.sqrt(((X - e - (Y - fl - 9) * .8) / (q * 1.3)) ** 2 + ((Y - fl - 9) / 6.5) ** 2) * 1.6, 0, 1)
        rgb = rgb + arr("#7ca4ff") * (beams * A.beam)[..., None] + arr("#7ca4ff") * (spots * (Y > fl) * A.beam * .7)[..., None]
        x, y, rx, ry = self.mouth                                # steam, in the brew's colour, curling up under the hood
        col = np.array(self.col(t), float)
        d = np.clip(y + 3 - Y, 0, 999)
        reach = y - (A.hood[3] if A is Wide else 60)
        wide = rx * .62 + d * .20
        n = flow(45, t, 5, -52, 34, 17, 3, X + 5 * lc.dsin(d * .09 - TAU * t), Y)
        st = np.clip(1 - ((X - x - 5 * lc.dsin(d * .055 - TAU * t) * np.minimum(1, d / 30)) / wide) ** 2, 0, 1) * smooth(.34, .80, n) * np.clip(1.05 - d / reach, 0, 1) * smooth(0, 7, d)
        body = arr("#c8f0d0") * .35 + col * .75
        kk = (st * (.46 if self.brew else .42))[..., None]
        rgb = rgb * (1 - kk) + np.clip(body, 0, 255) * kk
        if self.brew:                                            # a pillar of the brew's light, rays fanning out of it
            q = np.clip(1 - np.abs(X - x) / (rx * .80 + d * .10), 0, 1)
            pil = smooth(0, .9, q) * smooth(0, 4, d) * np.clip(1.1 - d / (y * 1.1), 0, 1) * (.75 + .25 * lc.dsin(d * .22 + X * .3 - TAU * t * 3))
            rgb = rgb + col * (pil * .26)[..., None]
            a = lc.datan2(np.maximum(y - Y, 0.0), X - x) / TAU
            ray = np.clip(lc.dsin(a * TAU * 18 + TAU * t) * lc.dsin(a * TAU * 11 - TAU * t) - .22, 0, 1)
            dist = np.sqrt((X - x) ** 2 + (Y - y) ** 2)
            rgb = rgb + col * (ray * np.clip(1 - dist / 150, 0, 1) * smooth(16, 60, dist) * (Y < y) * .42)[..., None]
        if A.grotto:
            a, top, foot, hw = A.grotto
            b = np.clip(1 - np.sqrt(((X - a + 10) / 60) ** 2 + ((Y - foot) / 9) ** 2), 0, 1) * smooth(.35, .7, flow(47, t, -16, 0, 26, 7, 2))
            rgb = rgb * (1 - (b * .5)[..., None]) + arr("#6cd8e4") * (b * .5)[..., None]
        return mist(rgb, L, t, 49, "#a098c0", fl + 14, 9, .13, 30, 7)

    def post(self, d, t):
        A = self.at
        w, h = A.size
        r = random.Random(23)
        wx, top, sill, hw = A.window
        for _ in range(46 if A is Wide else 26):                 # dust in the moonlight
            q, o, ph, sp = r.random(), r.uniform(-1, 1), r.random(), 1
            y = top + 20 + ((q + t * sp * .5 * 2) % 1) * (A.floor - top - 14)
            x = wx + (y - top - hw) * .52 * A.shaft + o * hw + 3 * sin(t + ph)
            if sin(t * 2 + ph) > -.1:
                d.point((x, y), fill=(222, 234, 255) if sin(t * 2 + ph) > .6 else (140, 166, 220))
        x, y, rx = A.pot
        for i in range(20):                                      # embers off the fire
            ph, o, sp = r.random(), r.uniform(-1, 1), r.choice((1, 2))
            q = (t * sp + ph) % 1
            ex, ey = x + o * (rx + 12) + 6 * sin(q * 1.5 + ph), y - 6 - q * 66
            if q < .8 and abs(ex - x) > rx * (.95 - .3 * q):
                d.point((ex, ey), fill=(255, 220, 120) if q < .3 else (255, 140, 60) if q < .6 else (180, 70, 50))
        x, y, rx, ry = self.mouth
        col = c(self.col(t))
        hi = mixc(col, "#ffffff", .6)
        for i in range(16 if self.brew else 10):                  # bubbles that got away
            ph, o = r.random(), r.uniform(-1, 1)
            q = (t + ph) % 1
            bx, by = x + o * (rx - 5) + 4 * sin(q * 2 + ph), y - 4 - q * 48
            if q < .9:
                if i % 3 == 0:
                    d.ellipse((bx - 2, by - 2, bx + 2, by + 2), outline=col); d.point((bx - 1, by - 1), fill=(255, 255, 255))
                else:
                    d.point((bx, by), fill=hi)
        if self.brew:
            for i in range(44):                                  # sparks winding up in two strands
                q = (t + i / 44) % 1
                a = TAU * (q * 2.5 + t * 1 + (i % 2) * .5)
                sx, sy = x + rx * (.95 - .45 * q) * math.cos(a), y - 5 - q * (y + 8)
                front = math.sin(a) > 0
                d.point((sx, sy), fill=(255, 255, 240) if front else hi)
                if front and i % 3 == 0:
                    for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        d.point((sx + u, sy + v), fill=col)
        if A.grotto:                                             # spores drifting out of the grotto
            a, top, foot, hw = A.grotto
            for i in range(20):
                ph, o = r.random(), r.uniform(-1, 1)
                q = (t + ph) % 1
                gx, gy = a + o * hw * .9 - 8 * q + 3 * sin(q * 2 + ph), foot - 10 - q * 50
                if .05 < q < .9:
                    d.point((gx, gy), fill=(190, 248, 255) if sin(t * 2 + ph) > 0 else (96, 176, 214))


def make(at, brew):
    """The scene, drawn on its own canvas. Frames: feather(scene.frame(i / N)), with the canvas still in use."""
    V.use(1, at.size[0], at.size[1], 0, 0)
    return Cellar(at, brew)


def frames(tall=False, brew=False):
    try:
        s = make(Tall if tall else Wide, brew)
        return [feather(s.frame(i / N)) for i in range(N)]
    finally:
        V.use()
