"""Mockup: the forager's tent (Foraging's living light backdrop) brought up to the detail of Woodcutting's and Sailing's
places, everything where it is today. Writes the loops, the stills the page uses, and the comparisons.
Run: python3 make.py (15 s), node shot.js, python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tent  # noqa: E402
from kit import BG, N  # noqa: E402
from art import living_forest, living_tent  # noqa: E402

STILL = 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
GOLD, DARK = (243, 205, 117), (13, 11, 9)


def path(n):
    return os.path.join(HERE, n)


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def font(n):
    return ImageFont.truetype(FONT, n) if os.path.exists(FONT) else ImageFont.load_default(n)


def gif(fr, name, k):
    """One palette for the whole loop, so still pixels never shimmer. Each colour counts by the root of how often it is
    used, so the few blue, violet and red pixels keep theirs. Whole pixels (k), so it stays sharp when shown bigger."""
    a = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    px = np.concatenate([px, px[:-len(px) % 512]]).reshape(-1, 512, 3)
    pal = Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    q = [f.resize((f.width * k, f.height * k), 0).quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path(name), save_all=True, append_images=q[1:], duration=[80, 80, 90] * (N // 3), loop=0, disposal=1)


def one(tall):
    fr = tent.frames(tall)
    name = "tent-tall" if tall else "tent"
    fr[STILL].save(path(name + ".png"))
    gif([flat(f) for f in fr], name + ".gif", 2 if tall else 3)
    return fr[STILL]


def forest():
    return living_forest.frames()[STILL]


def rows(ims, name, k=3):
    W, H = ims[0][1].width * k, ims[0][1].height * k
    out = Image.new("RGB", (W + 40, (H + 56) * len(ims) + 16), DARK)
    d = ImageDraw.Draw(out)
    for i, (label, im) in enumerate(ims):
        d.text((22, 14 + i * (H + 56)), label, GOLD, font(26))
        out.paste(im.resize((W, H), 0), (20, 52 + i * (H + 56)))
    out.save(path(name), optimize=True)


def main():
    if not os.path.exists(path("today.png")):  # kept from before it is built
        living_tent.frames()[STILL].save(path("today.png"))
        living_tent.frames(True)[STILL].save(path("today-tall.png"))
    with Pool(3) as p:
        wood = p.apply_async(forest)
        w, t = p.map(one, (False, True))
        wood = wood.get()
    ow, ot = (Image.open(path(n)) for n in ("today.png", "today-tall.png"))
    rows([("TODAY", flat(ow)), ("NEW", flat(w))], "0-today-vs-new.png")
    sail = Image.open(path("../sailing-backdrop/1-every-place.png")).convert("RGB").crop((10, 24, 874, 324)).resize((432, 150), 0)
    rows([("WOODCUTTING", flat(wood)), ("SAILING", sail), ("FORAGING, NEW", flat(w))], "1-beside-the-others.png")
    k = 3
    out = Image.new("RGB", (144 * k * 2 + 60, 256 * k + 72), DARK)
    d = ImageDraw.Draw(out)
    for i, (im, n) in enumerate(((ot, "TODAY"), (t, "NEW"))):
        d.text((22 + i * (144 * k + 20), 14), n, GOLD, font(26))
        out.paste(flat(im).resize((144 * k, 256 * k), 0), (20 + i * (144 * k + 20), 52))
    out.save(path("2-upright.png"), optimize=True)


def grid():
    """The page shots (shot.js) side by side: the list over today's tent and over the new one, both at 45%."""
    names = [path("tmp-%d.png" % i) for i in range(2)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, h + 56), DARK)
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY", "NEW"))):
        d.text((14 + i * (w + 10), 14), t, GOLD, font(24))
        out.paste(im, (10 + i * (w + 10), 50))
    out.save(path("3-in-page.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
