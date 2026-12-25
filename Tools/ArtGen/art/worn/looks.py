"""Every wearable's look on you: the strips the fight scene and the Gear window stack (Game/UI/Scenes/Fighter.cs).

Layers, back to front: the cape, your own body (anim.fight_body; plain where gear hides it), legs, boots, body, head, the
shield, the weapon, then the hands in your gloves. Two frame layouts (anim.py):
  body layout (5): idle 0-1 (0 also while attacking), hurt 2-4: capes, legs, boots, bodies, heads and skilling outfits
  arm layout (12): attack 0-6 (ready, raise, raise, high, swing, impact, recover), idle 7-8, hurt 9-11: shields, weapons
Hands: Anim/glove_<item>, the arm layout three times (melee, ranged, magic), for body armour and gloves alike.
LOOKS has one Look per item id (a core test checks every wearable has its strips).
"""
import math

from PIL import Image

from . import extras, held, hunting, leather, plate, practice, robes
from .pixels import F, SKIN, fist, layer, mix, over, palette, stamp, turned
from ..core import OUTLINE, ground as shadow_under, hexc, shade
from ..crafting import TOTEM_WOOD, WEAPON_WOOD
from ..farming import SKILL_GLOVES
from ..gear import GEAR_METALS
from ..outfits import OUTFITS
from ..ranged_magic import HORNS, STAFF_GEMS
from ..shop import METALS
from ..style_armour import LEATHER, ROBES

STYLES = ("melee", "ranged", "magic")
BARE = (SKIN, SKIN)


class Look(object):
    """kind: cape, legs, boots, body, head, outfit, shield, or a weapon's style. art: its rows, or for an outfit its
    (legs, body, head); pal: its colours; glove: (hand, rim) the wearer's hands show."""

    def __init__(self, kind, art, pal, grip=None, glove=None, **extra):
        self.kind, self.art, self.pal, self.grip, self.glove, self.extra = kind, art, pal, grip, glove, extra


# ---------------------------------------------------------------- the poses (arm layout frames 0-9; 9 is the hurt one)

SHOULDER = (17.3, 28.8)
# Melee: the hand from the shoulder (in frames of 48) and the blade's angle (0 forward, 90 up). On guard the hand is well
# forward, so the blade clears your face.
MELEE = ((0.09, 0.01, 58), (0.11, -0.12, 90), (0.09, -0.24, 114), (0.05, -0.31, 140), (0.16, -0.12, 62), (0.18, 0.03, -12),
         (0.15, 0.08, -28), (0.09, 0.03, 52), (0.09, 0.03, 52), (0.07, 0.0, 70))
# Magic: the hand (px) and the staff's angle: planted beside you, raised, then thrust to cast. CAST: how bright its head is.
MAGIC = ((25, 30, 86), (25, 28, 90), (25, 26, 95), (25, 24, 99), (27, 26, 62), (28, 28, 24), (27, 29, 55), (25, 30, 86), (25, 30, 86), (23, 28, 94))
CAST = (0.0, 0.3, 0.6, 0.85, 1.0, 1.0, 0.3, 0.0, 0.0, 0.0)
PULL = (0.0, 0.3, 0.6, 0.85, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0)  # how far the bowstring is drawn
# The shield: its middle (in frames) and tilt. Out in front, pulled back as you swing, raised when hit.
SHIELD = ((0.50, 0.65, 0), (0.52, 0.63, -6), (0.53, 0.62, -8), (0.53, 0.62, -8), (0.46, 0.65, 6), (0.38, 0.67, 14), (0.44, 0.66, 6),
          (0.50, 0.66, 0), (0.50, 0.66, 0), (0.52, 0.58, -14))


def _way(deg):
    a = math.radians(deg)
    return math.cos(a), -math.sin(a)


def grip(style, i, dy):
    """(x, y, angle) of the weapon hand."""
    if style == "melee":
        dx, d, deg = MELEE[i]
        return (0.36 + dx) * F, (0.60 + d) * F + dy, deg
    if style == "magic":
        x, y, deg = MAGIC[i]
        return x, y + dy, deg
    deg = 4 if i < 7 else (-28 if i < 9 else -10)
    a = math.radians(deg)
    return int(SHOULDER[0] + math.cos(a) * 11.4), int(SHOULDER[1] - math.sin(a) * 9.6 + dy), deg


