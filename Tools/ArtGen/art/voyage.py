"""Sailing's backdrop (mockups/sailing-voyage, redrawn by mockups/sailing-backdrop): a zoomed-out view of the vessel
you're working. Idle it is moored at the harbour pier; start a voyage and it casts off and heads out, the harbour gives way to
that voyage's own sea and it keeps sailing. SailingBackdrop.cs builds the scene from the layers here (Art/Voyage), each at the
four looks of the day (DayLight.cs: night, dawn, day, dusk; it blends the two the hour falls between):
  sky_<look>, sky_storm_<look>      the sky (stars at night); the sun and moon are DayNight's discs
  sea_<scene>_<look>                living_sailing.py's scenes held still, the sky left clear (its loops play instead with
                                    Settings.LivingBackdrops on); "sea_moored_" is the harbour
  pier_<look>, cat_<0..1>           the pier in front of the moored vessel, and the cat on it
  crests                            the swell's crests over the still scenes, seamless left-right (scrolled, tinted)
  vessel_<kind>_<look>              each vessel, lit (sail_vessels.py): a row per sail state, furled to full (SAILS), of
                                    VESSEL_FRAMES (flags; oars, still while furled); vessel_<kind>_<scene>_<look> where a scene has its own light
  mirror_<kind>_<look>              her reflection (MIRROR_FRAMES, sails furled then full), as vessel_
  lights_<kind>                     her lanterns' glow (faded in after dark, flickering)
  wake_<kind>                       the wake and bow spray under way (WAKE_FRAMES)
  cloud_<n>, cloud_rim_<n>, ...     the drifting clouds and their lit tops (clouds.txt), the storm's
  vignette, beam, gull_<0..1>, glitter_<f>, pier_lamp
  quay, chore_<node>_<f>            the busy quay and a deckhand at each dock chore (art/dock_quay.py)
Plus Art/Backdrops/sailing (the harbour by day, as a still), Art/BackdropBlur/sailing (its blur) and
Art/BackdropBlur/sailing_<scene> (each sea by day) for the frosted cards. Keep the sizes in step with
SailingBackdrop.cs."""

import math
import os
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from .backdrop_kit import FEATHER, H, W
from .core import ART, OUT, hexc

LOOKS = ["night", "dawn", "day", "dusk"]  # DayLight.Night .. Dusk
SKY = {  # DayLight.Sky: top to horizon
    "night": ["#0c1020", "#10152a", "#151b33", "#1b223c"],
    "dawn": ["#3b3f78", "#7a5c92", "#d0848a", "#f2b27a"],
    "day": ["#4f86c6", "#6a9fd6", "#8fbbe2", "#bcd8ec"],
    "dusk": ["#2a2858", "#6b3a6e", "#c25a5a", "#f09050"],
}
TINT = {"night": (0.5, 0.55, 0.72), "dawn": (0.95, 0.82, 0.8), "day": (1, 1, 1), "dusk": (1, 0.76, 0.64)}  # DayLight.Tint
LAMPS = {"night": 1.0, "dawn": 0.35, "day": 0.0, "dusk": 0.6}  # how lit the lamps are (SailingBackdrop.Lamps)
HZ = 82  # the horizon row (SailingBackdrop.Horizon)

KINDS = ["ferry", "fishing", "merchant", "skiff", "ship"]
SAILS = 4  # furled to full
VESSEL_FRAMES, MIRROR_FRAMES, WAKE_FRAMES = 8, 16, 24  # in rows of 8 (SailingBackdrop)
MOORED, SEA = (130, 118), (216, 114)  # where her waterline's middle sits (SailingBackdrop.MooredX.., SeaX..)
MIRROR_H = 34  # her reflection's sprite: as wide as the vessel, from the row under her waterline
WAKE_W, WAKE_H, WAKE_X, WAKE_Y = 216, 20, 140, 9  # the wake's sprite, and her waterline's middle in it
STORM = ((38, 42, 62), (92, 96, 120), .82)  # the storm's sky: top, horizon, how far it takes over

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


