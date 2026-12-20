"""Mockup: Sailing's dock chores, menial harbour work at the bottom of Deckhand before you crew any ship.
Draws the five chore sprites (same 32x32 pixel style as artgen) and a contact sheet.
Run: python3 mockups/sailing-dock-chores/make.py && node mockups/sailing-dock-chores/shot.js"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))

from PIL import Image, ImageDraw  # noqa: E402

from art.core import STYLES, font, hexc, render, shade  # noqa: E402

WOOD, DARK = hexc("#a8784a"), hexc("#6b4a2e")


def deck(c, y=0.78):
    """Deck planks seen from a low angle."""
    c.ellipse(0.04, 0.86, 0.96, 0.98, (0, 0, 0, 70))
    c.poly([(0.10, y), (0.90, y), (0.98, 0.92), (0.02, 0.92)], shade(WOOD, 0.85))
    for i in range(1, 4):
        t = i / 4
        c.line([(0.10 + 0.80 * t, y), (0.02 + 0.96 * t, 0.92)], shade(WOOD, 0.6), 0.015)


def scrub_deck():
    """Wet planks, a bucket of suds and a scrubbing brush."""
    def draw(c):
        deck(c)
        c.ellipse(0.10, 0.80, 0.46, 0.88, hexc("#8fd0f0"))  # a wet patch
        b = hexc("#8a6237")
        c.poly([(0.54, 0.44), (0.86, 0.44), (0.82, 0.84), (0.58, 0.84)], b)
        for y in (0.52, 0.68):
            c.line([(0.55, y), (0.85, y)], hexc("#5a5e66"), 0.025)
        for x, y, r in ((0.60, 0.38, 0.07), (0.70, 0.34, 0.08), (0.80, 0.38, 0.06), (0.74, 0.26, 0.05)):
            c.circle(x, y, r, hexc("#eef6ff"))  # suds
        c.rect(0.12, 0.66, 0.44, 0.74, hexc("#c8a060"))  # the brush
        for x in (0.15, 0.21, 0.27, 0.33, 0.39):
            c.line([(x, 0.74), (x, 0.80)], hexc("#e6d4a0"), 0.02)
        c.line([(0.28, 0.66), (0.40, 0.34)], hexc("#7a5130"), 0.04)
    return draw


def coil_rope():
    """A rope coiled flat on the deck, its end trailing off."""
    rope = hexc("#d2b27a")

    def draw(c):
        deck(c)
        for i, (w, h) in enumerate(((0.36, 0.16), (0.28, 0.12), (0.20, 0.085), (0.12, 0.05))):
            c.ellipse(0.50 - w, 0.62 - h, 0.50 + w, 0.62 + h, shade(rope, 0.75 if i % 2 else 1.0))
        c.ellipse(0.44, 0.59, 0.56, 0.65, shade(rope, 0.45))
        for y in (0.50, 0.40, 0.30):  # the top of the coil, stacked
            c.ellipse(0.20, y, 0.80, y + 0.16, shade(rope, 0.75))
            c.ellipse(0.24, y, 0.76, y + 0.12, rope)
        c.ellipse(0.34, 0.32, 0.66, 0.40, shade(rope, 0.45))
        c.line([(0.80, 0.70), (0.92, 0.82), (0.86, 0.92)], rope, 0.05)  # the loose end
    return draw


def top_off_kegs():
    """A beer keg standing on the quay, ale poured in from a jug and foaming over its top."""
    def draw(c):
        c.ellipse(0.04, 0.84, 0.96, 0.98, (0, 0, 0, 70))
        k = hexc("#9a6a3a")
        c.poly([(0.16, 0.42), (0.64, 0.42), (0.70, 0.66), (0.64, 0.90), (0.16, 0.90), (0.10, 0.66)], k)  # bulging staves
        c.poly([(0.30, 0.42), (0.46, 0.42), (0.48, 0.66), (0.46, 0.90), (0.30, 0.90), (0.28, 0.66)], shade(k, 1.15))
        for y in (0.50, 0.82):
            c.line([(0.14, y), (0.66, y)], hexc("#5a5e66"), 0.035)
        c.rect(0.66, 0.70, 0.78, 0.75, hexc("#c8a050"))  # the tap
        c.rect(0.74, 0.70, 0.78, 0.80, hexc("#c8a050"))
        c.ellipse(0.16, 0.36, 0.64, 0.48, shade(k, 0.7))  # the lid
        for x, y, r in ((0.30, 0.40, 0.07), (0.42, 0.37, 0.08), (0.53, 0.40, 0.06), (0.20, 0.46, 0.04)):
            c.circle(x, y, r, hexc("#fff4d8"))  # foam
        c.line([(0.47, 0.30), (0.56, 0.16)], hexc("#e0a838"), 0.05)  # ale pouring in
        j = hexc("#b0b4bc")  # the jug, tipped
        c.poly([(0.52, 0.12), (0.84, 0.02), (0.92, 0.24), (0.62, 0.30)], j)
        c.poly([(0.52, 0.12), (0.62, 0.30), (0.54, 0.26)], shade(j, 0.7))
        c.line([(0.86, 0.06), (0.98, 0.12), (0.92, 0.22)], shade(j, 0.7), 0.03)
    return draw


def load_ship():
    """A crate swinging up in a rope sling from a hook, another waiting on the quay."""
    crate = hexc("#b88a52")

    def box(c, x0, y0, x1, y1):
        c.rect(x0, y0, x1, y1, crate)
        c.rect(x0, y0, x1, y0 + 0.04, shade(crate, 1.2))
        c.line([(x0, y0), (x1, y1)], shade(crate, 0.65), 0.03)
        c.line([(x0, y1), (x1, y0)], shade(crate, 0.65), 0.03)
        for x in (x0, x1):
            c.line([(x, y0), (x, y1)], shade(crate, 0.55), 0.03)

    def draw(c):
        c.ellipse(0.04, 0.84, 0.96, 0.98, (0, 0, 0, 70))
        c.rect(0.02, 0.86, 0.98, 0.94, shade(WOOD, 0.75))  # the quay edge
        box(c, 0.08, 0.62, 0.40, 0.88)
        rope = hexc("#d2b27a")
        c.line([(0.68, 0.02), (0.68, 0.14)], rope, 0.03)
        c.line([(0.64, 0.16), (0.68, 0.12), (0.72, 0.16), (0.70, 0.20)], hexc("#7a7e86"), 0.03)  # hook
        c.line([(0.68, 0.20), (0.50, 0.40)], rope, 0.025)
        c.line([(0.68, 0.20), (0.86, 0.40)], rope, 0.025)
        box(c, 0.50, 0.38, 0.86, 0.66)
    return draw


def tar_hull():
    """Hull planks, half tarred black, a pot of steaming tar and its brush."""
    def draw(c):
        c.ellipse(0.04, 0.84, 0.96, 0.98, (0, 0, 0, 70))
        c.poly([(0.04, 0.14), (0.96, 0.22), (0.90, 0.66), (0.10, 0.58)], WOOD)  # the hull's flank
        for i in range(1, 5):
            t = i / 5
            c.line([(0.04 + 0.06 * t, 0.14 + 0.44 * t), (0.96 - 0.06 * t, 0.22 + 0.44 * t)], shade(WOOD, 0.65), 0.02)
        tar = hexc("#3a2c24")
        c.poly([(0.04, 0.14), (0.44, 0.17), (0.46, 0.62), (0.10, 0.58)], tar)
        c.line([(0.12, 0.24), (0.38, 0.26)], hexc("#7a6a5a"), 0.02)
        c.line([(0.14, 0.42), (0.40, 0.44)], hexc("#7a6a5a"), 0.02)  # its shine
        p = hexc("#4a4e56")
        c.poly([(0.56, 0.62), (0.90, 0.62), (0.86, 0.92), (0.60, 0.92)], p)
        c.ellipse(0.56, 0.58, 0.90, 0.66, hexc("#1e1814"))
        c.line([(0.78, 0.62), (0.92, 0.38)], hexc("#7a5130"), 0.04)  # brush handle
        for x, y in ((0.64, 0.52), (0.70, 0.44)):
            c.circle(x, y, 0.035, (220, 220, 220, 150))  # steam
    return draw


CHORES = {
    "dock_scrub_deck": scrub_deck,
    "dock_coil_rope": coil_rope,
    "dock_top_off_kegs": top_off_kegs,
    "dock_load_ship": load_ship,
    "dock_tar_hull": tar_hull,
}

if __name__ == "__main__":
    sprites = {}
    for nid, fn in CHORES.items():
        img = render(fn(), STYLES["pixel"])
        img.save(os.path.join(HERE, nid + ".png"))
        sprites[nid] = img
    # Contact sheet: each sprite at 1x and 4x.
    cell = 32 * 4 + 40
    sheet = Image.new("RGBA", (cell * len(sprites), cell + 40), hexc("#1b1a1d"))
    d = ImageDraw.Draw(sheet)
    for i, (nid, img) in enumerate(sprites.items()):
        x = i * cell
        sheet.alpha_composite(img.resize((128, 128), Image.NEAREST), (x + 20, 12))
        sheet.alpha_composite(img, (x + 4, 12))
        d.text((x + 8, cell + 4), nid.replace("dock_", ""), fill=hexc("#e6d4a0"), font=font(13, True))
    sheet.save(os.path.join(HERE, "contact-sheet.png"))
    print("ok")
