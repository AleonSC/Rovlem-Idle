"""Mockup art: an energy blade look weapon and two circuit armour outfits, drawn with the real ArtGen wardrobe code.

Mockup only: nothing here is wired into the game. It patches art/wardrobe.py in memory, renders the portrait (32 px,
front) and the Appearance preview (48 px, side) for each combination into this folder. Run: python3 gen.py
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))

from PIL import Image, ImageFilter  # noqa: E402

import anim  # noqa: E402
import artgen  # noqa: E402
from art import wardrobe  # noqa: E402
from art.core import OUTLINE, Canvas, hexc, shade, render, STYLES  # noqa: E402

BLADES = {"azure": "#4fc3ff", "crimson": "#ff3a44", "emerald": "#4dff78", "violet": "#b872ff", "sun": "#ffd447"}
GLOWS = {"cyan": "#3ff0ff", "ember": "#ff9a2e", "magenta": "#ff52d9", "lime": "#a6ff4d"}
SUIT, SUIT2, PLATE = hexc("#1b2130"), hexc("#11151e"), hexc("#2a3246")
HILT, HILT2 = hexc("#9aa3b0"), hexc("#3a3f48")

STATE = {"blade": "azure", "glow": "cyan", "glow_only": False}


def blade_col():
    return hexc(BLADES[STATE["blade"]])


def glow_col():
    return hexc(GLOWS[STATE["glow"]])


def neon(c, pts, w):
    """A glowing line: drawn in the glow colour; in the glow-only pass it is all that is drawn."""
    c.line(pts, glow_col(), w)


def solid(fn):
    """Body drawing that the glow-only pass skips."""
    def wrap(*a, **k):
        if not STATE["glow_only"]:
            fn(*a, **k)
    return wrap


# ---- the blade (front: held at the right side, point up; side: raised forward like the melee idle)

def front_blade(c):
    col = blade_col()
    hx, hy, tx, ty = 0.80, 0.86, 0.84, 0.10
    if not STATE["glow_only"]:
        c.line([(hx, hy), (0.805, 0.72)], HILT2, 0.07)  # hilt
        c.line([(hx, hy), (0.805, 0.72)], HILT, 0.04)
        c.rect(0.77, 0.70, 0.84, 0.73, HILT)  # emitter
    c.line([(0.805, 0.70), (tx, ty)], col, 0.07)
    c.line([(0.805, 0.70), (tx, ty)], shade(col, 1.75), 0.03)  # white-hot core


def side_blade(c, bob, arm_deg=-45):
    """Mirrors anim.fighter_pose("melee") without the shield: grip in the hand, the beam out past it."""
    b = bob / anim.F
    sx, sy = 0.36, 0.60 + b
    a = math.radians(arm_deg + 90)  # point up and forward, the hand low
    ca, sa = math.cos(math.radians(arm_deg)), math.sin(math.radians(arm_deg))
    hx, hy = sx + ca * 0.20, sy - sa * 0.20
    ux, uy = math.cos(a) * 0.35, -math.sin(a) * 0.35  # beam direction
    col = blade_col()
    gx, gy = hx + ux * 0.22, hy + uy * 0.22
    if not STATE["glow_only"]:
        c.line([(hx - ux * 0.12, hy - uy * 0.12), (gx, gy)], HILT2, 0.05)
        c.line([(hx - ux * 0.12, hy - uy * 0.12), (gx, gy)], HILT, 0.03)
    c.line([(gx, gy), (gx + ux * 1.45, gy + uy * 1.45)], col, 0.07)
    c.line([(gx, gy), (gx + ux * 1.45, gy + uy * 1.45)], shade(col, 1.75), 0.03)
    if not STATE["glow_only"]:
        c.circle(hx, hy, 0.03, hexc(anim.LOOKS["player"]["skin"]))


# ---- circuit armour: a dark suit with glowing seams. "circuit" = sleek suit, visor helmet; "sentinel" = heavy
# shoulder plates, a crested helmet and a glowing ring on the back.

def circuit():
    return wardrobe.CURRENT[0] in ("circuit", "sentinel")


def f_legs_body(c):
    s = wardrobe.CURRENT[0] == "sentinel"
    if s:  # the ring behind the back
        neon(c, [(0.50 + 0.25 * math.cos(t / 12 * math.pi), 0.56 - 0.25 * math.sin(t / 12 * math.pi)) for t in range(25)], 0.035)
    solid(c.rect)(0.38, 0.78, 0.46, 0.93, SUIT)
    solid(c.rect)(0.54, 0.78, 0.62, 0.93, SUIT2)
    neon(c, [(0.40, 0.80), (0.40, 0.91)], 0.03)
    neon(c, [(0.60, 0.80), (0.60, 0.91)], 0.03)
    solid(c.poly)([(0.32, 0.80), (0.35, 0.48), (0.65, 0.48), (0.68, 0.80)], SUIT)
    solid(c.poly)([(0.50, 0.48), (0.65, 0.48), (0.68, 0.80), (0.50, 0.80)], SUIT2)
    neon(c, [(0.38, 0.52), (0.50, 0.60), (0.62, 0.52)], 0.03)  # chest chevron
    neon(c, [(0.50, 0.60), (0.50, 0.70)], 0.03)
    neon(c, [(0.34, 0.70), (0.66, 0.70)], 0.03)  # belt line
    if s:
        for x, d in ((0.31, 1), (0.69, -1)):
            solid(c.poly)([(x - 0.08 * d, 0.47), (x + 0.07 * d, 0.47), (x + 0.07 * d, 0.58), (x - 0.10 * d, 0.60)], PLATE)
            neon(c, [(x - 0.10 * d, 0.59), (x + 0.06 * d, 0.57)], 0.03)
    else:
        solid(c.circle)(0.33, 0.52, 0.05, PLATE)
        solid(c.circle)(0.67, 0.52, 0.05, PLATE)


def f_head(c):
    s = wardrobe.CURRENT[0] == "sentinel"
    solid(c.circle)(0.50, 0.32, 0.16, SUIT)
    solid(c.poly)([(0.50, 0.16), (0.66, 0.32), (0.50, 0.48)], SUIT2)
    neon(c, [(0.37, 0.34), (0.63, 0.34)], 0.06)  # visor
    if s:  # crest
        solid(c.poly)([(0.46, 0.18), (0.50, 0.04), (0.54, 0.18)], PLATE)
        neon(c, [(0.50, 0.07), (0.50, 0.18)], 0.03)
    else:
        neon(c, [(0.50, 0.17), (0.50, 0.27)], 0.03)


def s_legs(c, b):
    solid(c.rect)(0.22, 0.80, 0.29, 0.94, SUIT)
    solid(c.rect)(0.33, 0.80, 0.40, 0.94, SUIT2)
    neon(c, [(0.38, 0.81), (0.38, 0.93)], 0.02)


def s_body(c, b):
    s = wardrobe.CURRENT[0] == "sentinel"
    if s:  # the ring on the back, seen edge-on
        neon(c, [(0.17, 0.52 + b), (0.13, 0.62 + b), (0.13, 0.74 + b), (0.17, 0.84 + b)], 0.025)
    solid(c.poly)([(0.18, 0.82 + b), (0.21, 0.56 + b), (0.41, 0.56 + b), (0.42, 0.82 + b)], SUIT)
    solid(c.poly)([(0.32, 0.56 + b), (0.41, 0.56 + b), (0.42, 0.82 + b), (0.32, 0.82 + b)], SUIT2)
    neon(c, [(0.40, 0.58 + b), (0.40, 0.70 + b), (0.21, 0.70 + b)], 0.02)
    if s:
        solid(c.poly)([(0.20, 0.55 + b), (0.40, 0.55 + b), (0.42, 0.64 + b), (0.18, 0.66 + b)], PLATE)
        neon(c, [(0.18, 0.65 + b), (0.42, 0.63 + b)], 0.02)


def s_head(c, b):
    s = wardrobe.CURRENT[0] == "sentinel"
    solid(c.circle)(0.31, 0.45 + b, 0.11, SUIT)
    solid(c.poly)([(0.31, 0.34 + b), (0.42, 0.45 + b), (0.31, 0.56 + b)], SUIT2)
    neon(c, [(0.34, 0.46 + b), (0.43, 0.46 + b)], 0.035)  # visor, facing right
    if s:
        solid(c.poly)([(0.20, 0.38 + b), (0.30, 0.30 + b), (0.27, 0.38 + b)], PLATE)
        neon(c, [(0.21, 0.37 + b), (0.29, 0.31 + b)], 0.02)
    else:
        neon(c, [(0.22, 0.40 + b), (0.30, 0.35 + b)], 0.02)


# ---- patch the wardrobe in memory

orig = {k: getattr(wardrobe, k) for k in ("side_legs", "side_body", "side_head", "front_legs_body", "front_head", "front_weapon")}


def p_side_legs(c, legs, b):
    if circuit():
        return s_legs(c, b)
    return orig["side_legs"](c, legs, b) if not STATE["glow_only"] else None


def p_side_body(c, cloth, b):
    if circuit():
        return s_body(c, b)
    return orig["side_body"](c, cloth, b) if not STATE["glow_only"] else None


def p_side_head(c, skin, hat, cloth, b):
    if circuit():
        s_head(c, b)
        return True
    if STATE["glow_only"]:
        return True
    return orig["side_head"](c, skin, hat, cloth, b)


def p_front_legs_body(c, cloth, legs):
    if circuit():
        f_legs_body(c)
        return True
    if STATE["glow_only"]:
        return True
    return orig["front_legs_body"](c, cloth, legs)


def p_front_head(c, skin, hat, cloth):
    if circuit():
        f_head(c)
        return True
    if STATE["glow_only"]:
        return True
    return orig["front_head"](c, skin, hat, cloth)


def p_front_weapon(c, sword):
    if wardrobe.WEAPON[0] == "blade":
        return front_blade(c)
    if not STATE["glow_only"]:
        orig["front_weapon"](c, sword)


wardrobe.side_legs, wardrobe.side_body, wardrobe.side_head = p_side_legs, p_side_body, p_side_head
wardrobe.front_legs_body, wardrobe.front_head, wardrobe.front_weapon = p_front_legs_body, p_front_head, p_front_weapon


# ---- glow pass: the outline next to a glowing pixel turns into a soft halo of its colour

def glow_mask(draw, style):
    """The glowing pixels alone (the glow-only pass), RGBA, opaque where they glow."""
    STATE["glow_only"] = True
    try:
        cv = Canvas(style.size * style.ss)
        draw(cv)
    finally:
        STATE["glow_only"] = False
    g = cv.img
    g.putalpha(g.getchannel("A").point(lambda a: 255 if a > 200 else 0))
    return g


# Bloom rings around every glowing pixel, strongest first (alpha at 1, 2, 3, 4 px out).
RINGS = (190, 120, 60, 25)


def with_glow(draw, style, power=1.0):
    """The sprite with real bloom: the beam/seams brightened, a fading halo of their colour 4 px out (over the outline
    and the background), and the glow's light spilling onto the dark pixels next to it."""
    img = render(draw, style)
    g = glow_mask(draw, style)
    ga = g.getchannel("A")
    if not ga.getbbox():
        return img
    w, h = img.size
    halo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    col, inside = g, ga
    hp = halo.load()
    for k, alpha in enumerate(RINGS):
        col = col.filter(ImageFilter.MaxFilter(3))  # spread the colours one step out
        grown = inside.filter(ImageFilter.MaxFilter(3))
        cp, gp, ip = col.load(), grown.load(), inside.load()
        for y in range(h):
            for x in range(w):
                if gp[x, y] and not ip[x, y]:
                    r, gg, bb, _ = cp[x, y]
                    hp[x, y] = (r, gg, bb, int(min(255, alpha * power)))
        inside = grown
    px, hp, gm = img.load(), halo.load(), ga.load()
    for y in range(h):
        for x in range(w):
            r, gg, bb, a = px[x, y]
            if gm[x, y]:  # the glowing pixel itself: pushed towards white-hot
                px[x, y] = shade((r, gg, bb, a), 1.0 + 0.18 * power)
                continue
            hr, hg, hb, ha = hp[x, y]
            if not ha:
                continue
            k = ha / 255.0
            if a == 0:  # background: the halo itself, in the glow's own colour
                px[x, y] = (hr, hg, hb, ha)
            elif (r, gg, bb) == OUTLINE[:3]:  # the dark outline: lit through by the halo
                px[x, y] = (int(hr * k + r * (1 - k)), int(hg * k + gg * (1 - k)), int(hb * k + bb * (1 - k)), a)
            elif ha >= RINGS[0] * power * 0.99 and r + gg + bb < 200:  # dark suit right next to a seam: a faint spill
                k *= 0.3
                px[x, y] = (int(r + (hr - r) * k), int(gg + (hg - gg) * k), int(bb + (hb - bb) * k), a)
    return img