def grade(img):
    """As backdrop_kit.finish's colour pass for a scene drawn at these brightnesses (no vignette: its own layer)."""
    return ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.05)).enhance(1.25)


def feather(img):
    """backdrop_kit.finish's edges: fade out so the scene melts into the panel."""
    img = img.copy()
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
    """The sky gradient (stars at night, the storm's own colours). Its clouds are their own sprites so they can
    drift (cloud_*, clouds.txt); with_clouds draws them in at their starting places for the still pictures."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        c, f = sky_at(look, y / HZ), min(1, y / HZ)
        d.line([(0, y), (W, y)], fill=(lerpc(c, lerpc(STORM[0], STORM[1], f), STORM[2]) if storm else c) + (255,))
    if look == "night" and not storm:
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
    if with_clouds:
        body, rim, _ = cloud_colours(look, storm)
        for c in clouds(storm):
            img.alpha_composite(paint(c["body"], body), (c["x"] - CLOUD_W // 2, c["y"] - CLOUD_H // 2))
            if c["rim"] is not None:
                img.alpha_composite(paint(c["rim"], rim), (c["x"] - CLOUD_W // 2, c["y"] - CLOUD_H // 2))
    return feather(grade(img))


# ------------------------------------------------------------------ clouds

CLOUD_W, CLOUD_H = 140, 40  # each cloud's sprite, centred on its place (SailingBackdrop.CloudW/H)


def cloud_colours(look, storm):
    """A look's cloud body, lit top and storm cloud colours, before grading."""
    from .sail_light import LOOKS as LIGHT
    k = 30 if look != "night" else 12
    body = tuple(min(255, v + k) for v in sky_at(look, .5))
    lit = tuple(min(255, int(v * (250 if look != "night" else 120))) for v in LIGHT[look][1])
    dark = lerpc(hexc(SKY[look][1])[:3], (40, 40, 52), 0.75)
    return (dark if storm else body), lit, dark


def paint(mask, rgb):
    """A white sprite in a colour (as the backdrop's tint does)."""
    return tinted(mask, tuple(c / 255 for c in rgb))


def graded(rgb):
    """A colour as grade() leaves it (it's linear, so tinting a cloud by this matches grading the whole sky)."""
    return grade(Image.new("RGBA", (1, 1), tuple(rgb) + (255,))).getpixel((0, 0))[:3]


