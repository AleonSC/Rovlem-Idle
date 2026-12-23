"""The player's outfits: which is being drawn, the shared colours, the legs and the glow. Their pixels are in
outfit_art.py, their hands in arms.py, the look weapons in look_weapons.py (Appearance -> Outfit; Core
CharacterLooks.Outfits has the same ids, in the same order).

The first is the default: the art in Art/Anim and Art/Characters. mix_parts.py cuts
every outfit into a head, body, legs and hands (Art/Parts, anim.build_parts), which the game puts together over each clip
in any mix (Core/Cosmetics/LookPainter.cs, Game/UI/Fx/PlayerLook.cs). Every outfit colour is a shade (0.50-1.00) of a part's default colour, so the
customizer still recolours it: hoods, robes, coats and bandanas take the tunic's colour; hats and the knight's armour the
helm's; legs the trousers'. Fixed colours (gold, leather, beards, masks) are never shades of those, so they stay as drawn.

Circuit armour (circuit, sentinel) is a dark suit with glowing seams in GLOW, and the energy blade's beam is BLADE: both
are the defaults of their own look parts (Core LookPart.Glow / Blade), so the customizer recolours them too. bloom() (run
by core.render on every pixel sprite) gives every GLOW / BLADE pixel a soft halo, 2 px of its own colour with falling
alpha over the background only: the outline stays dark so the silhouette stays crisp, and the halo recolours with it.
"""

from . import mastery_art
from .core import hexc, shade

IDS = ("adventurer", "hooded", "robe", "wizard", "knight", "pirate", "ranger", "bandit", "gravecloth", "bounty_hunter", "circuit", "sentinel") + tuple(
    mastery_art.PREFIX + s for s in mastery_art.OUTFITS)
CURRENT = ["adventurer"]  # the outfit being drawn now (mix_parts.py sets it)

# The weapon the character shows (Appearance -> Weapon; Core CharacterLooks.Weapons, same ids and order). Look only:
# it changes the portrait (Art/Parts/Look/<weapon>, "tool_<skill>" for a mastery outfit's own), which
# the Appearance page shows; combat still shows the real gear. "tool" is a mastery outfit's own (mastery_art.TOOLS).
WEAPONS = ("sword", "axe", "spear", "staff", "bow", "blade", "none", "tool")
WEAPON = ["sword"]  # the weapon being drawn now

CLOTH, HAT, TROUSERS = hexc("#7a2f2a"), hexc("#a9b0ba"), hexc("#4a3423")


# Circuit armour and the energy blade. GLOW / BLADE must equal Core CharacterLooks' Glow / Blade defaults.
GLOW, BLADE, CORE = hexc("#3ff0ff"), hexc("#4fc3ff"), hexc("#f4fbff")
# Gunmetal, not near-black: the suit must stand apart from the 1 px outline or the silhouette turns to mush.
SUIT, SUIT2, PLATE = hexc("#3a4660"), hexc("#28314a"), hexc("#5b6a88")


def current():
    return CURRENT[0]


def robed():
    m = mastery()
    return m.robed if m else CURRENT[0] in ("robe", "wizard", "gravecloth")


# What you wear for a skill, drawn over the default outfit while you work (art/worn/at_work.py sets these): whole outfits
# by wardrobe id (drawn as a mastery outfit is), single pieces by kind ("head", "body", "legs", "boots", "cape": an
# at_work.Piece), and the gloves' (hand, rim).
WORK_OUTFITS, PIECES, WORK_GLOVES = {}, {}, [None]


def mastery():
    """The level 99 outfit being drawn (mastery_art.Mastery) or a skilling outfit, or None."""
    return WORK_OUTFITS.get(CURRENT[0]) or mastery_art.of(CURRENT[0])


def circuit():
    return CURRENT[0] in ("circuit", "sentinel")


def sentinel():
    return CURRENT[0] == "sentinel"


GOLD, MASK = hexc("#c9a13a"), hexc("#2c2f35")


# ---- side view (anim.player_pose geometry: 48 px frame, head at (0.31, 0.46) r 0.10, facing right)

STRIDE = [0.0]  # the walk's step (anim.walk_clips sets it): the front foot this far forward, the back foot as far back


def _leg(c, x0, y0, x1, y1, col):
    """A leg (or boot) from the hip down, its foot shifted by the stride: the back leg (left of 0.31) the other way.
    Standing (STRIDE 0) it is the plain rectangle."""
    d = STRIDE[0] * (-1 if (x0 + x1) / 2 < 0.31 else 1) * (y1 - 0.80) / 0.14
    if d == 0:
        c.rect(x0, y0, x1, y1, col)
        return
    t = STRIDE[0] * (-1 if (x0 + x1) / 2 < 0.31 else 1) * (y0 - 0.80) / 0.14
    c.poly([(x0 + t, y0), (x1 + t, y0), (x1 + d, y1), (x0 + d, y1)], col)


