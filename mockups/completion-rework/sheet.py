"""1-album, 2-notices, 3-cabinet, 4-upright and 5-new-game .png from shot.js's pictures: python3 sheet.py [folder]"""
import os
import sys
import tempfile

from PIL import Image

src, here = sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir(), os.path.dirname(os.path.abspath(__file__))
pic = lambda n: Image.open(os.path.join(src, "cl-%s.png" % n)).convert("RGB")
save = lambda i, n: i.save(os.path.join(here, n + ".png"), optimize=True)
for n, f in (("a-going-wide", "1-album"), ("b-going-wide", "2-notices"), ("c-going-wide", "3-cabinet"), ("a-new-wide", "5-new-game")):
    save(pic(n), f)
tall = [pic("%s-going-tall-%s" % (l, k)) for l in "abc" for k in ("list", "entry")]
GAP, w, h = 24, tall[0].width, tall[0].height
out = Image.new("RGB", (6 * w + 3 * GAP + 2 * GAP * 4, h), (0, 0, 0))
x = 0
for i, p in enumerate(tall):
    out.paste(p, (x, 0))
    x += w + (GAP * 4 if i % 2 else GAP)
save(out, "4-upright")
