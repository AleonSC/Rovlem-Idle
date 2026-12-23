"""Mix and match: the player's outfits as parts the game puts together (head, body, legs with boots, hands).

36 outfits make millions of mixes, so nothing is drawn per outfit. Art/Parts holds, once each:

  Outfits/<id>.png   what the outfit gives: its side-view head, body and legs, the portrait's pieces, its hand colours (atlas)
  Anim/player_*.png  per clip, the clip without an outfit over a map that says where the parts show (clip)
  Look/<weapon>.png  the same for the portrait holding each look weapon ("tool_<skill>": a mastery outfit's own)
  parts.txt          where each part sits in every frame, and where the portrait's parts are cut

Core LookPainter puts them back together with these rules, pixel for pixel as drawing the outfit would (mixcheck.py).
The maps aren't drawn by hand: every clip is drawn again with test patterns for a head, body and legs, and what comes
through says where they show. So a new pose needs nothing here, as long as it draws the player with outfit_art.side_head
and side_body, wardrobe.side_legs and knee, and arms.
"""
import contextlib
import os

import numpy as np
from PIL import Image

from . import arms, core, look_weapons, mastery_art, outfit_art, wardrobe
from .core import OUTLINE, Canvas, Style, hexc, render, shade

SKIN = hexc("#e0b48e")
M = mastery_art.PREFIX

# ---------------------------------------------------------------- the portrait, cut into parts

# neck: the body's first row. hem: the legs' first row (None = a robe: it covers the legs and keeps its own boots).
# over: letters of the head that hang over the body (beards, hoods), down to row `to`. bare: what is under them (left,
# right) when the row below won't do. legs: the letters that are legs from the hem on, where a coat hangs beside them.
# reach: the trousers (left, right) where the outfit's own hem leaves only its boots to see.
# back: what hangs behind the shoulders above the neck (wings, quivers): the body's.
CUTS = {
    "adventurer": dict(neck=14, hem=23), "hooded": dict(neck=13, hem=22), "robe": dict(neck=13, hem=None),
    "wizard": dict(neck=14, hem=None, over="tT", to=16), "knight": dict(neck=13, hem=24),
    "pirate": dict(neck=14, hem=20, legs="78K"), "ranger": dict(neck=14, hem=23, legs="78kn", back=lambda x, y: x > 20 and y > 9),
    "bandit": dict(neck=14, hem=23, over="Mm", to=14), "gravecloth": dict(neck=13, hem=None),
    "bounty_hunter": dict(neck=14, hem=22, over="Rr", to=15, legs="78kn"),
    "circuit": dict(neck=13, hem=22), "sentinel": dict(neck=14, hem=23),
    M + "woodcutting": dict(neck=14, hem=24, over="B0", to=16),
    M + "mining": dict(neck=13, hem=23, over="B0", to=15, bare="Cc", back=lambda x, y: y > 10 and (x < 11 or x > 20)),
    M + "fishing": dict(neck=15, hem=25, over="Ww", to=16), M + "foraging": dict(neck=14, hem=None, over="Hh", to=14),
    M + "thieving": dict(neck=13, hem=24, over="CcV", to=14), M + "farming": dict(neck=15, hem=24),
    M + "husbandry": dict(neck=14, hem=25, over="Hh", to=14), M + "sailing": dict(neck=14, hem=23, over="B0", to=14, legs="CcKk"),
    M + "cartography": dict(neck=15, hem=26), M + "smithing": dict(neck=13, hem=26, over="B0", to=16),
    M + "cooking": dict(neck=15, hem=25), M + "crafting": dict(neck=14, hem=26),
    M + "fletching": dict(neck=13, hem=26, over="Lla", to=15), M + "inscription": dict(neck=14, hem=None, over="Ww", to=15),
    M + "herblore": dict(neck=16, hem=None), M + "devotion": dict(neck=14, hem=None),
    M + "construction": dict(neck=15, hem=27, reach="Bc"), M + "arcana": dict(neck=13, hem=None, over="DdV", to=13),
    M + "hunter": dict(neck=14, hem=25), M + "divination": dict(neck=14, hem=None),
    M + "melee": dict(neck=13, hem=24), M + "ranged": dict(neck=14, hem=25, over="HhLl", to=16, back=lambda x, y: x > 21 and y > 6),
    M + "magic": dict(neck=14, hem=None, over="Tt", to=16),
    M + "hitpoints": dict(neck=13, hem=25, back=lambda x, y: y > 6 and (x < 10 or x > 21)), M + "questing": dict(neck=13, hem=25),
    M + "slayer": dict(neck=13, hem=23, over="NnV", to=14, legs="DdNnKk"),
}


