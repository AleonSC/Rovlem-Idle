#!/usr/bin/env python3
"""built.png: the game's own sprites (Assets/Resources/Art) laid out as WorkScene.cs places them: you at 3x, two workers at 2x,
a bar per moment of the day. Run after Tools/ArtGen/artgen.py build."""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "..", "..", "Assets", "Resources", "Art")
TINT = {"day": (255, 255, 255), "dusk": (238, 208, 192), "night": (208, 202, 214)}


def clip(name):
    im = Image.open(os.path.join(ART, "Anim", name + ".png")).convert("RGBA")
    return [im.crop((x, 0, x + im.height, im.height)) for x in range(0, im.width, im.height)]


def back(look, f):
    """The land as BackdropFx cuts it: the frames of its sheet."""
    fx = os.path.join(ART, "BackdropFx")
    im = Image.open(os.path.join(fx, "farmstrip_fletchery_%s.png" % look)).convert("RGBA")
    cols = im.width // 960
    return im.crop((f % cols * 960, f // cols * 72, f % cols * 960 + 960, f // cols * 72 + 72))


def lane(node, verb, who, f, done, hop=None):
    im = Image.new("RGBA", (104, 64))
    im.alpha_composite(clip("fletch_%s_work" % node)[f], (22, 16))
    im.alpha_composite(clip("%s_%s" % (who, verb))[f], (0, 0))
    im.alpha_composite(clip("fletch_%s_creel" % node)[done], (64, 24))
    if hop is not None:
        im.alpha_composite(clip("fletch_%s_find%d" % (node, done))[hop], (30, 0))
    return im


def bar(look, t, lanes):
    im = back(look, t).resize((2880, 216), 0).crop((900, 36, 2100, 216))
    for x, s, l in lanes:
        r, g, b, a = l.split()
        k = TINT[look]
        l = Image.merge("RGBA", [c.point(lambda v, m=m: v * m // 255) for c, m in zip((r, g, b), k)] + [a])
        l = l.resize((l.width * s, l.height * s), 0)
        im.alpha_composite(l.crop((0, max(0, l.height - 174), l.width, l.height)), (x, 174 - min(174, l.height)))
    return im


rows = [bar("day", 6, [(110, 3, lane("bow_yew", "fletch_bow", "player", 16, 3)), (500, 2, lane("bow_yew", "fletch_bow", "worker2", 9, 2)), (810, 2, lane("bow_yew", "fletch_bow", "worker3", 24, 2, 3))]),
        bar("dusk", 20, [(110, 3, lane("arrow_starsteel", "fletch_arrow", "player", 8, 2)), (500, 2, lane("arrow_starsteel", "fletch_arrow", "worker2", 14, 4)), (810, 2, lane("arrow_starsteel", "fletch_arrow", "worker3", 20, 1))]),
        bar("night", 12, [(110, 3, lane("arrow_bronze", "fletch_arrow", "player", 24, 3, 3)), (500, 2, lane("bow_astral", "fletch_bow", "worker2", 21, 4)), (810, 2, lane("arrow_elderwood", "fletch_arrow", "worker3", 12, 5))])]
out = Image.new("RGB", (1200, 180 * 3 + 16), (30, 24, 20))
for i, r in enumerate(rows):
    out.paste(r.convert("RGB"), (0, i * 188))
out.save(os.path.join(HERE, "built.png"))
