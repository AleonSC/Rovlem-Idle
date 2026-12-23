"""Puts shot.js's pictures together: python3 sheet.py <folder shot.js wrote to>."""
import os
import sys

from PIL import Image

SRC, HERE = sys.argv[1], os.path.dirname(os.path.abspath(__file__))


def shot(name):
    return Image.open(os.path.join(SRC, name + ".png")).convert("RGB")


def grid(ims, cols, gap, out, scale=1.0):
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols + gap * (cols - 1), h * rows + gap * (rows - 1)), "#05080b")
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * (w + gap), (i // cols) * (h + gap)))
    if scale != 1:
        sheet = sheet.resize((int(sheet.width * scale), int(sheet.height * scale)), Image.LANCZOS)
    sheet.save(os.path.join(HERE, out), optimize=True)


PANEL = (460, 128, 2880, 1800)  # the page without the top bar and the sidebar
shot("a-overview-wide").save(os.path.join(HERE, "1-book.png"), optimize=True)
grid([shot("a-%s-wide" % c).crop(PANEL) for c in ("graphs", "skills", "combat", "monsters", "work", "items")], 2, 16, "2-book-chapters.png", 0.6)
shot("b-overview-wide").save(os.path.join(HERE, "3-pinned.png"), optimize=True)
grid([shot("b-%s-wide" % c).crop(PANEL) for c in ("graphs", "skills", "combat", "monsters")], 2, 16, "4-pinned-chapters.png", 0.6)
grid([shot(n) for n in ("a-overview-tall-0", "a-overview-tall-1", "a-graphs-tall-0", "a-skills-tall-0")], 4, 24, "5-upright.png", 0.75)
