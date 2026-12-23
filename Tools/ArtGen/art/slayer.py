"""Slayer and the Troll Cave: the skill's icon and pet, the cave's monsters, what they and the points shop give, the
shop's icons (Art/Ui) and the bounty board (Art/Ui/bounty_board; the posters on it are notices.py's papers and pins). Looks approved in mockups/slayer."""
import os

import numpy as np
from PIL import Image

from .core import hexc, shade

SHADOW, EYE = (0, 0, 0, 70), (20, 14, 10, 255)
BONE, BONE_DK, RED, GOLD = "#e6dcc0", "#b3a582", "#c2483f", "#d9ad55"


def cave_hound():
    fur, dark, belly = hexc("#76685c"), hexc("#4a4039"), hexc("#9a8a74")

    def draw(c):
        c.ellipse(.08, .86, .94, .96, SHADOW)
        c.line([(.80, .50), (.93, .36), (.96, .20)], dark, .07)  # tail
        for x in (.36, .74):  # far legs
            c.rect(x, .66, x + .08, .90, dark)
        c.ellipse(.28, .38, .88, .74, fur)
        c.ellipse(.36, .58, .78, .75, belly)
        for x, y in ((.40, .40), (.50, .37), (.60, .37), (.70, .39)):  # hackles
            c.poly([(x - .05, y + .04), (x + .01, y - .08), (x + .05, y + .04)], dark)
        for x in (.28, .66):
            c.rect(x, .64, x + .10, .90, fur)
            c.rect(x - .04, .86, x + .10, .92, shade(fur, 1.2))
        c.ellipse(.10, .26, .46, .60, fur)  # head
        c.poly([(.18, .30), (.16, .10), (.30, .26)], dark)
        c.poly([(.32, .28), (.40, .10), (.44, .32)], fur)
        c.rect(.32, .52, .46, .58, hexc("#6b2f28"))  # an iron-studded collar
        c.rect(.36, .53, .39, .57, hexc("#c8ccd2"))
        c.poly([(.02, .44), (.22, .38), (.24, .58), (.04, .56)], belly)  # snout
        c.rect(.01, .43, .08, .49, hexc("#1c1512"))
        c.rect(.06, .56, .22, .60, hexc("#7a2a2a"))
        for x in (.08, .15):
            c.poly([(x, .55), (x + .05, .55), (x + .025, .62)], hexc("#f3ead2"))
        c.rect(.21, .36, .28, .42, hexc("#ffb13d"))
    return draw


def troll_digger():
    skin, dk, cloth = hexc("#8b8a6a"), hexc("#6d6c52"), hexc("#5a4630")

    def draw(c):
        c.ellipse(.14, .88, .88, .97, SHADOW)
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
        c.ellipse(.36, .08, .76, .32, hexc("#8a6a34"))  # miner's cap, its candle lit
        c.rect(.32, .24, .80, .29, hexc("#6d5128"))
        c.circle(.56, .18, .06, hexc("#fff0b0"))
        c.rect(.44, .33, .49, .38, hexc("#ffd84a"))
        c.rect(.60, .33, .65, .38, hexc("#ffd84a"))
        c.ellipse(.49, .36, .61, .44, shade(skin, 1.15))
        c.poly([(.46, .47), (.50, .40), (.53, .47)], hexc("#f3ead2"))
    return draw


def old_mossback():
    skin, dk, moss, ml = hexc("#5f6f5c"), hexc("#445244"), hexc("#5c8a34"), hexc("#8dbb4a")

    def draw(c):
        c.ellipse(.02, .88, .98, .98, SHADOW)
        c.rect(.22, .74, .38, .94, dk)
        c.rect(.60, .74, .76, .94, dk)
        c.ellipse(.08, .20, .92, .88, skin)
        c.ellipse(.52, .24, .92, .88, dk)
        c.ellipse(.06, .12, .94, .46, moss)  # the hill on his back
        for x, y, r in ((.18, .20, .07), (.40, .13, .08), (.62, .15, .07), (.80, .24, .06)):
            c.circle(x, y, r, ml)
        c.line([(.30, .14), (.28, .03)], hexc("#c9b28a"), .05)  # mushrooms
        c.ellipse(.19, -.02, .38, .07, hexc(RED))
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
        c.circle(.50, .78, .05, hexc(GOLD))
    return draw


def icon_slayer():
    """A horned skull over crossed blades."""
    bone, dk = hexc(BONE), hexc(BONE_DK)

    def draw(c):
        for a, b in (((.08, .90), (.88, .10)), ((.92, .90), (.12, .10))):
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
    return draw