def side_legs(c, legs, b):
    """Trousers in boots, or under a robe just the boot toes at the hem; the knight wears greaves, the pirate tall boots.
    Mid-step (STRIDE) the back leg swings back and the front one forward (_leg)."""
    o, m = CURRENT[0], mastery()
    if m:
        legs = m.legs
    if robed():
        _leg(c, 0.22, 0.92, 0.30, 0.95, legs)
        _leg(c, 0.33, 0.92, 0.41, 0.95, shade(legs, 0.8))
        return
    near, far, boot, boot2 = legs, shade(legs, 0.75), shade(legs, 0.6), shade(legs, 0.5)
    if circuit():
        near, far, boot, boot2 = SUIT, SUIT2, PLATE, shade(PLATE, 0.8)
    elif o == "knight":
        near, far, boot, boot2 = shade(HAT, 0.85), shade(HAT, 0.65), shade(HAT, 0.6), shade(HAT, 0.5)
    elif o == "pirate":
        boot, boot2 = MASK, shade(MASK, 0.8)
    elif m:
        boot, boot2 = m.boot, shade(m.boot, 0.72)
    if "legs" in PIECES:
        near, far = PIECES["legs"].pal["2"], PIECES["legs"].pal["3"]
    if "boots" in PIECES:
        boot, boot2 = PIECES["boots"].pal["2"], PIECES["boots"].pal["3"]
    _leg(c, 0.215, 0.77, 0.29, 0.94, near)
    _leg(c, 0.325, 0.77, 0.405, 0.94, far)
    _leg(c, 0.215, 0.87, 0.295, 0.94, boot)
    _leg(c, 0.325, 0.87, 0.425, 0.94, boot2)
    if circuit():
        _leg(c, 0.375, 0.77, 0.395, 0.87, GLOW)
    elif m and m.cuff:
        _leg(c, 0.215, 0.86, 0.29, 0.875, m.cuff)
        _leg(c, 0.325, 0.86, 0.40, 0.875, shade(m.cuff, 0.66))


def knee(outfit, cloth):
    """(leg, foot) of a kneeling worker's front leg (forage_pose.knee): the outfit's, or a plain one's (outfit False)."""
    leg = TROUSERS
    if outfit and circuit():
        leg = SUIT
    elif outfit and mastery():
        leg = mastery().skirt()
    elif outfit and robed():
        leg = cloth
    return leg, shade(leg, 0.6)


def plain_body(c, cloth, b):
    """A plain belted tunic taken in at the waist: the workers', and the player's under worn body armour."""
    hem = 0.80 + b
    c.poly([(0.18, hem), (0.20, 0.70 + b), (0.20, 0.56 + b), (0.41, 0.56 + b), (0.42, 0.70 + b), (0.43, hem)], cloth)
    c.poly([(0.34, 0.56 + b), (0.41, 0.56 + b), (0.42, 0.70 + b), (0.43, hem), (0.34, hem)], shade(cloth, 0.75))
    c.line([(0.18, hem), (0.43, hem)], shade(cloth, 0.6), 0.02)
    c.rect(0.20, 0.70 + b, 0.43, 0.735 + b, hexc("#5a3b1f"))
    c.rect(0.37, 0.70 + b, 0.41, 0.735 + b, GOLD)


# ---- the glow: a halo round every GLOW / BLADE pixel (core.render calls bloom on every pixel sprite)

RINGS = (110, 40)  # alpha of the halo per px out, over see-through pixels only


def bloom(img, outline):
    """Soft halo round the glowing pixels, in place: their colour at falling alpha over see-through pixels. The outline
    and the rest of the sprite are left alone, so the glow lights the air round the figure without smearing it."""
    colours = img.getcolors(1 << 16) or []
    present = set(c[:3] for _, c in colours if c[3])
    for src in (GLOW, BLADE):
        if src[:3] not in present:
            continue
        w, h = img.size
        px = img.load()
        inside = {(x, y) for y in range(h) for x in range(w) if px[x, y][3] and px[x, y][:3] == src[:3]}
        edge = set(inside)
        for halo_a in RINGS:
            ring = set()
            for x, y in edge:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        q = (x + dx, y + dy)
                        if 0 <= q[0] < w and 0 <= q[1] < h and q not in inside:
                            ring.add(q)
            for q in ring:
                if px[q][3] == 0:
                    px[q] = src[:3] + (halo_a,)
            inside |= ring
            edge = ring
    return img
