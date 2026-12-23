"""Mockup (built): the eleven combat areas behind the Combat page, redrawn. The scenes live in
Tools/ArtGen/art/living_areas.py now. Writes the sheet, a loop and a still per area, all of them moving, the upright views
and preview.html.
Run: python3 make.py (1 min), node shot.js, python3 make.py grid. today/: the areas as the game showed them before."""

import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art import living_areas as scenes  # noqa: E402
from art.living_areas import AREAS, H, N, STILL, TH, TW, W  # noqa: E402

BG = (18, 16, 14)
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def title(k):
    return {"drakes_spire": "DRAKE'S SPIRE", "town_outskirts": "LEMROV OUTSKIRTS"}.get(k, k.upper().replace("_", " "))


def flat(im):
    o = Image.new("RGB", im.size, BG)
    o.paste(im, (0, 0), im)
    return o


def gif(fr, path):
    """One palette for the whole loop, so still pixels never shimmer; each colour counts by the root of its use."""
    px = np.concatenate([np.asarray(f).reshape(-1, 3) for f in fr[::6]])
    cols, n = np.unique(px, axis=0, return_counts=True)
    px = np.repeat(cols, np.ceil(np.sqrt(n)).astype(int), axis=0)
    px = np.concatenate([px, px[:-len(px) % 512]]).reshape(-1, 512, 3)
    pal = Image.fromarray(px).quantize(256, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=[80, 80, 90] * (N // 3), loop=0, disposal=1)


def one(key):
    fr = scenes.frames(key)
    f = [flat(x) for x in fr]
    gif(f, os.path.join(HERE, key + ".gif"))
    fr[STILL].save(os.path.join(HERE, key + ".png"))
    q = [np.asarray(x).astype(int) for x in f]
    d = [np.abs(q[i] - q[i - 1]).mean() for i in range(N)]  # d[0] is the seam: last frame to first
    return key, fr[STILL], f, d


def upright(key):
    return flat(scenes.frames(key, True, [STILL])[0])


def main():
    with Pool(4) as p:
        res = p.map(one, AREAS, chunksize=1)
    for k, _, _, d in res:
        print("%-14s step mean %.2f max %.2f (frame %d), seam %.2f" % (k, np.mean(d[1:]), max(d[1:]), int(np.argmax(d[1:])) + 1, d[0]))
    f, pad, th = ImageFont.truetype(FONT, 18), 10, 28
    rh = H * 2 + th + pad
    sheet = Image.new("RGB", (W * 4 + pad * 3, rh * len(res)), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Combat areas, redrawn</title><style>'
            'body{background:#12100e;color:#efe3cc;font:15px sans-serif;margin:16px auto;max-width:1296px;padding:0 12px}h1{font-size:20px;color:#f3cd75}'
            'h2{font-size:14px;letter-spacing:2px;color:#d9ad55;margin:22px 0 6px}p{color:#a8977e;margin:4px 0 12px}img{image-rendering:pixelated;display:block;width:100%}</style></head><body>'
            '<h1>Combat: the eleven areas</h1><p>Shown at full strength. In the game they sit dimmed behind the cards.</p>']
    for i, (k, im, _, _) in enumerate(res):
        y = rh * i
        d.text((pad + 4, y + 6), title(k) + ": TODAY", (168, 151, 126), f); d.text((pad * 2 + W * 2 + 4, y + 6), "NEW", (243, 205, 117), f)
        sheet.paste(flat(Image.open(os.path.join(HERE, "today", k + ".png")).convert("RGBA")).resize((W * 2, H * 2), 0), (pad, y + th))
        sheet.paste(flat(im).resize((W * 2, H * 2), 0), (pad * 2 + W * 2, y + th))
        html.append('<h2>%s</h2><p>%s</p><img alt="" src="%s.gif">' % (title(k), " ".join(AREAS[k].__doc__.split()), k))
    sheet.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    with open(os.path.join(HERE, "preview.html"), "w") as o:
        o.write("".join(html) + "</body></html>")
    out = []
    for t in range(N):  # all eleven, moving
        im = Image.new("RGB", (W * 2 + 6, (H + 4) * 6), (13, 11, 9))
        for i, (_, _, fr, _) in enumerate(res):
            im.paste(fr[t], (W // 2 + 3 if i == 10 else (i % 2) * (W + 6), i // 2 * (H + 4)))
        out.append(im)
    gif(out, os.path.join(HERE, "3-all-moving.gif"))
    with Pool(4) as p:
        tall = p.map(upright, AREAS, chunksize=1)
    cw, ch = TW * 2 + pad, TH * 2 + th + pad
    sheet = Image.new("RGB", (cw * 6 + pad, ch * 2 + pad), (13, 11, 9))
    d = ImageDraw.Draw(sheet)
    for i, (k, im) in enumerate(zip(AREAS, tall)):
        x, y = pad + i % 6 * cw, pad + i // 6 * ch
        d.text((x + 4, y + 4), title(k), (243, 205, 117), f)
        sheet.paste(im.resize((TW * 2, TH * 2), 0), (x, y + th))
    sheet.save(os.path.join(HERE, "4-upright.png"), optimize=True)


def grid():
    """The three page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype(FONT, 24)
    names = [os.path.join(HERE, "tmp-%d.png" % i) for i in range(3)]
    ims = [Image.open(n).convert("RGB") for n in names]
    w, h = ims[0].size
    out = Image.new("RGB", (w * 3 + 40, h + 60), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (im, t) in enumerate(zip(ims, ("TODAY (20%)", "A: NEW ART, TODAY'S DIMMING (20%)", "B: NEW ART, AS THE OTHER PAGES (45%)"))):
        d.text((14 + i * (w + 10), 14), t, (243, 205, 117), f)
        out.paste(im, (10 + i * (w + 10), 50))
    out.save(os.path.join(HERE, "2-dimming.png"), optimize=True)
    for n in names:
        os.remove(n)


if __name__ == "__main__":
    grid() if sys.argv[1:] == ["grid"] else main()
