"""The player's outfit shapes (Appearance -> Outfit; Core CharacterLooks.Outfits has the same ids, in the same order).

The first is the default: the art in Art/Anim and Art/Characters. anim.build_outfits redraws every player clip and the
portrait once per other outfit into Art/Outfits/<id>/<Folder>/, same names and sizes, so the game swaps the pixels in
place (Game/UI/Fx/PlayerLook.cs). Every outfit colour is a shade (0.50-1.00) of a part's default colour, so the
customizer still recolours it: hoods, robes, coats and bandanas take the tunic's colour; the wizard's, pirate's and
ranger's hats and the knight's armour the helm's; boots and legs the trousers'. Fixed colours (feathers, trim, masks)
are never shades of those, so they stay as drawn.

Circuit armour (circuit, sentinel) is a dark suit with glowing seams in GLOW, and the energy blade's beam is BLADE: both
are the defaults of their own look parts (Core LookPart.Glow / Blade), so the customizer recolours them too. bloom() (run
by core.render on every pixel sprite) gives every GLOW / BLADE pixel a soft halo, 2 px of its own colour with falling
alpha over the background only: the outline stays dark so the silhouette stays crisp, and the halo recolours with it.
"""

import math

from .core import hexc, shade

IDS = ("adventurer", "hooded", "robe", "wizard", "knight", "pirate", "ranger", "bandit", "gravecloth", "circuit", "sentinel")
CURRENT = ["adventurer"]  # the outfit being drawn now (anim.build_outfits sets it)

# The weapon the character shows (Appearance -> Weapon; Core CharacterLooks.Weapons, same ids and order). Look only:
# it changes the portrait (Art/Outfits/<outfit>/Characters/player_<weapon>, the default sword in the usual place) and
# the Appearance preview clip (Anim/player_look_<weapon>); combat still shows the real gear.
WEAPONS = ("sword", "axe", "spear", "staff", "bow", "blade", "none")
WEAPON = ["sword"]  # the weapon being drawn now

CLOTH, HAT, TROUSERS = hexc("#7a2f2a"), hexc("#a9b0ba"), hexc("#4a3423")


# Circuit armour and the energy blade. GLOW / BLADE must equal Core CharacterLooks' Glow / Blade defaults.
GLOW, BLADE, CORE = hexc("#3ff0ff"), hexc("#4fc3ff"), hexc("#f4fbff")
# Gunmetal, not near-black: the suit must stand apart from the 1 px outline or the silhouette turns to mush.
SUIT, SUIT2, PLATE = hexc("#3a4660"), hexc("#28314a"), hexc("#5b6a88")
HILT, HILT2 = hexc("#9aa3b0"), hexc("#3a3f48")


def current():
    return CURRENT[0]


def robed():
    return CURRENT[0] in ("robe", "wizard", "gravecloth")


def hooded():
    return CURRENT[0] in ("hooded", "robe", "gravecloth")


def faceless():
    """Gravecloth (bought in the Reaper's Hall): the hood's opening is shadow with two pale eyes, no face."""
    return CURRENT[0] == "gravecloth"


VOID, EYES = (12, 9, 14, 255), hexc("#7ff0e0")


def circuit():
    return CURRENT[0] in ("circuit", "sentinel")


def sentinel():
    return CURRENT[0] == "sentinel"


INK, GOLD, SHIRT, FEATHER, MASK = (20, 14, 10, 255), hexc("#c9a13a"), hexc("#e8e0d0"), hexc("#c4472a"), hexc("#2c2f35")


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


def side_legs(c, legs, b, toes=True):
    """Trousers in boots, or under a robe just the boot toes at the hem; the knight wears greaves, the pirate tall boots.
    Mid-step (STRIDE) the back leg swings back and the front one forward (_leg). toes False: the front boot keeps to the
    leg, so nothing pokes out from under worn leg armour."""
    o = CURRENT[0]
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
    _leg(c, 0.215, 0.77, 0.29, 0.94, near)
    _leg(c, 0.325, 0.77, 0.405, 0.94, far)
    _leg(c, 0.215, 0.87, 0.295, 0.94, boot)
    _leg(c, 0.325, 0.87, 0.425 if toes else 0.405, 0.94, boot2)
    if circuit():
        _leg(c, 0.375, 0.77, 0.395, 0.87, GLOW)


