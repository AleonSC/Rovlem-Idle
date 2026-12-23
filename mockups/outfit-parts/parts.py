"""Mockup: the outfits cut into four parts (head, body, legs with boots, hands) and put back together in any mix, with
the game's own pixels and ArtGen drawing code.

Front (the portrait) is one picture per outfit, so CUTS says where each part starts. The side view already draws head,
body, legs and hands on their own, so a mix only tells each which outfit to take (side_mix).
"""
import contextlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art import arms, look_weapons, mastery_art, outfit_art, wardrobe  # noqa: E402
from art.core import Canvas, Style, hexc, render  # noqa: E402

PARTS = ("head", "body", "legs", "hands")
SKIN = hexc("#e0b48e")
M = mastery_art.PREFIX

# neck: the body's first row. hem: the legs' first row (None = a robe: it covers the legs and keeps its own boots).
# over: letters of the head that hang over the body (beards, hoods), down to row `to`. bare: what is under them, when the
# row below it won't do. legs: letters that are legs from the hem on, where the coat hangs beside them.
# reach: the trousers (left, right) where the outfit's own hem leaves only boots to see.
# back: what hangs behind the shoulders above the neck (wings, quivers): the body's.
CUTS = {
    "adventurer": dict(neck=14, hem=23), "hooded": dict(neck=13, hem=22), "robe": dict(neck=13, hem=None),
    "wizard": dict(neck=14, hem=None, over="tT", to=16), "knight": dict(neck=13, hem=24),
    "pirate": dict(neck=14, hem=20, legs="78K"), "ranger": dict(neck=14, hem=23, legs="78kn", back=lambda x, y: x > 20 and y > 9),
    "bandit": dict(neck=14, hem=23, over="Mm", to=14), "gravecloth": dict(neck=13, hem=None),
    "circuit": dict(neck=13, hem=22), "sentinel": dict(neck=14, hem=23),
    M + "woodcutting": dict(neck=14, hem=24, over="B0", to=16), M + "mining": dict(neck=13, hem=23, over="B0", to=15, bare="Cc", back=lambda x, y: y > 10 and (x < 11 or x > 20)),
    M + "fishing": dict(neck=15, hem=25, over="Ww", to=16), M + "foraging": dict(neck=14, hem=None, over="Hh", to=14),
    M + "thieving": dict(neck=13, hem=24, over="CcV", to=14), M + "farming": dict(neck=15, hem=24),
    M + "husbandry": dict(neck=14, hem=25, over="Hh", to=14), M + "sailing": dict(neck=14, hem=23, over="B0", to=14, legs="CcKk"),
    M + "cartography": dict(neck=15, hem=26), M + "smithing": dict(neck=13, hem=26, over="B0", to=16),
    M + "cooking": dict(neck=15, hem=25), M + "crafting": dict(neck=14, hem=26),
    M + "fletching": dict(neck=13, hem=26, over="Lla", to=15), M + "inscription": dict(neck=14, hem=None, over="Ww", to=15),
    M + "herblore": dict(neck=16, hem=None), M + "devotion": dict(neck=14, hem=None), M + "construction": dict(neck=15, hem=27, reach="Bc"),
    M + "arcana": dict(neck=13, hem=None, over="DdV", to=13), M + "melee": dict(neck=13, hem=24),
    M + "ranged": dict(neck=14, hem=25, over="HhLl", to=16, back=lambda x, y: x > 21 and y > 6),
    M + "magic": dict(neck=14, hem=None, over="Tt", to=16),
    M + "hitpoints": dict(neck=13, hem=25, back=lambda x, y: y > 6 and (x < 10 or x > 21)), M + "questing": dict(neck=13, hem=25),
}
assert set(CUTS) == set(wardrobe.IDS)
FEET = {}


def grid(oid):
    """The portrait as {(x, y): (letter, colour)}, no hands or weapon (outfit_art.front)."""
    out = {}
    m = mastery_art.of(oid)
    if m:
        for i, row in enumerate(m.front[1]):
            for x, ch in enumerate(row):
                if ch != ".":
                    out[x, m.front[0] + i] = (ch, m.colour[ch])
        return out
    y0, rows, extra = outfit_art.FRONT[oid]
    for i, row in enumerate(rows):
        for j, ch in enumerate(row):
            for x, c in ((7 + j, ch), (24 - j, outfit_art.RIGHT.get(ch, ch))):
                if ch != ".":
                    out[x, y0 + i] = (c, outfit_art.COLOUR[c])
    for x, y, ch in extra:
        out[x, y] = (ch, outfit_art.COLOUR[ch])
    return {q: v for q, v in out.items() if 0 <= q[0] < 32 and 0 <= q[1] < 32}


