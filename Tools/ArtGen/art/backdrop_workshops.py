"""Skill backdrops for the processing skills, all indoors (backdrops.py)."""

from PIL import Image, ImageDraw

from .core import hexc
from .backdrop_kit import H, W, bricks, glow, lantern, planks, vgrad, window, wn, wx


def _floor(d, top, cols, rng, step=12):
    """Floor boards or flagstones from top to the bottom edge."""
    d.rectangle([0, top, W, H], fill=hexc(cols[0]))
    d.line([0, top, W, top], fill=hexc("#120c08"))
    for y in range(top + 1, H, 5):
        off = rng.randint(0, step)
        for x in range(-off, W, step):
            d.line([x, y, x, y + 4], fill=hexc(cols[1]))
        d.line([0, y + 4, W, y + 4], fill=hexc(cols[1]))


def _fire(img, cx, base, w, rng):
    """Flames in a hearth: tongues of red, orange and yellow, embers below, with a big warm glow."""
    glow(img, cx, base - 6, (255, 140, 50), 1.8)
    d = ImageDraw.Draw(img)
    d.rectangle([cx - w, base - 2, cx + w, base], fill=hexc("#5a1e0e"))
    for k in range(-w + 1, w):
        if rng.random() < 0.5:
            d.point((cx + k, base - 1), fill=hexc("#ff8a2a"))
    for col, hmax, shrink in (("#c8401a", 12, 0), ("#f07a24", 9, 1), ("#ffd060", 5, 3)):
        for k in range(-w + shrink + 1, w - shrink, 2):
            h = rng.randint(hmax // 2, hmax)
            d.polygon([(cx + k - 1, base - 2), (cx + k, base - 2 - h), (cx + k + 2, base - 2)], fill=hexc(col))


def _shelf(d, x0, x1, y):
    d.rectangle([x0, y, x1, y + 2], fill=hexc("#6a4a2a"))
    d.line([x0, y, x1, y], fill=hexc("#8a6440"))
    d.line([x0, y + 3, x1, y + 3], fill=hexc("#1a120b"))
    for bx in (x0 + 3, x1 - 3):
        d.polygon([(bx - 1, y + 3), (bx + 1, y + 3), (bx, y + 7)], fill=hexc("#4a3018"))


def _jar(d, x, base, col, h=7, w=5):
    d.rectangle([x, base - h, x + w - 1, base - 1], fill=hexc(col))
    d.line([x, base - h, x, base - 1], fill=tuple(min(255, int(v * 1.3)) for v in hexc(col)[:3]) + (255,))
    d.rectangle([x + 1, base - h - 2, x + w - 2, base - h - 1], fill=hexc("#8a6a48"))


def smithing(rng):
    """A forge: stone walls, a hearth with a roaring fire under a hood, bellows, an anvil on a stump with a hammer,
    sparks, tools on the wall, a quench barrel and a stack of bars."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    bricks(d, 0, 0, W, 128, ["#3a3430", "#342e2a", "#2e2926", "#3e3632"], "#1a1614", rng, 14, 6)
    fx = wx(80)  # the hearth
    d.polygon([(fx - 34, 70), (fx + 34, 70), (fx + 16, 0), (fx - 16, 0)], fill=hexc("#2a2420"))
    d.line([fx - 34, 70, fx + 34, 70], fill=hexc("#4a4038"))
    d.line([fx - 34, 71, fx + 34, 71], fill=hexc("#120e0c"))
    bricks(d, fx - 30, 96, fx + 30, 128, ["#4a3e36", "#423830", "#4e423a"], "#1a1614", rng, 9, 4)
    d.rectangle([fx - 18, 104, fx + 18, 126], fill=hexc("#1a0e08"))
    _fire(img, fx, 126, 16, rng)
    d = ImageDraw.Draw(img)
    d.line([fx - 30, 96, fx + 30, 96], fill=hexc("#6a5a4e"))
    # bellows by the hearth
    bx = fx - 46
    d.polygon([(bx - 6, 106), (bx + 10, 110), (bx + 10, 112), (bx - 6, 110)], fill=hexc("#6a4426"))  # top board
    d.polygon([(bx - 6, 122), (bx + 10, 116), (bx + 10, 118), (bx - 6, 124)], fill=hexc("#5a3a20"))  # bottom board
    d.polygon([(bx - 5, 110), (bx + 10, 112), (bx + 10, 116), (bx - 5, 122)], fill=hexc("#3a2414"))  # leather
    for k in range(3):
        d.line([bx - 2 + k * 4, 111, bx - 2 + k * 4, 120 - k], fill=hexc("#24170c"))
    d.line([bx - 12, 104, bx - 6, 107], fill=hexc("#6a4426"), width=2)  # handles
    d.line([bx - 12, 125, bx - 6, 123], fill=hexc("#6a4426"), width=2)
    d.rectangle([bx + 10, 113, bx + 16, 115], fill=hexc("#4a4e54"))  # nozzle
    # tools hanging on the wall
    for k, (tx, kind) in enumerate(((wx(168), "tongs"), (wx(178), "hammer"), (wx(188), "tongs"), (wx(198), "hammer"))):
        d.point((tx, 44), fill=hexc("#8a8a8a"))
        if kind == "tongs":
            d.line([tx - 1, 45, tx - 2, 70], fill=hexc("#3a3e44"))
            d.line([tx + 1, 45, tx + 2, 70], fill=hexc("#4a4e54"))
        else:
            d.line([tx, 45, tx, 68], fill=hexc("#6a4426"), width=2)
            d.rectangle([tx - 4, 64, tx + 4, 69], fill=hexc("#4a4e54"))
            d.line([tx - 4, 64, tx + 4, 64], fill=hexc("#7a7e84"))
    _floor(d, 128, ("#2a2420", "#201a16"), rng, 16)
    # anvil on a stump, a hammer resting, sparks
    ax = wx(132)
    d.rectangle([ax - 7, 116, ax + 7, 136], fill=hexc("#4a3420"))
    d.line([ax - 7, 116, ax - 7, 136], fill=hexc("#6a4c2c"))
    d.polygon([(ax - 14, 104), (ax + 12, 104), (ax + 18, 101), (ax + 12, 108), (ax + 5, 109), (ax + 5, 116),
               (ax - 6, 116), (ax - 6, 109), (ax - 12, 108)], fill=hexc("#3e4248"))
    d.line([ax - 14, 104, ax + 12, 104], fill=hexc("#8a9098"))
    d.line([ax + 12, 104, ax + 18, 101], fill=hexc("#8a9098"))
    d.rectangle([ax - 6, 101, ax + 4, 103], fill=hexc("#e8702a"))  # a glowing bar on it
    d.line([ax - 6, 101, ax + 4, 101], fill=hexc("#ffd060"))
    glow(img, ax, 100, (255, 140, 60), 0.6)
    d = ImageDraw.Draw(img)
    d.line([ax + 6, 98, ax + 20, 90], fill=hexc("#6a4426"), width=2)
    d.rectangle([ax + 2, 95, ax + 8, 99], fill=hexc("#4a4e54"))
    for _ in range(14):
        sx, sy = ax + rng.randint(-14, 14), 100 - rng.randint(2, 18)
        d.point((sx, sy), fill=hexc(rng.choice(["#ffd060", "#ff8a2a", "#fff0a0"])))
    # quench barrel and bars
    qx = wx(176)
    d.rounded_rectangle([qx, 112, qx + 16, 134], radius=3, fill=hexc("#5a3a20"))
    for y in (115, 131):
        d.line([qx, y, qx + 16, y], fill=hexc("#3a3a3e"))
    d.ellipse([qx + 1, 110, qx + 15, 114], fill=hexc("#2a4a5a"))
    d.line([qx + 4, 111, qx + 9, 111], fill=hexc("#6a9aaa"))
    for row, n_ in enumerate((4, 3, 2)):
        for k in range(n_):
            x0 = wx(206) + k * 8 + row * 4
            y0 = 133 - row * 3
            d.polygon([(x0, y0), (x0 + 7, y0), (x0 + 6, y0 - 3), (x0 + 1, y0 - 3)], fill=hexc("#b87a44"))
            d.line([x0 + 1, y0 - 3, x0 + 6, y0 - 3], fill=hexc("#e0a870"))
    return img


def cooking(rng):
    """An inn kitchen: brick walls, a hearth with a pot of stew over the fire, a beam hung with herbs and garlic,
    shelves of jars and pots, and a table with bread, cheese and a fish."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    bricks(d, 0, 0, W, 128, ["#5a3a2a", "#4e3224", "#62402e", "#563626"], "#2a1a12", rng, 12, 5)
    d.rectangle([0, 14, W, 19], fill=hexc("#3a2414"))  # beam
    d.line([0, 14, W, 14], fill=hexc("#5a3a20"))
    for k in range(wn(11)):
        hx = 12 + k * (W - 24) // max(1, wn(11) - 1)
        d.line([hx, 20, hx, 26], fill=hexc("#8a7a5a"))
        if k % 3 == 0:  # garlic
            for gy in (28, 33):
                d.ellipse([hx - 2, gy - 2, hx + 2, gy + 2], fill=hexc("#e8e0d0"))
        else:  # herb bundles
            d.polygon([(hx - 3, 26), (hx + 3, 26), (hx + 1, 38), (hx - 1, 38)], fill=hexc(rng.choice(["#4a6a2c", "#5a7a34", "#6a5a2c"])))
    hx = wx(84)  # the hearth
    d.rectangle([hx - 34, 60, hx + 34, 128], fill=hexc("#5a5048"))
    bricks(d, hx - 32, 62, hx + 32, 128, ["#6a5e54", "#625650", "#5a5048"], "#2a2420", rng, 9, 4)
    d.rectangle([hx - 38, 56, hx + 38, 61], fill=hexc("#4a3420"))
    d.line([hx - 38, 56, hx + 38, 56], fill=hexc("#7a5430"))
    d.rectangle([hx - 22, 82, hx + 22, 128], fill=hexc("#140a06"))
    d.pieslice([hx - 22, 72, hx + 22, 92], 180, 360, fill=hexc("#140a06"))
    _fire(img, hx, 126, 14, rng)
    d = ImageDraw.Draw(img)
    d.line([hx, 80, hx, 98], fill=hexc("#3a3a3e"))  # the pot on its hook
    d.ellipse([hx - 11, 96, hx + 11, 116], fill=hexc("#24242a"))
    d.rectangle([hx - 11, 96, hx + 11, 101], fill=hexc("#24242a"))
    d.line([hx - 11, 97, hx + 11, 97], fill=hexc("#4a4a54"))
    d.ellipse([hx - 9, 96, hx + 9, 99], fill=hexc("#8a5a2a"))
    d.point((hx - 3, 97), fill=hexc("#c8783a"))
    for _ in range(10):  # steam
        d.point((hx + rng.randint(-6, 6), rng.randint(80, 93)), fill=hexc("#8a7a70"))
    for k, ob in enumerate(("#d8d0c0", "#a8b4a0", "#c8a070")):  # plates on the mantel
        d.ellipse([hx - 26 + k * 18, 48, hx - 18 + k * 18, 56], fill=hexc(ob))
    # shelves of jars and pots
    sx0, sx1 = wx(162), wx(222)
    for sy in (52, 80):
        _shelf(d, sx0, sx1, sy)
        x = sx0 + 2
        while x < sx1 - 6:
            col = rng.choice(["#8a3a2a", "#4a6a3a", "#c8a050", "#5a6a8a", "#6a4a2a", "#a86a3a"])
            w = rng.randint(4, 7)
            _jar(d, x, sy, col, rng.randint(5, 10), w)
            x += w + rng.randint(1, 3)
    window(img, wx(130), 36, 14, 18, light="#a8c0d0", frame="#3a2414")
    d = ImageDraw.Draw(img)
    _floor(d, 128, ("#3a2a1c", "#2a1e14"), rng, 20)
    # the table with food on it
    tx0, tx1, ty = wx(150), wx(214), 116
    d.rectangle([tx0, ty, tx1, ty + 3], fill=hexc("#7a5430"))
    d.line([tx0, ty, tx1, ty], fill=hexc("#a87a48"))
    for lx in (tx0 + 3, tx1 - 5):
        d.rectangle([lx, ty + 4, lx + 2, 138], fill=hexc("#4a3018"))
    d.ellipse([tx0 + 6, ty - 7, tx0 + 20, ty + 1], fill=hexc("#c8843a"))
    d.line([tx0 + 9, ty - 5, tx0 + 12, ty - 3], fill=hexc("#e8b060"))
    d.line([tx0 + 14, ty - 6, tx0 + 17, ty - 4], fill=hexc("#e8b060"))
    d.polygon([(tx0 + 26, ty), (tx0 + 36, ty), (tx0 + 36, ty - 6)], fill=hexc("#e8c860"))
    d.point((tx0 + 33, ty - 2), fill=hexc("#c8a040"))
    fx = tx0 + 42
    d.polygon([(fx, ty - 2), (fx + 12, ty - 4), (fx + 16, ty - 2), (fx + 12, ty)], fill=hexc("#8aa8b8"))
    d.polygon([(fx, ty - 2), (fx - 4, ty - 5), (fx - 4, ty + 1)], fill=hexc("#6a8898"))
    d.point((fx + 13, ty - 3), fill=hexc("#1a2028"))
    return img


def crafting(rng):
    """A carver's workshop: plank walls, a window, a pegboard of tools, a workbench with a vise, shavings and a
    half-carved totem, a barrel of offcuts and a lantern."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    planks(d, 0, 0, W, 128, ["#4a3420", "#523a24", "#46301c", "#4e3622"], rng, 10)
    window(img, wx(36), 34, 20, 22, light="#9ab8c0", frame="#2a1c10")
    d = ImageDraw.Draw(img)
    # pegboard with tool outlines
    px0, px1 = wx(96), wx(156)
    d.rectangle([px0, 30, px1, 76], fill=hexc("#7a6040"))
    d.rectangle([px0, 30, px1, 76], outline=hexc("#3a2614"))
    for y in range(34, 76, 5):
        for x in range(px0 + 3, px1, 5):
            d.point((x, y), fill=hexc("#5a4428"))
    t = px0 + 8  # saw
    d.polygon([(t, 38), (t + 24, 42), (t + 24, 48), (t, 46)], fill=hexc("#9aa0a8"))
    for k in range(t, t + 24, 2):
        d.point((k, 47 - (k - t) // 12), fill=hexc("#6a7078"))
    d.rectangle([t - 6, 38, t, 47], fill=hexc("#7a4a28"))
    for k in range(4):  # chisels
        cx = px0 + 40 + k * 6
        d.line([cx, 36, cx, 44], fill=hexc("#8a5a30"), width=2)
        d.line([cx, 45, cx, 50], fill=hexc("#a0a8b0"))
    d.rectangle([px0 + 10, 56, px0 + 22, 62], fill=hexc("#8a6038"))  # mallet
    d.line([px0 + 16, 62, px0 + 16, 72], fill=hexc("#6a4426"), width=2)
    d.line([px0 + 32, 56, px0 + 50, 70], fill=hexc("#5a6068"), width=2)  # square
    d.line([px0 + 32, 56, px0 + 32, 70], fill=hexc("#5a6068"), width=2)
    lantern(img, wx(176), 20, (140, 230, 210))
    d = ImageDraw.Draw(img)
    _floor(d, 128, ("#2e2016", "#22180e"), rng, 18)
    # the workbench
    bx0, bx1, by = wx(84), wx(176), 104
    d.rectangle([bx0, by, bx1, by + 5], fill=hexc("#8a6038"))
    d.line([bx0, by, bx1, by], fill=hexc("#b08050"))
    d.line([bx0, by + 6, bx1, by + 6], fill=hexc("#2a1a0e"))
    for lx in (bx0 + 3, bx1 - 6):
        d.rectangle([lx, by + 6, lx + 3, 136], fill=hexc("#5a3a20"))
    d.rectangle([bx0 + 2, 124, bx1 - 2, 126], fill=hexc("#5a3a20"))
    d.rectangle([bx0 + 10, by - 6, bx0 + 20, by], fill=hexc("#4a4e54"))  # vise
    d.rectangle([bx0 + 13, by - 10, bx0 + 17, by - 6], fill=hexc("#c8a070"))
    d.line([bx0 + 6, by - 3, bx0 + 10, by - 3], fill=hexc("#7a7e84"))
    tx = bx0 + 46  # half-carved totem
    d.rectangle([tx - 5, by - 26, tx + 5, by], fill=hexc("#a87a48"))
    d.line([tx - 5, by - 26, tx - 5, by], fill=hexc("#c89a60"))
    for fy, c in ((by - 22, "#5fb0a0"), (by - 12, "#c84a3a")):
        d.point((tx - 2, fy), fill=hexc("#2a1a0e"))
        d.point((tx + 2, fy), fill=hexc("#2a1a0e"))
        d.line([tx - 2, fy + 3, tx + 2, fy + 3], fill=hexc(c))
    d.polygon([(tx - 7, by - 26), (tx + 7, by - 26), (tx, by - 31)], fill=hexc("#8a6038"))
    for _ in range(16):  # shavings
        sx = rng.randint(bx0 + 24, bx1 - 4)
        d.point((sx, by - 1), fill=hexc(rng.choice(["#e0b878", "#c89a60"])))
        if rng.random() < 0.4:
            d.point((sx + rng.randint(-8, 8), rng.randint(130, 140)), fill=hexc("#c89a60"))
    d.line([bx1 - 22, by - 2, bx1 - 8, by - 4], fill=hexc("#9aa0a8"))  # a knife
    d.line([bx1 - 26, by - 1, bx1 - 22, by - 2], fill=hexc("#6a4426"), width=2)
    rx = wx(198)  # barrel of offcuts
    d.rounded_rectangle([rx, 112, rx + 16, 136], radius=3, fill=hexc("#5a3a20"))
    for y in (116, 132):
        d.line([rx, y, rx + 16, y], fill=hexc("#3a3a3e"))
    for k, h in enumerate((14, 20, 10, 17)):
        d.rectangle([rx + 2 + k * 3, 112 - h, rx + 4 + k * 3, 112], fill=hexc(rng.choice(["#a87a48", "#8a6038", "#c89a60"])))
    return img


def fletching(rng):
    """A bowyer's workshop: plank walls, bows hung on pegs, a quiver, a jar of feathers, a bench of arrow shafts
    and a bundle of staves, with a target leaning in the corner."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    planks(d, 0, 0, W, 128, ["#5a4428", "#62492c", "#564026", "#5e462a"], rng, 10)
    window(img, wx(186), 30, 18, 20, light="#a8c0c8", frame="#2a1c10")
    d = ImageDraw.Draw(img)
    for k in range(4):  # bows on pegs
        bx = wx(70) + k * 18
        d.point((bx, 30), fill=hexc("#8a8a8a"))
        d.arc([bx - 6, 30, bx + 6, 76], 270, 90, fill=hexc(rng.choice(["#8a5a2a", "#a87038", "#6a4426"])), width=2)
        d.line([bx, 32, bx, 74], fill=hexc("#d8d0b8"))
    qx = wx(140)  # quiver
    d.line([qx - 4, 36, qx + 4, 36], fill=hexc("#8a8a8a"))
    d.polygon([(qx - 5, 44), (qx + 5, 40), (qx + 9, 70), (qx - 1, 74)], fill=hexc("#6a3e22"))
    d.line([qx - 5, 44, qx - 1, 74], fill=hexc("#8a5a30"))
    for k in range(4):
        ax = qx - 3 + k * 2
        d.line([ax, 42 - k, ax - 1, 32 - k], fill=hexc("#c8b080"))
        d.point((ax - 1, 31 - k), fill=hexc(["#d84a3a", "#e8e0d0", "#4a6a9a", "#d8b040"][k]))
    _floor(d, 128, ("#2e2216", "#22180e"), rng, 18)
    bx0, bx1, by = wx(70), wx(150), 108  # bench with shafts and feathers
    d.rectangle([bx0, by, bx1, by + 4], fill=hexc("#8a6038"))
    d.line([bx0, by, bx1, by], fill=hexc("#b08050"))
    for lx in (bx0 + 3, bx1 - 6):
        d.rectangle([lx, by + 5, lx + 3, 136], fill=hexc("#5a3a20"))
    for k in range(7):
        d.line([bx0 + 8, by - 1 - k, bx0 + 44, by - 2 - k], fill=hexc("#c8b080" if k % 2 else "#b09868"))
    jx = bx0 + 54
    d.rectangle([jx, by - 9, jx + 7, by - 1], fill=hexc("#6a8a9a"))
    d.line([jx, by - 9, jx, by - 1], fill=hexc("#9ab8c8"))
    for k, c in enumerate(("#e8e0d0", "#d84a3a", "#e8e0d0", "#4a6a9a", "#d8b040")):
        fx = jx + 1 + k
        d.line([fx, by - 9, fx - 2 + k, by - 17 - (k % 2) * 2], fill=hexc(c))
    sx = wx(40)  # bundle of staves leaning
    for k in range(5):
        d.line([sx + k * 2, 134, sx + 8 + k * 3, 70 + k * 2], fill=hexc(rng.choice(["#a87a48", "#8a6038", "#c89a60"])), width=2)
    d.line([sx + 2, 112, sx + 14, 112], fill=hexc("#8a7a5a"))
    tx, ty = wx(196), 112  # target in the corner
    d.line([tx - 8, 136, tx - 2, ty], fill=hexc("#5a3a20"), width=2)
    d.line([tx + 8, 136, tx + 2, ty], fill=hexc("#5a3a20"), width=2)
    for r, c in ((14, "#d8c8a0"), (11, "#c83a3a"), (8, "#d8c8a0"), (5, "#c83a3a"), (2, "#e8c040")):
        d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=hexc(c))
    d.line([tx + 3, ty - 2, tx + 12, ty - 8], fill=hexc("#c8b080"))
    d.point((tx + 12, ty - 9), fill=hexc("#e8e0d0"))
    return img