def side_body(c, cloth, b):
    """Tunic to the hips, or a robe flaring to the ankles; belt (a cord on a robe). Knight: tabard and pauldron.
    Pirate: a long coat over a shirt. Ranger: a cloak hanging behind."""
    o = CURRENT[0]
    if circuit():  # dark suit, a glowing seam down the front and round the waist; the sentinel's plates and back ring
        if sentinel():
            c.line([(0.17, 0.52 + b), (0.13, 0.62 + b), (0.13, 0.74 + b), (0.17, 0.84 + b)], GLOW, 0.025)
        c.poly([(0.18, 0.82 + b), (0.21, 0.56 + b), (0.41, 0.56 + b), (0.42, 0.82 + b)], SUIT)
        c.poly([(0.32, 0.56 + b), (0.41, 0.56 + b), (0.42, 0.82 + b), (0.32, 0.82 + b)], SUIT2)
        c.line([(0.40, 0.58 + b), (0.40, 0.70 + b), (0.21, 0.70 + b)], GLOW, 0.02)
        if sentinel():
            c.poly([(0.20, 0.55 + b), (0.40, 0.55 + b), (0.42, 0.64 + b), (0.18, 0.66 + b)], PLATE)
            c.line([(0.18, 0.65 + b), (0.42, 0.63 + b)], GLOW, 0.02)
        return
    if o == "ranger":  # cloak behind the body, drawn first
        c.poly([(0.20, 0.56 + b), (0.10, 0.86), (0.24, 0.84), (0.30, 0.58 + b)], shade(cloth, 0.6))
    if o == "pirate":
        c.poly([(0.14, 0.88), (0.20, 0.56 + b), (0.42, 0.56 + b), (0.45, 0.88)], cloth)
        c.poly([(0.32, 0.56 + b), (0.42, 0.56 + b), (0.45, 0.88), (0.32, 0.88)], shade(cloth, 0.75))
        c.poly([(0.38, 0.57 + b), (0.43, 0.57 + b), (0.44, 0.70 + b), (0.39, 0.70 + b)], SHIRT)  # shirt at the open front
        c.rect(0.18, 0.70 + b, 0.44, 0.73 + b, hexc("#5a3b1f"))
        c.rect(0.33, 0.70 + b, 0.37, 0.73 + b, GOLD)  # buckle
        for y in (0.62, 0.78):
            c.circle(0.37, y + (b if y < 0.7 else 0), 0.012, GOLD)
        return
    if o == "knight":
        hat = HAT
        c.poly([(0.16, 0.82 + b), (0.20, 0.56 + b), (0.42, 0.56 + b), (0.44, 0.82 + b)], shade(hat, 0.7))  # mail
        c.poly([(0.22, 0.86 + b), (0.24, 0.57 + b), (0.40, 0.57 + b), (0.42, 0.86 + b)], cloth)  # tabard
        c.poly([(0.32, 0.57 + b), (0.40, 0.57 + b), (0.42, 0.86 + b), (0.32, 0.86 + b)], shade(cloth, 0.75))
        c.rect(0.20, 0.70 + b, 0.44, 0.73 + b, hexc("#5a3b1f"))
        c.circle(0.31, 0.59 + b, 0.07, hat)  # pauldron
        c.circle(0.33, 0.58 + b, 0.03, shade(hat, 1.0))
        return
    if robed():
        c.poly([(0.14, 0.93), (0.20, 0.56 + b), (0.42, 0.56 + b), (0.46, 0.93)], cloth)
        c.poly([(0.32, 0.56 + b), (0.42, 0.56 + b), (0.46, 0.93), (0.32, 0.93)], shade(cloth, 0.75))
        c.line([(0.31, 0.60 + b), (0.31, 0.92)], shade(cloth, 0.62), 0.015)  # front seam
        c.rect(0.18, 0.70 + b, 0.44, 0.72 + b, hexc("#d9c79a"))  # rope cord
        c.line([(0.24, 0.72 + b), (0.23, 0.80 + b)], hexc("#d9c79a"), 0.02)  # its tassel
    else:  # a tunic taken in at the waist, its hem at the thigh, a buckled belt
        hem = 0.80 + b
        c.poly([(0.18, hem), (0.20, 0.70 + b), (0.20, 0.56 + b), (0.41, 0.56 + b), (0.42, 0.70 + b), (0.43, hem)], cloth)
        c.poly([(0.34, 0.56 + b), (0.41, 0.56 + b), (0.42, 0.70 + b), (0.43, hem), (0.34, hem)], shade(cloth, 0.75))
        c.line([(0.18, hem), (0.43, hem)], shade(cloth, 0.6), 0.02)
        c.rect(0.20, 0.70 + b, 0.43, 0.735 + b, hexc("#5a3b1f"))
        c.rect(0.37, 0.70 + b, 0.41, 0.735 + b, GOLD)


