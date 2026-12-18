"""Mockup: Woodcutting backdrop without the near trunks, stump and log pile, plus one themed backdrop (432x150, behind
the node list) and one animation-bar background (128x48, WorkScene) per tree. Run: python3 mockups/tree-backdrops/make.py"""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import anim  # noqa: E402
from art.backdrop_kit import H, W, finish, mix, pine, round_tree, wn, wx  # noqa: E402
from art.backdrop_gathering import _fern, _mushroom, _shaded_pine  # noqa: E402
from art.core import font, hexc  # noqa: E402


# ------------------------------------------------------------------ tree shapes (any size)

def willow(d, x, base, h, col, rng):
    d.rectangle([x - 1, base - h // 2, x + 1, base], fill=col)
    r = max(3, h // 3)
    cy = base - h + r
    d.ellipse([x - r - 2, cy - r, x + r + 2, cy + r // 2], fill=col)
    for k in range(-r - 1, r + 2, 2):  # hanging strands
        L = rng.randint(h // 3, h // 2)
        d.line([x + k, cy, x + k + (1 if k > 0 else -1), cy + L], fill=col)


def birch(d, x, base, h, col, rng, bark="#d8d4c8"):
    r = max(3, h // 4)
    cy = base - h + r
    for _ in range(4):
        cx = x + rng.randint(-r // 2, r // 2)
        yy = cy + rng.randint(-r // 3, r // 2)
        d.ellipse([cx - r + 1, yy - r, cx + r - 1, yy + r], fill=col)
    wd = 1 if h < 40 else 2
    d.rectangle([x, base - h + r, x + wd - 1, base], fill=hexc(bark))
    for y in range(base - h + r + 3, base - 1, 7 + (x % 3)):
        d.line([x, y, x + wd - 1, y], fill=hexc("#2a2620"))


def maple(d, x, base, h, col, rng):
    d.rectangle([x - 1, base - h // 2, x + 1, base], fill=col)
    r = max(3, h // 3)
    cy = base - h + r
    d.polygon([(x, cy - r - 2), (x + r + 2, cy), (x + r, cy + r // 2), (x - r, cy + r // 2), (x - r - 2, cy)], fill=col)
    for _ in range(3):
        cx = x + rng.randint(-r // 2, r // 2)
        d.ellipse([cx - r + 1, cy - r // 2, cx + r - 1, cy + r // 2 + 1], fill=col)


def yew(d, x, base, h, col, rng):
    """Wide, dense conifer: pine with fatter tiers."""
    w = h // 2
    for i in range(5):
        y0 = base - h + i * h // 6
        ww = w * (i + 2) // 6
        d.polygon([(x, y0), (x - ww, y0 + h // 3), (x + ww, y0 + h // 3)], fill=col)
    d.rectangle([x - 1, base - h // 6, x + 1, base], fill=col)


def ironwood(d, x, base, h, col, rng):
    """Tall columnar tree: stacked flat-topped blocks, like a cypress cut from metal."""
    d.rectangle([x - 1, base - h // 4, x + 1, base], fill=col)
    w = max(2, h // 7)
    y = base - h // 5
    while y > base - h:
        d.rectangle([x - w, y - 4, x + w, y], fill=col)
        w = max(1, w - (1 if rng.random() < 0.5 else 0))
        y -= 4
    d.line([x, base - h - 3, x, base - h], fill=col)


def elder(d, x, base, h, col, rng):
    """Twisted trunk leaning one way, a broad flat crown."""
    lean = rng.choice((-1, 1))
    for i in range(h // 2):
        xx = x + int(lean * 2 * math.sin(i / (h / 2) * math.pi))
        d.line([xx - 1, base - i, xx + 1, base - i], fill=col)
    r = max(3, h // 3)
    cy = base - h + r
    for k in (-r, 0, r):
        d.ellipse([x + k - r, cy - r // 2, x + k + r, cy + r // 2 + 2], fill=col)


def royal(d, x, base, h, col, rng):
    round_tree(d, x, base, h, col, rng)


SHAPES = {"pine": lambda d, x, b, h, c, rng: pine(d, x, b, h, c), "round": round_tree, "willow": willow,
          "birch": birch, "maple": maple, "yew": yew, "ironwood": ironwood, "elder": elder, "royal": royal}


# ------------------------------------------------------------------ themes

class T:
    def __init__(self, **k):
        self.__dict__.update(k)


BASE = dict(shapes=("pine", "round"), mix_round=0.3, sky=("#22311f", "#141a12"), glow="#2b3d27",
            far=("#2b3a2a", "#3a4d34"), near=("#223021", "#2f432b"), ground="#1c2415", edge="#2a3a21",
            grass=("#2c4226", "#3a5a2e", "#24361f"), fern=("#3b5a2c", "#2f4a24"), flowers=("#d8c05a", "#e8e0d0", "#b8a0d8"),
            shaft=(240, 220, 150, 22), motes=("#6f8c3c", "#c9a24a", "#4f6e2e"), mush=True, fireflies=None, mist=None,
            leaves=None, birch_bark=None,
            bar_sky=("#232b38", "#28323f", "#2e3946", "#35404b"), bar_hill="#2a3a34", bar_tree="#1f2e29",
            bar_grass=("#3b5a2c", "#57803d"), bar_soil="#33261b", bar_flower="#e8d47a", moon=None)

THEMES = {
    "woodcutting": T(**BASE),
    "tree_normal": T(**dict(BASE, shapes=("round", "pine"), mix_round=0.5, sky=("#2a3f24", "#161d12"),
                            far=("#33472e", "#45603a"), near=("#28391f", "#3a5430"),
                            bar_sky=("#4a6a8a", "#5a7a94", "#7a96a8", "#9ab0b4"), bar_hill="#4a6a46", bar_tree="#3a5a36",
                            moon="#fff4c8")),
    "tree_birch": T(**dict(BASE, shapes=("birch",), sky=("#34442a", "#1a2014"), far=("#4a6234", "#62803e"),
                           near=("#3a5228", "#567a36"), birch_bark="#e8e4d8", glow="#3e5430", flowers=("#f0f0e8", "#e8d870"),
                           motes=("#a8d060", "#e8e4d8"), shaft=(250, 240, 190, 30),
                           bar_sky=("#6a8eb0", "#7a9eba", "#9ab8c8", "#bcd0d0"), bar_hill="#5a7a48", bar_tree="#4a6a36",
                           bar_flower="#f0f0e8", moon="#fff8d8")),
    "tree_oak": T(**dict(BASE, shapes=("round",), sky=("#26361e", "#141a10"), far=("#2e4226", "#405a32"),
                         near=("#243620", "#344e2a"), flowers=("#c8a040",), motes=("#a07a38", "#6f8c3c"),
                         leaves=("#8a6a2e", "#a07a38"),
                         bar_sky=("#3a5a7a", "#4a6a84", "#6a8494", "#8aa09c"), bar_hill="#3e5a36", bar_tree="#2e4a28",
                         moon="#ffeec0")),
    "tree_royal_oak": T(**dict(BASE, shapes=("royal",), sky=("#3a3a1e", "#1a1a0e"), glow="#4a4a24",
                               far=("#3a4a22", "#5a6a2e"), near=("#2e4020", "#4a5e2a"), shaft=(255, 215, 110, 40),
                               flowers=("#f0c850", "#e8e0d0"), motes=("#f0c850", "#e8b030"),
                               fireflies="#ffe080",
                               bar_sky=("#5a4a6a", "#8a6070", "#c08060", "#e0a860"), bar_hill="#4a5a30",
                               bar_tree="#38481f", bar_flower="#f0c850", moon="#ffe080")),
    "tree_willow": T(**dict(BASE, shapes=("willow",), sky=("#2a3a2a", "#121a16"), far=("#3e4e2e", "#56683a"),
                            near=("#34442a", "#4a5e34"), glow="#34463a", mist=(200, 220, 210, 26),
                            motes=("#b0c060", "#9aab4a"), flowers=("#a8c8e8", "#e8e0d0"), fern=("#4a5a2c", "#3a4a24"),
                            bar_sky=("#4a5a6a", "#56686e", "#687a76", "#7a8a7a"), bar_hill="#465840", bar_tree="#3a4a2a",
                            bar_grass=("#4a5a30", "#6a7a40"), bar_flower="#a8c8e8")),
    "tree_silverbark": T(**dict(BASE, shapes=("birch",), birch_bark="#c8d8e8", sky=("#1c2636", "#0e1218"),
                                glow="#2a3648", far=("#33465a", "#4a6278"), near=("#283a4c", "#3e566c"),
                                shaft=(200, 220, 255, 30), grass=("#2a3a46", "#3a4e5a", "#223038"),
                                fern=("#3a5060", "#2e4252"), flowers=("#d8e8f8", "#a8c8e0"), motes=("#d8e8f8", "#a8c8e0"),
                                fireflies="#d8ecff", ground="#161e26", edge="#2a3a48", mush=False,
                                bar_sky=("#141c2c", "#1a2436", "#202c40", "#28364a"), bar_hill="#24344a",
                                bar_tree="#1c2a3c", bar_grass=("#2e4252", "#4a6a7e"), bar_soil="#1a2028",
                                bar_flower="#d8ecff", moon="#e8f0ff")),
    "tree_maple": T(**dict(BASE, shapes=("maple",), sky=("#3a2a1a", "#1a120c"), glow="#4a3020",
                           far=("#6a3a1e", "#8a4e24"), near=("#5a2e18", "#7a4220"), shaft=(255, 190, 110, 30),
                           grass=("#5a4a24", "#6a5a2a", "#4a3a1e"), fern=("#6a5a2a", "#5a4a24"),
                           flowers=("#e05a2a", "#f0a040"), motes=("#e0692e", "#f0a040", "#c0402a"),
                           leaves=("#d0692e", "#e8a040", "#b8402a"), ground="#2a1e12", edge="#4a3620", mush=True,
                           bar_sky=("#4a3a5a", "#7a5060", "#b0705a", "#d89a5a"), bar_hill="#6a4428", bar_tree="#5a3020",
                           bar_grass=("#6a5428", "#8a6e34"), bar_flower="#e05a2a")),
    "tree_yew": T(**dict(BASE, shapes=("yew",), sky=("#18241c", "#0c120e"), glow="#1e2e24",
                         far=("#1f3326", "#2c4634"), near=("#18281e", "#24382c"), shaft=(200, 230, 200, 14),
                         grass=("#1e3024", "#2a4230", "#16241a"), fern=("#2a4232", "#1e3226"),
                         flowers=("#b83a3a",), motes=("#b83a3a", "#3a5a3a"), mist=(170, 200, 180, 20),
                         ground="#121a14", edge="#1e2e22",
                         bar_sky=("#1c2430", "#202a34", "#24303a", "#28363e"), bar_hill="#1e2e26", bar_tree="#152219",
                         bar_grass=("#24382a", "#3a5a40"), bar_flower="#c84040")),
    "tree_old_growth_yew": T(**dict(BASE, shapes=("yew",), sky=("#141e18", "#080c0a"), glow="#18261e",
                                    far=("#1a2c20", "#26402e"), near=("#122018", "#1e3024"), shaft=(180, 220, 190, 22),
                                    grass=("#1a2a1e", "#26402a", "#122016"), fern=("#24402c", "#1a3022"),
                                    flowers=("#b83a3a",), motes=("#8ac0a0", "#3a5a3a"), mist=(170, 210, 190, 36),
                                    fireflies="#a8e8c0", ground="#0e1610", edge="#1a2a1e", tall=True,
                                    bar_sky=("#141c22", "#18222a", "#1c2830", "#202e34"), bar_hill="#182820",
                                    bar_tree="#101c14", bar_grass=("#1e3222", "#335a3a"), bar_flower="#a8e8c0")),
    "tree_ironwood": T(**dict(BASE, shapes=("ironwood",), sky=("#262a30", "#121418"), glow="#30363e",
                              far=("#3a4650", "#52626e"), near=("#2e3842", "#46545e"), shaft=(220, 230, 240, 18),
                              grass=("#3a4a44", "#4a5a52", "#2e3a36"), fern=("#4a5a58", "#3a4848"),
                              flowers=("#a8aeb8", "#d8dce4"), motes=("#a8aeb8", "#7a8a94"), mush=False,
                              ground="#1a1e22", edge="#3a4248",
                              bar_sky=("#3a4250", "#464e5a", "#565e68", "#6a7078"), bar_hill="#3e4a52",
                              bar_tree="#2e3a42", bar_grass=("#46544e", "#5f7f8a"), bar_soil="#262a2e",
                              bar_flower="#d8dce4")),
    "tree_elderwood": T(**dict(BASE, shapes=("elder",), sky=("#221a34", "#100c1a"), glow="#2e2446",
                               far=("#3a2c56", "#54407a"), near=("#2e2246", "#463466"), shaft=(200, 160, 255, 28),
                               grass=("#2e2a48", "#3e3860", "#24203a"), fern=("#4a3a6a", "#3a2e58"),
                               flowers=("#c8a8e0", "#f0e0ff"), motes=("#c8a8e0", "#9a72c4"), fireflies="#e0c8ff",
                               mush=False, ground="#16121e", edge="#2e2446",
                               bar_sky=("#1a1428", "#221a34", "#2a2040", "#34284c"), bar_hill="#2e2446",
                               bar_tree="#221a36", bar_grass=("#3a2e58", "#5a4a84"), bar_soil="#1a1420",
                               bar_flower="#e0c8ff", moon="#e8d8ff")),
}


def draw_shape(d, t, x, base, h, col, lit, rng):
    shape = t.shapes[0] if len(t.shapes) == 1 or rng.random() > t.mix_round else t.shapes[1]
    if shape == "pine":
        _shaded_pine(d, x, base, h, col, lit)
        return
    if shape == "birch":
        birch(d, x - 1, base, h, hexc(lit), rng, t.birch_bark or "#d8d4c8")
        birch(d, x, base, h, hexc(col), random.Random(x), t.birch_bark or "#d8d4c8")
        return
    SHAPES[shape](d, x - 1, base, h, hexc(lit), random.Random(x))
    SHAPES[shape](d, x, base, h, hexc(col), random.Random(x))


# ------------------------------------------------------------------ the big backdrop (432x150)

def backdrop(key):
    t = THEMES[key]
    rng = random.Random(key)
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    a, b = hexc(t.sky[0]), hexc(t.sky[1])
    for y in range(H):
        d.line([0, y, W, y], fill=mix(a, b, y / (H - 1)))
    for _ in range(wn(6)):
        x, y = rng.randint(0, W), rng.randint(-6, 14)
        d.ellipse([x - 14, y - 6, x + 14, y + 6], fill=hexc(t.glow))
    shafts = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shafts)
    for x in (wx(30), wx(75), wx(120), wx(165), wx(210)):
        sd.polygon([(x, 0), (x + 14, 0), (x + 44, H), (x + 22, H)], fill=t.shaft)
    tall = getattr(t, "tall", False)
    for (col, lit), h, base, n in ((t.far, 60, 104, 9), (t.near, 80, 118, 7)):
        h = h + (30 if tall else 0)
        n = wn(n)
        for i in range(n):
            x = int((i + rng.random() * 0.6) * W / (n - 1)) - 10
            hh, bb = h + rng.randint(-12, 12), base + rng.randint(-3, 3)
            draw_shape(d, t, x, bb, hh, col, lit, rng)
        d.rectangle([0, base, W, H], fill=hexc(col))
        if t.mist:  # a band of mist between the layers
            m = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(m).rectangle([0, base - 14, W, base + 2], fill=t.mist)
            img.alpha_composite(m)
            d = ImageDraw.Draw(img)
    d.rectangle([0, 131, W, H], fill=hexc(t.ground))
    d.line([0, 131, W, 131], fill=hexc(t.edge))
    for _ in range(wn(40)):
        x, y = rng.randint(0, W), rng.randint(134, H - 1)
        d.point((x, y), fill=hexc(rng.choice(["#2a2418", "#33302a", "#151a10"])))
    img.alpha_composite(shafts)
    d = ImageDraw.Draw(img)
    for _ in range(wn(12)):  # ferns all along now (nothing to keep clear)
        x = rng.randint(0, W)
        for dx in (-4, -2, 0, 2, 4):
            d.line([x, 132, x + dx, 127 + abs(dx) // 2], fill=hexc(rng.choice(t.fern)))
    for x in range(0, W, 2):
        if rng.random() < 0.55:
            hh = rng.randint(1, 4)
            d.line([x, 132, x + rng.choice((-1, 0, 1)), 132 - hh], fill=hexc(rng.choice(t.grass)))
        if rng.random() < 0.03:
            d.point((x, 129), fill=hexc(rng.choice(t.flowers)))
    if t.mush:
        for _ in range(wn(5)):
            _mushroom(d, rng.randint(4, W - 4), 133)
    if t.leaves:  # fallen leaves on the ground
        for _ in range(wn(30)):
            x, y = rng.randint(0, W), rng.randint(133, H - 2)
            d.line([x, y, x + 1, y], fill=hexc(rng.choice(t.leaves)))
    for _ in range(wn(18)):
        d.point((rng.randint(0, W), rng.randint(0, 110)), fill=hexc(rng.choice(t.motes)))
    if t.fireflies:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for _ in range(wn(10)):
            x, y = rng.randint(0, W), rng.randint(40, 128)
            c = hexc(t.fireflies)
            gd.ellipse([x - 2, y - 2, x + 2, y + 2], fill=c[:3] + (60,))
            gd.point((x, y), fill=c)
        img.alpha_composite(g)
    return finish(img)


# ------------------------------------------------------------------ the animation bar (128x48, tiles left-right)

def bar(key, w=128, h=48):
    t = THEMES[key]
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    for i, c in enumerate(t.bar_sky):
        d.rectangle([0, i * 6, w, h], fill=hexc(c))
    if t.moon:
        d.ellipse([92, 4, 98, 10], fill=hexc(t.moon))
    tau = 2 * math.pi / w
    for x in range(w):
        y = int(26 + 3 * math.sin(x * tau * 2) + 2 * math.sin(x * tau * 5 + 1))
        d.line([(x, y), (x, h)], fill=hexc(t.bar_hill))
    rnd = random.Random(4)
    shape = t.shapes[0]
    for base in range(0, w, 16):
        x0 = base + rnd.randint(0, 8)
        top = rnd.randint(14, 22)
        hh = h - 8 - top + (6 if getattr(t, "tall", False) else 0)
        for xx in (x0, x0 - w, x0 + w):
            if shape == "pine":
                for k in range(3):
                    d.polygon([(xx, top + k * 4), (xx - 4 - k * 2, top + 8 + k * 5), (xx + 4 + k * 2, top + 8 + k * 5)],
                              fill=hexc(t.bar_tree))
            elif shape == "birch":
                birch(d, xx, h - 8, hh, hexc(t.bar_tree), random.Random(base), t.birch_bark or "#d8d4c8")
            else:
                SHAPES[shape](d, xx, h - 8, hh, hexc(t.bar_tree), random.Random(base))
    if t.mist:
        m = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(m).rectangle([0, h - 16, w, h - 8], fill=t.mist[:3] + (t.mist[3] * 2,))
        img.alpha_composite(m)
        d = ImageDraw.Draw(img)
    d.rectangle([0, h - 8, w, h], fill=hexc(t.bar_grass[0]))
    d.rectangle([0, h - 8, w, h - 7], fill=hexc(t.bar_grass[1]))
    d.rectangle([0, h - 3, w, h], fill=hexc(t.bar_soil))
    for x in range(0, w, 3):
        d.line([(x, h - 8), (x, h - 8 - (1 + (x * 7) % 3))], fill=hexc(t.bar_grass[1]))
    for x in range(5, w, 19):
        d.point((x, h - 6), fill=hexc(t.bar_flower))
    if t.leaves:
        for x in range(9, w, 13):
            d.point((x, h - 4 - x % 2), fill=hexc(t.leaves[x % len(t.leaves)]))
    if t.fireflies:
        for x in range(11, w, 23):
            d.point((x, 18 + (x * 5) % 14), fill=hexc(t.fireflies))
    return img


def bar_scene(key, scale=3, width=384):
    """The bar as WorkScene shows it: tiled background, the player chopping, this tree."""
    tree_id = "tree_normal" if key == "woodcutting" else key
    bg = bar(key)
    img = Image.new("RGBA", (width, 48 * scale))
    for x in range(0, width, bg.width * scale):
        img.alpha_composite(bg.resize((bg.width * scale, bg.height * scale), Image.NEAREST), (x, 0))
    pose = anim.player_clips()["chop"][3]
    tree = anim.tree_clips(tree_id)["idle"][0]
    x = 60
    img.alpha_composite(pose.resize((48 * scale, 48 * scale), Image.NEAREST), (x, 0))
    img.alpha_composite(tree.resize((48 * scale, 48 * scale), Image.NEAREST), (x + (48 - anim.TREE_OFFSET) * scale, 0))
    return img


# ------------------------------------------------------------------ sheets

def label(dr, xy, text, size=16, col=(236, 214, 160, 255)):
    dr.text(xy, text, fill=col, font=font(size))


def old_backdrop():
    p = os.path.join(HERE, "..", "..", "Assets", "Resources", "Art", "Backdrops", "woodcutting.png")
    return Image.open(p).convert("RGBA")


NAMES = {"tree_normal": "Normal", "tree_birch": "Birch", "tree_oak": "Oak", "tree_royal_oak": "Royal Oak",
         "tree_willow": "Willow", "tree_silverbark": "Silverbark", "tree_maple": "Maple", "tree_yew": "Yew",
         "tree_old_growth_yew": "Old-growth Yew", "tree_ironwood": "Ironwood", "tree_elderwood": "Elderwood"}


def main():
    bgc = hexc("#12100e")
    # 1. Before / after for the skill backdrop.
    old, new = old_backdrop(), backdrop("woodcutting")
    s = 2
    sheet = Image.new("RGBA", (W * s + 40, 2 * (H * s + 50) + 20), bgc)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 14), "BEFORE: near trunks, stump + axe, log pile", 18)
    sheet.alpha_composite(old.resize((W * s, H * s), Image.NEAREST), (20, 44))
    label(dr, (20, 64 + H * s), "AFTER: just the forest", 18)
    sheet.alpha_composite(new.resize((W * s, H * s), Image.NEAREST), (20, 94 + H * s))
    sheet.save(os.path.join(HERE, "1-before-after.png"))

    # 2. Every tree: backdrop (2x) next to its animation bar (as WorkScene shows it).
    keys = list(NAMES)
    bw = 384
    rowh = H * s + 40
    sheet = Image.new("RGBA", (W * s + bw + 60, len(keys) * rowh + 60), bgc)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 14), "Per-tree backdrop (node list, 2x)", 18)
    label(dr, (W * s + 40, 14), "Per-tree animation bar (3x)", 18)
    for i, k in enumerate(keys):
        y = 50 + i * rowh
        label(dr, (20, y), NAMES[k], 16)
        sheet.alpha_composite(backdrop(k).resize((W * s, H * s), Image.NEAREST), (20, y + 22))
        sheet.alpha_composite(bar_scene(k, width=bw), (W * s + 40, y + 22 + (H * s - 144) // 2))
    sheet.save(os.path.join(HERE, "2-every-tree.png"))

    # 3. The animation bar alone, before/after for the default.
    sheet = Image.new("RGBA", (bw + 40, 2 * 144 + 100), bgc)
    dr = ImageDraw.Draw(sheet)
    old_bar = anim.background_woodcutting()
    img = Image.new("RGBA", (bw, 144))
    for x in range(0, bw, 384):
        img.alpha_composite(old_bar.resize((384, 144), Image.NEAREST), (x, 0))
    label(dr, (20, 14), "Animation bar BEFORE", 16)
    sheet.alpha_composite(img, (20, 38))
    label(dr, (20, 196), "AFTER (Normal tree)", 16)
    sheet.alpha_composite(bar_scene("tree_normal", width=bw), (20, 220))
    sheet.save(os.path.join(HERE, "3-bar-before-after.png"))
    print("done")


if __name__ == "__main__":
    main()
