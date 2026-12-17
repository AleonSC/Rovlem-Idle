"""The player's outfit shapes (Appearance -> Outfit; Core CharacterLooks.Outfits has the same ids, in the same order).

The first is the default: the art in Art/Anim and Art/Characters. anim.build_outfits redraws every player clip and the
portrait once per other outfit into Art/Outfits/<id>/<Folder>/, same names and sizes, so the game swaps the pixels in
place (Game/UI/Fx/PlayerLook.cs). Every outfit colour is a shade (0.50-1.00) of a part's default colour, so the
customizer still recolours it: hoods, robes, coats and bandanas take the tunic's colour; the wizard's, pirate's and
ranger's hats and the knight's armour the helm's; boots and legs the trousers'. Fixed colours (feathers, trim, masks)
are never shades of those, so they stay as drawn.
"""

from .core import hexc, shade

IDS = ("adventurer", "hooded", "robe", "wizard", "knight", "pirate", "ranger", "bandit", "gravecloth")
CURRENT = ["adventurer"]  # the outfit being drawn now (anim.build_outfits sets it)

# The weapon the character shows (Appearance -> Weapon; Core CharacterLooks.Weapons, same ids and order). Look only:
# it changes the portrait (Art/Outfits/<outfit>/Characters/player_<weapon>, the default sword in the usual place) and
# the Appearance preview clip (Anim/player_look_<weapon>); combat still shows the real gear.
WEAPONS = ("sword", "axe", "spear", "staff", "bow", "none")
WEAPON = ["sword"]  # the weapon being drawn now

CLOTH, HAT, TROUSERS = hexc("#7a2f2a"), hexc("#a9b0ba"), hexc("#4a3423")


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


INK, GOLD, SHIRT, FEATHER, MASK = (20, 14, 10, 255), hexc("#c9a13a"), hexc("#e8e0d0"), hexc("#c4472a"), hexc("#2c2f35")


# ---- side view (anim.player_pose geometry: 48 px frame, head at (0.31, 0.46) r 0.10, facing right)

def side_legs(c, legs, b):
    """Trousers, or under a robe just the boot toes at the hem; the knight wears greaves, the pirate tall boots."""
    o = CURRENT[0]
    if o == "knight":
        c.rect(0.22, 0.80, 0.29, 0.94, shade(HAT, 0.85))
        c.rect(0.33, 0.80, 0.40, 0.94, shade(HAT, 0.7))
        return
    if o == "pirate":
        c.rect(0.22, 0.80, 0.29, 0.94, legs)
        c.rect(0.33, 0.80, 0.40, 0.94, shade(legs, 0.8))
        c.rect(0.21, 0.87, 0.30, 0.95, MASK)  # boots
        c.rect(0.32, 0.87, 0.41, 0.95, shade(MASK, 0.8))
        return
    if robed():
        c.rect(0.22, 0.92, 0.30, 0.95, legs)
        c.rect(0.33, 0.92, 0.41, 0.95, shade(legs, 0.8))
    else:
        c.rect(0.22, 0.80, 0.29, 0.94, legs)
        c.rect(0.33, 0.80, 0.40, 0.94, shade(legs, 0.8))


def side_body(c, cloth, b):
    """Tunic to the hips, or a robe flaring to the ankles; belt (a cord on a robe). Knight: tabard and pauldron.
    Pirate: a long coat over a shirt. Ranger: a cloak hanging behind."""
    o = CURRENT[0]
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
    else:
        c.poly([(0.16, 0.82 + b), (0.20, 0.56 + b), (0.42, 0.56 + b), (0.44, 0.82 + b)], cloth)
        c.poly([(0.32, 0.56 + b), (0.42, 0.56 + b), (0.44, 0.82 + b), (0.32, 0.82 + b)], shade(cloth, 0.75))
        c.rect(0.18, 0.70 + b, 0.44, 0.74 + b, hexc("#5a3b1f"))


def side_head(c, skin, hat, cloth, b):
    """Head and headgear. Returns False for the default helmet (the caller draws its own)."""
    o = CURRENT[0]
    if o == "adventurer":
        return False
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
    """Returns False for the default tunic and trousers (the caller draws them)."""
    o = CURRENT[0]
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
        return True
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
        return True
    if o == "ranger":  # cloak behind, then the usual tunic and trousers
        c.poly([(0.30, 0.48), (0.70, 0.48), (0.78, 0.86), (0.22, 0.86)], shade(cloth, 0.6))
        return False
    if not robed():
        return False
    c.rect(0.36, 0.88, 0.46, 0.92, legs)
    c.rect(0.54, 0.88, 0.64, 0.92, legs)
    c.poly([(0.26, 0.89), (0.34, 0.48), (0.66, 0.48), (0.74, 0.89)], cloth)
    c.poly([(0.50, 0.48), (0.66, 0.48), (0.74, 0.89), (0.50, 0.89)], shade(cloth, 0.75))
    c.rect(0.32, 0.64, 0.68, 0.67, hexc("#d9c79a"))  # rope cord
    c.line([(0.42, 0.67), (0.41, 0.78)], hexc("#d9c79a"), 0.025)
    return True


def front_head(c, skin, hat, cloth):
    """Returns False for the default helmet."""
    o = CURRENT[0]
    if o == "adventurer":
        return False
    ink = INK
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
    elif w == "bow":
        c.line([(0.78, 0.24), (0.87, 0.36), (0.90, 0.56), (0.87, 0.76), (0.78, 0.88)], WOOD, 0.045)
        c.line([(0.78, 0.24), (0.78, 0.88)], hexc("#e8e0c8"), 0.015)
    # "none": empty-handed
