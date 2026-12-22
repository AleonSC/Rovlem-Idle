"""The look weapons redrawn pixel by pixel, held by each of the three floating-hand styles (hands_only.py).
Run: python3 mockups/floating-hands/weapons.py   (writes weapons-*.png next to this file)
"""
import os

from PIL import Image, ImageDraw

import hands_only as h
import proposed as p
import anim
from art import arms, wardrobe as w
from art.core import font, hexc, render, shade
from art.fight_gear import kite_shield

STEEL, GOLD = hexc("#b9c2cf"), hexc("#d6a83c")
PAL = {
    "L": hexc("#f2f6fb"), "S": STEEL, "s": shade(STEEL, 0.72), "d": shade(STEEL, 0.5),
    "W": hexc("#94623a"), "w": hexc("#643f22"), "K": hexc("#3f2a1c"), "k": hexc("#5e4230"),
    "G": GOLD, "g": shade(GOLD, 0.68), "Y": hexc("#ffe08a"), "R": hexc("#c4392f"), "r": hexc("#84231f"),
    "O": hexc("#6fb0f0"), "o": hexc("#3f74c4"), "H": hexc("#eaf6ff"), "t": hexc("#efe8d2"),
    "B": w.BLADE, "C": w.CORE, "M": hexc("#aab2be"), "m": hexc("#6b7380"),
}


def shaft(n, a="Ww", wrap=(), at=4, wide=9):
    """n rows of a two-pixel pole; the rows in wrap are leather."""
    return [("." * at + ("Kk" if i in wrap else a)).ljust(wide, ".") for i in range(n)]


# Rows top to bottom; grip: the pixel the hand closes on.
ART = {
    "sword": (["....L....", "...LSs...", "...LSs..."] + ["...LSs...", "...LSs..."] * 5 + ["...LSs..."] +
              ["..gGYGg..", ".GG.R.GG.", ".g.KkK.g.", "...kKk...", "...KkK...", "...kKk...", "...GYG...", "....g...."], (4, 17)),
    "axe": (["...GG....", "...Ww.sS.", "..sWwSSSL", ".ssWwSSSL", ".ssGGSSSL", ".ssWwSSSL", "..sWwSSSL", "...Ww.sSL", "...Ww..S."] +
            shaft(17, wrap=(5, 6, 7, 8, 9), at=3) + ["...GG...."], (4, 16)),
    "spear": (["....L....", "...LS....", "...LSs...", "..LLSss..", "..LLSss..", "..LLSss..", "...LSs...", "...gGg...", "..RRRRR..",
               "..rR.Rr..", "..r.W.r.."] + shaft(17, wrap=(7, 8, 9, 10)) + ["....GG..."], (4, 20)),
    "staff": (["...OOO...", "..OHHOo..", "W.OHOOo.W", "W.OOOoo.w", "Ww.ooo.Ww", ".Ww...Ww.", "..WwWWw..", "...GYG...", "....Ww..."] +
              shaft(18, wrap=(8, 9, 10, 11)) + ["....GG..."], (4, 18)),
    "bow": (["GG.......", ".tWw.....", ".t.Ww....", ".t..Ww...", ".t...Ww..", ".t...WWw.", ".t....Ww.", ".t....Ww.", ".t....GG.", ".t....Kk.",
             ".t....kK.", ".t....Kk.", ".t....GG.", ".t....Ww.", ".t....Ww.", ".t...WWw.", ".t...Ww..", ".t..Ww...", ".t.Ww....", ".tWw.....",
             "GG......."], (6, 10)),
    "blade": (["....B....", "...BCB..."] + ["...BCB..."] * 13 + ["..mMMMm..", "...MHm...", "...KKK...", "...MRm...", "...KKK...", "...MHm...", "...mmm..."],
              (4, 18)),
}
# Portrait: the pixel the grip sits on (32 px); side view: the same (48 px).
FRONT = {"sword": (27, 22), "axe": (26, 21), "spear": (26, 21), "staff": (26, 20), "bow": (28, 19), "blade": (27, 22)}
SIDE = {"sword": (22, 30), "axe": (23, 32), "spear": (23, 33), "staff": (23, 32), "bow": (24, 32), "blade": (23, 32)}


def put(c, k, at):
    rows, grip = ART[k]
    px = c.img.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            q = (at[0] + x - grip[0], at[1] + y - grip[1])
            if ch != "." and 0 <= q[0] < c.n and 0 <= q[1] < c.n:
                px[q] = PAL[ch]


