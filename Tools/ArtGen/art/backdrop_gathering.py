"""Skill backdrops for the gathering skills (backdrops.py)."""

from PIL import Image, ImageDraw

from .core import hexc
from .backdrop_kit import H, W, bricks, glow, hills, lantern, pine, planks, round_tree, vgrad, window, wn, wx

# skill id -> the moving bits on its scene (backdrop_fx.py), filled in as each scene is drawn.
FX = {}

def _log_end(d, cx, cy, r, rng):
    """A cut log seen end-on: dark outline, bark rim (lit top-left), pale wood with growth rings, pith and a crack."""
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            dist = (dx * dx + dy * dy) ** 0.5
            if dist > r + 0.4:
                continue
            lit = dx + dy < -r * 0.5
            if dist > r - 0.6:
                c = "#24170c"
            elif dist > r - 1.9:
                c = "#7a5430" if lit else "#4e321b"
            elif dist < 0.8:
                c = "#7a5430"
            elif abs(dist - r * 0.42) < 0.45 or abs(dist - r * 0.72) < 0.45:
                c = "#a8783f"
            elif lit:
                c = "#dcb274"
            elif dx + dy > r * 0.55:
                c = "#a87c48"
            else:
                c = "#c69a5c"
            d.point((cx + dx, cy + dy), fill=hexc(c))
    ang = rng.choice(((1, 0), (0, 1), (1, 1), (-1, 1)))
    for k in range(1, r - 1):
        d.point((cx + ang[0] * k, cy + ang[1] * k), fill=hexc("#6e4a28"))


