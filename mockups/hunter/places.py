"""The five hunting places (placeholder art), made with Woodcutting's strip kit (Tools/ArtGen/art/wood_strip.py), so they sit in the same look.
scene(place, look) is the strip at 1x (960 x 72, sky included); the page shows it at 3x."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Tools/ArtGen"))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from art import farm_strip as fs, wood_strip as w  # noqa: E402

CX, W, H, shade = w.CX, w.W, w.H, w.shade
NEW = {
    "hunt_meadow": w.T("3a6c30 5a9038 84b448 b8d868", w.OAKB, "78ac40", "round", flower="f0c84c f4f0e0 d86a78"),
    "hunt_woods": w.T("24482c 386c34 56903c 88b850", w.OAKB, "567f36", "oak", flower="e0a050 d8583c", mist=.12),
    "hunt_highlands": w.T("1e4038 2e5c48 48785c 74a07c", w.YEWB, "7a9048", "conifer", flower="b888d8 e0c8f0", mist=.12),
    "hunt_marsh": w.T("38502c 566c34 7c8c44 a8ac60", "40342c 64543c 86704e", "587c44", "willow", flower="c8a0e0 e8e0f0", mist=.45),
    "hunt_frost": w.T("4c7090 86a8c4 c4dcec ffffff", "3c3440 5c5058 7c7078", "dce8f4", "conifer", flower="ffffff c0e0ff", soil=(.86, 1.02, 1.3), mist=.2),
}
w.TREES.update(NEW)
w.KINDS.update(NEW)
w.NO_TREE.update({"hunt_meadow": [(-1000, 1000)], "hunt_highlands": [(-150, 170)], "hunt_marsh": [(-30, 150)], "hunt_woods": [(-50, 130)], "hunt_frost": [(-40, 160)]})


def den(d, x, b, c, dark=(26, 20, 24), wd=46, h=26):
    """A rocky mound with a dark mouth."""
    d.polygon([(x, b), (x + wd * .08, b - h * .6), (x + wd * .3, b - h * .95), (x + wd * .6, b - h), (x + wd * .9, b - h * .55), (x + wd, b)], fill=c)
    d.polygon([(x + wd * .08, b - h * .6), (x + wd * .3, b - h * .95), (x + wd * .6, b - h), (x + wd * .5, b - h * .72), (x + wd * .2, b - h * .6)], fill=shade(c, 1.25))
    d.polygon([(x + wd * .74, b), (x + wd * .8, b - h * .5), (x + wd * .9, b - h * .55), (x + wd, b)], fill=shade(c, .72))
    d.pieslice((x + wd * .26, b - h * .62, x + wd * .7, b + h * .6), 180, 360, fill=dark)


def grass(d, xs, b, cols, r, n=9, h=(6, 13)):
    for x in xs:
        for i in range(n):
            q = r.randint(-7, 7)
            d.line((x + q, b, x + q + r.choice((-2, -1, 1, 2)), b - r.randint(*h)), fill=r.choice(cols))


def tracks(d, x0, x1, y, c):
    for i, x in enumerate(range(x0, x1, 9)):
        yy = y + (i % 2) * 2
        d.rectangle((x, yy, x + 1, yy), fill=c)
        d.point((x + 2, yy - 1), fill=c)


OLD = w.place


def place(pid, d, t, r):
    if pid not in NEW:
        return OLD(pid, d, t, r)
    if pid == "hunt_meadow":
        for x in w.spread(CX - 210, CX + 196):  # a warren
            d.ellipse((x, 38, x + 54, 62), fill=(104, 146, 58))
            d.arc((x, 38, x + 54, 62), 200, 320, fill=(150, 192, 84))
            for q in (10, 32):
                d.ellipse((x + q, 43, x + q + 10, 51), fill=(142, 100, 62))
                d.ellipse((x + q + 1, 44, x + q + 9, 51), fill=(40, 26, 22))
        for x in range(4, W, 14):
            grass(d, [x + r.randint(-5, 5)], 52, [(120, 166, 66), (150, 190, 82), (184, 200, 100), (92, 138, 56)], r, 6, (4, 10))
            if r.random() < .3:
                c = r.choice([(240, 200, 76), (244, 240, 224), (216, 106, 120)])
                X = x + r.randint(-4, 4)
                d.line((X, 51, X, 42), fill=(92, 138, 56))
                d.line((X - 1, 41, X + 1, 41), fill=c)
                d.line((X, 40, X, 42), fill=c)
                d.point((X, 41), fill=(250, 214, 96))
    elif pid == "hunt_woods":
        for x in w.spread(CX + 44):
            den(d, x, 52, (106, 102, 96), wd=64, h=33)
            for q in range(0, 40, 3):
                d.line((x + 10 + q, 52 - 27 - q % 4, x + 11 + q, 52 - 24 - q % 5), fill=(98, 142, 58))
        for x in w.spread(CX - 200, CX + 200):  # a fallen trunk with brackets
            d.rectangle((x, 44, x + 50, 51), fill=(96, 64, 44))
            d.line((x, 44, x + 50, 44), fill=(112, 152, 66))
            d.line((x, 45, x + 44, 45), fill=(82, 122, 54))
            d.ellipse((x + 47, 43, x + 53, 51), fill=(206, 160, 104))
            d.ellipse((x + 49, 45, x + 51, 49), fill=(150, 104, 66))
            for q in (10, 14, 32):
                d.line((x + q, 47, x + q + 3, 47), fill=(236, 170, 90))
        for x in w.spread(CX - 90, CX + 150, CX - 260, CX + 270):
            d.line((x, 51, x, 47), fill=(236, 226, 200))
            d.pieslice((x - 4, 42, x + 4, 50), 180, 360, fill=(206, 66, 48))
            d.point((x - 1, 44), fill=(250, 236, 220))
            d.point((x + 2, 45), fill=(250, 236, 220))
    elif pid == "hunt_highlands":
        for x in w.spread(CX - 240, CX - 60, CX + 86, CX + 236):
            w.rock(d, x, 52, 38, 17 + x % 7, (132, 128, 130), r)
            w.rock(d, x + 30, 52, 20, 9, (112, 108, 114), r)
        for x in range(3, W, 11):  # heather
            for q in range(5):
                X = x + r.randint(-4, 6)
                d.line((X, 52, X, 47 - q % 3), fill=(96, 112, 62))
                d.point((X, 46 - q % 3), fill=r.choice([(184, 124, 208), (214, 160, 228), (150, 96, 180)]))
    elif pid == "hunt_marsh":
        for x in w.spread(CX - 250, CX + 60):
            w.pond(d, x, x + 170, t, (74, 112, 112), (120, 160, 146))
        for x in w.spread(CX - 262, CX - 70, CX + 40, CX + 236, CX + 256):
            for q in range(0, 12, 3):
                h0 = 14 + (x + q * 5) % 9
                d.line((x + q, 53, x + q + 1, 53 - h0), fill=(134, 156, 70))
                d.rectangle((x + q, 53 - h0 - 5, x + q + 1, 53 - h0), fill=(116, 70, 44))
        for x in w.spread(CX - 40):  # a beaver lodge
            for q in range(26):
                a = r.uniform(-.5, .5)
                X, Y = x + r.randint(0, 34), 50 - r.randint(0, 9)
                d.line((X, Y, X + 12 * math.cos(a), Y + 12 * math.sin(a)), fill=r.choice([(120, 84, 54), (150, 108, 70), (90, 62, 42)]))
    else:
        for x in w.spread(CX + 70):
            den(d, x, 52, (150, 176, 204), (24, 34, 58), 62, 32)
            for q in (22, 30, 38):
                d.polygon([(x + q, 33 + abs(q - 30) // 4), (x + q + 3, 33 + abs(q - 30) // 4), (x + q + 1, 39)], fill=(236, 248, 255))
        for x in w.spread(CX - 220, CX - 80, CX + 210):  # ice
            for q, h in ((0, 16), (7, 24), (15, 13)):
                d.polygon([(x + q, 52), (x + q + 1, 52 - h * .7), (x + q + 4, 52 - h), (x + q + 8, 52)], fill=(140, 200, 236))
                d.line((x + q + 2, 50, x + q + 4, 52 - h + 1), fill=(232, 250, 255))


BASE_LAYERS = w.layers.__wrapped__


def layers(tid):
    far, near = BASE_LAYERS(tid)
    if tid in ("hunt_highlands", "hunt_frost"):  # peaks behind the far woods
        im = Image.new("RGBA", (W, H))
        d, r = ImageDraw.Draw(im), random.Random(7)
        cold = tid == "hunt_frost"
        for row, (step, top, c) in enumerate(((74, 1, (134, 152, 178)), (58, 10, (106, 126, 146)))):
            for x in range(-30, W, step):
                X, Y, q = x + r.randint(-10, 10), top + r.randint(0, 7), r.randint(34, 48)
                col = shade(c, 1.12) if cold else c
                d.polygon([(X - q, 46), (X, Y), (X + q, 46)], fill=col)
                d.polygon([(X, Y), (X + q, 46), (X + q * .3, 46), (X + 3, Y + 14)], fill=shade(col, .84))
                s = 14 if cold else 7
                d.polygon([(X - s * .9, Y + s), (X, Y), (X + s * .9, Y + s), (X + s * .4, Y + s - 2), (X, Y + s + 3), (X - s * .4, Y + s - 2)], fill=(240, 246, 252))
        a = np.asarray(far).copy()
        ridge = np.array([int(fs.HILL_Y(x + len(tid) * 60)) + (4 if not cold else 2) for x in range(W)])
        a[fs.YY < ridge[None, :], 3] = 0
        im.alpha_composite(Image.fromarray(a, "RGBA"))
        far = im
    return far, near


w.place, w.layers = place, layers


def scene(pid, look="day", t=.2):
    im = Image.fromarray(fs._sky(look), "RGB").convert("RGBA")
    im.alpha_composite(Image.open(os.path.join(fs.__file__, "../../../../Assets/Resources/Art/FarmStrip/clouds_light.png").replace("farm_strip.py/../", "")).convert("RGBA"))
    im.alpha_composite(Image.fromarray(w._lit(pid, look, 2, t), "RGBA"))
    return im


if __name__ == "__main__":
    o = Image.new("RGB", (1308, 150 * 5))
    for k, p in enumerate(NEW):
        s = scene(p, ["day", "day", "dawn", "day", "dusk"][k]).resize((2880, 216), 0)
        o.paste(s.crop((1440 - 654, 51, 1440 + 654, 195)).convert("RGB"), (0, k * 150))
    o.save(sys.argv[1])
