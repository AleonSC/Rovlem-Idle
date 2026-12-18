"""Foraging's base backdrop (behind the plant list while you aren't foraging): inside the forager's canvas tent. The
sloping canvas walls are lit warm by a lantern on the ridge rope, bundles of herbs and flax hang drying, the back flap
is tied open on the dusk outside, and baskets stand along the floor mat with the skill's finds heaped over their rims
(flax, berries, cotton, feathers, mushrooms, sunfruit, herbs, glowcaps, silverbark, starblooms).
Drawn at any size: the wide scene (backdrops.py, 432x150) and the tall portrait one (backdrop_portrait.py, 144x256)."""

from PIL import Image, ImageDraw

from .backdrop_kit import glow, mix
from .core import hexc

CANVAS, CANVAS_D, CANVAS_L, SEAM = "#5e4c36", "#3e3224", "#7a6548", "#504030"
WICKER, WICKER_D, WICKER_L = "#8a6a3c", "#5e4626", "#b08a50"


# ------------------------------------------------------------------ what's heaped in the baskets

def _flax(d, x, top, w, rng):
    for k in range(w // 2):
        sx = x - w // 2 + 2 + k * 2 + rng.randint(-1, 1)
        h = rng.randint(9, 18)
        d.line([sx, top, sx + rng.choice((-1, 0, 1)), top - h], fill=hexc(rng.choice(["#6a7a3a", "#8a8a48", "#5a6a30"])))
        if rng.random() < 0.6:
            d.point((sx, top - h - 1), fill=hexc(rng.choice(["#6a86e0", "#8aa0f0"])))


def _heap(d, x, top, w, rng, cols, r=2, n=None):
    """Round things piled over the rim: a mound of r-sized dots."""
    for i in range(n or w):
        t = rng.random()
        px = x - w // 2 + 2 + int(t * (w - 4))
        hump = int((1 - abs(t - 0.5) * 2) * (w // 3))
        py = top - rng.randint(0, max(1, hump))
        c = hexc(rng.choice(cols))
        d.ellipse([px - r, py - r, px + r, py + r], fill=c)
        if r > 1 and rng.random() < 0.4:
            d.point((px - 1, py - 1), fill=mix(c, (255, 255, 255, 255), 0.5))


def _berries(d, x, top, w, rng):
    _heap(d, x, top, w, rng, ["#2e4a28", "#3a5a2e"], 3, w // 2)  # leaves under them
    _heap(d, x, top - 1, w, rng, ["#c0304a", "#a02040", "#d84a5a", "#6a3a8a"], 1, w * 4)


def _cotton(d, x, top, w, rng):
    _heap(d, x, top, w, rng, ["#f4f0e8", "#e4dfd4", "#fffcf4", "#d4cfc4"], 3, w)


def _feathers(d, x, top, w, rng):
    for k in range(7):
        fx = x - w // 2 + 3 + k * (w - 6) // 6
        h = rng.randint(12, 20)
        lean = rng.choice((-3, -2, 2, 3))
        c = rng.choice(["#f0ece4", "#c8c4bc", "#8a8684", "#c87a3a", "#e8e4dc"])
        d.line([fx, top, fx + lean, top - h], fill=hexc("#e8e0d0"))  # the quill
        for j in range(2, h, 2):
            px = fx + lean * j // h
            d.line([px - 2, top - j + 1, px - 1, top - j], fill=hexc(c))
            d.line([px + 1, top - j, px + 2, top - j + 1], fill=hexc(c))


def _mushrooms(d, x, top, w, rng):
    for k in range(w // 3):
        mx = x - w // 2 + 3 + rng.randint(0, w - 6)
        my = top - rng.randint(0, 7)
        d.line([mx, my, mx, my - 2], fill=hexc("#e0d0b0"))
        cap = hexc(rng.choice(["#b07a50", "#c88a5a", "#a06a44", "#d8c8a0"]))
        d.ellipse([mx - 3, my - 6, mx + 3, my - 2], fill=cap)
        d.point((mx - 1, my - 5), fill=hexc("#f0d8b0"))


def _sunfruit(d, x, top, w, rng):
    _heap(d, x, top, w, rng, ["#f0a830", "#f8c040", "#e08a20", "#c87018"], 3, w)


def _herbs(d, x, top, w, rng):
    for k in range(w // 2):
        hx = x - w // 2 + 2 + k * 2
        h = rng.randint(6, 13)
        d.line([hx, top, hx + rng.choice((-1, 1)), top - h], fill=hexc("#4a7a3a"))
        d.point((hx + rng.choice((-1, 1)), top - h // 2), fill=hexc("#5a8a46"))
        d.point((hx + rng.choice((-1, 1)), top - h + 2), fill=hexc(rng.choice(["#6aa85a", "#8ac46a"])))
        if rng.random() < 0.25:
            d.point((hx, top - h - 1), fill=hexc("#b49ad0"))


def _glowcaps(img, d, x, top, w, rng):
    glow(img, x, top - 4, (90, 230, 210), 0.35)
    d = ImageDraw.Draw(img)
    for k in range(w // 3):
        mx = x - w // 2 + 3 + rng.randint(0, w - 6)
        my = top - rng.randint(0, 6)
        d.line([mx, my, mx, my - 2], fill=hexc("#a8d8d0"))
        d.ellipse([mx - 2, my - 5, mx + 2, my - 2], fill=hexc(rng.choice(["#6af0d8", "#48d0c0", "#a0fff0"])))
    return d


def _bark(d, x, top, w, rng):
    for k in range(w // 4):
        bx = x - w // 2 + 3 + k * 4
        h = rng.randint(9, 17)
        d.rectangle([bx, top - h, bx + 2, top], fill=hexc("#d4dce4"))
        d.line([bx + 2, top - h, bx + 2, top], fill=hexc("#8a96a2"))
        for y in range(top - h + 2, top, 3):
            d.point((bx + 1, y), fill=hexc("#4a5460"))


def _starblooms(img, d, x, top, w, rng):
    _herbs(d, x, top, w, rng)
    for k in range(w // 6):
        sx, sy = x - w // 2 + 4 + k * 6, top - rng.randint(6, 12)
        glow(img, sx, sy, (240, 230, 160), 0.15)
    d = ImageDraw.Draw(img)
    for k in range(w // 6):
        sx, sy = x - w // 2 + 4 + k * 6, top - rng.randint(6, 12)
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, -1), (1, 1), (-1, 1)):
            d.point((sx + dx, sy + dy), fill=hexc("#fff4c8"))
    return d


# kind -> draw(d, x, rim_y, width, rng) (or (img, d, ...) for the glowing ones, which return a fresh d)
FINDS = [("flax", _flax), ("berries", _berries), ("feathers", _feathers), ("cotton", _cotton), ("mushrooms", _mushrooms),
         ("sunfruit", _sunfruit), ("herbs", _herbs), ("glowcaps", _glowcaps), ("bark", _bark), ("starblooms", _starblooms)]
GLOWING = {"glowcaps", "starblooms"}


def _basket(d, x, base, w, h, tall):
    """A woven basket standing on the mat, its rim at base - h. Tall ones are narrower at the foot."""
    foot = 3 if tall else 2
    d.polygon([(x - w // 2, base - h), (x + w // 2, base - h), (x + w // 2 - foot, base), (x - w // 2 + foot, base)], fill=hexc(WICKER))
    for row, y in enumerate(range(base - h + 2, base, 3)):  # the weave
        for bx in range(x - w // 2 + 1, x + w // 2 - 1, 4):
            o = 2 if row % 2 else 0
            d.line([bx + o, y, bx + o + 1, y], fill=hexc(WICKER_D))
    d.line([x + w // 2 - 2, base - h + 2, x + w // 2 - foot, base - 1], fill=hexc(WICKER_D))  # shade on the right
    d.rectangle([x - w // 2 - 1, base - h - 1, x + w // 2 + 1, base - h + 1], fill=hexc(WICKER_L))  # the rim
    d.line([x - w // 2 - 1, base - h + 1, x + w // 2 + 1, base - h + 1], fill=hexc(WICKER_D))


# ------------------------------------------------------------------ the tent

def tent(w, h, rng, floor, rows=1):
    """The tent's inside, w x h, with the mat at row `floor` and one row of baskets along it (two in portrait)."""
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    cx = w // 2
    ridge = max(4, h // 25)
    eave = int(h * 0.42)  # where the roof slopes meet the upright back wall at the sides
    # the back wall, lit, then the two roof slopes, darker, meeting at the ridge
    d.rectangle([0, 0, w, h], fill=hexc(CANVAS))
    d.polygon([(0, 0), (cx - 4, ridge), (0, eave)], fill=hexc(CANVAS_D))
    d.polygon([(w, 0), (cx + 4, ridge), (w, eave)], fill=hexc(CANVAS_D))
    d.polygon([(0, eave), (cx - 4, ridge), (cx + 4, ridge), (w, eave), (w, floor), (0, floor)], fill=hexc(CANVAS))
    for k in range(1, 5):  # seams fanning from the ridge
        for side in (-1, 1):
            ex = cx + side * (w // 2) * k // 4
            d.line([cx + side * 4, ridge, ex, floor if abs(ex - cx) < w // 2 else eave], fill=hexc(SEAM))
    d.line([0, eave, cx - 4, ridge], fill=hexc(CANVAS_L))
    d.line([w, eave, cx + 4, ridge], fill=hexc(CANVAS_L))
    for _ in range(w * h // 120):  # the canvas's weave and wear
        x, y = rng.randint(0, w - 1), rng.randint(0, floor)
        d.point((x, y), fill=hexc(rng.choice(["#54442e", "#6e5c42", "#5a4a32"])))
    # the back flap tied open on the dusk outside: sky, far trees, grass
    fw, ft = max(16, w // 9), int(h * 0.48)
    fx0, fx1 = cx - fw, cx + fw
    for y in range(ft, floor):
        t = (y - ft) / max(1, floor - ft)
        hw = int(fw * (0.35 + 0.65 * t))
        d.line([cx - hw, y, cx + hw, y], fill=mix(hexc("#5a5070"), hexc("#d89870"), min(1.0, t * 1.4)))
    for x in range(cx - fw, cx + fw + 1):
        t = (x - fx0) / (fx1 - fx0)
        ty = int(ft + (floor - ft) * 0.5 + 4 * ((x * 7) % 5) / 5 + 3 * ((x // 5) % 2))
        hw = int(fw * (0.35 + 0.65 * (ty - ft) / max(1, floor - ft)))
        if abs(x - cx) <= hw:
            d.line([x, ty, x, floor], fill=hexc("#28302c"))
    for side in (-1, 1):  # the flaps, rolled and tied
        x0 = cx + side * fw
        d.polygon([(cx, ft - 2), (x0 + side * 4, floor), (x0 + side * 9, floor), (cx + side * 3, ft - 2)], fill=hexc(CANVAS_L))
        d.ellipse([x0 + side * 4 - 3, floor - 20, x0 + side * 4 + 3, floor - 14], fill=hexc(CANVAS_D))
        d.line([x0 + side * 2, floor - 17, x0 + side * 8, floor - 17], fill=hexc("#5a3a20"))
    # the ridge pole across the top and the rope under it, bundles drying on it
    d.rectangle([0, 0, w, ridge - 1], fill=hexc("#3e2c1a"))
    rope = ridge + max(6, h // 18)
    pts = [(x, rope + int(3 * (1 - ((x - cx) / (w / 2)) ** 2))) for x in range(0, w + 1, 2)]
    d.line(pts, fill=hexc("#c8b080"))
    for i, (x, y) in enumerate(pts[4::max(5, w // 40)]):
        if abs(x - cx) < 14:
            continue  # the lantern hangs here
        leaf = ["#4a6a34", "#8a7a44", "#5a7a3a", "#6a6a3a", "#9a8a50"][i % 5]
        tip = ["#5a6aa8", None, "#a890c0", None, "#c8a858"][i % 5]
        d.line([x, y, x, y + 2], fill=hexc("#6a4a2a"))
        d.line([x - 1, y + 3, x + 1, y + 3], fill=hexc("#5a3a20"))
        L = 8 + (i * 5) % 7
        for k in range(-2, 3):
            d.line([x, y + 3, x + k, y + 3 + L - abs(k)], fill=hexc(leaf))
            if tip and k % 2 == 0:
                d.point((x + k, y + 4 + L - abs(k)), fill=hexc(tip))
    # the roof fades into shadow towards the top (under the lantern, which stays lit)
    fade = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fade)
    reach = int(h * 0.55)
    for y in range(reach):
        t = 1 - y / reach
        fd.line([0, y, w, y], fill=(14, 10, 8, int(215 * t * t)))
    img.alpha_composite(fade)
    d = ImageDraw.Draw(img)
    # the lantern
    ly = rope + 3
    glow(img, cx, ly + 10, (255, 190, 100), 0.8 * w / 432 + 0.5)
    d = ImageDraw.Draw(img)
    d.line([cx, ridge, cx, ly + 2], fill=hexc("#2a2a2a"))
    d.rectangle([cx - 3, ly + 2, cx + 3, ly + 13], fill=hexc("#3a3028"))
    d.rectangle([cx - 2, ly + 4, cx + 2, ly + 11], fill=hexc("#ffd27a"))
    d.line([cx - 4, ly + 2, cx + 4, ly + 2], fill=hexc("#5a4a3a"))
    # the floor: a woven mat over earth
    d.rectangle([0, floor, w, h], fill=hexc("#4a3a26"))
    d.rectangle([0, floor, w, floor + 1], fill=hexc("#2e2416"))
    for y in range(floor + 3, h, 4):
        for x in range((y // 4) % 2 * 3, w, 6):
            d.line([x, y, x + 2, y], fill=hexc("#6a5432"))
    # baskets: a back row of smaller ones at the mat's far edge, then bigger ones in front, overlapping
    kinds = FINDS[:]
    rng.shuffle(kinds)
    i = 0
    depths = [(floor + 6, 0.75), (h - 6, 1.0)] if rows == 1 else [(floor - 24, 0.75), (floor + 6, 0.85), (h - 6, 1.0)]
    for r, (base, k) in enumerate(depths):
        x = rng.randint(4, 14) + (0 if r % 2 else 18)
        while x < w - 6:
            bw = int(rng.randint(24, 36) * k)
            bh = int(rng.randint(13, 22) * k)
            bx = x + bw // 2
            if not (r == 0 and abs(bx - cx) < fw + 8):  # keep the flap's view clear behind
                name, fn = kinds[i % len(kinds)]
                rim = base - bh
                if name in GLOWING:
                    d = fn(img, d, bx, rim, bw, rng)
                else:
                    fn(d, bx, rim, bw, rng)
                _basket(d, bx, base, bw, bh, bh > 17)
                i += 1
            x += bw + (rng.randint(14, 30) if r == 0 else rng.randint(10, 24))
    return img


def wide(rng):
    """The scene behind the node list (432x150), before backdrops.finish."""
    from .backdrop_kit import H, W
    return tent(W, H, rng, 118)


def tall(rng):
    """Portrait (144x256), before finish: the same tent, two rows of baskets."""
    return tent(144, 256, rng, 196, rows=2)

