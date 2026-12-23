"""The Reaper's cabinet and price tags, shown at 3x: the Shop's pieces (mockups/shop-rework/pieces.py) in black wood, bone and
iron. Each is a 3-slice or a tile, as the game would load it. python3 pieces.py writes art/*.png."""

import os
import random

import numpy as np
from PIL import Image

from crypt import BONE, BONE_DK, EBON, EBON_DK, EBON_LT, HERE, IRON, SOUL, SOULHI, candle, flame, skull
from art.living_pantry_kit import BAYER, LEVELS, Light, Pad, c, light, mix

OUT = os.path.join(HERE, "art")


def save(p, name, k=1.0, shape=False, lamps=()):
    """Lit from the upper left by a far, cold lamp, so that the pieces tile; shape: see-through where nothing was drawn."""
    rgb, _, _ = light(p, (.42, .39, .48), [Light(p.w / 2 - 300, p.h / 2 - 500, 700, 9e4, 9e4, (.80, .84, 1.0), .46 * k, 0, .25)] + list(lamps))
    v = np.clip(rgb, 0, 255) / 255
    d = np.tile(BAYER - .5, (p.h // 4 + 1, p.w // 4 + 1))[:p.h, :p.w][..., None]
    v = np.clip(np.floor(np.clip(v, 0, 1) * LEVELS + d * .9 + .5), 0, LEVELS) * 255 / LEVELS
    a = p.a * 255 if shape else np.full((p.h, p.w), 255)
    Image.fromarray(np.dstack([v, a]).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png"))


def back():
    """Boards the colour of old blood gone black."""
    p = Pad(64, 48)
    for i in range(4):
        x, k = i * 16, (.40, .45, .37, .43)[i]
        p.wood(x, 0, x + 15, 47, c("#54303f") * k, seed=31 + i, across=False, amt=.36, gl=.05)
        p.rect(x, 0, x, 47, c("#54303f") * .16)
        p.rect(x + 1, 0, x + 1, 47, c("#54303f") * .60)
    save(p, "back")


def shelf():
    """A black board, a row of teeth along its edge. Ends 8, the middle tiles (a tooth every 4)."""
    w, h = 80, 9
    p = Pad(w, h)
    p.wood(0, 0, w - 1, 3, c(EBON) * 1.75, seed=5, amt=.42, gl=.25)
    p.ny[0:4] = -.65
    p.rect(0, 0, w - 1, 0, c(EBON) * 1.25)
    p.rect(0, 4, w - 1, 4, EBON_LT, ny=-.6, gl=.6)
    p.rect(0, 5, w - 1, 8, c(EBON_DK) * .8)
    r = random.Random(2)
    for x in range(0, w, 4):
        ln = 7 if r.random() < .75 or x < 8 or x >= w - 8 else 6
        p.rect(x, 5, x + 2, ln, c(BONE) * r.uniform(.80, 1.02), ny=-.1, gl=.3)
        p.rect(x + 2, 5, x + 2, ln, BONE_DK)
        p.rect(x, 5, x + 2, 5, c(BONE) * .62)
    p.rect(0, 8, w - 1, 8, c(EBON_DK) * .7)
    save(p, "shelf")


def post():
    """A spine up a black post. The whole tiles every 12."""
    w, h = 9, 60
    p = Pad(w, h)
    p.wood(0, 0, w - 1, h - 1, c(EBON) * 1.0, seed=14, across=False, amt=.40, gl=.2)
    p.rect(0, 0, 0, h - 1, c(EBON_DK) * .7)
    p.rect(w - 1, 0, w - 1, h - 1, c(EBON_DK) * .55)
    p.rect(1, 0, 1, h - 1, EBON_LT, nx=-.4)
    for y in range(0, h, 12):
        p.rect(3, y + 9, 5, y + 11, c(BONE_DK) * .55)
        p.rect(2, y + 2, 6, y + 7, BONE, gl=.2)
        p.nx[y + 2:y + 8, 2:7] = np.array([-.7, -.35, 0, .4, .75])
        p.rect(1, y + 3, 7, y + 4, c(BONE) * .92, ny=-.2)
        p.rect(1, y + 5, 1, y + 5, BONE_DK)
        p.rect(7, y + 5, 7, y + 5, BONE_DK)
        p.rect(2, y + 8, 6, y + 8, c(BONE_DK) * .8, ny=.5)
        p.rect(3, y + 2, 5, y + 2, mix(BONE, "#ffffff", .3), ny=-.6)
        p.dot(4, y + 6, c(BONE_DK) * .6)
    save(p, "post")


def crown():
    """The cabinet's top: a cornice over a jaw of fangs. Ends 14, the middle tiles (a fang every 8)."""
    w, h = 92, 14
    p = Pad(w, h)
    p.wood(0, 0, w - 1, 3, c(EBON) * 1.7, seed=3, amt=.4, gl=.3)
    p.ny[0:4] = -.5
    p.rect(0, 0, w - 1, 0, c(EBON_LT) * 1.45, ny=-.8, gl=.4)
    p.rect(0, 4, w - 1, 4, c(EBON_DK) * .8)
    p.rect(1, 5, w - 2, 5, BONE, ny=-.5, gl=.5)
    p.rect(1, 6, w - 2, 6, BONE_DK, ny=.4)
    p.rect(2, 7, w - 3, 10, "#160c14")
    for x in range(4, w - 4, 8):
        for d, (a, b) in enumerate(((0, 4), (0, 4), (1, 3), (2, 2))):
            p.rect(x + a, 7 + d, x + b, 7 + d, c(BONE) * (1.0 - .07 * d), nx=.1)
            p.rect(x + b, 7 + d, x + b, 7 + d, BONE_DK, nx=.6)
        p.rect(x + 6, 7, x + 6, 8, c(BONE) * .8)
    p.wood(3, 11, w - 4, 13, c(EBON) * 1.1, seed=6, amt=.35)
    p.rect(3, 11, w - 4, 11, EBON_LT, ny=-.6)
    p.rect(3, 13, w - 4, 13, c(EBON_DK) * .7)
    a = np.zeros((h, w), bool)
    for y in range(h):
        i = 0 if y < 5 else 1 if y < 7 else 2 if y < 11 else 3
        a[y, i:w - i] = 1
    p.a = a
    save(p, "crown", shape=True)


def base():
    """The plinth under the lowest shelf. Ends 14, the middle tiles."""
    w, h = 92, 20
    p = Pad(w, h)
    p.wood(0, 0, w - 1, 15, c(EBON) * .95, seed=17, amt=.45, gl=.15)
    p.rect(0, 0, w - 1, 0, BONE, ny=-.5, gl=.5)
    p.rect(0, 1, w - 1, 1, c(EBON_DK) * .8)
    p.rect(0, 14, w - 1, 14, c(EBON_DK) * .8)
    p.wood(0, 15, w - 1, 18, c(EBON) * 1.45, seed=18, amt=.4, gl=.2)
    p.rect(0, 15, w - 1, 15, c(EBON_LT) * 1.25, ny=-.7)
    p.rect(0, 19, w - 1, 19, c(EBON_DK) * .5)
    save(p, "base")


def crest():
    """The skull at the crown's middle, horned, its eyes lit: stands over the cornice."""
    p = Pad(37, 26)
    for s in (-1, 1):
        o = p.new()
        X = lambda *v: [(18 + s * a, b) for a, b in v]  # noqa: E731
        o.poly(X((5, 7), (10, 5), (14, 1), (17, 0), (16, 5), (12, 10), (6, 12)), "#7c6c5c", nx=s * .3, gl=.3)
        for k in range(3):
            o.line(X((8 + k * 3, 5 - k * 1.6), (9 + k * 3, 10 - k * 2)), "#4c4038")
        p.comp(o, .45, None)
    o = p.new()
    skull(o, 18, 13, 1.75, BONE)
    for s in (-1, 1):
        o.dot(18 + s * 3, 12, SOULHI, em=1)
        o.dot(18 + s * 4, 12, SOUL, em=1)
        o.dot(18 + s * 3, 13, SOUL, em=1)
    p.comp(o, .42, None)
    save(p, "crest", 1.1, True)


def candles():
    """Candles melted onto the cabinet's top."""
    p = Pad(26, 24)
    ls = []
    for x, w, h in ((5, 4, 7), (12, 4, 13), (20, 3, 5)):
        o = p.new()
        candle(o, x, 23, w, h)
        p.comp(o, .5, None)
        o = p.new()
        flame(o, x, 21 - h, 7, .1, x * .1)
        p.comp(o, 1, None)
        ls.append(Light(x, 20 - h, 8, 16, 16, (.62, .42, 1.0), .8, 0, .4))
    save(p, "candles", .8, True, ls)


def web():
    """A cobweb for a top left corner."""
    im = Image.new("RGBA", (30, 26))
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    ends = [(29, 1), (25, 9), (17, 17), (9, 23), (1, 25)]
    for x, y in ends:
        d.line([(0, 0), (x, y)], fill=(196, 190, 214, 105))
    for q in (.28, .50, .72, .92):
        pts = [(x * q, y * q) for x, y in ends]
        for a, b in zip(pts, pts[1:]):
            m = ((a[0] + b[0]) / 2 * .90, (a[1] + b[1]) / 2 * .90)
            d.line([a, m, b], fill=(196, 190, 214, int(120 - 50 * q)))
    d.line([(17, 17), (17, 22)], fill=(196, 190, 214, 80))
    d.rectangle([16, 22, 18, 24], fill=(24, 16, 26, 255))
    d.point([(15, 21), (19, 21), (15, 25), (19, 25), (14, 23), (20, 23)], fill=(24, 16, 26, 255))
    d.point((17, 24), fill=(200, 50, 50, 255))
    im.save(os.path.join(OUT, "web.png"))


def claws():
    """Something was shut in here once: four gouges in the back boards."""
    im = Image.new("RGBA", (30, 26))
    px = im.load()
    for k in range(4):
        for i in range(24 - abs(k - 1) * 3):
            x, y = 3 + k * 6 + int(i * .32 + 1.2 * np.sin(i * .3 + k)), 1 + abs(k - 1) + i
            w = 2 if 4 < i < 16 else 1
            for j in range(w):
                px[x + j, y] = (12, 6, 10, 230)
            px[x + w, y] = (134, 88, 96, 150)
    im.save(os.path.join(OUT, "claws.png"))


def cage():
    """His Keep's front: iron bars (a tile, 18 wide) and the rails they stand in (tiles)."""
    p = Pad(18, 60)
    for j, (k, n) in enumerate(((.55, -.5), (1.25, -.2), (.72, .5))):
        p.rect(8 + j, 0, 8 + j, 59, c(IRON) * k, nx=n, gl=.9)
    for y in (0,):
        p.rect(7, y, 11, y + 3, c(IRON) * 1.0, ny=-.3, gl=.9)
        p.rect(7, y + 3, 11, y + 3, c(IRON) * .5)
    save(p, "bars", 1.1, True)
    p = Pad(18, 6)
    p.rect(0, 0, 17, 4, IRON, gl=.6)
    p.rect(0, 0, 17, 0, c(IRON) * 1.5, ny=-.6, gl=.8)
    p.rect(0, 4, 17, 4, c(IRON) * .5, ny=.6)
    p.rect(0, 5, 17, 5, c(IRON) * .25)
    p.rect(8, 1, 10, 3, c(IRON) * 1.4, ny=-.3, gl=1)
    p.dot(10, 3, c(IRON) * .6)
    save(p, "rail", 1.0)


def lock():
    """The cage's lock: an iron face with an open eye."""
    p = Pad(19, 23)
    o = p.new()
    for x in (4, 5, 13, 14):
        o.rect(x, 3, x, 9, c(IRON) * (1.3 if x in (4, 13) else .7), gl=1)
    o.rect(5, 1, 13, 2, c(IRON) * 1.2, ny=-.5, gl=1)
    o.dot(4, 2, IRON, gl=1)
    o.dot(14, 2, c(IRON) * .7, gl=1)
    p.comp(o, .7, None)
    o = p.new()
    o.bevel(1, 8, 17, 21, c(IRON) * .95, 1.5, .5, gl=.6)
    for x, y in ((3, 10), (15, 10), (3, 19), (15, 19)):
        o.dot(x, y, c(IRON) * 1.8, gl=1)
    o.ball(9, 14.5, 5.4, 3.6, "#160e1c")
    o.ball(9, 14.5, 4.2, 2.7, "#a06bff", em=1)
    o.rect(9, 12, 9, 17, "#160e1c", em=1)
    o.dot(7, 13, "#ece0ff", em=1)
    p.comp(o, .5, None)
    save(p, "lock", 1.0, True)


def bones():
    """The last one who tried to take his things back: bones heaped under empty shackles."""
    p = Pad(58, 37)
    for x, ln in ((12, 9), (27, 6)):
        o = p.new()
        for y in range(0, ln, 3):
            o.rect(x - y % 2, y, x + y % 2, y + 1, IRON if y % 2 else c(IRON) * .6, gl=.8)
        for i in range(18):
            a = 6.2832 * i / 18
            o.dot(x + np.cos(a) * 3.2, ln + 3 + np.sin(a) * 3, IRON, gl=.8)
        p.comp(o, .6, None)
    b, DK = 35, c("#1c1218")

    def bone(pts, k=1.0, w=2, knob=True):
        o = p.new()
        o.line(pts, DK, width=w + 2)
        if knob:
            for x, y in (pts[0], pts[-1]):
                o.ball(x, y, 2.6, 2.6, DK)
        o.line(pts, c(BONE) * k, width=w, ny=-.2)
        if knob:
            for x, y in (pts[0], pts[-1]):
                o.ball(x, y, 1.5, 1.5, mix(BONE, "#ffffff", .2))
        p.comp(o, 1, None)
    bone(((3, b - 1), (19, b - 4)), .85)
    bone(((7, b - 9), (15, b - 1)), .95)
    bone(((36, b - 1), (54, b - 2)), .85)
    for k in range(5):  # a ribcage on its side
        bone(((19 + k * 4, b - 15), (16 + k * 4, b - 10), (17 + k * 4, b - 3)), .98 - .08 * k, 1, False)
    bone(((17, b - 15), (38, b - 17)), 1)
    o = p.new()
    skull(o, 47, b - 9, 1.5, BONE)
    p.comp(o, .42, None)
    save(p, "bones", .95, True)


def tag(name, paper, edge, ink, rim=None, stain=True):
    """A toe tag: old paper with its top corners cut deep and a ringed hole, foxed at the foot. Ends 9, the middle stretches."""
    w, h, r = 44, 17, random.Random(3)
    im = Image.new("RGBA", (w, h))
    px = im.load()
    P, E = c(paper), c(edge)
    T = lambda v, a=255: tuple(int(q) for q in np.clip(v, 0, 255)) + (a,)  # noqa: E731
    nick = {(0, 9), (0, 10), (w - 1, 6), (w - 1, 12), (w - 1, 13), (6, h - 2), (31, h - 2), (32, h - 2)}  # worn edges

    def inside(x, y):
        return 0 <= x < w and 0 <= y < h - 1 and x + y >= 4 and (w - 1 - x) + y >= 4 and (x, y) not in nick
    for y in range(h):
        for x in range(w):
            if inside(x, y):
                near = lambda d: not (inside(x - d, y) and inside(x + d, y) and inside(x, y - d) and inside(x, y + d))  # noqa: E731
                col = E if near(1) else P * (1.03 - .07 * r.random() - .16 * (y / h) ** 2)
                if rim and not near(1) and near(2):
                    col = c(rim)
                elif stain and not near(1) and (x, y) in ((41, 12), (41, 13), (40, 13), (41, 14), (40, 14), (39, 14), (38, 14), (41, 10)):
                    col = mix(col, "#7a1a22", .5)
                px[x, y] = T(col)
            elif inside(x, y - 1):
                px[x, y] = (8, 4, 8, 160)
    im.save(os.path.join(OUT, name + ".png"))


def nail():
    """The iron nail and twine a tag hangs by."""
    im = Image.new("RGBA", (5, 5))
    for (x, y), col in {(1, 0): "#c8c4dc", (2, 0): "#9a96b0", (3, 0): "#5c5870", (1, 1): "#8a86a0", (2, 1): "#6a6680", (3, 1): "#3c3850", (2, 2): "#8a7258", (1, 3): "#a88c6c", (2, 3): "#6a543e", (2, 4): "#a88c6c"}.items():
        im.putpixel((x, y), tuple(int(v) for v in c(col)) + (255,))
    im.save(os.path.join(OUT, "nail.png"))


def sheet(path):
    names = sorted(n for n in os.listdir(OUT) if n.endswith(".png") and not n.startswith("crypt"))
    o, x, y, hh = Image.new("RGB", (1500, 900), "#3a3040"), 10, 10, 0
    for n in names:
        i = Image.open(os.path.join(OUT, n)).convert("RGBA")
        i = i.resize((i.width * 5, i.height * 5), 0)
        if x + i.width > 1490:
            x, y, hh = 10, y + hh + 10, 0
        o.paste(i, (x, y), i)
        x, hh = x + i.width + 10, max(hh, i.height)
    o.save(path)


if __name__ == "__main__":
    import sys
    os.makedirs(OUT, exist_ok=True)
    back(), shelf(), post(), crown(), base(), crest(), candles(), web(), claws(), cage(), lock(), bones(), nail()
    tag("tag", "#cbbf9f", "#54483c", None)
    tag("tag_can", "#d9d0b4", "#1c4a48", None, "#46c4b4")
    tag("tag_on", "#f0ead2", "#1f6a64", None, "#7ffbe8", False)
    tag("tag_off", "#837a7c", "#3a323c", None)
    if len(sys.argv) > 1:
        sheet(sys.argv[1])
