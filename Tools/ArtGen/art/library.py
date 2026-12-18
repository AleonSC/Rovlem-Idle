"""Inscription's mystical library (mockups/inscription-magic):

- the skill backdrop (Backdrops/inscription): bookshelves floor to ceiling around three tall arched windows, a gallery
  rail, a ladder, a rune rug and floating motes; books fly across it (BackdropFx "book" lanes, strips flybook_<n>);
- day and night: only the windows change (their sky, the sun or moon crossing them) and the light rays they cast,
  which swing with it. Drawn every half hour (FRAMES); the backdrop's frames are cut down to what differs (BackdropLight/
  inscription_<nn>, laid over it by SkillPanel), the animation bar's are whole tiles (Anim/bglight_inscription_<nn>,
  swapped and cross-faded by WorkScene). Both blend by WindowLight.cs from DayLight's hour;
- making something at the scribe's desk (anim.py desk_clips): while working, rune rings turn round the tablet, a column
  of light rises off it, sparks spiral up and a point of light traces it, all in the glyph's colour; done: a flash,
  a ring of light spreading out and a shower of sparks.
"""

import math
import random

from PIL import Image, ImageDraw

from .core import hexc

# The windows are drawn every half hour of the day (FRAMES, files <prefix>_00 .. _47; WindowLight.cs cross-fades the two
# the hour falls between). The sky's looks blend at DayLight.cs's key hours; the sun is up from SUN_UP to SUN_DOWN and
# arcs across each window from its sill on the left to its sill on the right, the moon likewise through the night.
FRAMES = 48
NOON = FRAMES // 2  # the frame drawn as the base (and shown when day and night are off)
KEY_HOURS = [0, 4.5, 6, 8, 17, 18.75, 20.5, 24]  # DayLight.KeyHours / KeyLooks
KEY_LOOKS = ["night", "night", "dawn", "day", "day", "dusk", "night", "night"]
SUN_UP, SUN_DOWN = 5.5, 19.5  # DayNight.SunUp / SunDown
# Per look: window sky (top, bottom), ray colour, ray strength, sun/moon colour, room dimming (alpha).
SKY = {
    "night": (("#0c1020", "#1b223c"), (150, 175, 255), 0.45, "#e0e4f4", 70),
    "dawn": (("#7a5c92", "#f2b27a"), (255, 190, 160), 0.8, "#ffc060", 0),
    "day": (("#6a9fd6", "#bcd8ec"), (255, 244, 210), 1.0, "#ffd84a", 0),
    "dusk": (("#6b3a6e", "#f09050"), (255, 160, 90), 0.85, "#ff9040", 0),
}
BOOKS = ["#7a2a2a", "#2a4a6a", "#3a5a2a", "#6a5a2a", "#4a2a5a", "#8a6a3a", "#2a5a5a", "#5a2a3a"]
ARCANE = "#6f86d6"  # Inscription's colour: the magic for things that aren't glyphs (parchment, staffs)


def frame_hour(i):
    return i * 24.0 / FRAMES


class Light:
    """The windows at an hour: the sky's colours, the light's colour and strength, the room's dimming, and where the
    sun or moon is on its arc (p 0..1, left sill to right sill)."""

    def __init__(self, hour):
        k = 0
        while k < len(KEY_HOURS) - 2 and KEY_HOURS[k + 1] <= hour:
            k += 1
        t = min(1.0, max(0.0, (hour - KEY_HOURS[k]) / (KEY_HOURS[k + 1] - KEY_HOURS[k])))
        a, b = SKY[KEY_LOOKS[k]], SKY[KEY_LOOKS[k + 1]]
        lerp = lambda x, y: x + (y - x) * t  # noqa: E731
        col = lambda x, y: _mix(hexc(x) if isinstance(x, str) else x + (255,), hexc(y) if isinstance(y, str) else y + (255,), t)  # noqa: E731
        self.top, self.bot = col(a[0][0], b[0][0]), col(a[0][1], b[0][1])
        self.ray = col(a[1], b[1])[:3]
        self.k = lerp(a[2], b[2])
        self.orb = col(a[3], b[3])
        self.dim = int(lerp(a[4], b[4]))
        self.sun = SUN_UP <= hour < SUN_DOWN
        if self.sun:
            self.p = (hour - SUN_UP) / (SUN_DOWN - SUN_UP)
        else:
            self.p = ((hour - SUN_DOWN) % 24) / (24 - SUN_DOWN + SUN_UP)
        # Low light lights the room least: the rays fade in as the sun or moon climbs off the sill.
        self.k *= 0.35 + 0.65 * math.sin(math.pi * self.p)


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def _arch(size, box):
    """A tall window's shape: a rectangle with a round top."""
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = box
    r = (x1 - x0) // 2
    d.rectangle([x0, y0 + r, x1, y1], fill=255)
    d.pieslice([x0, y0, x1, y0 + 2 * r], 180, 360, fill=255)
    return m


