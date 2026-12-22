"""The moving page: python3 mockups/fletch-strip/page.py out.html (the same drawing as make.py, laid out in a canvas)."""
import base64
import importlib.util
import io
import json
import os
import sys
from multiprocessing import Pool

from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fletch_strip", os.path.join(here, "make.py"))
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


def grid(rows):
    w, h = rows[0][0].size
    o = Image.new("RGBA", (max(map(len, rows)) * w, len(rows) * h))
    for j, r in enumerate(rows):
        for i, a in enumerate(r):
            o.paste(a, (i * w, j * h))
    return uri(o)


if __name__ == "__main__":
    ids = list(c.RECIPES)
    with Pool(4) as p:
        im = dict(zip(c.LOOKS, p.map(rooms, c.LOOKS)))
    P = range(c.POSES)
    for i, w in enumerate(c.m.WHO):  # what a hand holds changes with the recipe
        im["who%d" % i] = grid([[c.fletcher(w, r, f) for f in P] for r in ids])
    im["work"] = grid([[c.work(r, f) for f in P] for r in ids])
    im["rack"] = grid([[c.rack(r, n) for n in range(6)] for r in ids])
    im["hop"] = grid([[c.hop(r, i, n) for n in range(5) for i in range(c.HOPS)] for r in ids])
    im["icon"] = grid([[c.m.item(r, 16) for r in ids]])
    data = {"img": im, "tint": {k: v[3] for k, v in c.LOOKS.items()}, "recipes": [c.RECIPES[r][0] for r in ids]}
    html = open(os.path.join(here, "page.html")).read().replace("/*DATA*/null", json.dumps(data))
    open(sys.argv[1], "w").write(html)
    print(len(html) // 1024, "KB")
