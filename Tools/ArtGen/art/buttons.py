"""Button sprites"""

import os
from PIL import Image, ImageDraw

from .core import ART, OUT, font, hexc, shade


# Corner cuts per radius: pixels removed on each side of the k-th row from the top/bottom.
_CUT = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1], 4: [4, 2, 1, 1], 5: [5, 3, 2, 1, 1]}


def _mask(w, h, r, x0=0, y0=0):
    """Pixels of a w x h rounded rectangle at (x0, y0), with pixel-art corners of radius r."""
    cut = _CUT[r]
    out = set()
    for y in range(h):
        k = min(y, h - 1 - y)
        c = cut[k] if k < len(cut) else 0
        for x in range(c, w - c):
            out.add((x0 + x, y0 + y))
    return out


def _depths(mask):
    """Distance in pixels from the shape's edge (0 = outline), by repeated 4-neighbour erosion."""
    depth, cur, d = {}, set(mask), 0
    while cur:
        edge = {(x, y) for (x, y) in cur if any(n not in cur for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))}
        for p in edge:
            depth[p] = d
        cur -= edge
        d += 1
    return depth


def _g(v, a=255):
    """Grey for sprites the USS tints (white x tint = the theme colour)."""
    v = max(0, min(255, int(round(255 * v))))
    return (v, v, v, a)


def _c(hx, a=1.0):
    return hexc(hx, int(round(255 * a)))


def _paint(w, h, depth, colour):
    img = Image.new("RGBA", (w, h))
    for (x, y), d in depth.items():
        c = colour(x, y, d)
        if c is not None and 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), c)
    return img


def btn_gilded(primary):
    """Gold plaque: bright top edge, engraved inner line, a 2px lip. Tinted by the theme's gold in USS.
    Plain: only the trim (the face is the element's background colour)."""
    w, h = 24, 14
    dep = _depths(_mask(w, h, 2))

    def col(x, y, d):
        if d == 0:
            return _g(0.22)
        if y >= h - 3:
            return _g(0.5 if primary else 0.55)
        if not primary and d >= 2 and not (d == 2 or y == h - 4):
            return None
        if y == 1:
            return _g(1.0)
        if x == 1:
            return _g(0.92)
        if x == w - 2 or y == h - 4:
            return _g(0.62)
        if d == 2:  # engraved line around the face
            return _g(0.95) if (y == 3 or x == 3) else _g(0.66)
        return _g(0.8)
    return _paint(w, h, dep, col)


def btn_shine(primary):
    """Glossy gold: a light upper half and a deeper lower half, a specular glint, a 2px lip."""
    w, h = 24, 16
    dep = _depths(_mask(w, h, 3))

    def col(x, y, d):
        if d == 0:
            return _g(0.25)
        if y >= h - 3:
            return _g(0.5)
        if not primary:
            return _g(1.0) if d == 1 and y < h // 2 else _g(0.7) if d == 1 else None
        if (x, y) in ((3, 2), (4, 2), (3, 3)):
            return _g(1.0)
        if y == 1:
            return _g(1.0)
        if x == w - 2:
            return _g(0.62)
        return _g(0.97) if y < h // 2 else _g(0.76)
    return _paint(w, h, dep, col)


def btn_stone(primary):
    """Chiselled block: lit top-left bevel, dark 3px base, a chipped corner and a hairline crack.
    Tinted in USS (main: the text colour, plain: the dim text colour) so it follows the theme."""
    w, h = 24, 14
    dep = _depths(_mask(w, h, 1))
    marks = {(w - 3, 1): 0.45, (w - 2, 2): 0.3, (w - 3, 2): 0.55, (3, h - 6): 0.34, (4, h - 7): 0.34, (4, h - 6): 0.45,
             (2, 3): 0.62, (w - 4, 4): 0.48, (5, 2): 0.7}

    def col(x, y, d):
        if d == 0:
            return _g(0.12)
        if (x, y) in marks:
            return _g(marks[(x, y)])
        if y >= h - 4:
            return _g(0.3 if y < h - 2 else 0.22)
        if y == 1:
            return _g(0.85)
        if y == 2 or x == 1:
            return _g(0.72)
        if x == w - 2:
            return _g(0.38)
        return _g(0.55)
    return _paint(w, h, dep, col)


