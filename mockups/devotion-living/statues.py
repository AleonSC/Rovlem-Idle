"""Detailed statues for the Devotion living light mockup: the same gods, poses and places as backdrop_devotion.py's,
carved with more care: shaded robes with folds and trimmed hems, faces, hands, hair, and their things drawn finer.
Each draws onto the temple at CX, standing on the plinth (top 104)."""

import math

from PIL import ImageDraw

from art.core import hexc

CX, BASE = 216, 104


def C(h):
    return hexc(h)


def shade(h, k):
    """A colour lightened (k > 0) or darkened (k < 0)."""
    r, g, b = hexc(h)[:3]
    if k >= 0:
        return (int(r + (255 - r) * k), int(g + (255 - g) * k), int(b + (255 - b) * k), 255)
    return (int(r * (1 + k)), int(g * (1 + k)), int(b * (1 + k)), 255)


def robe(d, col, top=50, wt=9, wb=17, trim=None, folds=5, bottom=BASE):
    """A long robe: a flared body, shadowed on the left, lit on the right, with folds and a trimmed hem."""
    d.polygon([(CX - wt, top), (CX + wt, top), (CX + wb, bottom), (CX - wb, bottom)], fill=shade(col, 0))
    d.polygon([(CX - wt, top), (CX - wt + 4, top), (CX - wb + 6, bottom), (CX - wb, bottom)], fill=shade(col, -0.3))
    d.polygon([(CX + wt - 2, top), (CX + wt, top), (CX + wb, bottom), (CX + wb - 3, bottom)], fill=shade(col, 0.25))
    for i in range(folds):  # folds, falling from the waist and spreading
        f = (i + 0.5) / folds * 2 - 1
        x0, x1 = CX + f * (wt - 2), CX + f * (wb - 3)
        d.line([x0, top + 14, x1, bottom - 2], fill=shade(col, -0.22 if i % 2 else 0.12))
    if trim:
        d.line([CX - wb, bottom - 2, CX + wb, bottom - 2], fill=C(trim), width=2)
        for x in range(CX - wb + 2, CX + wb - 1, 4):
            d.point((x, bottom - 5), fill=C(trim))


def torso(d, col, top=46, w=9, waist=62, belt=None):
    d.polygon([(CX - w - 2, top + 2), (CX + w + 2, top + 2), (CX + w, waist), (CX - w, waist)], fill=shade(col, 0))
    d.polygon([(CX - w - 2, top + 2), (CX - w + 2, top + 2), (CX - w + 2, waist), (CX - w, waist)], fill=shade(col, -0.3))
    d.line([CX + w + 1, top + 3, CX + w, waist], fill=shade(col, 0.28))
    d.line([CX - 3, top + 4, CX, top + 10, CX + 3, top + 4], fill=shade(col, -0.25))  # the neckline
    if belt:
        d.rectangle([CX - w, waist - 2, CX + w, waist + 1], fill=C(belt))
        d.rectangle([CX - 2, waist - 3, CX + 2, waist + 2], fill=shade(belt, 0.3))


def head(d, col, cy=36, r=7, face=True, eyes="#2a2224"):
    d.ellipse([CX - r, cy - r - 1, CX + r, cy + r + 1], fill=shade(col, 0))
    d.chord([CX - r, cy - r - 1, CX + r, cy + r + 1], 100, 260, fill=shade(col, -0.25))
    d.point((CX + r - 2, cy - 3), fill=shade(col, 0.4))
    d.rectangle([CX - 2, cy + r, CX + 2, cy + r + 4], fill=shade(col, -0.15))  # the neck
    if face:
        d.point((CX - 3, cy), fill=C(eyes))
        d.point((CX + 2, cy), fill=C(eyes))
        d.line([CX - 4, cy - 2, CX - 2, cy - 2], fill=shade(col, -0.3))  # brows
        d.line([CX + 1, cy - 2, CX + 3, cy - 2], fill=shade(col, -0.3))
        d.line([CX, cy + 1, CX, cy + 3], fill=shade(col, -0.25))  # nose
        d.line([CX - 1, cy + 5, CX + 1, cy + 5], fill=shade(col, -0.35))