def _nock(x, tip, i):
    """Where the drawing hand holds the string."""
    return min(tip, x - 2) - PULL[i] * 8


def hands(style, i, dy, glove):
    """The weapon hand, and Archery's drawing hand while the string is pulled."""
    pair = tuple((c, 1.0) for c in (glove or BARE))
    x, y, deg = grip(style, i, dy)
    if style != "ranged":
        return layer_of_fist((x, y), _way(deg - 70), pair)
    out = layer_of_fist((x, y), (1, 0), pair)
    if PULL[i]:
        out.alpha_composite(layer_of_fist((_nock(x, x - 2, i) + 1, y), (1, 0), pair))
    return out


def layer_of_fist(at, way, pair):
    return fist(at, way, pair)


# ---------------------------------------------------------------- what is held

def _slash(img, i):
    """The swoosh of a blade's path on the impact frame: over the head and down through the foe."""
    if i != 5:
        return img
    from ..core import Canvas
    c = Canvas(F)
    trail = [(0.38 + math.cos(math.radians(a)) * 0.50, 0.56 - math.sin(math.radians(a)) * 0.50) for a in range(-16, 132, 8)]
    c.line(trail[:8], hexc("#fff6dc"), 0.035)
    c.line(trail[7:], hexc("#f3cd75"), 0.02)
    img.alpha_composite(c.img)
    return img


def _melee(look, i, dy):
    x, y, deg = grip("melee", i, dy)
    return over(_slash(Image.new("RGBA", (F, F)), i), layer(turned(look.art, look.grip, (int(x), int(y)), deg, look.pal)))


def _bow(look, i, dy):
    """The limbs at the front hand, the string (and a nocked arrow) to the drawing hand. A slingshot's bands go the same way."""
    from ..core import Canvas
    x, y, _ = grip("ranged", i, dy)
    sling, string = look.extra.get("sling"), hexc(look.extra.get("string", "#e8e0c8"))
    cells = {(x + u - look.grip[0], y + v - look.grip[1]): (ch, look.pal[ch]) for v, row in enumerate(look.art) for u, ch in enumerate(row) if ch != "."}
    solid = [q for q in cells if cells[q][0] not in "zZ"]
    if sling:
        ends = [min(solid, key=lambda q: (q[1], q[0])), min(solid, key=lambda q: (q[1], -q[0]))]
        nock = (_nock(x, x - 2, i), y - 6 + round(6 * PULL[i])) if PULL[i] else (x - 3, y - 3)
        paths = [[ends[0], nock], [ends[1], nock]]
    else:
        top, bottom = min(solid, key=lambda q: (q[1], q[0])), max(solid, key=lambda q: (q[1], -q[0]))
        nock = (_nock(x, top[0], i), y)
        paths = [[top, nock, bottom]]
    c = Canvas(F)
    for p in paths:
        c.d.line(p, fill=string, width=1)
    line = {(u, v): ("t", string) for u in range(F) for v in range(F) if c.img.getpixel((u, v))[3]}
    if PULL[i]:
        nx = int(nock[0])
        if sling:
            for u, v in ((nx + 1, y), (nx + 2, y), (nx + 1, y - 1), (nx + 2, y - 1)):
                line[u, v] = ("w", hexc("#8a8f98"))
        else:
            for u in range(nx, x + 10):
                line[u, y] = ("k", hexc("#c9a36b"))
            for u, v in ((10, -1), (10, 0), (10, 1), (11, 0), (12, 0)):
                line[x + u, y + v] = ("w", hexc("#d0d4da"))
            for u, v in ((1, -1), (2, -1), (1, 1), (2, 1)):
                line[nx + u, y + v] = ("w", hexc("#e8e4da"))
    return over(layer(line), layer(cells))