def btn_wax(primary):
    """Main: a red wax seal with an embossed ring, a glossy streak and two drips. Plain: a dark tag tied with red cord."""
    w, h = 26, 17
    body = _mask(w, 15, 4)
    if primary:
        body |= {(4, 15), (4, 16), (w - 6, 15)}
    dep = _depths(body)

    def col(x, y, d):
        if not primary:
            if d == 0:
                return _c("#a8352d")
            if d == 1:
                return _c("#4a1f1c")
            if d == 2:
                return _c("#6e211c")
            return _c("#24120f")
        if d == 0:
            return _c("#5a1a16")
        if y >= 13:
            return _c("#7a2620")
        if y == 1 and 4 <= x <= 8:
            return _c("#f08a80")
        if y == 1 or (x == 1 and y < 8):
            return _c("#c2483f")
        if d == 3:  # embossed ring: dark above, lit below
            return _c("#8a2a24") if y <= 4 or x <= 4 else _c("#d0554a")
        return _c("#a8352d")
    return _paint(w, h, dep, col)


def btn_scroll(primary):
    """A parchment strip between two rolled ends (the plain button stays an inked link, no sprite)."""
    w, h = 30, 16
    img = Image.new("RGBA", (w, h))
    line, face = _c("#5e4a2c"), _c("#e9d8b0")
    for x in range(5, w - 5):  # the strip
        img.putpixel((x, 1), line)
        img.putpixel((x, 2), _c("#f7ecd2"))
        for y in range(3, 12):
            img.putpixel((x, y), face)
        img.putpixel((x, 12), _c("#cdb68c"))
        img.putpixel((x, 13), _c("#a8885a"))
        img.putpixel((x, 14), line)
    shades = ["#5e4a2c", "#a8885a", "#d8c49a", "#f4e6c4", "#c9ad7c", "#7a5c34"]
    for i, hx in enumerate(shades):  # rolls, lit from the left
        for y in range(0, h):
            edge = y in (0, h - 1)
            for x in (i, w - 6 + i):
                if edge and i in (0, 5):
                    continue
                img.putpixel((x, y), line if edge or i == 0 else _c(hx))
    for x in (w - 1,):
        for y in range(1, h - 1):
            img.putpixel((x, y), line)
    for x, y in ((2, 2), (w - 4, 2)):  # the curl
        img.putpixel((x, y), line)
        img.putpixel((x + 1, y + 1), line)
    return img


def btn_iron(primary):
    """Steel plate with a rivet in each corner, lit from above, with a 2px lip. Plain: darker iron."""
    w, h = 24, 14
    dep = _depths(_mask(w, h, 0))
    p = {"hi": "#b0b9c3", "side": "#9aa3ad", "face": "#6b747e", "low": "#5a636d", "right": "#4a525b", "lip": "#3c434b",
         "r1": "#e4eaf0", "r2": "#a9b3be", "r3": "#2a3038"} if primary else \
        {"hi": "#6b747e", "side": "#5a636d", "face": "#3c434b", "low": "#333a41", "right": "#2a3038", "lip": "#22272d",
         "r1": "#a9b3be", "r2": "#6b747e", "r3": "#14171b"}
    rivets = {}
    for rx, ry in ((3, 3), (w - 5, 3), (3, h - 6), (w - 5, h - 6)):
        rivets[(rx, ry)], rivets[(rx + 1, ry)], rivets[(rx, ry + 1)], rivets[(rx + 1, ry + 1)] = "r1", "r2", "r2", "r3"

    def col(x, y, d):
        if d == 0:
            return _c("#1b1f24")
        if (x, y) in rivets:
            return _c(p[rivets[(x, y)]])
        if y >= h - 3:
            return _c(p["lip"])
        if y == 1:
            return _c(p["hi"])
        if x == 1:
            return _c(p["side"])
        if x == w - 2:
            return _c(p["right"])
        if y == h - 4:
            return _c(p["low"])
        return _c(p["face"])
    return _paint(w, h, dep, col)