def split(oid):
    """{part: {(x, y): colour}} of the portrait."""
    cut, g = CUTS[oid], grid(oid)
    neck, hem, over, to = cut["neck"], cut["hem"], cut.get("over", ""), cut.get("to", -1)
    out = {"head": {}, "body": {}, "legs": {}}
    under = []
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
    out["slits"] = {}  # and under another head, no slit between that and the shoulders
    for y in {q[1] for q in under}:
        xs = [x for x, yy in out["body"] if yy == y]
        for x in range(min(xs) + 1, max(xs)):
            if (x, y) not in out["body"] and (x, y + 1) in out["body"]:
                out["slits"][x, y] = out["body"][x, y + 1]
    out["reach"] = [colour[ch] for ch in cut.get("reach", "")]
    return out


SPLIT = {o: split(o) for o in CUTS}


def robed(oid):
    return CUTS[oid]["hem"] is None


LEGS = [o for o in wardrobe.IDS if not robed(o)]  # a robe has no legs of its own to give


@contextlib.contextmanager
def drawing(oid, weapon=None):
    keep = wardrobe.CURRENT[0], wardrobe.WEAPON[0]
    wardrobe.CURRENT[0] = oid
    if weapon:
        wardrobe.WEAPON[0] = weapon
    try:
        yield
    finally:
        wardrobe.CURRENT[0], wardrobe.WEAPON[0] = keep


def figure(head, body, legs):
    """The three cloth parts together {(x, y): colour}: the feet stay on the body's own ground, the legs reach up under
    its hem, and the head sits on its neck."""
    out = {}
    b = SPLIT[body]
    if not robed(body):
        lg = SPLIT[legs]["legs"]
        dy = max(y for _, y in b["legs"]) - max(y for _, y in lg)
        top = min(y for _, y in lg)
        for (x, y), col in lg.items():
            out[x, y + dy] = col
        if legs != body:
            for x in [x for x, y in lg if y == top]:
                for y in range(CUTS[body]["hem"] - 2, top + dy):
                    out[x, y] = SPLIT[legs]["reach"][x > 15] if SPLIT[legs]["reach"] else lg[x, top]
    if head != body:
        out.update(b["slits"])
    out.update(b["body"])
    dy = CUTS[body]["neck"] - CUTS[head]["neck"]
    h = SPLIT[head]["head"]
    over = max(0, -(min(y for _, y in h) + dy))  # a tall hat on a tall body, past the top of the picture:
    down = max(0, min(over, 30 - max(y for _, y in out)))  # stand a little lower, then pull the head in
    out = {(x, y + down): col for (x, y), col in out.items()}
    out.update({(x, y + dy + over): col for (x, y), col in h.items()})
    return out


def portrait(head, body, legs, hands, weapon="sword", tool=None):
    """The 32 px portrait of a mix. weapon "tool": the golden tool of outfit `tool`."""
    def draw(c):
        c.ellipse(0.22, 0.88, 0.78, 0.96, (0, 0, 0, 70))
        if body == "sentinel":  # the ring on its back
            c.d.ellipse([6, 5, 25, 24], outline=wardrobe.GLOW)
        for (x, y), col in figure(head, body, legs).items():
            if 0 <= x < 32 and 0 <= y < 32:
                c.img.putpixel((x, y), col)
        with drawing(hands, weapon):
            arms.front_rest(c, SKIN)
        with drawing(tool or hands, weapon):
            look_weapons.front(c)
            at = look_weapons.grip() if weapon != "none" else None
        if at:
            with drawing(hands, weapon):
                arms.front_grip(c, at, SKIN)
    return render(draw, Style("pixel", 32, 1, 1, False))


def piece(part, oid):
    """One part alone, for a picker tile."""
    def draw(c):
        if part == "hands":
            with drawing(oid, "none"):
                arms.front_rest(c, SKIN)
            return
        for (x, y), col in SPLIT[oid][part].items():
            c.img.putpixel((x, y), col)
    return render(draw, Style("pixel", 32, 1, 1, False))


@contextlib.contextmanager
def side_mix(head, body, legs, hands):
    """While open, every side-view pose (anim.py) draws the player in this mix."""
    keep = outfit_art.side_head, outfit_art.side_body, wardrobe.side_legs, arms.glove

    def of(fn, oid):
        def run(*a, **k):
            with drawing(oid):
                return fn(*a, **k)
        return run
    outfit_art.side_head, outfit_art.side_body = of(keep[0], head), of(keep[1], body)
    wardrobe.side_legs, arms.glove = of(keep[2], body if robed(body) else legs), of(keep[3], hands)
    try:
        yield
    finally:
        outfit_art.side_head, outfit_art.side_body, wardrobe.side_legs, arms.glove = keep