def side_head(c, skin, hat, cloth, b):
    """Head and headgear. Returns False for the default helmet (the caller draws its own)."""
    o = CURRENT[0]
    if o == "adventurer":
        return False
    if circuit():  # a smooth helmet, a glowing visor facing forward; the sentinel's has a fin
        c.circle(0.31, 0.45 + b, 0.11, SUIT)
        c.poly([(0.31, 0.34 + b), (0.42, 0.45 + b), (0.31, 0.56 + b)], SUIT2)
        c.line([(0.34, 0.46 + b), (0.43, 0.46 + b)], GLOW, 0.035)
        if sentinel():
            c.poly([(0.20, 0.38 + b), (0.30, 0.30 + b), (0.27, 0.38 + b)], PLATE)
            c.line([(0.21, 0.37 + b), (0.29, 0.31 + b)], GLOW, 0.02)
        else:
            c.line([(0.22, 0.40 + b), (0.30, 0.35 + b)], GLOW, 0.02)
        return True
    if o == "knight":  # a closed great helm, visor slit forward
        c.poly([(0.19, 0.56 + b), (0.19, 0.39 + b), (0.24, 0.34 + b), (0.38, 0.34 + b), (0.43, 0.39 + b), (0.43, 0.56 + b)], hat)
        c.poly([(0.33, 0.34 + b), (0.38, 0.34 + b), (0.43, 0.39 + b), (0.43, 0.56 + b), (0.33, 0.56 + b)], shade(hat, 0.75))
        c.rect(0.33, 0.45 + b, 0.44, 0.475 + b, INK)  # visor slit
        c.line([(0.31, 0.34 + b), (0.31, 0.56 + b)], shade(hat, 0.6), 0.015)  # ridge
        c.poly([(0.24, 0.34 + b), (0.18, 0.24 + b), (0.30, 0.30 + b)], FEATHER)  # plume
        return True
    if o == "pirate":  # tricorn: a broad brim turned up, a gold edge
        c.circle(0.31, 0.46 + b, 0.10, skin)
        c.poly([(0.14, 0.40 + b), (0.20, 0.30 + b), (0.31, 0.27 + b), (0.42, 0.30 + b), (0.48, 0.40 + b), (0.31, 0.37 + b)], hat)
        c.poly([(0.31, 0.27 + b), (0.42, 0.30 + b), (0.48, 0.40 + b), (0.31, 0.37 + b)], shade(hat, 0.75))
        c.line([(0.14, 0.40 + b), (0.31, 0.37 + b), (0.48, 0.40 + b)], GOLD, 0.02)
        c.line([(0.37, 0.52 + b), (0.41, 0.53 + b)], INK, 0.015)  # moustache
        return True
    if o == "ranger":  # a pointed cap, brim forward, a long feather swept back
        c.circle(0.31, 0.46 + b, 0.10, skin)
        c.poly([(0.20, 0.42 + b), (0.24, 0.32 + b), (0.33, 0.30 + b), (0.46, 0.41 + b)], hat)
        c.poly([(0.33, 0.30 + b), (0.46, 0.41 + b), (0.34, 0.41 + b)], shade(hat, 0.75))
        c.line([(0.24, 0.36 + b), (0.12, 0.26 + b)], FEATHER, 0.03)
        c.line([(0.20, 0.41 + b), (0.46, 0.41 + b)], shade(hat, 0.6), 0.02)
        return True
    if o == "bandit":  # bandana knotted behind, a mask over the mouth
        band = shade(cloth, 0.85)
        c.circle(0.31, 0.46 + b, 0.10, skin)
        c.poly([(0.20, 0.45 + b), (0.22, 0.37 + b), (0.31, 0.34 + b), (0.40, 0.37 + b), (0.42, 0.43 + b), (0.20, 0.43 + b)], band)
        c.poly([(0.21, 0.42 + b), (0.12, 0.47 + b), (0.15, 0.50 + b), (0.22, 0.45 + b)], band)  # the knot's tails
        c.poly([(0.27, 0.50 + b), (0.42, 0.49 + b), (0.40, 0.57 + b), (0.29, 0.57 + b)], MASK)
        return True
    if hooded():
        hood = shade(cloth, 0.85)
        c.poly([(0.17, 0.60 + b), (0.21, 0.56 + b), (0.42, 0.56 + b), (0.40, 0.62 + b), (0.20, 0.64 + b)], hood)  # mantle
        c.circle(0.30, 0.45 + b, 0.125, hood)
        c.poly([(0.18, 0.44 + b), (0.13, 0.55 + b), (0.22, 0.53 + b)], hood)  # the hood's point hangs behind
        c.circle(0.34, 0.48 + b, 0.075, VOID if faceless() else skin)  # face in the opening
        if faceless():
            c.circle(0.37, 0.47 + b, 0.015, EYES)
        c.line([(0.38, 0.37 + b), (0.43, 0.45 + b), (0.41, 0.55 + b)], shade(cloth, 0.6), 0.02)  # hood rim
        return True
    # wizard: head, then a wide brim and a tall cone whose tip flops back
    c.circle(0.31, 0.46 + b, 0.10, skin)
    c.poly([(0.21, 0.41 + b), (0.40, 0.41 + b), (0.31, 0.22 + b), (0.24, 0.12 + b), (0.27, 0.24 + b)], hat)
    c.poly([(0.31, 0.22 + b), (0.40, 0.41 + b), (0.31, 0.41 + b)], shade(hat, 0.75))
    c.ellipse(0.13, 0.38 + b, 0.49, 0.44 + b, shade(hat, 0.75))  # brim
    c.ellipse(0.15, 0.38 + b, 0.47, 0.42 + b, hat)
    c.rect(0.22, 0.36 + b, 0.40, 0.385 + b, shade(hat, 0.55))  # band
    return True