def btn_rune(primary):
    """Arcane plate: a violet outline with a soft halo, a dark inner line and a rune scratched in each corner.
    Plain: the same frame over an empty face."""
    w, h = 24, 14
    dep = _depths(_mask(w, h, 2))
    glyphs = {(3, 3), (3, 4), (4, 3), (5, 4),  (w - 4, 3), (w - 5, 4), (w - 4, 5),
              (3, h - 4), (4, h - 5), (5, h - 4),  (w - 4, h - 4), (w - 4, h - 5), (w - 5, h - 4)}

    def col(x, y, d):
        if d == 0:
            return _c("#8a5cff", 0.35)
        if d == 1:
            return _c("#a888ff")
        if (x, y) in glyphs:
            return _c("#c9b8ff", 0.85)
        if d == 2:
            return _c("#3d2a80")
        return _c("#1a1630") if primary else _c("#1a1630", 0.35)
    return _paint(w, h, dep, col)


def _tube(w, h, r, glow, core, fill=None):
    """Neon tube: an outer glow, a hot pale core line and an inner glow, with an optional face."""
    dep = _depths(_mask(w, h, r))

    def col(x, y, d):
        if d == 0:
            return _c(glow, 0.22)
        if d == 1:
            return _c(glow, 0.55)
        if d == 2:
            return _c(core)
        if d == 3:
            return _c(glow, 0.85) if fill is None else _c(glow)
        if fill is not None:
            return _c(fill)
        return _c(glow, 0.3) if d == 4 else None
    return _paint(w, h, dep, col)


def btn_neon_outline(primary):
    return _tube(24, 14, 3, "#22e4ff", "#cffbff") if primary else _tube(24, 14, 3, "#ff3df0", "#ffd0fb")


def btn_neon_fill(primary):
    """Main: a solid magenta pill with a lit top and a halo. Plain: an empty magenta tube."""
    if not primary:
        return _tube(24, 14, 5, "#ff3df0", "#ffd0fb")
    w, h = 24, 14
    dep = _depths(_mask(w, h, 5))

    def col(x, y, d):
        if d == 0:
            return _c("#ff3df0", 0.3)
        if d == 1:
            return _c("#ff8cf6")
        if y == 2:
            return _c("#ffc2fa")
        if y == h - 3:
            return _c("#d12bc4")
        return _c("#ff3df0")
    return _paint(w, h, dep, col)


def btn_neon_trail(primary):
    """Dark glass with a dim cyan tube and a bright connector at each corner (the light runs on it: CosmeticFx)."""
    w, h, r = 24, 14, 3
    dep = _depths(_mask(w, h, r))
    lights = {(r, 0), (0, r), (w - 1 - r, 0), (w - 1, r), (r, h - 1), (0, h - 1 - r), (w - 1 - r, h - 1), (w - 1, h - 1 - r)}

    def col(x, y, d):
        if d == 0:
            return _c("#22e4ff") if (x, y) in lights else _c("#1d4a55" if primary else "#163a44")
        if d == 1:
            return _c("#0f2a33") if y == 1 else _c("#0a1d24")
        return _c("#06141a")
    return _paint(w, h, dep, col)


