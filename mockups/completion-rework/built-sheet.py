"""6-built.png from the pictures of built-shot.js: python3 built-sheet.py [folder]."""
import os, sys, tempfile
from PIL import Image

src = sys.argv[1] if len(sys.argv) > 1 else tempfile.gettempdir()
ROWS = [["sapphire-going-wide", "contents-new-wide"], ["goblin-going-wide", "ruby-missing-wide"],
        ["sapphire-going-tall-list", "ruby-going-tall-entry", "goblin-going-tall-entry", "contents-going-tall-entry"]]
GAP = 40
rows = [[Image.open(f"{src}/built-{n}.png").convert("RGB") for n in r] for r in ROWS]
w = max(sum(i.width for i in r) + GAP * (len(r) - 1) for r in rows)
out = Image.new("RGB", (w, sum(max(i.height for i in r) for r in rows) + GAP * (len(rows) - 1)), (18, 16, 14))
y = 0
for r in rows:
    x = (w - sum(i.width for i in r) - GAP * (len(r) - 1)) // 2
    for i in r:
        out.paste(i, (x, y))
        x += i.width + GAP
    y += max(i.height for i in r) + GAP
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "6-built.png"), optimize=True)
print(out.size)