# ---- seated at the tiller (anim.steer_pose, scene px): head circle (hx, hy) r 5

def steer_head(circle, poly, line, hx, hy, skin, hat, cloth):
    """Headgear for the sailing pose. Returns False for the default helmet."""
    o = CURRENT[0]
    if o == "adventurer":
        return False
    if circuit():
        circle(hx, hy, 5, SUIT)
        line([(hx + 1, hy), (hx + 6, hy)], GLOW, 1.4)
        if sentinel():
            poly([(hx - 5, hy - 2), (hx - 1, hy - 8), (hx - 2, hy - 3)], PLATE)
        return True
    if o == "knight":
        poly([(hx - 5, hy + 5), (hx - 5, hy - 3), (hx - 3, hy - 5), (hx + 4, hy - 5), (hx + 6, hy - 3), (hx + 6, hy + 5)], hat)
        line([(hx + 1, hy), (hx + 6, hy)], INK, 1.2)
        poly([(hx - 3, hy - 5), (hx - 6, hy - 9), (hx - 1, hy - 6)], FEATHER)
        return True
    if o == "pirate":
        circle(hx, hy, 5, skin)
        poly([(hx - 8, hy - 2), (hx - 5, hy - 7), (hx, hy - 8), (hx + 5, hy - 7), (hx + 8, hy - 2), (hx, hy - 3)], hat)
        line([(hx - 8, hy - 2), (hx, hy - 3), (hx + 8, hy - 2)], GOLD, 1)
        return True
    if o == "ranger":
        circle(hx, hy, 5, skin)
        poly([(hx - 5, hy - 2), (hx - 3, hy - 7), (hx + 1, hy - 8), (hx + 7, hy - 2)], hat)
        line([(hx - 3, hy - 5), (hx - 9, hy - 9)], FEATHER, 1.2)
        return True
    if o == "bandit":
        band = shade(cloth, 0.85)
        circle(hx, hy, 5, skin)
        poly([(hx - 5, hy - 1), (hx - 4, hy - 4), (hx, hy - 6), (hx + 4, hy - 4), (hx + 5, hy - 2), (hx - 5, hy - 2)], band)
        poly([(hx - 5, hy - 2), (hx - 9, hy + 1), (hx - 4, hy)], band)
        poly([(hx - 1, hy + 2), (hx + 6, hy + 1), (hx + 5, hy + 5), (hx, hy + 5)], MASK)
        return True
    if hooded():
        hood = shade(cloth, 0.85)
        circle(hx - 0.5, hy, 6, hood)
        poly([(hx - 5, hy - 1), (hx - 8, hy + 5), (hx - 3, hy + 4)], hood)
        circle(hx + 1.5, hy + 1, 3.6, VOID if faceless() else skin)
        if faceless():
            circle(hx + 3, hy + 0.5, 0.8, EYES)
        return True
    circle(hx, hy, 5, skin)
    poly([(hx - 5, hy - 2), (hx + 4, hy - 2), (hx, hy - 10), (hx - 4, hy - 14), (hx - 3, hy - 9)], hat)
    poly([(hx, hy - 10), (hx + 4, hy - 2), (hx, hy - 2)], shade(hat, 0.75))
    line([(hx - 8, hy - 1.5), (hx + 8, hy - 1.5)], shade(hat, 0.75), 2)
    return True