def inscription(rng):
    """A scriptorium at night: blue-grey stone, an arched window with the moon, a tall bookshelf, a desk with an open
    book, ink and quill, candles, stacked scrolls, and glyphs glowing in the air."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    bricks(d, 0, 0, W, 128, ["#2e3244", "#34384a", "#2a2e3e", "#30344a"], "#181a24", rng, 14, 6)
    wx0 = wx(150)  # arched window
    d.rectangle([wx0 - 1, 30, wx0 + 23, 80], fill=hexc("#3a3e52"))
    d.pieslice([wx0 - 1, 18, wx0 + 23, 42], 180, 360, fill=hexc("#3a3e52"))
    d.rectangle([wx0 + 2, 30, wx0 + 20, 78], fill=hexc("#16203a"))
    d.pieslice([wx0 + 2, 21, wx0 + 20, 39], 180, 360, fill=hexc("#16203a"))
    for _ in range(6):
        d.point((wx0 + rng.randint(4, 18), rng.randint(26, 74)), fill=hexc("#a8b0d0"))
    d.ellipse([wx0 + 12, 34, wx0 + 18, 40], fill=hexc("#e0e0f0"))
    d.line([wx0 + 11, 22, wx0 + 11, 78], fill=hexc("#3a3e52"))
    d.line([wx0 + 2, 52, wx0 + 20, 52], fill=hexc("#3a3e52"))
    d.line([wx0 - 3, 81, wx0 + 25, 81], fill=hexc("#4a4e62"))
    # tall bookshelf
    b0, b1 = wx(30), wx(70)
    d.rectangle([b0, 10, b1, 128], fill=hexc("#3a2414"))
    for sy in range(16, 126, 22):
        d.rectangle([b0 + 3, sy, b1 - 3, sy + 18], fill=hexc("#1e140c"))
        x = b0 + 4
        while x < b1 - 5:
            w, h = rng.randint(2, 4), rng.randint(12, 18)
            c = hexc(rng.choice(["#7a2a2a", "#2a4a6a", "#3a5a2a", "#6a5a2a", "#4a2a5a", "#8a6a3a"]))
            d.rectangle([x, sy + 18 - h, x + w - 1, sy + 17], fill=c)
            d.point((x, sy + 18 - h + 2), fill=hexc("#c8a050"))
            x += w + (1 if rng.random() < 0.3 else 0)
        d.line([b0 + 3, sy + 18, b1 - 3, sy + 18], fill=hexc("#5a3a20"))
    _floor(d, 128, ("#24263a", "#1a1c2a"), rng, 18)
    # the desk
    dx0, dx1, dy = wx(92), wx(140), 108
    d.rectangle([dx0, dy, dx1, dy + 4], fill=hexc("#5a3a20"))
    d.line([dx0, dy, dx1, dy], fill=hexc("#7a5430"))
    d.rectangle([dx0 + 2, dy + 5, dx0 + 22, 136], fill=hexc("#4a2e18"))
    for k in range(3):
        d.line([dx0 + 4, dy + 10 + k * 8, dx0 + 20, dy + 10 + k * 8], fill=hexc("#2a1a0e"))
        d.point((dx0 + 12, dy + 13 + k * 8), fill=hexc("#c8a050"))
    d.rectangle([dx1 - 4, dy + 5, dx1 - 2, 136], fill=hexc("#4a2e18"))
    ox = (dx0 + dx1) // 2  # the open book
    d.polygon([(ox - 16, dy - 1), (ox, dy - 3), (ox, dy - 11), (ox - 15, dy - 9)], fill=hexc("#e8e0c8"))
    d.polygon([(ox + 16, dy - 1), (ox, dy - 3), (ox, dy - 11), (ox + 15, dy - 9)], fill=hexc("#d8d0b8"))
    for k in range(3):
        d.line([ox - 13, dy - 8 + k * 2, ox - 3, dy - 9 + k * 2], fill=hexc("#6a6a8a"))
        d.line([ox + 3, dy - 9 + k * 2, ox + 13, dy - 8 + k * 2], fill=hexc("#6a6a8a"))
    d.point((ox - 8, dy - 4), fill=hexc("#6f86d6"))
    d.point((ox + 8, dy - 4), fill=hexc("#6f86d6"))
    ix = dx1 - 10  # ink and quill
    d.rectangle([ix, dy - 5, ix + 4, dy - 1], fill=hexc("#1a1a2a"))
    d.line([ix + 2, dy - 4, ix + 8, dy - 16], fill=hexc("#e8e0d0"))
    d.line([ix + 4, dy - 8, ix + 8, dy - 16], fill=hexc("#c8c0b0"))
    for cx in (dx0 + 4, dx0 + 9):  # candles
        glow(img, cx, dy - 12, (255, 200, 120), 0.6)
        d = ImageDraw.Draw(img)
        d.rectangle([cx - 1, dy - 8, cx + 1, dy - 1], fill=hexc("#e8e0c8"))
        d.point((cx, dy - 10), fill=hexc("#ffd060"))
        d.point((cx, dy - 9), fill=hexc("#ff9a40"))
    for k in range(3):  # scrolls stacked on the floor
        sy = 134 - k * 4
        d.rectangle([wx(178) + k * 2, sy - 3, wx(178) + 16 + k * 2, sy], fill=hexc("#d8c8a0"))
        d.ellipse([wx(178) + 14 + k * 2, sy - 3, wx(178) + 18 + k * 2, sy], fill=hexc("#b8a880"))
    # glyphs glowing in the air
    for _ in range(wn(7)):
        gx, gy = rng.randint(wx(80), wx(220)), rng.randint(30, 96)
        glow(img, gx, gy, (111, 134, 214), 0.35)
        d = ImageDraw.Draw(img)
        shape = rng.choice((((-2, 0), (2, 0), (0, -3), (0, 2)), ((-2, -2), (2, 2), (-2, 2), (2, -2)), ((-2, 1), (0, -3), (2, 1), (-2, 1))))
        d.line([(gx + a, gy + b) for a, b in shape], fill=hexc("#a8b8f0"))
    return img


def devotion(rng):
    """A temple at night: dark stone walls between pillars, a tall statue of a god with arms raised in the middle,
    two braziers burning beside a stone altar, flagstones, and embers drifting up."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    bricks(d, 0, 0, W, 128, ["#2e2428", "#342a2e", "#2a2024", "#302628"], "#160e10", rng, 16, 7)
    for px in (wx(24), wx(84), wx(348), wx(408)):  # pillars
        d.rectangle([px - 7, 8, px + 7, 128], fill=hexc("#4a3e40"))
        d.rectangle([px - 9, 4, px + 9, 10], fill=hexc("#5a4e50"))
        d.rectangle([px - 9, 122, px + 9, 128], fill=hexc("#5a4e50"))
        for k in (-3, 2):
            d.line([px + k, 12, px + k, 120], fill=hexc("#3a3032"))
    cx = W // 2  # the statue on its plinth
    d.rectangle([cx - 22, 104, cx + 22, 128], fill=hexc("#4e4446"))
    d.line([cx - 22, 104, cx + 22, 104], fill=hexc("#6a5e60"))
    d.rectangle([cx - 9, 46, cx + 9, 104], fill=hexc("#463c3e"))  # robe
    d.polygon([(cx - 9, 104), (cx - 15, 104), (cx - 9, 60)], fill=hexc("#463c3e"))
    d.polygon([(cx + 9, 104), (cx + 15, 104), (cx + 9, 60)], fill=hexc("#463c3e"))
    d.ellipse([cx - 8, 28, cx + 8, 46], fill=hexc("#4e4446"))  # head
    d.line([cx - 9, 54, cx - 26, 26], fill=hexc("#463c3e"), width=5)  # arms raised
    d.line([cx + 9, 54, cx + 26, 26], fill=hexc("#463c3e"), width=5)
    glow(img, cx, 24, (255, 200, 120), 1.2)  # a halo of light behind the head
    d = ImageDraw.Draw(img)
    _floor(d, 128, ("#2a2224", "#1c1618"), rng, 20)
    ax = cx  # the altar in front of the statue
    d.rectangle([ax - 26, 118, ax + 26, 140], fill=hexc("#5a5052"))
    d.line([ax - 26, 118, ax + 26, 118], fill=hexc("#7a6e70"))
    d.rectangle([ax - 4, 119, ax + 4, 140], fill=hexc("#8a3448"))
    for bx in (wx(150), wx(282)):  # braziers
        d.polygon([(bx - 8, 112), (bx + 8, 112), (bx + 4, 120), (bx - 4, 120)], fill=hexc("#3a3236"))
        d.rectangle([bx - 1, 120, bx + 1, 138], fill=hexc("#3a3236"))
        d.line([bx - 6, 138, bx + 6, 138], fill=hexc("#3a3236"), width=2)
        _fire(img, bx, 112, 6, rng)
        d = ImageDraw.Draw(img)
    for _ in range(wn(14)):  # embers drifting up
        d.point((rng.randint(wx(120), wx(312)), rng.randint(20, 100)), fill=hexc(rng.choice(["#ffd060", "#ff8a2a", "#e0603a"])))
    return img


