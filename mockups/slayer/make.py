"""Placeholder art for the Slayer mockup: python3 make.py -> art/*.png. The real ones would go through Tools/ArtGen."""
import os
import random
import re
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../Tools/ArtGen"))
from art.core import STYLES, hexc, render, shade  # noqa: E402

OUT = os.path.join(HERE, "art")
SH = (0, 0, 0, 70)


def hound(c):
    fur, dark, belly = hexc("#6f6257"), hexc("#4a4039"), hexc("#94846f")
    c.ellipse(.08, .86, .94, .96, SH)
    c.line([(.80, .50), (.93, .36), (.96, .22)], dark, .07)  # tail
    for x in (.36, .74):  # far legs
        c.rect(x, .66, x + .08, .90, dark)
    c.ellipse(.28, .38, .88, .74, fur)
    c.ellipse(.36, .58, .78, .75, belly)
    for x, y in ((.40, .40), (.50, .37), (.60, .37), (.70, .39)):  # hackles
        c.poly([(x - .05, y + .04), (x + .01, y - .07), (x + .05, y + .04)], dark)
    for x in (.28, .66):
        c.rect(x, .64, x + .10, .90, fur)
        c.rect(x - .04, .86, x + .10, .92, shade(fur, 1.2))
    c.ellipse(.10, .26, .46, .60, fur)  # head
    c.poly([(.18, .30), (.16, .10), (.30, .26)], dark)
    c.poly([(.32, .28), (.40, .10), (.44, .32)], fur)
    c.poly([(.02, .44), (.22, .38), (.24, .58), (.04, .56)], belly)  # snout
    c.rect(.01, .43, .08, .49, hexc("#1c1512"))
    c.rect(.06, .56, .22, .60, hexc("#7a2a2a"))
    for x in (.08, .15):
        c.poly([(x, .55), (x + .05, .55), (x + .025, .62)], hexc("#f3ead2"))
    c.rect(.21, .36, .28, .42, hexc("#ffb13d"))


def digger(c):
    skin, dk, cloth = hexc("#8b8a6a"), hexc("#6d6c52"), hexc("#5a4630")
    c.ellipse(.14, .88, .88, .97, SH)
    c.line([(.10, .92), (.30, .16)], hexc("#7a5130"), .06)  # pick
    c.poly([(.02, .30), (.18, .12), (.36, .06), (.54, .14), (.36, .18), (.20, .22)], hexc("#b9bec6"))
    c.poly([(.02, .30), (.18, .12), (.24, .16)], hexc("#e2e6ea"))
    c.rect(.36, .76, .47, .92, dk)
    c.rect(.58, .76, .69, .92, dk)
    c.ellipse(.26, .38, .84, .84, skin)
    c.ellipse(.54, .40, .84, .84, dk)
    c.rect(.32, .64, .78, .78, cloth)
    c.rect(.32, .62, .78, .66, hexc("#c79a4a"))
    c.line([(.34, .48), (.22, .56), (.20, .50)], skin, .09)
    c.line([(.78, .50), (.86, .70)], dk, .09)
    c.ellipse(.38, .16, .74, .50, skin)
    c.ellipse(.36, .08, .76, .32, hexc("#8a6a34"))  # miner's cap
    c.rect(.32, .24, .80, .29, hexc("#6d5128"))
    c.circle(.56, .18, .06, hexc("#fff0b0"))
    c.rect(.44, .33, .49, .38, hexc("#ffd84a"))
    c.rect(.60, .33, .65, .38, hexc("#ffd84a"))
    c.ellipse(.49, .36, .61, .44, shade(skin, 1.15))
    c.poly([(.46, .47), (.50, .40), (.53, .47)], hexc("#f3ead2"))