# ---- front view (basics.player, the 32 px portrait)

def front_legs_body(c, cloth, legs):
    """Legs and body, without the arms (arms.py)."""
    o = CURRENT[0]
    if circuit():
        if sentinel():  # the ring on the back, behind everything
            c.line([(0.50 + 0.25 * math.cos(t / 12 * math.pi), 0.56 - 0.25 * math.sin(t / 12 * math.pi)) for t in range(25)], GLOW, 0.035)
        c.rect(0.38, 0.78, 0.46, 0.93, SUIT)
        c.rect(0.54, 0.78, 0.62, 0.93, SUIT2)
        c.line([(0.40, 0.80), (0.40, 0.91)], GLOW, 0.03)
        c.line([(0.60, 0.80), (0.60, 0.91)], GLOW, 0.03)
        c.poly([(0.32, 0.80), (0.35, 0.48), (0.65, 0.48), (0.68, 0.80)], SUIT)
        c.poly([(0.50, 0.48), (0.65, 0.48), (0.68, 0.80), (0.50, 0.80)], SUIT2)
        c.line([(0.38, 0.52), (0.50, 0.60), (0.62, 0.52)], GLOW, 0.03)  # chest chevron
        c.line([(0.50, 0.60), (0.50, 0.70)], GLOW, 0.03)
        c.line([(0.34, 0.70), (0.66, 0.70)], GLOW, 0.03)
        if sentinel():  # shoulder plates
            for x, d in ((0.31, 1), (0.69, -1)):
                c.poly([(x - 0.08 * d, 0.47), (x + 0.07 * d, 0.47), (x + 0.07 * d, 0.58), (x - 0.10 * d, 0.60)], PLATE)
                c.line([(x - 0.10 * d, 0.59), (x + 0.06 * d, 0.57)], GLOW, 0.03)
        else:
            c.circle(0.33, 0.52, 0.05, PLATE)
            c.circle(0.67, 0.52, 0.05, PLATE)
        return
    if o == "knight":
        hat = HAT
        c.rect(0.38, 0.78, 0.46, 0.92, shade(hat, 0.85))
        c.rect(0.54, 0.78, 0.62, 0.92, shade(hat, 0.7))
        c.poly([(0.30, 0.82), (0.34, 0.48), (0.66, 0.48), (0.70, 0.82)], shade(hat, 0.7))  # mail
        c.poly([(0.38, 0.86), (0.38, 0.50), (0.62, 0.50), (0.62, 0.86)], cloth)  # tabard
        c.poly([(0.50, 0.50), (0.62, 0.50), (0.62, 0.86), (0.50, 0.86)], shade(cloth, 0.75))
        c.rect(0.34, 0.64, 0.66, 0.68, hexc("#5a3b1f"))
        c.circle(0.32, 0.52, 0.07, hat)  # pauldrons
        c.circle(0.68, 0.52, 0.07, shade(hat, 0.75))
        return
    if o == "pirate":
        c.rect(0.38, 0.78, 0.46, 0.92, legs)
        c.rect(0.54, 0.78, 0.62, 0.92, legs)
        c.rect(0.37, 0.86, 0.47, 0.93, MASK)
        c.rect(0.53, 0.86, 0.63, 0.93, MASK)
        c.poly([(0.28, 0.86), (0.34, 0.48), (0.66, 0.48), (0.72, 0.86)], cloth)
        c.poly([(0.50, 0.48), (0.66, 0.48), (0.72, 0.86), (0.50, 0.86)], shade(cloth, 0.75))
        c.poly([(0.44, 0.48), (0.56, 0.48), (0.53, 0.66), (0.47, 0.66)], SHIRT)
        c.rect(0.32, 0.64, 0.68, 0.68, hexc("#5a3b1f"))
        c.rect(0.46, 0.64, 0.54, 0.68, GOLD)
        return
    if not robed():  # a tunic taken in at the waist, a buckled belt, trousers in boots; the ranger's cloak behind
        if o == "ranger":
            c.poly([(0.32, 0.48), (0.68, 0.48), (0.78, 0.86), (0.22, 0.86)], shade(cloth, 0.6))
        for x, k, boot in ((0.375, 1.0, 0.6), (0.53, 0.8, 0.5)):
            c.rect(x, 0.72, x + 0.095, 0.90, shade(legs, k))
            c.rect(x, 0.85, x + 0.095, 0.93, shade(legs, boot))
        c.poly([(0.34, 0.76), (0.37, 0.64), (0.35, 0.48), (0.65, 0.48), (0.63, 0.64), (0.66, 0.76)], cloth)
        c.poly([(0.50, 0.48), (0.65, 0.48), (0.63, 0.64), (0.66, 0.76), (0.50, 0.76)], shade(cloth, 0.75))
        c.rect(0.36, 0.635, 0.64, 0.67, hexc("#5a3b1f"))
        c.rect(0.47, 0.635, 0.53, 0.67, GOLD)
        return
    c.rect(0.36, 0.88, 0.46, 0.92, legs)
    c.rect(0.54, 0.88, 0.64, 0.92, legs)
    c.poly([(0.26, 0.89), (0.34, 0.48), (0.66, 0.48), (0.74, 0.89)], cloth)
    c.poly([(0.50, 0.48), (0.66, 0.48), (0.74, 0.89), (0.50, 0.89)], shade(cloth, 0.75))
    c.rect(0.32, 0.64, 0.68, 0.67, hexc("#d9c79a"))  # rope cord
    c.line([(0.42, 0.67), (0.41, 0.78)], hexc("#d9c79a"), 0.025)


