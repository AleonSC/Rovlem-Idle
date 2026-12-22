"""Mockup (built): Cooking's pantry in living light, redrawn. Writes the old one (kept in today-all*.png) against the new at each
time of day, wide and upright, a loop per look and one through the day.
Run: python3 mockups/cooking-fancy/make.py, then node shot.js, then python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art import living_pantry as scene  # noqa: E402 (built: the scene lives there now)

BG = (18, 16, 14)
STILL = 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
LOOKS = ("dawn", "day", "dusk", "night")
GOLD, DIM = (243, 205, 117), (168, 151, 126)


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def palette(fr):
    """One palette for a loop, so still pixels never shimmer. Each colour counts by the root of how often it is used."""
    a = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(a, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    w = 512
    px = np.concatenate([px, px[:-len(px) % w]]).reshape(-1, w, 3)
    return Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)


def save(q, path):
    q[0].save(path, save_all=True, append_images=q[1:], duration=[80, 80, 90] * (len(q) // 3), loop=0, disposal=1)


def one(a):
    look, tall = a
    k = LOOKS.index(look)
    was = Image.open(os.path.join(HERE, "today-all-tall.png" if tall else "today-all.png"))
    was = was.crop((k * 144, 0, k * 144 + 144, 256) if tall else (0, k * 150, 432, k * 150 + 150))
    fr = scene.frames(look, tall)
    if not tall or look == "dusk":
        rgb = [flat(f) for f in fr]
        pal = palette(rgb)
        save([f.resize((f.width * 2, f.height * 2), 0).quantize(palette=pal, dither=Image.Dither.NONE) for f in rgb],
             os.path.join(HERE, look + ("-tall" if tall else "") + ".gif"))
    return was, fr


def through(wide):
    """Dawn to night and round again: each look holds, then fades into the next, as LivingLooks does by the hour."""
    out = []
    for k, look in enumerate(LOOKS):
        nxt = LOOKS[(k + 1) % 4]
        for i in range(36):
            a = flat(wide[look][(k * 36 + i) % 48])
            f = max(0, i - 19) / 16
            if f:
                a = Image.blend(a, flat(wide[nxt][(k * 36 + i) % 48]), f)
            out.append(a.resize((864, 300), 0))
    pal = palette(out)
    save([f.quantize(palette=pal, dither=Image.Dither.NONE) for f in out], os.path.join(HERE, "through-the-day.gif"))


def main():
    jobs = [(k, t) for t in (False, True) for k in LOOKS]
    with Pool() as p:
        out = dict(zip(jobs, p.map(one, jobs, 1)))
    through({k: out[k, False][1] for k in LOOKS})
    out["dusk", False][0].save(os.path.join(HERE, "today.png"))
    out["dusk", False][1][STILL].save(os.path.join(HERE, "new.png"))
    f, small = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 18)
    W, H = 864, 300
    sheet = Image.new("RGB", (W * 2 + 60, 64 + 4 * (H + 38)), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    d.text((22, 18), "TODAY", DIM, f); d.text((W + 42, 18), "NEW", GOLD, f)
    for s, k in enumerate(LOOKS):
        y = 64 + s * (H + 38)
        for i, im in enumerate((out[k, False][0], out[k, False][1][STILL])):
            sheet.paste(flat(im).resize((W, H), 0), (20 + i * (W + 20), y + 28))
            d.text((22 + i * (W + 20), y + 2), k.capitalize(), (DIM, GOLD)[i], small)
    sheet.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    W, H = 288, 512
    sheet = Image.new("RGB", (28 + 8 * (W + 12) + 24, H + 100), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    for g in range(2):
        x0 = 20 + g * (4 * (W + 12) + 24)
        d.text((x0 + 2, 14), ("TODAY", "NEW")[g], (DIM, GOLD)[g], f)
        for s, k in enumerate(LOOKS):
            im = (out[k, True][0], out[k, True][1][STILL])[g]
            sheet.paste(flat(im).resize((W, H), 0), (x0 + s * (W + 12), 78))
            d.text((x0 + s * (W + 12) + 2, 52), k.capitalize(), (DIM, GOLD)[g], small)
    sheet.save(os.path.join(HERE, "3-upright.png"), optimize=True)
    big = flat(out["day", False][1][STILL]).resize((1728, 600), 0)
    big.save(os.path.join(HERE, "4-close-up.png"), optimize=True)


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
