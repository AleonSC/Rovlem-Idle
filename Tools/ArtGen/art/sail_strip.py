"""Sailing in the strip over the list (WorkScene.cs strip mode; mockups/sailing-strip): the farm strips' look, each job its own
place in the game's own time of day, on fish_strip.py's water: the harbour quay (a corner of it per dock chore), three decks and
eight open seas, where the shore slides past as you sail.

fx(): each place per look, "farmstrip_<node>_living_<look>" (BackdropFx, cross-faded by LivingLooks). What slides past is its own
tiles, SPAN px wide ("slide" lines: BackdropFx.Sail moves them), at the speed far() and on() ask X() for: the shore, its broken
reflection in the water, and what floats by. The sky behind is FarmStripSky.cs; the crews and boats are sail_poses.py.
A new voyage needs a row in SEAS and its place in far() and on() (CONTENT_RULES.md).
Only + - * / sqrt floor on numpy arrays (sines from a table), python's math for the rest, so the art check matches on any CPU."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import farm_strip as fs
from . import fish_strip as F
from .chore_poses import shade as sh

W, H, CX, WL, TAU = F.W, F.H, F.W // 2, F.WL, math.tau
SPAN, CUT = 640, 160  # what slides past repeats; the stretch of the strip its tile is cut from
LAMP = (255, 210, 116)
OAK, PALE, ROPE, INK = (112, 76, 50), (238, 226, 206), (222, 198, 150), (40, 28, 26)
S = F.S
QUAYS = ("dock_scrub_deck", "dock_coil_rope", "dock_top_off_kegs", "dock_load_ship", "dock_tar_hull")
SEAS = {
    **{q: S("6cb4c4", "2c6880", "plank", "88a8a4", chop=.5) for q in QUAYS},
    "crew_ferry": S("64b4c4", "2c6c88", "plank", "88b098", chop=.6, flow=-1),
    "crew_fishing_boat": S("6498a8", "284c64", "plank", "8ca4b0", chop=1.0, flow=-1, mist=.2),
    "crew_merchant_ship": S("58a4d4", "20548c", "plank", "88acc8", chop=.8, flow=-2),
    "sail_coastal_run": S("5cb0cc", "20608c", "sand", "8cb09c", chop=.9, flow=-2),
    "sail_island_hop": S("70e0d4", "2098b0", "sand", "80c8c0", chop=.6, flow=-2),
    "sail_river_trade": S("84b088", "386c5c", "grass", "7ca878", chop=.3, flow=-2, mirror=.55),
    "sail_chart_waters": S("4c94c4", "184880", "sand", "94b0c4", chop=.9, flow=-2, mist=.3, shadow=2),
    "sail_trade_route": S("4c9cd0", "184c88", "sand", "88acc8", chop=1.0, flow=-3),
    "sail_far_isles": S("68c4c0", "1c6c88", "sand", "8c9cc4", chop=.6, flow=-3, mist=.5),
    "sail_edge_of_map": S("48687c", "101c30", "black", "4c5868", chop=1.6, flow=-4, sky=(.5, .54, .64), mirror=.3, dim=.85, shadow=0),
    "sail_firmament": S("4464a8", "0c1440", "pale", "6c80b8", chop=.35, flow=-3, glint=(190, 226, 255), sky=(.55, .62, .95), mirror=.8, shadow=0),
}
VEIL = {"sail_edge_of_map": ((38, 42, 58), 205), "sail_firmament": ((10, 16, 52), 225)}  # over the sky: colour, alpha
DECKS = ("crew_ferry", "crew_fishing_boat", "crew_merchant_ship")
LAYER = None  # what's being drawn: None what stands still, else what slides past at this much of the boat's speed
SPEEDS = []  # the speeds X() was asked for


def XI(*q, k=1.0):
    """(number, x) of each place along the shore that slides by at k of the boat's speed; it repeats every SPAN."""
    if LAYER is None and k not in SPEEDS:
        SPEEDS.append(k)
    if LAYER != k:
        return []
    out = [(i, CX + (v + 480) % SPAN - 480 + s) for i, v in enumerate(q) for s in (0, SPAN)]
    return [(i, int(x)) for i, x in out if x < W + 20]


def X(*q, k=1.0):
    return [x for _, x in XI(*q, k=k)]


def poly(d, pts, c):
    d.polygon(pts, fill=c)


