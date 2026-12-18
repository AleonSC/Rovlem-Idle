"""Mockup: Inscription looks more magical.
1. glyph-making at the desk: a turning rune circle, ink drawn in light, motes spiralling up, a flash when it is done;
2. the skill backdrop becomes a mystical library: bookshelves floor to ceiling, tall windows, flying books;
3. day/night on the backdrop and the animation bar: only the windows change (sky, sun/moon) and cast light rays.
Run: python3 mockups/inscription-magic/make.py"""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))

from PIL import Image, ImageDraw  # noqa: E402

import anim  # noqa: E402
from art import backdrops  # noqa: E402
from art.backdrop_kit import H, W, finish  # noqa: E402
from art.core import font, hexc  # noqa: E402
from art.inscription import GLYPHS  # noqa: E402

LOOKS = ["night", "dawn", "day", "dusk"]
# Per look: window sky (top, bottom), ray colour + strength, sun/moon colour, star count.
SKY = {
    "night": (("#0c1020", "#1b223c"), (150, 175, 255), 0.45, "#e0e4f4", 7),
    "dawn": (("#7a5c92", "#f2b27a"), (255, 190, 160), 0.8, "#ffe0a0", 0),
    "day": (("#6a9fd6", "#bcd8ec"), (255, 244, 210), 1.0, "#fff6d0", 0),
    "dusk": (("#6b3a6e", "#f09050"), (255, 160, 90), 0.85, "#ffb070", 0),
}
BOOKS = ["#7a2a2a", "#2a4a6a", "#3a5a2a", "#6a5a2a", "#4a2a5a", "#8a6a3a", "#2a5a5a", "#5a2a3a"]


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def arch_mask(size, box):
    """A tall window shape: a rectangle with a round top."""
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = box
    r = (x1 - x0) // 2
    d.rectangle([x0, y0 + r, x1, y1], fill=255)
    d.pieslice([x0, y0, x1, y0 + 2 * r], 180, 360, fill=255)
    return m


