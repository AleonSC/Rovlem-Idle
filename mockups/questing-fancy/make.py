"""Mockup (built): the Questing page's guild hall in living light, redrawn at the detail of the other skills' rooms. Writes the loops, wide
and upright, and the old one (kept in today*.png) against the new. Run: python3 mockups/questing-fancy/make.py, then node shot.js,
then python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "Tools", "ArtGen")]
from art.living_questing import N, Hall  # noqa: E402 (built: the scene lives there now)

BG = (18, 16, 14)
STILL = 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
DIM, GOLD = (168, 151, 126), (243, 205, 117)


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def gif(fr, path):
    """One palette for the whole loop, so still pixels never shimmer. Each colour counts by the root of how often it is used."""
    a = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    px = np.concatenate([px, px[:-len(px) % 512]]).reshape(-1, 512, 3)
    pal = Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[80, 80, 90] * (len(q) // 3), loop=0, disposal=1)


def some(a):
    tall, frames = a
    room = Hall(tall)
    return [room.frame(i) for i in frames]


def main():
    jobs = [(t, range(k, k + 12)) for t in (False, True) for k in range(0, N, 12)]
    with Pool() as p:
        out = p.map(some, jobs, 1)
    f, name = ImageFont.truetype(FONT, 26), lambda n: os.path.join(HERE, n)
    for tall in (False, True):
        fr = sum((o for (t, _), o in zip(jobs, out) if t == tall), [])
        x = "-tall" if tall else ""
        z = 3 if tall else 2  # whole pixels, so it stays sharp when shown bigger
        gif([flat(i).resize((i.width * z, i.height * z), 0) for i in fr], name("hall%s.gif" % x))
        fr[STILL].save(name("new%s.png" % x))
        ims = [Image.open(name("today%s.png" % x)), fr[STILL]]
        W, H = [v * 3 for v in ims[0].size]
        sheet = Image.new("RGB", (W * 2 + 60, H + 66) if tall else (W + 40, 2 * (H + 56) + 10), (13, 11, 9))
        d = ImageDraw.Draw(sheet)
        for i, im in enumerate(ims):
            x_, y_ = (20 + i * (W + 20), 10) if tall else (20, 10 + i * (H + 56))
            d.text((x_ + 2, y_), ("TODAY", "NEW")[i], (DIM, GOLD)[i], f)
            sheet.paste(flat(im).resize((W, H), 0), (x_, y_ + 40))
        sheet.save(name("3-upright.png" if tall else "0-today-vs-new.png"), optimize=True)


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype(FONT, 24)
    names = [os.path.join(HERE, "tmp-%d.png" % i) for i in range(4)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 2 + 30, (h + 56) * 2), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, BRIGHTER (45%)", "B, WITH A QUEST PICKED"))):
        x, y = 10 + i % 2 * (w + 10), i // 2 * (h + 56)
        d.text((x + 4, y + 14), t, GOLD, f)
        out.paste(im, (x, y + 50))
    out.save(os.path.join(HERE, "2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