def robed(oid):
    return CUTS[oid]["hem"] is None


def _letters(oid):
    """The portrait as {(x, y): (letter, colour)}, no hands or weapon (what outfit_art.front draws)."""
    m, out = mastery_art.of(oid), {}
    if m:
        return {(x, m.front[0] + i): (ch, m.colour[ch]) for i, row in enumerate(m.front[1]) for x, ch in enumerate(row) if ch != "."}
    y0, rows, extra = outfit_art.FRONT[oid]
    for i, row in enumerate(rows):
        for j, ch in enumerate(row):
            for x, c in ((7 + j, ch), (24 - j, outfit_art.RIGHT.get(ch, ch))):
                if ch != ".":
                    out[x, y0 + i] = (c, outfit_art.COLOUR[c])
    out.update({(x, y): (ch, outfit_art.COLOUR[ch]) for x, y, ch in extra})
    return {q: v for q, v in out.items() if 0 <= q[0] < 32 and 0 <= q[1] < 32}


def split(oid):
    """The portrait's pieces, each {(x, y): colour}: head, body, legs, slits (fill the gaps beside a beard when another
    head is worn) and reach (the trousers left and right of an outfit whose hem hides them)."""
    cut, g = CUTS[oid], _letters(oid)
    neck, hem, over, to = cut["neck"], cut["hem"], cut.get("over", ""), cut.get("to", -1)
    out, under = {"head": {}, "body": {}, "legs": {}, "slits": {}}, []
    for (x, y), (ch, col) in g.items():
        if y < neck:
            part = "body" if cut.get("back") and cut["back"](x, y) else "head"
        elif y <= to and ch in over:
            part = "head"
            under.append((x, y))
        elif hem is not None and y >= hem and ch in cut.get("legs", ch):
            part = "legs"
        else:
            part = "body"
        out[part][x, y] = col
    colour = {ch: col for ch, col in g.values()}
    for x, y in sorted(under, key=lambda q: -q[1]):  # what the beard or hood hid: the cloth below it, up to the neck
        out["body"][x, y] = colour[cut["bare"][x > 15]] if "bare" in cut else out["body"].get((x, y + 1)) or colour[over[0]]
    for y in {q[1] for q in under}:
        xs = [x for x, yy in out["body"] if yy == y]
        for x in range(min(xs) + 1, max(xs)):
            if (x, y) not in out["body"] and (x, y + 1) in out["body"]:
                out["slits"][x, y] = out["body"][x, y + 1]
    out["reach"] = {(i, 0): colour[ch] for i, ch in enumerate(cut.get("reach", ""))}
    return out


# ---------------------------------------------------------------- an outfit's atlas

EDGE = 8                       # a side cell's margin: what the 48 px frame cuts off at rest shows when the worker crouches
CELL = 48 + 2 * EDGE
STRIDES = (0.0, 0.08, -0.08)   # the walk's steps (anim.WALK): the legs are drawn once per step
SIDE = ("head", "body") + STRIDES
FRONT = ("head", "body", "legs", "slits", "back")
PALETTE = 10                   # hand H h C, far hand H h C, knee, foot, reach left, reach right


