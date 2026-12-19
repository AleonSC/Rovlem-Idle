"""What the player wears in the fight scene (Game/UI/Scenes/CombatScene.cs; anim.build_fight_gear writes the strips).

The fight clips are layers in one 48 px frame, side view (anim.player_pose geometry: head at (0.31, 0.46) r 0.10,
shoulder at (0.36, 0.60), facing right): the body (player_fight_body), then the worn legs, body, head and shield
(Anim/gear_<id>, the body's frames; the shield the arm's frames, it moves with the swing), the weapon
(Anim/gear_<id>, the arm's frames), and the weapon arm on top
(player_fight_<style>_arm). Every wearable weapon, helmet, body, legs or shield has a look here (FIGHT_LOOKS; a core
test checks). The colours are the item sprites' own tables.
"""

import math

from .core import hexc, shade
from .gear import GEAR_METALS
from .inscription import GLYPHS
from .crafting import TOTEM_WOOD
from .ranged_magic import STAFF_GEMS
from .style_armour import LEATHER, ROBES
from .training import TRAINING_BLADE, TRAINING_GRIP, TRAINING_GUARD, TRAINING_LEATHER, TRAINING_PLATE, TRAINING_ROBE

INK, RED, GOLD = (28, 22, 18, 255), hexc("#c2483f"), hexc("#c9a13a")
WOOD, STRING = "#7a5130", "#e8e0c8"
MAGIC_GLOW = ("#a9c3e0", "#6489b3", "#eef6ff")


def _plate(metal):
    m = hexc(metal)
    return m, shade(m, 1.45), shade(m, 0.78), shade(m, 0.58)


# ---------------------------------------------------------------- head

def plate_helm(metal, plume=RED, horns=None, eyes=None):
    """A closed helm, visor slit forward, a ridge and a plume (or horns, or glowing eyes)."""
    m, hi, lo, dk = _plate(metal)

    def draw(c, b):
        if horns:
            c.poly([(0.22, 0.38 + b), (0.13, 0.26 + b), (0.25, 0.33 + b)], horns)
        elif plume:
            c.poly([(0.24, 0.34 + b), (0.15, 0.25 + b), (0.30, 0.30 + b)], plume)
        c.poly([(0.19, 0.55 + b), (0.19, 0.39 + b), (0.24, 0.33 + b), (0.38, 0.33 + b), (0.43, 0.39 + b), (0.43, 0.55 + b)], m)
        c.poly([(0.33, 0.33 + b), (0.38, 0.33 + b), (0.43, 0.39 + b), (0.43, 0.55 + b), (0.33, 0.55 + b)], lo)
        c.line([(0.24, 0.36 + b), (0.30, 0.34 + b)], hi, 0.02)
        c.rect(0.33, 0.45 + b, 0.44, 0.475 + b, eyes or INK)  # visor slit
        c.line([(0.31, 0.33 + b), (0.31, 0.55 + b)], dk, 0.015)  # ridge
        if horns:
            c.poly([(0.36, 0.36 + b), (0.44, 0.24 + b), (0.40, 0.36 + b)], shade(horns, 0.85))
    return draw


def coif(col, trim):
    """A leather hood: over the crown and down the back of the neck, the face left open, a trim along its edge."""
    h, t = hexc(col), hexc(trim)

    def draw(c, b):
        shape = [(0.19, 0.58 + b), (0.18, 0.42 + b), (0.23, 0.34 + b), (0.32, 0.31 + b), (0.40, 0.34 + b),
                 (0.43, 0.40 + b), (0.33, 0.40 + b), (0.28, 0.46 + b), (0.29, 0.58 + b)]
        c.poly(shape, h)
        c.poly([(0.32, 0.31 + b), (0.40, 0.34 + b), (0.43, 0.40 + b), (0.33, 0.40 + b)], shade(h, 0.8))
        c.line([(0.43, 0.40 + b), (0.33, 0.40 + b), (0.28, 0.46 + b), (0.29, 0.58 + b)], t, 0.02)
    return draw


