"""The moving page: python3 mockups/construction-strip/page.py out.html (make.py's own drawing, laid out in a canvas)."""
import base64
import importlib.util
import io
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("construction_strip", os.path.join(here, "make.py"))
c = sys.modules["construction_strip"] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
X0, X1, Y0, Y1, CW, WHO = 270, 690, 17, 65, c.CW, c.m.WHO


def uri(im):
    b = io.BytesIO()
    im.save(b, "WEBP", lossless=True, quality=60, method=4)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def yard(a):
    o = Image.new("RGB", ((X1 - X0) * 6, (Y1 - Y0) * 4))
    for f in range(24):
        o.paste(c.place(a[0], a[1], f).crop((X0, Y0, X1, Y1)).convert("RGB"), (f % 6 * (X1 - X0), f // 6 * (Y1 - Y0)))
    return uri(o)


def job(j):
    """One action at 12 fps, starting as the last one's piece hops off: every worker, then what glows, then the pile."""
    n = math.ceil(c.JOBS[j][3] * 12 - 1e-6)
    r = math.ceil(n / 12)
    o, light = Image.new("RGBA", (CW * 12, 48 * (r * (len(WHO) + 1) + 1))), []
    for w, who in enumerate(WHO):
        for i in range(n):
            a, glow, li, _ = c.lane(j, who, c.JOBS[j][3] * 5 + i / 12 + 1e-6, True)
            o.paste(a, (i % 12 * CW, (w * r + i // 12) * 48))
            if not w:
                o.paste(glow, (i % 12 * CW, (len(WHO) * r + i // 12) * 48))
                light.append(round(li, 2))
    if not j.startswith("repair"):
        for k in range(6):
            o.paste(c.pile(j, k), (k * CW, r * (len(WHO) + 1) * 48))
    return uri(o), n, r, light if max(light) else 0


if __name__ == "__main__":
    ids, looks = list(c.JOBS), ["dawn", "day", "dusk", "night"]
    with ProcessPoolExecutor(4) as ex:
        a = ex.map(yard, [(s, k) for s in range(8) for k in looks])
        b = list(ex.map(job, ids))
        yards = list(a)
    icon = Image.new("RGBA", (16 * len(ids), 16))
    for i, j in enumerate(ids):
        icon.paste(c.art(c.JOBS[j][2]).resize((16, 16), 0), (i * 16, 0))
    tint = {}
    for k in looks:  # what the sheets' tint does to white
        tint[k] = c.m.tinted(Image.new("RGBA", (1, 1), (255, 255, 255, 255)), k).getpixel((0, 0))[:3]
    data = {"yards": {"%d%s" % (s, k): yards[s * 4 + i] for s in range(8) for i, k in enumerate(looks)}, "icon": uri(icon), "tint": tint, "levels": c.yard.STAGES,
            "sky": c.SKY, "jobs": [[c.JOBS[j][0], c.JOBS[j][3], *b[i]] for i, j in enumerate(ids)]}
    html = open(os.path.join(here, "page.html")).read().replace("/*DATA*/null", json.dumps(data))
    open(sys.argv[1], "w").write(html)
    print(len(html) // 1024, "KB", tint)