def _side_cell(oid, what):
    """The 48 px frame's part alone, EDGE px in from the cell's corner."""
    c = Canvas(CELL)
    if what in ("head", "body"):
        {"head": outfit_art.side_head, "body": outfit_art.side_body}[what](c, EDGE, EDGE)
        return c.img
    wardrobe.STRIDE[0] = what
    legs = Canvas(48)
    wardrobe.side_legs(legs, wardrobe.TROUSERS, 0)
    wardrobe.STRIDE[0] = 0.0
    c.img.paste(legs.img, (EDGE, EDGE))
    return c.img


def hand_colours():
    """What the current outfit's gloves are painted with, in the map's order (codes 1-6)."""
    own, rim = arms.glove(SKIN)
    return [arms.tone(own, k) if ch == "H" else arms.tone(own, 0.7 * k) if ch == "h" else arms.tone(rim, k) for k in (1.0, 0.75) for ch in "HhC"]


def atlas(oid):
    """Outfits/<id>.png: a row of side cells (SIDE), a row of 32 px portrait pieces (FRONT), then the PALETTE pixels."""
    im = Image.new("RGBA", (CELL * len(SIDE), CELL + 33))
    keep = wardrobe.CURRENT[0]
    wardrobe.CURRENT[0] = oid
    try:
        for i, what in enumerate(SIDE):
            im.paste(_side_cell(oid, what), (i * CELL, 0))
        pieces = split(oid)
        for i, part in enumerate(FRONT[:4]):
            for (x, y), col in pieces[part].items():
                im.putpixel((i * 32 + x, CELL + y), col)
        if wardrobe.sentinel():  # the ring on its back (outfit_art.front)
            c = Canvas(32)
            c.d.ellipse([6, 5, 25, 24], outline=wardrobe.GLOW)
            im.paste(c.img, (4 * 32, CELL))
        for i, col in enumerate(hand_colours() + list(wardrobe.knee(True, wardrobe.CLOTH))):
            im.putpixel((i, CELL + 32), col)
        for (i, _), col in pieces["reach"].items():
            im.putpixel((8 + i, CELL + 32), col)
    finally:
        wardrobe.CURRENT[0] = keep
    return im


# ---------------------------------------------------------------- the maps

# What the parts may do to a pixel, the map's red byte. SHADE: the clip's own pixel is see-through and lies over them.
# LATE: something hides them that was drawn when their halo already was, so they still glow round it.
# OVER: a glowing glove's halo lies over them (the hand is a layer of its own).
# Its green byte: 1-6 a hand, 7 the kneeling leg, 8 its foot. Its blue byte: the alpha of a glowing glove's halo.
BODY, HEAD, LEGS, EDGED, HALO, SHADE, LATE, OVER = 1, 2, 4, 8, 16, 32, 64, 128

MARK = (3, 250, 7, 255)        # an outline drawn by core.render, in the test passes
TAG = 200                      # a test pattern's blue byte: TAG + which offset or step it was drawn with
_OWN, _RIM = ((200, 10, 250, 255), 1.0), ((90, 240, 30, 255), 1.0)
_LEG, _FOOT = (11, 77, 201, 255), (77, 11, 201, 255)


class Probe:
    """Draws the player with test patterns for parts. pattern(tag): the canvas-filling picture, or None (nothing)."""

    def __init__(self):
        self.offsets, self.whole = [], []

    def _fill(self, c, pattern, tag):
        if pattern is not None:
            c.img.alpha_composite(pattern(c.n, tag))

    @contextlib.contextmanager
    def drawing(self, head=None, body=None, legs=None, marks=False, glow=False, outline=False, robe=False):
        keep = (outfit_art.side_head, outfit_art.side_body, outfit_art.front, wardrobe.side_legs, wardrobe.knee, wardrobe.bloom, arms.glove,
                core.OUTLINE, wardrobe.CURRENT[0])
        self.whole = whole = []

        def tag(dx, dy):
            if (dx, dy) not in self.offsets:
                self.offsets.append((dx, dy))
            return TAG + self.offsets.index((dx, dy))

        def bloom(img, edge):
            whole.append((img, img.copy()))
            return keep[5](img, edge)
        outfit_art.side_head = lambda c, dx=0, dy=0: self._fill(c, head, tag(dx, dy))
        outfit_art.side_body = lambda c, dx=0, dy=0: self._fill(c, body, tag(dx, dy))
        outfit_art.front = lambda c: self._fill(c, body, tag(0, 0))
        wardrobe.side_legs = lambda c, colour, b: self._fill(c, legs, TAG + STRIDES.index(wardrobe.STRIDE[0]))
        wardrobe.bloom = bloom
        if marks:
            arms.glove = lambda skin: (_OWN, _RIM)
            wardrobe.knee = lambda outfit, cloth: (_LEG, _FOOT)
        else:
            arms.glove = lambda skin: ((SKIN, 1.0), (wardrobe.GLOW if glow else SKIN, 1.0))
        if outline:
            core.OUTLINE = MARK
        if robe:  # the fight cuts one short over worn legs
            wardrobe.CURRENT[0] = "robe"
        try:
            yield self
        finally:
            (outfit_art.side_head, outfit_art.side_body, outfit_art.front, wardrobe.side_legs, wardrobe.knee, wardrobe.bloom, arms.glove,
             core.OUTLINE, wardrobe.CURRENT[0]) = keep


