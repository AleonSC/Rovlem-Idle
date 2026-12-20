"""Mockup: Sailing's backdrop while you work a dock chore. The merchant ship you're working on is moored at the pier
(it never casts off), a gangplank runs up to its deck, the quay is busy with kegs and crates, and a deckhand (you)
does the chore: scrubbing the deck, coiling rope, topping off the kegs, hoisting crates aboard, tarring the hull.
Built from the same layers as the real backdrop (Tools/ArtGen art/voyage.py), so day and night come for free.
Run: python3 mockups/dock-chores-backdrop/make.py"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

from art import voyage as v  # noqa: E402
from art.core import font, hexc  # noqa: E402

FRAMES, SCALE = 8, 3
OUT = (26, 18, 12, 255)
SKIN, SHIRT, TROUSERS, CAP = hexc("#e0b088"), hexc("#3f6fa8"), hexc("#4a3a2a"), hexc("#c2384a")
WOOD, WOOD_L, ROPE = hexc("#8a5a32"), hexc("#a8784a"), hexc("#c9b88a")
ALE, FOAM, TAR = hexc("#e0a838"), hexc("#fff4d8"), hexc("#2a201a")
# Where the moored merchant sits (SailingBackdrop MooredX/MooredWl; voyage.py merchant): scene px.
VX, VY = 130 - v.CX, 118 - v.WL
DECK = VY + v.WL - 12          # 106: the merchant's deck
HULL_X0, HULL_X1 = VX + v.CX - 52, VX + v.CX + 48   # 78..178
MAST = VX + v.CX + 20          # its mainmast (the yard the crates are hoisted on)
PIER = v.PIER_TOP              # 124


def outlined(layer):
    """A dark 1px outline round everything drawn on the layer (as artgen's sprites)."""
    a = layer.getchannel("A").point(lambda x: 255 if x else 0).filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", layer.size, OUT), (0, 0), a)
    out.alpha_composite(layer)
    return out


def person(d, x, feet, hands, kneel=False, bend=0):
    """A deckhand about 11px tall, feet at (x, feet). hands: [(x, y), ...] where the arms reach."""
    hip = feet - (2 if kneel else 4)
    if kneel:
        d.line([(x - 1, hip), (x + 2, feet)], fill=TROUSERS)
        d.line([(x, hip), (x - 2, feet)], fill=TROUSERS)
    else:
        d.line([(x - 1, hip), (x - 1, feet)], fill=TROUSERS)
        d.line([(x + 1, hip), (x + 1, feet)], fill=TROUSERS)
    top = hip - 4
    d.rectangle([x - 1 + bend, top, x + 1 + bend // 2, hip], fill=SHIRT)
    hx, hy = x + bend, top - 3
    d.rectangle([hx - 1, hy, hx + 1, hy + 2], fill=SKIN)
    d.line([(hx - 1, hy - 1), (hx + 1, hy - 1)], fill=CAP)  # the deckhand's red cap
    for hand in hands:
        d.line([(x + bend, top + 1), hand], fill=SHIRT)
        d.point(hand, fill=SKIN)


def keg(d, x, y, w=6, h=7):
    d.rectangle([x, y - h, x + w, y], fill=WOOD)
    d.line([(x + 2, y - h), (x + 2, y)], fill=WOOD_L)
    for yy in (y - h + 1, y - 1):
        d.line([(x, yy), (x + w, yy)], fill=hexc("#4a4a4a"))


def crate(d, x, y, s=7):
    d.rectangle([x, y - s, x + s, y], fill=WOOD_L)
    d.line([(x, y - s), (x + s, y)], fill=hexc("#6b4426"))
    d.line([(x, y - s), (x + s, y - s)], fill=hexc("#c9a06a"))


def busy_quay(d):
    """Always there while on dock chores: the gangplank, a stack of kegs and crates, a hand cart."""
    gx0, gx1 = HULL_X1 - 30, HULL_X1 - 12  # a narrow plank from the deck down to the pier
    d.line([(gx0, DECK - 1), (gx1, PIER - 3)], fill=WOOD_L, width=2)
    d.line([(gx0, DECK - 5), (gx0, DECK - 1)], fill=ROPE)
    d.line([(gx0, DECK - 5), (gx1, PIER - 7)], fill=ROPE)  # its hand rope
    d.line([(gx1, PIER - 7), (gx1, PIER - 3)], fill=ROPE)
    for x in (40, 47):
        keg(d, x, PIER - 2)
    keg(d, 43, PIER - 9)
    for x, y in ((186, PIER - 2), (194, PIER - 2), (190, PIER - 9)):
        crate(d, x, y)


# ------------------------------------------------------------------ each chore, frame f of FRAMES

def scrub(d, f):
    """On deck, on your knees, the brush going to and fro; a bucket of suds, the scrubbed planks gleaming."""
    x = 112
    reach = 104 + (3 if f % 4 < 2 else 0) - (f // 4) * 0
    d.rectangle([x + 6, DECK - 5, x + 10, DECK - 1], fill=hexc("#8a6237"))
    d.line([(x + 6, DECK - 5), (x + 10, DECK - 5)], fill=FOAM)
    d.point((x + 8, DECK - 6), fill=FOAM)
    for k in range(min(f + 1, 6)):  # the clean wet strip grows behind the brush
        d.point((100 + k * 2, DECK), fill=hexc("#cfe8f4"))
    person(d, x, DECK, [(reach, DECK - 1)], kneel=True, bend=-1)
    d.rectangle([reach - 2, DECK - 2, reach + 1, DECK - 1], fill=hexc("#c8a060"))
    if f % 4 == 1:
        d.point((reach - 3, DECK - 3), fill=FOAM)
        d.point((reach + 2, DECK - 4), fill=hexc("#8fd0f0"))


def coil(d, f):
    """On the pier by a bollard: the rope comes in hand over hand and the coil at your feet grows."""
    x, bx = 162, 150
    k = f // 2  # coil size
    d.line([(bx + 2, PIER - 7), (x - 3, PIER - 6 - (f % 2))], fill=ROPE)
    for r in range(k + 1):
        d.ellipse([x - 9 - r, PIER - 4 - r // 2, x - 3 + r, PIER - 2], outline=ROPE)
    up = f % 2 == 0
    person(d, x, PIER - 2, [(x - 3, PIER - 9 if up else PIER - 6), (x - 2, PIER - 6 if up else PIER - 9)])


def kegs(d, f):
    """By the keg stack: you tip a jug into an open keg, ale pouring, foam rising over the top."""
    x = 66
    keg(d, 56, PIER - 2)
    tilt = min(f, 3)
    jx, jy = 60, PIER - 17 + (0 if tilt else 2)
    d.polygon([(jx, jy), (jx + 5, jy - 1 - tilt), (jx + 6, jy + 3 - tilt), (jx + 1, jy + 4)], fill=hexc("#b0b4bc"))
    if 1 <= f <= 6:
        d.line([(jx, jy + 1), (59, PIER - 10)], fill=ALE)
    foam = min(max(f - 1, 0), 3)
    for k in range(foam):
        d.point((57 + k * 2, PIER - 10 - (k % 2)), fill=FOAM)
    person(d, x, PIER - 2, [(jx + 5, jy), (jx + 3, jy + 3)])


def load(d, f):
    """At the mainmast's yard a tackle swings a crate up off the pier and over the deck; you haul on the line."""
    x = 140
    yard = DECK - 40
    t = (f % FRAMES) / (FRAMES - 1)
    cx = 120 + (MAST - 3 - 120) * max(0, (t - 0.4) / 0.6)
    cy = PIER - 2 - (PIER - 2 - (DECK - 12)) * min(1, t / 0.6) + (3 * max(0, (t - 0.85) / 0.15))
    d.line([(MAST, yard), (cx + 3, cy - 10)], fill=ROPE)  # from the yard down to the sling
    d.line([(cx + 3, cy - 10), (cx, cy - 7)], fill=ROPE)
    d.line([(cx + 3, cy - 10), (cx + 7, cy - 7)], fill=ROPE)
    crate(d, int(cx), int(cy))
    d.line([(MAST, yard), (x - 3, PIER - 10 + (f % 2))], fill=ROPE)  # the hauling line down to you
    pull = f % 2 == 0
    person(d, x, PIER - 2, [(x - 3, PIER - 10 if pull else PIER - 8), (x - 2, PIER - 7 if pull else PIER - 9)], bend=1)


def tar(d, f):
    """On the pier against the hull: the tar line creeps along the planks above the waterline; the pot steams."""
    x = 98
    done = 84 + int(f * 2.2)
    d.rectangle([HULL_X0 + 4, DECK + 5, done, DECK + 8], fill=TAR)  # tarred so far (the seams above the pier)
    d.rectangle([x + 4, PIER - 6, x + 9, PIER - 2], fill=hexc("#4a4e56"))
    d.line([(x + 4, PIER - 6), (x + 9, PIER - 6)], fill=TAR)
    for k, a in ((0, 170), (1, 110)):
        sx, sy = x + 6 + ((f + k) % 3) - 1, PIER - 9 - k * 2 - (f % 2)
        d.point((sx, sy), fill=(225, 225, 225, a))
    brush = (done + 1, DECK + 6 + (1 if f % 2 else -1))
    person(d, x, PIER - 2, [brush], bend=-1)
    d.rectangle([brush[0], brush[1] - 1, brush[0] + 1, brush[1] + 1], fill=TAR)


CHORES = [("scrub", "Scrubbing the Deck", scrub), ("coil", "Coiling Rope", coil),
          ("kegs", "Topping Off the Kegs", kegs), ("load", "Loading the Ship", load), ("tar", "Tarring the Hull", tar)]


def base(look):
    """The real moored scene (voyage.still) with the merchant ship you're working on."""
    return v.still(look, "merchant")


def frame(look, fn, f, bg):
    img = bg.copy()
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    busy_quay(d)
    fn(d, f)
    img.alpha_composite(v.tinted(outlined(layer), v.TINT[look]))
    img.alpha_composite(v.vignette())
    return img


def up(img, s=SCALE):
    return img.resize((img.width * s, img.height * s), Image.NEAREST)


if __name__ == "__main__":
    bgs = {look: base(look) for look in v.LOOKS}
    # 1. one GIF per chore, by day
    for i, (key, name, fn) in enumerate(CHORES):
        frames = [up(frame("day", fn, f, bgs["day"])).convert("P", palette=Image.ADAPTIVE) for f in range(FRAMES)]
        frames[0].save(os.path.join(HERE, "%d-%s.gif" % (i + 1, key)), save_all=True, append_images=frames[1:],
                       duration=220, loop=0)
    # 2. a sheet: every chore by day (frame 3), plus two at night and dusk
    rows = [(name, frame("day", fn, 3, bgs["day"])) for key, name, fn in CHORES]
    rows += [("Loading the Ship · dusk", frame("dusk", load, 3, bgs["dusk"])),
             ("Tarring the Hull · night", frame("night", tar, 5, bgs["night"]))]
    s = 2
    w, h = 432 * s, 150 * s
    sheet = Image.new("RGBA", (w * 2 + 30, (h + 28) * 4 + 10), hexc("#0e1520"))
    dd = ImageDraw.Draw(sheet)
    for k, (name, img) in enumerate(rows):
        x, y = 10 + (k % 2) * (w + 10), 10 + (k // 2) * (h + 28)
        dd.text((x, y), name, fill=hexc("#f3cd75"), font=font(15, True))
        sheet.alpha_composite(up(img, s), (x, y + 20))
    sheet.save(os.path.join(HERE, "0-all-chores.png"))
    # 3. close-up of the busy part, 6x, for checking the little figures
    crops = [up(frame("day", fn, 3, bgs["day"]).crop((30, 70, 230, 130)), 4) for _, _, fn in CHORES]
    cw, ch = crops[0].size
    close = Image.new("RGBA", (cw, ch * len(crops)), (0, 0, 0, 255))
    for k, c in enumerate(crops):
        close.alpha_composite(c, (0, k * ch))
    close.save(os.path.join(HERE, "6-closeup.png"))
    print("ok")