def mossback(c):
    skin, dk, moss, ml = hexc("#5f6f5c"), hexc("#445244"), hexc("#5c8a34"), hexc("#8dbb4a")
    c.ellipse(.02, .88, .98, .98, SH)
    c.rect(.22, .74, .38, .94, dk)
    c.rect(.60, .74, .76, .94, dk)
    c.ellipse(.08, .20, .92, .88, skin)
    c.ellipse(.52, .24, .92, .88, dk)
    c.ellipse(.06, .12, .94, .46, moss)  # the hill on its back
    for x, y, r in ((.18, .20, .07), (.40, .13, .08), (.62, .15, .07), (.80, .24, .06)):
        c.circle(x, y, r, ml)
    c.line([(.30, .14), (.28, .03)], hexc("#c9b28a"), .05)  # mushrooms
    c.ellipse(.19, -.02, .38, .07, hexc("#c2483f"))
    c.line([(.68, .14), (.70, .05)], hexc("#c9b28a"), .04)
    c.ellipse(.62, .01, .79, .08, hexc("#d9824a"))
    c.line([(.12, .46), (.03, .78)], skin, .13)
    c.line([(.88, .46), (.97, .78)], dk, .13)
    c.ellipse(.26, .32, .74, .68, shade(skin, 1.12))
    c.rect(.32, .43, .42, .48, hexc("#ffd84a"))
    c.rect(.58, .43, .68, .48, hexc("#ffd84a"))
    c.ellipse(.42, .46, .58, .57, skin)
    c.rect(.34, .59, .66, .63, hexc("#2a1c18"))
    c.poly([(.35, .62), (.38, .54), (.41, .62)], hexc("#f3ead2"))
    c.poly([(.59, .62), (.62, .54), (.65, .62)], hexc("#f3ead2"))
    c.rect(.20, .74, .80, .82, hexc("#4a3423"))
    c.circle(.50, .78, .05, hexc("#d9ad55"))


def icon(c):
    bone, dk = hexc("#e6dcc0"), hexc("#b3a582")
    for a, b in (((.08, .90), (.88, .10)), ((.92, .90), (.12, .10))):  # crossed blades behind the skull
        c.line([a, b], hexc("#9aa3ad"), .08)
        c.line([a, ((a[0] * 3 + b[0]) / 4, (a[1] * 3 + b[1]) / 4)], hexc("#7a4a26"), .10)
    c.poly([(.20, .34), (.06, .20), (.08, .04), (.30, .24)], dk)  # horns
    c.poly([(.80, .34), (.94, .20), (.92, .04), (.70, .24)], dk)
    c.ellipse(.20, .18, .80, .68, bone)
    c.rect(.34, .60, .66, .82, bone)
    c.ellipse(.54, .20, .80, .66, shade(bone, .9))
    for x in (.28, .55):
        c.ellipse(x, .38, x + .18, .56, hexc("#2a1512"))
        c.rect(x + .06, .44, x + .11, .49, hexc("#e0483a"))
    c.poly([(.46, .62), (.50, .54), (.54, .62)], hexc("#2a1512"))
    for x in (.41, .49, .57):
        c.rect(x, .70, x + .03, .82, hexc("#7d6f54"))


def charm(c):
    c.line([(.30, .06), (.50, .34), (.70, .06)], hexc("#7a5130"), .05)
    c.poly([(.34, .34), (.66, .34), (.60, .66), (.44, .94), (.40, .66)], hexc("#e6dcc0"))
    c.poly([(.52, .34), (.66, .34), (.60, .66), (.44, .94)], hexc("#c2b48e"))
    c.rect(.32, .30, .68, .40, hexc("#d9ad55"))
    c.circle(.50, .35, .05, hexc("#c2483f"))


def tusk(c):
    c.poly([(.20, .84), (.14, .62), (.26, .36), (.52, .14), (.84, .06), (.60, .28), (.50, .52), (.46, .84)], hexc("#e6dcc0"))
    c.poly([(.46, .84), (.50, .52), (.60, .28), (.84, .06), (.50, .24), (.36, .50), (.34, .84)], hexc("#b9a97f"))
    c.rect(.14, .78, .52, .92, hexc("#5c8a34"))
    c.rect(.14, .76, .34, .82, hexc("#8dbb4a"))
    c.circle(.42, .74, .05, hexc("#c2483f"))


