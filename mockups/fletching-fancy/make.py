"""Mockup: Fletching's workshop in living light, redrawn to the detail of Sailing's and Woodcutting's. Writes the loops, the
stills the page uses, and today against new. Run: python3 mockups/fletching-fancy/make.py, then node shot.js, then
python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art.living_workshop import N, frames  # noqa: E402 (built: the scene lives there now)

BG = (18, 16, 14)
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
    fr = frames(tall)
    name = "workshop-tall" if tall else "workshop"
    fr[STILL].save(os.path.join(HERE, name + ".png"))
    k = 2 if tall else 3  # whole pixels, so it stays sharp when shown bigger
    gif([flat(f).resize((f.width * k, f.height * k), 0) for f in fr], os.path.join(HERE, name + ".gif"))
    return fr[STILL]


def main():
    with Pool(2) as p:
        w, t = p.map(one, (False, True))
    ow, ot = (Image.open(os.path.join(HERE, n)) for n in ("today.png", "today-tall.png"))  # kept from before it was built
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
