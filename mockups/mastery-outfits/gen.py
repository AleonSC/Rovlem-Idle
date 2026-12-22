"""Mockup art for the level 99 outfits (outfits.py): portraits 32 px, on the game's own ArtGen canvas and hands.
Mockup only: nothing here is wired into the game. Run: python3 gen.py (writes art/ and sheet-*.png), then node shot.js."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
sys.path.insert(0, HERE)
from art import arms, look_weapons  # noqa: E402
from art.core import STYLES, hexc, render, shade  # noqa: E402
import outfits  # noqa: E402

SKIN = hexc("#e0b48e")
PAIR = {"Y": "G", "G": "G", "a": "a", "E": "E", "b": "b", "V": "V"}  # letters that keep their colour on the dark side


def tone(pal, ch, right):
    if right and ch not in PAIR and ch.isupper():
        return hexc(pal[ch.lower()]) if ch.lower() in pal and ch.lower() not in "abg" else shade(hexc(pal[ch]), 0.72)
    return hexc(pal[ch])


def _dot(c, x, y, col):
    if 0 <= x < c.n and 0 <= y < c.n:
        c.img.putpixel((x, y), col)


W = {"W": "#94623a", "w": "#643f22", "S": "#b9c2cf", "s": "#7d8794", "L": "#f2f6fb", "G": "#e0b040", "g": "#94702a", "Y": "#fff0a0", "K": "#472c1a",
     "R": "#c4392f", "r": "#84231f", "F": "#ff9a2e", "f": "#e0571e", "A": "#58e0e8", "a": "#2f98a8", "P": "#c06ae0", "p": "#8a44a8", "t": "#efe6d0", "T": "#c4b89c",
     "V": "#4a3aa0", "v": "#8f7af0", "H": "#e8dcff", "Q": "#7ab048", "q": "#4f7a30", "i": "#3c414c", "I": "#5b616e", "O": "#e58ab4", "B": "#3f74b8"}


def pole(n, a="Ww"):
    return ["....%s..." % a] * n


# Trade tools in a golden 99 finish: rows, the grip's pixel in them, the grip's pixel in the portrait.
TOOLS = {
    "axe": (["...GG....", "...Ww.YG.", "..GWwGYYY", ".GGWwGGYY", ".GGGGQGGY", ".GGWwGGYY", "..GWwGYYY", "...Ww.YG."] + ["...Ww...."] * 17 + ["...GG...."], (4, 15), (26, 21)),
    "pick": (["...GYG...", ".GGWwYYG.", "GG.Ww.GYG", "G..Ww..GG", "...Ww...G"] + ["...Ww...."] * 17 + ["...GG...."], (4, 14), (26, 21)),
    "rod": (["...GGG...", "...W..t..", "...W..t..", "...W..t..", "...W..t..", "...Ww.t..", "...Ww.R..", "...Ww.G..", "...WwGG..", "...Ww....", "...Ww....",
             "...Ww....", "...Ww....", "...GYG...", "...KK....", "...KK....", "...KK....", "...KK....", "...GG...."], (4, 15), (26, 21)),
    "basket": (["..GGG..", ".G...G.", "GOQ.OQG", "OYOQOYO", "QOQOQOQ", "GGGGGGG", "WwWwWwW", "wWwWwWw", ".wWwWw."], (3, 0), (26, 22)),
    "key": (["..GGG..", ".GY.YG.", ".G...G.", ".GY.YG.", "..GGG..", "...G...", "...G...", "...G...", "...G...", "...GGG.", "...G...", "...GG..", "...G..."], (3, 6), (26, 20)),
    "fork": (["G..G..G", "Y..Y..Y", "G..G..G", "G..G..G", "GGGGGGG", "...G..."] + ["...W..."] * 18 + ["...G..."], (3, 15), (26, 21)),
    "crook": (["..GGGG...", ".GY..GG..", ".G....G..", "......GG.", "......G..", ".....GG..", "....GG..."] + ["....Ww..."] * 17 + ["....GG..."], (4, 14), (26, 20)),
    "spyglass": (["..YG.", ".GGGg", ".WWWw", ".WWWw", ".GGGg", "..Ww.", "..Ww.", "..GG.", "..WW.", "..WW.", "..GG."], (3, 8), (26, 21)),
    "map": ([".ttttttt", "tttRtttT", "ttRttqtT", "tRttqqtT", "tttttttT", "TTTTTTT."], (4, 4), (26, 22)),
    "hammer": ([".IIIIII..", "IIIFFIIG.", "IIFYYFIG.", "IIIFFIIG.", ".iiiiii..", "...Ww....", "...Ww....", "...Ww....", "...Ww....", "...Ww....", "...KK....", "...KK....", "...GG...."], (4, 10), (26, 21)),
    "ladle": (["..GGG..", ".GYFFG.", ".GFFFG.", "..GGG..", "...G...", "...G...", "...G...", "...G...", "...G...", "...W...", "...W...", "...G..."], (3, 9), (26, 21)),
    "gem": (["...Y...", "..AAA..", ".AAYAa.", "AAYAAaa", ".AAAaa.", "..Aaa..", "...a...", ".......", "......."], (3, 8), (26, 21)),
    "arrow": (["...L...", "..LSs..", "..LSs..", "...W..."] + ["...W..."] * 14 + ["..tRt..", ".ttRtt.", ".ttRtt.", ".tt.tt."], (3, 13), (26, 21)),
    "quill": ([".....tt", "....ttt", "...tttT", "..tBtTT", "..ttBT.", "..tBT..", "..GT...", "..G....", "..G....", ".G....."], (2, 7), (26, 21)),
    "potion": (["..WW..", "..tt..", "..tt..", ".tPPt.", "tPYPPt", "tPPPpt", "tPppPt", ".tttt."], (3, 7), (26, 21)),
    "censer": (["..GYG..", ".GFYFG.", ".GFFFG.", "..GGG..", "...G...", "..GYG..", "...G..."] + ["...G..."] * 17, (3, 14), (26, 20)),
    "mallet": ([".GWWWWWG.", ".GWWWWwG.", ".GWWWWwG.", ".GwwwwwG.", "....WW...", "....WW...", "....WW...", "....WW...", "....KK...", "....KK...", "....GG..."], (4, 8), (26, 21)),
    "orb": (["...Y...", "..vvv..", ".vHHvV.", "YvHvvVY", ".vvvVV.", "..VVV..", "...Y...", ".......", "......."], (3, 8), (26, 21)),
    "banner": (["....Y....", "....G....", "..RRGRRR.", "..RRYRRR.", "..RYYYRR.", "..RRYRRR.", "..RRGRRR.", "..Rr.rRr.", "..r...r.."][:0]
               + ["....Y....", "....GRRRR", "....GRYRR", "....GYYYR", "....GRYRR", "....GRRRR", "....GRR.."] + ["....W...."] * 17 + ["....G...."], (4, 14), (25, 20)),
}


def held(c, tool, hand):
    """The tool in the right hand and both hands."""
    own, rim = hand
    own, rim = hexc(own), hexc(rim)

    def stamp(x, y, way, spread, mirror=False):
        px = c.img.load()
        cells = arms._turned(arms.STAMPS[32][1 if spread else 0], way[0], way[1], mirror)
        for (i, j), ch in cells.items():
            for q in ((x + i + 1, y + j), (x + i - 1, y + j), (x + i, y + j + 1), (x + i, y + j - 1)):
                if (q[0] - x, q[1] - y) not in cells and 0 <= q[0] < c.n and 0 <= q[1] < c.n and px[q][3] == 255:
                    px[q] = (28, 19, 13, 255)
        for (i, j), ch in cells.items():
            _dot(c, x + i, y + j, {"H": own, "h": shade(own, 0.7), "C": rim}[ch])
    if tool != "sword":
        stamp(6, 23, arms.DOWN, True)
    if tool in ("none", None):
        stamp(25, 23, arms.DOWN, True, True)
        return
    if tool in TOOLS:
        rows, grip, at = TOOLS[tool]
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != ".":
                    _dot(c, at[0] + x - grip[0], at[1] + y - grip[1], hexc(W[ch]))
    else:
        if tool == "sword":
            look_weapons._shield(c)
        at = look_weapons.FRONT[tool]
        look_weapons._put(c, tool, at)
    stamp(at[0], at[1], arms.RIGHT, False, True)


def portrait(skill, tool=True):
    name, own, hand, (y0, rows, extra), item = outfits.O[skill]
    pal = dict(outfits.SHARED, **{"R": "#c4392f", "r": "#84231f", "A": "#8fe8ff", "h": "#3a2a22"})
    pal.update(own)

    def draw(c):
        c.ellipse(0.22, 0.88, 0.78, 0.96, (0, 0, 0, 70))
        for i, row in enumerate(rows):
            assert len(row) == 9, (skill, i, row)
            for j, ch in enumerate(row):
                if ch != ".":
                    _dot(c, 7 + j, y0 + i, tone(pal, ch, False))
                    _dot(c, 24 - j, y0 + i, tone(pal, ch, True))
        for x, y, ch in extra:
            _dot(c, x, y, hexc(pal[ch]))
        held(c, item if tool else "none", hand)
    return render(draw, STYLES["pixel"])


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    os.makedirs(os.path.join(HERE, "art"), exist_ok=True)
    ims = []
    for s in outfits.O:
        im = portrait(s)
        im.save(os.path.join(HERE, "art", s + ".png"))
        portrait(s, False).save(os.path.join(HERE, "art", s + "_plain.png"))
        ims.append((s, im))
    if len(sys.argv) > 1:
        cols = 6
        z = 8
        rows = -(-len(ims) // cols)
        sh = Image.new("RGBA", (cols * 34 * z, rows * 36 * z), (62, 66, 76, 255))
        d = ImageDraw.Draw(sh)
        for i, (s, im) in enumerate(ims):
            x, y = i % cols * 34 * z, i // cols * 36 * z
            sh.alpha_composite(im.resize((32 * z, 32 * z), 0), (x + z, y + 20))
            d.text((x + 10, y + 4), s + " / " + outfits.O[s][0], fill="white")
        sh.save(sys.argv[1])
    print(len(ims))