PORTRAIT = artgen.SUBJECTS["player"][1]


def portrait(outfit, weapon, power=1.0):
    wardrobe.CURRENT[0], wardrobe.WEAPON[0] = outfit, weapon
    return with_glow(PORTRAIT, STYLES["pixel"], power)


def preview(outfit, weapon, bob=0, power=1.0):
    wardrobe.CURRENT[0], wardrobe.WEAPON[0] = outfit, weapon
    if circuit():
        anim.LOOKS["player"]["cloth"] = "#1b2130"  # the sleeve over the arm
    try:
        if weapon == "blade":
            body = anim.player_pose(-45, bob, "player", None, "steal")

            def draw(c):
                if not STATE["glow_only"]:
                    body(c)
                elif circuit():  # the outfit's seams only
                    wardrobe.side_legs(c, None, bob / anim.F)
                    wardrobe.side_body(c, None, bob / anim.F)
                    wardrobe.side_head(c, None, None, None, bob / anim.F)
                side_blade(c, bob)
        else:
            body = anim.look_pose(weapon, bob)

            def draw(c):
                if not STATE["glow_only"]:
                    body(c)
                elif circuit():
                    wardrobe.side_legs(c, None, bob / anim.F)
                    wardrobe.side_body(c, None, bob / anim.F)
                    wardrobe.side_head(c, None, None, None, bob / anim.F)
        return with_glow(draw, artgen.Style("pixel48", anim.F, 1, 1, False), power)
    finally:
        anim.LOOKS["player"]["cloth"] = "#7a2f2a"