def clouds(storm):
    """The clouds as white sprites (body, lit top or None) at their starting places, with drift speeds.
    The sky's top feather is baked in (they only drift sideways); the sides fade as they drift (SailingBackdrop)."""
    rnd, speeds = random.Random(22), random.Random(23)
    out = []
    for _ in range(14 if storm else 7):
        cx = rnd.randint(-40, W + 40)
        cy = rnd.randint(12, HZ - 30) if not storm else rnd.randint(-4, 30)
        k = rnd.uniform(.6, 1.15) if not storm else 1.3
        blobs = [(rnd.uniform(-1, 1), rnd.uniform(9, 16) * k, rnd.uniform(5, 10) * k) for _ in range(9)]
        body = Image.new("RGBA", (CLOUD_W, CLOUD_H), (0, 0, 0, 0))
        rim = None if storm else body.copy()
        bp, rp = body.load(), rim.load() if rim else None
        for y in range(CLOUD_H):
            e = max(0.0, min(1.0, (cy - CLOUD_H // 2 + y) / FEATHER))
            e = e * e * (3 - 2 * e)
            dy = y - CLOUD_H // 2
            if dy > 4 * k:  # flat below
                break
            for x in range(CLOUD_W):
                dx = x - CLOUD_W // 2
                m = max(1 - ((dx - q * 34 * k) / rx) ** 2 - ((dy + (1 - q * q) * 6 * k) / ry) ** 2 for q, rx, ry in blobs)
                if m <= 0:
                    continue
                a = min(1.0, m * 2.4) * e
                bp[x, y] = (255, 255, 255, int(170 * a))
                if rim:  # its heaped tops catch the light
                    up = max(0.0, min(1.0, .35 - dy / (11 * k)))
                    rp[x, y] = (255, 255, 255, int(6 * up + .5) * 40 * (a > .3))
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


# ------------------------------------------------------------------ the pier and the vessels

PIER_TOP = 124
PIER_LAMPS = [(91, PIER_TOP - 29), (197, PIER_TOP - 29)]  # the lamps' flames (SailingBackdrop.PierLamps)
LAMP_SPRITE = 32  # pier_lamp: centred on a flame (SailingBackdrop.LampSize)


def pier_lamp():
    """A pier lamp lit: its glow and bright head, faded in by the hour and flickered (SailingBackdrop)."""
    c = LAMP_SPRITE // 2
    img = Image.new("RGBA", (LAMP_SPRITE, LAMP_SPRITE), (0, 0, 0, 0))
    glow(img, c, c, LAMP, 12)
    ImageDraw.Draw(img).rectangle([c - 1, c - 1, c + 1, c + 1], fill=(255, 220, 140, 255))
    return grade(img)


def lit(light, layer, ox=0, oy=0):
    """A layer as its light leaves it, dithered as the scenes are."""
    import numpy as np
    from .sail_light import bayer, dithered
    rgb, al = light.lit(layer, 0, ox, oy)
    a = np.dstack([dithered(rgb, bayer(layer.h, layer.w)), (al * 255).astype(np.uint8)])
    a[al == 0] = 0
    return Image.fromarray(a, "RGBA")


def light_of(look, scene=None):
    """The light a vessel sails in: the look's, or a scene's own (the storm, under the dome)."""
    from .sail_light import Light
    from .sail_places import P
    p = P[scene] if scene else {}
    s = Light(look, dim=min(1.15, p.get("dim", 1)), sky=p.get("sky"), orb=scene is None)
    if scene:
        s.lamps = max(s.lamps, .75)
    return s


def own_light():
    """The scenes with no sun or moon, and the vessel that sails there (SailingBackdrop.OwnLight)."""
    from .sail_places import P
    return {sid: p["boat"] for sid, p in P.items() if p.get("storm") or p.get("dome")}


def pier(look):
    """The pier in front of the moored vessel; its lamps' light is its own sprite, flickering (pier_lamp)."""
    from . import sail_places
    l, s = sail_places.pier(H, HZ), light_of(look)
    s.lights = l.lights
    return feather(lit(s, l))


def cat(up):
    from . import sail_places
    from .sail_light import Layer
    l = Layer(*sail_places.CAT_SIZE)
    sail_places.cat(l, up)
    return l.im


def grid(cells, cols=8):
    w, h = cells[0].size
    img = Image.new("RGBA", (w * cols, h * ((len(cells) + cols - 1) // cols)))
    for i, c in enumerate(cells):
        img.paste(c, (i % cols * w, i // cols * h))
    return img


def boats(kind):
    """Every vessel_ and mirror_ sheet of a vessel: name -> image."""
    from . import sail_places
    from .sail_light import Stage
    from .sail_vessels import CX, VW, WL, boat
    art = [[boat(kind, f / VESSEL_FRAMES, s / (SAILS - 1)) for f in range(VESSEL_FRAMES)] for s in range(SAILS)]
    pier_lights = sail_places.pier(H, HZ).lights
    out = {}
    for scene in [None] + [s for s, k in own_light().items() if k == kind]:
        for look in LOOKS:
            name = "%s_%s%s" % (kind, scene + "_" if scene else "", look)
            s, cells = light_of(look, scene), []
            for k in range(SAILS):
                x, y = MOORED if k == 0 else SEA
                for l in art[k]:
                    s.lights = [(a + x - CX, b + y - WL, r, c, q) for a, b, r, c, q in l.lights] + (pier_lights if k == 0 else [])
                    cells.append(lit(s, l, x - CX, y - WL))
            out["vessel_" + name] = grid(cells)
            st, cells = Stage(look, x0=SEA[0] - CX, x1=SEA[0] - CX + VW), []
            st.show_orb, st.amb, st.dim, st.lamps, st.lowc = s.show_orb, s.amb, s.dim, s.lamps, s.lowc
            for k in (0, SAILS - 1):
                for f in range(MIRROR_FRAMES):
                    t, l = f / MIRROR_FRAMES, art[k][0]
                    st.lights = [(a + SEA[0] - CX, b + SEA[1] - WL, r, c, q) for a, b, r, c, q in l.lights]
                    st.begin()
                    st.swell(t, .8)
                    cells.append(st.reflection(l, SEA[0] - CX, SEA[1] - WL, SEA[1], t, MIRROR_H))
            out["mirror_" + name] = grid(cells)
    return out


def vessel_lights(kind):
    """The vessel's lanterns lit: their glow, faded in after dark and flickered."""
    from .sail_vessels import VH, VW, boat
    img = Image.new("RGBA", (VW, VH), (0, 0, 0, 0))
    for x, y, r, _, k in boat(kind, 0).lights:
        if k > .9:  # a lantern (not a cabin's windows)
            glow(img, x, y, LAMP, 8)
            ImageDraw.Draw(img).rectangle([x - 1, y - 1, x + 1, y + 1], fill=(255, 226, 150, 255))
    return img


def wake(kind, frame):
    """The wake trailing left from the stern and the spray at the bow, white (tinted for the hour)."""
    from .living_sailing import foam
    from .sail_vessels import KINDS as DRAWN
    img = Image.new("RGBA", (WAKE_W, WAKE_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    trail, spray, (wk, sk) = foam(DRAWN[kind][1], frame / WAKE_FRAMES, False)
    d.point([(int(x + WAKE_X), int(y + WAKE_Y)) for x, y in trail], fill=(238, 248, 252, int(255 * wk)))
    d.point([(int(x + WAKE_X), int(y + WAKE_Y)) for x, y in spray], fill=(250, 254, 255, int(255 * sk)))
    return img


# ------------------------------------------------------------------ the lighthouse beam and the gulls

BEAM = 140  # the beam's reach; its sprite is 2*BEAM square with the lamp in the middle (SailingBackdrop.BeamR)
LIGHTHOUSE = (372, HZ - 66)  # the lamp, in scene px (SailingBackdrop.LampX/Y)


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


def picture(scene, look, sea, ships, kind="ship", sail=None, chore=None):
    """The scene put together as SailingBackdrop does. sea: the scene's frame; ships: every boats() sheet; kind None: no
    vessel."""
    from .sail_vessels import CX, VH, VW, WL
    storm, moored = scene == "edge", scene == "moored"
    img = sky(look, storm, True)
    img.alpha_composite(sea)
    if kind:
        sail = (0 if moored else SAILS - 1) if sail is None else sail
        own = scene + "_" if scene in own_light() else ""
        x, y = MOORED if moored else SEA
        name = "%s_%s%s" % (kind, own, look)
        row = 2 if sail > 1 else 0
        img.alpha_composite(ships["mirror_" + name].crop((0, row * MIRROR_H, VW, (row + 1) * MIRROR_H)).crop((0, 0, VW, H - y - 1)), (x - CX, y + 1))
        if not moored:
            img.alpha_composite(tinted(wake(kind, 0), TINT[look]), (x - WAKE_X, y - WAKE_Y))
        img.alpha_composite(ships["vessel_" + name].crop((0, sail * VH, VW, (sail + 1) * VH)), (x - CX, y - WL))
        lamp = vessel_lights(kind)
        lamp.putalpha(lamp.getchannel("A").point(lambda v: int(v * max(LAMPS[look], .75 if own else 0))))
        img.alpha_composite(lamp, (x - CX, y - WL))
    if moored:
        img.alpha_composite(pier(look))
        lamp = pier_lamp()
        lamp.putalpha(lamp.getchannel("A").point(lambda v: int(v * LAMPS[look])))
        for lx, ly in PIER_LAMPS:
            img.alpha_composite(lamp, (lx - LAMP_SPRITE // 2, ly - LAMP_SPRITE // 2))
        from . import dock_quay, sail_places
        img.alpha_composite(tinted(cat(True), TINT[look]), sail_places.CAT)
        if chore:
            img.alpha_composite(tinted(dock_quay.quay(), TINT[look]))
            img.alpha_composite(tinted(dock_quay.chore(chore, 3), TINT[look]))
    img.alpha_composite(vignette())
    return img


def build(blur_px, seas):
    """seas: (scene, look) -> its still frame (living_sailing.py). Returns the harbour by day, as a still."""
    from . import dock_quay, jobs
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
        save(pier(look), "pier_" + look)
    for (scene, look), img in seas.items():
        save(img, "sea_%s_%s" % (scene, look))
    save(crests(), "crests")
    for f in range(GLITTER_FRAMES):
        save(glitter(f), "glitter_%d" % f)
    save(vignette(), "vignette")
    save(beam(), "beam")
    save(pier_lamp(), "pier_lamp")
    for f in range(2):
        save(gull(f), "gull_%d" % f)
        save(cat(f), "cat_%d" % f)
    for storm in (False, True):
        for i, c in enumerate(clouds(storm)):
            save(c["body"], "cloud_%s%d" % ("storm_" if storm else "", i))
            if c["rim"] is not None:
                save(c["rim"], "cloud_rim_%d" % i)
    with open(os.path.join(d, "clouds.txt"), "w") as f:
        f.write(clouds_spec())
    ships = {}
    for sheets in jobs.run([(boats, kind) for kind in KINDS]):
        ships.update(sheets)
    for name, img in ships.items():
        save(img, name)
    for kind in KINDS:
        save(vessel_lights(kind), "lights_" + kind)
        save(grid([wake(kind, f) for f in range(WAKE_FRAMES)]), "wake_" + kind)
    save(dock_quay.quay(), "quay")
    for node_id in dock_quay.CHORES:
        for f in range(dock_quay.FRAMES):
            save(dock_quay.chore(node_id, f), "chore_%s_%d" % (node_id, f))
    db = os.path.join(ART, "BackdropBlur")
    for scene in dict.fromkeys(s for s, _ in seas):
        # The cards' frosted glass: the scenery only. The vessel moves (and is whichever you sail), so a still one
        # blurred behind every card read as a second, stuck scene over the live one.
        img = sky("day", scene == "edge", True)
        img.alpha_composite(seas[scene, "day"])
        if scene == "moored":
            img.alpha_composite(pier("day"))
        img.alpha_composite(vignette())
        img.filter(ImageFilter.GaussianBlur(blur_px)).save(os.path.join(db, "sailing%s.png" % ("" if scene == "moored" else "_" + scene)))
    os.makedirs(OUT, exist_ok=True)
    sheet(seas, ships).save(os.path.join(OUT, "voyage_sheet.png"))
    return picture("moored", "day", seas["moored", "day"], ships)


def sheet(seas, ships):
    """A contact sheet: every scene with its vessel at each look (out/voyage_sheet.png)."""
    from .sail_places import P
    pad = 12
    img = Image.new("RGBA", (pad + 4 * (W + pad), pad + len(P) * (H + pad)), (18, 16, 14, 255))
    for (scene, look), sea in seas.items():
        at = (pad + LOOKS.index(look) * (W + pad), pad + list(P).index(scene) * (H + pad))
        img.alpha_composite(picture(scene, look, sea, ships, P[scene]["boat"]), at)
    return img


def daylight_sky_hex():
    """Every sky colour drawn here, for the build check against DayLight.cs (the looks must match)."""
    return [c for look in LOOKS for c in SKY[look]]