def robe_hat(col, glyph_col):
    """A wizard's hat: a wide brim and a tall cone whose tip flops back, a band in the tier's glyph colour."""
    h, g = hexc(col), hexc(glyph_col)

    def draw(c, b):
        c.poly([(0.21, 0.41 + b), (0.40, 0.41 + b), (0.31, 0.22 + b), (0.24, 0.12 + b), (0.27, 0.24 + b)], h)
        c.poly([(0.31, 0.22 + b), (0.40, 0.41 + b), (0.31, 0.41 + b)], shade(h, 0.75))
        c.ellipse(0.13, 0.38 + b, 0.49, 0.44 + b, shade(h, 0.75))
        c.ellipse(0.15, 0.38 + b, 0.47, 0.42 + b, h)
        c.rect(0.22, 0.36 + b, 0.40, 0.385 + b, g)
        c.circle(0.24, 0.12 + b, 0.02, g)
    return draw


def bone_helm():
    """A skull worn as a helm: ivory dome, dark eye socket forward, a horn swept back."""
    ivory = hexc("#e6dcc4")

    def draw(c, b):
        c.poly([(0.25, 0.37 + b), (0.12, 0.25 + b), (0.27, 0.33 + b)], shade(ivory, 0.85))  # horn
        c.poly([(0.19, 0.53 + b), (0.19, 0.40 + b), (0.25, 0.33 + b), (0.37, 0.33 + b), (0.43, 0.40 + b), (0.44, 0.50 + b),
                (0.38, 0.53 + b)], ivory)
        c.poly([(0.33, 0.33 + b), (0.37, 0.33 + b), (0.43, 0.40 + b), (0.44, 0.50 + b), (0.33, 0.50 + b)], shade(ivory, 0.82))
        c.ellipse(0.35, 0.42 + b, 0.42, 0.48 + b, INK)  # eye socket
        for x in (0.36, 0.40):
            c.rect(x, 0.50 + b, x + 0.025, 0.55 + b, shade(ivory, 1.1))  # teeth
    return draw


# ---------------------------------------------------------------- body

def plate_body(metal, crystals=None):
    """A breastplate over the tunic, a lighter pauldron on the shoulder, a dark belt."""
    m, hi, lo, dk = _plate(metal)

    def draw(c, b):
        c.poly([(0.15, 0.83 + b), (0.19, 0.55 + b), (0.43, 0.55 + b), (0.45, 0.83 + b)], m)
        c.poly([(0.32, 0.55 + b), (0.43, 0.55 + b), (0.45, 0.83 + b), (0.32, 0.83 + b)], lo)
        c.line([(0.21, 0.60 + b), (0.20, 0.68 + b)], hi, 0.02)
        c.rect(0.17, 0.71 + b, 0.45, 0.745 + b, dk)  # belt
        c.circle(0.31, 0.59 + b, 0.07, hi)  # pauldron
        c.circle(0.33, 0.58 + b, 0.03, m)
        for x, y in crystals or ():
            c.poly([(x, y - 0.035 + b), (x + 0.02, y + b), (x, y + 0.035 + b), (x - 0.02, y + b)], hexc("#eafaff"))
    return draw


def leather_body(col, trim):
    """A jerkin: stitched down the front, a trim collar, a belt with a buckle."""
    h, t = hexc(col), hexc(trim)

    def draw(c, b):
        c.poly([(0.15, 0.83 + b), (0.19, 0.55 + b), (0.43, 0.55 + b), (0.45, 0.83 + b)], h)
        c.poly([(0.32, 0.55 + b), (0.43, 0.55 + b), (0.45, 0.83 + b), (0.32, 0.83 + b)], shade(h, 0.78))
        c.line([(0.19, 0.56 + b), (0.43, 0.56 + b)], t, 0.025)  # collar
        c.line([(0.38, 0.58 + b), (0.39, 0.82 + b)], t, 0.015)  # stitching
        c.rect(0.17, 0.71 + b, 0.45, 0.745 + b, shade(h, 0.55))
        c.rect(0.34, 0.71 + b, 0.38, 0.745 + b, t)  # buckle
    return draw