def pet_bloodhound():
    """Snare: long ears, a longer nose, always on a trail."""
    coat, saddle, tan = hexc("#b5713a"), hexc("#5a3626"), hexc("#e0a868")

    def draw(c):
        c.ellipse(.16, .88, .88, .96, SHADOW)
        c.line([(.80, .60), (.92, .44), (.90, .32)], saddle, .06)  # tail
        for x in (.44, .74):
            c.rect(x, .72, x + .08, .92, shade(coat, .75))
        c.ellipse(.34, .44, .86, .80, coat)
        c.ellipse(.50, .42, .86, .62, saddle)
        for x in (.36, .66):
            c.rect(x, .72, x + .09, .92, coat)
            c.rect(x - .03, .88, x + .09, .93, tan)
        c.ellipse(.16, .16, .54, .56, coat)  # head
        c.ellipse(.02, .36, .36, .60, tan)  # the nose of him
        c.ellipse(.00, .36, .11, .46, EYE)
        c.line([(.08, .54), (.24, .56)], hexc("#7a4630"), .03)
        c.ellipse(.36, .18, .56, .70, saddle)  # ear
        c.ellipse(.39, .22, .47, .62, shade(saddle, 1.35))
        c.circle(.27, .31, .045, (250, 246, 236, 255))
        c.circle(.26, .32, .028, EYE)
        c.line([(.21, .25), (.31, .24)], saddle, .03)
        c.rect(.40, .60, .58, .66, hexc("#8c2f24"))  # collar and tag
        c.circle(.46, .69, .035, hexc(GOLD))
    return draw


def slayers_charm():
    def draw(c):
        c.line([(.30, .06), (.50, .34), (.70, .06)], hexc("#7a5130"), .05)
        c.poly([(.34, .34), (.66, .34), (.60, .66), (.44, .94), (.40, .66)], hexc(BONE))
        c.poly([(.52, .34), (.66, .34), (.60, .66), (.44, .94)], hexc("#c2b48e"))
        c.rect(.32, .30, .68, .40, hexc(GOLD))
        c.circle(.50, .35, .05, hexc(RED))
    return draw


def mossback_tusk():
    def draw(c):
        c.line([(.10, .10), (.24, .60)], hexc("#7a5130"), .04)  # the cord
        c.line([(.66, .06), (.44, .78)], hexc("#7a5130"), .04)
        c.poly([(.20, .84), (.14, .62), (.26, .36), (.52, .14), (.84, .06), (.60, .28), (.50, .52), (.46, .84)], hexc(BONE))
        c.poly([(.46, .84), (.50, .52), (.60, .28), (.84, .06), (.50, .24), (.36, .50), (.34, .84)], hexc("#b9a97f"))
        c.rect(.14, .78, .52, .92, hexc("#5c8a34"))
        c.rect(.14, .76, .34, .82, hexc("#8dbb4a"))
        c.circle(.42, .74, .05, hexc(RED))
    return draw


def torn_poster():
    p = hexc("#e8d5aa")

    def draw(c):
        c.poly([(.18, .10), (.80, .08), (.82, .44), (.62, .40), (.48, .50), (.34, .42), (.18, .48)], p)
        c.poly([(.20, .60), (.36, .54), (.50, .62), (.64, .52), (.84, .58), (.80, .92), (.22, .92)], shade(p, .88))
        c.line([(.30, .20), (.70, .36)], hexc("#a02c24"), .07)
        c.line([(.70, .18), (.32, .38)], hexc("#a02c24"), .07)
        c.line([(.32, .74), (.68, .74)], hexc("#8d6d42"), .04)
        c.line([(.32, .82), (.58, .82)], hexc("#8d6d42"), .04)
    return draw


def fresh_posters():
    def draw(c):
        for dx, dy, f in ((.14, -.02, .75), (.07, .03, .88), (0, .08, 1)):
            c.rect(.16 + dx, .10 + dy, .68 + dx, .84 + dy, shade(hexc("#efdfb9"), f))
        c.rect(.28, .28, .56, .56, hexc("#8d6d42"))
        c.rect(.24, .66, .60, .70, hexc("#8c2f24"))
        c.rect(.24, .76, .50, .80, hexc("#8d6d42"))
        c.circle(.42, .18, .05, hexc(RED))
    return draw


def hunter_hat():
    """The Bounty Hunter outfit's card: the hat and the scarf."""
    def draw(c):
        c.poly([(.28, .52), (.72, .52), (.86, .94), (.14, .94)], hexc("#7a2f2a"))
        c.poly([(.50, .52), (.72, .52), (.86, .94), (.50, .94)], hexc("#5e2420"))
        c.ellipse(.32, .22, .68, .60, hexc("#e0b48e"))
        c.rect(.28, .50, .72, .64, hexc("#c4392f"))
        c.rect(.54, .50, .72, .64, hexc("#84231f"))
        c.ellipse(.06, .24, .94, .38, hexc("#4a3020"))
        c.rect(.30, .06, .70, .30, hexc("#7a5232"))
        c.rect(.30, .22, .70, .28, hexc("#c4392f"))
        c.rect(.38, .41, .44, .47, EYE)
        c.rect(.56, .41, .62, .47, EYE)
        c.line([(.30, .62), (.64, .92)], hexc("#4a3020"), .06)
    return draw


