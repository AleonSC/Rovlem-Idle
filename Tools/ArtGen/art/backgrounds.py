"""The Background cosmetics (scenes in background_scenes.py) and two small wall tiles."""

import os
import random

import numpy as np
from PIL import Image, ImageDraw

from . import jobs
from .background_scenes import H, SCENES, W
from .core import ART, OUT, font, hexc, shade

FRAMES, COLS = 24, 6  # a loop's sheet is 3840x1680: within the 4096 px PixelArtImporter allows
COLOURS = 256
THUMB = (240, 158)
LOOP = "cosmetic_"  # Art/BackdropFx/cosmetic_<id>; backdrop_fx.build leaves these alone


def _noise(img, rng, amount, chance=1.0):
    """Darken or lighten single pixels a little (stone grain)."""
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if rng.random() < chance:
                px[x, y] = shade(px[x, y], 1 + rng.uniform(-amount, amount))


def tile_keep_wall(rng):
    img = Image.new("RGBA", (32, 16), hexc("#1a1410"))
    d = ImageDraw.Draw(img)
    cols = ["#4a352a", "#3f2d23", "#523b2e", "#46322a"]
    bricks = [(0, 0, 15, 7), (16, 0, 31, 7), (-8, 8, 7, 15), (8, 8, 23, 15), (24, 8, 39, 15)]
    for i, (x0, y0, x1, y1) in enumerate(bricks):
        c = hexc(cols[i % 4])
        for dx in (0, -32, 32):
            d.rectangle([x0 + dx + 1, y0 + 1, x1 + dx - 1, y1 - 1], fill=c)
            d.line([x0 + dx + 1, y0 + 1, x1 + dx - 1, y0 + 1], fill=shade(c, 1.15))
    _noise(img, rng, 0.05, 0.3)
    return img


def tile_embers(rng):
    img = Image.new("RGBA", (32, 32), hexc("#1a0f0b"))
    _noise(img, rng, 0.08, 0.3)
    for _ in range(6):
        img.putpixel((rng.randrange(32), rng.randrange(32)), hexc(rng.choice(["#3a1a10", "#4a2210"])))
    return img


# Seamless tiles for the keep doors and the title screen (wall), and the launch splash (embers): Art/Ui/<name>.
TILES = {"tile_keep_wall": (tile_keep_wall, "bg_keep_wall"), "tile_embers": (tile_embers, "bg_embers")}


def _palette(img):
    """COLOURS colours for a picture, counting each of its colours by the root of how often it shows: small bright
    things (a flame, a star, a lit window) keep theirs among all the dark stone."""
    px = np.asarray(img).reshape(-1, 3).astype(np.int64)
    colours, counts = np.unique(px[:, 0] << 16 | px[:, 1] << 8 | px[:, 2], return_counts=True)
    v = np.repeat(colours, np.ceil(np.sqrt(counts)).astype(int))
    v = np.stack([v >> 16, v >> 8 & 255, v & 255], axis=1).astype(np.uint8)
    return Image.fromarray(v[None]).quantize(COLOURS, dither=Image.Dither.NONE)


def _write(bid):
    """One background: its still, its preview and, if it moves, its loop. Returns the still."""
    draw, fps = SCENES[bid]
    n = FRAMES if fps else 1
    sheet = Image.new("RGB", (W * (COLS if fps else 1), H * (n // COLS if fps else 1)))
    for i in range(n):
        frame = draw(i / n)
        if i == 0:
            frame.resize(THUMB, Image.BOX).save(os.path.join(ART, "Backgrounds", "Thumbs", bid + ".png"))
        sheet.paste(frame, (i % COLS * W, i // COLS * H))
    sheet = sheet.quantize(palette=_palette(sheet), dither=Image.Dither.NONE)  # one palette for every frame, so nothing still shimmers
    still = sheet.crop((0, 0, W, H))
    still.save(os.path.join(ART, "Backgrounds", bid + ".png"), optimize=True)
    if fps:
        fx = os.path.join(ART, "BackdropFx", LOOP + bid)
        sheet.save(fx + ".png", optimize=True)
        with open(fx + ".txt", "w") as out:
            out.write("# Made by Tools/ArtGen/art/backgrounds.py: the moving Background cosmetic %s.\n" % bid)
            out.write("scene %d %d\nloop %s 0 0 %d %d %d\n" % (W, H, LOOP + bid, fps, FRAMES, COLS))
    return still.convert("RGB")


def backgrounds():
    """Art/Backgrounds/<cosmetic id> (the still scene), Art/Backgrounds/Thumbs/<id> (its preview in the shop and
    Appearance), Art/BackdropFx/cosmetic_<id> (the moving ones' loop: BackgroundScene.cs) and out/backgrounds_sheet.png."""
    for d in ("Backgrounds", os.path.join("Backgrounds", "Thumbs"), "BackdropFx", "Ui"):
        os.makedirs(os.path.join(ART, d), exist_ok=True)
    for name, (fn, seed) in TILES.items():
        fn(random.Random(seed)).save(os.path.join(ART, "Ui", name + ".png"))
    stills = jobs.run([(_write, bid) for bid in SCENES])
    os.makedirs(OUT, exist_ok=True)
    pad, cols = 18, 3
    rows = (len(stills) + cols - 1) // cols
    sheet = Image.new("RGB", (pad + cols * (W + pad), 60 + rows * (H + 40)), hexc("#12100e")[:3])
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 16), "Background cosmetics", font=font(22, True), fill=hexc("#d9ad55")[:3])
    for i, (bid, img) in enumerate(zip(SCENES, stills)):
        x, y = pad + (i % cols) * (W + pad), 60 + (i // cols) * (H + 40)
        sheet.paste(img, (x, y))
        dr.text((x, y + H + 6), bid, font=font(13), fill=hexc("#a8977e")[:3])
    path = os.path.join(OUT, "backgrounds_sheet.png")
    sheet.save(path)
    print(path)