def window(img, box, look, rng, frame=2, mullion="#3a3040", big=True):
    """Fills `box` with the look's sky (sun or moon, stars), then leads and a stone frame."""
    (top, bot), _, _, orb, stars = SKY[look]
    x0, y0, x1, y1 = box
    sky = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sky)
    for y in range(y0, y1 + 1):
        sd.line([(x0, y), (x1, y)], fill=mix(hexc(top), hexc(bot), (y - y0) / max(1, y1 - y0)))
    cx = (x0 + x1) // 2
    if look == "night":
        for _ in range(stars):
            sd.point((rng.randint(x0 + 1, x1 - 1), rng.randint(y0 + 2, y1 - 2)), fill=hexc("#c8d0f0"))
        r = 3 if big else 1
        sd.ellipse([cx - r - 5, y0 + 10, cx + r - 5, y0 + 10 + 2 * r], fill=hexc(orb))
        sd.ellipse([cx - r - 3, y0 + 9, cx + r - 3, y0 + 9 + 2 * r], fill=hexc(top))  # crescent
    else:
        r = 4 if big else 2
        oy = {"dawn": y1 - 2 * r - 3, "day": y0 + 6, "dusk": y1 - 2 * r - 5}[look]
        ox = cx + (x1 - x0) // 4
        sd.ellipse([ox - r - 2, oy - 2, ox + r + 2, oy + 2 * r + 2], fill=hexc(orb)[:3] + (90,))
        sd.ellipse([ox - r, oy, ox + r, oy + 2 * r], fill=hexc(orb))
    img.paste(sky, (0, 0), arch_mask(img.size, box))
    d = ImageDraw.Draw(img)
    r = (x1 - x0) // 2
    d.arc([x0 - frame, y0 - frame, x1 + frame, y0 + 2 * r + frame], 180, 360, fill=hexc("#5a5068"), width=frame)
    d.rectangle([x0 - frame, y0 + r, x0 - 1, y1], fill=hexc("#5a5068"))
    d.rectangle([x1 + 1, y0 + r, x1 + frame, y1], fill=hexc("#5a5068"))
    d.rectangle([x0 - frame - 1, y1 + 1, x1 + frame + 1, y1 + 2], fill=hexc("#6a6078"))  # sill
    d.line([(cx, y0 + 1), (cx, y1)], fill=hexc(mullion))
    for yy in range(y0 + r + 4, y1, max(6, (y1 - y0) // 4)):
        d.line([(x0, yy), (x1, yy)], fill=hexc(mullion))


def rays(img, box, look, floor_y, lean=0.55, fan=1.0):
    """Light shafts from the window down to the floor, leaning away from the light, with drifting dust."""
    _, rgb, k, _, _ = SKY[look]
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    top = y0 + (x1 - x0) // 2
    drop = floor_y - top
    dx = int(drop * lean)
    for i, (a, b, alpha) in enumerate(((0.0, 0.33, 50), (0.38, 0.62, 66), (0.67, 1.0, 46))):
        ax, bx = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b
        spread = (bx - ax) * 0.6 * fan
        d.polygon([(ax, top), (bx, top), (bx + dx + spread, floor_y), (ax + dx - spread, floor_y)], fill=rgb + (int(alpha * k),))
    # pool of light on the floor
    cx = (x0 + x1) // 2 + dx
    w = (x1 - x0) * 1.4
    d.ellipse([cx - w, floor_y - 2, cx + w, floor_y + 5], fill=rgb + (int(40 * k),))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    rnd = random.Random(x0)
    for _ in range(int(10 * fan)):  # dust motes in the beam
        t = rnd.random()
        y = top + t * drop
        x = x0 + rnd.random() * (x1 - x0) + dx * t
        d.point((int(x), int(y)), fill=rgb + (int(150 * k),))


def shelf(d, x0, x1, y0, y1, rng, row=20):
    d.rectangle([x0, y0, x1, y1], fill=hexc("#3a2414"))
    d.rectangle([x0, y0, x1, y0 + 2], fill=hexc("#5a3a20"))
    for sy in range(y0 + 4, y1 - row + 2, row):
        d.rectangle([x0 + 2, sy, x1 - 2, sy + row - 4], fill=hexc("#1a100a"))
        x = x0 + 3
        while x < x1 - 4:
            w, h = rng.randint(2, 4), rng.randint(row - 10, row - 5)
            if rng.random() < 0.08:  # a book leaning over
                c = hexc(rng.choice(BOOKS))
                d.polygon([(x, sy + row - 5), (x + 2, sy + row - 5), (x + 6, sy + row - 5 - h + 3), (x + 4, sy + row - 5 - h + 3)], fill=c)
                x += 6
                continue
            c = hexc(rng.choice(BOOKS))
            d.rectangle([x, sy + row - 4 - h, x + w - 1, sy + row - 5], fill=c)
            d.point((x, sy + row - 4 - h + 2), fill=hexc("#c8a050"))
            if rng.random() < 0.12:
                d.point((x + w // 2, sy + row - 6 - h // 2), fill=hexc("#a8b8f0"))  # a rune-marked spine
            x += w + (2 if rng.random() < 0.1 else 0)
        d.rectangle([x0 + 1, sy + row - 4, x1 - 1, sy + row - 3], fill=hexc("#6a4426"))


def flying_book(img, x, y, col, flap, rng_seed=0):
    """An open book flapping its covers like wings, pages glinting, a sparkling blue trail."""
    d = ImageDraw.Draw(img)
    c, dk = hexc(col), tuple(int(v * 0.6) for v in hexc(col)[:3]) + (255,)
    lift = (-6, -2, 2, -2)[flap % 4]
    for k in range(1, 6):  # trail
        d.point((x - 6 - k * 4, y + 3 + (k + flap) % 3 - 1), fill=(170, 190, 255, 200 - k * 34))
    for s in (-1, 1):  # covers (wings)
        d.polygon([(x, y), (x + s * 10, y + lift), (x + s * 11, y + lift + 5), (x, y + 5)], fill=c)
        d.line([(x + s * 10, y + lift), (x + s * 11, y + lift + 5)], fill=dk)
        d.polygon([(x, y + 1), (x + s * 9, y + lift + 1), (x + s * 9, y + lift + 3), (x, y + 3)],
                  fill=hexc("#f0e8d0") if s < 0 else hexc("#ddd4bc"))
        d.point((x + s * 5, y + 2 + lift // 2), fill=hexc("#8aa0f0"))  # a glowing letter
    d.line([(x, y), (x, y + 5)], fill=hexc("#2a1a10"))


def soft_glow(img, cx, cy, rgb, r):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k, a in ((1.0, 10), (0.65, 16), (0.35, 26)):
        rr = r * k
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgb + (a,))
    img.alpha_composite(layer)


# ------------------------------------------------------------------ the skill backdrop

def library(look, flap=0):
    rng = random.Random(7)
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=hexc("#241e2c"))
    floor = 132
    # back wall: shelves floor to ceiling, broken by three tall windows
    wins = [(70, 22, 98, 104), (202, 14, 230, 104), (334, 22, 362, 104)]
    edges = [0] + [v for w in wins for v in (w[0] - 6, w[2] + 6)] + [W]
    for a, b in zip(edges[::2], edges[1::2]):
        shelf(d, a, b, 6, floor, rng)
    for w in wins:  # stone wall around each window
        d.rectangle([w[0] - 6, 0, w[2] + 6, floor], fill=hexc("#2e2838"))
        for yy in range(2, floor, 8):
            d.line([(w[0] - 6, yy), (w[2] + 6, yy)], fill=hexc("#262030"))
        window(img, w, look, random.Random(w[0]))
        d = ImageDraw.Draw(img)
    # upper gallery rail and the ladder
    d.rectangle([0, 4, W, 6], fill=hexc("#6a4426"))
    for lx in (150, 160):
        d.line([(lx, 8), (lx - 8, floor)], fill=hexc("#7a5430"), width=2)
    for k in range(10):
        y = 14 + k * 12
        d.line([(150 - 8 * (y - 8) / (floor - 8), y), (160 - 8 * (y - 8) / (floor - 8), y)], fill=hexc("#7a5430"))
    # floor: dark boards with a rune-woven rug in the middle
    d.rectangle([0, floor, W, H], fill=hexc("#1c1620"))
    for x in range(0, W, 18):
        d.line([(x, floor), (x - 6, H)], fill=hexc("#16121a"))
    d.line([(0, floor), (W, floor)], fill=hexc("#3a2e3e"))
    d.ellipse([W // 2 - 60, floor + 4, W // 2 + 60, floor + 16], fill=hexc("#2e2448"))
    d.ellipse([W // 2 - 50, floor + 6, W // 2 + 50, floor + 14], outline=hexc("#6f86d6"))
    for w in wins:
        rays(img, w, look, floor + 4)
    # flying books and floating glyph motes
    for i, (x, y) in enumerate(((40, 40), (128, 70), (186, 28), (262, 62), (300, 34), (400, 74), (116, 26))):
        flying_book(img, x, y, BOOKS[i % len(BOOKS)], flap + i)
    d = ImageDraw.Draw(img)
    for _ in range(18):
        x, y = rng.randint(10, W - 10), rng.randint(14, floor - 8)
        soft_glow(img, x, y, (140, 160, 240), 4)
        ImageDraw.Draw(img).point((x, y), fill=hexc("#c8d4ff"))
    # night: the room is dimmer, the candles on the shelves and the motes carry the light
    if look == "night":
        dark = Image.new("RGBA", (W, H), (8, 10, 30, 70))
        img.alpha_composite(dark)
    return finish(img)


# ------------------------------------------------------------------ the animation bar

def bar(look):
    """The current bar, with the arched window showing the time of day and casting rays across the floor."""
    w, h = 128, 48
    img = anim.background_inscription(w, h)
    d = ImageDraw.Draw(img)
    d.rectangle([56, 4, 74, 30], fill=hexc("#25243a"))  # paint over the old starry window
    box = (58, 7, 72, 30)
    window(img, box, look, random.Random(3), frame=1, big=False)
    rays(img, box, look, h - 6, lean=0.9, fan=0.7)
    return img


def place_bar(look, pose, desk, scale=3, width=384):
    bg = bar(look)
    img = Image.new("RGBA", (width, 48 * scale))
    for x in range(0, width, bg.width * scale):
        img.alpha_composite(bg.resize((bg.width * scale, bg.height * scale), Image.NEAREST), (x, 0))
    x = 60
    img.alpha_composite(pose.resize((48 * scale, 48 * scale), Image.NEAREST), (x, 0))
    img.alpha_composite(desk.resize((48 * scale, 48 * scale), Image.NEAREST), (x + (48 - anim.TREE_OFFSET) * scale, 0))
    return img


# ------------------------------------------------------------------ glyph-making

RUNES = [((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 0), (1, 1)), ((0, 1), (1, 0)), ((0, 0), (1, 1)), ((0, 0), (0, 1), (1, 0))]


def rune_ring(f, cx, cy, rx, ry, turn, col, alpha=255, runes=8):
    """A flat magic circle seen from the side: a double ellipse with little runes turning around it."""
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


def motes(f, cx, cy, t, col, n=6, seed=1):
    """Sparks spiralling up around the tablet."""
    d = ImageDraw.Draw(f)
    rnd = random.Random(seed)
    for k in range(n):
        ph = rnd.random()
        p = (t / 8.0 + ph) % 1.0
        a = p * 4 * math.pi + k
        x = cx + math.cos(a) * (6 - 3 * p)
        y = cy - p * 18
        d.point((int(x), int(y)), fill=hexc(col)[:3] + (int(255 * (1 - p)),))


def magic_desk(glyph, t, done=-1):
    """Frame t of the new loop: the tablet hovers a pixel, glows in the glyph's colour, a rune ring turns under it,
    the glyph is traced in light; `done` 0..3 plays the finish: a flash, an expanding ring, a shower of runes."""
    col = GLYPHS[glyph]
    item = "glyph_" + glyph
    cx, base = anim.PIVOT
    f = anim.desk_frame(item, glow=0.25 + 0.25 * math.sin(t / 8.0 * 2 * math.pi) if done < 0 else 1.0)
    out = Image.new("RGBA", f.size, (0, 0, 0, 0))
    gx, gy = cx - 2, base - 19
    rgb = hexc(col)[:3]
    halo = Image.new("RGBA", f.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    r = 9 + (t % 2) if done < 0 else 10 + done * 4
    for k, a in ((1.0, 40), (0.6, 70)):
        hd.ellipse([gx - r * k, gy - r * k, gx + r * k, gy + r * k], fill=rgb + (a if done < 0 else max(0, a - done * 15),))
    out.alpha_composite(halo)
    rune_ring(out, gx, base - 12, 15, 4, t * math.pi / 8, col, 255)  # ring on the desk top, back half
    out.alpha_composite(f)
    rune_ring(out, gx, gy - 10, 8, 2, -t * math.pi / 6, col, 220, runes=5)
    if done < 0:  # a thin column of light rising off the tablet
        cd = ImageDraw.Draw(out)
        for yy in range(gy - 22, gy - 6):
            cd.point((gx, yy), fill=rgb + (int(200 * (yy - gy + 22) / 16),))
            if (yy + t) % 4 == 0:
                cd.point((gx, yy), fill=(255, 255, 255, 230))  # small ring above the tablet
    if done < 0:
        motes(out, gx, gy, t, col, n=10)
        # the glyph traced in light: a moving pen point of white on the tablet
        d = ImageDraw.Draw(out)
        a = t * math.pi / 4
        d.point((int(gx + math.cos(a) * 3), int(gy + math.sin(a) * 3)), fill=(255, 255, 255, 255))
    else:
        d = ImageDraw.Draw(out)
        rr = 6 + done * 6
        d.ellipse([gx - rr, gy - rr // 2, gx + rr, gy + rr // 2], outline=rgb + (255 - done * 60,))
        if done == 0:
            d.ellipse([gx - 4, gy - 4, gx + 4, gy + 4], fill=(255, 255, 255, 200))
        anim.burst(out, gx, gy, done + 1, [hexc("#ffffff"), hexc(col), hexc("#c8d4ff")], n=12, speed=2.6, grav=-0.15, size=1, seed=9)
    return out


def old_desk(glyph, t, done=-1):
    clips = anim.desk_clips("glyph_" + glyph)
    return clips["hit"][done] if done >= 0 else clips["idle"][t // 4 % 2]


def cycle(desk_fn, glyph):
    """Work loop (8 frames) then the finish (4)."""
    return [desk_fn(glyph, t) for t in range(8)] + [desk_fn(glyph, 8, k) for k in range(4)]


# ------------------------------------------------------------------ sheets

def label(dr, xy, text, size=16, col=(236, 214, 160, 255)):
    dr.text(xy, text, fill=col, font=font(size))


def main():
    out = HERE
    bgc = (18, 16, 14, 255)
    # 1. backdrop: old vs new, and the new one in all four looks
    old = finish(backdrops.BACKDROPS["inscription"](random.Random("inscription")))
    sheet = Image.new("RGBA", (40 + 2 * (W * 2 + 20), 60 + 3 * (H * 2 + 40)), bgc)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 14), "Inscription backdrop: now (left) vs mystical library (by time of day)", 20)
    tiles = [("Now", old)] + [(lk.title(), library(lk)) for lk in LOOKS]
    for i, (name, img) in enumerate(tiles):
        if img is None:
            continue
        col, row = (0, 0) if i == 0 else ((i - 1) % 2, 1 + (i - 1) // 2)
        if i == 0:
            col, row = 0, 0
        x, y = 20 + col * (W * 2 + 20), 50 + row * (H * 2 + 40)
        label(dr, (x, y), name)
        sheet.alpha_composite(img.resize((W * 2, H * 2), Image.NEAREST), (x, y + 24))
    sheet.save(os.path.join(out, "1-backdrop.png"))

    # flying books flapping
    frames = [library("day", flap=k).resize((W * 2, H * 2), Image.NEAREST) for k in range(4)]
    frames[0].save(os.path.join(out, "1-backdrop-books.gif"), save_all=True, append_images=frames[1:], duration=180, loop=0, disposal=2)

    # 2. bar: now vs the four looks, with the new glyph animation
    pose = anim.player_clips(verb="inscribe")["inscribe"][3]
    rows = [("Now", place_bar_old(pose))] + [(lk.title(), place_bar(lk, pose, magic_desk("void", 2))) for lk in LOOKS]
    sheet = Image.new("RGBA", (40 + 384, 50 + len(rows) * (144 + 34)), bgc)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 14), "Animation bar: windows by time of day", 18)
    for i, (name, img) in enumerate(rows):
        y = 46 + i * (144 + 34)
        label(dr, (20, y), name)
        sheet.alpha_composite(img, (20, y + 22))
    sheet.save(os.path.join(out, "2-bar-day-night.png"))

    # 3. glyph-making: old vs new loops, as gifs and a frame strip
    clip = anim.player_clips(verb="inscribe")["inscribe"]
    for name, fn in (("old", old_desk), ("new", magic_desk)):
        frames = []
        for glyph in ("fire", "void", "water"):
            for i, desk in enumerate(cycle(fn, glyph)):
                frames.append(place_bar("night" if name == "new" else "night", clip[i % len(clip)], desk).convert("RGB")
                              if name == "new" else place_bar_old(clip[i % len(clip)], desk).convert("RGB"))
        frames[0].save(os.path.join(out, "3-glyph-%s.gif" % name), save_all=True, append_images=frames[1:], duration=110, loop=0)
    strip = Image.new("RGBA", (20 + 12 * 152, 40 + 3 * 160), bgc)
    dr = ImageDraw.Draw(strip)
    label(dr, (20, 10), "Making a glyph: work loop (8 frames) then the finish (4)  -  fire, void, water", 18)
    for r, glyph in enumerate(("fire", "void", "water")):
        for i, f in enumerate(cycle(magic_desk, glyph)):
            cell = Image.new("RGBA", (48, 48), hexc("#25243a"))
            cell.alpha_composite(f)
            strip.alpha_composite(cell.resize((144, 144), Image.NEAREST), (20 + i * 152, 40 + r * 160))
    strip.save(os.path.join(out, "3-glyph-frames.png"))


def place_bar_old(pose, desk=None):
    bg = anim.background_inscription()
    img = Image.new("RGBA", (384, 144))
    for x in range(0, 384, 384):
        img.alpha_composite(bg.resize((384, 144), Image.NEAREST), (x, 0))
    desk = desk or anim.desk_clips("glyph_void")["idle"][0]
    img.alpha_composite(pose.resize((144, 144), Image.NEAREST), (60, 0))
    img.alpha_composite(desk.resize((144, 144), Image.NEAREST), (60 + (48 - anim.TREE_OFFSET) * 3, 0))
    return img


if __name__ == "__main__":
    main()