def _staff(look, i, dy):
    """Planted at rest, its head burning brighter as the cast builds; sparks as it lands."""
    x, y, deg = grip("magic", i, dy)
    img = layer(turned(look.art, look.grip, (x, y), deg, look.pal))
    a, up = math.radians(deg), look.grip[1] - look.extra["head"] / 2 + 0.5
    cx, cy = x + math.cos(a) * up, y - math.sin(a) * up
    g, power = look.pal.get("q", hexc("#ffe9a8")), look.extra.get("power", 1.0)
    if CAST[i]:
        glow = Image.new("RGBA", (F, F))
        px, rad = glow.load(), (4 + 5 * CAST[i]) * power
        for v in range(F):
            for u in range(F):
                d = math.hypot(u - cx, v - cy)
                if d < rad:
                    px[u, v] = g[:3] + (int(150 * (1 - d / rad)),)
        img = over(glow, img)
    if i == 5:
        spark = {}
        for k in range(8):
            t = math.radians(k * 45 + 10)
            for r in (8, 10) if k % 2 else (9,):
                spark[int(cx + math.cos(t) * r * power), int(cy - math.sin(t) * r * power)] = ("s", mix(g, (255, 255, 255, 255), 0.4))
        img = over(img, layer(spark, outline=False))
    return img


def _shield(look, i, dy):
    x, y, tilt = SHIELD[i]
    w, h = max(len(r) for r in look.art), len(look.art)
    return layer(turned([r.ljust(w, ".") for r in look.art], ((w - 1) / 2, (h - 1) / 2), (int(x * F), int(y * F) + dy), 90 + tilt, look.pal))


# ---------------------------------------------------------------- what is worn

def _open_hem(img, pal):
    """A robe top's outline under its hem is cloth, not ink, so top and skirt read as one robe."""
    px = img.load()
    for x in range(F):
        for y in range(37, 42):
            if px[x, y] == OUTLINE and px[x, y - 1][3] == 255 and px[x, y - 1] != OUTLINE:
                px[x, y] = pal["4"]
    return img


def _worn(look, dy):
    """Legs and boots stand still while the rest breathes."""
    if look.kind == "outfit":
        legs, body, head = (layer(stamp(a, look.pal, dy=d)) for a, d in zip(look.art, (0, dy, dy)))
        return over(legs, body, head)
    img = layer(stamp(look.art, look.pal, dy=0 if look.kind in ("legs", "boots") else dy))
    if look.extra.get("tucked"):  # shoes under a robe's hem: no line drawn across it
        img.paste((0, 0, 0, 0), (0, 0, F, look.art[0]))
    return _open_hem(img, look.pal) if look.extra.get("robe") else img


def ground():
    """The soft shadow you stand in."""
    return shadow_under(Image.new("RGBA", (F, F)))


HURT = ((-2, 8), (-3, 12), (-1, 4))  # knocked back: shift, then tilt about the feet


def hurt(f0):
    out = []
    for dx, ang in HURT:
        f = Image.new("RGBA", (F, F))
        f.alpha_composite(f0, (dx, 0)) if dx >= 0 else f.alpha_composite(f0, (0, 0), (-dx, 0))
        out.append(f.rotate(ang, resample=Image.NEAREST, center=(17 + dx, 45)))
    return out


def body_layout(at):
    """at(dy) -> image: the 5 body-layout frames."""
    still = at(0)
    return [still, at(1)] + hurt(still)


def arm_layout(at):
    """at(frame, dy) -> image: the 12 arm-layout frames."""
    return [at(i, 0) for i in range(7)] + [at(7, 0), at(8, 1)] + hurt(at(9, 0))


HELD = {"melee": _melee, "ranged": _bow, "magic": _staff, "shield": _shield}


def frames(item):
    """Anim/gear_<item>: its body-layout or arm-layout frames."""
    look = LOOKS[item]
    if look.kind in HELD:
        return arm_layout(lambda i, dy: HELD[look.kind](look, i, dy))
    return body_layout(lambda dy: _worn(look, dy))


def hand_frames(style, glove=None):
    """The hands alone, in the arm layout."""
    return arm_layout(lambda i, dy: hands(style, i, dy, glove))


def glove_frames(item):
    """Anim/glove_<item>: every style's hands in its gloves, one after another."""
    return [f for style in STYLES for f in hand_frames(style, GLOVES[item])]


