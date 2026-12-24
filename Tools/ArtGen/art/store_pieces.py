"""The Shop page's furniture (Art/Ui/shop_*; ShopPanel.Cabinet.cs, shop.uss; mockups/shop-rework), drawn with the pantry's
lit canvas (living_pantry_kit.py) and shown at 3x: the cabinet's back, shelf, post, crown and base, and the price tags with
their pin, and the skills' drawers. Each is a tile or sliced (shop.uss gives the ends). Also the chains its tabs hang by, and the Frames chip's icon."""

import os
import random

import numpy as np
from PIL import Image, ImageDraw

from .core import hexc
from .living_pantry_kit import BAYER, LEVELS, Light, Pad, c, light
from .living_store import GOLD, WAL, WAL_DK, WAL_LT

AMB = (.44, .42, .42)


def save(d, p, name):
    """Lit from the upper left by a far lamp, so that the pieces tile."""
    rgb, _, _ = light(p, AMB, [Light(p.w / 2 - 300, p.h / 2 - 500, 700, 9e4, 9e4, (1.0, .84, .66), .44, 0, .25)])
    v = np.clip(rgb, 0, 255) / 255
    bayer = np.tile(BAYER - .5, (p.h // 4 + 1, p.w // 4 + 1))[:p.h, :p.w][..., None]
    v = np.clip(np.floor(np.clip(v, 0, 1) * LEVELS + bayer * .9 + .5), 0, LEVELS) * 255 / LEVELS
    a = (p.a > 0) * 255 if hasattr(p, "a") else np.full((p.h, p.w), 255)
    Image.fromarray(np.dstack([v, a]).astype(np.uint8), "RGBA").save(os.path.join(d, "shop_" + name + ".png"))


def back(d):
    """Dark teal boards behind the goods."""
    p = Pad(64, 48)
    for i in range(4):
        x, k = i * 16, (.40, .44, .38, .43)[i]
        p.wood(x, 0, x + 15, 47, c("#2f5558") * k, seed=31 + i, across=False, amt=.30, gl=.05)
        p.rect(x, 0, x, 47, c("#2f5558") * .20)
        p.rect(x + 1, 0, x + 1, 47, c("#2f5558") * .58)
    save(d, p, "back")


def shelf(d):
    """A board seen a little from above, a gold bead along its edge. Ends 8, middle tiles."""
    w, h = 80, 9
    p = Pad(w, h)
    p.wood(0, 0, w - 1, 3, c(WAL) * 1.75, seed=5, amt=.40, gl=.25)
    p.ny[0:4] = -.65
    p.rect(0, 0, w - 1, 0, c(WAL) * 1.25)
    p.rect(0, 4, w - 1, 4, "#f0c878", ny=-.6, gl=.6)
    p.wood(0, 5, w - 1, 7, c(WAL) * 1.15, seed=9, amt=.45, gl=.2)
    p.rect(0, 6, w - 1, 6, GOLD, ny=-.1, gl=.7)
    p.rect(0, 8, w - 1, 8, c(WAL_DK) * .7)
    save(d, p, "shelf")


def post(d):
    """A turned walnut post with a gold line. Ends 6, middle tiles."""
    w, h = 9, 60
    p = Pad(w, h)
    p.wood(0, 0, w - 1, h - 1, c(WAL) * 1.25, seed=14, across=False, amt=.40, gl=.2)
    for x, n in enumerate((-.8, -.6, -.35, -.1, 0, .1, .35, .6, .8)):
        p.nx[:, x] = n
    p.rect(0, 0, 0, h - 1, c(WAL_DK) * .7)
    p.rect(w - 1, 0, w - 1, h - 1, c(WAL_DK) * .55)
    p.rect(2, 0, 2, h - 1, c(WAL_LT) * 1.25, nx=-.4)
    p.rect(4, 0, 4, h - 1, GOLD, gl=.7)
    p.rect(5, 0, 5, h - 1, c(WAL_DK) * .9)
    save(d, p, "post")


def crown(d):
    """The cabinet's top: a cornice stepping out, dentils and a gold bead. Ends 14, middle tiles (dentils every 8)."""
    w, h = 92, 14
    p = Pad(w, h)
    p.wood(0, 0, w - 1, 3, c(WAL) * 1.7, seed=3, amt=.4, gl=.3)
    p.ny[0:4] = -.5
    p.rect(0, 0, w - 1, 0, c(WAL_LT) * 1.45, ny=-.8, gl=.4)
    p.rect(0, 4, w - 1, 4, c(WAL_DK) * .8)
    p.rect(1, 5, w - 2, 5, "#f0c878", ny=-.5, gl=.8)
    p.rect(1, 6, w - 2, 6, "#a87a2a", ny=.4, gl=.5)
    p.wood(2, 7, w - 3, 10, c(WAL_DK) * .9, seed=4, amt=.3)
    for x in range(4, w - 4, 8):
        p.rect(x, 7, x + 3, 9, c(WAL) * 1.4)
        p.rect(x, 7, x + 3, 7, c(WAL_LT) * 1.15, ny=-.6)
        p.rect(x + 3, 7, x + 3, 9, c(WAL) * .8, nx=.6)
    p.wood(3, 11, w - 4, 13, c(WAL) * 1.1, seed=6, amt=.35)
    p.rect(3, 13, w - 4, 13, c(WAL_DK) * .7)
    a = np.zeros((h, w))
    for y in range(h):
        i = 0 if y < 5 else 1 if y < 7 else 2 if y < 11 else 3
        a[y, i:w - i] = 1
    p.a = a
    save(d, p, "crown")


def base(d):
    """The drawers' rail and the plinth under the lowest shelf. Ends 14, middle tiles."""
    w, h = 92, 20
    p = Pad(w, h)
    p.wood(0, 0, w - 1, 15, c(WAL) * 1.05, seed=17, amt=.45, gl=.15)
    p.rect(0, 0, w - 1, 0, "#f0c878", ny=-.5, gl=.6)
    p.rect(0, 1, w - 1, 1, c(WAL_DK) * .8)
    p.rect(0, 14, w - 1, 14, c(WAL_DK) * .8)
    p.wood(0, 15, w - 1, 18, c(WAL) * 1.45, seed=18, amt=.4, gl=.2)
    p.rect(0, 15, w - 1, 15, c(WAL_LT) * 1.25, ny=-.7)
    p.rect(0, 19, w - 1, 19, c(WAL_DK) * .5)
    save(d, p, "base")


def drawer(d, name, k):
    """A skill's drawer front: a walnut board with a lit upper edge, sunk a little into the cabinet. Ends 3, middle tiles.
    k: how bright (one with something new in it is lit)."""
    w, h = 44, 19
    p = Pad(w, h)
    p.wood(0, 0, w - 1, h - 1, c(WAL) * k, seed=23, amt=.42, gl=.15)
    p.rect(0, 0, w - 1, h - 1, c(WAL_DK) * .45)
    p.wood(1, 1, w - 2, h - 2, c(WAL) * k, seed=23, amt=.26, gl=.10)
    p.rect(1, 1, w - 2, 1, c(WAL_LT) * k * 1.05, ny=-.7, gl=.3)
    p.rect(1, 1, 1, h - 2, c(WAL_LT) * k * .8, nx=-.5)
    p.rect(1, h - 2, w - 2, h - 2, c(WAL_DK) * .9, ny=.5)
    p.rect(w - 2, 2, w - 2, h - 2, c(WAL_DK) * .9, nx=.5)
    save(d, p, name)


def tag(d, name, paper, edge, rim=None):
    """A price tag: cream card with its corners cut, a brass eyelet at the top, a shadow under it. Ends 9, middle stretches."""
    w, h, r = 44, 17, random.Random(3)
    im = Image.new("RGBA", (w, h))
    px = im.load()
    P, E = c(paper), c(edge)
    T = lambda v, a=255: tuple(int(q) for q in np.clip(v, 0, 255)) + (a,)  # noqa: E731

    def inside(x, y):
        cut = 2 if y < 8 else 1
        return 0 <= x < w and 0 <= y < h - 1 and x + y >= cut and (w - 1 - x) + y >= cut and x + (h - 2 - y) >= 1 and (w - 1 - x) + (h - 2 - y) >= 1
    for y in range(h):
        for x in range(w):
            if inside(x, y):
                rim_px = not (inside(x - 1, y) and inside(x + 1, y) and inside(x, y - 1) and inside(x, y + 1))
                n = r.random()
                col = E if rim_px else P * (1.03 - .05 * n - .10 * y * y / (h * h))
                if rim and not rim_px and not (inside(x - 2, y) and inside(x + 2, y) and inside(x, y - 2) and inside(x, y + 2)):
                    col = c(rim)
                px[x, y] = T(col)
            elif inside(x, y - 1):
                px[x, y] = (12, 7, 4, 150)
    im.save(os.path.join(d, "shop_" + name + ".png"))


def pin(d):
    """The brass pin and thread a tag hangs by."""
    im = Image.new("RGBA", (5, 5))
    for (x, y), col in {(1, 0): "#fff0c0", (2, 0): "#f0c860", (3, 0): "#a87a2a", (1, 1): "#f0c860", (2, 1): "#d8a840", (3, 1): "#8a5e1c", (2, 2): "#7a5418", (2, 3): "#5a3c14", (2, 4): "#5a3c14"}.items():
        im.putpixel((x, y), tuple(int(v) for v in c(col)) + (255,))
    im.save(os.path.join(d, "shop_pin.png"))


def frame(d):
    """The Frames chip's icon: a gilded picture frame round a small landscape."""
    im = Image.new("RGBA", (12, 12))
    p = ImageDraw.Draw(im)
    p.rectangle([0, 1, 11, 11], fill=hexc("#5a3c10"))
    p.rectangle([0, 1, 11, 10], fill=hexc("#d9a03c"))
    p.line([0, 1, 11, 1], fill=hexc("#ffe39a"))
    p.line([0, 1, 0, 10], fill=hexc("#f0c860"))
    p.line([11, 2, 11, 10], fill=hexc("#8a5e1c"))
    p.rectangle([2, 3, 9, 8], fill=hexc("#7fb8d8"))
    p.rectangle([2, 7, 9, 8], fill=hexc("#4f7a34"))
    p.line([5, 6, 7, 6], fill=hexc("#4f7a34"))
    p.point((8, 4), fill=hexc("#fff0c0"))
    for x in (0, 11):
        p.point((x, 1), fill=hexc("#fff6d8"))
    im.save(os.path.join(d, "shop_frame.png"))


def chain(d):
    """Art/Ui/tab_chain: the brass chain a shop tab hangs from (shop.uss .shop-tab-chain), two links, repeated down."""
    img = Image.new("RGBA", (3, 8))
    p = ImageDraw.Draw(img)
    p.rectangle([0, 0, 2, 3], outline=hexc("#d8b060"))  # a link face on
    p.point((2, 2), fill=hexc("#8a6428"))
    p.line([1, 3, 1, 7], fill=hexc("#a87c38"))  # and one edge on
    p.point((1, 5), fill=hexc("#f4d890"))
    img.save(os.path.join(d, "tab_chain.png"))


def build(d):
    """Writes every piece into d (Art/Ui)."""
    for piece in (back, shelf, post, crown, base, pin, chain, frame):
        piece(d)
    drawer(d, "drawer", .85)
    drawer(d, "drawer_lit", 1.35)
    tag(d, "tag", "#f1e3bf", "#8a6236")
    tag(d, "tag_can", "#fbeec8", "#6b4310", "#e0a838")  # you can buy it: a gold edge
    tag(d, "tag_on", "#fff6d8", "#7a4c10", "#ffce4c")   # the picked thing
    tag(d, "tag_off", "#a2927a", "#5c4a36")             # locked
