"""Sheets"""

import os
from PIL import Image, ImageDraw, ImageFilter

from .core import ART, OUT, STYLES, font, hexc, render, tile
from .subjects import SAMPLE, SUBJECTS
from .underwater import underwater
from .backdrops import backdrops
from .backgrounds import backgrounds
from .cursors import cursors
from .buttons import buttons
from .construction import rooms


def sample_sheet():
    os.makedirs(OUT, exist_ok=True)
    px, pad, label_w = 128, 18, 190
    cols = len(SAMPLE)
    w = label_w + cols * (px + 24 + pad) + pad
    h = 70 + len(STYLES) * (px + 24 + pad + 22) + pad
    sheet = Image.new("RGBA", (w, h), hexc("#12100e"))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 18), "Lemrov Idle: art style test (same shapes, two renderers)", font=font(22, True), fill=hexc("#d9ad55"))
    y = 70
    for name, style in STYLES.items():
        d.text((pad, y + px / 2), "A  Pixel 32x32" if name == "pixel" else "B  Painted 128", font=font(17, True), fill=hexc("#efe3cc"))
        x = label_w
        for sid in SAMPLE:
            img = render(SUBJECTS[sid][1], style)
            sheet.alpha_composite(tile(img, px), (x, y))
            d.text((x + 4, y + px + 28), sid, font=font(13), fill=hexc("#a8977e"))
            x += px + 24 + pad
        y += px + 24 + pad + 22
    path = os.path.join(OUT, "style_sample.png")
    sheet.save(path)
    print(path)


def build(style_name):
    style = STYLES[style_name]
    sprites = []
    for sid, (folder, fn) in SUBJECTS.items():
        img = render(fn, style)
        # A subject saved under several folders (a tuple): Husbandry's animals are an item and a node of one id.
        for f in folder if isinstance(folder, tuple) else (folder,):
            d = os.path.join(ART, f)
            os.makedirs(d, exist_ok=True)
            img.save(os.path.join(d, sid + ".png"))
        sprites.append((folder if isinstance(folder, str) else folder[0], sid, img))
    contact_sheet(sprites)
    print("built %d sprites (%s)" % (len(sprites), style_name))
    ui_assets()
    title_art()
    backgrounds()
    backdrops()
    underwater()
    cursors()
    buttons()
    rooms()  # the house's room backdrops (Art/Home)
    import anim  # work-scene animation strips use these sprites
    anim.build()


# "LEMROV." wordmark (title design 2, "engraved serif"): 13 px tall caps with thick stems, thin hairlines and
# bracketed serifs, a gold ramp top to bottom, a dark outline and a 1 px drop shadow; the period is a red wax seal
# in a gold ring. Shown at whole multiples (USS). Each glyph is also saved alone so the splash can drop them in.
TITLE_GLYPHS = {
    "L": ["#####....", ".##......", ".##......", ".##......", ".##......", ".##......", ".##......",
          ".##......", ".##......", ".##......", ".##.....#", ".##....##", "#########"],
    "E": ["#########", ".##....##", ".##.....#", ".##......", ".##...#..", ".######..", ".##...#..",
          ".##......", ".##......", ".##.....#", ".##....##", ".##...###", "#########"],
    "M": ["###.......###", ".##.......##.", ".###.....###.", ".#.##...#.##.", ".#.##...#.##.", ".#..##.#..##.",
          ".#..##.#..##.", ".#...###..##.", ".#...###..##.", ".#....#...##.", ".#....#...##.", ".#........##.",
          "###......####"],
    "R": ["#######....", ".##...##...", ".##....##..", ".##....##..", ".##....##..", ".##...##...", ".######....",
          ".##..##....", ".##...##...", ".##...##...", ".##....##..", ".##....##..", "####...####"],
    "O": ["...#####...", "..##...##..", ".##.....##.", ".##.....##.", "##.......##", "##.......##", "##.......##",
          "##.......##", "##.......##", ".##.....##.", ".##.....##.", "..##...##..", "...#####..."],
    "V": ["####....###", ".##......#.", ".##......#.", "..##....#..", "..##....#..", "...##..#...", "...##..#...",
          "....##.#...", "....##.#...", ".....###...", ".....###...", "......#....", "......#...."],
    # The seal sits on the baseline: rows 6-12 of the 13.
    ".": ["", "", "", "", "", "", "..ggg..", ".gRRRg.", "gRHRRRg", "gRRRRRg", "gRRRRRd", ".gRRRd.", "..ddd.."],
}
TITLE_WORD = "LEMROV."
TITLE_GAP = 3


