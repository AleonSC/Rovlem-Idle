"""The moving page: python3 mockups/craft-strip/page.py out.html (the same drawing as make.py, laid out in a canvas)."""
import base64
import importlib.util
import io
import json
import os
import sys
from multiprocessing import Pool

from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("smith_strip", os.path.join(here, "make.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
X0, X1, Y0, Y1 = 270, 690, 17, 65


def uri(im):
    b = io.BytesIO()
    im.save(b, "WEBP", lossless=True, quality=60, method=4)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def rooms(look):
    o = Image.new("RGB", ((X1 - X0) * 6, (Y1 - Y0) * 8))
    for f in range(c.N):
        o.paste(c.back(look, f).crop((X0, Y0, X1, Y1)), (f % 6 * (X1 - X0), f // 6 * (Y1 - Y0)))
    return uri(o)


def grid(rows, s):
    o = Image.new("RGBA", (max(map(len, rows)) * s, len(rows) * s))
    for j, r in enumerate(rows):
        for i, a in enumerate(r):
            o.paste(a, (i * s, j * s))
    return uri(o)


if __name__ == "__main__":
    ids = list(c.RECIPES)
    with Pool(4) as p:
        im = dict(zip(c.LOOKS, p.map(rooms, c.LOOKS)))
    parts = [(k, s) for k in c.KINDS for s in range(c.PARTS)]
    im["who"] = grid([[c.smith(w, k, s, f) for f in range(c.STEPS)] for w in c.m.WHO for k, s in parts], 48)
    im["station"] = grid([[c.station(k, s, f) for f in range(c.STEPS)] for k, s in parts], 48)
    im["piece"] = grid([[c.piece(r, s) for s in range(5)] for r in ids], 48)
    im["hop"] = grid([[c.hop(r, k) for k in range(6)] for r in ids], 48)
    im["fx"] = grid([[c.fx(r, s, f) for f in range(c.STEPS)] for r in ids for s in range(5)], 48)
    im["pile"] = grid([[c.pile(r, n) for n in range(6)] for r in ids], 24)
    im["icon"] = grid([[c.m.item(c.RECIPES[r][2], 16) for r in ids]], 16)
    data = {"img": im, "tint": {k: v[4] for k, v in c.LOOKS.items()}, "kinds": c.KINDS,
            "recipes": [[c.RECIPES[r][0], c.KINDS.index(c.RECIPES[r][1])] for r in ids]}
    html = open(os.path.join(here, "page.html")).read().replace("/*DATA*/null", json.dumps(data))
    open(sys.argv[1], "w").write(html)
    print(len(html) // 1024, "KB", {k: len(v) // 1024 for k, v in im.items()})