def _picture(n, fn):
    y, x = np.mgrid[0:n, 0:n]
    a = np.zeros((n, n, 4), np.uint8)
    fn(a, x, y)
    return Image.fromarray(a, "RGBA")


def coded(n, tag):
    """Every pixel says where on the canvas it is."""
    def fn(a, x, y):
        a[..., 0], a[..., 1], a[..., 2], a[..., 3] = x, y, tag, 255
    return _picture(n, fn)


def plain(col):
    return lambda n, tag: Image.new("RGBA", (n, n), col)


def dots(k):
    """Single pixels three apart, so every other pixel is on some part's edge."""
    def fn(a, x, y):
        a[(x % 3 == k) & (y % 3 == k)] = (120, 121, 122, 255)
    return lambda n, tag: _picture(n, fn)


def read(draw, turned=None):
    """Draws the clips once per test pattern and reads where the parts show.
    draw(): {name: frames}. turned(name): None, or {frame: (the frame it is of, fn turning a picture of that frame)}.
    Returns {name: (clip, map, [frame text])}, clip and map as frame arrays."""
    p = Probe()

    def run(**how):
        with p.drawing(**how):
            made = draw()
            whole = {id(i): first for i, first in p.whole}
            same = {n: [np.asarray(whole[id(f)]) if id(f) in whole else None for f in fr] for n, fr in made.items()}
            return {n: [np.asarray(f).copy() for f in fr] for n, fr in made.items()}, same
    base, same = run()
    marks, glow = run(marks=True, outline=True)[0], run(glow=True)[0]
    shown, first = zip(*[run(**{part: coded}) for part in ("body", "head", "legs")])
    lit = run(body=plain((0, 0, 0, 255)), head=plain((0, 0, 0, 255)), legs=plain((0, 0, 0, 255)), glow=True)[0]
    light, dark = [run(body=plain(c), head=plain(c), legs=plain(c))[0] for c in ((255, 255, 255, 255), (0, 0, 0, 255))]
    edges = [run(body=dots(k), head=dots(k), legs=dots(k), outline=True)[0] for k in (0, 1)]
    robes = run(body=coded, robe=True)[0]
    with p.drawing(marks=True):
        codes = {col[:3]: i + 1 for i, col in enumerate(hand_colours() + [_LEG, _FOOT])}
    assert len(codes) == 8
    out = {}
    for name, frames in base.items():
        clips, maps, texts = [], [], []
        whole = turned(name) if turned else None
        for i, b in enumerate(frames):
            if whole and i in whole:  # an earlier frame, turned, over what stays put: the map says which of its pixels goes where
                of, turn = whole[i]
                m = np.asarray(turn(coded(b.shape[0], 1))).copy()
                m[m[..., 3] == 0] = (0, 0, 0, 255)
                clips.append(b)
                maps.append(m)
                texts.append("t%d" % of)
                continue
            b = b.copy()
            m, text = _map(name, i, b, marks[name][i], glow[name][i], lit[name][i], [s[name][i] for s in shown], [s[name][i] for s in first], light[name][i], dark[name][i],
                           [e[name][i] for e in edges], robes[name][i], codes, p.offsets, same[name][i])
            clips.append(b)
            maps.append(m)
            texts.append(text)
        out[name] = clips, maps, texts
    return out