def arm(d, col, sx, sy, ex, ey, w=4, hand=None):
    """A sleeved arm from the shoulder to the hand, with a lit edge, and the hand."""
    d.line([sx, sy, ex, ey], fill=shade(col, -0.1), width=w)
    d.line([sx + 1, sy - 1, ex + 1, ey - 1], fill=shade(col, 0.2))
    if hand:
        d.ellipse([ex - 2, ey - 2, ex + 2, ey + 2], fill=C(hand))


def glow(img, cx, cy, rgb, scale):  # the living mockup lights it instead
    pass


# ------------------------------------------------------------------ no patron: weathered, faceless

def blank(img, d):
    col = "#55504f"
    robe(d, col, top=58, wt=10, wb=16, folds=6)
    torso(d, col, top=46, waist=60)
    arm(d, col, CX - 10, 50, CX - 12, 76, 5)
    arm(d, col, CX + 10, 50, CX + 12, 76, 5)
    d.polygon([(CX - 9, 46), (CX - 9, 30), (CX - 4, 22), (CX + 4, 22), (CX + 9, 30), (CX + 9, 46)], fill=shade(col, -0.05))  # hood
    d.polygon([(CX - 9, 46), (CX - 9, 30), (CX - 6, 26), (CX - 6, 46)], fill=shade(col, -0.3))
    d.ellipse([CX - 5, 28, CX + 5, 42], fill=shade(col, -0.45))  # no face in the hood
    for p in ((CX + 4, 60, CX + 1, 70, CX + 5, 80), (CX - 6, 84, CX - 3, 92), (CX + 8, 30, CX + 6, 38)):
        d.line(p, fill=shade(col, -0.5))  # cracks
    for x, y in ((CX - 14, 100), (CX - 12, 98), (CX + 13, 101), (CX - 8, 44), (CX + 6, 23)):
        d.point((x, y), fill=C("#4a5a3a"))  # moss
    d.polygon([(CX + 10, 50), (CX + 14, 52), (CX + 12, 56)], fill=shade(col, -0.4))  # a chipped shoulder


# ------------------------------------------------------------------ Solenne, the Dawn Mother

def solenne(img, d):
    col, gold = "#8a7458", "#f6c84a"
    for a in range(16):  # the sun crown behind her head, long and short rays
        ang = a * math.pi / 8
        r1, r2 = 10, 17 if a % 2 == 0 else 13
        d.line([CX + math.cos(ang) * r1, 36 + math.sin(ang) * r1, CX + math.cos(ang) * r2, 36 + math.sin(ang) * r2], fill=C(gold), width=2)
    d.ellipse([CX - 10, 26, CX + 10, 46], outline=C("#fff0a0"))
    for k in (-1, 1):  # long hair over her shoulders
        d.polygon([(CX + k * 6, 30), (CX + k * 9, 34), (CX + k * 11, 62), (CX + k * 6, 60)], fill=C("#6a5038"))
    robe(d, col, top=60, wt=10, wb=18, trim=gold)
    torso(d, col, top=46, waist=62, belt="#5a7a2a")
    for x in range(CX - 9, CX + 10, 3):  # a belt of leaves
        d.point((x, 59), fill=C("#8ac040"))
    head(d, "#a88e6c", cy=36)
    d.chord([CX - 7, 28, CX + 7, 38], 180, 360, fill=C("#6a5038"))  # parted hair
    # The sheaf in her arms: stalks, grain heads and a tie.
    for k in range(-14, 3, 2):
        d.line([CX + k + 2, 84, CX + k, 52], fill=C("#d9b24a"))
        d.ellipse([CX + k - 2, 46, CX + k + 1, 53], fill=C("#f6dc7a"))
        d.point((CX + k - 1, 48), fill=C("#fff0b0"))
    d.line([CX - 13, 70, CX + 3, 70], fill=C("#8a5a2a"), width=2)
    arm(d, col, CX - 10, 50, CX - 6, 70, 4, hand="#b8a07c")
    arm(d, col, CX + 10, 50, CX + 2, 66, 4, hand="#b8a07c")


# ------------------------------------------------------------------ Aurel, the Gilded Scale