def robe_top(col, glyph_col):
    """A robe to the knees, the tier's glyph colour down the front and at the cuffs, a sash."""
    h, g = hexc(col), hexc(glyph_col)

    def draw(c, b):
        c.poly([(0.14, 0.88), (0.19, 0.55 + b), (0.43, 0.55 + b), (0.46, 0.88)], h)
        c.poly([(0.32, 0.55 + b), (0.43, 0.55 + b), (0.46, 0.88), (0.32, 0.88)], shade(h, 0.78))
        c.line([(0.39, 0.57 + b), (0.41, 0.87)], g, 0.02)  # front trim
        c.line([(0.15, 0.87), (0.45, 0.87)], g, 0.02)  # hem
        c.rect(0.17, 0.70 + b, 0.45, 0.725 + b, shade(g, 0.8))  # sash
    return draw


# ---------------------------------------------------------------- legs

def plate_legs(metal):
    m, hi, lo, dk = _plate(metal)

    def draw(c, b):
        c.rect(0.21, 0.79, 0.30, 0.95, m)
        c.rect(0.32, 0.79, 0.41, 0.95, lo)
        c.rect(0.21, 0.84, 0.30, 0.86, hi)  # knee plates
        c.rect(0.32, 0.84, 0.41, 0.86, m)
    return draw


def chaps(col, trim):
    h, t = hexc(col), hexc(trim)

    def draw(c, b):
        c.rect(0.21, 0.79, 0.30, 0.95, h)
        c.rect(0.32, 0.79, 0.41, 0.95, shade(h, 0.78))
        c.line([(0.295, 0.80), (0.295, 0.94)], t, 0.012)
        c.line([(0.405, 0.80), (0.405, 0.94)], t, 0.012)
    return draw


def robe_bottom(col, glyph_col):
    """A long skirt to the ankles, a hem in the glyph colour."""
    h, g = hexc(col), hexc(glyph_col)

    def draw(c, b):
        c.poly([(0.17, 0.78), (0.44, 0.78), (0.46, 0.95), (0.14, 0.95)], h)
        c.poly([(0.32, 0.78), (0.44, 0.78), (0.46, 0.95), (0.32, 0.95)], shade(h, 0.78))
        c.line([(0.14, 0.94), (0.46, 0.94)], g, 0.02)
    return draw


# ---------------------------------------------------------------- shield (held out on the off arm, ahead of the chest)

SHIELD_AT = (0.24, 0.66)  # the lantern's hand (it hangs at the side)
# Per arm-layout frame (attack 0-6, idle 7-8, hurt 9; the shield follows the swing like the weapon): the shield's
# centre and tilt (degrees, + leans the top back). It pushes out while the sword is raised, swings back as the body
# turns into the blow, and comes up to block when hit.
SHIELD_GUARD = (
    (0.50, 0.65, 0),     # 0 ready
    (0.52, 0.63, -6),    # 1 raise: guard pushed out
    (0.53, 0.62, -8),    # 2 raise
    (0.53, 0.62, -8),    # 3 high
    (0.46, 0.65, 6),     # 4 swing: pulled back as the body turns
    (0.38, 0.67, 14),    # 5 impact
    (0.44, 0.66, 6),     # 6 recover
    (0.50, 0.66, 0),     # 7 idle
    (0.50, 0.66, 0),     # 8
    (0.52, 0.58, -14),   # 9 hurt: raised to block
)


