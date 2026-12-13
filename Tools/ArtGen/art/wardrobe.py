"""The player's outfit shapes (Appearance -> Outfit; Core CharacterLooks.Outfits has the same ids, in the same order).

The first is the default: the art in Art/Anim and Art/Characters. anim.build_outfits redraws every player clip and the
portrait once per other outfit into Art/Outfits/<id>/<Folder>/, same names and sizes, so the game swaps the pixels in
place (Game/UI/Fx/PlayerLook.cs). Every outfit colour is a shade (0.50-1.00) of a part's default colour, so the
customizer still recolours it: hoods and robes take the tunic's colour, the wizard's hat the helm's, boots the trousers'.
"""

from .core import hexc, shade

IDS = ("adventurer", "hooded", "robe", "wizard")
CURRENT = ["adventurer"]  # the outfit being drawn now (anim.build_outfits sets it)

CLOTH, HAT, TROUSERS = hexc("#7a2f2a"), hexc("#a9b0ba"), hexc("#4a3423")


def current():
    return CURRENT[0]


def robed():
    return CURRENT[0] in ("robe", "wizard")


def hooded():
    return CURRENT[0] in ("hooded", "robe")


# ---- side view (anim.player_pose geometry: 48 px frame, head at (0.31, 0.46) r 0.10, facing right)

def side_legs(c, legs, b):
    """Trousers, or under a robe just the boot toes at the hem."""
    if robed():
        c.rect(0.22, 0.92, 0.30, 0.95, legs)
        c.rect(0.33, 0.92, 0.41, 0.95, shade(legs, 0.8))
    else:
        c.rect(0.22, 0.80, 0.29, 0.94, legs)
        c.rect(0.33, 0.80, 0.40, 0.94, shade(legs, 0.8))


def side_body(c, cloth, b):
    """Tunic to the hips, or a robe flaring to the ankles; belt (a cord on a robe)."""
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
    if hooded():
        hood = shade(cloth, 0.85)
        c.poly([(0.17, 0.60 + b), (0.21, 0.56 + b), (0.42, 0.56 + b), (0.40, 0.62 + b), (0.20, 0.64 + b)], hood)  # mantle
        c.circle(0.30, 0.45 + b, 0.125, hood)
        c.poly([(0.18, 0.44 + b), (0.13, 0.55 + b), (0.22, 0.53 + b)], hood)  # the hood's point hangs behind
        c.circle(0.34, 0.48 + b, 0.075, skin)  # face in the opening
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
    if hooded():
        hood = shade(cloth, 0.85)
        circle(hx - 0.5, hy, 6, hood)
        poly([(hx - 5, hy - 1), (hx - 8, hy + 5), (hx - 3, hy + 4)], hood)
        circle(hx + 1.5, hy + 1, 3.6, skin)
        return True
    circle(hx, hy, 5, skin)
    poly([(hx - 5, hy - 2), (hx + 4, hy - 2), (hx, hy - 10), (hx - 4, hy - 14), (hx - 3, hy - 9)], hat)
    poly([(hx, hy - 10), (hx + 4, hy - 2), (hx, hy - 2)], shade(hat, 0.75))
    line([(hx - 8, hy - 1.5), (hx + 8, hy - 1.5)], shade(hat, 0.75), 2)
    return True


# ---- front view (basics.player, the 32 px portrait)

def front_legs_body(c, cloth, legs):
    """Returns False for the default tunic and trousers (the caller draws them)."""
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
    ink = (20, 14, 10, 255)
    if hooded():
        hood = shade(cloth, 0.85)
        c.poly([(0.30, 0.54), (0.36, 0.46), (0.64, 0.46), (0.70, 0.54), (0.50, 0.58)], hood)  # mantle
        c.circle(0.50, 0.32, 0.19, hood)
        c.poly([(0.36, 0.20), (0.50, 0.06), (0.64, 0.20)], hood)
        c.ellipse(0.38, 0.25, 0.62, 0.47, skin)
        c.line([(0.37, 0.26), (0.50, 0.20), (0.63, 0.26)], shade(cloth, 0.6), 0.03)
        c.circle(0.44, 0.36, 0.02, ink)
        c.circle(0.56, 0.36, 0.02, ink)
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