def shield(c, cx=7, cy=21, r=5.6):
    """Round: planks inside a steel rim, rivets, a gold boss."""
    px = c.img.load()
    for y in range(cy - 6, cy + 7):
        for x in range(max(0, cx - 6), cx + 7):
            dx, dy = x - cx, y - cy
            e = (dx * dx + dy * dy) ** 0.5
            if e > r:
                continue
            if e > r - 1.3:
                col = PAL["L"] if dx + dy < -5 else PAL["S"] if dx + dy < 1 else PAL["s"] if dx + dy < 6 else PAL["d"]
            else:
                col = PAL["w"] if dx in (-2, 2) else shade(PAL["W"], 1.12) if dx < -2 else PAL["W"] if dx < 2 else shade(PAL["W"], 0.82)
            px[x, y] = col
    for x, y, ch in ((-1, -1, "Y"), (0, -1, "G"), (1, -1, "G"), (-1, 0, "G"), (0, 0, "Y"), (1, 0, "g"), (-1, 1, "G"), (0, 1, "g"), (1, 1, "g")):
        px[cx + x, cy + y] = PAL[ch]


def front_weapon(c, sword):
    k = w.WEAPON[0]
    if k == "sword":
        shield(c)
    if k != "none":
        put(c, k, FRONT[k])


def look_pose(k, bob):
    if k == "none":
        return OLD_LOOK(k, bob)
    body = anim.player_pose(0, bob, "player", None, "steal", arm=False)

    def draw(c):
        body(c)
        if k == "sword":
            kite_shield("#b9c2cf", face="#94623a", boss="#d6a83c")(c, bob / 48, 7)
        at = (SIDE[k][0], SIDE[k][1] + bob)
        put(c, k, at)
        p.LAST[0] = (1.0, 0.0)
        h.stamp(c, (at[0] + 0.5) / 48, (at[1] + (2.5 if k in ("sword", "blade") else 0.5)) / 48, p_skin, w.CLOTH)
    return draw


p_skin = hexc("#e0b48e")
OLD_FRONT, OLD_LOOK, OLD_GRIP = w.front_weapon, anim.look_pose, dict(arms.GRIP)


def hand(c, x, y, skin, cloth, far=False, width=arms.W):
    if width == arms.FRONT_W:  # the portrait's weapon hand: knuckles stacked down the grip
        p.LAST[0] = (1.0, 0.0)
        h.stamp(c, x, y, skin, cloth, far)
    else:
        HAND(c, x, y, skin, cloth, far, width)


HAND = h.hand


def use(new):
    w.front_weapon = front_weapon if new else OLD_FRONT
    anim.look_pose = look_pose if new else OLD_LOOK
    arms.GRIP.clear()
    arms.GRIP.update({k: ((x + 0.5) / 32, (y + 0.5) / 32) for k, (x, y) in FRONT.items()} if new else OLD_GRIP)
    h.hand = hand if new else HAND


def front_reach(c, skin, cloth):
    """No arm, so nothing to draw before the weapon."""


def compare():
    """Weapons alone, now and new, big."""
    from art.core import STYLES
    from art.basics import _player_kit
    ks = [k for k in w.WEAPONS if k != "none"]
    S = Image.new("RGBA", (90 + 250 * len(ks), 2 * 270 + 30), hexc("#3a3f4a"))
    d = ImageDraw.Draw(S)
    for r, new in enumerate((False, True)):
        use(new)
        d.text((10, 30 + r * 270 + 130), "new" if new else "now", fill="white", font=font(20, True), anchor="lm")
        for i, k in enumerate(ks):
            w.WEAPON[0] = k
            im = render(lambda c: w.front_weapon(c, _player_kit), STYLES["pixel"])
            S.alpha_composite(im.resize((256, 256), Image.NEAREST), (90 + i * 250 - 40, 30 + r * 270))
            if not r:
                d.text((90 + i * 250 + 125, 16), k.capitalize(), fill="white", font=font(18, True), anchor="mm")
    w.WEAPON[0] = "sword"
    S.save(os.path.join(p.HERE, "weapons-now-new.png"))


if __name__ == "__main__":
    compare()
    use(True)
    arms.front_reach = front_reach
    ks = [k for k in w.WEAPONS if k != "none"]
    h.sheet("weapons-portraits.png", [(k.capitalize(), lambda k=k: p.portrait("adventurer", k)) for k in ks]
            + [(t, lambda o=o, k=k: p.portrait(o, k)) for t, o, k in (
                ("Knight", "knight", "sword"), ("Pirate", "pirate", "axe"), ("Wizard", "wizard", "staff"),
                ("Ranger", "ranger", "bow"), ("Gravecloth", "gravecloth", "spear"), ("Sentinel", "sentinel", "blade"))], 6)
    h.sheet("weapons-poses.png", [(k.capitalize(), lambda k=k: p.side("adventurer", k)) for k in ks]
            + [(t, lambda o=o, k=k: p.side(o, k)) for t, o, k in (
                ("Knight", "knight", "sword"), ("Pirate", "pirate", "axe"), ("Wizard", "wizard", "staff"),
                ("Ranger", "ranger", "bow"), ("Gravecloth", "gravecloth", "spear"), ("Sentinel", "sentinel", "blade"))], 6)
