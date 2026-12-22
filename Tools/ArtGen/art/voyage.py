"""Sailing's backdrop (mockups/sailing-voyage): a zoomed-out view of the vessel you're working. Idle it is moored at the
harbour pier; start a voyage and it casts off and heads out, the harbour fades into that voyage's open sea and it keeps
sailing. SailingBackdrop.cs builds the scene from the layers drawn here (Art/Voyage), each at the four looks of the day
(DayLight.cs: night, dawn, day, dusk; it blends the two the hour falls between):
  sky_<look>, sky_storm_<look>      the sky with clouds (stars at night); the sun and moon are DayNight's discs
  harbour_<look>                    the far shore, town, lighthouse and still water (transparent sky)
  pier_<look>                       the pier in front of the moored vessel, its lamps lit after dark
  sea_<scenery>_<look>              each voyage's far horizon over open water (transparent sky)
  crests                            the swell's crests, seamless left-right (scrolled, tinted for the hour)
  vessel_<kind>_<0..3>              each vessel, sails furled (0) to full (3)
  lights_<kind>                     its lanterns and windows lit (faded in after dark)
  wake_<kind>_<0..2>                the wake and bow wave under way (cycled)
  vignette                          the darkened edges (backdrop_kit.finish's shade)
  beam                              the lighthouse's beam, pointing left from the middle (swept round the lamp after dark)
  gull_<0..1>                       a gull, wings up and down (they drift over by day)
  quay, chore_<node>_<f>            the busy quay and a deckhand at each dock chore (art/dock_quay.py)
Plus Art/Backdrops/sailing (the harbour by day, as a still), Art/BackdropBlur/sailing (its blur) and
Art/BackdropBlur/sailing_<scenery> (each open sea by day) for the frosted cards. Keep the sizes in step with
SailingBackdrop.cs."""

import math
import os
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from .backdrop_kit import FEATHER, H, W
from .core import ART, hexc

LOOKS = ["night", "dawn", "day", "dusk"]  # DayLight.Night .. Dusk
SKY = {  # DayLight.Sky: top to horizon
    "night": ["#0c1020", "#10152a", "#151b33", "#1b223c"],
    "dawn": ["#3b3f78", "#7a5c92", "#d0848a", "#f2b27a"],
    "day": ["#4f86c6", "#6a9fd6", "#8fbbe2", "#bcd8ec"],
    "dusk": ["#2a2858", "#6b3a6e", "#c25a5a", "#f09050"],
}
TINT = {"night": (0.5, 0.55, 0.72), "dawn": (0.95, 0.82, 0.8), "day": (1, 1, 1), "dusk": (1, 0.76, 0.64)}  # DayLight.Tint
REFLECT = {"night": 0.05, "dawn": 0.3, "day": 0.12, "dusk": 0.3}
LAMPS = {"night": 1.0, "dawn": 0.35, "day": 0.0, "dusk": 0.6}  # lamps baked into the scene (SailingBackdrop.Lamps)
HZ = 82  # the horizon row (SailingBackdrop.Horizon)

# Vessel sprites: size, the waterline's centre (SailingBackdrop.VesselW/H, VesselCx/Wl).
LW, LH, CX, WL = 180, 120, 90, 100
KINDS = ["ferry", "fishing", "merchant", "skiff", "ship"]
SAILS = 4  # frames from furled to full
HALF = {"ship": 64, "merchant": 52, "fishing": 40, "skiff": 26, "ferry": 50}  # half the hull's length
# Each voyage's far horizon and sea colours (SailingBackdrop.Voyages names one per node).
SCENERY = {
    "harbour": ("#2a6390", "#173e5e"), "fishing": ("#3a5a6a", "#22404e"), "lane": ("#2a6390", "#173e5e"),
    "coastal": ("#2f6a92", "#1c4a6a"), "island": ("#2a9aa8", "#16606e"), "river": ("#3a6a62", "#223e3a"),
    "isles": ("#2f8a98", "#185660"), "edge": ("#1f3a52", "#0f2032"),
}
STORMY = {"edge"}

HULL, HULL_D, TRIM, CLOTH, CLOTH_D = hexc("#7a5130"), hexc("#4e321c"), hexc("#c9a13a"), hexc("#efe8da"), hexc("#c8bea8")
MAST, ROPE, PENNANT, RED = hexc("#3a2614"), hexc("#5a4632"), hexc("#3f8fa8"), hexc("#c2384a")
LAMP = (255, 210, 120)


def lerp(a, b, t):
    return a + (b - a) * t


def lerpc(a, b, t):
    return tuple(int(round(lerp(a[i], b[i], t))) for i in range(len(a)))


def sky_at(look, f):
    """The look's sky colour at f (0 the top, 1 the horizon)."""
    f = max(0.0, min(1.0, f)) * 3
    i = min(2, int(f))
    return lerpc(hexc(SKY[look][i])[:3], hexc(SKY[look][i + 1])[:3], f - i)


def tinted(layer, tint):
    r, g, b, a = layer.split()
    return Image.merge("RGBA", (r.point(lambda v: int(v * tint[0])), g.point(lambda v: int(v * tint[1])),
                                b.point(lambda v: int(v * tint[2])), a))