def front_head(c, skin, hat, cloth):
    """Returns False for the default helmet."""
    o = CURRENT[0]
    if o == "adventurer":
        return False
    ink = INK
    if circuit():  # a smooth helmet with a glowing visor; the sentinel's has a crest
        c.circle(0.50, 0.32, 0.16, SUIT)
        c.poly([(0.50, 0.16), (0.66, 0.32), (0.50, 0.48)], SUIT2)
        c.line([(0.37, 0.34), (0.63, 0.34)], GLOW, 0.06)
        if sentinel():
            c.poly([(0.46, 0.18), (0.50, 0.04), (0.54, 0.18)], PLATE)
            c.line([(0.50, 0.07), (0.50, 0.18)], GLOW, 0.03)
        else:
            c.line([(0.50, 0.17), (0.50, 0.27)], GLOW, 0.03)
        return True
    if o == "knight":  # great helm with a T-slit and a plume
        c.poly([(0.33, 0.48), (0.33, 0.22), (0.38, 0.15), (0.62, 0.15), (0.67, 0.22), (0.67, 0.48)], hat)
        c.poly([(0.50, 0.15), (0.62, 0.15), (0.67, 0.22), (0.67, 0.48), (0.50, 0.48)], shade(hat, 0.75))
        c.rect(0.37, 0.30, 0.63, 0.34, ink)
        c.rect(0.48, 0.30, 0.52, 0.44, ink)
        c.poly([(0.46, 0.16), (0.50, 0.02), (0.56, 0.16)], FEATHER)
        return True
    if o == "pirate":
        c.circle(0.50, 0.33, 0.15, skin)
        c.circle(0.43, 0.36, 0.02, ink)
        c.circle(0.57, 0.36, 0.02, ink)
        c.line([(0.42, 0.43), (0.50, 0.41), (0.58, 0.43)], ink, 0.025)  # moustache
        c.poly([(0.20, 0.26), (0.30, 0.12), (0.50, 0.08), (0.70, 0.12), (0.80, 0.26), (0.50, 0.21)], hat)
        c.poly([(0.50, 0.08), (0.70, 0.12), (0.80, 0.26), (0.50, 0.21)], shade(hat, 0.75))
        c.line([(0.20, 0.26), (0.50, 0.21), (0.80, 0.26)], GOLD, 0.03)
        return True
    if o == "ranger":
        c.circle(0.50, 0.33, 0.15, skin)
        c.circle(0.43, 0.36, 0.02, ink)
        c.circle(0.57, 0.36, 0.02, ink)
        c.poly([(0.33, 0.27), (0.40, 0.12), (0.56, 0.08), (0.69, 0.27)], hat)
        c.poly([(0.56, 0.08), (0.69, 0.27), (0.52, 0.27)], shade(hat, 0.75))
        c.rect(0.33, 0.25, 0.69, 0.28, shade(hat, 0.6))
        c.line([(0.38, 0.20), (0.24, 0.04)], FEATHER, 0.04)
        return True
    if o == "bandit":
        band = shade(cloth, 0.85)
        c.circle(0.50, 0.33, 0.15, skin)
        c.poly([(0.34, 0.30), (0.37, 0.19), (0.50, 0.16), (0.63, 0.19), (0.66, 0.30)], band)
        c.poly([(0.64, 0.24), (0.76, 0.18), (0.74, 0.30)], band)  # knot
        c.circle(0.43, 0.35, 0.02, ink)
        c.circle(0.57, 0.35, 0.02, ink)
        c.poly([(0.35, 0.38), (0.65, 0.38), (0.62, 0.48), (0.38, 0.48)], MASK)
        return True
    if hooded():
        hood = shade(cloth, 0.85)
        c.poly([(0.30, 0.54), (0.36, 0.46), (0.64, 0.46), (0.70, 0.54), (0.50, 0.58)], hood)  # mantle
        c.circle(0.50, 0.32, 0.19, hood)
        c.poly([(0.36, 0.20), (0.50, 0.06), (0.64, 0.20)], hood)
        c.ellipse(0.38, 0.25, 0.62, 0.47, VOID if faceless() else skin)
        c.line([(0.37, 0.26), (0.50, 0.20), (0.63, 0.26)], shade(cloth, 0.6), 0.03)
        c.circle(0.44, 0.36, 0.02, EYES if faceless() else ink)
        c.circle(0.56, 0.36, 0.02, EYES if faceless() else ink)
        return True
    c.circle(0.50, 0.33, 0.15, skin)
    c.circle(0.43, 0.36, 0.02, ink)
    c.circle(0.57, 0.36, 0.02, ink)
    c.poly([(0.38, 0.24), (0.62, 0.24), (0.56, 0.08), (0.70, 0.02), (0.50, 0.03)], hat)
    c.poly([(0.54, 0.06), (0.62, 0.24), (0.52, 0.24)], shade(hat, 0.75))
    c.ellipse(0.28, 0.21, 0.72, 0.28, shade(hat, 0.75))
    c.ellipse(0.30, 0.21, 0.70, 0.26, hat)
    c.rect(0.39, 0.19, 0.61, 0.22, shade(hat, 0.55))
    return True