def house(d, x, y, w, h, wall, roof, lit=True):
    d.rectangle((x, y - h, x + w, y), fill=wall)
    d.line((x + w, y - h, x + w, y), fill=sh(wall, .78))
    poly(d, [(x - 2, y - h), (x + w * .5, y - h - 7), (x + w + 2, y - h)], roof)
    d.line((x - 2, y - h, x + w * .5, y - h - 7), fill=sh(roof, 1.3))
    for q in range(3, w - 3, 5):
        d.rectangle((x + q, y - h + 3, x + q + 1, y - h + 5), fill=LAMP if lit else INK)
    d.rectangle((x + w // 2 - 1, y - 4, x + w // 2 + 1, y), fill=sh(wall, .45))


def town(d, xs, y=WL, seed=4):
    walls = [(226, 206, 170), (206, 122, 96), (122, 160, 172), (236, 222, 200), (222, 184, 110), (170, 130, 104)]
    roofs = [(168, 74, 58), (112, 76, 70), (190, 102, 62), (92, 98, 118)]
    for x0 in xs:
        r = random.Random(seed)
        q = 0
        for _ in range(9):
            w, h = r.randint(11, 17), r.randint(9, 17)
            house(d, x0 + q, y - r.randint(0, 3), w, h, r.choice(walls), r.choice(roofs))
            q += w + r.randint(0, 2)
        d.rectangle((x0 + 52, y - 34, x0 + 59, y - 8), fill=(214, 204, 184))  # the bell tower
        d.rectangle((x0 + 58, y - 34, x0 + 59, y - 8), fill=(178, 166, 150))
        poly(d, [(x0 + 50, y - 34), (x0 + 55, y - 43), (x0 + 61, y - 34)], (92, 98, 118))
        d.rectangle((x0 + 54, y - 31, x0 + 57, y - 27), fill=LAMP)
        d.rectangle((x0 - 6, y - 2, x0 + q + 4, y), fill=(150, 140, 128))


def light(d, x, y=WL, t=0):
    F.stone(d, x - 14, y + 1, 38, 10, (104, 108, 112))
    for j in range(5):
        d.rectangle((x, y - 29 + j * 4, x + 8, y - 26 + j * 4), fill=(238, 234, 224) if j % 2 else (200, 72, 60))
    d.rectangle((x + 1, y - 34, x + 7, y - 30), fill=LAMP)
    poly(d, [(x - 1, y - 34), (x + 4, y - 38), (x + 9, y - 34)], (84, 54, 52))


def palm(d, x, y, h, t):
    s = round(math.sin(t * TAU + x % SPAN))
    for k in range(h):
        d.line((x + k // 5, y - k, x + 1 + k // 5, y - k), fill=(146, 102, 64) if k % 3 else (112, 76, 50))
    tx, ty = x + h // 5, y - h
    for a, b in ((-8, 3), (-6, -2), (0, -4), (7, -2), (9, 3), (4, 5), (-3, 5)):
        d.line((tx, ty, tx + a * .6, ty + b * .4 - 1, tx + a + s, ty + b), fill=(70, 146, 74) if b > 0 else (112, 186, 86), width=2 if b < 4 else 1)


def galleon(d, x, y, hull, cloth, k=0):
    """A ship far off, going the other way."""
    poly(d, [(x, y - 7), (x + 5, y - 4), (x + 34, y - 4), (x + 38, y - 9), (x + 35, y), (x + 5, y)], hull)
    d.line((x + 2, y - 5, x + 36, y - 5), fill=(214, 170, 84))
    for m, h in ((9, 19), (19, 25), (29, 18)):
        d.line((x + m, y - 4, x + m, y - 5 - h), fill=INK)
        for j in (0, 1):
            y0, hh = y - 4 - h + j * (h // 2), h // 2 - 2
            poly(d, [(x + m - 4, y0), (x + m + 4, y0), (x + m + 3, y0 + hh), (x + m - 5 - k, y0 + hh)], sh(cloth, 1 - .1 * j))


def crane(d, x, y, t):
    """A dock crane, its load swinging."""
    c = (146, 98, 62)
    d.line((x, y, x + 6, y - 32), fill=c, width=2)
    d.line((x + 12, y, x + 6, y - 32), fill=sh(c, .75), width=2)
    d.line((x + 2, y - 26, x + 34, y - 36), fill=c, width=2)
    d.line((x + 6, y - 22, x + 24, y - 32), fill=sh(c, .75))
    s = round(2 * math.sin(t * TAU))
    d.line((x + 33, y - 35, x + 33 + s, y - 17), fill=ROPE)
    crate(d, x + 29 + s, y - 9, 8)


def crate(d, x, y, s=9, c=(188, 136, 84)):
    d.rectangle((x, y - s, x + s, y), fill=c)
    d.rectangle((x, y - s, x + s, y), outline=sh(c, .62))
    d.line((x + 1, y - s + 1, x + s - 1, y - 1), fill=sh(c, .72))
    d.line((x + 1, y - s, x + s - 1, y - s), fill=sh(c, 1.25))


def keg(d, x, y, w=9, h=11, c=(150, 98, 58)):
    d.rectangle((x + 1, y - h, x + w - 1, y), fill=c)
    d.rectangle((x, y - h + 2, x + w, y - 2), fill=c)
    d.line((x + 2, y - h + 1, x + 2, y - 1), fill=sh(c, 1.3))
    d.line((x + w - 1, y - h + 2, x + w - 1, y - 2), fill=sh(c, .7))
    for q in (y - h + 3, y - 3):
        d.line((x, q, x + w, q), fill=(86, 84, 90))


def coil(d, x, y, n=3, w=12):
    for k in range(n):
        d.ellipse((x + k // 2, y - 3 - k * 2, x + w - k // 2, y - k * 2), fill=ROPE if k % 2 else sh(ROPE, .8), outline=(136, 104, 66))


def moored(d, x, y, t, hull=(122, 80, 52), n=2):
    """A big ship lying at the quay: her hull, furled sails and shrouds."""
    b = round(.8 * math.sin(t * TAU + x))
    y += b
    poly(d, [(x, y - 17), (x + 22, y - 17), (x + 25, y - 11), (x + 92, y - 11), (x + 108, y - 16), (x + 98, y + 3), (x + 6, y + 3)], hull)
    d.line((x + 1, y - 15, x + 22, y - 15), fill=(222, 178, 88))
    d.line((x + 26, y - 9, x + 92, y - 9, x + 105, y - 13), fill=(222, 178, 88))
    d.line((x + 5, y - 4, x + 100, y - 4), fill=sh(hull, .78))
    for q in range(12, 94, 13):
        d.rectangle((x + q, y - 8, x + q + 2, y - 6), fill=sh(hull, .42))
    for q in (4, 11):
        d.rectangle((x + q, y - 13, x + q + 3, y - 10), fill=LAMP)
    d.line((x + 104, y - 15, x + 122, y - 24), fill=OAK, width=2)
    for m in (40, 74)[:n]:
        d.line((x + m, y - 11, x + m, 0), fill=OAK, width=2)
        for q in (-13, -8, 9, 14):
            d.line((x + m, 14, x + m + q, y - 11), fill=(96, 78, 66))
        for yy, w in ((y - 31, 17), (y - 21 - 1, 0)):
            if w:
                d.rectangle((x + m - w, yy, x + m + w, yy + 3), fill=PALE)
                d.line((x + m - w, yy + 3, x + m + w, yy + 3), fill=sh(PALE, .78))
                d.line((x + m - w - 2, yy - 1, x + m + w + 2, yy - 1), fill=OAK)
                for q in range(-w + 3, w, 7):
                    d.line((x + m + q, yy, x + m + q, yy + 3), fill=ROPE)


def tentacle(d, x, y, h, t, s=1):
    pts = [(x + s * (6 * math.sin(k / 5 + t * TAU) * (k / h) + k * k / h * .3), y - k) for k in range(h + 1)]
    for k, (a, b) in enumerate(pts):
        w = 3.4 * (1 - k / h) + .6
        d.line((a - w, b, a + w, b), fill=(122, 66, 112))
        d.point((a - w, b), fill=(170, 104, 150))
        if k % 4 == 1 and w > 1:
            d.point((a + s * w * .5, b), fill=(232, 176, 196))


# ---------------------------------------------------------------- the far shore of each

def far(sid, im, t):
    d, r = ImageDraw.Draw(im), random.Random(sid)
    c = SEAS[sid]["ridge"]
    if LAYER is None and sid not in ("sail_firmament", "sail_river_trade"):
        for x in range(W):  # a low coast far off
            u = x
            z = 3 + 4 * math.sin(u * TAU / 320 + len(sid)) + 2 * math.sin(u * TAU / 80)
            if z > 0:
                d.line((x, WL - z, x, WL), fill=c)
    if sid in QUAYS:
        town(d, [CX - 300, CX - 150, CX + 26, CX + 190], seed=len(sid))
        light(d, CX + (168 if sid != "dock_load_ship" else -20), t=t)
        for i in range(5):
            F.gull(d, CX - 190 + i * 88 + round(9 * math.sin(t * TAU + i)), 21 + i * 5 % 9, t)
    elif sid == "crew_ferry":
        town(d, X(-250, 90, k=.6), seed=7)
        for x in X(-30, 280, k=.6):
            F.wood(im, "tree_willow", (x - CX,), 28)
    elif sid == "crew_fishing_boat":
        for i, x in XI(-250, -90, 60, 210, k=.5):
            F.boat(d, x, WL + 1 + round(math.sin(t * TAU + i)), [(150, 70, 58), (76, 112, 132), (196, 152, 84)][i % 3], [(236, 226, 202), (200, 90, 72)][i % 2])
        for i in range(14 if LAYER is None else 0):
            F.gull(d, CX - 230 + i * 35 + round(9 * math.sin(t * TAU + i)), 20 + i * 7 % 14, t)
    elif sid in ("crew_merchant_ship", "sail_trade_route"):
        rows = ((-240, (112, 72, 50), (240, 230, 206)), (-60, (96, 52, 50), (226, 178, 120)), (130, (72, 82, 104), (232, 236, 240)))
        for x0, a, b in rows:
            for x in X(x0, k=1.1):
                galleon(d, x, WL + 1 + round(math.sin(t * TAU + x0)), a, b)
        if sid == "sail_trade_route":
            for x in X(20, k=.5):  # a white port city on its rock
                poly(d, [(x - 12, WL), (x + 4, WL - 12), (x + 78, WL - 14), (x + 96, WL)], (178, 160, 132))
                for q, w, h in ((4, 12, 10), (18, 10, 16), (30, 14, 11), (46, 9, 19), (57, 14, 12), (72, 9, 9)):
                    d.rectangle((x + q, WL - 10 - h, x + q + w, WL - 6), fill=(244, 236, 220))
                    d.line((x + q + w, WL - 10 - h, x + q + w, WL - 6), fill=(206, 194, 180))
                    d.pieslice((x + q, WL - 16 - h, x + q + w, WL - 4 - h), 180, 360, fill=(214, 158, 72) if q % 4 else (92, 150, 160))
                    d.rectangle((x + q + 4, WL - 7 - h, x + q + 5, WL - 4 - h), fill=LAMP)
    elif sid == "sail_coastal_run":
        for x0, w, h in ((-300, 120, 24), (-160, 70, 16), (-60, 130, 27), (110, 84, 18), (220, 100, 23)):  # white cliffs
            for x in X(x0, k=.7):
                poly(d, [(x, WL + 1), (x + 5, WL - h * .8), (x + w * .3, WL - h), (x + w * .8, WL - h * .85), (x + w - 6, WL - h * .4), (x + w, WL + 1)], (226, 216, 196))
                for q in range(8, w - 14, 9):
                    d.line((x + q, WL - h * .55 + q % 5, x + q - 2, WL), fill=(188, 178, 166))
                d.line((x + 4, WL - h * .8, x + w * .3, WL - h, x + w * .8, WL - h * .85, x + w - 8, WL - h * .45), fill=(112, 168, 78), width=3)
                for q in range(3, w - 4, 4):
                    d.line((x + q, WL, x + q + 2, WL), fill=(246, 252, 252))
        for x in X(-4, k=.7):
            house(d, x, WL - 25, 13, 7, (244, 236, 220), (110, 76, 70))
            house(d, x + 17, WL - 25, 11, 6, (206, 122, 96), (92, 98, 118))
        for x in X(196, k=.7):
            light(d, x, t=t)
        for i, x in XI(-200, 60, k=.9):
            F.gull(d, x, 22 + i * 3, t)
    elif sid == "sail_island_hop":
        for x0, w in ((-280, 84), (-120, 60), (10, 104), (190, 76)):
            for x in X(x0, k=.7):
                d.ellipse((x, WL - 5, x + w, WL + 5), fill=(250, 228, 170))
                d.ellipse((x + 8, WL - 10, x + w - 14, WL + 1), fill=(92, 158, 76))
                d.ellipse((x + 14, WL - 11, x + w - 30, WL - 4), fill=(126, 188, 88))
                for q, h in ((10, 15), (w * .45, 20), (w - 22, 13)):
                    palm(d, int(x + q), WL - 5, h, t)
                if w > 80:  # a beach hut
                    d.rectangle((x + w - 18, WL - 9, x + w - 6, WL - 2), fill=(176, 128, 80))
                    poly(d, [(x + w - 22, WL - 8), (x + w - 12, WL - 16), (x + w - 2, WL - 8)], (214, 180, 104))
                    d.rectangle((x + w - 13, WL - 7, x + w - 10, WL - 2), fill=LAMP)
        for x in X(-30, k=.4):  # a sleeping volcano
            poly(d, [(x - 90, WL - 4), (x - 60, WL - 24), (x - 50, WL - 24), (x - 24, WL - 4)], (122, 146, 160))
    elif sid == "sail_river_trade":
        for x in range(W if LAYER == .7 else 0):
            u = x
            d.line((x, WL - 9 - 2 * math.sin(u * TAU / 160), x, WL), fill=(104, 154, 78))
            d.line((x, WL - 2, x, WL), fill=(126, 92, 60))
        for x in X(*range(-310, 320, 40), k=.7):
            F.wood(im, "tree_oak", (x - CX,), 26, WL - 2)
        for x in X(-210, 60, k=.7):  # a mill, its wheel turning
            house(d, x, WL - 1, 24, 17, (206, 192, 168), (140, 74, 54))
            a0 = t * TAU / 2
            d.ellipse((x + 24, WL - 15, x + 39, WL), outline=(92, 62, 44))
            for k in range(8):
                a = a0 + k * TAU / 8
                d.line((x + 31, WL - 7, x + 31 + 8 * math.cos(a), WL - 7 + 8 * math.sin(a)), fill=(150, 104, 66))
        for x in X(-90, 200, k=.7):  # barges being loaded at a landing
            d.rectangle((x, WL - 5, x + 44, WL - 4), fill=(180, 134, 90))
            for q in (2, 20, 40):
                d.line((x + q, WL - 4, x + q, WL + 2), fill=OAK)
            for q in range(4):
                d.ellipse((x + 6 + q * 7, WL - 11, x + 13 + q * 7, WL - 5), fill=(150, 104, 66) if q % 2 else (186, 136, 86))
    elif sid == "sail_chart_waters":
        for x in X(-180, 140, k=.35):  # a land nobody has drawn yet
            poly(d, [(x - 60, WL), (x - 30, WL - 13), (x - 8, WL - 9), (x + 16, WL - 21), (x + 40, WL - 8), (x + 74, WL)], (148, 172, 192))
            poly(d, [(x + 16, WL - 21), (x + 40, WL - 8), (x + 74, WL), (x + 26, WL)], (128, 152, 178))
        for i, x in XI(-60, 20, k=.4):
            F.gull(d, x, 22 + i * 4, t)
    elif sid == "sail_far_isles":
        for x0, w, h in ((-300, 70, 26), (-215, 50, 32), (-130, 66, 21), (-20, 54, 35), (60, 74, 25), (170, 50, 33), (240, 70, 22)):  # jade pinnacles
            for x in X(x0, k=.6):
                h = min(h, 34)
                g = (92, 152, 128) if w > 60 else (112, 138, 172)
                poly(d, [(x, WL + 1), (x + w * .18, WL - h * .5), (x + w * .34, WL - h * .94), (x + w * .52, WL - h), (x + w * .72, WL - h * .55), (x + w, WL + 1)], g)
                poly(d, [(x + w * .52, WL - h), (x + w * .72, WL - h * .55), (x + w, WL + 1), (x + w * .6, WL + 1)], sh(g, .76))
                d.line((x + w * .2, WL - h * .5, x + w * .35, WL - h * .92), fill=sh(g, 1.3))
                if w > 60:  # a temple with lit lanterns, a fall beside it
                    bx, by = int(x + w * .3), int(WL - 3)
                    for j, ww in enumerate((20, 15, 10)):
                        y = by - j * 6
                        d.rectangle((bx - ww // 2 + 2, y - 4, bx + ww // 2 - 2, y), fill=(214, 92, 70))
                        poly(d, [(bx - ww // 2 - 2, y - 4), (bx - ww // 2 + 2, y - 6), (bx + ww // 2 - 2, y - 6), (bx + ww // 2 + 2, y - 4)], (62, 84, 100))
                        d.rectangle((bx - 1, y - 3, bx + 1, y - 1), fill=LAMP)
                    F.falls(d, int(x + w * .66), WL - 13, WL, 4, t, int(x0))
    elif sid == "sail_edge_of_map":
        for x in range(W if LAYER is None else 0):  # the storm's underside
            u = x
            z = 25 + 3.5 * math.sin(u * TAU / 128) + 2.5 * math.sin(u * TAU / 40 + 1) + 1.5 * math.sin(u * TAU / 16)
            d.line((x, 0, x, z), fill=(48, 50, 66))
            d.line((x, z - 5 + math.sin(u * TAU / 20), x, z), fill=(66, 68, 86))
            d.point((x, z), fill=(94, 96, 116))
        for x0, w, h in ((-290, 26, 20), (-120, 20, 14), (-96, 30, 24), (90, 24, 17), (240, 34, 22)):  # teeth of rock
            for x in X(x0, k=.8):
                poly(d, [(x, WL + 1), (x + w * .3, WL - h * .6), (x + w * .55, WL - h), (x + w * .7, WL - h * .4), (x + w, WL + 1)], (54, 58, 74))
                d.line((x + w * .3, WL - h * .6, x + w * .55, WL - h), fill=(108, 114, 136))
        if LAYER is None and t % .5 < .12:  # lightning
            x, y = CX + (-150 if t < .5 else 130), 26
            q = random.Random(t < .5)
            for _ in range(5):
                nx, ny = x + q.randint(-6, 7), y + 3
                d.line((x, y, nx, ny), fill=(255, 250, 214), width=2)
                x, y = nx, ny
    elif sid == "sail_firmament" and LAYER is None:
        r = random.Random(8)
        for _ in range(150):  # stars painted on the dome
            x, y = r.randrange(W), r.randint(2, WL - 2)
            if math.sin(TAU * (t + r.random())) > -.6:
                d.point((x, y), fill=r.choice([(255, 255, 250), (178, 208, 255), (255, 226, 178)]))
                if r.random() < .16:
                    d.line((x - 1, y, x + 1, y), fill=(226, 238, 255))
                    d.line((x, y - 1, x, y + 1), fill=(226, 238, 255))
        for q in range(-3, 4):  # the dome's brass ribs meeting the sea
            x = CX + q * 92
            pts = [(x + 26 * (k / 12) ** 2 * (1 if q > 0 else -1 if q < 0 else 0), k * 3.2) for k in range(13)]
            d.line(pts, fill=(150, 122, 74), width=2)
            for k in (5, 7, 9):
                d.point(pts[k], fill=(255, 226, 150))
        for y in (22, 30):
            d.line((0, y, W, y), fill=(94, 84, 88))
        x = CX + 118  # the crack your bow made last time, daylight leaking in
        cr = [(x, WL), (x - 5, 31), (x + 2, 27), (x - 4, 22), (x + 3, 17)]
        d.line(cr, fill=(158, 226, 255), width=4)
        d.line(cr, fill=(250, 255, 255), width=2)
        for a, b in (((x - 5, 31), (x - 16, 27)), ((x + 2, 27), (x + 13, 23)), ((x + 13, 23), (x + 17, 26)), ((x - 4, 22), (x - 13, 19))):
            d.line(a + b, fill=(214, 244, 255))
        for q in range(0, W, 23):  # floes at the rim
            poly(d, [(q, WL + 1), (q + 4, WL - 3 - q % 4), (q + 13, WL - 4 - q % 3), (q + 19, WL + 1)], (196, 216, 246))


# ---------------------------------------------------------------- what's on the water, and the deck or quay's fixtures

def on(sid, im, t):
    d = ImageDraw.Draw(im)
    bob = lambda i: round(math.sin(t * TAU + i))
    if sid in QUAYS + DECKS:
        if LAYER is None:
            (quay if sid in QUAYS else deck)(sid, d, t)
    elif sid == "sail_coastal_run":
        for x in X(-120, 190, k=1.3):
            F.stone(d, x, 46, 22, 9, (112, 116, 118))
            d.line((x - 4, 46, x + 27, 46), fill=(240, 250, 252))
    elif sid == "sail_island_hop":
        for i, x in XI(-210, -188, 90, 112, k=.9):  # dolphins
            u = (t * 2 + i * .22) % 1 * 1.7
            if u < 1:
                y, s = 47 - 11 * math.sin(math.pi * u), math.cos(math.pi * u)
                q = x + 20 * u
                d.line((q - 6, y + 4 * s, q, y - 1, q + 6, y - 4 * s), fill=(96, 128, 160), width=4)
                d.line((q - 5, y + 4 * s + 2, q + 5, y - 3 * s + 2), fill=(222, 234, 240))
                d.line((q, y - 3, q - 2, y - 5), fill=(74, 102, 134), width=2)
                F.ring(d, x + (0 if u < .5 else 20), 48, 4 + u * 5)
    elif sid == "sail_river_trade":
        for x in X(-260, -40, 130, k=1.4):
            F.reeds(d, x, 46, 9, t, 12)
        for x in X(-150, 230, k=1.2):
            F.duck(d, x, 46 + bob(x))
            F.duck(d, x + 13, 48 + bob(x + 1))
    elif sid == "sail_chart_waters":
        for x in X(-60, 200, k=1.2):  # marker buoys
            y = 48 + bob(x)
            poly(d, [(x, y), (x + 4, y - 13), (x + 8, y)], (214, 84, 62))
            d.line((x + 2, y - 5, x + 6, y - 5), fill=(250, 244, 230), width=2)
            d.rectangle((x + 3, y - 16, x + 5, y - 14), fill=LAMP)
        for x in X(-200, k=.9):  # a whale going by
            k = max(0, math.sin(TAU * t))
            d.pieslice((x, 45 - 7 * k, x + 46, 45 + 7 * k + 1), 180, 360, fill=(58, 78, 108))
            d.line((x - 4, 45, x + 50, 45), fill=(226, 240, 246))
            if k > .6:
                for q in (-4, -2, 0, 2, 4):
                    d.line((x + 34, 38, x + 34 + q, 30 + abs(q)), fill=(236, 248, 252))
    elif sid == "sail_trade_route":
        for x in X(-190, 110, k=1.3):
            y = 49 + bob(x)
            d.rectangle((x, y - 6, x + 7, y), fill=(196, 62, 58))
            d.line((x, y - 3, x + 7, y - 3), fill=(250, 244, 230))
            d.line((x + 3, y - 6, x + 3, y - 12), fill=INK)
            d.rectangle((x + 2, y - 14, x + 5, y - 11), fill=LAMP)
    elif sid == "sail_far_isles":
        for i, x in XI(-240, -200, -90, 40, 150, 180, k=1.1):  # paper lanterns adrift
            y = 44 + i * 5 % 9 + bob(i)
            d.rectangle((x, y - 4, x + 4, y - 1), fill=LAMP)
            d.line((x - 1, y, x + 5, y), fill=(176, 74, 62))
    elif sid == "sail_edge_of_map":
        for x, h, s in ((CX - 176, 25, 1), (CX - 158, 16, -1), (CX + 176, 22, -1)) if LAYER is None else ():
            tentacle(d, x, 50, h, t, s)
            d.line((x - 7, 50, x + 7, 50), fill=(210, 226, 232))
    elif sid == "sail_firmament":
        for i, x in XI(-230, -70, 160, k=1.2):
            y = 46 + i * 3 + bob(i)
            poly(d, [(x, y), (x + 5, y - 6), (x + 16, y - 8), (x + 24, y)], (208, 226, 250))
            d.line((x + 5, y - 6, x + 16, y - 8), fill=(246, 252, 255))


def lamp_post(d, x, y, h=26):
    d.rectangle((x, y - h, x + 1, y), fill=(66, 56, 60))
    d.rectangle((x - 2, y - h - 6, x + 3, y - h), fill=LAMP)
    d.line((x - 3, y - h - 7, x + 4, y - h - 7), fill=(66, 56, 60))


def quay(q, d, t):
    """The harbour's front: each chore at its own corner."""
    if q == "dock_scrub_deck":  # aboard her at the quay: the rail, a mast and its shrouds
        rail(d, (150, 100, 64))
        for x in (CX - 128, CX + 146):
            mast(d, x, t, furled=True)
        for x in (CX - 190, CX + 96):
            keg(d, x, 57)
            keg(d, x + 11, 57)
        return
    if q == "dock_tar_hull":  # the slip: a new ship in her ribs, and the sheds
        x = CX - 204
        d.line((x + 6, 52, x + 104, 52), fill=OAK, width=3)
        for k in range(8):
            a = x + 12 + k * 13
            d.line((a, 52, a - 3, 36, a - 2, 22 + abs(k - 3)), fill=(196, 146, 92), width=3)
            d.line((a + 1, 52, a - 1, 36, a, 23 + abs(k - 3)), fill=(140, 98, 62))
        for y in (44, 34):
            d.line((x + 8, y, x + 106, y - 1), fill=(214, 164, 106), width=2)
        for a in (x + 2, x + 112):
            d.line((a, 57, a, 19), fill=(120, 86, 58), width=2)
        d.line((x + 2, 29, x + 112, 29), fill=(160, 116, 76), width=2)
        house(d, CX + 118, 56, 44, 24, (146, 104, 72), (92, 74, 74))
        for k in range(4):
            d.line((CX + 170, 56 - k * 3, CX + 206, 56 - k * 3), fill=(206, 156, 100) if k % 2 else (178, 130, 82), width=2)
    elif q == "dock_load_ship":
        moored(d, CX + 66, 53, t, (104, 66, 52))
        crane(d, CX - 150, 57, t)
        for x, y in ((-200, 57), (-189, 57), (-194, 47), (-100, 57)):
            crate(d, CX + x, y, 10)
    elif q == "dock_coil_rope":
        moored(d, CX - 214, 53, t, (92, 74, 92))
        for x in (CX + 112, CX + 146):  # nets drying on their poles
            d.line((x, 57, x, 27), fill=OAK, width=2)
        for k in range(0, 34, 4):
            z = 4 * math.sin(k / 34 * math.pi) + .8 * math.sin(t * TAU + k / 6)
            d.line((CX + 112 + k, 28 + z, CX + 112 + k, 48 + z / 2), fill=(176, 158, 124))
            d.line((CX + 112, 30 + k // 2, CX + 146, 30 + k // 2 + round(z / 3)), fill=(176, 158, 124))
        for x in (CX - 84, CX + 172, CX + 188):
            coil(d, x, 57, 4)
    else:  # the kegs: outside the alehouse
        x = CX - 196
        d.rectangle((x, 24, x + 86, 57), fill=(222, 202, 166))
        for a in (x, x + 28, x + 57, x + 85):
            d.rectangle((a, 24, a + 2, 57), fill=OAK)
        d.rectangle((x, 38, x + 86, 39), fill=OAK)
        poly(d, [(x - 5, 25), (x + 6, 12), (x + 80, 12), (x + 92, 25)], (166, 80, 58))
        for y in range(14, 25, 3):
            d.line((x + 2, y, x + 84, y), fill=(190, 100, 72))
        for a in (x + 8, x + 64):
            d.rectangle((a, 42, a + 12, 50), fill=LAMP)
            d.line((a + 6, 42, a + 6, 50), fill=OAK)
        d.rectangle((x + 36, 42, x + 48, 57), fill=(92, 56, 42))
        d.line((x + 90, 28, x + 104, 28), fill=INK)
        s = round(math.sin(t * TAU))
        d.rectangle((x + 93 + s, 30, x + 103 + s, 38), fill=(88, 126, 92), outline=(222, 178, 88))
        d.rectangle((x + 96 + s, 32, x + 99 + s, 36), fill=(250, 226, 150))
        for k in range(4):  # a dray with kegs
            keg(d, CX + 112 + k * 12, 52)
        for k in range(3):
            keg(d, CX + 118 + k * 12, 41)
        d.rectangle((CX + 108, 53, CX + 164, 54), fill=OAK)
        for a in (CX + 116, CX + 148):
            d.ellipse((a, 51, a + 8, 59), fill=(80, 58, 48), outline=(170, 124, 80))
    for x in (CX - 104, CX + 96):
        lamp_post(d, x, 57)
    for x in (CX - 60, CX + 62, CX - 260, CX + 250):  # bollards
        d.rectangle((x, 52, x + 4, 57), fill=(72, 68, 78))
        d.rectangle((x - 1, 51, x + 5, 52), fill=(112, 108, 118))


def rail(d, c, y=45, gap=()):
    for x in range(2, W, 9):
        d.rectangle((x, y + 2, x + 2, 57), fill=sh(c, .84))
        d.line((x, y + 2, x, 57), fill=sh(c, 1.1))
        d.line((x - 1, y + 7, x + 3, y + 7), fill=sh(c, .7))
    d.rectangle((0, y, W, y + 2), fill=c)
    d.line((0, y, W, y), fill=sh(c, 1.35))


def mast(d, x, t, furled=False, cloth=PALE, w=26, full=1.0):
    d.rectangle((x - 2, 0, x + 1, 57), fill=OAK)
    d.line((x - 2, 0, x - 2, 57), fill=sh(OAK, 1.4))
    for s in (-1, 1):
        for q in (22, 30):
            d.line((x, 10, x + s * q, 46), fill=(104, 84, 70))
        for y in range(24, 46, 5):
            k = (y - 10) / 36
            d.line((x + s * 22 * k, y, x + s * 30 * k, y), fill=(140, 114, 88))
    if furled:
        d.rectangle((x - w, 21, x + w, 24), fill=cloth)
        d.line((x - w, 24, x + w, 24), fill=sh(cloth, .76))
        for q in range(-w + 4, w, 8):
            d.line((x + q, 21, x + q, 24), fill=ROPE)
        d.line((x - w - 2, 20, x + w + 2, 20), fill=OAK)
    else:
        b = 1.5 * math.sin(t * TAU + x)
        poly(d, [(x - w, 18), (x + w, 18), (x + w + 5 + b, 28), (x + w - 1, 37), (x - w - 1, 37), (x - w + 5 + b, 28)], cloth)
        for q in range(-w + 9, w, 12):
            d.line((x + q, 18, x + q + 5 + b, 28, x + q - 1, 37), fill=sh(cloth, .88))
        d.line((x - w - 2, 17, x + w + 2, 17), fill=OAK, width=2)
    d.rectangle((x - 3, 41, x + 2, 43), fill=ROPE)


def deck(sid, d, t):
    """Aboard someone else's boat, the sea going by beyond the rail."""
    if sid == "crew_ferry":
        rail(d, (232, 226, 212))
        for x in range(CX - 230, CX + 236, 10):  # the striped awning
            z = 21 + round(.8 * math.sin(t * TAU + x / 12))
            d.rectangle((x, 0, x + 4, z), fill=(204, 72, 64))
            d.rectangle((x + 5, 0, x + 9, z), fill=(246, 238, 222))
            d.pieslice((x, z - 2, x + 4, z + 2), 0, 180, fill=(204, 72, 64))
            d.pieslice((x + 5, z - 2, x + 9, z + 2), 0, 180, fill=(246, 238, 222))
        for x in (CX - 196, CX - 88, CX + 88, CX + 196):
            d.rectangle((x, 21, x + 2, 57), fill=(150, 104, 68))
        for i, x in enumerate((CX - 178, CX - 160, CX - 128, CX + 104, CX + 122, CX + 168)):  # passengers on the benches
            c = [(92, 128, 84), (170, 98, 70), (96, 104, 160), (200, 160, 90), (150, 84, 120), (84, 132, 140)][i]
            b = round(.6 * math.sin(t * TAU + i * 2))
            d.rectangle((x, 42 + b, x + 8, 53), fill=c)
            d.line((x + 8, 42 + b, x + 8, 53), fill=sh(c, .7))
            d.rectangle((x + 1, 35 + b, x + 7, 41 + b), fill=(226, 184, 144))
            d.rectangle((x, 33 + b, x + 8, 36 + b), fill=[(92, 62, 48), (222, 190, 110), (60, 48, 52)][i % 3])
            d.point((x + (6 if i % 2 else 2), 38 + b), fill=INK)
        for x in (CX - 184, CX + 98):
            d.rectangle((x, 52, x + 82, 54), fill=(176, 126, 80))
            for q in (4, 76):
                d.rectangle((x + q, 54, x + q + 2, 58), fill=OAK)
        for x in (CX - 60, CX + 58):  # lifebelts
            d.ellipse((x, 46, x + 10, 56), fill=(246, 240, 228), outline=(204, 72, 64))
            d.ellipse((x + 3, 49, x + 7, 53), fill=(60, 110, 130))
    elif sid == "crew_fishing_boat":
        rail(d, (112, 138, 142))
        mast(d, CX - 120, t, cloth=(196, 108, 78), w=30)
        d.rectangle((CX + 126, 27, CX + 170, 57), fill=(226, 220, 204))  # the wheelhouse
        d.rectangle((CX + 120, 23, CX + 176, 27), fill=(176, 72, 60))
        for x in (CX + 131, CX + 145, CX + 158):
            d.rectangle((x, 32, x + 8, 41), fill=LAMP)
        d.rectangle((CX + 158, 44, CX + 166, 57), fill=(120, 80, 58))
        for x in (CX - 196, CX - 180, CX + 98):  # boxes of ice and fish
            d.rectangle((x, 50, x + 14, 57), fill=(176, 132, 84))
            for q in range(4):
                F_c = (150, 184, 200) if q % 2 else (220, 232, 236)
                d.ellipse((x + q * 3, 47 - q % 2, x + 5 + q * 3, 51), fill=F_c)
            d.line((x, 50, x + 14, 50), fill=(216, 170, 112))
        for i, x in enumerate((CX - 70, CX + 74, CX - 160)):  # gulls on the rail
            d.ellipse((x, 40, x + 7, 44), fill=(246, 246, 242))
            d.rectangle((x + 5, 38 - bob_(t, i), x + 7, 41), fill=(246, 246, 242))
            d.point((x + 8, 39 - bob_(t, i)), fill=(240, 176, 64))
            d.line((x - 2, 42, x + 3, 42), fill=(150, 162, 172))
    else:
        rail(d, (150, 100, 64))
        mast(d, CX - 124, t, w=34)
        mast(d, CX + 132, t, w=34)
        for x, y in ((-206, 57), (-194, 57), (-200, 46), (184, 57), (196, 57)):
            crate(d, CX + x, y, 11)
        for x in (CX - 90, CX + 82):  # a gun, bowsed up
            d.rectangle((x, 51, x + 16, 54), fill=(70, 72, 84))
            d.line((x, 51, x + 16, 51), fill=(124, 128, 142))
            d.ellipse((x + 2, 53, x + 7, 58), fill=OAK)
            d.ellipse((x + 9, 53, x + 14, 58), fill=OAK)
        for x in (CX - 64, CX + 168):
            coil(d, x, 57, 3)


def bob_(t, i):
    return int(math.sin(t * TAU * 2 + i * 2) > .4)


@functools.lru_cache(None)
def bank(sid):
    """The quay's flags or the deck underfoot; at sea the water runs on under the boats."""
    im = Image.new("RGBA", (W, H))
    if sid not in QUAYS + DECKS:
        return im
    d = ImageDraw.Draw(im)
    r = random.Random(3)
    if sid in QUAYS and sid != "dock_scrub_deck":  # the quay's flags
        d.rectangle((0, 57, W, H), fill=(158, 148, 138))
        for j, y in enumerate((58, 62, 67)):
            d.line((0, y + 4, W, y + 4), fill=(116, 108, 106))
            for x in range(-j * 9, W, 21):
                d.line((x, y, x, y + 4), fill=(116, 108, 106))
                d.rectangle((x + 2, y + 1, x + 17, y + 2), fill=sh((158, 148, 138), r.uniform(.95, 1.1)))
        d.line((0, 57, W, 57), fill=(206, 194, 176))
    else:
        c = {"crew_ferry": (206, 170, 120), "crew_fishing_boat": (156, 128, 100), "crew_merchant_ship": (184, 134, 84)}.get(sid, (190, 142, 92))
        for j, y in enumerate((57, 61, 65, 69)):
            d.rectangle((0, y, W, y + 3), fill=sh(c, 1 - j * .05))
            d.line((0, y, W, y), fill=sh(c, 1.16))
            d.line((0, y + 3, W, y + 3), fill=sh(c, .66))
            for x in range(j * 17 % 40, W, 46):
                d.line((x, y, x, y + 3), fill=sh(c, .6))
                d.point([(x + 2, y + 1), (x - 2, y + 1)], fill=sh(c, .5))
    return im


# ---------------------------------------------------------------- the light, and the loops

FRAMES, FPS, BOTTOM = 24, 6, 66  # 4 s, LivingLooks' clock; the bar shows none of the rows below
RAIN_W, RAIN_N = 160, 12


def _drawn(fn, sid, t, layer):
    global LAYER
    LAYER = layer
    im = Image.new("RGBA", (W, H))
    try:
        fn(sid, im, t)
    finally:
        LAYER = None
    return np.asarray(im)


def _speeds(fn, sid):
    """What slides past in far() or on(), by how fast."""
    del SPEEDS[:]
    _drawn(fn, sid, 0, None)
    return list(SPEEDS)


def _haze(sid, look):
    """(colour, strength per px) of the mist at the horizon; it repeats with the tiles."""
    s = SEAS[sid]
    mist = s["mist"] + (.16 if look == "dawn" else 0)
    fog = np.array((216, 228, 232)) * np.array(fs.LOOKS[look][1]) * np.array(s["sky"])
    return fog, (np.clip(1 - np.abs(fs.YY - WL + 3) / 13, 0, 1) * mist * (.78 + .22 * F.sn(fs.XX * TAU * 4 / SPAN)))[..., None]


def _mirror(s, t):
    """Where each px of the water finds what it mirrors, and how clearly (F.frame's, but it repeats with the tiles)."""
    YY, XX, edge = fs.YY, fs.XX, 72 if s["bank"] != "plank" else 57
    dep = np.clip((YY - WL) / (edge - WL), 0, 1)
    wave = F.sn(YY * 1.9 - TAU * t * 2 + F.sn(XX * TAU * 5 / SPAN) * 2) * (.4 + dep * 3.4) * s["chop"]
    sy = np.clip(WL - 1 - (YY - WL) * 1.45 + F.sn(XX * TAU * 14 / SPAN + YY + TAU * t) * s["chop"], 0, WL - 1).astype(int)
    return sy, np.clip(XX + np.floor(wave + .5), 0, W - 1).astype(int), dep, wave


@functools.lru_cache(None)
def _ripples(sid):
    """Where the ripples' crests, the glints and the shadows under the surface are."""
    s, r, near = SEAS[sid], random.Random(sid + "w"), 72 if SEAS[sid]["bank"] != "plank" else 57
    crests = []
    for _ in range(int(200 + 260 * s["chop"])):
        y = WL + 1 + int((near - WL) * r.random() ** 1.1)
        crests.append((min(H - 1, y), 2 + (y - WL) // 4 + r.randint(0, 3), r.random(), r.randrange(W)))
    glints = [(r.randrange(W), r.randint(WL + 2, near - 1), r.random()) for _ in range(90)] if s["glint"] != (255, 255, 255) else []
    n, size = {0: (0, 0), 1: (12, 3), 2: (16, 9)}[s["shadow"]]
    return crests, glints, [(r.randrange(W), r.randint(WL + 6, near - 3), r.random(), size) for _ in range(n)]


def _water(sid, look, t, scene):
    """The sea under what stands still above it (scene)."""
    s, YY, XX = SEAS[sid], fs.YY, fs.XX
    _, amb, (ox, sc, _), _ = fs.LOOKS[look]
    amb, sc = np.array(amb), np.array(sc)
    sy, sx, dep, wave = _mirror(s, t)
    top, deep = np.array(s["top"]), np.array(s["deep"])
    own = (top + (deep - top) * dep[..., None]) * (amb * .85 + sc * .13) * s["dim"]
    water = own + (scene[sy, sx] - own) * (s["mirror"] * (1 - dep * .55))[..., None]
    crests, glints, fish = _ripples(sid)
    crest = np.zeros((H, W))
    for y, ln, ph, x in crests:
        u = (t + ph) % 1
        x, ln = int(x + 24 * s["flow"] * u) % W, ln * (2 if s["flow"] else 1)
        crest[y, x:x + ln] = np.maximum(crest[y, x:x + ln], math.sin(math.pi * u) * (.3 + .3 * s["chop"]))
    white = np.array(F.WHITE[look])
    path = np.clip(1 - np.abs(XX - ox + wave) / (5 + np.clip(YY - WL, 0, H) * .9), 0, 1) * (F.sn(YY * 2.4 + F.sn(XX * 1.3 + TAU * t * 2) * 1.6) > .15)
    water = water + (white - water) * np.clip(crest + path * (.5 if s["dim"] == 1 else .25), 0, .85)[..., None]
    for x, y, ph in glints:
        if math.sin(TAU * (t + ph)) > .5:
            water[y, x] = s["glint"]
    for x, y, ph, ln in fish:
        q, hh = x + 22 * math.sin(TAU * (t + ph)), 1.2 + ln * .13
        x0, x1, y0, y1 = max(0, int(q) - ln - 1), int(q) + ln + 2, y - 3, y + 4
        k = 1 - (XX[y0:y1, x0:x1] - q) * (XX[y0:y1, x0:x1] - q) / (ln * ln) - (YY[y0:y1, x0:x1] - y) * (YY[y0:y1, x0:x1] - y) / (hh * hh) > .15
        water[y0:y1, x0:x1][k] *= .72
    water[WL] = water[WL] + (white - water[WL]) * .35
    out = np.dstack([fs._dither(water), np.full((H, W), 255, np.uint8)])
    out[:WL] = 0
    return out


def _lit(px, look, dim):
    """A drawn layer in the look's light."""
    out = np.dstack([fs._dither(F.over(np.zeros((H, W, 3)), px, look, dim)), px[..., 3]])
    out[px[..., 3] == 0] = 0
    return out


def layers(sid, look):
    """The place from back to front: (name, its slide speed or None, how it looks at t (0-1 round its loop))."""
    s = SEAS[sid]
    fog, haze = _haze(sid, look)
    amb = np.array(fs.LOOKS[look][1])
    sky = fs._sky(look).astype(np.float64) * np.array(s["sky"])

    def shore(t, k):
        px = _drawn(far, sid, t, k)
        lit = F.over(np.zeros((H, W, 3)), px, look, s["dim"])
        return lit + (fog - lit) * haze, px[..., 3]

    @functools.lru_cache(None)
    def still(t):
        lit, a = shore(t, None)
        return np.where(a[..., None] > 0, lit, sky + (fog - sky) * haze), a

    def back(t):
        lit, a = still(t)
        out = np.dstack([fs._dither(lit), a])
        out[a == 0] = tuple(int(c * v) for c, v in zip(VEIL[sid][0], amb)) + (VEIL[sid][1],) if sid in VEIL else 0
        out[WL:] = 0
        return out

    def slide(t, k):
        lit, a = shore(t, k)
        out = np.dstack([fs._dither(lit), a])
        out[a == 0] = 0
        out[WL:] = 0
        return out

    def reflection(t, k):
        lit, a = shore(t, k)
        sy, sx, dep, _ = _mirror(s, t)
        out = np.dstack([fs._dither(lit[sy, sx]), np.floor(a[sy, sx] * (s["mirror"] * (1 - dep * .55))).astype(np.uint8)])
        out[:WL] = 0
        return out

    def front(t):
        out = _lit(_drawn(on, sid, t, None), look, s["dim"] if s["dim"] == 1 else .95)
        near = _lit(np.asarray(bank(sid)), look, .92)
        out[near[..., 3] > 0] = near[near[..., 3] > 0]
        return out
    ks = _speeds(far, sid)
    return ([("back", None, back)] + [("shore%d" % i, k, functools.partial(slide, k=k)) for i, k in enumerate(ks)]
            + [("water", None, lambda t: _water(sid, look, t, still(t)[0]))]
            + [("mirror%d" % i, k, functools.partial(reflection, k=k)) for i, k in enumerate(ks)]
            + [("float%d" % i, k, lambda t, k=k: _lit(_drawn(on, sid, t, k), look, s["dim"] if s["dim"] == 1 else .95)) for i, k in enumerate(_speeds(on, sid))]
            + [("front", None, front)])


def rain(look):
    """A tile of driving rain."""
    r, out, amb = random.Random(5), [], fs.LOOKS[look][1]
    drops = [(r.randrange(RAIN_W), r.randrange(56), r.randint(1, 2)) for _ in range(30)]
    for i in range(RAIN_N):
        im = Image.new("RGBA", (RAIN_W, 56))
        d = ImageDraw.Draw(im)
        for x, y, v in drops:
            y = (y + i * 56 * v // RAIN_N) % 56
            x = (x - i * 24 * v // RAIN_N) % RAIN_W
            d.line((x, y, x - 2, y + 5), fill=tuple(int(c * a) for c, a in zip((136, 156, 176), amb)) + (190,))
        out.append(im)
    return out


def fx(ids):
    """Spec name -> its BackdropFx loops, as farm_strip.fx(), for these ids (backdrops.py draws one per job)."""
    from .farm_chores import _boxes
    out = {}
    for sid in ids:
        for look in fs.LOOKS:
            name, loops = "farmstrip_%s_%s" % (sid, look), []
            for part, k, draw in layers(sid, look):
                fr = np.stack([draw(i / FRAMES)[:BOTTOM] for i in range(FRAMES)])
                x0 = 0
                if k is not None:
                    fr, x0 = fr[:, :, CUT:CUT + SPAN], CUT
                if not fr[..., 3].any():
                    continue
                moving = (fr != fr[0]).any(axis=(0, 3))
                fixed = fr[0].copy()
                pic = lambda a: Image.fromarray(a.copy(), "RGBA")
                for i, (a, b, c, d) in enumerate(_boxes(moving) if moving.any() else []):
                    loops.append(("%s_%s_%d" % (name, part, i), x0 + a, b, FPS, [pic(f[b:d, a:c]) for f in fr], k))
                    fixed[b:d, a:c] = 0  # only the loops draw where it moves
                ys, xs = np.flatnonzero(fixed[..., 3].any(axis=1)), np.flatnonzero(fixed[..., 3].any(axis=0))
                if len(ys):
                    loops.append(("%s_%s" % (name, part), x0 + int(xs[0]), int(ys[0]), FPS, [pic(fixed[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1])], k))
            if sid == "sail_edge_of_map":
                loops += [(name + "_rain", x, 10, RAIN_N, rain(look), None) for x in range(0, W, RAIN_W)]
            out["farmstrip_%s_living_%s" % (sid, look)] = {"scene_w": W, "scene_h": H, "loops": loops}
    return out
