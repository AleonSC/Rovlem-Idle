"""Mockup: Foraging's own backdrop in living light (the tent you see while you aren't foraging), redrawn in detail. Writes the
loops, the stills the page uses, and today against new. Run: python3 mockups/forage-tent-fancy/make.py, then node shot.js,
then python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from kit import BG, FPS, N, ROOT
from tent import Tent

HERE = os.path.dirname(os.path.abspath(__file__))
STILL = 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def gif(fr, path):
    """One palette for the whole loop, so still pixels never shimmer. Each colour counts by the root of how often it is
    used, so the few blue, violet and red pixels keep theirs."""
    a = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    w = 512
    px = np.concatenate([px, px[:-len(px) % w]]).reshape(-1, w, 3)
    pal = Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[80, 80, 90] * (N // 3), loop=0, disposal=1)


def one(tall):
    s = Tent(tall)
    fr = [s.frame(i / N) for i in range(N)]
    name = "tent-tall" if tall else "tent"
    fr[STILL].save(os.path.join(HERE, name + ".png"))
    k = 2 if tall else 3  # whole pixels, so it stays sharp when shown bigger
    gif([flat(f).resize((f.width * k, f.height * k), 0) for f in fr], os.path.join(HERE, name + ".gif"))
    return fr[STILL]


def old(tall):
    from art import living_backdrops as lb
    return lb.frames("foraging", tall)[STILL]


def main():
    with Pool(4) as p:
        new, olds = p.map_async(one, (False, True)), p.map_async(old, (False, True))
        (w, t), (ow, ot) = new.get(), olds.get()
    ow.save(os.path.join(HERE, "today.png"))
    ot.save(os.path.join(HERE, "today-tall.png"))
    f = ImageFont.truetype(FONT, 26)
    W, H, k = 432 * 3, 150 * 3, 3
    out = Image.new("RGB", (W + 40, (H + 56) * 2 + 16), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (im, n) in enumerate(((ow, "TODAY"), (w, "NEW"))):
        d.text((22, 14 + i * (H + 56)), n, (243, 205, 117), f)
        out.paste(flat(im).resize((W, H), 0), (20, 52 + i * (H + 56)))
    out.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    out = Image.new("RGB", (144 * k * 2 + 60, 256 * k + 72), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (im, n) in enumerate(((ot, "TODAY"), (t, "NEW"))):
        d.text((22 + i * (144 * k + 20), 14), n, (243, 205, 117), f)
        out.paste(flat(im).resize((144 * k, 256 * k), 0), (20 + i * (144 * k + 20), 52))
    out.save(os.path.join(HERE, "3-upright.png"), optimize=True)


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype(FONT, 24)
    names = [os.path.join(HERE, "tmp-%d.png" % i) for i in range(4)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * 2), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, BRIGHTER (45%)", "B, LIST HIDDEN WITH THE EYE"))):
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 56)
        d.text((x + 4, y + 14), t, (243, 205, 117), f)
        out.paste(im, (x, y + 50))
    out.save(os.path.join(HERE, "2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