def aurel(img, d):
    col, gold = "#9a7a30", "#f6d060"
    robe(d, col, top=60, wt=10, wb=18, trim="#7a1e22")
    for x in range(CX - 16, CX + 17, 3):  # a patterned hem
        d.point((x, BASE - 7), fill=C(gold))
    torso(d, col, top=46, waist=62, belt="#7a1e22")
    d.line([CX - 9, 48, CX + 9, 48], fill=C(gold))  # a gilded collar
    head(d, "#b8963a", cy=36)
    d.polygon([(CX - 7, 30), (CX - 7, 24), (CX - 4, 27), (CX, 22), (CX + 4, 27), (CX + 7, 24), (CX + 7, 30)], fill=C(gold))  # crown
    d.point((CX, 26), fill=C("#c23a3a"))
    arm(d, col, CX - 10, 50, CX - 16, 24, 5, hand="#c9a040")  # both arms up: the balance's beam
    arm(d, col, CX + 10, 50, CX + 16, 22, 5, hand="#c9a040")
    d.line([CX - 50, 22, CX + 50, 18], fill=C(gold), width=3)
    d.line([CX - 50, 21, CX + 50, 17], fill=C("#fff0b0"))
    d.ellipse([CX - 3, 16, CX + 3, 22], fill=C(gold))  # the pivot
    for px, py, drop, coins in ((CX - 48, 22, 26, 3), (CX + 48, 18, 22, 1)):
        for dx in (-9, 0, 9):  # chains
            for k in range(0, drop, 3):
                d.point((px + dx * k / drop, py + k), fill=C("#c9a040"))
        d.chord([px - 12, py + drop - 6, px + 12, py + drop + 7], 0, 180, fill=C("#e8c050"))
        d.line([px - 11, py + drop, px + 11, py + drop], fill=C("#fff0b0"))
        for k in range(coins):  # coins in the pans
            d.ellipse([px - 4 + k * 3, py + drop - 3 - k, px + k * 3, py + drop - k], fill=C(gold), outline=C("#a87a20"))


# ------------------------------------------------------------------ Meridane, the Drowned Queen

