"""Mockup (built): Devotion's temple in living light, redrawn at the detail of Sailing's and Woodcutting's places, for no patron and
each god. Writes a loop each (upright for four), and the old one (kept in today-all*.png) against the new.
Run: python3 mockups/devotion-fancy/make.py, then node shot.js, then python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "Tools", "ArtGen")]
from art.living_devotion import GODS, N, Temple  # noqa: E402 (built: the scene lives there now)

NAMES = ["No patron", "Solenne, the Dawn Mother", "Aurel, the Gilded Scale", "Meridane, the Drowned Queen", "Varkhul, the Anvil-Father", "Pellwick, the Grinning Thief", "Korrath, the Red Banner", "Morvaine, the Ash Widow"]
BG = (18, 16, 14)
STILL = 6
TALL_GIFS = ("solenne", "pellwick")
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


def one(a):
    god, tall = a
    moving = not tall or god in TALL_GIFS
    s = Temple(god, tall)
    fr = [s.frame(i) for i in (range(N) if moving else [STILL])]
    if moving:  # whole pixels, so it stays sharp when shown bigger
        gif([flat(f).resize((f.width * 2, f.height * 2), 0) for f in fr], os.path.join(HERE, "%s%s.gif" % (god, "-tall" if tall else "")))
    return fr[STILL] if moving else fr[0]


def today(god, tall):
    w = 144 if tall else 432
    j = GODS.index(god)
    im = Image.open(os.path.join(HERE, "today-all%s.png" % ("-tall" if tall else "")))
    return im.crop((j * w, 0, j * w + w, im.height))


def main():
    with Pool() as p:
        out = p.map(one, [(g, t) for t in (False, True) for g in GODS], 1)
    wide, tall = out[:8], out[8:]
    for g in ("solenne", "pellwick"):  # for the page
        today(g, False).save(os.path.join(HERE, "today-%s.png" % g)); wide[GODS.index(g)].save(os.path.join(HERE, "new-%s.png" % g))
    f, small = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 18)
    W, H = 864, 300
    sheet = Image.new("RGB", (W * 2 + 60, 60 + 8 * (H + 34)), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    d.text((22, 16), "TODAY", DIM, f); d.text((W + 42, 16), "NEW", GOLD, f)
    for j, g in enumerate(GODS):
        y = 56 + j * (H + 34)
        for i, im in enumerate((today(g, False), wide[j])):
            sheet.paste(flat(im).resize((W, H), 0), (20 + i * (W + 20), y + 26))
            d.text((22 + i * (W + 20), y + 2), NAMES[j], (217, 173, 85) if i else DIM, small)
    sheet.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    W, H = 288, 512
    sheet = Image.new("RGB", (20 + 8 * (W + 10), 2 * (H + 48) + 10), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    for row, ims in enumerate(([today(g, True) for g in GODS], tall)):
        d.text((22, 10 + row * (H + 48)), ("TODAY", "NEW")[row], (DIM, GOLD)[row], f)
        for j, im in enumerate(ims):
            sheet.paste(flat(im).resize((W, H), 0), (20 + j * (W + 10), 46 + row * (H + 48)))
    sheet.save(os.path.join(HERE, "3-upright.png"), optimize=True)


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
        d.text((x + 4, y + 14), t, GOLD, f)
        out.paste(im, (x, y + 50))
    out.save(os.path.join(HERE, "2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