def _title_glyph(ch):
    """One glyph as an RGBA image: 1 px outline round it and the shadow 2 px below (width+2, 13+2+1)."""
    rows = TITLE_GLYPHS[ch]
    w = max(len(r) for r in rows)
    ramp = ["#fff0c4", "#fbdc8e", "#f3cd75", "#f3cd75", "#f3cd75", "#f3cd75", "#f3cd75", "#e8bf64", "#e3b85d",
            "#d9ad55", "#d9ad55", "#c99c46", "#b8893a"]
    seal = {"g": hexc("#d9ad55"), "d": hexc("#8a6a2c"), "R": hexc("#c4472a"), "H": hexc("#f08a62")}
    fill = {}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                fill[(x, y)] = hexc(ramp[y]) if c == "#" else seal[c]
    img = Image.new("RGBA", (w + 2, 13 + 3))
    outline, shadow = hexc("#1c1408"), hexc("#5a3f14")
    for (x, y) in fill:  # shadow first, then outline, then the letter on top
        for dy in (1, 2):
            img.putpixel((x + 1, y + 1 + dy), shadow)
    for (x, y) in fill:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                img.putpixel((x + 1 + dx, y + 1 + dy), outline)
    for (x, y), c in fill.items():
        img.putpixel((x + 1, y + 1), c)
    return img


# The title is saved TITLE_SCALE x (nearest neighbour) and imported with trilinear filtering + mipmaps (PixelArtImporter):
# the UI scales with the screen, so at a fractional scale a 1x point-filtered wordmark gets uneven, jagged pixels.
# 8 is a power of two, so every mip level is an exact box-downscale of the art.
TITLE_SCALE = 8


def _save_title(img, path):
    img.resize((img.width * TITLE_SCALE, img.height * TITLE_SCALE), Image.NEAREST).save(path)


def title_art():
    """Art/Ui/title_wordmark.png (whole word) and title_glyph_<i>.png (one per character, for the splash), at TITLE_SCALE."""
    d = os.path.join(ART, "Ui")
    glyphs = [_title_glyph(ch) for ch in TITLE_WORD]
    width = sum(g.width for g in glyphs) + TITLE_GAP * (len(glyphs) - 1) - 2 * (len(glyphs) - 1)
    word = Image.new("RGBA", (width, 16))
    x = 0
    for i, g in enumerate(glyphs):
        word.alpha_composite(g, (x, 0))
        _save_title(g, os.path.join(d, "title_glyph_%d.png" % i))
        x += g.width - 2 + TITLE_GAP
    _save_title(word, os.path.join(d, "title_wordmark.png"))
    print("title: word %dx%d, glyphs %s" % (word.width, word.height, [g.width for g in glyphs]))


