"""Sailing's dock chores on the backdrop (mockups/dock-chores-backdrop): while you work one, the vessel moored at the
pier is the merchant ship, the quay is busy (a gangplank up to its deck, more crates: quay) and a deckhand in a red
cap (you) does the chore, a loop of FRAMES (chore_<node>_<f>). Drawn in daylight colours over the full scene (W x H,
in place over the moored merchant): SailingBackdrop tints them for the hour. Positions follow
sail_vessels.py's merchant moored at voyage.MOORED."""

from PIL import Image, ImageDraw, ImageFilter

from .backdrop_kit import H, W
from .core import hexc

FRAMES = 8  # each chore loops through these (SailingBackdrop.ChoreFrames)
OUTLINE = (40, 26, 20, 150)
SKIN, SHIRT, TROUSERS, CAP = hexc("#e0b088"), hexc("#3f6fa8"), hexc("#4a3a2a"), hexc("#c2384a")
WOOD, WOOD_L, ROPE = hexc("#8a5a32"), hexc("#a8784a"), hexc("#c9b88a")
ALE, FOAM, TAR = hexc("#e0a838"), hexc("#fff4d8"), hexc("#2a201a")
# Where the moored merchant sits (voyage.MOORED; sail_vessels.merchant): scene px.
VX, WL = 130, 118
DECK = WL - 15               # her deck
HULL_X0, HULL_X1 = VX - 56, VX + 58
MAST = VX + 21               # her mainmast, and the yard the crates are hoisted on
YARD = WL - 58
PIER = 124                   # voyage.PIER_TOP


def outlined(layer):
    """A faint dark 1px outline round everything drawn on the layer, so the deckhand stands out from the hull."""
    a = layer.getchannel("A").point(lambda x: 255 if x else 0).filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", layer.size, OUTLINE), (0, 0), a)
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
    """Always there while on dock chores: the gangplank and a stack of crates (the pier has its own besides: sail_places.pier)."""
    gx0, gx1 = HULL_X1 - 30, HULL_X1 - 12  # a narrow plank from the deck down to the pier
    d.line([(gx0, DECK - 1), (gx1, PIER - 3)], fill=WOOD_L, width=2)
    d.line([(gx0, DECK - 5), (gx0, DECK - 1)], fill=ROPE)
    d.line([(gx0, DECK - 5), (gx1, PIER - 7)], fill=ROPE)  # its hand rope
    d.line([(gx1, PIER - 7), (gx1, PIER - 3)], fill=ROPE)
    for x, y in ((179, PIER - 2), (187, PIER - 2), (183, PIER - 9)):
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
    x, bx = 147, 134
    k = f // 2  # coil size
    d.line([(bx + 2, PIER - 7), (x - 3, PIER - 6 - (f % 2))], fill=ROPE)
    for r in range(k + 1):
        d.ellipse([x - 9 - r, PIER - 4 - r // 2, x - 3 + r, PIER - 2], outline=ROPE)
    up = f % 2 == 0
    person(d, x, PIER - 2, [(x - 3, PIER - 9 if up else PIER - 6), (x - 2, PIER - 6 if up else PIER - 9)])


def kegs(d, f):
    """By the keg stack: you tip a jug into an open keg, ale pouring, foam rising over the top."""
    x = 106
    keg(d, 96, PIER - 2)
    tilt = min(f, 3)
    jx, jy = 100, PIER - 17 + (0 if tilt else 2)
    d.polygon([(jx, jy), (jx + 5, jy - 1 - tilt), (jx + 6, jy + 3 - tilt), (jx + 1, jy + 4)], fill=hexc("#b0b4bc"))
    if 1 <= f <= 6:
        d.line([(jx, jy + 1), (99, PIER - 10)], fill=ALE)
    foam = min(max(f - 1, 0), 3)
    for k in range(foam):
        d.point((97 + k * 2, PIER - 10 - (k % 2)), fill=FOAM)
    person(d, x, PIER - 2, [(jx + 5, jy), (jx + 3, jy + 3)])


def load(d, f):
    """At the mainmast's yard a tackle swings a crate up off the pier and over the deck; you haul on the line."""
    x = 140
    t = (f % FRAMES) / (FRAMES - 1)
    cx = 120 + (MAST - 3 - 120) * max(0, (t - 0.4) / 0.6)
    cy = PIER - 2 - (PIER - 2 - (DECK - 12)) * min(1, t / 0.6) + (3 * max(0, (t - 0.85) / 0.15))
    d.line([(MAST, YARD), (cx + 3, cy - 10)], fill=ROPE)  # from the yard down to the sling
    d.line([(cx + 3, cy - 10), (cx, cy - 7)], fill=ROPE)
    d.line([(cx + 3, cy - 10), (cx + 7, cy - 7)], fill=ROPE)
    crate(d, int(cx), int(cy))
    d.line([(MAST, YARD), (x - 3, PIER - 10 + (f % 2))], fill=ROPE)  # the hauling line down to you
    pull = f % 2 == 0
    person(d, x, PIER - 2, [(x - 3, PIER - 10 if pull else PIER - 8), (x - 2, PIER - 7 if pull else PIER - 9)], bend=1)


def tar(d, f):
    """On the pier against the hull: the tar line creeps along the planks above the waterline; the pot steams."""
    x = 98
    done = 80 + int(f * 2.2)
    d.rectangle([HULL_X0 + 4, DECK + 5, done, DECK + 8], fill=TAR)  # tarred so far (the seams above the pier)
    d.rectangle([x + 4, PIER - 6, x + 9, PIER - 2], fill=hexc("#4a4e56"))
    d.line([(x + 4, PIER - 6), (x + 9, PIER - 6)], fill=TAR)
    for k, a in ((0, 170), (1, 110)):
        sx, sy = x + 6 + ((f + k) % 3) - 1, PIER - 9 - k * 2 - (f % 2)
        d.point((sx, sy), fill=(225, 225, 225, a))
    brush = (done + 1, DECK + 6 + (1 if f % 2 else -1))
    person(d, x, PIER - 2, [brush], bend=-1)
    d.rectangle([brush[0], brush[1] - 1, brush[0] + 1, brush[1] + 1], fill=TAR)


# Each dock chore's node id (ContentDb.Sailing) -> how it's drawn. Art/Voyage/chore_<id>_<frame>.
CHORES = {"dock_scrub_deck": scrub, "dock_coil_rope": coil, "dock_top_off_kegs": kegs, "dock_load_ship": load, "dock_tar_hull": tar}


def quay():
    """The busy quay behind every dock chore: the gangplank up to the merchant's deck, crates (Art/Voyage/quay)."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    busy_quay(ImageDraw.Draw(layer))
    return layer


def chore(node_id, f):
    """Frame f of a dock chore: the deckhand and what they work on (Art/Voyage/chore_<id>_<f>)."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    CHORES[node_id](ImageDraw.Draw(layer), f)
    return outlined(layer)