# ---- the portrait's weapon (front view, held at the right side; the sword comes with a shield on the left)

WOOD, STEEL, ORB = hexc("#7a5130"), hexc("#c9ced6"), hexc("#7fb6e8")


def front_weapon(c, sword):
    """sword(c) draws the default sword and shield."""
    w = WEAPON[0]
    if w == "sword":
        sword(c)
    elif w == "axe":
        c.line([(0.78, 0.90), (0.84, 0.26)], WOOD, 0.06)
        c.poly([(0.84, 0.26), (0.97, 0.22), (0.99, 0.40), (0.83, 0.38)], STEEL)
        c.line([(0.96, 0.24), (0.98, 0.39)], shade(STEEL, 1.3), 0.025)
    elif w == "spear":
        c.line([(0.80, 0.94), (0.80, 0.14)], WOOD, 0.05)
        c.poly([(0.80, 0.0), (0.86, 0.14), (0.80, 0.18), (0.74, 0.14)], STEEL)
        c.line([(0.74, 0.19), (0.86, 0.19)], hexc("#c9a13a"), 0.04)
    elif w == "staff":
        c.line([(0.80, 0.94), (0.80, 0.18)], WOOD, 0.06)
        c.circle(0.80, 0.13, 0.08, (100, 137, 179, 150))
        c.circle(0.80, 0.13, 0.055, ORB)
        c.circle(0.78, 0.11, 0.02, hexc("#eef6ff"))
    elif w == "blade":  # energy blade, point up: a grey hilt, the beam with a white-hot core
        c.line([(0.80, 0.86), (0.805, 0.72)], HILT2, 0.07)
        c.line([(0.80, 0.86), (0.805, 0.72)], HILT, 0.04)
        c.rect(0.77, 0.70, 0.84, 0.73, HILT)
        c.line([(0.805, 0.70), (0.84, 0.10)], BLADE, 0.07)
        c.line([(0.805, 0.70), (0.84, 0.10)], CORE, 0.03)
    elif w == "bow":
        c.line([(0.78, 0.24), (0.87, 0.36), (0.90, 0.56), (0.87, 0.76), (0.78, 0.88)], WOOD, 0.045)
        c.line([(0.78, 0.24), (0.78, 0.88)], hexc("#e8e0c8"), 0.015)
    # "none": empty-handed


def side_blade(c, hx, hy, ux, uy):
    """The energy blade held in the hand at (hx, hy), the beam along (ux, uy) (side view: the Appearance preview)."""
    gx, gy = hx + ux * 0.22, hy + uy * 0.22
    c.line([(hx - ux * 0.12, hy - uy * 0.12), (gx, gy)], HILT2, 0.05)
    c.line([(hx - ux * 0.12, hy - uy * 0.12), (gx, gy)], HILT, 0.03)
    c.line([(gx, gy), (gx + ux * 1.45, gy + uy * 1.45)], BLADE, 0.07)
    c.line([(gx, gy), (gx + ux * 1.45, gy + uy * 1.45)], CORE, 0.03)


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