def window(img, box, light, rng, frame=2, big=True):
    """Fills `box` with the sky at `light` (a Light) and the sun or crescent moon on its arc, then the leads and a stone
    frame. The orb is clipped by the window, so it rises from behind the sill and sets behind the other side."""
    x0, y0, x1, y1 = box
    sky = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sky)
    for y in range(y0, y1 + 1):
        sd.line([(x0, y), (x1, y)], fill=_mix(light.top, light.bot, (y - y0) / max(1, y1 - y0)))
    if not light.sun:
        for _ in range(7 if big else 3):
            sd.point((rng.randint(x0 + 1, x1 - 1), rng.randint(y0 + 2, y1 - 2)), fill=hexc("#c8d0f0"))
    r = (3 if big else 1) if not light.sun else (4 if big else 2)
    w, h = x1 - x0, y1 - y0
    ox = int(round(x0 + light.p * w))
    oy = int(round(y1 + r - math.sin(math.pi * light.p) * (h - 3 * r)))  # below the sill at either end
    if light.sun:
        sd.ellipse([ox - r - 2, oy - r - 2, ox + r + 2, oy + r + 2], fill=light.orb[:3] + (90,))
        sd.ellipse([ox - r, oy - r, ox + r, oy + r], fill=light.orb)
    else:
        sd.ellipse([ox - r, oy - r, ox + r, oy + r], fill=light.orb)
        by = min(y1, max(y0, oy))
        sd.ellipse([ox - r + 2, oy - r - 1, ox + r + 2, oy + r - 1], fill=_mix(light.top, light.bot, (by - y0) / max(1, h)))  # the bite
    img.paste(sky, (0, 0), _arch(img.size, box))
    d = ImageDraw.Draw(img)
    cx = (x0 + x1) // 2
    r = (x1 - x0) // 2
    d.arc([x0 - frame, y0 - frame, x1 + frame, y0 + 2 * r + frame], 180, 360, fill=hexc("#5a5068"), width=frame)
    d.rectangle([x0 - frame, y0 + r, x0 - 1, y1], fill=hexc("#5a5068"))
    d.rectangle([x1 + 1, y0 + r, x1 + frame, y1], fill=hexc("#5a5068"))
    d.rectangle([x0 - frame - 1, y1 + 1, x1 + frame + 1, y1 + 2], fill=hexc("#6a6078"))  # sill
    d.line([(cx, y0 + 1), (cx, y1)], fill=hexc("#3a3040"))
    for yy in range(y0 + r + 4, y1, max(6, (y1 - y0) // 4)):
        d.line([(x0, yy), (x1, yy)], fill=hexc("#3a3040"))


def rays(img, box, light, floor_y, lean=0.9, fan=1.0):
    """Light shafts from the window down to the floor, leaning away from the sun or moon (to the right in the morning,
    straight down at its height, to the left in the evening), a pool of it on the floor and dust drifting in it."""
    rgb, k = light.ray, light.k
    lean *= (0.5 - light.p) * 2
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    top = y0 + (x1 - x0) // 2
    drop = floor_y - top
    dx = int(drop * lean)
    for a, b, alpha in ((0.0, 0.33, 50), (0.38, 0.62, 66), (0.67, 1.0, 46)):
        ax, bx = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b
        spread = (bx - ax) * 0.6 * fan
        d.polygon([(ax, top), (bx, top), (bx + dx + spread, floor_y), (ax + dx - spread, floor_y)], fill=rgb + (int(alpha * k),))
    cx = (x0 + x1) // 2 + dx
    w = (x1 - x0) * 1.4
    d.ellipse([cx - w, floor_y - 2, cx + w, floor_y + 5], fill=rgb + (int(40 * k),))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    rnd = random.Random(x0)
    for _ in range(int(10 * fan)):
        t = rnd.random()
        d.point((int(x0 + rnd.random() * (x1 - x0) + dx * t), int(top + t * drop)), fill=rgb + (int(150 * k),))


def _shelf(d, x0, x1, y0, y1, rng, row=20):
    d.rectangle([x0, y0, x1, y1], fill=hexc("#3a2414"))
    d.rectangle([x0, y0, x1, y0 + 2], fill=hexc("#5a3a20"))
    for sy in range(y0 + 4, y1 - row + 2, row):
        d.rectangle([x0 + 2, sy, x1 - 2, sy + row - 4], fill=hexc("#1a100a"))
        x = x0 + 3
        while x < x1 - 4:
            w, h = rng.randint(2, 4), rng.randint(row - 10, row - 5)
            if rng.random() < 0.08:  # a book leaning over
                d.polygon([(x, sy + row - 5), (x + 2, sy + row - 5), (x + 6, sy + row - 2 - h), (x + 4, sy + row - 2 - h)], fill=hexc(rng.choice(BOOKS)))
                x += 6
                continue
            d.rectangle([x, sy + row - 4 - h, x + w - 1, sy + row - 5], fill=hexc(rng.choice(BOOKS)))
            d.point((x, sy + row - 2 - h), fill=hexc("#c8a050"))
            if rng.random() < 0.12:
                d.point((x + w // 2, sy + row - 6 - h // 2), fill=hexc("#a8b8f0"))  # a rune-marked spine
            x += w + (2 if rng.random() < 0.1 else 0)
        d.rectangle([x0 + 1, sy + row - 4, x1 - 1, sy + row - 3], fill=hexc("#6a4426"))


def _glow(img, cx, cy, rgb, r):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k, a in ((1.0, 10), (0.65, 16), (0.35, 26)):
        d.ellipse([cx - r * k, cy - r * k, cx + r * k, cy + r * k], fill=rgb + (a,))
    img.alpha_composite(layer)


# ------------------------------------------------------------------ the skill backdrop (432x150)

WINDOWS = [(70, 22, 98, 104), (202, 14, 230, 104), (334, 22, 362, 104)]
FLOOR = 132
# Flying books: (lane y, strip) for BackdropFx's "book" lines.
BOOK_LANES = [(30, 0), (52, 1), (74, 2), (40, 3)]


def backdrop(hour, W, H):
    """The library at an hour, before backdrop_kit.finish (the base is noon; the others differ only in the windows'
    light and the room's dimming at night)."""
    light = Light(hour)
    rng = random.Random(7)
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=hexc("#241e2c"))
    edges = [0] + [v for w in WINDOWS for v in (w[0] - 6, w[2] + 6)] + [W]
    for a, b in zip(edges[::2], edges[1::2]):
        _shelf(d, a, b, 6, FLOOR, rng)
    for w in WINDOWS:  # stone wall round each window
        d.rectangle([w[0] - 6, 0, w[2] + 6, FLOOR], fill=hexc("#2e2838"))
        for yy in range(2, FLOOR, 8):
            d.line([(w[0] - 6, yy), (w[2] + 6, yy)], fill=hexc("#262030"))
        window(img, w, light, random.Random(w[0]))
        d = ImageDraw.Draw(img)
    d.rectangle([0, 4, W, 6], fill=hexc("#6a4426"))  # gallery rail
    for lx in (150, 160):  # the ladder
        d.line([(lx, 8), (lx - 8, FLOOR)], fill=hexc("#7a5430"), width=2)
    for k in range(10):
        y = 14 + k * 12
        off = 8 * (y - 8) / (FLOOR - 8)
        d.line([(150 - off, y), (160 - off, y)], fill=hexc("#7a5430"))
    d.rectangle([0, FLOOR, W, H], fill=hexc("#1c1620"))  # floorboards and a rune-woven rug
    for x in range(0, W, 18):
        d.line([(x, FLOOR), (x - 6, H)], fill=hexc("#16121a"))
    d.line([(0, FLOOR), (W, FLOOR)], fill=hexc("#3a2e3e"))
    d.ellipse([W // 2 - 60, FLOOR + 4, W // 2 + 60, FLOOR + 16], fill=hexc("#2e2448"))
    d.ellipse([W // 2 - 50, FLOOR + 6, W // 2 + 50, FLOOR + 14], outline=hexc(ARCANE))
    for w in WINDOWS:
        rays(img, w, light, FLOOR + 4)
    for _ in range(18):  # motes of magic floating in the air
        x, y = rng.randint(10, W - 10), rng.randint(14, FLOOR - 8)
        _glow(img, x, y, (140, 160, 240), 4)
        ImageDraw.Draw(img).point((x, y), fill=hexc("#c8d4ff"))
    if light.dim:  # the room dims with the light outside
        img.alpha_composite(Image.new("RGBA", (W, H), (8, 10, 30, light.dim)))
    return img


def light_overlays(looks):
    """looks: the finished backdrop at each frame. Each cut down to the pixels where any frame differs from another
    (the windows and their light, the room where night dims it), see-through elsewhere."""
    w, h = looks[0].size
    pix = [im.load() for im in looks]
    mask = Image.new("L", (w, h), 0)
    mp = mask.load()
    for y in range(h):
        for x in range(w):
            p0 = pix[0][x, y]
            if any(p[x, y] != p0 for p in pix[1:]):
                mp[x, y] = 255
    out = []
    for im in looks:
        o = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        o.paste(im, (0, 0), mask)
        out.append(o)
    return out


def book_frame(col, flap):
    """A flying book, 24x24: an open book flapping its covers like wings (4 frames), pages glinting, a trail behind."""
    f = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(f)
    x, y = 14, 10
    c = hexc(col)
    dk = tuple(int(v * 0.6) for v in c[:3]) + (255,)
    lift = (-6, -2, 2, -2)[flap]
    for k in range(1, 3):  # trail
        d.point((x - 9 - k * 3, y + 3 + (k + flap) % 2), fill=(170, 190, 255, 200 - k * 60))
    for s in (-1, 1):  # covers
        d.polygon([(x, y), (x + s * 8, y + lift), (x + s * 9, y + lift + 4), (x, y + 4)], fill=c)
        d.line([(x + s * 8, y + lift), (x + s * 9, y + lift + 4)], fill=dk)
        d.polygon([(x, y + 1), (x + s * 7, y + lift + 1), (x + s * 7, y + lift + 2), (x, y + 2)],
                  fill=hexc("#f0e8d0") if s < 0 else hexc("#ddd4bc"))
        d.point((x + s * 4, y + 1 + lift // 2), fill=hexc("#8aa0f0"))  # a glowing letter
    d.line([(x, y), (x, y + 4)], fill=hexc("#2a1a10"))
    return f


def book_strips():
    """flybook_<n> for each lane: 4 flap frames in that book's colour."""
    return [[book_frame(BOOKS[(n * 3) % len(BOOKS)], k) for k in range(4)] for n in range(len(BOOK_LANES))]


# ------------------------------------------------------------------ the animation bar (128x48)

BAR_WINDOW = (58, 7, 72, 30)


def bar(base, hour):
    """The bar's scriptorium (anim.py background_inscription, `base`) with its arched window at an hour."""
    light = Light(hour)
    img = base.copy()
    d = ImageDraw.Draw(img)
    d.rectangle([56, 4, 74, 30], fill=hexc("#25243a"))  # the wall behind the window
    window(img, BAR_WINDOW, light, random.Random(3), frame=1, big=False)
    rays(img, BAR_WINDOW, light, img.height - 6, lean=1.1, fan=0.7)
    return img


# ------------------------------------------------------------------ making something at the desk

RUNES = [((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 0), (1, 1)), ((0, 1), (1, 0)), ((0, 0), (1, 1)), ((0, 0), (0, 1), (1, 0))]


def rune_ring(f, cx, cy, rx, ry, turn, col, alpha=255, runes=8):
    """A flat magic circle seen from the side: a double ellipse with little runes turning round it."""
    d = ImageDraw.Draw(f)
    c = hexc(col)[:3]
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=c + (alpha,))
    d.ellipse([cx - rx + 2, cy - ry + 1, cx + rx - 2, cy + ry - 1], outline=c + (alpha // 3,))
    for k in range(runes):
        a = turn + k * 2 * math.pi / runes
        x, y = int(round(cx + math.cos(a) * (rx + 1))), int(round(cy + math.sin(a) * (ry + 1)))
        front = math.sin(a) > 0
        for px, py in RUNES[k % len(RUNES)]:
            d.point((x + px, y + py - 1), fill=(255, 255, 255, alpha) if front else c + (alpha * 2 // 3,))


def _motes(f, cx, cy, t, col, n=10, seed=1):
    d = ImageDraw.Draw(f)
    rnd = random.Random(seed)
    for k in range(n):
        p = (t / 8.0 + rnd.random()) % 1.0
        a = p * 4 * math.pi + k
        d.point((int(cx + math.cos(a) * (6 - 3 * p)), int(cy - p * 18)), fill=hexc(col)[:3] + (int(255 * (1 - p)),))


def magic_desk(desk_frame, burst, pivot, item, col, t, done=-1):
    """Frame t (0..7) of the working loop, or `done` 0..3 of the finish. desk_frame/burst/pivot come from anim.py."""
    cx, base = pivot
    f = desk_frame(item, glow=0.25 + 0.25 * math.sin(t / 8.0 * 2 * math.pi) if done < 0 else 1.0)
    out = Image.new("RGBA", f.size, (0, 0, 0, 0))
    gx, gy = cx - 2, base - 19
    rgb = hexc(col)[:3]
    halo = Image.new("RGBA", f.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    r = 9 + (t % 2) if done < 0 else 10 + done * 4
    for k, a in ((1.0, 40), (0.6, 70)):
        hd.ellipse([gx - r * k, gy - r * k, gx + r * k, gy + r * k], fill=rgb + (a if done < 0 else max(0, a - done * 15),))
    out.alpha_composite(halo)
    rune_ring(out, gx, base - 12, 15, 4, t * math.pi / 8, col, 255)  # on the desk top
    out.alpha_composite(f)
    rune_ring(out, gx, gy - 10, 8, 2, -t * math.pi / 6, col, 220, runes=5)  # above the tablet
    d = ImageDraw.Draw(out)
    if done < 0:
        for yy in range(gy - 22, gy - 6):  # a thin column of light rising off the tablet
            d.point((gx, yy), fill=rgb + (int(200 * (yy - gy + 22) / 16),))
            if (yy + t) % 4 == 0:
                d.point((gx, yy), fill=(255, 255, 255, 230))
        _motes(out, gx, gy, t, col)
        a = t * math.pi / 4  # the point of light tracing the glyph
        ImageDraw.Draw(out).point((int(gx + math.cos(a) * 3), int(gy + math.sin(a) * 3)), fill=(255, 255, 255, 255))
    else:
        rr = 6 + done * 6
        d.ellipse([gx - rr, gy - rr // 2, gx + rr, gy + rr // 2], outline=rgb + (255 - done * 60,))
        if done == 0:
            d.ellipse([gx - 4, gy - 4, gx + 4, gy + 4], fill=(255, 255, 255, 200))
        burst(out, gx, gy, done + 1, [hexc("#ffffff"), hexc(col), hexc("#c8d4ff")], n=12, speed=2.6, grav=-0.15, size=1, seed=9)
    return out
