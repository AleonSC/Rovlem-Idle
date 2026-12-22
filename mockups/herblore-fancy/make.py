"""Mockup (built): Herblore's living light cellar redrawn. Writes the loops, the stills the page uses, and today against new.
Run: python3 mockups/herblore-fancy/make.py, then node shot.js, then python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art.living_herblore import N, frames  # noqa: E402 (built: the scene lives there now)

BG, GOLD, INK = (18, 16, 14), (243, 205, 117), (13, 11, 9)
STILL = {False: 6, True: 18}  # the frame shown: idle, brewing
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def at(n):
    return os.path.join(HERE, n)


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def gif(fr, path):
    """One palette for the whole loop, so still pixels never shimmer; rare colours count for more than their share."""
    a = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::4]])
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    px = np.concatenate([px, px[:-len(px) % 512]]).reshape(-1, 512, 3)
    pal = Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[80, 80, 90] * (N // 3), loop=0, disposal=1)


def one(a):
    tall, brew = a
    fr = frames(tall, brew)
    name = "cellar" + ("-tall" if tall else "") + ("-brew" if brew else "")
    fr[STILL[brew]].save(at(name + ".png"))
    k = 2 if tall else 3  # whole pixels, so it stays sharp when shown bigger
    gif([flat(f).resize((f.width * k, f.height * k), 0) for f in fr], at(name + ".gif"))
    return fr[STILL[brew]]


def sheet(ims, k, cols, path):
    """Labelled pictures at k times their size."""
    f = ImageFont.truetype(FONT, 26)
    w, h = ims[0][1].width * k, ims[0][1].height * k
    rows = -(-len(ims) // cols)
    out = Image.new("RGB", (cols * (w + 20) + 20, rows * (h + 56) + 16), INK)
    d = ImageDraw.Draw(out)
    for i, (n, im) in enumerate(ims):
        x, y = 20 + i % cols * (w + 20), i // cols * (h + 56)
        d.text((x + 2, y + 14), n, GOLD, f)
        out.paste(flat(im).resize((w, h), 0), (x, y + 52))
    out.save(at(path), optimize=True)


def main():
    with Pool(4) as p:
        w, wb, t, tb = p.map(one, ((False, False), (False, True), (True, False), (True, True)))
    o, ob, ot, otb = (Image.open(at("today%s.png" % n)) for n in ("", "-brew", "-tall", "-tall-brew"))  # kept from before
    sheet((("TODAY", o), ("NEW", w), ("NEW, WHILE BREWING", wb)), 3, 1, "0-today-vs-new.png")
    sheet((("TODAY", ot), ("NEW", t), ("NEW, BREWING", tb)), 3, 3, "3-upright.png")


def grid():
    """The page shots (shot.js) on one sheet, labelled."""
    names = [at("tmp-%d.png" % i) for i in range(4)]
    sheet(list(zip(("TODAY (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, BRIGHTER (45%)", "B, WHILE BREWING"),
                   [Image.open(n).convert("RGBA") for n in names])), 1, 2, "2-dimming.png")
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