# ---------------------------------------------------------------- every wearable

def pal_plate(m):
    return palette(GEAR_METALS[m], plate.OWN[m])


def _trimmed(mod, t, base, trim):
    tr = hexc(trim)
    own = {"D": tr, "d": mix(tr, (20, 14, 30, 255), 0.35), "x": (0, 0, 0, 0), "h": getattr(mod, "HAIR", {}).get(t, "#5a4632")}
    own.update(mod.OWN[t])
    return palette(base, own)


def pal_leather(t):
    return _trimmed(leather, t, *LEATHER[t])


def pal_robe(t):
    return _trimmed(robes, t, *ROBES[t])


def _set_gloves():
    """The armour sets' gloves, item id -> (hand, rim)."""
    out = {}
    for m, (hand, rim) in plate.GLOVES.items():
        out[m + "_gauntlets"] = pal_plate(m)[hand], pal_plate(m)[rim]
    for t in LEATHER:
        p = pal_leather(t)
        out[t + "_gloves"] = mix(p["2"], (255, 248, 226, 255), 0.14), p[leather.RIM.get(t, "D")]
    for t, (hand, rim) in robes.GLOVES.items():
        out[t + "_gloves"] = pal_robe(t)[hand], pal_robe(t)[rim]
    return out


def _staff_look(base, gem, art, own, **extra):
    g = hexc(gem)
    o = {"q": g, "o": mix(g, (255, 255, 255, 255), 0.55), "Q": mix(g, (30, 16, 50, 255), 0.35)}
    o.update(own)
    head = [r.replace(" ", "") for r in art]
    rows = head + held.pole(29 - len(head), wrap=[k + 15 - len(head) for k in (6, 7, 8, 9)])
    return Look("magic", rows, palette(base, o), (5, 18), head=len(head), **extra)


def outfit_palette(skill):
    """A skilling outfit's colours: its cloth, trim (D d) and hair."""
    col, trim, _ = OUTFITS[skill]
    t = hexc(trim)
    return palette(col, {"D": t, "d": mix(t, (20, 14, 30, 255), 0.4), "h": extras.HAIRS[list(OUTFITS).index(skill) % len(extras.HAIRS)]})


def _outfit(skill):
    hat, pal = OUTFITS[skill][2], outfit_palette(skill)
    return Look("outfit", (extras.TROUSERS, extras.APRON if hat == "apron" else extras.TUNIC, extras.HATS[hat]), pal, glove=(SKIN, pal["D"]))