def torn(c):
    p = hexc("#e8d5aa")
    c.poly([(.18, .10), (.80, .08), (.82, .44), (.62, .40), (.48, .50), (.34, .42), (.18, .48)], p)
    c.poly([(.20, .60), (.36, .54), (.50, .62), (.64, .52), (.84, .58), (.80, .92), (.22, .92)], shade(p, .88))
    c.line([(.30, .20), (.70, .36)], hexc("#a02c24"), .07)
    c.line([(.70, .18), (.32, .38)], hexc("#a02c24"), .07)
    c.line([(.32, .74), (.68, .74)], hexc("#8d6d42"), .04)
    c.line([(.32, .82), (.58, .82)], hexc("#8d6d42"), .04)


def fresh(c):
    for dx, dy, f in ((.14, -.02, .75), (.07, .03, .88), (0, .08, 1)):
        c.rect(.16 + dx, .10 + dy, .68 + dx, .84 + dy, shade(hexc("#efdfb9"), f))
    c.rect(.28, .28, .56, .56, hexc("#8d6d42"))
    c.rect(.24, .66, .60, .70, hexc("#8c2f24"))
    c.rect(.24, .76, .50, .80, hexc("#8d6d42"))
    c.circle(.42, .18, .05, hexc("#c2483f"))


def coat(c):
    a, b = hexc("#4a2f26"), hexc("#6b4535")
    c.poly([(.28, .46), (.72, .46), (.84, .94), (.16, .94)], a)
    c.poly([(.28, .46), (.50, .46), (.46, .94), (.16, .94)], b)
    c.ellipse(.32, .16, .68, .52, hexc("#d8a57c"))
    c.ellipse(.10, .20, .90, .34, hexc("#2e2320"))
    c.rect(.30, .06, .70, .26, hexc("#3d2f2a"))
    c.rect(.30, .20, .70, .25, hexc("#a8453a"))
    c.rect(.32, .40, .68, .52, hexc("#a8453a"))
    c.rect(.26, .66, .74, .71, hexc("#c79a4a"))


def places():
    """Each dungeon's place: the game's own map around it, with the site's art on it."""
    art = os.path.join(HERE, "../../Assets/Resources/Art/")
    world = Image.open(art + "Ui/world_map.png").convert("RGBA")
    for n, c, r in (("poi_troll_cave", 30, 20), ("poi_lake_cave", 30, 22), ("poi_summit", None, None)):
        if c is None:
            src = open(os.path.join(HERE, "../../Tools/ArtGen/art/worldland.py")).read()
            c, r = [int(v) for v in re.search(n + r'": home\((\d+), (\d+)\)', src).groups()]
            c, r = c + 20, r + 15
        x, y = c * 32 + 16, r * 32 + 16
        im = world.crop((x - 32, y - 32, x + 32, y + 32))
        im.alpha_composite(Image.open(art + "Sites/" + n + ".png").convert("RGBA"))
        im.crop((14, 14, 50, 50)).save(os.path.join(OUT, n + ".png"))


def fighter():
    """You in steel, on guard: the game's own fight layers (CombatScene's order), one frame of each."""
    im = Image.new("RGBA", (48, 48))
    for n in ("player_fight_body_hbl", "gear_steel_platelegs", "gear_steel_platebody", "gear_steel_helmet", "gear_steel_shield", "gear_steel_sword", "player_fight_melee_arm"):
        im.alpha_composite(Image.open(os.path.join(HERE, "../../Assets/Resources/Art/Anim", n + ".png")).convert("RGBA").crop((0, 0, 48, 48)))
    im.save(os.path.join(OUT, "fighter.png"))


