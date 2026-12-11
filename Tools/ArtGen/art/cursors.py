"""Cursors"""

import math
import os
from PIL import Image, ImageDraw

from .core import ART, OUT, font, hexc, tile


CURSOR_PAL = {"K": "#1a120c", "G": "#d9ad55", "Y": "#f3cd75", "W": "#fff0c4", "D": "#8a6a2c", "S": "#a9b3be",
              "s": "#6b747e", "B": "#8a5a32", "b": "#5e3b1f", "R": "#c2483f", "O": "#f59a2f", "F": "#ffd27a", "C": "#22e4ff",
              "c": "#cffbff", "k": "#06141a", "P": "#ff3df0", "E": "#79a85a", "Q": "#efe3cc", "q": "#a8977e",
              "w": "#ffffff"}
_ARROW = ["K...............", "KK..............", "KYK.............", "KYGK............", "KYGGK...........",
          "KYGGGK..........", "KYGGGGK.........", "KYGGGGGK........", "KYGGGGGGK.......", "KYGGGGGGGK......",
          "KYGGGGKKKKK.....", "KYGKGGK.........", "KYK.KGGK........", "KK...KGGK.......", "......KGGK......",
          ".......KK......."]
_HAND = ["....KK..........", "...KSSK.........", "...KSSK.........", "...KSSK.........", "...KSSKKK.......",
         "...KSSKSSKKK....", ".KKKSSKSSKSSKK..", "KSSKSSSSSSSSSK..", "KSSSSSSSSSSSSK..", ".KSSSSSSSSSSSK..",
         "..KSSSSSSSSSSK..", "..KsSSSSSSSSK...", "...KsSSSSSSSSK..", "...KKKKKKKKKK...", "...KDDDDDDDDK...",
         "...KKKKKKKKKK..."]
_WAND = ["................", "................", "................", "....K...........", "....KBK.........",
         ".....KBK........", "......KBK.......", ".......KBK......", "........KBK.....", ".........KBK....",
         "..........KBK...", "...........KBK..", "............KWK.", ".............KWK", "..............KK",
         "................"]
_WAND_STARS = [["..Y..", ".YWY.", "YWWWY", ".YWY.", "..Y.."], [".....", "..Y..", ".YWY.", "..Y..", "....."],
               [".....", ".....", "..W..", ".....", "....."], [".....", "..Y..", ".YWY.", "..Y..", "....."]]
_TORCH = ["................", "................", "................", ".FRRK...........", "..KBBK..........",
          "...KBBK.........", "....KBBK........", ".....KBBK.......", "......KBBK......", ".......KBBK.....",
          "........KBBK....", ".........KBK....", "..........K.....", "................", "................",
          "................"]
_FLAMES = [[".F..", "FOF.", "FROF"], ["F...", "FOF.", ".ROF"], [".F..", ".OF.", "FROF"]]


def _recolor(grid, m):
    return ["".join(m.get(ch, ch) for ch in row) for row in grid]


def _stamp(grid, patch, x0, y0):
    rows = [list(r) for r in grid]
    for y, row in enumerate(patch):
        for x, ch in enumerate(row):
            if ch != ".":
                rows[y0 + y][x0 + x] = ch
    return ["".join(r) for r in rows]


def _grid_img(grid):
    img = Image.new("RGBA", (16, 16))
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), hexc(CURSOR_PAL[ch]))
    return img.resize((32, 32), Image.NEAREST)


def _rune_ring(frame, frames=8):
    """32x32 violet reticle: a dashed ring that turns one step per frame, an inner ring, four ticks."""
    img = Image.new("RGBA", (32, 32))
    violet, pale, white = hexc("#8a5cff"), hexc("#d6caff"), hexc("#ffffff")
    turn = frame / frames * (2 * math.pi / 6)
    for i in range(360):
        a = math.radians(i)
        if int(((a - turn) % (2 * math.pi)) / (2 * math.pi) * 12) % 2 == 0:
            img.putpixel((int(round(16 + 12 * math.cos(a))) % 32, int(round(16 + 12 * math.sin(a))) % 32), violet)
        img.putpixel((int(round(16 + 6 * math.cos(a))), int(round(16 + 6 * math.sin(a)))), pale)
    for k in range(3):
        for x, y in ((16, 1 + k), (16, 29 + k), (1 + k, 16), (29 + k, 16)):
            img.putpixel((x, y), pale)
    img.putpixel((16, 16), white)
    return img


def _outlined(px):
    """16x16 grid from {(x, y): colour}, with a K outline on every empty cell touching a filled one (4-way), so
    diagonal tools stay straight 45-degree staircases."""
    g = [["."] * 16 for _ in range(16)]
    for (x, y), c in px.items():
        if 0 <= x < 16 and 0 <= y < 16: g[y][x] = c
    out = [r[:] for r in g]
    for y in range(16):
        for x in range(16):
            if g[y][x] == "." and any(0 <= x+dx < 16 and 0 <= y+dy < 16 and g[y+dy][x+dx] != "." for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))):
                out[y][x] = "K"
    return ["".join(r) for r in out]


def _cursor_sword():
    p = {}
    for i in range(0, 10): p[(i, i)] = "W"
    for i in range(1, 10): p[(i - 1, i)] = "S"
    for k in range(-2, 3): p[(10 + k, 10 - k)] = "D"         # guard, perpendicular, centred on the blade end
    for i in range(11, 14): p[(i, i)] = "B"                 # grip
    p[(14, 14)] = "D"                                       # pommel
    return _outlined(p)