def glow(img, cx, cy, rgb, r, a=1.0):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k, al in ((1.0, 14), (0.6, 24), (0.3, 40)):
        rr = r * k
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=tuple(rgb) + (int(al * a),))
    img.alpha_composite(layer)


def over(img, draw):
    """Draws see-through colours over img (ImageDraw on RGBA replaces pixels instead of blending)."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw(ImageDraw.Draw(layer))
    img.alpha_composite(layer)


def grade(img):
    """As backdrop_kit.finish's colour pass for a scene drawn at these brightnesses (no vignette: its own layer)."""
    return ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.05)).enhance(1.25)


def feather(img):
    """backdrop_kit.finish's edges: fade out so the scene melts into the panel."""
    px = img.load()
    for y in range(H):
        for x in range(W):
            e = min(x, y, W - 1 - x, H - 1 - y) / FEATHER
            if e < 1:
                e = e * e * (3 - 2 * e)
                c = px[x, y]
                px[x, y] = (c[0], c[1], c[2], int(c[3] * e))
    return img


def vignette():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    for y in range(H):
        for x in range(W):
            dx, dy = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
            t = max(0.0, min(1.0, ((dx * dx + dy * dy) ** 0.5 - 0.55) / 0.85))
            px[x, y] = (10, 8, 6, int(80 * t))
    return feather(img)


# ------------------------------------------------------------------ sky

def sky(look, storm=False, with_clouds=False):
    """The sky gradient (stars at night, darkened in the storm). Its clouds are their own sprites so they can
    drift (cloud_*, clouds.txt); with_clouds draws them in at their starting places for the still pictures."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=sky_at(look, y / HZ) + (255,))
    if look == "night":
        rnd = random.Random(21)
        stars = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(stars)
        for _ in range(80):
            x, y = rnd.randint(0, W), rnd.randint(2, HZ - 10)
            a = int(255 * (1 - y / HZ) * rnd.uniform(0.4, 1))
            sd.point((x, y), fill=(220, 226, 250, a))
            if rnd.random() < 0.12:
                sd.point((x + 1, y), fill=(220, 226, 250, a // 2))
        img.alpha_composite(stars)
    if storm:
        over(img, lambda o: o.rectangle([0, 0, W, HZ], fill=(34, 38, 50, 170)))
    if with_clouds:
        body, rim, _ = cloud_colours(look, storm)
        for c in clouds(storm):
            img.alpha_composite(paint(c["body"], body), (c["x"] - CLOUD_W // 2, c["y"] - CLOUD_H // 2))
            if c["rim"] is not None:
                img.alpha_composite(paint(c["rim"], rim), (c["x"] - CLOUD_W // 2, c["y"] - CLOUD_H // 2))
    return feather(grade(img))


# ------------------------------------------------------------------ clouds

CLOUD_W, CLOUD_H = 96, 40  # each cloud's sprite, centred on its place (SailingBackdrop.CloudW/H)


def cloud_colours(look, storm):
    """A look's cloud body, lit underside and storm cloud colours, before grading."""
    low = hexc(SKY[look][3])[:3]
    lit = lerpc(low, (255, 255, 255), 0.0 if look == "night" else 0.5)
    base = lerpc(hexc(SKY[look][1])[:3], (255, 255, 255), 0.35)
    if storm:
        base = lerpc(hexc(SKY[look][1])[:3], (40, 40, 52), 0.75)
    return base, lit, lerpc(hexc(SKY[look][1])[:3], (40, 40, 52), 0.75)


def paint(mask, rgb):
    """A white sprite in a colour (as the backdrop's tint does)."""
    return tinted(mask, tuple(c / 255 for c in rgb))


def graded(rgb):
    """A colour as grade() leaves it (it's linear, so tinting a cloud by this matches grading the whole sky)."""
    return grade(Image.new("RGBA", (1, 1), tuple(rgb) + (255,))).getpixel((0, 0))[:3]


