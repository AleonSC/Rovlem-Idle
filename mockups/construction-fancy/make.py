"""Mockup (built): Construction's backdrop in living light, redrawn at the detail of the trees' places and Sailing's. Writes
the old one (kept in today-all*.png) against the new, the upright sheet, a loop per stage and one through them all.
Run: python3 mockups/construction-fancy/make.py, then node shot.js, then python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art import living_construction as scene  # noqa: E402 (built: the scene lives there now)

BG = (18, 16, 14)
STILL = 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
NAMES = ["The ruin", "Footings", "The frame", "Walls going in", "The roof", "The house", "Workshop wing", "The manor"]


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
    stage, tall = a
    fr = scene.frames(stage, tall)
    rgb = [flat(f) for f in fr]
    pal = palette(rgb)
    if not tall:
        save([f.quantize(palette=pal, dither=Image.Dither.NONE) for f in rgb], os.path.join(HERE, "lv%02d.gif" % scene.STAGES[stage]))
    elif stage == 7:
        save([f.resize((288, 512), 0).quantize(palette=pal, dither=Image.Dither.NONE) for f in rgb], os.path.join(HERE, "lv99-tall.gif"))
    part = [] if tall else [f.resize((864, 300), 0).quantize(palette=pal, dither=Image.Dither.NONE) for f in rgb[:24]]
    return fr[STILL], part


def main():
    with Pool() as p:
        out = p.map(one, [(s, t) for t in (False, True) for s in range(8)], 1)
    wide, tall = out[:8], out[8:]
    save([f for _, part in wide for f in part], os.path.join(HERE, "growing.gif"))
    a, b = (Image.open(os.path.join(HERE, n)) for n in ("today-all.png", "today-all-tall.png"))
    was = [a.crop((0, s * 150, 432, s * 150 + 150)) for s in range(8)]
    was_tall = [b.crop((s * 144, 0, s * 144 + 144, 256)) for s in range(8)]
    was[5].save(os.path.join(HERE, "today.png")); wide[5][0].save(os.path.join(HERE, "new.png"))
    f, small = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 18)
    W, H = 864, 300
    sheet = Image.new("RGB", (W * 2 + 60, 64 + 8 * (H + 38)), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    d.text((22, 18), "TODAY", (168, 151, 126), f); d.text((W + 42, 18), "NEW", (243, 205, 117), f)
    for s in range(8):
        y = 64 + s * (H + 38)
        for i, im in enumerate((was[s], wide[s][0])):
            sheet.paste(flat(im).resize((W, H), 0), (20 + i * (W + 20), y + 28))
        d.text((W + 42, y + 2), "Level %d: %s" % (scene.STAGES[s], NAMES[s]), (217, 173, 85), small)
        d.text((22, y + 2), "Level %d" % scene.STAGES[s], (168, 151, 126), small)
    sheet.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    W, H = 288, 512
    sheet = Image.new("RGB", (20 + 8 * (W + 12), 2 * (H + 44) + 10), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    for row, ims in enumerate((was_tall, [a for a, _ in tall])):
        d.text((22, 8 + row * (H + 44)), ("TODAY", "NEW")[row], ((168, 151, 126), (243, 205, 117))[row], f)
        for s, im in enumerate(ims):
            sheet.paste(flat(im).resize((W, H), 0), (20 + s * (W + 12), 42 + row * (H + 44)))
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
        d.text((x + 4, y + 14), t, (243, 205, 117), f)
        out.paste(im, (x, y + 50))
    out.save(os.path.join(HERE, "2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
