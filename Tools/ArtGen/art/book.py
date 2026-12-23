"""The open books, Art/Ui, shown at 3x. The wiki's (WikiPanel; mockups/wiki-book): the two halves (book_left, book_right: leather
cover with brass corners, a stack of sheets, a parchment page that dips into the spine), the single page an upright phone
shows (book_page: spine on the left), and the dotted leader of a list row (book_dots). 9-sliced with the middles tiled
(book.uss: 14 px in from the outer edge, 26 from the spine, 14 from the top, 16 from the bottom), so the grain repeats
instead of stretching.
The completion log's (CompletionPanel; mockups/completion-rework, look A) is the same book in green leather (album_left,
album_right, album_page; Statistics is in it too: StatisticsPanel, mockups/statistics-book), with what holds an entry, at 2x: a card in paper corners (album_mount, album_mount_big) or a
dashed pencil outline (album_empty); and the red ribbon with the total on it (album_ribbon, 3x)."""
import os
import random

from PIL import Image, ImageDraw

from .core import hexc

OUT, SPINE, TOP, BOTTOM = 14, 26, 14, 16  # the slices; book.uss has the same numbers
MID_W, MID_H = 64, 64
COVER, SHEETS = 7, 4  # leather that shows past the pages; sheets under the open one
PAPER, LIGHT, DARK, WORN = "#e6d2a6", "#ebdab2", "#e0ca9b", "#d3b982"
# Leather: the cover, its darker and lighter grain, the lit top edge, the shaded foot.
BROWN = ("#5a2f1c", "#512917", "#643621", "#7a4427", "#3d1e11")
GREEN = ("#27432f", "#213a29", "#2f4f38", "#416a4b", "#182b1f")


def _corner(img, x, y, dx, dy):
    for i in range(13):
        for j in range(13 - i):
            c = "#8a6a2c" if i == 0 or j == 0 or i + j == 12 else "#f3cd75" if i + j < 5 else "#d9ad55"
            img.putpixel((x + dx * i, y + dy * j), hexc(c))


def _leather(img, d, rng, x0, x1, hide):
    h = img.height
    d.rectangle([x0, 0, x1, h - 1], fill=hexc(hide[0]))
    for _ in range((x1 - x0) * h // 22):
        img.putpixel((rng.randint(x0, x1), rng.randint(2, h - 4)), hexc(rng.choice(hide[1:3])))
    d.line([x0, 0, x1, 0], fill=hexc("#1a0f08"))
    d.line([x0, 1, x1, 1], fill=hexc(hide[3]))
    d.rectangle([x0, h - 3, x1, h - 2], fill=hexc(hide[4]))
    d.line([x0, h - 1, x1, h - 1], fill=hexc("#1a0f08"))


def _right(seed, spine=0, hide=BROWN):
    """The right-hand half; spine: leather left of the page (the phone's single page)."""
    rng = random.Random(seed)
    w, h = SPINE + MID_W + OUT, TOP + MID_H + BOTTOM
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    _leather(img, d, rng, 0, w - 1, hide)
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


def _mount(w, h, corner):
    """A card with its shadow, held by a paper corner of `corner` steps at each end. 9-sliced (album.uss)."""
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, w - 1, h - 1], fill=(70, 40, 15, 71))
    d.rectangle([0, 0, w - 2, h - 2], fill=hexc("#c9ab76"))
    d.rectangle([1, 1, w - 3, h - 3], fill=hexc("#f7ecce"))
    d.rectangle([1, h - 5, w - 3, h - 3], fill=hexc("#efe0b8"))
    for i in range(corner):
        n = corner - i
        for x, y in ((0, i), (w - 1 - n, i), (0, h - 2 - i), (w - 1 - n, h - 2 - i)):
            d.line([x, y, x + n - 1, y], fill=hexc("#7b5c38" if i else "#4b3520"))
    return img


def _empty():
    """A place still to fill: a dashed pencil outline. Dashes 5 px apart, so the tiled middles run on."""
    img = Image.new("RGBA", (12, 12))
    d = ImageDraw.Draw(img)
    pencil = (109, 81, 54, 102)
    for k in (0, 10):  # one dash per side in the 5 px middle (3 on, 2 off)
        d.line([3, k, 5, k], fill=pencil)
        d.line([k, 3, k, 5], fill=pencil)
    return img


def _ribbon(w=18, h=28):
    """The bookmark: stitched red cloth with a swallowtail, and its shadow."""
    img = Image.new("RGBA", (w + 1, h + 1))
    shadow = Image.new("RGBA", img.size)
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(shadow)
    for x in range(w):
        foot = round(h - 1 - (1 - abs(x - (w - 1) / 2) / ((w - 1) / 2)) * 5)
        ds.line([x + 1, 1, x + 1, foot], fill=(40, 15, 8, 89))
        d.line([x, 0, x, foot - 1], fill=hexc("#5f1a14" if x in (0, w - 1) else "#c9574a" if x in (1, w - 2) else "#a8352d"))
        if 1 < x < w - 2:
            d.line([x, 0, x, 2], fill=hexc("#8c2a22"))
            if x % 2:
                d.point([x, 3], fill=hexc("#b7443a"))
        d.point([x, foot - 1], fill=hexc("#5f1a14"))
    return Image.alpha_composite(shadow, img)


def book(d):
    save = lambda img, name: img.save(os.path.join(d, name + ".png"))
    for name, hide in (("book", BROWN), ("album", GREEN)):
        save(_right(11, 0, hide).transpose(Image.FLIP_LEFT_RIGHT), name + "_left")
        save(_right(12, 0, hide), name + "_right")
        save(_right(13, 4, hide), name + "_page")
    dots = Image.new("RGBA", (4, 2))
    ImageDraw.Draw(dots).rectangle([0, 0, 1, 1], fill=hexc("#ab8a58"))
    save(dots, "book_dots")
    save(_mount(31, 34, 6), "album_mount")
    save(_mount(86, 80, 9), "album_mount_big")
    save(_empty(), "album_empty")
    save(_ribbon(), "album_ribbon")
