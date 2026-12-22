"""The look weapons (Appearance -> Weapon; wardrobe.WEAPONS), pixel by pixel: held in the portrait, in the Appearance
preview, and on their own as the picker's icons. Approved in mockups/floating-hands. Fights show the real gear instead.
"""
from .core import hexc, shade
from .wardrobe import BLADE, CORE, WEAPON, WEAPONS

STEEL, GOLD = hexc("#b9c2cf"), hexc("#d6a83c")
PAL = {
    "L": hexc("#f2f6fb"), "S": STEEL, "s": shade(STEEL, 0.72), "d": shade(STEEL, 0.5),
    "W": hexc("#94623a"), "w": hexc("#643f22"), "K": hexc("#3f2a1c"), "k": hexc("#5e4230"),
    "G": GOLD, "g": shade(GOLD, 0.68), "Y": hexc("#ffe08a"), "R": hexc("#c4392f"), "r": hexc("#84231f"),
    "O": hexc("#6fb0f0"), "o": hexc("#3f74c4"), "H": hexc("#eaf6ff"), "t": hexc("#efe8d2"),
    "B": BLADE, "C": CORE, "M": hexc("#aab2be"), "m": hexc("#6b7380"),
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


def _put(c, k, at, colours=PAL):
    """Weapon k with its grip on pixel at."""
    rows, grip = ART[k]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            q = (at[0] + x - grip[0], at[1] + y - grip[1])
            if ch != "." and 0 <= q[0] < c.n and 0 <= q[1] < c.n:
                c.img.putpixel(q, colours[ch])


def _shield(c, cx=7, cy=21, r=5.6):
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


def front(c):
    """The portrait's weapon (the sword with its shield); the hand closes over it at FRONT (arms.front_grip)."""
    k = WEAPON[0]
    if k == "sword":
        _shield(c)
    if k != "none":
        _put(c, k, FRONT[k])


def side(c, k, bob=0):
    """The preview's weapon. Returns where the hand holds it (a part of the frame): under the guard of a sword."""
    x, y = SIDE[k][0], SIDE[k][1] + bob
    _put(c, k, (x, y))
    return (x + 0.5) / c.n, (y + (2.5 if k in ("sword", "blade") else 0.5)) / c.n


# ---- the Weapon picker's icons (Ui/look_weapon_<id>)

HAND = hexc("#e0b48e")
ICON = dict(PAL, B=hexc("#5ac8ff"))  # the beam close to BLADE but not it, so the icon gets no halo


def icon(k):
    def draw(c):
        if k == "none":  # an open hand
            c.rect(0.30, 0.46, 0.70, 0.86, HAND)
            for x, top in ((0.30, 0.22), (0.41, 0.14), (0.52, 0.16), (0.63, 0.24)):
                c.rect(x, top, x + 0.08, 0.50, HAND)
            c.poly([(0.70, 0.62), (0.84, 0.46), (0.90, 0.50), (0.74, 0.74)], HAND)  # thumb
            c.rect(0.30, 0.80, 0.70, 0.86, shade(HAND, 0.8))
            return
        rows, grip = ART[k]
        mid = 21 if k == "sword" else 16
        if k == "sword":
            _shield(c, 10, 16)
        _put(c, k, (mid - 4 + grip[0], (32 - len(rows)) // 2 + grip[1]), ICON)
    return draw


ICONS = {"look_weapon_" + k: icon(k) for k in WEAPONS}