def clouds(storm):
    """The clouds as white sprites (body, lit underside or None) at their starting places, with drift speeds.
    The sky's top feather is baked in (they only drift sideways); the sides fade as they drift (SailingBackdrop)."""
    rnd, speeds = random.Random(22), random.Random(23)
    out = []
    for _ in range(14 if storm else 7):
        cx = rnd.randint(-40, W + 40)
        cy = rnd.randint(8, HZ - 28) if not storm else rnd.randint(-4, 30)
        body = Image.new("RGBA", (CLOUD_W, CLOUD_H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(body)
        ox0, oy0 = CLOUD_W // 2, CLOUD_H // 2
        for _ in range(4):
            ox, oy, r = rnd.randint(-14, 14), rnd.randint(-2, 3), rnd.randint(4, 9 if not storm else 14)
            bd.ellipse([ox0 + ox - r * 2, oy0 + oy - r, ox0 + ox + r * 2, oy0 + oy + r], fill=(255, 255, 255, 220))
        rim = None
        if not storm:
            rim = Image.new("RGBA", (CLOUD_W, CLOUD_H), (0, 0, 0, 0))
            ImageDraw.Draw(rim).line([(ox0 - 20, oy0 + 6), (ox0 + 20, oy0 + 6)], fill=(255, 255, 255, 200))
        for img in (body, rim):
            if img is None:
                continue
            px = img.load()
            for y in range(CLOUD_H):
                e = (cy - oy0 + y) / FEATHER
                if e >= 1:
                    continue
                e = max(0.0, e)
                e = e * e * (3 - 2 * e)
                for x in range(CLOUD_W):
                    c = px[x, y]
                    px[x, y] = (c[0], c[1], c[2], int(c[3] * e))
        speed = speeds.uniform(5, 9) if storm else speeds.uniform(1.2, 3.5)
        out.append({"body": body, "rim": rim, "x": cx, "y": cy, "speed": speed})
    return out


def clouds_spec():
    """Art/Voyage/clouds.txt: each look's graded cloud colours, then each cloud's place and drift (px/s)."""
    lines = ["# Generated by Tools/ArtGen art/voyage.py: the drifting clouds (SailingBackdrop). Don't edit."]
    for look in LOOKS:
        body, rim, _ = cloud_colours(look, False)
        storm, _, _ = cloud_colours(look, True)
        lines.append("colour %s %s %s %s" % (look, *("%02x%02x%02x" % graded(c) for c in (body, rim, storm))))
    for storm in (False, True):
        for i, c in enumerate(clouds(storm)):
            lines.append("%s %d %d %d %.2f" % ("storm" if storm else "cloud", i, c["x"], c["y"], c["speed"]))
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ water

def water(img, look, palette, crests=False, seed=11):
    """The sea from the horizon down, graded for the look and mirroring some of its low sky."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    top, deep = hexc(palette[0])[:3], hexc(palette[1])[:3]
    for y in range(HZ, H):
        d.line([(0, y), (W, y)], fill=lerpc(top, deep, (y - HZ) / (H - HZ)) + (255,))
    if crests:
        draw_crests(d, top, seed)
    img.alpha_composite(tinted(layer, TINT[look]))
    low = hexc(SKY[look][3])[:3]
    over(img, lambda o: o.rectangle([0, HZ, W, H], fill=low + (int(150 * REFLECT[look]),)))
    over(img, lambda o: o.line([(0, HZ), (W, HZ)], fill=lerpc(low, (255, 255, 255), 0.3) + (255,)))


def draw_crests(d, top, seed, alpha=None):
    """Rows of short crests, longer and further apart nearer to you; seamless left-right (x wraps at W)."""
    rnd = random.Random(seed)
    light, dark = lerpc(top, (255, 255, 255), 0.25), lerpc(top, (0, 0, 0), 0.25)
    for row in range(26):
        y = HZ + 2 + int((row / 26) ** 1.4 * (H - HZ - 2))
        depth = (y - HZ) / (H - HZ)
        w = 2 + int(depth * 9)
        gap = W // max(1, int(W / (14 + depth * 22)))
        off = rnd.randint(0, gap)
        col = light if row % 3 else dark
        if alpha is not None:
            col = (225, 238, 246) if row % 3 else (30, 60, 90)
        for x in range(off, W + gap, gap):
            for xx in (x % W, x % W - W):
                d.line([(xx, y), (xx + w, y)], fill=col + ((alpha if row % 3 else alpha // 2) if alpha is not None else 255,))


def crests():
    """The swell for the open sea, scrolled under the vessel (tinted for the hour in C#)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_crests(ImageDraw.Draw(img), (0, 0, 0), 5, alpha=120)
    return grade(img)


# ------------------------------------------------------------------ the harbour

def harbour(look):
    """The far shore (a town on its hill, a headland with a lighthouse) and still harbour water; the sky left clear."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    land = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(land)
    hz = HZ
    d.polygon([(0, hz - 18), (40, hz - 26), (90, hz - 22), (150, hz - 10), (190, hz), (0, hz)], fill=hexc("#3e5a46"))
    rnd = random.Random(3)
    windows = []
    for k in range(12):
        x = 6 + k * 13 + rnd.randint(-2, 2)
        base = hz - max(0, 20 - k * 2) + 4
        hgt = rnd.randint(8, 13)
        wall = hexc(rnd.choice(["#d8c8a8", "#c8b090", "#e0d4bc", "#b89a7a"]))
        d.rectangle([x, base - hgt, x + 10, base], fill=wall)
        d.polygon([(x - 1, base - hgt), (x + 5, base - hgt - 6), (x + 11, base - hgt)],
                  fill=hexc(rnd.choice(["#8a3a2a", "#6a4a3a", "#a8502a"])))
        d.rectangle([x + 3, base - hgt + 3, x + 5, base - hgt + 5], fill=hexc("#3a3030"))
        windows.append((x + 4, base - hgt + 4))
    d.rectangle([58, hz - 50, 62, hz - 20], fill=hexc("#c8b8a0"))  # church spire
    d.polygon([(56, hz - 50), (60, hz - 62), (64, hz - 50)], fill=hexc("#6a4a3a"))
    hx = 372  # headland and lighthouse
    d.polygon([(300, hz), (336, hz - 10), (372, hz - 16), (410, hz - 12), (W, hz - 6), (W, hz)], fill=hexc("#4a5a4a"))
    d.rectangle([hx - 4, hz - 46, hx + 4, hz - 15], fill=hexc("#e8e0d0"))
    for y in (hz - 40, hz - 28):
        d.rectangle([hx - 4, y, hx + 4, y + 4], fill=hexc("#a83a2a"))
    d.rectangle([hx - 6, hz - 48, hx + 6, hz - 46], fill=hexc("#3a3030"))
    d.rectangle([hx - 3, hz - 54, hx + 3, hz - 48], fill=hexc("#f0d890"))
    d.polygon([(hx - 5, hz - 54), (hx, hz - 59), (hx + 5, hz - 54)], fill=hexc("#3a3030"))
    img.alpha_composite(tinted(land, TINT[look]))
    a = LAMPS[look]
    if a > 0:
        over(img, lambda o: [o.rectangle([wx - 1, wy - 1, wx, wy], fill=LAMP + (int(255 * a),)) for wx, wy in windows])
        glow(img, hx, hz - 51, (255, 224, 150), 16, a)
    water(img, look, SCENERY["harbour"], crests=True)
    return feather(grade(img))


PIER_TOP = 124
PIER_END = 214


def pier(look):
    """The pier in front of the moored vessel: planks on piles, bollards, barrels and a crate, two lamp posts."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    p = ImageDraw.Draw(img)
    for x in range(6, PIER_END, 26):
        p.rectangle([x, PIER_TOP + 4, x + 4, H], fill=hexc("#3a2818"))
        p.line([(x, PIER_TOP + 14), (x + 4, PIER_TOP + 14)], fill=hexc("#5a7a6a"))
    p.rectangle([0, PIER_TOP - 2, PIER_END, PIER_TOP + 5], fill=hexc("#7a5636"))
    p.line([(0, PIER_TOP - 2), (PIER_END, PIER_TOP - 2)], fill=hexc("#a07a4e"))
    for x in range(0, PIER_END, 9):
        p.line([(x, PIER_TOP - 1), (x, PIER_TOP + 5)], fill=hexc("#5a3e24"))
    p.line([(0, PIER_TOP + 5), (PIER_END, PIER_TOP + 5)], fill=hexc("#3a2818"))
    for bx in (40, 150, 206):
        p.rectangle([bx, PIER_TOP - 7, bx + 4, PIER_TOP - 2], fill=hexc("#2f2a28"))
        p.rectangle([bx - 1, PIER_TOP - 8, bx + 5, PIER_TOP - 7], fill=hexc("#3f3a36"))
    for bx in (12, 20):
        p.rounded_rectangle([bx, PIER_TOP - 10, bx + 7, PIER_TOP - 2], radius=2, fill=hexc("#8a5a32"))
        p.line([(bx, PIER_TOP - 7), (bx + 7, PIER_TOP - 7)], fill=hexc("#4a4a4a"))
    p.rectangle([28, PIER_TOP - 9, 37, PIER_TOP - 2], fill=hexc("#a8784a"))
    p.line([(28, PIER_TOP - 9), (37, PIER_TOP - 2)], fill=hexc("#6b4426"))
    p.ellipse([160, PIER_TOP - 5, 170, PIER_TOP - 2], outline=hexc("#c9b88a"))
    lamps = []
    for lx in (90, 196):
        p.rectangle([lx, PIER_TOP - 26, lx + 1, PIER_TOP - 2], fill=hexc("#2a2420"))
        p.rectangle([lx - 2, PIER_TOP - 31, lx + 3, PIER_TOP - 26], fill=hexc("#3a3430"))
        lamps.append((lx + 1, PIER_TOP - 28))
    img = tinted(img, TINT[look])
    for lx, ly in lamps:  # unlit: their light is its own sprite, flickering (pier_lamp)
        ImageDraw.Draw(img).rectangle([lx - 1, ly - 1, lx + 1, ly + 1], fill=(120, 110, 90, 255))
    return feather(grade(img))


PIER_LAMPS = [(91, PIER_TOP - 28), (197, PIER_TOP - 28)]  # the lamps' flames (SailingBackdrop.PierLamps)
LAMP_SPRITE = 32  # pier_lamp: centred on a flame (SailingBackdrop.LampSize)


def pier_lamp():
    """A pier lamp lit: its glow and bright head, faded in by the hour and flickered (SailingBackdrop)."""
    c = LAMP_SPRITE // 2
    img = Image.new("RGBA", (LAMP_SPRITE, LAMP_SPRITE), (0, 0, 0, 0))
    glow(img, c, c, LAMP, 12)
    ImageDraw.Draw(img).rectangle([c - 1, c - 1, c + 1, c + 1], fill=(255, 220, 140, 255))
    return grade(img)


def lit_pier(look):
    """The pier with its lamps lit as the look lights them (the still pictures)."""
    img = pier(look)
    r, g, b, al = pier_lamp().split()
    lamp = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * LAMPS[look]))))
    for lx, ly in PIER_LAMPS:
        img.alpha_composite(lamp, (lx - LAMP_SPRITE // 2, ly - LAMP_SPRITE // 2))
    return img


# ------------------------------------------------------------------ the open sea

def sea(scenery, look):
    """A voyage's far horizon over open water; the sky left clear, the swell its own layer (crests)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    land = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(land)
    hz = HZ
    if scenery == "harbour":  # the far side of the harbour
        for k in range(7):
            x = 20 + k * 62
            d.rectangle([x, hz - 7, x + 10, hz], fill=hexc("#7a8a8a"))
            d.polygon([(x - 1, hz - 7), (x + 5, hz - 11), (x + 11, hz - 7)], fill=hexc("#6a5a5a"))
    elif scenery in ("lane", "fishing"):  # other sails on the horizon
        for k in range(4):
            x = 40 + k * 110
            d.polygon([(x, hz - 1), (x, hz - 9), (x + 6, hz - 1)], fill=hexc("#d8d0c8"))
            d.line([(x - 3, hz), (x + 7, hz)], fill=hexc("#3a2a22"))
    elif scenery == "coastal":
        for x in (10, 170, 330):
            d.polygon([(x, hz), (x + 10, hz - 16), (x + 26, hz - 20), (x + 44, hz - 12), (x + 56, hz)], fill=hexc("#6a6a72"))
            d.polygon([(x + 26, hz - 20), (x + 44, hz - 12), (x + 56, hz), (x + 30, hz)], fill=hexc("#55555e"))
            d.line([(x + 10, hz - 16), (x + 26, hz - 20)], fill=hexc("#5f9a43"))
    elif scenery == "island":
        for x in (30, 300):
            d.ellipse([x, hz - 5, x + 50, hz + 3], fill=hexc("#d9c38a"))
            d.ellipse([x + 8, hz - 10, x + 42, hz - 1], fill=hexc("#4f8a3a"))
            d.line([(x + 34, hz - 4), (x + 38, hz - 22)], fill=hexc("#7a5130"), width=2)
            for dx, dy in ((-8, 3), (8, 3), (0, -2), (-5, -2)):
                d.line([(x + 38, hz - 22), (x + 38 + dx, hz - 19 + dy)], fill=hexc("#4f8a3a"), width=2)
    elif scenery == "river":
        d.rectangle([0, hz - 8, W, hz], fill=hexc("#4f7a3a"))
        for k in range(14):
            x = k * 33 - 8
            d.ellipse([x, hz - 18, x + 30, hz - 4], fill=hexc("#3f6a32"))
        d.line([(0, hz), (W, hz)], fill=hexc("#8a7a5a"))
    elif scenery == "isles":
        for x, sz, col in ((10, 90, "#7a8aa8"), (180, 130, "#6a7a9a"), (350, 70, "#7a8aa8")):
            d.polygon([(x, hz), (x + sz // 3, hz - sz // 4), (x + sz // 2, hz - sz // 3), (x + sz * 2 // 3, hz - sz // 4),
                       (x + sz, hz)], fill=hexc(col))
    img.alpha_composite(tinted(land, TINT[look]))
    if scenery == "isles":  # mist on the water
        low = hexc(SKY[look][3])[:3]
        over(img, lambda o: o.rectangle([0, hz - 8, W, hz + 2], fill=lerpc(low, (255, 255, 255), 0.4) + (70,)))
    water(img, look, SCENERY[scenery])
    return feather(grade(img))


# ------------------------------------------------------------------ vessels (side view, heading right)

def hull(d, x0, x1, deck, wl, stern_up=0, bow_up=4):
    d.polygon([(x0, deck - stern_up), (x0 + 6, deck - stern_up), (x0 + 8, deck), (x1 - 10, deck), (x1, deck - bow_up),
               (x1 - 8, wl + 3), (x0 + 10, wl + 3), (x0 + 2, wl - 4)], fill=HULL)
    d.polygon([(x0 + 10, wl + 3), (x1 - 8, wl + 3), (x1 - 12, wl), (x0 + 6, wl)], fill=HULL_D)
    d.line([(x0 + 2, deck - stern_up + 3), (x0 + 8, deck + 3), (x1 - 10, deck + 3), (x1 - 2, deck - bow_up + 3)], fill=TRIM)
    d.line([(x0, deck - stern_up), (x0 + 6, deck - stern_up), (x0 + 8, deck), (x1 - 10, deck), (x1, deck - bow_up)],
           fill=hexc("#9a6a40"))


def square_sail(d, x, top, h, w, s):
    d.line([(x - w // 2 - 2, top), (x + w // 2 + 2, top)], fill=MAST, width=2)
    if s < 0.12:
        d.rounded_rectangle([x - w // 2, top, x + w // 2, top + 2], radius=1, fill=CLOTH_D)
        return
    hh = max(3, int(h * s))
    belly = int(3 * s)
    d.polygon([(x - w // 2, top + 1), (x + w // 2, top + 1), (x + w // 2 + belly, top + hh // 2), (x + w // 2, top + hh),
               (x - w // 2, top + hh), (x - w // 2 + belly, top + hh // 2)], fill=CLOTH)
    d.line([(x - w // 2 + belly, top + hh // 2), (x + w // 2 + belly, top + hh // 2)], fill=CLOTH_D)
    d.line([(x + w // 2, top + 1), (x + w // 2 + belly, top + hh // 2), (x + w // 2, top + hh)], fill=CLOTH_D)


def lateen(d, x, foot, h, w, s):
    d.line([(x - w, foot), (x + 2, foot)], fill=MAST, width=2)
    if s < 0.12:
        d.rounded_rectangle([x - w, foot - 2, x, foot], radius=1, fill=CLOTH_D)
        return
    top = foot - int(h * s)
    d.polygon([(x - 1, top), (x - 1, foot - 1), (x - w, foot - 1)], fill=CLOTH)
    d.line([(x - 1, top), (x - w + int(w * 0.3), foot - 1)], fill=CLOTH_D)


def jib(d, mx, mtop, bx, by, s):
    if s < 0.5:
        return
    k = (s - 0.5) * 2
    d.polygon([(mx + 1, mtop + 4), (mx + 1 + int((bx - mx) * 0.15), by - 2), (mx + 1 + int((bx - mx) * k), by - 2)], fill=CLOTH)


def pennant(d, x, y, col, long=8):
    d.polygon([(x, y), (x + long, y + 2), (x, y + 3)], fill=col)


def vessel(kind, sail):
    """kind: ferry, fishing, merchant (other people's), skiff (yours), ship (a captain's). Returns (sprite, lights):
    lights as (kind, x, y) in sprite px, lanterns and windows."""
    img = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    lights = []
    if kind == "ship":  # three masts, a stern castle, gunports, your blue pennant
        deck = WL - 14
        d.line([(CX + 52, deck - 4), (CX + 80, deck - 16)], fill=MAST, width=2)
        masts = ((CX - 26, 52, 30), (CX + 6, 66, 36), (CX + 36, 50, 28))
        for mx, mh, sw in masts:
            d.line([(mx, deck), (mx, deck - mh)], fill=MAST, width=2)
        for mx, mh, sw in masts:
            d.line([(mx, deck - mh), (CX - 56, deck - 8)], fill=ROPE)
        d.line([(masts[2][0], deck - masts[2][1]), (CX + 80, deck - 16)], fill=ROPE)
        jib(d, masts[2][0], deck - masts[2][1], CX + 80, deck - 14, sail)
        for mx, mh, sw in masts:
            square_sail(d, mx, deck - mh + 8, 20, sw, sail)
            square_sail(d, mx, deck - mh + 30, 18, sw + 6, sail)
        pennant(d, masts[1][0], deck - masts[1][1] - 3, PENNANT, 12)
        d.polygon([(CX - 60, deck - 12), (CX - 32, deck - 12), (CX - 32, deck), (CX - 60, deck)], fill=HULL)
        d.line([(CX - 60, deck - 12), (CX - 32, deck - 12)], fill=TRIM)
        hull(d, CX - 64, CX + 58, deck, WL, stern_up=12, bow_up=6)
        for k in range(6):
            d.rectangle([CX - 40 + k * 16, deck + 6, CX - 37 + k * 16, deck + 8], fill=hexc("#2a1a0e"))
        for wx in (CX - 58, CX - 52):
            d.rectangle([wx, deck - 8, wx + 3, deck - 5], fill=hexc("#2a1a0e"))
            lights.append(("window", wx + 1, deck - 7))
        d.line([(CX - 64, deck - 12), (CX - 64, deck - 20)], fill=MAST)
        lights.append(("lantern", CX - 64, deck - 21))
        lights.append(("lantern", CX + 52, deck - 6))
    elif kind == "merchant":  # two masts, square sails, crates, a red pennant
        deck = WL - 12
        d.line([(CX + 44, deck - 3), (CX + 64, deck - 12)], fill=MAST, width=2)
        masts = ((CX - 16, 50, 28), (CX + 20, 44, 24))
        for mx, mh, sw in masts:
            d.line([(mx, deck), (mx, deck - mh)], fill=MAST, width=2)
            d.line([(mx, deck - mh), (CX - 48, deck - 6)], fill=ROPE)
        jib(d, masts[1][0], deck - masts[1][1], CX + 64, deck - 10, sail)
        for mx, mh, sw in masts:
            square_sail(d, mx, deck - mh + 6, 18, sw, sail)
            square_sail(d, mx, deck - mh + 26, 14, sw + 4, sail)
        pennant(d, masts[0][0], deck - masts[0][1] - 3, RED)
        hull(d, CX - 52, CX + 48, deck, WL, stern_up=6, bow_up=5)
        for cx in (CX - 34, CX + 30):
            d.rectangle([cx, deck - 6, cx + 7, deck - 1], fill=hexc("#a8784a"))
            d.line([(cx, deck - 6), (cx + 7, deck - 6)], fill=hexc("#c9a06a"))
        lights.append(("lantern", CX - 52, deck - 8))
    elif kind == "fishing":  # one mast, a lateen, a net over the side
        deck = WL - 10
        mx = CX + 4
        d.line([(mx, deck), (mx, deck - 44)], fill=MAST, width=2)
        d.line([(mx, deck - 44), (CX + 40, deck - 4)], fill=ROPE)
        lateen(d, mx, deck - 6, 36, 34, sail)
        pennant(d, mx, deck - 46, RED, 6)
        hull(d, CX - 40, CX + 40, deck, WL, stern_up=3, bow_up=5)
        d.line([(CX - 34, deck - 2), (CX - 46, WL + 2)], fill=hexc("#c9b88a"))
        for k in range(4):
            d.line([(CX - 44 + k * 3, WL - 2), (CX - 46 + k * 3, WL + 3)], fill=hexc("#c9b88a"))
        d.rectangle([CX + 14, deck - 5, CX + 22, deck - 1], fill=hexc("#8a6a4a"))
        lights.append(("lantern", mx, deck - 30))
    elif kind == "skiff":  # your own: small, one lateen, your blue pennant
        deck = WL - 8
        mx = CX + 2
        d.line([(mx, deck), (mx, deck - 34)], fill=MAST, width=2)
        d.line([(mx, deck - 34), (CX + 26, deck - 2)], fill=ROPE)
        lateen(d, mx, deck - 4, 28, 24, sail)
        pennant(d, mx, deck - 36, PENNANT, 7)
        hull(d, CX - 26, CX + 26, deck, WL, stern_up=2, bow_up=4)
        lights.append(("lantern", CX - 24, deck - 6))
    else:  # ferry: wide and flat, a cabin with windows, a striped awning, a red flag (no sails)
        deck = WL - 10
        hull(d, CX - 50, CX + 46, deck, WL, stern_up=2, bow_up=3)
        d.rectangle([CX - 22, deck - 14, CX + 18, deck], fill=hexc("#b8945a"))
        for k in range(5):
            d.rectangle([CX - 26 + k * 9, deck - 18, CX - 22 + k * 9, deck - 14], fill=hexc("#8a3a2a" if k % 2 else "#e8dcc0"))
        d.line([(CX - 26, deck - 18), (CX + 22, deck - 18)], fill=hexc("#5a2a1e"))
        for wx in (CX - 16, CX - 4, CX + 8):
            d.rectangle([wx, deck - 10, wx + 5, deck - 6], fill=hexc("#bfe0e8"))
            lights.append(("window", wx + 2, deck - 8))
        d.line([(CX - 2, deck - 18), (CX - 2, deck - 34)], fill=MAST, width=2)
        pennant(d, CX - 1, deck - 34, RED, 9)
        lights.append(("lantern", CX + 44, deck - 6))
    return grade(img), lights


def vessel_lights(kind):
    """The vessel's lanterns and lit windows on their own (faded in after dark)."""
    _, lights = vessel(kind, 1.0)
    img = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    for k, x, y in lights:
        if k == "lantern":
            glow(img, x, y, LAMP, 7)
            over(img, lambda o: o.rectangle([x - 1, y - 1, x + 1, y + 1], fill=LAMP + (255,)))
        else:
            over(img, lambda o: o.rectangle([x - 1, y - 1, x + 1, y], fill=(255, 200, 110, 230)))
    return img


def wake(kind, frame):
    """The wake trailing left from the stern and the bow wave, in the vessel's own px (frames flicker)."""
    img = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    half = HALF[kind]
    rnd = random.Random(frame * 31 + len(kind))
    d = ImageDraw.Draw(img)

    def foam(x0, x1, y, n, a):
        for _ in range(n):
            x = rnd.randint(int(x0), int(x1))
            if 0 <= x < LW:
                d.line([(x, y + rnd.randint(-1, 1)), (x + rnd.randint(1, 4), y + rnd.randint(-1, 1))], fill=(236, 244, 248, a))
    for k in range(5):
        x0 = CX - half - k * 18 - frame * 6
        foam(x0 - 14, x0, WL + 1 + k // 2, 5, int(220 * (1 - k / 5)))
    bx = CX + half - 4
    foam(bx - 6, bx + 6, WL + 1, 6, 255)
    if frame == 1:  # spray as the bow dips
        for _ in range(5):
            d.point((bx + rnd.randint(0, 6), WL - rnd.randint(2, 7)), fill=(236, 244, 248, 255))
    return img


# ------------------------------------------------------------------ the lighthouse beam and the gulls

BEAM = 140  # the beam's reach; its sprite is 2*BEAM square with the lamp in the middle (SailingBackdrop.BeamR)
LIGHTHOUSE = (372, HZ - 51)  # the lamp, in scene px (SailingBackdrop.LampX/Y)


def beam():
    """A soft wedge of light from the middle to the left, fading with distance and toward its edges."""
    n = BEAM * 2
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    px = img.load()
    spread = math.radians(9)
    for y in range(n):
        for x in range(BEAM):
            dx, dy = BEAM - x, y - BEAM
            dist = math.hypot(dx, dy)
            if dist < 3 or dist > BEAM:
                continue
            ang = abs(math.atan2(dy, dx))
            if ang > spread:
                continue
            a = (1 - dist / BEAM) * (1 - ang / spread)
            px[x, y] = (255, 232, 170, int(110 * a))
    return img


def gull(frame):
    """A gull seen from afar: wings up (0) or level (1)."""
    img = Image.new("RGBA", (7, 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    white, tip = (240, 240, 236, 255), (70, 70, 76, 255)
    wing = 0 if frame == 0 else 1
    for x, y in ((0, 1 + wing), (1, wing), (2, 1), (3, 2), (4, 1), (5, wing), (6, 1 + wing)):
        d.point((x, y), fill=white)
    d.point((0, 1 + wing), fill=tip)
    d.point((6, 1 + wing), fill=tip)
    return img


# ------------------------------------------------------------------ build

GLITTER_W, GLITTER_FRAMES = 80, 12  # the glitter path's sprite: centred under the sun or moon (SailingBackdrop)


def glitter(frame):
    """The sun's or moon's glitter path on the water, white (tinted for the hour in C#), from the horizon down,
    widening nearer you; sparkles wink on and off and the path wavers, over GLITTER_FRAMES frames."""
    img = Image.new("RGBA", (GLITTER_W, H - HZ), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rnd = random.Random(9)
    t = frame / GLITTER_FRAMES
    c = GLITTER_W / 2
    for _ in range(150):
        q = rnd.random()
        y = 1 + q * q * (H - HZ - 2)
        spread = 4 + y * 0.5
        off = rnd.uniform(-spread, spread)
        ph, speed = rnd.random(), rnd.choice((1, 2))
        x = c + off + 2 * math.sin(math.tau * (t + y / 7))
        if math.sin(math.tau * (t * speed + ph)) > 0.35:
            ln = 1 + int(y / 22)
            a = int(255 * (0.6 + 0.4 * (1 - abs(off) / (spread + 1))))
            d.line([x, y, x + ln, y], fill=(255, 255, 255, a))
    return img


def still(look, kind="ship"):
    """The harbour with the vessel moored (kind None: without it), as one picture (Art/Backdrops/sailing, the blurs)."""
    img = sky(look, with_clouds=True)
    img.alpha_composite(harbour(look))
    if kind is not None:
        v, _ = vessel(kind, 0.0)
        img.alpha_composite(tinted(v, TINT[look]), (130 - CX, 118 - WL))
    img.alpha_composite(lit_pier(look))
    img.alpha_composite(vignette())
    return img


def at_sea(scenery, look, kind="ship"):
    img = sky(look, scenery in STORMY, True)
    img.alpha_composite(sea(scenery, look))
    img.alpha_composite(tinted(crests(), TINT[look]))
    if kind is not None:
        v, _ = vessel(kind, 1.0)
        img.alpha_composite(tinted(v, TINT[look]), (216 - CX, 114 - WL))
    img.alpha_composite(vignette())
    return img


def build(blur_px):
    d = os.path.join(ART, "Voyage")
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):  # all generated: clear renamed ones
        if old.endswith(".png"):
            os.remove(os.path.join(d, old))

    def save(img, name):
        img.save(os.path.join(d, name + ".png"))
    for look in LOOKS:
        save(sky(look), "sky_" + look)
        save(sky(look, True), "sky_storm_" + look)
        save(harbour(look), "harbour_" + look)
        save(pier(look), "pier_" + look)
        for s in SCENERY:
            save(sea(s, look), "sea_%s_%s" % (s, look))
    save(crests(), "crests")
    for f in range(GLITTER_FRAMES):
        save(glitter(f), "glitter_%d" % f)
    save(vignette(), "vignette")
    save(beam(), "beam")
    save(pier_lamp(), "pier_lamp")
    for f in range(2):
        save(gull(f), "gull_%d" % f)
    for storm in (False, True):
        for i, c in enumerate(clouds(storm)):
            save(c["body"], "cloud_%s%d" % ("storm_" if storm else "", i))
            if c["rim"] is not None:
                save(c["rim"], "cloud_rim_%d" % i)
    with open(os.path.join(d, "clouds.txt"), "w") as f:
        f.write(clouds_spec())
    for kind in KINDS:
        for k in range(SAILS):
            save(vessel(kind, k / (SAILS - 1))[0], "vessel_%s_%d" % (kind, k))
        save(vessel_lights(kind), "lights_" + kind)
        for f in range(3):
            save(wake(kind, f), "wake_%s_%d" % (kind, f))
    from . import dock_quay
    save(dock_quay.quay(), "quay")
    for node_id in dock_quay.CHORES:
        for f in range(dock_quay.FRAMES):
            save(dock_quay.chore(node_id, f), "chore_%s_%d" % (node_id, f))
    db = os.path.join(ART, "BackdropBlur")
    for s in SCENERY:
        # The cards' frosted glass: the scenery only. The vessel moves (and is whichever you sail), so a still one
        # blurred behind every card read as a second, stuck scene over the live one.
        at_sea(s, "day", None).filter(ImageFilter.GaussianBlur(blur_px)).save(os.path.join(db, "sailing_" + s + ".png"))


def sheet():
    """A contact sheet: the harbour and an open sea at each look, and every vessel (out/voyage_sheet.png)."""
    pad = 12
    img = Image.new("RGBA", (pad + 2 * (W + pad), pad + 4 * (H + pad) + LH + pad), (18, 16, 14, 255))
    for r, look in enumerate(LOOKS):
        img.alpha_composite(still(look), (pad, pad + r * (H + pad)))
        img.alpha_composite(at_sea("lane" if r % 2 else "island", look), (2 * pad + W, pad + r * (H + pad)))
    y = pad + 4 * (H + pad)
    for i, kind in enumerate(KINDS):
        img.alpha_composite(vessel(kind, 1.0)[0], (pad + i * (LW - 10), y))
    return img


def daylight_sky_hex():
    """Every sky colour drawn here, for the build check against DayLight.cs (the looks must match)."""
    return [c for look in LOOKS for c in SKY[look]]


def scenery_ids():
    return list(SCENERY)