# ---- the Weapon picker's icons (Appearance; Ui/look_weapon_<id>): each look weapon on its own, diagonal, filling the tile

ICON_BEAM = hexc("#5ac8ff")  # the Blade icon's beam: close to BLADE but not it, so the icon gets no halo
HAND = hexc("#e0b48e")


def weapon_icon(w):
    def draw(c):
        if w == "sword":  # a round shield behind, the sword across it
            c.circle(0.40, 0.40, 0.26, hexc("#6b4426"))
            c.circle(0.40, 0.40, 0.20, hexc("#8a5a32"))
            c.circle(0.40, 0.40, 0.07, GOLD)
            c.line([(0.32, 0.68), (0.88, 0.12)], shade(STEEL, 0.75), 0.11)
            c.line([(0.32, 0.68), (0.88, 0.12)], STEEL, 0.06)
            c.line([(0.14, 0.86), (0.32, 0.68)], hexc("#6b4426"), 0.07)
            c.line([(0.22, 0.60), (0.40, 0.78)], GOLD, 0.07)
            c.circle(0.13, 0.87, 0.05, GOLD)
        elif w == "axe":
            c.line([(0.20, 0.90), (0.66, 0.24)], WOOD, 0.08)
            c.poly([(0.56, 0.12), (0.88, 0.16), (0.92, 0.50), (0.70, 0.40), (0.62, 0.28)], STEEL)
            c.poly([(0.72, 0.18), (0.88, 0.16), (0.92, 0.50), (0.80, 0.42)], shade(STEEL, 0.8))
            c.line([(0.88, 0.17), (0.92, 0.49)], shade(STEEL, 1.3), 0.03)
        elif w == "spear":
            c.line([(0.12, 0.92), (0.70, 0.30)], WOOD, 0.06)
            c.poly([(0.92, 0.08), (0.80, 0.34), (0.70, 0.30), (0.66, 0.20)], STEEL)
            c.line([(0.64, 0.28), (0.74, 0.38)], GOLD, 0.05)
        elif w == "staff":
            c.line([(0.16, 0.92), (0.66, 0.30)], WOOD, 0.08)
            c.circle(0.72, 0.24, 0.16, (100, 137, 179, 150))
            c.circle(0.72, 0.24, 0.11, ORB)
            c.circle(0.68, 0.20, 0.035, hexc("#eef6ff"))
        elif w == "bow":  # a curved limb bulging up-right, the string straight across
            ax, ay, bx, by, px, py = 0.14, 0.18, 0.82, 0.86, 0.92, 0.08
            pts = [((1 - t) ** 2 * ax + 2 * (1 - t) * t * px + t * t * bx, (1 - t) ** 2 * ay + 2 * (1 - t) * t * py + t * t * by)
                   for t in (i / 12 for i in range(13))]
            c.line([(ax, ay), (bx, by)], hexc("#e8e0c8"), 0.025)
            c.line(pts, WOOD, 0.08)
            c.line(pts[5:8], hexc("#4a3020"), 0.09)  # the grip
        elif w == "blade":  # energy blade: grey hilt, glowing beam with a white core
            c.line([(0.14, 0.90), (0.34, 0.68)], HILT2, 0.10)
            c.line([(0.14, 0.90), (0.34, 0.68)], HILT, 0.06)
            c.line([(0.28, 0.64), (0.40, 0.76)], HILT, 0.06)
            c.line([(0.36, 0.66), (0.90, 0.10)], (90, 200, 255, 90), 0.18)
            c.line([(0.36, 0.66), (0.90, 0.10)], ICON_BEAM, 0.10)
            c.line([(0.36, 0.66), (0.90, 0.10)], CORE, 0.04)
        else:  # none: an open hand
            c.rect(0.30, 0.46, 0.70, 0.86, HAND)
            for x, top in ((0.30, 0.22), (0.41, 0.14), (0.52, 0.16), (0.63, 0.24)):
                c.rect(x, top, x + 0.08, 0.50, HAND)
            c.poly([(0.70, 0.62), (0.84, 0.46), (0.90, 0.50), (0.74, 0.74)], HAND)  # thumb
            c.rect(0.30, 0.80, 0.70, 0.86, shade(HAND, 0.8))
    return draw


WEAPON_ICONS = {"look_weapon_" + w: weapon_icon(w) for w in WEAPONS}