def _cursor_quill():
    p = {}
    # vane: a band along the diagonal, widest in the middle, on the lower-left side
    for s in range(0, 26):              # s = x + y
        w = [0,0,1,1,2,2,3,3,3,3,3,3,3,3,3,2,2,2,1,1,0,0,0,0,0,0][s]
        for d in range(0, w + 1):       # d = y - x
            if (s - d) % 2: continue
            x, y = (s - d) // 2, (s + d) // 2
            p[(x, y)] = "q" if d == 0 and s < 20 else "Q"
    for i in range(10, 15): p[(i, i)] = "q"                  # bare shaft
    p[(0, 0)] = "q"
    return _outlined(p)


def _cursor_pickaxe():
    """Handle from bottom-left up to the head; the head is a solid crescent bowing up-right, its points at the
    top-left (the hotspot) and the bottom-right."""
    p = {}
    for i in range(0, 9): p[(1 + i, 14 - i)] = "b" if i % 3 == 2 else "B"
    P0, C, P2 = (1.5, 2.0), (12.5, 2.5), (13.0, 13.5)
    for n in range(0, 201):
        t = n / 200.0
        x = (1-t)**2*P0[0] + 2*(1-t)*t*C[0] + t*t*P2[0]
        y = (1-t)**2*P0[1] + 2*(1-t)*t*C[1] + t*t*P2[1]
        r = 0.5 + 0.6 * math.sin(math.pi * t)        # thin points, thick middle
        for yy in range(int(y - 2), int(y + 3)):
            for xx in range(int(x - 2), int(x + 3)):
                if (xx + 0.5 - x) ** 2 + (yy + 0.5 - y) ** 2 <= r * r:
                    # lighter on the outer (up-right) edge, shade on the inner edge
                    p[(xx, yy)] = "S" if (xx + 0.5 - x) - (yy + 0.5 - y) > -0.3 else "s"
    return _outlined(p)


def _cursor_frames():
    """id -> list of frames (first = still). Hover variants are '<id>_hover'."""
    neon = _recolor(_ARROW, {"K": "C", "Y": "k", "G": "k"})
    comet = _recolor(_ARROW, {"Y": "w", "G": "c", "K": "k"})
    out = {
        "cursor_gilded_arrow": [_grid_img(_ARROW)],
        "cursor_gauntlet": [_grid_img(_HAND)],
        "cursor_gauntlet_hover": [_grid_img(_recolor(_HAND, {"S": "G", "s": "D", "D": "Y"}))],
        "cursor_sword": [_grid_img(_cursor_sword())],
        "cursor_quill": [_grid_img(_cursor_quill())],
        "cursor_wand": [_grid_img(_stamp(_WAND, star, 0, 0)) for star in _WAND_STARS],
        "cursor_pickaxe": [_grid_img(_cursor_pickaxe())],
        "cursor_torch": [_grid_img(_stamp(_TORCH, f, 0, 0)) for f in _FLAMES],
        "cursor_glove": [_grid_img(_recolor(_HAND, {"S": "w", "s": "Q", "D": "E"}))],
        "cursor_neon_arrow": [_grid_img(neon)],
        "cursor_crosshair": [_grid_img([".......P........", ".......P........", ".......P........", "................",
                                        ".....PPPPP......", "....P.....P.....", "....P.....P.....", "PPP.P..w..P.PPP.",
                                        "....P.....P.....", "....P.....P.....", ".....PPPPP......", "................",
                                        ".......P........", ".......P........", ".......P........", "................"])],
        "cursor_comet": [_grid_img(comet)],
        "cursor_rune_ring": [_rune_ring(i) for i in range(8)],
    }
    return out


def cursors():
    """Art/Cursors/<cosmetic id>.png (32x32: 16x16 art at 2x), extra animation frames as <id>_f1, _f2, ... and
    hover variants as <id>_hover. CursorSkin (Game/UI/Fx) sets them as the hardware cursor. Sheet: out/cursors_sheet.png."""
    d = os.path.join(ART, "Cursors")
    os.makedirs(d, exist_ok=True)
    shown = []
    for cid, frames in _cursor_frames().items():
        for i, img in enumerate(frames):
            img.save(os.path.join(d, cid + ("" if i == 0 else "_f%d" % i) + ".png"))
        shown.append((cid, frames))
    os.makedirs(OUT, exist_ok=True)
    px, pad, cols = 96, 18, 7
    cell_w, cell_h = px * 2 + 30, px + 60
    rows = (len(shown) + cols - 1) // cols
    sheet = Image.new("RGBA", (pad + cols * cell_w, 60 + rows * cell_h), hexc("#12100e"))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 16), "Cursors (32x32, shown at 3x; frames side by side)", font=font(22, True), fill=hexc("#d9ad55"))
    for i, (cid, frames) in enumerate(shown):
        x, y = pad + (i % cols) * cell_w, 60 + (i // cols) * cell_h
        for k, img in enumerate(frames[:2]):
            sheet.alpha_composite(tile(img, px - 24), (x + k * (px + 4), y))
        dr.text((x, y + px + 4), cid.replace("cursor_", "") + ("  x%d" % len(frames) if len(frames) > 1 else ""),
                font=font(12), fill=hexc("#a8977e"))
    path = os.path.join(OUT, "cursors_sheet.png")
    sheet.save(path)
    print(path)