def meridane(img, d):
    col = "#3e7a80"
    robe(d, col, top=60, wt=10, wb=18, trim="#9ac8c0", folds=4)
    for y in range(66, BASE - 4, 4):  # scales on her gown
        for x in range(CX - 14 + (y // 4) % 2 * 2, CX + 14, 4):
            if abs(x - CX) < 9 + (y - 60) * 0.18:
                d.arc([x - 2, y - 2, x + 2, y + 2], 0, 180, fill=shade(col, 0.22))
    for x in (CX - 18, CX - 12, CX + 13, CX + 17):  # kelp at her feet
        d.line([x, BASE, x + 2, BASE - 10, x, BASE - 16], fill=C("#3a8a4a"))
    torso(d, col, top=46, waist=62, belt="#9ac8c0")
    for k in (-1, 1):  # hair streaming down, with shells caught in it
        d.polygon([(CX + k * 5, 30), (CX + k * 10, 36), (CX + k * 13, 70), (CX + k * 7, 66)], fill=C("#2e6268"))
        d.line([CX + k * 8, 36, CX + k * 11, 66], fill=C("#4a8a90"))
        d.point((CX + k * 10, 50), fill=C("#e8d0b0"))
    head(d, "#5a9a9a", cy=36)
    d.polygon([(CX - 9, 30), (CX - 10, 18), (CX - 5, 25), (CX, 14), (CX + 5, 25), (CX + 10, 18), (CX + 9, 30)], fill=C("#5ad0d8"))
    d.line([CX - 9, 29, CX + 9, 29], fill=C("#c0f6ff"))
    d.ellipse([CX - 2, 21, CX + 2, 25], fill=C("#ff6a8a"))  # a pearl of coral
    arm(d, col, CX + 10, 50, CX + 27, 38, 5, hand="#6aaaaa")  # holding up the trident
    arm(d, col, CX - 10, 50, CX - 8, 72, 4, hand="#6aaaaa")
    d.line([CX + 28, 4, CX + 28, 102], fill=C("#9ac8c0"), width=3)
    d.line([CX + 29, 4, CX + 29, 102], fill=C("#d0f0ea"))
    d.line([CX + 20, 14, CX + 36, 14], fill=C("#9ac8c0"), width=2)
    for k in (-8, 0, 8):
        d.line([CX + 28 + k, 2 if k == 0 else 7, CX + 28 + k, 14], fill=C("#9ac8c0"), width=2)
        d.polygon([(CX + 27 + k, 2 if k == 0 else 7), (CX + 29 + k, 2 if k == 0 else 7), (CX + 28 + k, -2 if k == 0 else 3)], fill=C("#d0f0ea"))


# ------------------------------------------------------------------ Varkhul, the Anvil-Father

def varkhul(img, d):
    col = "#4e4246"
    robe(d, col, top=60, wt=12, wb=19, folds=4)
    d.polygon([(CX - 8, 60), (CX + 8, 60), (CX + 10, 96), (CX - 10, 96)], fill=C("#5a3a24"))  # the leather apron
    d.polygon([(CX - 8, 60), (CX - 5, 60), (CX - 7, 96), (CX - 10, 96)], fill=C("#3e2818"))
    for y in (66, 80, 92):
        d.point((CX - 6, y), fill=C("#c8a060"))
        d.point((CX + 6, y), fill=C("#c8a060"))
    torso(d, col, top=44, w=12, waist=62, belt="#3a2a1a")
    head(d, "#6a5e5e", cy=34, r=8)
    d.chord([CX - 8, 25, CX + 8, 37], 180, 360, fill=C("#3a3436"))  # a smith's cap
    d.polygon([(CX - 8, 38), (CX + 8, 38), (CX + 5, 58), (CX + 2, 62), (CX - 2, 62), (CX - 5, 58)], fill=C("#7a6e70"))  # the beard
    for x in (CX - 3, CX, CX + 3):  # braided
        for y in range(42, 60, 3):
            d.point((x, y), fill=C("#5a5052"))
    d.rectangle([CX - 2, 60, CX + 2, 64], fill=C("#c8a060"))  # a ring on the braid
    arm(d, col, CX + 12, 50, CX + 26, 24, 6, hand="#7a6a6a")  # the hammer raised
    d.line([CX + 26, 28, CX + 26, 8], fill=C("#7a5030"), width=3)
    d.rectangle([CX + 16, 2, CX + 36, 11], fill=C("#6a7078"))
    d.rectangle([CX + 16, 2, CX + 36, 3], fill=C("#a8b0b8"))
    d.rectangle([CX + 16, 9, CX + 36, 11], fill=C("#4a5058"))
    arm(d, col, CX - 12, 50, CX - 18, 78, 6, hand="#7a6a6a")
    d.polygon([(CX - 44, 90), (CX + 2, 90), (CX + 2, 97), (CX - 6, 97), (CX - 10, 104), (CX - 32, 104), (CX - 28, 97), (CX - 36, 97)],
              fill=C("#6e7680"))  # his anvil, with its horn
    d.polygon([(CX - 44, 90), (CX - 54, 92), (CX - 44, 94)], fill=C("#6e7680"))
    d.line([CX - 44, 90, CX + 2, 90], fill=C("#ffb060"))
    d.line([CX - 30, 97, CX - 8, 97], fill=C("#4e5660"))


# ------------------------------------------------------------------ Pellwick, the Grinning Thief

def pellwick(img, d):
    col = "#4a3e5a"
    robe(d, col, top=60, wt=10, wb=16, folds=4, bottom=BASE - 4)
    for x, y, c in ((CX - 8, 74, "#6a3a5a"), (CX + 5, 86, "#3a5a4a"), (CX - 4, 92, "#5a5a3a")):  # patches
        d.rectangle([x, y, x + 5, y + 5], fill=C(c))
        d.point((x + 1, y + 1), fill=shade(c, 0.3))
    for k in (-1, 1):  # pointed shoes
        d.polygon([(CX + k * 4, BASE - 4), (CX + k * 12, BASE - 4), (CX + k * 17, BASE - 8), (CX + k * 12, BASE)], fill=C("#2a2a3a"))
    torso(d, col, top=48, waist=64, belt="#7a5a30")
    for x in (CX - 7, CX + 4):  # pouches on the belt
        d.rectangle([x, 64, x + 4, 69], fill=C("#8a6a3a"))
    d.polygon([(CX - 12, 52), (CX - 10, 36), (CX, 30), (CX + 10, 36), (CX + 12, 52)], fill=shade(col, -0.15))  # the hood behind
    d.ellipse([CX - 15, 20, CX + 15, 50], fill=C("#5ab84a"))  # the horned mask
    d.chord([CX - 15, 20, CX + 15, 50], 110, 250, fill=C("#3e8a34"))
    d.polygon([(CX - 12, 26), (CX - 20, 6), (CX - 15, 12), (CX - 5, 22)], fill=C("#e8b840"))
    d.polygon([(CX + 12, 26), (CX + 20, 6), (CX + 15, 12), (CX + 5, 22)], fill=C("#e8b840"))
    d.line([CX - 18, 10, CX - 11, 24], fill=C("#fff0a0"))
    d.polygon([(CX - 10, 30), (CX - 3, 28), (CX - 4, 34), (CX - 9, 34)], fill=C("#1a1a14"))  # slanted eyes
    d.polygon([(CX + 10, 30), (CX + 3, 28), (CX + 4, 34), (CX + 9, 34)], fill=C("#1a1a14"))
    d.point((CX - 6, 31), fill=C("#e0ffb0"))
    d.point((CX + 6, 31), fill=C("#e0ffb0"))
    d.chord([CX - 11, 32, CX + 11, 47], 0, 180, fill=C("#1a1a14"))  # the grin, with teeth
    for x in range(CX - 8, CX + 9, 3):
        d.rectangle([x, 40, x + 1, 41], fill=C("#f4f0e0"))
    arm(d, col, CX + 10, 56, CX + 20, 48, 4, hand="#5ab84a")  # a coin flipped off the thumb
    d.ellipse([CX + 18, 36, CX + 24, 42], fill=C("#f6d060"), outline=C("#a87a20"))
    d.point((CX + 22, 37), fill=C("#fff0b0"))
    for k, y in ((0, 30), (1, 25)):  # its glint trail
        d.point((CX + 21, y + 2), fill=C("#f6d060"))
    arm(d, col, CX - 10, 56, CX - 14, 72, 4, hand="#5ab84a")
    d.rectangle([CX - 17, 72, CX - 11, 80], fill=C("#f4f0e0"), outline=C("#8a8098"))  # a card palmed
    d.point((CX - 14, 76), fill=C("#c23a3a"))


# ------------------------------------------------------------------ Korrath, the Red Banner

def korrath(img, d):
    col, steel, red = "#5a4a4a", "#8a8e96", "#a82420"
    robe(d, red, top=64, wt=8, wb=14, trim="#e8c050", folds=3, bottom=BASE)  # the tabard
    for k in (-1, 1):  # greaves
        d.rectangle([CX + k * 10 - 2, 82, CX + k * 10 + 2, BASE], fill=C(steel))
        d.line([CX + k * 10 + 2, 82, CX + k * 10 + 2, BASE], fill=C("#c8d0d8"))
    torso(d, steel, top=46, w=10, waist=64, belt="#3a2a1a")
    for y in (52, 57):  # the breastplate's plates
        d.line([CX - 8, y, CX + 8, y], fill=shade(steel, -0.3))
    d.ellipse([CX - 3, 66, CX + 3, 74], fill=C("#e8c050"))  # an emblem on the tabard
    for k in (-1, 1):  # layered pauldrons
        for j in range(3):
            d.chord([CX + k * 9 - 6, 44 + j * 3, CX + k * 9 + 6, 52 + j * 3], 180, 360, fill=shade(steel, 0.1 - j * 0.12))
    d.ellipse([CX - 8, 24, CX + 8, 44], fill=C(steel))  # the helm, with its slit and nose guard
    d.chord([CX - 8, 24, CX + 8, 44], 100, 260, fill=shade(steel, -0.25))
    d.rectangle([CX - 6, 33, CX + 6, 35], fill=C("#1a1010"))
    d.rectangle([CX - 1, 33, CX + 1, 40], fill=shade(steel, 0.2))
    for x in range(CX - 3, CX + 12, 2):  # the crest's plume, sweeping back
        d.line([x - 4, 26 - (x - CX) // 3, x + 2, 14 - (x - CX) // 2], fill=C("#c8302a" if x % 4 else "#e84a3a"))
    arm(d, steel, CX + 11, 50, CX + 24, 28, 6, hand="#6a5a5a")
    d.line([CX + 24, 28, CX + 34, -4], fill=C("#c8d0d8"), width=4)  # the sword raised
    d.line([CX + 25, 27, CX + 35, -5], fill=C("#f0f4f8"))
    d.line([CX + 16, 28, CX + 30, 34], fill=C("#e8c050"), width=3)
    d.ellipse([CX + 21, 27, CX + 25, 31], fill=C("#e8c050"))
    arm(d, steel, CX - 11, 50, CX - 18, 66, 6)
    d.ellipse([CX - 31, 53, CX - 5, 85], fill=C("#8a2622"))  # the round shield: rim, boss and quarters
    d.ellipse([CX - 31, 53, CX - 5, 85], outline=C("#c8a040"), width=2)
    d.line([CX - 18, 55, CX - 18, 83], fill=C("#6a1a18"))
    d.line([CX - 29, 69, CX - 7, 69], fill=C("#6a1a18"))
    d.ellipse([CX - 22, 65, CX - 14, 73], fill=C("#e8c050"))
    d.point((CX - 17, 67), fill=C("#fff0b0"))


# ------------------------------------------------------------------ Morvaine, the Ash Widow

def morvaine(img, d):
    col = "#4a3a64"
    d.polygon([(CX - 19, BASE), (CX + 19, BASE), (CX + 12, 36), (CX, 14), (CX - 12, 36)], fill=C(col))  # veiled
    d.polygon([(CX - 19, BASE), (CX - 12, BASE), (CX - 4, 30), (CX, 14), (CX - 12, 36)], fill=shade(col, -0.3))
    d.line([CX, 14, CX + 12, 36, CX + 19, BASE], fill=C("#6a5a8a"), width=2)
    for k in range(-14, 15, 5):  # long folds in the veil
        d.line([CX + k * 0.4, 46, CX + k, BASE - 2], fill=shade(col, 0.15 if k % 2 else -0.2))
    for x in range(CX - 18, CX + 19, 4):  # a tattered hem
        d.polygon([(x, BASE), (x + 2, BASE + 1), (x + 4, BASE)], fill=C("#2a2a30"))
    d.chord([CX - 9, 24, CX + 9, 48], 0, 360, fill=shade(col, -0.45))  # the hood's shadow
    d.ellipse([CX - 7, 28, CX + 7, 44], fill=C("#e8e4d8"))  # skull
    d.chord([CX - 7, 28, CX + 7, 44], 100, 260, fill=C("#c8c4b8"))
    d.rectangle([CX - 5, 33, CX - 2, 36], fill=C("#1a1a1e"))
    d.rectangle([CX + 2, 33, CX + 5, 36], fill=C("#1a1a1e"))
    d.point((CX - 3, 34), fill=C("#9af0c0"))  # cold sparks in the sockets
    d.point((CX + 3, 34), fill=C("#9af0c0"))
    d.polygon([(CX, 37), (CX - 1, 39), (CX + 1, 39)], fill=C("#3a3a3e"))
    for x in range(CX - 3, CX + 4, 2):
        d.line([x, 41, x, 43], fill=C("#8a8478"))
    d.line([CX - 10, 52, CX - 26, 64], fill=C(col), width=5)  # the bony hand with the lantern
    for k in range(3):
        d.line([CX - 26 + k, 64, CX - 27 + k, 67], fill=C("#e8e4d8"))
    d.line([CX - 28, 64, CX - 28, 70], fill=C("#2a2a30"), width=2)
    d.rectangle([CX - 33, 70, CX - 23, 84], fill=C("#3a3a42"))
    d.rectangle([CX - 31, 73, CX - 25, 81], fill=C("#9af0c0"))
    d.line([CX - 28, 73, CX - 28, 81], fill=C("#3a3a42"))
    d.polygon([(CX - 34, 70), (CX - 22, 70), (CX - 28, 66)], fill=C("#2a2a30"))
    d.line([CX + 10, 54, CX + 14, 74], fill=C(col), width=4)  # the other hand, at her breast with a rose
    d.ellipse([CX + 12, 72, CX + 17, 77], fill=C("#5a1a2a"))


STATUES = {"none": blank, "solenne": solenne, "aurel": aurel, "meridane": meridane, "varkhul": varkhul,
           "pellwick": pellwick, "korrath": korrath, "morvaine": morvaine}
