"""Mockup: the trees' scenes behind the node list, redrawn as places (built since: art/living_trees.py). Writes the sheet, a loop per
tree, preview.html and the pictures page.html needs. Run: python3 mockups/tree-scenes-fancy/make.py, then node shot.js."""

import os
import sys
from multiprocessing import Pool

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import living_trees as scenes  # noqa: E402 (built: the scenes live there now)
from art.living_trees_kit import FPS, H, N, W  # noqa: E402

ART = os.path.join(ROOT, "Assets", "Resources", "Art")
BG = (18, 16, 14)
STILL = scenes.STILL


def flat(im):
    b = Image.new("RGB", im.size, BG)
    b.paste(im, (0, 0), im)
    return b


def one(key):
    fr = scenes.frames(key)
    f = [flat(a) for a in fr]
    strip = Image.new("RGB", (W, H * 6))
    for i in range(6):
        strip.paste(f[i * 8], (0, H * i))
    pal = strip.quantize(200, dither=Image.Dither.NONE)
    q = [a.quantize(palette=pal, dither=Image.Dither.NONE) for a in f]
    q[0].save(os.path.join(HERE, key + ".gif"), save_all=True, append_images=q[1:], duration=1000 // FPS, loop=0, disposal=1)
    fr[STILL].save(os.path.join(HERE, key + ".png"))
    return key, fr[STILL]


def main():
    with Pool() as p:
        stills = dict(p.map(one, scenes.SCENES))
    pad = 10
    sheet = Image.new("RGB", (W * 4 + pad * 3, (H * 2 + pad) * len(stills) + pad), (13, 11, 9))
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Tree scenes</title><style>'
            'body{background:#12100e;color:#efe3cc;font:15px sans-serif;margin:16px auto;max-width:1296px;padding:0 12px}h1{font-size:20px;color:#f3cd75}'
            'h2{font-size:14px;letter-spacing:2px;color:#d9ad55;margin:22px 0 6px}p{color:#a8977e;margin:4px 0 12px}img{image-rendering:pixelated;display:block;width:100%}</style></head><body>'
            '<h1>Woodcutting: a place per tree</h1><p>Shown at full strength. In the game they sit dimmed behind the cards.</p>']
    for row, (key, im) in enumerate(stills.items()):
        y = pad + row * (H * 2 + pad)
        old = Image.open(os.path.join(ART, "TreeBackdrops", key + ".png")).convert("RGBA")
        sheet.paste(flat(old).resize((W * 2, H * 2), 0), (pad, y))
        sheet.paste(flat(im).resize((W * 2, H * 2), 0), (pad * 2 + W * 2, y))
        html.append('<h2>%s</h2><p>%s</p><img alt="" src="%s.gif">' % (scenes.SCENES[key][0].upper(), scenes.SCENES[key][1].__doc__.strip(), key))
    sheet.save(os.path.join(HERE, "0-today-vs-new.png"), optimize=True)
    with open(os.path.join(HERE, "preview.html"), "w") as f:
        f.write("".join(html) + "</body></html>")


def grid():
    """The four page shots (shot.js) on one sheet, labelled."""
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 24)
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