def _looks():
    L = {}
    for m, col in GEAR_METALS.items():
        rows, at, own = held.SWORD[m]
        L[m + "_sword"] = Look("melee", rows, palette(col, own), at)
        L[m + "_shield"] = Look("shield", held.SHIELD[m][0], palette(col, held.SHIELD[m][1]))
        p = pal_plate(m)
        L[m + "_helmet"], L[m + "_platelegs"] = Look("head", plate.HEAD[m], p), Look("legs", plate.LEGS[m], p)
        L[m + "_platebody"], L[m + "_boots"] = Look("body", plate.BODY[m], p, glove=BARE), Look("boots", plate.BOOTS[m], p)
    for t in LEATHER:
        p = pal_leather(t)
        L[t + "_coif"], L[t + "_chaps"] = Look("head", leather.HEAD[t], p), Look("legs", leather.LEGS[t], p)
        L[t + "_body"], L[t + "_boots"] = Look("body", leather.BODY[t], p, glove=(SKIN, p["D"])), Look("boots", leather.BOOTS[t], p)
    for t in ROBES:
        p = pal_robe(t)
        L[t + "_hat"], L[t + "_robe_bottom"] = Look("head", robes.HEAD[t], p), Look("legs", robes.LEGS[t], p)
        L[t + "_robe_top"] = Look("body", robes.BODY[t], p, glove=(SKIN, p["D"]), robe=True)
        L[t + "_boots"] = Look("boots", robes.BOOTS[t], p, tucked=True)
    for w, col in dict(TOTEM_WOOD, crude="#9a7a4a", astral="#3a4070", **WEAPON_WOOD, **HORNS).items():
        rows, at, own = held.BOW[w]
        L["crude_bow" if w == "crude" else "bow_" + w] = Look("ranged", rows, palette(col, own), at, string=held.STRING.get(w, "#e8e0c8"))
        gem, (rows, own) = dict(STAFF_GEMS, crude="#9aa0a6", astral="#fff0c4")[w], held.STAFF[w]
        if w == "elderwood":
            own = dict(own, z=mix(hexc(gem), (255, 255, 255, 255), 0.4))
        L["crude_staff" if w == "crude" else "staff_" + w] = _staff_look(col, gem, rows, own)
    for item, (col, rows, at, own) in dict(extras.WEAPON, wooden_sword=extras.WOODEN_SWORD, training_sword=extras.TRAINING_SWORD,
                                           **{"spyglass_" + m: extras.spyglass(c) for m, c in METALS.items()}).items():
        L[item] = Look("melee", rows, palette(col, own), at)
    col, rows, at, own = extras.SLINGSHOT
    L["slingshot"] = Look("ranged", rows, palette(col, own), at, sling=True, string="#a03f35")
    col, rows, at, own = extras.SIMPLE_WAND
    L["simple_wand"] = Look("magic", rows, palette(col, dict(own, q="#d8d0b8")), at, head=2, power=0.6)
    for item, (col, rows, own) in extras.SHIELD.items():
        L[item] = Look("shield", rows, palette(col, own))
    for kind, table in (("head", extras.HEAD), ("body", extras.BODY), ("legs", extras.LEGS), ("cape", extras.CAPE), ("boots", extras.BOOTS)):
        for item, (col, rows, own) in table.items():
            L[item] = Look(kind, rows, palette(col, own), glove=extras.CUFFS.get(item))
    for kind, table in (("head", hunting.HEAD), ("body", hunting.BODY), ("legs", hunting.LEGS)):
        for item, (col, rows, own) in table.items():
            hand, rim = hunting.CUFFS.get(item, (None, None))
            L[item] = Look(kind, rows, palette(col, own), glove=rim and (hexc(hand) if hand else SKIN, hexc(rim)), robe=item == "staghorn_robe_top")
    for style, items in practice.ITEMS.items():
        p = palette(practice.COLOUR[style], practice.OWN[style])
        for kind, item, table in zip(("head", "body", "legs"), items, (practice.HEAD, practice.BODY, practice.LEGS)):
            L[item] = Look(kind, table[style], p, glove=extras.CUFFS.get(item), robe=item == "training_robe_top")
    for skill in OUTFITS:
        L["outfit_" + skill] = _outfit(skill)
    return L


LOOKS = _looks()
# Item id -> (hand, rim) the wearer's hands show: whatever is in the gloves slot, else the body armour's cuffs on bare hands.
GLOVES = dict({i: l.glove for i, l in LOOKS.items() if l.glove}, **_set_gloves())
GLOVES.update({"eelskin_gloves": (hexc("#2f6a5e"), hexc("#1f4a42")), "boartusk_gloves": (hexc("#6e4a3c"), hexc("#efe2c0")),
               "ramhorn_gloves": (hexc("#6c8090"), hexc("#efe2c0")), "sabreclaw_gloves": (hexc("#a04a34"), hexc("#ecc256"))})
GLOVES.update({"gloves_" + s: (hexc(v[0]), hexc("#e0b040")) for s, v in SKILL_GLOVES.items()})


def check():
    """Colours the customizer would take for your skin by mistake (PlayerLook recolours the skin's shades on worn gear)."""
    skin = {shade(SKIN, f / 100)[:3] for f in range(50, 101)}
    return sorted({"%s %s" % (i, k) for i, l in LOOKS.items() for k, v in l.pal.items() if k not in "sS" and v[:3] in skin and any(
        k in row for art in (l.art if l.kind == "outfit" else [l.art]) for row in (art[1] if isinstance(art, tuple) else art))}
        | {"glove " + i for i, pair in GLOVES.items() for c in pair for f in (1.0, 0.75, 0.7, 0.53) if c != SKIN and shade(c, f)[:3] in skin})