def ui_assets():
    """Art/Ui: carousel edge fades (white -> transparent; USS tints them to the background) and 12x8 chevrons
    shown at 2x (white; USS tints them gold), and a soft 9-sliced drop shadow."""
    d = os.path.join(ART, "Ui")
    os.makedirs(d, exist_ok=True)
    panel = (255, 255, 255)
    n = 64
    ramp = [int(255 * (1 - i / (n - 1)) ** 1.6) for i in range(n)]  # opaque at the edge
    for name, size, at in (("fade_top", (1, n), lambda i: (0, i)), ("fade_bottom", (1, n), lambda i: (0, n - 1 - i)),
                           ("fade_left", (n, 1), lambda i: (i, 0)), ("fade_right", (n, 1), lambda i: (n - 1 - i, 0))):
        img = Image.new("RGBA", size)
        for i, a in enumerate(ramp):
            img.putpixel(at(i), panel + (a,))
        img.save(os.path.join(d, name + ".png"))
    # Soft drop shadow, 9-sliced (24 px each side) behind floating panels (the away report): UI Toolkit has no
    # box-shadow. A rounded black rect blurred out; the middle is solid, the panel covers it.
    from . import worldmap  # Cartography's world map and marker, painted from Core's WorldMap grid
    worldmap.build_map(d)
    sh = Image.new("L", (96, 96), 0)
    ImageDraw.Draw(sh).rounded_rectangle((24, 24, 71, 71), radius=10, fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    shadow = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    shadow.putalpha(sh)
    shadow.save(os.path.join(d, "shadow_soft.png"))
    # The same for round things (the keep doors' seal): a hollow ring, drawn stretched, not sliced.
    sh = Image.new("L", (160, 160), 0)
    ImageDraw.Draw(sh).ellipse((24, 24, 135, 135), fill=230)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    ImageDraw.Draw(sh).ellipse((24, 24, 135, 135), fill=0)  # hollow: it's drawn over the seal, which covers the rest
    shadow = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    shadow.putalpha(sh)
    shadow.save(os.path.join(d, "shadow_round.png"))
    # Glows for the Master level tier (skills.uss), white so USS tints them gold. glow_ring: a soft halo around a box
    # (hollow, 9-sliced at 32, drawn 24px out from the box).
    g = Image.new("L", (96, 96), 0)
    ImageDraw.Draw(g).rectangle((24, 24, 71, 71), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(8))
    ImageDraw.Draw(g).rectangle((24, 24, 71, 71), fill=0)
    glow = Image.new("RGBA", (96, 96), (255, 255, 255, 0))
    glow.putalpha(g)
    glow.save(os.path.join(d, "glow_ring.png"))
    # glow_soft: the same light, not hollow, for a halo drawn BEHIND something (the scene, the xp bar, the title):
    # what's in front covers its middle, and behind text it shows as a soft light.
    # Wide and gentle (sliced at 48: drawn at least 96px each way, 40px out from what it's behind).
    g = Image.new("L", (128, 128), 0)
    ImageDraw.Draw(g).rectangle((40, 40, 87, 87), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(16))
    glow = Image.new("RGBA", (128, 128), (255, 255, 255, 0))
    glow.putalpha(g)
    glow.save(os.path.join(d, "glow_soft.png"))
    # glow_tight: a short glow (about 10px) for behind the scene and the xp bar (sliced at 24, drawn 16px out).
    g = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(g).rectangle((16, 16, 47, 47), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(5))
    glow = Image.new("RGBA", (64, 64), (255, 255, 255, 0))
    glow.putalpha(g)
    glow.save(os.path.join(d, "glow_tight.png"))
    # glow_inner: light pooled inside a rounded box's edges, fading to clear in the middle (the sidebar's skill icon
    # tiles; white so NavItem.Paint tints it with the skill's colour). Drawn at 2x a 40px tile, stretched.
    n, r = 80, 16
    shape = Image.new("L", (n, n), 0)
    ImageDraw.Draw(shape).rounded_rectangle((0, 0, n - 1, n - 1), radius=r, fill=255)
    core = Image.new("L", (n, n), 0)
    ImageDraw.Draw(core).rounded_rectangle((16, 16, n - 17, n - 17), radius=r, fill=255)
    core = core.filter(ImageFilter.GaussianBlur(11))
    a = Image.new("L", (n, n), 0)
    for y in range(n):
        for x in range(n):
            a.putpixel((x, y), int((255 - core.getpixel((x, y))) * 0.87 * shape.getpixel((x, y)) / 255))
    glow = Image.new("RGBA", (n, n), (255, 255, 255, 0))
    glow.putalpha(a)
    glow.save(os.path.join(d, "glow_inner.png"))
    white = (255, 255, 255, 255)  # chevrons: USS tints them with the theme's gold
    up = Image.new("RGBA", (12, 8))
    for k in range(6):  # 2px-thick "^", rows 1..6
        for x in (5 - k, 6 - k, 5 + k, 6 + k):
            up.putpixel((x, k + 1), white)
    up.save(os.path.join(d, "chevron_up.png"))
    up.transpose(Image.FLIP_TOP_BOTTOM).save(os.path.join(d, "chevron_down.png"))
    left = up.rotate(90, expand=True)
    left.save(os.path.join(d, "chevron_left.png"))
    left.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(d, "chevron_right.png"))
    # 9x11 padlock (bank: locked items never sell with "Sell all").
    lock = Image.new("RGBA", (9, 11))
    dark, body = hexc("#5e4a22"), hexc("#d9ad55")
    for x, y in ((2, 1), (2, 2), (2, 3), (2, 4), (6, 1), (6, 2), (6, 3), (6, 4), (3, 0), (4, 0), (5, 0)):
        lock.putpixel((x, y), hexc("#c9c2b4"))
    for y in range(5, 11):
        for x in range(0, 9):
            lock.putpixel((x, y), dark if y in (5, 10) or x in (0, 8) else body)
    lock.putpixel((4, 7), dark)
    lock.putpixel((4, 8), dark)
    lock.save(os.path.join(d, "lock.png"))
    # The same padlock opened (left leg out of the body): the sidebar Gains tray's "unlock to move" button.
    unlock = Image.new("RGBA", (9, 11))
    for x, y in ((2, 1), (2, 2), (6, 1), (6, 2), (6, 3), (6, 4), (3, 0), (4, 0), (5, 0)):
        unlock.putpixel((x, y), hexc("#c9c2b4"))
    for y in range(5, 11):
        for x in range(0, 9):
            unlock.putpixel((x, y), lock.getpixel((x, y)))
    unlock.save(os.path.join(d, "unlock.png"))
    # 7x9 bookmark ribbon (bank: the item keeps a placeholder slot when it runs out).
    bm = Image.new("RGBA", (7, 9))
    rows = ["DDDDDDD", "DHHHHHD", "DGGGGGD", "DGGGGGD", "DGGGGGD", "DGGGGGD", "DGGDGGD", "DGD.DGD", "DD...DD"]
    pal = {"D": hexc("#5e4a22"), "G": hexc("#d9ad55"), "H": hexc("#f3cd75")}
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                bm.putpixel((x, y), pal[ch])
    bm.save(os.path.join(d, "bookmark.png"))
    # Action-card stat icons (ActionTimer), shown at 2x: 5x7 hourglass (time) and 7x7 sparkle (xp).
    wood, glass, sand = hexc("#8a6a2c"), hexc("#cfc3ad"), hexc("#f3cd75")
    hg = Image.new("RGBA", (5, 7))
    rows = ["WWWWW", ".GSG.", "..S..", "..G..", "..S..", ".SSS.", "WWWWW"]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                hg.putpixel((x, y), {"W": wood, "G": glass, "S": sand}[ch])
    hg.save(os.path.join(d, "icon_time.png"))
    star = Image.new("RGBA", (7, 7))
    rows = ["...B...", "...B...", "..BYB..", "BBYWYBB", "..BYB..", "...B...", "...B..."]  # 4-point sparkle
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                star.putpixel((x, y), {"B": hexc("#d9ad55"), "Y": sand, "W": hexc("#fff0c4")}[ch])
    star.save(os.path.join(d, "icon_xp.png"))
    # 7x7 rising graph: a skill's xp per action (wiki node pages), shown at 2x. Axes in dark gold, the line bright.
    graph = Image.new("RGBA", (7, 7))
    rows = ["A.....Y", "A....Y.", "A...Y..", "A.YY...", "AY.....", "A......", "AAAAAAA"]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                graph.putpixel((x, y), {"A": hexc("#8a6a2c"), "Y": hexc("#f3cd75")}[ch])
    graph.save(os.path.join(d, "icon_graph.png"))
    # 7x9 medal: opens a node's proficiency tree (node cards), shown at 2x.
    medal = Image.new("RGBA", (7, 9))
    rows = ["RR...RR", ".RR.RR.", "..RRR..", ".GGGGG.", "GGYYYGG", "GYYWYYG", "GYYYYYG", "GGYYYGG", ".GGGGG."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                medal.putpixel((x, y), {"R": hexc("#6489b3"), "G": hexc("#8a6a2c"), "Y": hexc("#d9ad55"), "W": hexc("#fff0c4")}[ch])
    medal.save(os.path.join(d, "icon_proficiency.png"))
    # Thieving stat icons (node cards), shown at 2x: 7x7 green tick (success chance) and 7x7 violet shield (Stature lost when caught).
    tick = Image.new("RGBA", (7, 7))
    rows = [".......", "......L", ".....LG", "L...LG.", "GL.LG..", ".GLG...", "..G...."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                tick.putpixel((x, y), {"L": hexc("#a6e08a"), "G": hexc("#5fae4a")}[ch])
    tick.save(os.path.join(d, "icon_success.png"))
    # 11x11 green "+" badge (farm scene: an empty plot you have the seed for; click to plant), shown at 2x.
    plant = Image.new("RGBA", (11, 11))
    rows = ["...DDDDD...", "..DGGGGGD..", ".DGGGWGGGD.", "DGGGGWGGGGD", "DGGGGWGGGGD", "DGWWWWWWWGD",
            "DGGGGWGGGGD", "DGGGGWGGGGD", ".DGGGWGGGD.", "..DGGGGGD..", "...DDDDD..."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                plant.putpixel((x, y), {"D": hexc("#14200e"), "G": hexc("#6fbf4f"), "W": hexc("#ffffff")}[ch])
    plant.save(os.path.join(d, "icon_plant.png"))
    shield = Image.new("RGBA", (7, 7))
    rows = ["DDDDDDD", "DWRRRRD", "DWRRRRD", "DRRRRRD", ".DRRRD.", "..DRD..", "...D..."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                shield.putpixel((x, y), {"R": hexc("#8a72d0"), "D": hexc("#4e3d8a"), "W": hexc("#c8bcf2")}[ch])
    shield.save(os.path.join(d, "icon_hit.png"))
    # 7x9 trash can (profile screen: delete an adventurer), shown at 2x. White and light grey: USS tints it red.
    trash = Image.new("RGBA", (7, 9))
    rows = ["..WWW..", "WWWWWWW", ".......", ".WWWWW.", ".WGWGW.", ".WGWGW.", ".WGWGW.", ".WGWGW.", "..WWW.."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                trash.putpixel((x, y), {"W": (255, 255, 255, 255), "G": hexc("#9a9a9a")}[ch])
    trash.save(os.path.join(d, "icon_trash.png"))
    # 7x7 "x" (close and cancel buttons, Ui.CloseBtn), shown at 2x. White: USS tints it. The default font has no ✕.
    cross = Image.new("RGBA", (7, 7))
    for k in range(7):
        cross.putpixel((k, k), (255, 255, 255, 255))
        cross.putpixel((6 - k, k), (255, 255, 255, 255))
    cross.save(os.path.join(d, "icon_close.png"))
    # 5x5 "−" and "+" (steppers: the action queue's time and early stop), shown at 2x. White: USS tints them.
    # The default font has no − glyph, and art keeps them the same weight as the other icon buttons.
    minus = Image.new("RGBA", (5, 5))
    for k in range(5):
        minus.putpixel((k, 2), (255, 255, 255, 255))
    minus.save(os.path.join(d, "icon_minus.png"))
    plus = minus.copy()
    for k in range(5):
        plus.putpixel((2, k), (255, 255, 255, 255))
    plus.save(os.path.join(d, "icon_plus.png"))
    # 13x7 eye, open and closed (skill panel: hide or show the node list over the backdrop), shown at 2x. White: USS tints them.
    for name, rows in (("icon_eye", ["....WWWWW....", "..WW.....WW..", ".W....W....W.", "W....WWW....W",
                                      ".W....W....W.", "..WW.....WW..", "....WWWWW...."]),
                       ("icon_eye_closed", [".............", ".............", "W...........W", ".WW.......WW.",
                                             "...WWWWWWW...", "..W..W.W..W..", "............."])):
        eye = Image.new("RGBA", (13, 7))
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == "W":
                    eye.putpixel((x, y), (255, 255, 255, 255))
        eye.save(os.path.join(d, name + ".png"))
    # 11x9 open book: opens a skill's About popup (portrait skill header), shown at 2x. Gold cover, cream pages, brown lines.
    book = Image.new("RGBA", (11, 9))
    rows = [".PPPP.PPPP.", "PLLLPGPLLLP", "PPPPPGPPPPP", "PLLLPGPLLLP", "PPPPPGPPPPP", "PLLLPGPLLLP",
            "PPPPPGPPPPP", "YYYYYGYYYYY", ".YYYY.YYYY."]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                book.putpixel((x, y), {"P": hexc("#f3e6c4"), "L": hexc("#8a6a2c"), "G": hexc("#b8873a"), "Y": hexc("#f3cd75")}[ch])
    book.save(os.path.join(d, "icon_about.png"))
    # 24x13 wooden plank with four nails (profile screen and away report: the adventurer's name), 9-sliced (4/4/4/3)
    # at 4x (2x on the adventurer rows). Grain runs along the plank, so the stretched middle keeps the look.
    plank = Image.new("RGBA", (24, 13))
    edge, hi, shade = hexc("#24140a"), hexc("#a06a3c"), hexc("#4a2c15")
    grain = [hexc("#7a4d27"), hexc("#6e4421"), hexc("#835430"), hexc("#6a4120")]
    for y in range(13):
        for x in range(24):
            if x in (0, 23) or y in (0, 12):
                c = edge
            elif y == 1:
                c = hi
            elif y == 11:
                c = shade
            else:
                c = grain[y % 4]  # rows only: the 9-slice stretches the middle sideways, so no seams
            plank.putpixel((x, y), c)
    for x, y in ((2, 2), (21, 2), (2, 9), (21, 9)):
        plank.putpixel((x, y), hexc("#c9b79a"))
        plank.putpixel((x + 1, y + 1), hexc("#1a0f06"))
    plank.save(os.path.join(d, "plank_wood.png"))
    # 10x12 ribbon tail (profile screen: behind the ends of Continue), shown at 4x; the right one is mirrored in USS.
    # A notch on the outer edge; the grey fold sits under the button's end. White and grey: USS tints it gold.
    tail = Image.new("RGBA", (10, 12))
    for y in range(12):
        notch = int(round(3 * (1 - abs(y - 5.5) / 6)))
        for x in range(notch, 10):
            tail.putpixel((x, y), (255, 255, 255, 255))
    for x, y in ((6, 10), (7, 10), (8, 10), (9, 10), (8, 11), (9, 11)):
        tail.putpixel((x, y), hexc("#7a7a7a"))
    tail.save(os.path.join(d, "ribbon_tail.png"))
    node_scene(d)
    from .gear_slots import gear_slots  # empty gear slots' silhouettes and the slot fill (Widgets/GearDoll)
    gear_slots(d)
    from .notices import notices  # the Daily tasks page's parchments, pins and seals
    notices(d)
    from .living_rooms import chain  # the Shop's tab chains
    chain(d)
    from .book import book  # the wiki's open book
    book(d)


# 4x4 ordered dither: smooth ramps drawn as a few pixel bands with checkered seams.
_BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


def _dither(x, y, t, steps):
    v = max(0.0, min(1.0, t)) * steps
    up = 1 if v - int(v) > (_BAYER[y % 4][x % 4] + 0.5) / 16 else 0
    return min(steps, int(v) + up) / steps


def node_scene(d):
    """A node card's art backdrop (SkillPanel.NodeCard), 100x56 shown at 2x behind the sprite: node_scene.png is a
    grey sky, two hill lines and a grass edge that USS/C# tint with the skill's colour; node_soil.png is the
    untinted earth strip under it."""
    import math
    import random
    rnd = random.Random(7)
    w, h = 100, 56
    scene = Image.new("RGBA", (w, h))
    for y in range(h):
        for x in range(w):  # sky: dark at the top, lighter at the horizon
            g = int(255 * (0.2 + 0.4 * _dither(x, y, y / 38, 6)))
            scene.putpixel((x, y), (g, g, g, 255))

    def hill(base, amp, freq, ph, g):
        for x in range(w):
            top = int(base - amp * (0.6 * math.sin(x * freq + ph) + 0.4 * math.sin(x * freq * 2.3 + ph * 2)))
            for y in range(top, h):
                scene.putpixel((x, y), (g, g, g, 255))
    hill(36, 5, 0.09, 1, 108)
    hill(42, 3, 0.14, 3, 86)
    for y in (46, 47):  # the grass edge the sprite stands on
        for x in range(w):
            scene.putpixel((x, y), (216, 216, 216, 255))
    for x in range(0, w, 3):
        if rnd.random() < 0.6:
            scene.putpixel((x, 45), (255, 255, 255, 255))
    scene.save(os.path.join(d, "node_scene.png"))
    soil = Image.new("RGBA", (w, h))
    for y in range(48, h):
        for x in range(w):
            soil.putpixel((x, y), hexc("#362a1e") if rnd.random() < 0.12 else hexc("#2c241a"))
    soil.save(os.path.join(d, "node_soil.png"))


def contact_sheet(sprites, px=96, cols=8):
    """Every sprite at 3x on UI tiles, grouped by folder -> Tools/ArtGen/out/contact_sheet.png"""
    os.makedirs(OUT, exist_ok=True)
    groups = []
    for folder, sid, img in sprites:
        if not groups or groups[-1][0] != folder:
            groups.append((folder, []))
        groups[-1][1].append((sid, img))
    cell_w, cell_h, pad = px + 24 + 14, px + 24 + 30, 18
    rows = sum((len(g[1]) + cols - 1) // cols for g in groups)
    w = pad * 2 + cols * cell_w
    h = 60 + rows * cell_h + len(groups) * 34 + pad
    sheet = Image.new("RGBA", (w, h), hexc("#12100e"))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 16), "Lemrov Idle art (pixel 32x32, shown at 3x)", font=font(22, True), fill=hexc("#d9ad55"))
    y = 60
    for folder, items in groups:
        d.text((pad, y), folder.upper(), font=font(14, True), fill=hexc("#d9ad55"))
        y += 26
        for i, (sid, img) in enumerate(items):
            x = pad + (i % cols) * cell_w
            if i and i % cols == 0:
                y += cell_h
            sheet.alpha_composite(tile(img, px), (x, y))
            d.text((x + 2, y + px + 27), sid, font=font(12), fill=hexc("#a8977e"))
        y += cell_h + 8
    path = os.path.join(OUT, "contact_sheet.png")
    sheet.save(path)
    print(path)