def herblore(rng):
    """An apothecary's cellar: dark stone walls, shelves of coloured jars on both sides, herbs hung from a beam, a big
    cauldron bubbling green over a fire in the middle and a worktable with a mortar beside it."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    bricks(d, 0, 0, W, 128, ["#262228", "#2c272e", "#221e24", "#2a2428"], "#141014", rng, 16, 7)
    d.rectangle([0, 6, W, 11], fill=hexc("#3e2e20"))  # beam
    jar = ["#c23a5a", "#4ec0e0", "#6ea43c", "#f0b03a", "#a07ad2", "#5ad2a0", "#b8d2fa"]
    for x in range(wx(8), W, 22):  # herb bundles
        d.line([x, 11, x, 18], fill=hexc("#7a6a4a"))
        d.polygon([(x - 5, 18), (x + 5, 18), (x + 1, 34), (x - 1, 34)], fill=hexc(rng.choice(["#3e6a34", "#4e7a3e", "#5a4a7a", "#3a5a44"])))
    for sx in (wx(12), wx(160)):  # shelves of jars
        for sy in (60, 92):
            d.rectangle([sx, sy, sx + wx(68), sy + 3], fill=hexc("#4a3220"))
            x = sx + 4
            while x < sx + wx(64):
                w, h = rng.choice((6, 8, 10)), rng.choice((9, 12, 15))
                d.rectangle([x, sy - h, x + w, sy - 1], fill=hexc("#5a6a72"))
                d.rectangle([x + 1, sy - h + 4, x + w - 1, sy - 1], fill=hexc(rng.choice(jar)))
                d.rectangle([x + 2, sy - h - 2, x + w - 2, sy - h], fill=hexc("#6a4a2a"))
                x += w + rng.choice((2, 3, 5))
    _floor(d, 128, ("#241e20", "#181416"), rng, 20)
    cx = W // 2  # the cauldron on its fire
    _fire(img, cx, 140, 14, rng)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 30, 98, cx + 30, 140], fill=hexc("#1e1c22"))
    d.rectangle([cx - 33, 98, cx + 33, 103], fill=hexc("#38363e"))
    d.ellipse([cx - 27, 95, cx + 27, 106], fill=hexc("#4ac07a"))
    glow(img, cx, 96, (120, 230, 150), 1.0)
    d = ImageDraw.Draw(img)
    for _ in range(wn(10)):  # bubbles drifting up
        bx, by, r = cx + rng.randint(-22, 22), rng.randint(40, 92), rng.randint(1, 3)
        d.ellipse([bx - r, by - r, bx + r, by + r], outline=hexc("#9ae8a0"))
    tx = wx(178)  # the worktable with its mortar
    d.rectangle([tx - 30, 118, tx + 30, 122], fill=hexc("#5a3b1f"))
    for lx in (tx - 26, tx + 24):
        d.rectangle([lx, 122, lx + 3, 140], fill=hexc("#3e2814"))
    d.pieslice([tx - 12, 106, tx + 6, 124], 180, 360, fill=hexc("#7a746c"))
    d.line([tx, 102, tx - 4, 114], fill=hexc("#a8a094"), width=3)
    return img


def construction(rng):
    """A carpenter's workshop: board walls with a tool rack (saws, a square, hammers), a window of daylight, stacks of
    planks against the wall, a half-built frame and a plank across two sawhorses, sawdust on the floor."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    planks(d, 0, 0, W, 128, ["#4a3626", "#45321f", "#503a28", "#3e2c1e"], rng, 11)
    d.rectangle([0, 6, W, 11], fill=hexc("#33241a"))  # beam
    window(img, wx(108), 24, 30, 26, light="#9cc0e0")
    d = ImageDraw.Draw(img)
    d.rectangle([wx(12), 34, wx(84), 37], fill=hexc("#3a2818"))  # the tool rack
    for k, x in enumerate(range(wx(16), wx(82), 24)):
        if k % 2 == 0:  # a saw
            d.polygon([(x, 38), (x + 18, 38), (x + 16, 46), (x + 2, 44)], fill=hexc("#aab4c0"))
            d.rectangle([x + 17, 37, x + 21, 44], fill=hexc("#7a5130"))
        else:  # a hammer
            d.rectangle([x + 6, 38, x + 8, 56], fill=hexc("#7a5130"))
            d.rectangle([x + 2, 38, x + 12, 42], fill=hexc("#6a7078"))
    d.line([wx(190), 34, wx(190), 60], fill=hexc("#c8ccd0"), width=2)  # a square
    d.line([wx(190), 60, wx(204), 60], fill=hexc("#c8ccd0"), width=2)
    _floor(d, 128, ("#4a3a2a", "#33281c"), rng, 26)
    for k in range(7):  # planks leaning against the left wall
        x = wx(10) + k * 7
        d.polygon([(x, 128), (x + 5, 128), (x + 24, 52), (x + 19, 52)], fill=hexc(rng.choice(["#c99a5c", "#dcb47c", "#b8884a", "#d6cc8a"])))
    for y in range(126, 98, -5):  # a stack of boards on the right
        d.rectangle([wx(196), y - 4, wx(236), y], fill=hexc(rng.choice(["#c99a5c", "#dcb47c", "#e0b070"])))
        d.line([wx(196), y, wx(236), y], fill=hexc("#5a3b1f"))
    fx = wx(150)  # a half-built frame
    for x in (fx, fx + 40):
        d.rectangle([x, 64, x + 4, 128], fill=hexc("#b8884a"))
    d.rectangle([fx, 64, fx + 44, 68], fill=hexc("#c99a5c"))
    d.line([fx + 4, 124, fx + 40, 70], fill=hexc("#a87a44"), width=3)
    cx = W // 2 - wx(10)  # a plank across two sawhorses
    for sx in (cx - 30, cx + 30):
        d.line([sx - 10, 140, sx, 116], fill=hexc("#5a3b1f"), width=3)
        d.line([sx + 10, 140, sx, 116], fill=hexc("#7a5130"), width=3)
    d.rectangle([cx - 48, 110, cx + 48, 116], fill=hexc("#dcb47c"))
    d.line([cx - 48, 110, cx + 48, 110], fill=hexc("#f0d8a8"))
    for _ in range(wn(30)):  # sawdust
        d.point((rng.randint(0, W - 1), rng.randint(130, H - 1)), fill=hexc(rng.choice(["#e6c88a", "#c99a5c", "#f4e2b8"])))
    return img
