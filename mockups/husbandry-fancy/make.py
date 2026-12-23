"""Mockup: Husbandry's barn in living light, redrawn at the detail of the trees' places, Sailing's and Construction's.
Writes the loops, the stills the page uses, and today against new. Run: python3 mockups/husbandry-fancy/make.py, then
node shot.js, then python3 make.py grid."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "..", "Tools", "ArtGen"), HERE]
import scene  # noqa: E402
from art import barn, living_looks, living_tall  # noqa: E402

BG = (18, 16, 14)
STILL = 6
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
ORDER = ("dawn", "day", "dusk", "night")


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


def save(q, name):
    q[0].save(os.path.join(HERE, name), save_all=True, append_images=q[1:], duration=[80, 80, 90] * (len(q) // 3), loop=0, disposal=1)


def today(look, tall):
    """Today's frame, with its dozing cat (a walker over the loop in game) on the loft."""
    if tall:
        return living_tall.Husbandry().frame(look, STILL)
    im = living_looks._barn_frame(look, STILL, living_looks._barn_outside(look))
    cat = np.asarray(barn.cat_frames()[0]).astype(np.float64)
    tint = np.array([int(barn.fx()["daytint"][living_looks.LOOK_NAMES.index(look)][i:i + 2], 16) / 255 for i in (1, 3, 5)])
    cat[..., :3] *= tint
    im.alpha_composite(Image.fromarray(cat.astype(np.uint8), "RGBA"), (372 - barn.CAT_AX, 62 - barn.CAT_AY))
    return im


def one(a):
    look, tall = a
    fr = scene.frames(look, tall)
    end = "-tall" if tall else ""
    was = today(look, tall)
    if look == "day":
        was.save(os.path.join(HERE, "today-day%s.png" % end)); fr[STILL].save(os.path.join(HERE, "day%s.png" % end))
    rgb = [flat(f) for f in fr]
    if not tall or look in ("day", "night"):
        pal = palette(rgb)
        save([f.resize((f.width * 2, f.height * 2), 0).quantize(palette=pal, dither=Image.Dither.NONE) for f in rgb], look + end + ".gif")
    return was, fr[STILL]


def main():
    with Pool(4) as p:
        out = p.map(one, [(k, t) for t in (False, True) for k in ORDER], 1)
    f, small = ImageFont.truetype(FONT, 26), ImageFont.truetype(FONT, 18)
    for name, part, (W, H) in (("0-today-vs-new.png", out[:4], (1296, 450)), ("2-every-look.png", out[:4], (864, 300)), ("3-upright.png", out[4:], (432, 768))):
        if name[0] == "0":  # the day look, large
            sheet = Image.new("RGB", (W + 40, (H + 56) * 2 + 10), (13, 11, 9))
            d = ImageDraw.Draw(sheet)
            for i, t in enumerate(("TODAY", "NEW")):
                d.text((22, 14 + i * (H + 56)), t, ((168, 151, 126), (243, 205, 117))[i], f)
                sheet.paste(flat(part[1][i]).resize((W, H), 0), (20, 50 + i * (H + 56)))
        elif name[0] == "2":
            sheet = Image.new("RGB", (W * 2 + 60, 56 + 4 * (H + 34)), (13, 11, 9))
            d = ImageDraw.Draw(sheet)
            d.text((22, 14), "TODAY", (168, 151, 126), f); d.text((W + 42, 14), "NEW", (243, 205, 117), f)
            for r, k in enumerate(ORDER):
                y = 52 + r * (H + 34)
                d.text((22, y + 4), k.capitalize(), (217, 173, 85), small)
                for i in (0, 1):
                    sheet.paste(flat(part[r][i]).resize((W, H), 0), (20 + i * (W + 20), y + 28))
        else:
            W, H = 288, 512
            sheet = Image.new("RGB", (20 + 8 * (W + 12), H + 60), (13, 11, 9))
            d = ImageDraw.Draw(sheet)
            for r, k in enumerate(ORDER):
                for i in (0, 1):
                    x = 20 + (r + i * 4) * (W + 12)
                    d.text((x, 14), ("TODAY, " if i == 0 else "NEW, ") + k, ((168, 151, 126), (243, 205, 117))[i], small)
                    sheet.paste(flat(part[r][i]).resize((W, H), 0), (x, 44))
        sheet.save(os.path.join(HERE, name), optimize=True)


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
    out.save(os.path.join(HERE, "4-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
