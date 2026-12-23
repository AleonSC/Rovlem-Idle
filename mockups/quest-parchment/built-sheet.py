"""6-built.png from built-shot.js's pictures: python3 built-sheet.py [folder]"""
import os
import sys
import tempfile

from PIL import Image

src, here = sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir(), os.path.dirname(os.path.abspath(__file__))
pic = lambda n: Image.open(os.path.join(src, "built-%s.png" % n)).convert("RGB")
rows = [[pic(n) for n in r] for r in (("locked-wide", "doing-wide"), ("doing-tall-list", "ready-tall-quest", "doing-tall-quest", "done-wide"))]
GAP = 24
out = Image.new("RGB", (max(sum(i.width + GAP for i in r) - GAP for r in rows), sum(max(i.height for i in r) + GAP for r in rows) - GAP), (22, 20, 18))
y = 0
for r in rows:
    x = 0
    for i in r:
        out.paste(i, (x, y))
        x += i.width + GAP
    y += max(i.height for i in r) + GAP
out.resize((out.width // 2, out.height // 2), Image.LANCZOS).save(os.path.join(here, "6-built.png"))