def btn_glitch(primary):
    """Black slab with clipped corners and a white frame torn into pink and cyan copies (chromatic split)."""
    w, h = 26, 14
    body = {(x, y) for x in range(1, w - 1) for y in range(h) if (x - 1) + y >= 2 and (w - 2 - x) + (h - 1 - y) >= 2}
    dep = _depths(body)
    frame = "#ffffff" if primary else "#a8977e"
    img = Image.new("RGBA", (w, h))
    for (x, y), d in dep.items():
        img.putpixel((x, y), _c("#0d0b09"))
    for (x, y), d in dep.items():
        if d == 0:
            for dx, hx in ((-1, "#ff3df0"), (1, "#22e4ff")):
                if 0 <= x + dx < w and dep.get((x + dx, y), 0) != 0:
                    img.putpixel((x + dx, y), _c(hx))
    for (x, y), d in dep.items():
        if d == 0:
            img.putpixel((x, y), _c(frame))
    for x, y in ((4, 0), (5, 0), (w - 6, h - 1), (w - 7, h - 1)):  # torn spots
        img.putpixel((x, y), _c("#ff3df0"))
    img.putpixel((2, 5), _c("#22e4ff", 0.8))
    img.putpixel((w - 3, 8), _c("#ff3df0", 0.8))
    return img


def btn_pixel(primary):
    """8-bit block: black outline with stepped corners, 2px highlight and 2px shadow. Main green, plain steel blue."""
    w, h = 20, 14
    dep = _depths(_mask(w, h, 2))
    p = ("#0f1a08", "#c4e39c", "#a8d07e", "#79a85a", "#4a6e34") if primary else ("#0a1422", "#d4e4f4", "#a9c3e0", "#6489b3", "#3f5f85")

    def col(x, y, d):
        if d == 0:
            return _c(p[0])
        if y >= h - 3 or x == w - 2:
            return _c(p[4])
        if y == 1 and x <= 3:
            return _c(p[1])
        if y in (1, 2) or x == 1:
            return _c(p[2])
        return _c(p[3])
    return _paint(w, h, dep, col)


# id -> draw fn, 9-slice borders (left, top, right, bottom, at 1x), and for the preview sheet only: tint
# (main, plain; None = drawn in colour), text colours, plain face colour. The USS rules ("Button cosmetics")
# use the same slices.
BUTTONS = {
    "button_gilded": (btn_gilded, (5, 5, 5, 6), ("#d9ad55", "#d9ad55"), ("#1c1408", "#f3cd75"), "#312922"),
    "button_wax_seal": (btn_wax, (7, 5, 7, 7), None, ("#ffd9d4", "#e0675e"), None),
    "button_stone": (btn_stone, (5, 4, 5, 6), ("#efe3cc", "#a8977e"), ("#0d0b09", "#efe3cc"), None),
    "button_scroll": (btn_scroll, (7, 4, 7, 5), None, ("#3a2c1b", "#d9ad55"), None),
    "button_iron": (btn_iron, (6, 5, 6, 6), None, ("#eef3f8", "#a9c3e0"), None),
    "button_rune": (btn_rune, (5, 5, 5, 5), None, ("#d6caff", "#d6caff"), None),
    "button_neon_outline": (btn_neon_outline, (5, 5, 5, 5), None, ("#cffbff", "#ffd0fb"), None),
    "button_neon_fill": (btn_neon_fill, (6, 5, 6, 5), None, ("#2a0026", "#ff8cf6"), None),
    "button_neon_trail": (btn_neon_trail, (5, 5, 5, 5), None, ("#fff0c4", "#cffbff"), None),
    "button_glitch": (btn_glitch, (5, 4, 5, 4), None, ("#efe3cc", "#efe3cc"), None),
    "button_pixel": (btn_pixel, (5, 5, 5, 6), None, ("#0f1a08", "#0a1422"), None),
    "button_shine": (btn_shine, (6, 8, 6, 5), ("#d9ad55", "#d9ad55"), ("#1c1408", "#f3cd75"), "#312922"),
}


def _hover(img):
    """Hover: every colour a fifth brighter (multiplied, so dark faces stay dark and lit edges glow; alpha kept)."""
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            if p[3]:
                px[x, y] = tuple(min(255, int(v * 1.2 + 6)) for v in p[:3]) + (p[3],)
    return out


def _pressed(img):
    """Pressed: one pixel lower (the lip disappears) and a touch darker."""
    out = Image.new("RGBA", img.size)
    out.paste(img.crop((0, 0, img.width, img.height - 1)), (0, 1))
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            if px[x, y][3]:
                px[x, y] = shade(px[x, y], 0.92)
    return out