def _side_log(d, x0, x1, cy, r, rng):
    """A log lying on its side: bark with grain lines, lit on top, its cut end on the right."""
    for y in range(cy - r, cy + r + 1):
        t = (y - (cy - r)) / (2 * r)
        c = "#24170c" if y in (cy - r, cy + r) else "#7a5430" if t < 0.3 else "#5a3a20" if t < 0.7 else "#3e2814"
        d.line([x0, y, x1, y], fill=hexc(c))
    for _ in range((x1 - x0) // 3):
        x, y = rng.randint(x0 + 1, x1 - 4), rng.randint(cy - r + 2, cy + r - 2)
        d.line([x, y, x + rng.randint(2, 4), y], fill=hexc("#33200f"))
    d.line([x0, cy - r + 1, x0, cy + r - 1], fill=hexc("#24170c"))
    _log_end(d, x1, cy, r, rng)


def _shaded_pine(d, x, base, h, col, lit):
    """A pine with a lit left edge: drawn once in the lit colour a pixel left, then in its own colour."""
    pine(d, x - 1, base, h, hexc(lit))
    pine(d, x, base, h, hexc(col))


def _trunk(d, x, w, bottom, rng):
    """A near tree whose trunk runs out of the top: bark streaks, a lit left edge, roots at its foot."""
    for i in range(w):
        c = "#3c2e20" if i == 0 else "#2e2318" if i < w - 2 else "#1f1810"
        d.line([x + i, 0, x + i, bottom], fill=hexc(c))
    for _ in range(14):
        bx, by = x + rng.randint(1, w - 2), rng.randint(0, bottom - 6)
        d.line([bx, by, bx, by + rng.randint(3, 7)], fill=hexc("#1a140d"))
    d.polygon([(x - 5, bottom + 1), (x + 1, bottom - 7), (x + 2, bottom + 1)], fill=hexc("#2a2016"))
    d.polygon([(x + w - 2, bottom + 1), (x + w - 1, bottom - 6), (x + w + 5, bottom + 1)], fill=hexc("#1f1810"))


def _fern(d, x, y, rng):
    for dx in (-4, -2, 0, 2, 4):
        d.line([x, y, x + dx, y - 5 + abs(dx) // 2], fill=hexc(rng.choice(["#3b5a2c", "#2f4a24"])))


def _mushroom(d, x, y):
    d.line([x, y, x, y - 1], fill=hexc("#d8c8a8"))
    d.line([x - 1, y - 2, x + 1, y - 2], fill=hexc("#b83a2a"))
    d.point((x, y - 3), fill=hexc("#b83a2a"))
    d.point((x - 1, y - 2), fill=hexc("#f0e0d0"))


def woodcutting(rng):
    """A forest: two layers of pines with lit edges, near trunks, a stump with an axe in it and a stacked log pile
    between posts, ferns, mushrooms, wood chips and light shafts."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#22311f", "#141a12")
    d = ImageDraw.Draw(img)
    for _ in range(wn(6)):  # light through gaps in the canopy
        x, y = rng.randint(0, W), rng.randint(-6, 14)
        d.ellipse([x - 14, y - 6, x + 14, y + 6], fill=hexc("#2b3d27"))
    shafts = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shafts)
    for x in (wx(30), wx(75), wx(120), wx(165), wx(210)):
        sd.polygon([(x, 0), (x + 14, 0), (x + 44, H), (x + 22, H)], fill=(240, 220, 150, 22))
    for col, lit, h, base, n in (("#2b3a2a", "#3a4d34", 60, 104, 9), ("#223021", "#2f432b", 80, 118, 7)):
        n = wn(n)
        for i in range(n):
            x = int((i + rng.random() * 0.6) * W / (n - 1)) - 10
            hh, b = h + rng.randint(-12, 12), base + rng.randint(-3, 3)
            if rng.random() < 0.7:
                _shaded_pine(d, x, b, hh, col, lit)
            else:
                round_tree(d, x, b, hh, hexc(col), rng)
        d.rectangle([0, base, W, H], fill=hexc(col))
    sx, lc = wx(36), wx(196)  # stump centre, log pile centre
    for x in (wx(14), wx(100), wx(150), wx(230)):  # near trunks, clear of the stump and the pile
        _trunk(d, x, rng.randint(7, 10), 131, rng)
    d.rectangle([0, 131, W, H], fill=hexc("#1c2415"))
    d.line([0, 131, W, 131], fill=hexc("#2a3a21"))
    for _ in range(wn(40)):  # soil specks and pebbles
        x, y = rng.randint(0, W), rng.randint(134, H - 1)
        d.point((x, y), fill=hexc(rng.choice(["#2a2418", "#33302a", "#151a10"])))
    img.alpha_composite(shafts)
    d = ImageDraw.Draw(img)
    for _ in range(wn(10)):
        x = rng.randint(0, W)
        if abs(x - sx) > 16 and abs(x - lc) > 34:
            _fern(d, x, 132, rng)
    for x in range(0, W, 2):  # grass tufts, two greens, a few flowers
        if rng.random() < 0.55:
            h = rng.randint(1, 4)
            d.line([x, 132, x + rng.choice((-1, 0, 1)), 132 - h], fill=hexc(rng.choice(["#2c4226", "#3a5a2e", "#24361f"])))
        if rng.random() < 0.03:
            d.point((x, 129), fill=hexc(rng.choice(["#d8c05a", "#e8e0d0", "#b8a0d8"])))
    for _ in range(wn(5)):
        x = rng.randint(4, W - 4)
        if abs(x - sx) > 14 and abs(x - lc) > 30:
            _mushroom(d, x, 133)

    # The stump: flared roots, shaded bark, rings on top, an axe bitten into it and chips around it.
    top, bot = 120, 136
    d.polygon([(sx - 14, bot), (sx - 9, bot - 6), (sx - 7, bot)], fill=hexc("#3e2a16"))
    d.polygon([(sx + 7, bot), (sx + 9, bot - 6), (sx + 14, bot)], fill=hexc("#2e1e10"))
    for i in range(-9, 10):
        c = "#6e4c2c" if i < -5 else "#56391f" if i < 3 else "#3e2816"
        d.line([sx + i, top + 3, sx + i, bot], fill=hexc(c))
        if i % 3 == 0:
            d.line([sx + i, top + 5 + (i % 2), sx + i, bot - 2], fill=hexc("#2e1e10"))
    d.line([sx - 10, top + 3, sx - 10, bot], fill=hexc("#24170c"))
    d.line([sx + 10, top + 3, sx + 10, bot], fill=hexc("#24170c"))
    d.ellipse([sx - 10, top - 1, sx + 10, top + 7], fill=hexc("#24170c"))
    d.ellipse([sx - 9, top, sx + 9, top + 6], fill=hexc("#c69a5c"))
    d.ellipse([sx - 6, top + 1, sx + 6, top + 5], outline=hexc("#a8783f"))
    d.ellipse([sx - 3, top + 2, sx + 3, top + 4], outline=hexc("#a8783f"))
    d.point((sx, top + 3), fill=hexc("#7a5430"))
    d.line([sx - 7, top + 1, sx - 3, top], fill=hexc("#dcb274"))
    d.line([sx + 1, top + 2, sx + 10, top - 12], fill=hexc("#24170c"), width=3)  # handle, outlined
    d.line([sx + 1, top + 2, sx + 10, top - 12], fill=hexc("#8a6038"), width=1)
    d.line([sx + 2, top + 1, sx + 10, top - 11], fill=hexc("#a87a48"))
    d.polygon([(sx - 4, top + 2), (sx - 3, top - 4), (sx + 4, top - 2), (sx + 3, top + 3)], fill=hexc("#24170c"))
    d.polygon([(sx - 3, top + 2), (sx - 2, top - 3), (sx + 3, top - 1), (sx + 2, top + 2)], fill=hexc("#8f9aa0"))
    d.line([sx - 3, top + 1, sx - 2, top - 3], fill=hexc("#dfe6ea"))
    for _ in range(9):
        x, y = sx + rng.randint(-18, 18), rng.randint(134, 140)
        if abs(x - sx) > 10:
            d.line([x, y, x + 1, y], fill=hexc(rng.choice(["#c69a5c", "#dcb274", "#a8783f"])))

    # The log pile: posts at each end, logs stacked 4-3-2, a long log lying in front on the left.
    r, step, rise, gy = 5, 10, 9, 139  # logs as wide as their spacing: each row sits in the dips of the one below
    for px in (lc - 22, lc + 22):
        d.rectangle([px, gy - 32, px + 1, gy], fill=hexc("#3a2614"))
        d.point((px, gy - 32), fill=hexc("#6e4c2c"))
        d.point((px + 1, gy - 32), fill=hexc("#6e4c2c"))
    for row, count in enumerate((4, 3, 2)):
        x0 = lc - (count - 1) * step // 2 - (1 if count % 2 == 0 else 0)
        for k in range(count):
            _log_end(d, x0 + k * step, gy - r - row * rise, r, rng)
    _side_log(d, lc - 64, lc - 34, gy - 4, 4, rng)

    for _ in range(wn(18)):  # drifting leaves and motes
        d.point((rng.randint(0, W), rng.randint(0, 110)), fill=hexc(rng.choice(["#6f8c3c", "#c9a24a", "#4f6e2e"])))
    return img


def mining(rng):
    """A mine tunnel: rough rock with ore veins, lanterns on hooks in the wall and cart rails."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#1a1614", "#110e0c")
    d = ImageDraw.Draw(img)
    for _ in range(wn(260)):
        x, y, r = rng.randint(-6, W), rng.randint(-6, H), rng.randint(3, 9)
        c = rng.choice(["#241e1a", "#2a231e", "#1f1a17", "#2f2721"])
        d.polygon([(x, y), (x + r, y - rng.randint(0, 3)), (x + r + 2, y + r), (x + 1, y + r + 1)], fill=hexc(c))
    glints = []  # (x, y, colour) of the bright ore specks: where the twinkles can show
    for col, glint in (("#b8693a", "#f0a46a"), ("#8f9aa0", "#dfe6ea"), ("#8a5a44", "#c98a6a"), ("#3a3a3a", "#6a6a6a")):
        for _ in range(wn(2)):
            x, y = rng.randint(10, W - 30), rng.randint(10, 110)
            for _ in range(rng.randint(6, 11)):
                x += rng.randint(1, 4)
                y += rng.randint(-2, 2)
                d.rectangle([x, y, x + rng.randint(1, 2), y + 1], fill=hexc(col))
                if rng.random() < 0.25:
                    d.point((x, y), fill=hexc(glint))
                    if col != "#3a3a3a":  # coal doesn't sparkle
                        glints.append((x, y, glint))
    lamps = [(wx(x), 102) for x in (40, 120, 200)]  # hooks in the rock, just above the cart's height
    for cx, cy in lamps:
        glow(img, cx, cy + 7, (255, 180, 80), 1.2)
        glow(img, cx, 142, (255, 170, 70), 0.6)  # warm pool on the rails
    d = ImageDraw.Draw(img)
    iron, iron_hi = hexc("#1e1a18"), hexc("#5a5048")
    for cx, cy in lamps:
        d.line([cx - 3, cy, cx, cy], fill=iron)  # hook driven into the wall
        d.point((cx - 3, cy), fill=iron_hi)
        d.point((cx, cy - 1), fill=iron)  # its upturned tip
        d.point((cx, cy + 1), fill=iron)  # ring
        d.line([cx - 2, cy + 2, cx + 2, cy + 2], fill=iron)  # cap
        d.rectangle([cx - 2, cy + 3, cx + 2, cy + 9], fill=hexc("#e8963a"))  # glass
        d.rectangle([cx - 1, cy + 4, cx + 1, cy + 8], fill=hexc("#ffc45a"))
        d.line([cx, cy + 5, cx, cy + 8], fill=hexc("#fff0b0"))  # flame
        d.line([cx - 2, cy + 3, cx - 2, cy + 9], fill=iron)  # frame bars
        d.line([cx + 2, cy + 3, cx + 2, cy + 9], fill=iron)
        d.line([cx - 2, cy + 10, cx + 2, cy + 10], fill=iron)  # base
    d.rectangle([0, 138, W, H], fill=hexc("#1b1613"))
    for x in range(2, W, 9):
        d.rectangle([x, 139, x + 4, H], fill=hexc("#3a2a1c"))
    for y in (141, 147):
        d.line([0, y, W, y], fill=hexc("#8a8078"))
    d.polygon([(wx(207) - 7, 138), (wx(207) - 3, 131), (wx(207) + 2, 133), (wx(207) + 7, 138)], fill=hexc("#2f2721"))
    d.polygon([(16, 138), (19, 134), (24, 135), (26, 138)], fill=hexc("#2a231e"))
    FX["mining"] = {"twinkles": glints, "cart_bottom": 143, "lamps": lamps}
    return img


# skill id -> draw(rng). A skill without one shows its node list on the plain panel.


def _stars(d, rng, count, y1, cols=("#8a8aa8", "#c8c8d8")):
    for _ in range(count):
        d.point((rng.randint(0, W), rng.randint(0, y1)), fill=hexc(rng.choice(cols)))


def _moon(img, cx, cy, r, col="#e0dcc0"):
    glow(img, cx, cy, (220, 220, 190), 0.7)
    ImageDraw.Draw(img).ellipse([cx - r, cy - r, cx + r, cy + r], fill=hexc(col))


def fishing(rng):
    """A lake at night: moon and its reflection, far trees, a pier with a rod and bucket, a fish jumping, lily pads
    and cattails on the right shore."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#16222e", "#26404e")
    d = ImageDraw.Draw(img)
    _stars(d, rng, wn(20), 60)
    mx = wx(150)
    _moon(img, mx, 26, 7)
    d = ImageDraw.Draw(img)
    hills(d, 72, 6, "#1a2a34", rng, 50)
    for i in range(wn(30)):
        pine(d, rng.randint(0, W), 80, rng.randint(10, 18), hexc("#15232b"))
    water_top = 80
    for y in range(water_top, H):
        t = (y - water_top) / (H - water_top)
        d.line([0, y, W, y], fill=(int(30 - 10 * t), int(58 - 18 * t), int(74 - 22 * t), 255))
    for _ in range(wn(70)):  # ripples
        x, y = rng.randint(0, W), rng.randint(water_top + 2, H)
        d.line([x, y, x + rng.randint(3, 9), y], fill=hexc(rng.choice(["#2e5868", "#264c5a"])))
    for y in range(water_top + 2, H, 3):  # the moon's path on the water
        w = rng.randint(2, 6) + (y - water_top) // 8
        d.line([mx - w, y, mx + w, y], fill=hexc(rng.choice(["#8aa8ae", "#6a8c96", "#5a7c86"])))
    # right shore: bank, cattails, reeds
    shore = wx(196)
    d.polygon([(shore, H), (shore + 14, 118), (W, 112), (W, H)], fill=hexc("#1a2a1c"))
    for _ in range(wn(26)):
        x = rng.randint(shore + 8, W)
        h = rng.randint(8, 22)
        d.line([x, 124, x + rng.choice((-1, 0, 1)), 124 - h], fill=hexc(rng.choice(["#3a5a2c", "#2e4a24"])))
        if rng.random() < 0.4:
            d.rectangle([x, 124 - h - 1, x + 1, 124 - h + 3], fill=hexc("#6a4426"))
    # lily pads with a flower
    for i in range(wn(5)):
        lx, ly = rng.randint(wx(90), wx(190)), rng.randint(118, 140)
        d.ellipse([lx - 4, ly - 1, lx + 4, ly + 2], fill=hexc("#2e5a34"))
        d.line([lx, ly, lx + 3, ly - 1], fill=hexc("#1e3a22"))
        if i == 1:
            d.point((lx - 1, ly - 1), fill=hexc("#e8a0c0"))
            d.point((lx - 2, ly - 2), fill=hexc("#f0c8d8"))
    # a fish leaping, with a splash
    fx, fy = wx(128), 98
    d.polygon([(fx - 5, fy + 2), (fx, fy - 2), (fx + 5, fy), (fx + 8, fy - 2), (fx + 8, fy + 3), (fx + 5, fy + 1), (fx, fy + 3)], fill=hexc("#8ab0b8"))
    d.point((fx - 3, fy), fill=hexc("#1a2a30"))
    for sx, sy in ((fx - 8, fy + 10), (fx - 5, fy + 8), (fx + 2, fy + 9), (fx - 10, fy + 12)):
        d.point((sx, sy), fill=hexc("#c8e0e4"))
    d.ellipse([fx - 12, fy + 11, fx + 2, fy + 14], outline=hexc("#4a7888"))
    # the pier from the left: posts into the water, boards on top
    px1, deck = wx(74), 112
    for x in range(4, px1, 13):
        d.rectangle([x, deck, x + 2, 140], fill=hexc("#2e1e10"))
        d.line([x - 2, 140, x + 4, 140], fill=hexc("#4a7888"))
    d.rectangle([0, deck - 3, px1, deck + 1], fill=hexc("#5a3e24"))
    d.line([0, deck - 3, px1, deck - 3], fill=hexc("#8a6038"))
    for x in range(0, px1, 6):
        d.line([x, deck - 2, x, deck + 1], fill=hexc("#3a2614"))
    d.line([0, deck + 2, px1, deck + 2], fill=hexc("#24170c"))
    # bucket and a rod leaning out over the water, its line down to a bobber
    bx = px1 - 30
    d.polygon([(bx, deck - 11), (bx + 8, deck - 11), (bx + 7, deck - 4), (bx + 1, deck - 4)], fill=hexc("#6a5a48"))
    d.line([bx, deck - 9, bx + 8, deck - 9], fill=hexc("#3a3028"))
    d.line([bx, deck - 11, bx + 8, deck - 11], fill=hexc("#8a7a68"))
    d.arc([bx - 1, deck - 17, bx + 9, deck - 7], 180, 360, fill=hexc("#3a3028"))
    tip = (px1 + 26, deck - 34)
    d.line([px1 - 12, deck - 4, tip[0], tip[1]], fill=hexc("#7a5430"), width=2)
    d.line([px1 - 11, deck - 5, tip[0], tip[1] + 1], fill=hexc("#a87a48"))
    bob = (tip[0] + 14, 122)
    for k in range(13):
        t = k / 12
        d.point((int(tip[0] + (bob[0] - tip[0]) * t), int(tip[1] + (bob[1] - tip[1]) * t * t)), fill=hexc("#a8b8c0"))
    d.rectangle([bob[0] - 1, bob[1] - 2, bob[0], bob[1] - 1], fill=hexc("#d84a3a"))
    d.rectangle([bob[0] - 1, bob[1], bob[0], bob[1]], fill=hexc("#f0f0e8"))
    d.ellipse([bob[0] - 5, bob[1] + 1, bob[0] + 4, bob[1] + 3], outline=hexc("#4a7888"))
    return img


def _bush(d, cx, base, r, rng, berries):
    for _ in range(7):
        bx, by = cx + rng.randint(-r, r), base - rng.randint(r // 2, r + 2)
        rr = rng.randint(r // 2, r - 1)
        d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=hexc("#2a4424"))
    for _ in range(5):
        bx, by = cx + rng.randint(-r, r), base - rng.randint(r, r + 4)
        rr = rng.randint(2, r // 2)
        d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=hexc("#3a5a2e"))
    for _ in range(r):
        bx, by = cx + rng.randint(-r, r), base - rng.randint(2, r + 3)
        d.point((bx, by), fill=hexc(berries))
        d.point((bx + 1, by), fill=hexc(berries))


def foraging(rng):
    """A forest edge at dusk: berry bushes, a basket of finds, mushrooms by a trunk, flowers and butterflies."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#36283a", "#243020")
    d = ImageDraw.Draw(img)
    glow(img, wx(170), 70, (240, 160, 180), 1.6)
    d = ImageDraw.Draw(img)
    for col, base, h, cnt in (("#2c3a2c", 104, 50, 12), ("#223222", 120, 64, 8)):
        for _ in range(wn(cnt)):
            round_tree(d, rng.randint(-10, W + 10), base + rng.randint(-4, 4), h + rng.randint(-10, 10), hexc(col), rng)
        d.rectangle([0, base, W, H], fill=hexc(col))
    # a near trunk with a cluster of mushrooms at its foot
    tx = wx(40)
    d.rectangle([tx, 0, tx + 9, 130], fill=hexc("#2e2318"))
    d.line([tx, 0, tx, 130], fill=hexc("#3c2e20"))
    for _ in range(12):
        by = rng.randint(0, 120)
        d.line([tx + rng.randint(2, 7), by, tx + rng.randint(2, 7), by + 5], fill=hexc("#1a140d"))
    d.rectangle([0, 129, W, H], fill=hexc("#1e2c18"))
    d.line([0, 129, W, 129], fill=hexc("#2e4224"))
    for mx_, cap in ((tx + 12, "#b07a50"), (tx + 16, "#c88a5a"), (tx + 20, "#a06a44"), (tx - 4, "#b07a50")):
        d.line([mx_, 130, mx_, 127], fill=hexc("#e0d0b0"))
        d.ellipse([mx_ - 3, 124, mx_ + 3, 128], fill=hexc(cap))
        d.point((mx_ - 1, 125), fill=hexc("#e8c8a0"))
    _bush(d, wx(78), 131, 12, rng, "#c0304a")
    _bush(d, wx(190), 131, 14, rng, "#5a5ac8")
    _bush(d, wx(222), 131, 9, rng, "#c0304a")
    # grass, flowers
    for x in range(0, W, 2):
        if rng.random() < 0.55:
            d.line([x, 131, x + rng.choice((-1, 0, 1)), 131 - rng.randint(1, 4)], fill=hexc(rng.choice(["#2c4226", "#3a5a2e"])))
    for _ in range(wn(28)):
        x, y = rng.randint(0, W), rng.randint(126, 142)
        d.line([x, y, x, y + 3], fill=hexc("#3a5a2e"))
        c = hexc(rng.choice(["#e08ab8", "#f0d8e8", "#e8c860", "#c070a8"]))
        d.point((x, y - 1), fill=c)
        d.point((x - 1, y), fill=c)
        d.point((x + 1, y), fill=c)
    # the basket: woven sides, a handle, finds heaped in it
    bx, by = wx(130), 138
    d.arc([bx - 11, by - 26, bx + 11, by - 4], 180, 360, fill=hexc("#5a3e20"), width=2)
    d.ellipse([bx - 9, by - 17, bx + 9, by - 11], fill=hexc("#3a2614"))
    for (ox, oy, c) in ((-5, -16, "#c0304a"), (-2, -17, "#c0304a"), (2, -16, "#5a5ac8"), (5, -15, "#c88a5a"), (0, -14, "#3a5a2e"), (-4, -14, "#e08ab8")):
        d.ellipse([bx + ox - 2, by + oy - 2, bx + ox + 2, by + oy + 2], fill=hexc(c))
    d.polygon([(bx - 12, by - 13), (bx + 12, by - 13), (bx + 9, by), (bx - 9, by)], fill=hexc("#8a6a3c"))
    for y in range(by - 12, by, 3):
        for x in range(bx - 11, bx + 11, 4):
            d.line([x + (2 if (y // 3) % 2 else 0), y, x + 1 + (2 if (y // 3) % 2 else 0), y], fill=hexc("#6a4e28"))
    d.line([bx - 12, by - 13, bx + 12, by - 13], fill=hexc("#b08a50"))
    # butterflies and motes
    for _ in range(wn(4)):
        x, y = rng.randint(wx(60), wx(220)), rng.randint(80, 120)
        c = hexc(rng.choice(["#e8a0c8", "#f0e0a0", "#a8c8f0"]))
        d.point((x - 1, y), fill=c)
        d.point((x + 1, y), fill=c)
        d.point((x, y + 1), fill=hexc("#2a2018"))
    for _ in range(wn(14)):
        d.point((rng.randint(0, W), rng.randint(10, 110)), fill=hexc(rng.choice(["#e8c0d8", "#c9a24a"])))
    return img


def _barrel(d, x, base, w=12, h=15):
    d.rounded_rectangle([x, base - h, x + w, base], radius=3, fill=hexc("#5a3a20"))
    d.line([x + 2, base - h + 1, x + 2, base - 1], fill=hexc("#7a5430"))
    for y in (base - h + 3, base - 3):
        d.line([x, y, x + w, y], fill=hexc("#3a3a3e"))
    d.ellipse([x + 1, base - h - 1, x + w - 1, base - h + 2], fill=hexc("#6e4a28"))


def _crate(d, x, base, s=13):
    d.rectangle([x, base - s, x + s, base], fill=hexc("#6a4a2a"))
    d.rectangle([x, base - s, x + s, base], outline=hexc("#3a2614"))
    d.line([x, base - s, x + s, base], fill=hexc("#4a3018"))
    d.line([x + 1, base - s + 1, x + s - 1, base - s + 1], fill=hexc("#8a6440"))


def thieving(rng):
    """A town alley at night: moonlit rooftops, brick walls with lit windows, laundry across the gap, a door with a
    sign, barrels, crates, a lantern on a bracket and wet cobbles."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#16122a", "#2a2238")
    d = ImageDraw.Draw(img)
    _stars(d, rng, wn(24), 50)
    _moon(img, wx(150), 22, 6, "#e8e0f0")
    d = ImageDraw.Draw(img)
    d.ellipse([wx(150) - 3, 16, wx(150) + 7, 26], fill=hexc("#1c1830"))  # a crescent
    x = -5  # far rooftops
    while x < W:
        w, h = rng.randint(14, 26), rng.randint(20, 46)
        top = 118 - h
        d.rectangle([x, top, x + w, 130], fill=hexc("#1e1a2c"))
        d.polygon([(x - 2, top), (x + w // 2, top - 8), (x + w + 2, top)], fill=hexc("#1a1628"))
        if rng.random() < 0.5:
            d.rectangle([x + w - 6, top - 12, x + w - 3, top - 3], fill=hexc("#1a1628"))
        for _ in range(rng.randint(0, 2)):
            wx_, wy_ = x + rng.randint(2, max(3, w - 5)), top + rng.randint(4, max(5, h - 8))
            d.rectangle([wx_, wy_, wx_ + 2, wy_ + 2], fill=hexc("#b89050"))
        x += w + rng.randint(0, 4)
    lw, rw = wx(66), wx(176)  # the alley's walls
    bricks(d, 0, 12, lw, 132, ["#3a3044", "#342b3e", "#2e2638"], "#1e1828", rng)
    bricks(d, rw, 18, W, 132, ["#3a3044", "#342b3e", "#2e2638"], "#1e1828", rng)
    d.rectangle([lw, 12, lw + 2, 132], fill=hexc("#1a1424"))
    d.rectangle([rw - 3, 18, rw, 132], fill=hexc("#4a4058"))
    window(img, lw - 34, 40, 12, 14)
    window(img, rw + 26, 52, 12, 14)
    window(img, rw + 92, 36, 12, 14, light="#d8a860")
    d = ImageDraw.Draw(img)
    # laundry line across the gap
    for k in range(lw, rw + 1):
        t = (k - lw) / (rw - lw)
        d.point((k, int(30 + 10 * 4 * t * (1 - t))), fill=hexc("#6a6078"))
    for k, c in ((0.22, "#8a3a4a"), (0.4, "#d8d0c0"), (0.62, "#4a6a9a"), (0.78, "#c8b070")):
        cx = int(lw + (rw - lw) * k)
        cy = int(30 + 10 * 4 * k * (1 - k))
        d.rectangle([cx - 3, cy, cx + 3, cy + 7], fill=hexc(c))
    # door with a hanging sign
    dx = rw + 54
    d.rectangle([dx, 100, dx + 16, 132], fill=hexc("#2a1a10"))
    d.pieslice([dx, 92, dx + 16, 108], 180, 360, fill=hexc("#2a1a10"))
    for k in range(dx + 3, dx + 16, 4):
        d.line([k, 98, k, 131], fill=hexc("#3a2616"))
    d.point((dx + 12, 116), fill=hexc("#c8a050"))
    d.line([dx - 8, 88, dx - 1, 88], fill=hexc("#2a2a2e"))
    d.rectangle([dx - 10, 90, dx - 1, 97], fill=hexc("#6a4a2a"))
    d.rectangle([dx - 8, 92, dx - 3, 95], fill=hexc("#c8a050"))
    lantern(img, lw + 6, 60, (230, 170, 120))
    d = ImageDraw.Draw(img)
    d.line([lw, 60, lw + 6, 60], fill=hexc("#2a2a2e"))
    # cobbles
    d.rectangle([0, 132, W, H], fill=hexc("#221c2a"))
    for y in range(133, H, 4):
        for x in range((y // 4) % 2 * 4, W, 8):
            d.ellipse([x, y, x + 6, y + 2], fill=hexc(rng.choice(["#2e2838", "#342c3e", "#2a2434"])))
    for _ in range(wn(6)):  # puddles catching the light
        x = rng.randint(wx(70), wx(170))
        y = rng.randint(136, 146)
        d.line([x, y, x + rng.randint(4, 10), y], fill=hexc("#5a5070"))
    _barrel(d, lw - 30, 133)
    _barrel(d, lw - 17, 133)
    _barrel(d, lw - 24, 118, 11, 13)
    _crate(d, rw + 6, 133)
    _crate(d, rw + 20, 133, 11)
    _crate(d, rw + 11, 120, 10)
    d.point((wx(120), 140), fill=hexc("#f0d070"))  # a dropped coin
    d.point((wx(121), 140), fill=hexc("#c8a050"))
    return img


def sailing(rng):
    """The open sea from a dock: clouds, a far island with a lighthouse, a ship under sail, gulls, a buoy, and the
    dock's corner with a bollard and a coil of rope."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#1c2c3e", "#3c5a72")
    d = ImageDraw.Draw(img)
    glow(img, wx(120), 84, (240, 200, 150), 1.6)
    d = ImageDraw.Draw(img)
    for _ in range(wn(9)):  # clouds
        cx, cy = rng.randint(0, W), rng.randint(10, 50)
        for _ in range(4):
            ox, oy, r = rng.randint(-12, 12), rng.randint(-2, 3), rng.randint(4, 8)
            d.ellipse([cx + ox - r * 2, cy + oy - r, cx + ox + r * 2, cy + oy + r], fill=hexc("#34506a"))
        d.line([cx - 18, cy + 4, cx + 18, cy + 4], fill=hexc("#2c465e"))
    hz = 86
    ix = wx(30)  # island with a lighthouse
    d.polygon([(ix - 26, hz), (ix - 10, hz - 8), (ix + 6, hz - 10), (ix + 24, hz)], fill=hexc("#1e3030"))
    d.rectangle([ix + 2, hz - 22, ix + 5, hz - 9], fill=hexc("#c8c0b0"))
    d.rectangle([ix + 2, hz - 18, ix + 5, hz - 16], fill=hexc("#a83a2a"))
    glow(img, ix + 3, hz - 23, (255, 220, 140), 0.5)
    d = ImageDraw.Draw(img)
    d.rectangle([ix + 2, hz - 24, ix + 5, hz - 22], fill=hexc("#ffe090"))
    for y in range(hz, H):
        t = (y - hz) / (H - hz)
        d.line([0, y, W, y], fill=(int(36 - 16 * t), int(78 - 30 * t), int(98 - 36 * t), 255))
    for _ in range(wn(90)):  # wave crests
        x, y = rng.randint(0, W), rng.randint(hz + 2, H)
        w = 2 + (y - hz) // 10
        d.line([x, y, x + w, y], fill=hexc(rng.choice(["#4a8aa0", "#3a7088", "#6aa8b8"])))
    for y in range(hz + 1, H, 3):
        w = rng.randint(3, 8)
        d.line([wx(120) - w, y, wx(120) + w, y], fill=hexc("#c8b890"))
    # the ship
    sx, wl = wx(150), 102
    d.polygon([(sx - 26, wl - 8), (sx + 22, wl - 8), (sx + 28, wl - 12), (sx + 18, wl), (sx - 20, wl)], fill=hexc("#3a2414"))
    d.line([sx - 25, wl - 8, sx + 22, wl - 8], fill=hexc("#6a4426"))
    d.line([sx - 22, wl - 4, sx + 20, wl - 4], fill=hexc("#c8a050"))
    for mxp, mh in ((sx - 8, 44), (sx + 10, 38)):
        d.line([mxp, wl - 8, mxp, wl - 8 - mh], fill=hexc("#2a1a0e"))
        for k, (sw, sh) in enumerate(((12, 13), (10, 11), (8, 8))):
            top = wl - 8 - mh + 4 + k * 13
            d.polygon([(mxp - sw, top), (mxp + sw, top), (mxp + sw + 1, top + sh), (mxp - sw - 1, top + sh)], fill=hexc("#d8d0b8"))
            d.line([mxp + 1, top, mxp + sw + 1, top + sh], fill=hexc("#b0a890"))
            d.line([mxp - sw, top, mxp + sw, top], fill=hexc("#5a4030"))
        d.polygon([(mxp, wl - 8 - mh), (mxp + 6, wl - 6 - mh), (mxp, wl - 4 - mh)], fill=hexc("#a83a2a"))
    d.polygon([(sx + 18, wl - 30), (sx + 34, wl - 11), (sx + 18, wl - 11)], fill=hexc("#c8c0a8"))
    d.line([sx - 30, wl + 1, sx + 26, wl + 1], fill=hexc("#8ac0d0"))
    for _ in range(wn(5)):  # gulls
        x, y = rng.randint(wx(40), wx(220)), rng.randint(20, 60)
        d.point((x - 2, y), fill=hexc("#e0e0e0"))
        d.point((x - 1, y - 1), fill=hexc("#e0e0e0"))
        d.point((x, y), fill=hexc("#e0e0e0"))
        d.point((x + 1, y - 1), fill=hexc("#e0e0e0"))
        d.point((x + 2, y), fill=hexc("#e0e0e0"))
    bx, by = wx(200), 124  # buoy
    d.polygon([(bx - 4, by), (bx, by - 10), (bx + 4, by)], fill=hexc("#c83a2a"))
    d.rectangle([bx - 2, by - 6, bx + 2, by - 4], fill=hexc("#f0f0e8"))
    d.ellipse([bx - 7, by - 1, bx + 7, by + 2], outline=hexc("#6aa8b8"))
    # dock corner bottom-left: boards, a bollard and a coil of rope
    dk = wx(60)
    d.polygon([(0, 122), (dk, 122), (dk + 8, H), (0, H)], fill=hexc("#5a3e24"))
    for y in range(124, H, 5):
        d.line([0, y, dk + (y - 122) * 8 // 28, y], fill=hexc("#3a2614"))
    d.line([0, 122, dk, 122], fill=hexc("#8a6038"))
    d.rectangle([dk - 14, 108, dk - 7, 124], fill=hexc("#2e2a28"))
    d.ellipse([dk - 15, 105, dk - 6, 110], fill=hexc("#4a4440"))
    for r in (7, 5, 3):
        d.ellipse([dk - 40 - r, 129 - r // 2, dk - 40 + r, 129 + r // 2], outline=hexc("#b8a070"))
    return img


def cartography(rng):
    """A hilltop over a valley: far snow-capped mountains, hills with a winding river and a village, and on the hill a
    surveyor's tripod, a flag, a satchel and a rolled map."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#1a2230", "#34404e")
    d = ImageDraw.Draw(img)
    for _ in range(wn(5)):
        cx, cy = rng.randint(0, W), rng.randint(8, 34)
        d.ellipse([cx - 22, cy - 4, cx + 22, cy + 4], fill=hexc("#344052"))
    x = -10  # mountains with snow caps
    while x < W:
        w, h = rng.randint(30, 60), rng.randint(26, 46)
        peak = (x + w // 2 + rng.randint(-6, 6), 88 - h)
        d.polygon([(x, 92), peak, (x + w, 92)], fill=hexc("#4e5c70"))
        d.polygon([peak, (x + w, 92), (peak[0] + 2, 92)], fill=hexc("#3c4858"))  # shaded side
        d.polygon([(peak[0] - 5, peak[1] + 7), peak, (peak[0] + 5, peak[1] + 7), (peak[0] + 1, peak[1] + 5)], fill=hexc("#c8d2de"))
        d.line([peak[0], peak[1], peak[0] - 3, peak[1] + 5], fill=hexc("#e8eef4"))
        x += w - rng.randint(8, 18)
    hills(d, 98, 6, "#2c3c38", rng, 40)
    hills(d, 110, 5, "#263430", rng, 34)
    # the river winding towards us
    import math
    for y in range(96, 132):
        t = (y - 96) / 36
        cx = int(wx(130) + 26 * math.sin(t * 5.2))
        w = 1 + int(t * 5)
        d.line([cx - w, y, cx + w, y], fill=hexc("#4a6a84"))
        if y % 3 == 0:
            d.point((cx - w + 1, y), fill=hexc("#8aa8c0"))
    # a village on the far bank
    for k in range(6):
        hx, hy = wx(176) + k * 7 + rng.randint(-2, 2), 104 + rng.randint(-2, 2)
        d.rectangle([hx, hy, hx + 4, hy + 3], fill=hexc("#8a7a68"))
        d.polygon([(hx - 1, hy), (hx + 2, hy - 3), (hx + 5, hy)], fill=hexc("#7a3a2a"))
        if k % 2:
            d.point((hx + 2, hy + 2), fill=hexc("#f0c070"))
    # our hilltop
    d.polygon([(0, 128), (wx(40), 120), (wx(110), 124), (wx(170), 130), (W, 126), (W, H), (0, H)], fill=hexc("#1e2a22"))
    for x in range(0, W, 2):
        top = 128 if x < wx(40) else 124
        if rng.random() < 0.5:
            d.line([x, top + 6, x + rng.choice((-1, 0, 1)), top + 6 - rng.randint(1, 4)], fill=hexc(rng.choice(["#2e4030", "#3a5038"])))
    # surveyor's tripod with a brass instrument
    tx, tb = wx(70), 134
    for lx in (tx - 9, tx + 1, tx + 9):
        d.line([tx, tb - 22, lx, tb], fill=hexc("#5a3e24"), width=2)
    d.rectangle([tx - 4, tb - 27, tx + 4, tb - 22], fill=hexc("#c8a050"))
    d.line([tx - 4, tb - 27, tx + 4, tb - 27], fill=hexc("#f0d080"))
    d.rectangle([tx + 4, tb - 26, tx + 9, tb - 24], fill=hexc("#8a6a30"))
    d.point((tx + 9, tb - 25), fill=hexc("#c8e0f0"))
    # flag on a pole
    fx = wx(200)
    d.line([fx, 98, fx, 130], fill=hexc("#4a3420"), width=2)
    d.polygon([(fx + 1, 98), (fx + 14, 101), (fx + 1, 106)], fill=hexc("#b83a3a"))
    d.line([fx + 1, 98, fx + 12, 101], fill=hexc("#d85a4a"))
    # satchel and a rolled map
    sx = wx(98)
    d.rounded_rectangle([sx, 128, sx + 12, 137], radius=2, fill=hexc("#6a4a2a"))
    d.rectangle([sx, 128, sx + 12, 131], fill=hexc("#7a5832"))
    d.point((sx + 6, 132), fill=hexc("#c8a050"))
    d.rectangle([sx + 16, 133, sx + 32, 137], fill=hexc("#d8c8a0"))
    d.ellipse([sx + 30, 133, sx + 34, 137], fill=hexc("#b8a880"))
    d.line([sx + 22, 133, sx + 22, 137], fill=hexc("#a83a2a"))
    for _ in range(wn(4)):  # birds
        x, y = rng.randint(wx(80), wx(200)), rng.randint(30, 70)
        d.line([x - 2, y, x, y + 1], fill=hexc("#1a2028"))
        d.line([x, y + 1, x + 2, y], fill=hexc("#1a2028"))
    return img


def farming(rng):
    """Farmland at sunrise: a red barn and silo, crop rows, a fence, a scarecrow, a round hay bale and pumpkins."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#26324a", "#5a4a3a")
    d = ImageDraw.Draw(img)
    glow(img, wx(60), 92, (255, 190, 110), 2.2)
    d = ImageDraw.Draw(img)
    d.ellipse([wx(60) - 10, 80, wx(60) + 10, 100], fill=hexc("#f0b060"))
    for _ in range(wn(6)):
        cx, cy = rng.randint(0, W), rng.randint(10, 46)
        d.ellipse([cx - 20, cy - 3, cx + 20, cy + 3], fill=hexc("#4a4a5a"))
        d.line([cx - 14, cy + 3, cx + 14, cy + 3], fill=hexc("#8a6a5a"))
    hills(d, 94, 5, "#2c3e26", rng, 46)
    for _ in range(wn(8)):
        tx = rng.randint(0, W)
        if abs(tx - wx(60)) > 20:  # keep the sun clear
            round_tree(d, tx, 96, rng.randint(10, 16), hexc("#243420"), rng)
    # the barn and silo
    bx, bb = wx(168), 112
    d.rectangle([bx + 42, bb - 32, bx + 52, bb], fill=hexc("#7a7a72"))
    d.pieslice([bx + 42, bb - 37, bx + 52, bb - 27], 180, 360, fill=hexc("#5a5a58"))
    d.line([bx + 42, bb - 32, bx + 42, bb], fill=hexc("#9a9a90"))
    d.rectangle([bx, bb - 22, bx + 38, bb], fill=hexc("#8a2e24"))
    d.polygon([(bx - 3, bb - 21), (bx + 6, bb - 34), (bx + 32, bb - 34), (bx + 41, bb - 21)], fill=hexc("#3a1e18"))
    d.line([bx - 3, bb - 21, bx + 41, bb - 21], fill=hexc("#d8c8a8"))
    for k in range(bx + 3, bx + 38, 4):
        d.line([k, bb - 20, k, bb], fill=hexc("#7a261e"))
    d.rectangle([bx + 13, bb - 14, bx + 25, bb], fill=hexc("#6a2018"))
    d.rectangle([bx + 13, bb - 14, bx + 25, bb], outline=hexc("#d8c8a8"))
    d.line([bx + 13, bb - 14, bx + 25, bb], fill=hexc("#d8c8a8"))
    d.line([bx + 25, bb - 14, bx + 13, bb], fill=hexc("#d8c8a8"))
    d.rectangle([bx + 16, bb - 30, bx + 22, bb - 25], fill=hexc("#e8b860"))
    # crop rows
    for i, y in enumerate(range(112, 130, 3)):
        d.rectangle([0, y, W, y + 2], fill=hexc("#3a5424" if i % 2 else "#2e4a1e"))
        for x in range(rng.randint(0, 3), W, 4):
            d.point((x, y), fill=hexc("#5a7a34" if i % 2 else "#4a6a2c"))
    d.rectangle([0, 130, W, H], fill=hexc("#2a2216"))
    for y in range(132, H, 4):
        d.line([0, y, W, y], fill=hexc("#221a10"))
    # fence along the front
    for x in range(0, W, 16):
        d.rectangle([x, 118, x + 2, 134], fill=hexc("#5a3e24"))
        d.point((x, 118), fill=hexc("#8a6038"))
    for y in (122, 128):
        d.line([0, y, W, y], fill=hexc("#6a4a2c"))
        d.line([0, y + 1, W, y + 1], fill=hexc("#3a2614"))
    # scarecrow
    sx = wx(110)
    d.line([sx, 96, sx, 132], fill=hexc("#5a3e24"), width=2)
    d.line([sx - 11, 104, sx + 11, 104], fill=hexc("#5a3e24"), width=2)
    d.polygon([(sx - 6, 102), (sx + 6, 102), (sx + 5, 116), (sx - 5, 116)], fill=hexc("#4a6a9a"))
    d.line([sx - 11, 103, sx - 6, 103], fill=hexc("#4a6a9a"))
    d.line([sx + 6, 103, sx + 11, 103], fill=hexc("#4a6a9a"))
    d.point((sx - 12, 105), fill=hexc("#d8b860"))
    d.point((sx + 12, 105), fill=hexc("#d8b860"))
    d.ellipse([sx - 4, 92, sx + 4, 100], fill=hexc("#d8c090"))
    d.point((sx - 2, 95), fill=hexc("#2a1a10"))
    d.point((sx + 2, 95), fill=hexc("#2a1a10"))
    d.polygon([(sx - 8, 93), (sx + 8, 93), (sx + 3, 87), (sx - 3, 87)], fill=hexc("#6a4a28"))
    # round hay bale and pumpkins
    hx = wx(34)
    d.ellipse([hx - 12, 116, hx + 12, 138], fill=hexc("#b8903c"))
    for r in (9, 6, 3):
        d.arc([hx - r, 127 - r, hx + r, 127 + r], 20, 340, fill=hexc("#8a6a28"))
    d.arc([hx - 12, 116, hx + 12, 138], 200, 300, fill=hexc("#d8b060"))
    for px_, py_ in ((wx(140), 138), (wx(148), 140), (wx(220), 139)):
        d.ellipse([px_ - 5, py_ - 6, px_ + 5, py_], fill=hexc("#d8782a"))
        d.line([px_, py_ - 6, px_, py_], fill=hexc("#a8561a"))
        d.line([px_, py_ - 8, px_ + 1, py_ - 6], fill=hexc("#3a5a24"))
    return img


def husbandry(rng):
    """A pasture at dusk: a stable with a lit door, a paddock fence, a trough, grazing sheep and a cow."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#2a2a44", "#4a3e32")
    d = ImageDraw.Draw(img)
    glow(img, wx(190), 88, (255, 170, 110), 1.8)
    d = ImageDraw.Draw(img)
    for _ in range(wn(5)):
        cx, cy = rng.randint(0, W), rng.randint(10, 44)
        d.ellipse([cx - 18, cy - 3, cx + 18, cy + 3], fill=hexc("#45455a"))
    hills(d, 96, 6, "#2a3a26", rng, 54)
    for _ in range(wn(6)):
        round_tree(d, rng.randint(0, W), 98, rng.randint(10, 15), hexc("#223220"), rng)
    # the stable, its door lit
    bx, bb = wx(60), 112
    d.rectangle([bx, bb - 24, bx + 46, bb], fill=hexc("#6a3a22"))
    d.polygon([(bx - 4, bb - 23), (bx + 23, bb - 38), (bx + 50, bb - 23)], fill=hexc("#3a2016"))
    for k in range(bx + 2, bx + 46, 4):
        d.line([k, bb - 22, k, bb], fill=hexc("#5a3020"))
    d.rectangle([bx + 17, bb - 15, bx + 29, bb], fill=hexc("#e8a860"))
    d.line([bx + 23, bb - 15, bx + 23, bb], fill=hexc("#8a5a30"))
    d.rectangle([bx + 19, bb - 32, bx + 27, bb - 27], fill=hexc("#d8b860"))  # hay in the loft door
    # the pasture
    d.rectangle([0, 112, W, H], fill=hexc("#2e4220"))
    for x in range(0, W, 3):
        d.point((x, 112 + (x * 7) % 20), fill=hexc("#3a5428"))
    d.rectangle([0, 136, W, H], fill=hexc("#2a2216"))
    for y in range(138, H, 4):
        d.line([0, y, W, y], fill=hexc("#221a10"))
    # paddock fence
    for x in range(0, W, 18):
        d.rectangle([x, 114, x + 2, 136], fill=hexc("#5a3e24"))
        d.point((x, 114), fill=hexc("#8a6038"))
    for y in (119, 127):
        d.line([0, y, W, y], fill=hexc("#6a4a2c"))
        d.line([0, y + 1, W, y + 1], fill=hexc("#3a2614"))
    # sheep and a cow grazing beyond the fence
    for sx in (wx(128), wx(146), wx(214)):
        d.ellipse([sx - 7, 104, sx + 7, 113], fill=hexc("#c8c2b8"))
        d.ellipse([sx - 10, 106, sx - 5, 111], fill=hexc("#2a2424"))
        d.line([sx - 4, 113, sx - 4, 116], fill=hexc("#2a2424"))
        d.line([sx + 4, 113, sx + 4, 116], fill=hexc("#2a2424"))
    cx = wx(172)
    d.rectangle([cx - 10, 100, cx + 10, 110], fill=hexc("#d8d2c8"))
    d.ellipse([cx - 4, 101, cx + 3, 106], fill=hexc("#2a2624"))
    d.rectangle([cx - 15, 102, cx - 9, 109], fill=hexc("#d8d2c8"))
    for lx in (cx - 8, cx - 4, cx + 5, cx + 9):
        d.line([lx, 110, lx, 115], fill=hexc("#b8b2a8"))
    # a trough at the front
    tx = wx(30)
    d.polygon([(tx - 12, 130), (tx + 12, 130), (tx + 9, 138), (tx - 9, 138)], fill=hexc("#6a4a2c"))
    d.line([tx - 11, 131, tx + 11, 131], fill=hexc("#5a8aa8"))
    return img