def dungeon_mouth():
    """A dungeon's sign (the Dungeons tab, the queue): a cave mouth with a torch."""
    def draw(c):
        c.poly([(.04, .92), (.10, .46), (.30, .16), (.62, .10), (.88, .36), (.97, .92)], hexc("#6d625c"))
        c.poly([(.10, .46), (.30, .16), (.62, .10), (.50, .24), (.26, .40)], hexc("#93867c"))
        c.poly([(.26, .92), (.28, .60), (.40, .40), (.58, .38), (.72, .56), (.76, .92)], hexc("#140f12"))
        c.line([(.84, .90), (.84, .58)], hexc("#7a5130"), .06)
        c.poly([(.76, .58), (.84, .32), (.92, .58)], hexc("#f08030"))
        c.poly([(.80, .58), (.84, .44), (.88, .58)], hexc("#ffe08a"))
        c.rect(.42, .58, .47, .63, hexc("#ffb13d"))
        c.rect(.56, .58, .61, .63, hexc("#ffb13d"))
    return draw


def chest(full):
    """The end of a run: the big chest (with the boss) or the small one."""
    wood, lid, metal = hexc("#8a5a32"), hexc("#a06c3e"), hexc(GOLD if full else "#9aa0a8")

    def draw(c):
        k = 0 if full else .10
        c.ellipse(.06 + k, .84, .94 - k, .96, SHADOW)
        c.rect(.08 + k, .46 + k, .92 - k, .88, wood)
        c.rect(.08 + k, .22 + 2 * k, .92 - k, .48 + k, lid)
        c.rect(.08 + k, .22 + 2 * k, .92 - k, .27 + 2 * k, shade(lid, 1.25))
        for x in (.16 + k, .76 - k):
            c.rect(x, .22 + 2 * k, x + .08, .88, metal)
        c.rect(.08 + k, .44 + k, .92 - k, .50 + k, metal)
        c.rect(.43, .42 + k, .57, .60 + k, shade(metal, 1.15))
        c.rect(.48, .48 + k, .52, .55 + k, EYE)
        if full:
            c.circle(.50, .33, .06, hexc(RED))
    return draw


SUBJECTS = {
    "cave_hound": ("Monsters", cave_hound()),
    "troll_digger": ("Monsters", troll_digger()),
    "old_mossback": ("Monsters", old_mossback()),
    "slayer": ("Skills", icon_slayer()),
    "dungeon": ("Skills", dungeon_mouth()),
    "pet_slayer": ("Pets", pet_bloodhound()),
    "slayers_charm": ("Items", slayers_charm()),
    "mossback_tusk": ("Items", mossback_tusk()),
    "slayer_torn": ("Ui", torn_poster()),
    "slayer_fresh": ("Ui", fresh_posters()),
    "slayer_outfit": ("Ui", hunter_hat()),
    "dungeon_chest": ("Ui", chest(True)),
    "dungeon_chest_small": ("Ui", chest(False)),
}

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def planks(w=128, h=112):
    """The bounty board's worn planks, tiled both ways behind the posters (its frame is USS)."""
    r = np.random.RandomState(2)
    y, x = np.mgrid[0:h, 0:w]
    g = np.zeros((h, w))
    for row in range(h):  # grain along the plank, wrapping
        k = r.rand(16)
        u = np.arange(w) / w * 16
        i = np.floor(u).astype(int)
        f = u - i
        g[row] = k[i % 16] * (1 - f) + k[(i + 1) % 16] * f
    v = .66 + .22 * r.rand(40)[y // 14] + .26 * (g - .5)
    v = np.where(y % 14 == 0, .30, np.where(y % 14 == 1, v * 1.18, np.where(y % 14 == 13, v * .72, v)))
    for k in range(h // 14):
        s = int(r.randint(8, w - 8))
        v[k * 14 + 1:k * 14 + 13, s] = .32
        for dx in (-3, 4):
            v[k * 14 + 5, s + dx] = 1.5
    v = np.floor(np.clip(v, .1, 1.5) * 9 + BAYER[y % 4, x % 4] * .8) / 9
    rgb = np.clip(v[..., None] * np.array([84, 56, 36]), 0, 255).astype("uint8")
    return Image.fromarray(rgb).convert("RGBA")


def bounty_board(d):
    planks().save(os.path.join(d, "bounty_board.png"))