def grain(w, h, seed, n=6):
    r = np.random.RandomState(seed)
    out = np.zeros((h, w))
    for k in range(n):
        s = 2 ** (n - k)
        g = r.rand(h // s + 2, w // s + 2)
        y, x = np.mgrid[0:h, 0:w] / s
        i, j = y.astype(int), x.astype(int)
        v, u = y - i, x - j
        out += ((g[i, j] * (1 - u) + g[i, j + 1] * u) * (1 - v) + (g[i + 1, j] * (1 - u) + g[i + 1, j + 1] * u) * v) * s
    return (out - out.min()) / (out.max() - out.min())


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def cave(w=440, h=92):
    """The Troll Cave: heaped rock lit by a cook fire in the middle and a hung lantern each side."""
    rnd = random.Random(4)
    pts = np.array([(rnd.uniform(-6, w + 6), rnd.uniform(-6, h + 6)) for _ in range(620)])
    y, x = np.mgrid[0:h, 0:w].astype(float)
    d = np.stack([(x - px) ** 2 + ((y - py) * 1.35) ** 2 for px, py in pts])
    near = np.argsort(d, 0)[:2]
    d1, d2 = np.sqrt(np.take_along_axis(d, near, 0))
    cx, cy = pts[near[0]][..., 0], pts[near[0]][..., 1]
    tone = np.array([rnd.uniform(.72, 1.1) for _ in pts])[near[0]]
    lights = [(222, 60, 150, (1.0, .60, .26), 1.5), (52, 30, 80, (1.0, .74, .38), 1.0), (392, 30, 80, (1.0, .74, .38), 1.0), (222, 10, 150, (.34, .42, .56), .42)]
    base = np.array([96, 88, 84.])
    lum = np.zeros((h, w, 3)) + np.array([.21, .20, .22])
    for lx, ly, rad, col, pw in lights:
        dist = np.hypot(x - lx, (y - ly) * 1.2)
        fall = np.clip(1 - dist / rad, 0, 1) ** 1.4 * pw
        nx, ny = (x - cx) / 9, (y - cy) / 7  # each stone is a bump lit from the light's side
        face = np.clip(.62 + (nx * (lx - x) + ny * (ly - y)) / (dist + 6) * .75, .12, 1.4)
        lum += (fall * face)[..., None] * np.array(col)
    edge = np.clip((d2 - d1) / 2.6, .28, 1)
    v = lum * (edge * tone * (.86 + .28 * grain(w, h, 3)))[..., None]
    hall = np.hypot((x - 222) / 118, (y - 66) / 54)  # the passage behind the fire
    deep = np.clip((1 - hall) * 5, 0, 1)[..., None]
    v = v * (1 - deep * .5)
    floor = h - 17 + np.round(grain(w, 1, 9)[0] * 3)
    fl = y >= floor
    pebble = .75 + .45 * grain(w, h, 12) + ((x + 2 * y) % 7 < 1) * -.08
    v[fl] = (lum * 1.0 * pebble[..., None])[fl] * .9
    lvl = 11.
    v = np.floor(v * lvl + BAYER[(y.astype(int) % 4), (x.astype(int) % 4)][..., None] * .9) / lvl
    img = np.clip(v * base * 1.65, 6, 255)
    im = Image.fromarray(img.astype("uint8")).convert("RGBA")
    px = im.load()

    def put(X, Y, col):
        if 0 <= X < w and 0 <= Y < h:
            px[int(X), int(Y)] = tuple(col) + (255,)
    for cx0, top, n in ((96, 0, 15), (118, 0, 9), (150, 0, 20), (292, 0, 18), (318, 0, 10), (346, 0, 14), (18, 0, 12), (424, 0, 13)):  # stalactites
        for j in range(n):
            hw = max(0, round((1 - j / n) * n * .22))
            for i in range(-hw, hw + 1):
                put(cx0 + i, top + j, (92, 78, 70) if i <= -hw + 1 else (46, 38, 36) if i > 0 else (64, 54, 50))
    for lx in (52, 392):  # lanterns on chains
        for j in range(0, 22, 2):
            put(lx, j, (120, 96, 60))
        for j in range(8):
            for i in range(-3, 4):
                edgep = abs(i) == 3 or j in (0, 7)
                put(lx + i, 22 + j, (90, 66, 36) if edgep else (255, 226, 140) if abs(i) < 2 and 1 < j < 6 else (240, 176, 84))
    fy = h - 19
    for i in range(-15, 16):  # hearth stones, logs, flames, a pot on a tripod
        for j in range(4):
            if (i // 5 + j // 4) % 1 == 0 and abs(i) < 15 - j:
                put(222 + i, fy + 3 - j, (110, 96, 86) if (i + 20) % 5 else (52, 44, 42))
    for i in range(-10, 11):
        flame = 13 + 5 * np.sin(i * 1.7) + 3 * np.sin(i * .9 + 1) - abs(i) * 1.1
        for j in range(int(max(0, flame))):
            f = j / max(1, flame)
            put(222 + i, fy - 1 - j, (255, 238, 160) if f < .28 and abs(i) < 6 else (255, 186, 70) if f < .55 else (236, 112, 40) if f < .85 else (168, 52, 28))
    for k in range(27):
        put(222 - 14 + k * .52, fy + 2 - k, (74, 52, 34)); put(222 + 14 - k * .52, fy + 2 - k, (52, 36, 24))
    for j in range(8):
        for i in range(-7, 8):
            if abs(i) <= 7 - max(0, j - 5) * 2:
                put(222 + i, fy - 21 + j, (34, 30, 32) if i > -4 else (72, 64, 64))
    for i in range(-8, 9):
        put(222 + i, fy - 22, (96, 86, 82))
    r2 = random.Random(8)
    for gx, n in ((84, 26), (352, 30), (130, 12)):  # what they dug up: heaps of ore with a glint
        for k in range(n * 7):
            i = r2.gauss(0, n * .36)
            top = max(0, (1 - abs(i) / n)) * n * .46
            j = r2.uniform(0, top)
            col = r2.choice([(120, 92, 66), (92, 72, 58), (74, 88, 104), (146, 112, 70)])
            for a in range(3):
                for b in range(2):
                    put(gx + i + a, fy + 4 - j + b, [min(255, q + (24 if not b else -16)) for q in col])
        for k in range(5):
            put(gx + r2.uniform(-n * .5, n * .5), fy + 2 - r2.uniform(0, n * .24), (255, 226, 130))
    im.save(os.path.join(OUT, "cave.png"))


def board(w=334, h=186):
    """The bounty board: worn planks in a heavier frame (drawn at 3x on the page)."""
    r = np.random.RandomState(2)
    im = np.zeros((h, w, 3))
    y, x = np.mgrid[0:h, 0:w]
    row = y // 14
    g = np.stack([np.interp((np.arange(w) + r.randint(999)) / 9, np.arange(200), r.rand(200)) for _ in range(h)])
    v = .66 + .22 * (r.rand(40)[row]) + .26 * (g - .5)
    v = np.where(y % 14 == 0, .30, np.where(y % 14 == 1, v * 1.18, np.where(y % 14 == 13, v * .72, v)))
    for k in range(h // 14 + 1):
        for s in r.randint(20, w - 20, 2):
            v[k * 14 + 1:k * 14 + 13, s] = .32
            for dx in (-3, 4):
                v[min(h - 1, k * 14 + 5), s + dx] = 1.5
    f = 7
    fr = (x < f) | (x >= w - f) | (y < f) | (y >= h - f)
    dist = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    v = np.where(fr, .92 + .3 * (g - .5) + np.where(dist == 1, .3, 0) - np.where(dist == f - 1, .35, 0) - np.where(dist == 0, .6, 0), v * np.where(dist < f + 3, .62, 1))
    v = np.floor(np.clip(v, .1, 1.5) * 9 + BAYER[y % 4, x % 4] * .8) / 9
    im = np.clip(v[..., None] * np.where(fr[..., None], [122, 80, 46], [84, 56, 36]), 0, 255)
    Image.fromarray(im.astype("uint8")).save(os.path.join(OUT, "board.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, f in dict(cave_hound=hound, troll_digger=digger, mossback=mossback, slayer=icon, charm=charm, tusk=tusk, torn=torn, fresh=fresh, coat=coat).items():
        render(f, STYLES["pixel"]).save(os.path.join(OUT, n + ".png"))
    places()
    fighter()
    cave()
    board()