def _halo(before, after):
    """The alpha of the GLOW laid over each pixel to get from one picture to the other (0: none, or it is something else)."""
    clear, moved = before[..., 3] < 255, (before != after).any(2)  # nothing there, or the soft shadow: a halo takes its place
    out = np.where(clear & moved & (after[..., :3] == wardrobe.GLOW[:3]).all(2), after[..., 3], 0)
    out[out == 255] = 0
    for y, x in zip(*np.nonzero(moved & (before[..., 3] == 255) & (after[..., 3] == 255))):
        was, now = before[y, x, :3].astype(int), after[y, x, :3].astype(int)
        room = np.array(wardrobe.GLOW[:3]) - was
        c = np.abs(room).argmax()
        a = int(round(255 * (now[c] - was[c]) / room[c])) if room[c] else 0
        if 0 < a < 200 and np.abs(was + room * a / 255 - now).max() <= 2:
            out[y, x] = a
    return out


def _map(name, i, base, marks, glow, lit, shown, first, light, dark, edges, robe, codes, offsets, same):
    h, w = base.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    m = np.zeros((h, w, 4), np.uint8)
    m[..., 3] = 255
    flags = np.zeros((h, w), np.uint8)
    see = (light[..., :3].astype(int) - dark[..., :3]).max(2)  # how much of a part comes through
    shade_ = (see > 0) & (see < 255) & (light[..., 3] == 255) & (dark[..., 3] == 255)
    rows, at = {}, []
    for bit, s in zip((BODY, HEAD, LEGS), shown):
        clear = (see == 255) & (s[..., 3] == 255) & (s[..., 2] >= TAG) & (s != base).any(2)
        tags = set(s[..., 2][clear].tolist())
        assert len(tags) <= 1, "%s frame %d draws a part twice" % (name, i)
        at.append(tags.pop() - TAG if tags else None)
        flags[clear] |= bit
        flags[shade_ & (s != base).any(2)] |= bit
        for y in np.unique(yy[clear]):
            row = clear[y]
            moved = set(zip((xx[y][row] - s[y][row][:, 0]).tolist(), (y - s[y][row][:, 1].astype(int)).tolist()))
            assert len(moved) == 1, "%s frame %d bends a row of the player" % (name, i)
            assert rows.setdefault(int(y), min(moved)) == min(moved), "%s frame %d moves the parts apart" % (name, i)
    bands, last = [], None
    for y in sorted(rows):
        if rows[y] != last:
            last = rows[y]
            bands.append((y if bands else 0,) + last)
    cut = (flags & BODY > 0) & (robe != shown[0]).any(2)  # where a robe ends early: from a row on
    if cut.any():
        cut = int(yy[cut].min()) - bands[-1][2]
    flags[shade_] |= SHADE
    for s, f in zip(shown, first):
        if f is not None:
            flags[(f[..., 2] >= TAG) & (f[..., 3] == 255) & (f != base).any(2) & (f != s).any(2)] |= LATE
    shift = np.zeros((h, 2), int)
    for y0, dx, dy in bands:
        shift[y0:] = dx, dy
    if bands:
        sx, sy = xx - shift[:, 0][:, None], yy - shift[:, 1][:, None]
        edged = np.zeros((h, w), bool)
        for k, e in enumerate(edges):
            dot = (sx % 3 == k) & (sy % 3 == k)
            edged |= ~dot & ((e == MARK).all(2) | shade_ & (e != marks).any(2))
        flags[edged] |= EDGED
        flags[edged & ~(marks == MARK).all(2)] |= HALO
    for col, code in codes.items():
        m[..., 1][(marks[..., :3] == col).all(2) & (marks[..., 3] == 255)] = code
    m[..., 2] = _halo(base, glow)
    flags[_halo(dark, lit) > 0] |= OVER
    m[..., 0] = flags
    spot = lambda q: "-" if q is None else "%d:%d" % offsets[q]
    text = ["l" if same is None else "s", "/".join("%d:%d:%d" % q for q in bands) or "-", spot(at[0]), spot(at[1]), "-" if at[2] is None else str(at[2])]
    return m, ",".join(text + ([str(cut)] if type(cut) is int else []))