def _turn(pts, cx, cy, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


def kite_shield(metal, face=None, boss=None, rim=None, core=None):
    """A kite shield held out in front, turned three-quarters towards us: the face, a rim (its thick edge on the far
    side), a boss in the middle."""
    m = hexc(metal)
    f = hexc(face) if face else shade(m, 0.85)
    r = shade(m, 0.7) if rim is None else hexc(rim)

    def draw(c, b, frame):
        x, y, tilt = SHIELD_GUARD[min(frame, 9)]
        y += b

        def kite(w0, w1, top, mid, tip):
            return _turn([(x - w0, y - top), (x + w1, y - top), (x + w1, y + mid), (x + (w1 - w0) / 2, y + tip),
                          (x - w0, y + mid)], x, y, tilt)
        c.poly(kite(0.065, 0.085, 0.12, 0.03, 0.15), shade(r, 0.75))  # the edge, seen past the face
        c.poly(kite(0.065, 0.065, 0.12, 0.03, 0.15), r)
        c.poly(kite(0.045, 0.045, 0.10, 0.02, 0.12), f)
        c.poly(_turn([(x, y - 0.10), (x + 0.045, y - 0.10), (x + 0.045, y + 0.02), (x, y + 0.12)], x, y, tilt), shade(f, 0.82))
        c.line(_turn([(x - 0.04, y - 0.09), (x - 0.04, y)], x, y, tilt), shade(f, 1.3), 0.012)  # glint
        bx, by = _turn([(x, y - 0.01)], x, y, tilt)[0]
        if core:
            c.circle(bx, by, 0.04, hexc(core[0]))
            c.circle(bx, by, 0.02, hexc(core[1]))
        else:
            c.circle(bx, by, 0.025, hexc(boss) if boss else shade(m, 1.45))
            c.circle(bx - 0.006, by - 0.006, 0.008, shade(hexc(boss) if boss else m, 1.8))
    return draw


def lantern():
    """The Lamplighter's lantern hanging from the back hand, green flame glowing; it sways with the swing."""
    metal, flame = hexc("#4a4f5a"), hexc("#9fe870")

    def draw(c, b, frame):
        x, y = SHIELD_AT[0] + (SHIELD_GUARD[min(frame, 9)][0] - 0.45) * 0.4, SHIELD_AT[1] + b
        c.line([(x, y - 0.06), (x, y - 0.02)], shade(metal, 0.8), 0.02)
        c.circle(x, y + 0.06, 0.07, (159, 232, 112, 90))  # glow
        c.rect(x - 0.045, y - 0.02, x + 0.045, y + 0.0, metal)  # cap
        c.rect(x - 0.04, y, x + 0.04, y + 0.09, hexc("#2c3a30"))  # glass
        c.ellipse(x - 0.02, y + 0.02, x + 0.02, y + 0.08, flame)
        c.rect(x - 0.045, y + 0.09, x + 0.045, y + 0.11, metal)  # base
    return draw


# ---------------------------------------------------------------- melee grip (the sword arm's poses)

SHOULDER = (0.36, 0.60)
# Per arm-layout frame: the hand's offset from the shoulder and the blade's angle (0 = forward, 90 = up). The elbow
# bends (melee_elbow): a guard with the blade up and forward, raised back over the head, a chop down through the foe.
MELEE_GRIP = (
    (0.04, -0.03, 70),    # 0 ready
    (0.06, -0.12, 100),   # 1 raise
    (0.04, -0.19, 125),   # 2 raise
    (0.01, -0.22, 148),   # 3 high: the blade back over the head
    (0.16, -0.12, 62),    # 4 swing
    (0.21, 0.03, -12),    # 5 impact
    (0.17, 0.08, -28),    # 6 recover
    (0.04, 0.00, 62),     # 7 idle: guard, the fist at the chest, the blade up towards the foe
    (0.04, 0.00, 62),     # 8
    (0.03, -0.02, 80),    # 9 hurt: pulled in
)
UPPER, FORE = 0.12, 0.12


def melee_grip(frame, b):
    """sx, sy, ca, sa, hx, hy: the shoulder, the blade's direction and the hand for an arm-layout frame."""
    dx, dy, deg = MELEE_GRIP[min(frame, 9)]
    a = math.radians(deg)
    sx, sy = SHOULDER[0], SHOULDER[1] + b
    return sx, sy, math.cos(a), math.sin(a), sx + dx, sy + dy


def melee_elbow(sx, sy, hx, hy):
    """The elbow between shoulder and hand, bent forward and down."""
    dx, dy = hx - sx, hy - sy
    d = max(1e-6, math.hypot(dx, dy))
    if d >= UPPER + FORE:
        return sx + dx * UPPER / d, sy + dy * UPPER / d
    a = (UPPER * UPPER - FORE * FORE + d * d) / (2 * d)
    h = math.sqrt(max(0.0, UPPER * UPPER - a * a))
    mx, my = sx + dx * a / d, sy + dy * a / d
    px, py = -dy / d, dx / d
    if px + py < 0:
        px, py = -px, -py
    return mx + px * h, my + py * h


# ---------------------------------------------------------------- weapons (held in the weapon hand)

def _hand(arm_deg, b):
    sx, sy = 0.36, 0.60 + b
    a = math.radians(arm_deg)
    ca, sa = math.cos(a), math.sin(a)
    return sx, sy, ca, sa, sx + ca * 0.20, sy - sa * 0.20


def sword(blade, guard="#c9a13a", grip="#6b4426", wisps=None):
    steel = hexc(blade)

    def draw(c, arm_deg, b, frame):
        sx, sy, ca, sa, hx, hy = melee_grip(frame, b)
        px, py = sa, ca
        tx, ty = hx + ca * 0.35, hy - sa * 0.35
        gx, gy = hx + ca * 0.06, hy - sa * 0.06
        c.line([(hx - ca * 0.04, hy + sa * 0.04), (gx, gy)], hexc(grip), 0.045)
        c.line([(gx - px * 0.07, gy - py * 0.07), (gx + px * 0.07, gy + py * 0.07)], hexc(guard), 0.04)
        c.line([(gx, gy), (tx, ty)], shade(steel, 0.8), 0.06)
        c.line([(gx, gy), (tx, ty)], steel, 0.04)
        c.line([(gx, gy), (tx, ty)], shade(steel, 1.45), 0.012)
        if wisps:
            for k in (0.18, 0.30):
                c.circle(hx + ca * k + px * 0.05, hy - sa * k + py * 0.05, 0.018, hexc(wisps, 180))
        _slash(c, sx, sy, frame)
    return draw


def fang():
    """Drakefang: a curved bone-white blade with a red groove, a gold guard."""
    def draw(c, arm_deg, b, frame):
        sx, sy, ca, sa, hx, hy = melee_grip(frame, b)
        px, py = sa, ca
        gx, gy = hx + ca * 0.06, hy - sa * 0.06
        tx, ty = hx + ca * 0.36 - px * 0.05, hy - sa * 0.36 - py * 0.05  # the tip curves up
        mx, my = hx + ca * 0.22 + px * 0.02, hy - sa * 0.22 + py * 0.02
        c.line([(hx - ca * 0.04, hy + sa * 0.04), (gx, gy)], hexc("#5a2a22"), 0.045)
        c.line([(gx - px * 0.07, gy - py * 0.07), (gx + px * 0.07, gy + py * 0.07)], GOLD, 0.04)
        c.line([(gx, gy), (mx, my), (tx, ty)], hexc("#c9bca4"), 0.07)
        c.line([(gx, gy), (mx, my), (tx, ty)], hexc("#efe6d2"), 0.045)
        c.line([(gx, gy), (mx, my)], hexc("#d23b30"), 0.012)
        _slash(c, sx, sy, frame)
    return draw


def scythe():
    """The Reaper's Scythe: a long dark shaft, a pale blade swept back at its head, a soul-glow at the joint."""
    def draw(c, arm_deg, b, frame):
        sx, sy, ca, sa, hx, hy = melee_grip(frame, b)
        px, py = sa, ca
        tx, ty = hx + ca * 0.40, hy - sa * 0.40
        c.line([(hx - ca * 0.12, hy + sa * 0.12), (tx, ty)], hexc("#4a3424"), 0.045)
        bx, by = tx - px * 0.20 - ca * 0.10, ty - py * 0.20 + sa * 0.10  # the blade sweeps back from the head
        mx, my = tx - px * 0.10 + ca * 0.02, ty - py * 0.10 - sa * 0.02
        c.line([(tx, ty), (mx, my), (bx, by)], hexc("#8a929a"), 0.06)
        c.line([(tx, ty), (mx, my), (bx, by)], hexc("#d8dee4"), 0.035)
        c.circle(tx, ty, 0.025, hexc("#7ff0e0"))
        _slash(c, sx, sy, frame)
    return draw


def club():
    """The troll club: a thick wooden head studded with spikes."""
    wood = hexc(WOOD)

    def draw(c, arm_deg, b, frame):
        sx, sy, ca, sa, hx, hy = melee_grip(frame, b)
        px, py = sa, ca
        c.line([(hx - ca * 0.05, hy + sa * 0.05), (hx + ca * 0.14, hy - sa * 0.14)], shade(wood, 0.85), 0.05)
        c.line([(hx + ca * 0.12, hy - sa * 0.12), (hx + ca * 0.32, hy - sa * 0.32)], shade(wood, 0.75), 0.12)
        c.line([(hx + ca * 0.12, hy - sa * 0.12), (hx + ca * 0.32, hy - sa * 0.32)], wood, 0.09)
        for k, s in ((0.18, 1), (0.25, -1), (0.31, 1)):
            x, y = hx + ca * k, hy - sa * k
            c.line([(x + px * 0.04 * s, y + py * 0.04 * s), (x + px * 0.08 * s, y + py * 0.08 * s)], hexc("#c9ced6"), 0.025)
        _slash(c, sx, sy, frame)
    return draw


def slingshot():
    """The tier 0 slingshot: a fork held out at the front hand, its band and pebble drawn back with the swing."""
    w, band = hexc("#8a6a3e"), hexc("#b0503a")

    def draw(c, arm_deg, b, frame):
        sx, sy, ca, sa, hx, hy = _hand(arm_deg, b)
        pull = BOW_PULL[frame] if 0 <= frame < 7 else 0.0
        fx, fy = hx + 0.05, hy - 0.06
        c.line([(hx, hy + 0.06), (fx, fy)], shade(w, 0.7), 0.04)
        for tip in ((hx + 0.02, hy - 0.16), (hx + 0.10, hy - 0.14)):
            c.line([(fx, fy), tip], shade(w, 0.7), 0.035)
            c.line([(fx, fy), tip], w, 0.022)
        px = hx + 0.06 - pull * 0.14
        c.line([(hx + 0.02, hy - 0.16), (px, hy - 0.12), (hx + 0.10, hy - 0.14)], band, 0.012)
        if pull > 0:
            c.circle(px, hy - 0.12, 0.018, hexc("#9aa0a6"))
    return draw


def stick():
    """The tier 0 wand: a crooked brown stick with a twig and a leaf; a faint puff on the cast."""
    w = hexc("#7a5a36")

    def draw(c, arm_deg, b, frame):
        sx, sy, ca, sa, hx, hy = _hand(arm_deg, b)
        px, py = sa, ca
        mx, my = hx + ca * 0.14 + px * 0.02, hy - sa * 0.14 + py * 0.02
        tx, ty = hx + ca * 0.28, hy - sa * 0.28
        pts = [(hx - ca * 0.06, hy + sa * 0.06), (mx, my), (tx, ty)]
        c.line(pts, shade(w, 0.6), 0.045)
        c.line(pts, w, 0.028)
        lx, ly = mx - px * 0.06, my - py * 0.06
        c.line([(mx, my), (lx, ly)], w, 0.02)  # twig
        c.circle(lx, ly, 0.022, hexc("#6a9a3a"))  # leaf
        if frame == 5:  # the cast: a little puff
            for k in range(5):
                t = math.radians(k * 72)
                c.circle(tx + math.cos(t) * 0.08, ty - math.sin(t) * 0.08, 0.014, hexc("#d8d0b8"))
    return draw


def _slash(c, sx, sy, frame):
    """The swoosh of a melee blade's path on the impact frame: over the head and down through the foe."""
    if frame != 5:
        return
    trail = [(sx + 0.02 + math.cos(math.radians(a)) * 0.50, sy - 0.04 - math.sin(math.radians(a)) * 0.50) for a in range(-16, 132, 8)]
    c.line(trail[:8], hexc("#fff6dc"), 0.035)
    c.line(trail[7:], hexc("#f3cd75"), 0.02)


BOW_PULL = (0.0, 0.3, 0.6, 0.85, 1.0, 0.0, 0.0)
STAFF_GLOW = (0.0, 0.25, 0.5, 0.8, 1.0, 0.0, 0.0)


def bow(wood, string=STRING, knots=False):
    """Upright at the front hand; the string (and the nocked arrow) drawn back with the swing (BOW_PULL)."""
    w = hexc(wood)

    def draw(c, arm_deg, b, frame):
        sx, sy, ca, sa, hx, hy = _hand(arm_deg, b)
        pull = BOW_PULL[frame] if 0 <= frame < 7 else 0.0
        top, bot = (hx + 0.03, hy - 0.22), (hx + 0.03, hy + 0.22)
        limb = [top, (hx + 0.09, hy - 0.10), (hx + 0.10, hy), (hx + 0.09, hy + 0.10), bot]
        nx = hx + 0.03 - pull * 0.20
        c.line([top, (nx, hy), bot], hexc(string), 0.012)
        c.line(limb, shade(w, 0.7), 0.045)
        c.line(limb, w, 0.03)
        if knots:
            c.circle(hx + 0.09, hy - 0.10, 0.02, shade(w, 0.7))
        else:
            c.line([(hx + 0.10, hy - 0.03), (hx + 0.10, hy + 0.03)], shade(w, 1.5), 0.03)  # grip wrap
        if pull > 0:
            c.line([(nx, hy), (hx + 0.20, hy)], hexc("#c9a36b"), 0.02)  # arrow shaft
            c.poly([(hx + 0.20, hy - 0.03), (hx + 0.26, hy), (hx + 0.20, hy + 0.03)], hexc("#d0d4da"))
    return draw


def staff(wood, gem, stone=False):
    """Held at the front hand, its head gathering light with the swing (STAFF_GLOW), a burst on the cast."""
    w, g = hexc(wood), hexc(gem)

    def draw(c, arm_deg, b, frame):
        sx, sy, ca, sa, hx, hy = _hand(arm_deg, b)
        glow = STAFF_GLOW[frame] if 0 <= frame < 7 else (0.2 if frame in (7, 8) else 0.0)
        tx, ty = hx + ca * 0.30, hy - sa * 0.30
        c.line([(hx - ca * 0.18, hy + sa * 0.18), (tx, ty)], shade(w, 0.7), 0.055)
        c.line([(hx - ca * 0.18, hy + sa * 0.18), (tx, ty)], w, 0.035)
        if glow > 0:
            c.circle(tx, ty, 0.04 + 0.06 * glow, (g[0], g[1], g[2], 120))
        c.circle(tx, ty, 0.05, shade(g, 0.7) if stone else shade(w, 0.7))
        c.circle(tx, ty, 0.035, g)
        c.circle(tx - 0.01, ty - 0.01, 0.012, shade(g, 1.5))
        if frame == 5:  # the cast
            for k in range(8):
                t = math.radians(k * 45)
                c.circle(tx + math.cos(t) * 0.16, ty - math.sin(t) * 0.16, 0.018, g)
    return draw


# ---------------------------------------------------------------- every wearable's look

def _looks():
    """Item id -> (layer, draw). layer: "head", "body" or "legs" (draw(c, b)), "shield" (draw(c, b, frame): it
    follows the swing), or "weapon" (draw(c, arm_deg, b, frame), with its style)."""
    L = {}
    for metal, col in GEAR_METALS.items():
        L[metal + "_sword"] = ("weapon", "melee", sword(col))
        L[metal + "_helmet"] = ("head", plate_helm(col))
        L[metal + "_platebody"] = ("body", plate_body(col))
        L[metal + "_platelegs"] = ("legs", plate_legs(col))
        L[metal + "_shield"] = ("shield", kite_shield(col))
    for tier, (col, trim) in LEATHER.items():
        L[tier + "_coif"] = ("head", coif(col, trim))
        L[tier + "_body"] = ("body", leather_body(col, trim))
        L[tier + "_chaps"] = ("legs", chaps(col, trim))
    for tier, (col, glyph) in ROBES.items():
        L[tier + "_hat"] = ("head", robe_hat(col, GLYPHS[glyph]))
        L[tier + "_robe_top"] = ("body", robe_top(col, GLYPHS[glyph]))
        L[tier + "_robe_bottom"] = ("legs", robe_bottom(col, GLYPHS[glyph]))
    for wood, col in TOTEM_WOOD.items():
        L["bow_" + wood] = ("weapon", "ranged", bow(col))
        L["staff_" + wood] = ("weapon", "magic", staff(col, STAFF_GEMS[wood]))
    L["bow_astral"] = ("weapon", "ranged", bow("#1e2240", string="#fff0c4"))
    L["staff_astral"] = ("weapon", "magic", staff("#1e2240", "#fff0c4"))
    L["crude_bow"] = ("weapon", "ranged", bow("#9a7a4a", string="#b8a27a", knots=True))
    L["crude_staff"] = ("weapon", "magic", staff("#8a6a3e", "#9aa0a6", stone=True))
    L["troll_club"] = ("weapon", "melee", club())
    L["slingshot"] = ("weapon", "ranged", slingshot())
    L["simple_wand"] = ("weapon", "magic", stick())
    L["training_sword"] = ("weapon", "melee", sword(TRAINING_BLADE, guard=TRAINING_GUARD, grip=TRAINING_GRIP))
    L["training_helmet"] = ("head", plate_helm(TRAINING_PLATE, plume=None))
    L["training_platebody"] = ("body", plate_body(TRAINING_PLATE))
    L["training_platelegs"] = ("legs", plate_legs(TRAINING_PLATE))
    L["training_coif"] = ("head", coif(*TRAINING_LEATHER))
    L["training_body"] = ("body", leather_body(*TRAINING_LEATHER))
    L["training_chaps"] = ("legs", chaps(*TRAINING_LEATHER))
    L["training_hat"] = ("head", robe_hat(TRAINING_ROBE[0], GLYPHS[TRAINING_ROBE[1]]))
    L["training_robe_top"] = ("body", robe_top(TRAINING_ROBE[0], GLYPHS[TRAINING_ROBE[1]]))
    L["training_robe_bottom"] = ("legs", robe_bottom(TRAINING_ROBE[0], GLYPHS[TRAINING_ROBE[1]]))
    L["wooden_sword"] = ("weapon", "melee", sword("#c2a070", guard="#7a5130", grip="#7a5130"))
    L["wraith_blade"] = ("weapon", "melee", sword("#8fd6c2", guard="#3a3046", grip="#2a2230", wisps="#c8fff0"))
    L["drakefang"] = ("weapon", "melee", fang())
    L["reapers_scythe"] = ("weapon", "melee", scythe())
    L["bone_helmet"] = ("head", bone_helm())
    L["golem_helm"] = ("head", plate_helm("#7d776e", plume=None, eyes=hexc("#f2a33c")))
    L["frostplate"] = ("body", plate_body("#a9d8f0", crystals=((0.24, 0.63), (0.39, 0.66), (0.28, 0.78))))
    L["wyvern_shield"] = ("shield", kite_shield("#356150", face="#4f8a6a", boss="#c9b26a"))
    L["starward_aegis"] = ("shield", kite_shield("#3a3a78", rim="#8ff0b0", core=("#f0a040", "#fff0c4")))
    L["lamplighter_lantern"] = ("shield", lantern())
    return L


FIGHT_LOOKS = _looks()
