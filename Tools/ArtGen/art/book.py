"""The open books of the wiki and of Statistics (Kit/Book.cs; mockups/wiki-book, mockups/statistics-book), Art/Ui, shown at 3x:
the two halves (book_left, book_right: leather cover with brass corners, a stack of sheets, a parchment page that dips into the
spine), the single page an upright phone shows (book_page: spine on the left), the same three in green leather (ledger_*:
Statistics), and the dotted leader of a list row (book_dots). 9-sliced with the middles tiled (book.uss: 14 px in from the outer edge, 26 from the spine, 14 from the top, 16 from the bottom), so the grain repeats
instead of stretching."""
import os
import random

from PIL import Image, ImageDraw

from .core import hexc

OUT, SPINE, TOP, BOTTOM = 14, 26, 14, 16  # the slices; book.uss has the same numbers
MID_W, MID_H = 64, 64
COVER, SHEETS = 7, 4  # leather that shows past the pages; sheets under the open one
# A cover's leather: its face, two specks, the lit top edge, the shaded foot.
BROWN = ("#5a2f1c", "#512917", "#643621", "#7a4427", "#3d1e11")
GREEN = ("#284634", "#213b2c", "#2f513c", "#3e684a", "#182c21")
PAPER, LIGHT, DARK, WORN = "#e6d2a6", "#ebdab2", "#e0ca9b", "#d3b982"


def _corner(img, x, y, dx, dy):
    for i in range(13):
        for j in range(13 - i):
            c = "#8a6a2c" if i == 0 or j == 0 or i + j == 12 else "#f3cd75" if i + j < 5 else "#d9ad55"
            img.putpixel((x + dx * i, y + dy * j), hexc(c))


def _leather(img, d, rng, x0, x1, cover):
    h = img.height
    face, dark, light, top, foot = cover
    d.rectangle([x0, 0, x1, h - 1], fill=hexc(face))
    for _ in range((x1 - x0) * h // 22):
        img.putpixel((rng.randint(x0, x1), rng.randint(2, h - 4)), hexc(rng.choice((dark, light))))
    d.line([x0, 0, x1, 0], fill=hexc("#1a0f08"))
    d.line([x0, 1, x1, 1], fill=hexc(top))
    d.rectangle([x0, h - 3, x1, h - 2], fill=hexc(foot))
    d.line([x0, h - 1, x1, h - 1], fill=hexc("#1a0f08"))


def _right(seed, spine=0, cover=BROWN):
    """The right-hand half; spine: leather left of the page (the phone's single page); cover: its leather."""
    rng = random.Random(seed)
    w, h = SPINE + MID_W + OUT, TOP + MID_H + BOTTOM
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    _leather(img, d, rng, 0, w - 1, cover)
    d.line([w - 1, 0, w - 1, h - 1], fill=hexc("#1a0f08"))
    _corner(img, w - 1, 0, -1, 1)
    _corner(img, w - 1, h - 1, -1, -1)
    if spine:
        d.line([0, 0, 0, h - 1], fill=hexc("#1a0f08"))
        _corner(img, 0, 0, 1, 1)
        _corner(img, 0, h - 1, 1, -1)
    x0, x1, y0, y1 = spine, w - 1 - COVER, 5, h - 1 - 5 - SHEETS
    for k in range(SHEETS, 0, -1):  # the sheets under the page, showing at its outer edge and foot
        d.rectangle([x0, y0 + 1, x1 + k - 1, y1 + k], fill=hexc("#b99a68" if k % 2 else "#d9c294"))
    d.line([x0, y1 + SHEETS + 1, x1, y1 + SHEETS + 1], fill=hexc("#8a6a42"))
    d.rectangle([x0, y0, x1, y1], fill=hexc(PAPER))
    for _ in range((x1 - x0) * (y1 - y0) // 30):  # grain, kept inside its own slice so the tiles meet cleanly
        x, y = rng.randint(x0, x1 - 3), rng.randint(y0, y1)
        if x < SPINE <= x + 2 or x < SPINE + MID_W <= x + 2:
            continue
        d.line([x, y, x + rng.randint(0, 2), y], fill=hexc(rng.choice((LIGHT, DARK))))
    for x in range(x0, x1 + 1):  # worn, darker edges
        if rng.random() < 0.6:
            d.line([x, y0, x, y0 + rng.randint(0, 1)], fill=hexc(WORN))
        if rng.random() < 0.7:
            d.line([x, y1 - rng.randint(0, 2), x, y1], fill=hexc(WORN))
    for y in range(y0, y1 + 1):
        d.line([x1 - rng.randint(0, 1), y, x1, y], fill=hexc(WORN))
    dip = Image.new("RGBA", img.size)  # the page dips into the spine, in steps
    dd, x = ImageDraw.Draw(dip), x0
    for n, a in ((1, 102), (1, 79), (2, 59), (2, 43), (3, 31), (3, 20), (4, 13), (4, 6)):
        dd.rectangle([x, y0, x + n - 1, y1], fill=(70, 40, 15, a))
        x += n
    return Image.alpha_composite(img, dip)


def book(d):
    for name, cover in (("book", BROWN), ("ledger", GREEN)):
        _right(11, 0, cover).transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(d, name + "_left.png"))
        _right(12, 0, cover).save(os.path.join(d, name + "_right.png"))
        _right(13, 4, cover).save(os.path.join(d, name + "_page.png"))
    dots = Image.new("RGBA", (4, 2))
    ImageDraw.Draw(dots).rectangle([0, 0, 1, 1], fill=hexc("#ab8a58"))
    dots.save(os.path.join(d, "book_dots.png"))