# ---------------------------------------------------------------- the files

def stacked(clip, maps):
    """The clip's sheet on top, its map's below."""
    im = Image.new("RGBA", (clip.width, clip.height * 2))
    im.paste(clip, (0, 0))
    im.paste(maps, (0, clip.height))
    return im


def line(name, size, texts):
    """A clip's line in parts.txt: name, frame size, then its frames (repeats as "text*n")."""
    runs = []
    for t in texts:
        if runs and runs[-1][0] == t:
            runs[-1][1] += 1
        else:
            runs.append([t, 1])
    return " ".join([name, str(size)] + [t if n == 1 else "%s*%d" % (t, n) for t, n in runs])


def save_clips(folder, draw, sheet, turned=None):
    """Writes each clip of draw() with its map into folder; returns their parts.txt lines."""
    lines = []
    for name, (clips, maps, texts) in read(draw, turned).items():
        picture = lambda frames: sheet(name, [Image.fromarray(f, "RGBA") for f in frames])
        stacked(picture(clips), picture(maps)).save(os.path.join(folder, name + ".png"))
        lines.append(line(name, clips[0].shape[0], texts))
    return lines


# ---------------------------------------------------------------- the portrait's weapons

def looks():
    """Every way the portrait holds something: (file name, look weapon, the outfit whose tool it is)."""
    return [(w, w, None) for w in wardrobe.WEAPONS if w != "tool"] + [("tool_" + s, "tool", M + s) for s in mastery_art.TOOLS]


def look(name, weapon, outfit, player):
    """{name: [the portrait]} holding a weapon. player: artgen's portrait, as a draw function."""
    keep = wardrobe.WEAPON[0], wardrobe.CURRENT[0]
    wardrobe.WEAPON[0] = weapon
    if outfit:
        wardrobe.CURRENT[0] = outfit
    try:
        return {name: [render(player, Style("pixel", 32, 1, 1, False))]}
    finally:
        wardrobe.WEAPON[0], wardrobe.CURRENT[0] = keep


# ---------------------------------------------------------------- drawing a mix the slow way (mixcheck.py)

@contextlib.contextmanager
def wearing(oid):
    keep = wardrobe.CURRENT[0]
    wardrobe.CURRENT[0] = oid
    try:
        yield
    finally:
        wardrobe.CURRENT[0] = keep


@contextlib.contextmanager
def side_mix(head, body, legs, hands):
    """While open, every side-view pose draws the player in this mix, from the outfits' own drawings."""
    keep = outfit_art.side_head, outfit_art.side_body, wardrobe.side_legs, wardrobe.knee, arms.glove, wardrobe.robed, wardrobe.CURRENT[0]

    def of(fn, oid):
        def run(*a, **k):
            with wearing(oid):
                return fn(*a, **k)
        return run

    def side_legs(c, colour, b):  # fight_body shows the trousers a robe hides by making the default outfit current
        with wearing(body if robed(body) and wardrobe.CURRENT[0] == body else legs):
            return keep[2](c, colour, b)
    outfit_art.side_head, outfit_art.side_body = of(keep[0], head), of(keep[1], body)
    wardrobe.side_legs, wardrobe.knee = side_legs, of(keep[3], body if robed(body) else legs)
    arms.glove = of(keep[4], hands)
    wardrobe.CURRENT[0] = body  # fight_body asks whether it is a robe
    try:
        yield
    finally:
        outfit_art.side_head, outfit_art.side_body, wardrobe.side_legs, wardrobe.knee, arms.glove, _, wardrobe.CURRENT[0] = keep