def pulse(out):
    """Animated: the glow breathes (power 0.6 -> 1.3) and the preview bobs, on the night-grid backdrop, 8x."""
    sets = (("sentinel", "cyan", "azure"), ("circuit", "ember", "crimson"), ("circuit", "magenta", "violet"),
            ("sentinel", "lime", "emerald"), ("adventurer", "cyan", "azure"))
    frames = []
    n = 12
    for i in range(n):
        p = 0.95 + 0.35 * math.sin(i / n * 2 * math.pi)
        sheet = Image.new("RGBA", (len(sets) * 52 + 4, 90), (9, 12, 18, 255))
        for k, (o, g, b) in enumerate(sets):
            STATE["glow"], STATE["blade"] = g, b
            sheet.alpha_composite(portrait(o, "blade", p), (k * 52 + 12, 2))
            sheet.alpha_composite(preview(o, "blade", 1 if i % 6 >= 3 else 0, p), (k * 52 + 4, 38))
        frames.append(sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).convert("RGB"))
    frames[0].save(os.path.join(HERE, "4-glow-pulse.gif"), save_all=True, append_images=frames[1:], duration=90, loop=0)
    STATE["glow"], STATE["blade"] = "cyan", "azure"


def main():
    out = os.path.join(HERE, "art")
    os.makedirs(out, exist_ok=True)
    for name in BLADES:  # the blade colours, default outfit
        STATE["blade"] = name
        portrait("adventurer", "blade").save(os.path.join(out, "p_adv_blade_%s.png" % name))
        preview("adventurer", "blade").save(os.path.join(out, "s_adv_blade_%s.png" % name))
    STATE["blade"] = "azure"
    for o in ("circuit", "sentinel"):
        for gname in GLOWS:
            STATE["glow"] = gname
            portrait(o, "sword").save(os.path.join(out, "p_%s_%s_sword.png" % (o, gname)))
            portrait(o, "blade").save(os.path.join(out, "p_%s_%s_blade.png" % (o, gname)))
            preview(o, "blade").save(os.path.join(out, "s_%s_%s_blade.png" % (o, gname)))
            preview(o, "sword").save(os.path.join(out, "s_%s_%s_sword.png" % (o, gname)))
    for gname, bname in (("cyan", "azure"), ("ember", "crimson"), ("magenta", "violet"), ("lime", "emerald")):
        STATE["glow"], STATE["blade"] = gname, bname  # matched sets
        for o in ("circuit", "sentinel"):
            portrait(o, "blade").save(os.path.join(out, "p_%s_%s_%s.png" % (o, gname, bname)))
            preview(o, "blade").save(os.path.join(out, "s_%s_%s_%s.png" % (o, gname, bname)))
    for o in wardrobe.IDS:  # outfit tiles for the row
        portrait(o, "sword").save(os.path.join(out, "o_%s.png" % o))
    pulse(out)
    wardrobe.CURRENT[0], wardrobe.WEAPON[0] = wardrobe.IDS[0], wardrobe.WEAPONS[0]
    print("ok", len(os.listdir(out)))


if __name__ == "__main__":
    main()