def _nine(img, sl, w, h, s=2):
    """9-slice img to w x h at scale s, the way UI Toolkit draws -unity-slice-* (for the preview sheet)."""
    l, t, r, b = sl
    W, H = img.size
    xs, ys = [0, l, W - r, W], [0, t, H - b, H]
    dx, dy = [0, l * s, w - r * s, w], [0, t * s, h - b * s, h]
    out = Image.new("RGBA", (w, h))
    for j in range(3):
        for i in range(3):
            part = img.crop((xs[i], ys[j], xs[i + 1], ys[j + 1]))
            size = (max(1, dx[i + 1] - dx[i]), max(1, dy[j + 1] - dy[j]))
            out.alpha_composite(part.resize(size, Image.NEAREST), (dx[i], dy[j]))
    return out


def _tint(img, hx):
    if hx is None:
        return img
    t = hexc(hx)
    out = img.copy()
    px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            px[x, y] = (p[0] * t[0] // 255, p[1] * t[1] // 255, p[2] * t[2] // 255, p[3])
    return out


def buttons():
    """Art/Buttons/<cosmetic id>_<primary|plain>[_hover|_pressed].png: 9-sliced pixel sprites for the Button
    cosmetics (USS draws them at 2x with -unity-slice-*). Sheet: out/buttons_sheet.png, every style at 2x."""
    d = os.path.join(ART, "Buttons")
    os.makedirs(d, exist_ok=True)
    rows = []
    for bid, (fn, sl, tint, text, plain_bg) in BUTTONS.items():
        made = {}
        for kind in ("primary", "plain"):
            if bid == "button_scroll" and kind == "plain":
                continue  # an inked link: text only
            base = fn(kind == "primary")
            for state, img in (("", base), ("_hover", _hover(base)), ("_pressed", _pressed(base))):
                img.save(os.path.join(d, "%s_%s%s.png" % (bid, kind, state)))
                made[kind + state] = img
        rows.append((bid, made, sl, tint, text, plain_bg))

    os.makedirs(OUT, exist_ok=True)
    bw, bh, gap, pad, label_w = 132, 38, 16, 20, 150
    cols = [("primary", "Chop"), ("primary_hover", "Hover"), ("primary_pressed", "Pressed"), ("plain", "Sell all"), ("plain_hover", "Hover")]
    sheet = Image.new("RGBA", (label_w + len(cols) * (bw + gap) + pad, 64 + len(rows) * (bh + 22)), hexc("#1c1815"))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 18), "Button cosmetics (UI size: sprites 9-sliced at 2x)", font=font(22, True), fill=hexc("#d9ad55"))
    f = font(14, True)
    for r, (bid, made, sl, tint, text, plain_bg) in enumerate(rows):
        y = 64 + r * (bh + 22)
        dr.text((pad, y + 10), bid.replace("button_", ""), font=font(14), fill=hexc("#a8977e"))
        for c, (key, label) in enumerate(cols):
            x = label_w + c * (bw + gap)
            primary = key.startswith("primary")
            pressed = key.endswith("pressed")
            if key in made:
                if not primary and plain_bg:
                    ImageDraw.Draw(sheet).rounded_rectangle([x, y, x + bw - 1, y + bh - 1], radius=4, fill=hexc(plain_bg))
                img = _tint(made[key], tint[0 if primary else 1] if tint else None)
                sheet.alpha_composite(_nine(img, sl, bw, bh), (x, y))
                ty = y + bh // 2 - 10 + (2 if pressed else 0)
            else:  # scroll's plain button: an underlined link
                dr.line([x + 30, y + bh - 9, x + bw - 30, y + bh - 9], fill=hexc("#8a6a2c"))
                ty = y + bh // 2 - 10
            tw = dr.textlength(label, font=f)
            dr.text((x + (bw - tw) / 2, ty), label, font=f, fill=hexc(text[0 if primary else 1]))
    path = os.path.join(OUT, "buttons_sheet.png")
    sheet.save(path)
    print(path)
