"""Player character rework mockup: arms with sleeves, cuffs and hands on every outfit, shorter tunics, real legs and boots.
Nothing in Tools/ArtGen changes: this swaps wardrobe / anim functions at run time and draws before | after sheets.
Run: python3 mockups/character-rework/proposed.py   (writes PNG/GIF next to this file)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../Tools/ArtGen"))
from PIL import Image, ImageDraw  # noqa: E402

import anim  # noqa: E402
import artgen  # noqa: E402
from art import wardrobe as w  # noqa: E402
from art.core import STYLES, Canvas, font, hexc, render, shade  # noqa: E402

SKIN, CLOTH, HAT, LEGS = hexc("#e0b48e"), w.CLOTH, w.HAT, w.TROUSERS
LEATHER, CORD, BONE = hexc("#5a3b1f"), hexc("#d9c79a"), hexc("#cfd6c4")
SHOULDER = (0.36, 0.60)   # where the working arm starts today
REST = (0.30, 0.595)      # an arm at rest hangs from the middle of the chest
UPPER, FORE = 0.095, 0.085


def arm_kit():
    """Outfit -> sleeve colour, cuff colour (None: none), hand colour, share of the arm the sleeve covers."""
    o = w.current()
    return {
        "knight": (shade(HAT, 0.9), shade(HAT, 0.6), shade(HAT, 0.75), 0.70),   # plate and gauntlet
        "pirate": (CLOTH, w.GOLD, SKIN, 0.72),
        "ranger": (CLOTH, LEATHER, SKIN, 0.62),     # leather bracer
        "bandit": (CLOTH, w.MASK, SKIN, 0.62),      # wrapped wrist
        "robe": (CLOTH, CORD, SKIN, 0.78),
        "wizard": (CLOTH, CORD, SKIN, 0.78),
        "gravecloth": (CLOTH, shade(CLOTH, 0.6), BONE, 0.78),
        "circuit": (w.SUIT, w.GLOW, w.SUIT2, 0.70),
        "sentinel": (w.PLATE, w.GLOW, w.SUIT2, 0.70),
    }.get(o, (CLOTH, shade(CLOTH, 0.6), SKIN, 0.70))


def _along(pts, t):
    """The polyline pts cut at share t: (the points up to it, the point there)."""
    segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    left, out = t * sum(segs), [pts[0]]
    for (a, b), s in zip(zip(pts, pts[1:]), segs):
        if left <= s:
            q = (a[0] + (b[0] - a[0]) * left / max(s, 1e-6), a[1] + (b[1] - a[1]) * left / max(s, 1e-6))
            return out + [q], q
        left -= s
        out.append(b)
    return out, pts[-1]


def arm(c, pts, width, far=False, line=None):
    """A whole arm from shoulder to hand. A dark edge separates it from the body, only where it lies over the body."""
    line = line or c.line
    sleeve, cuff, hand, share = arm_kit()
    k = 0.7 if far else 1.0
    n = c.n
    mask = Canvas(n)
    mask.line(pts, (255, 255, 255, 255), width)
    mask.circle(pts[0][0], pts[0][1], width * 0.5, (255, 255, 255, 255))
    px, mx = c.img.load(), mask.img.load()
    edge = shade(sleeve, 0.5)
    if not far:
        for y in range(n):
            for x in range(n):
                if mx[x, y][3] or px[x, y][3] < 255:
                    continue
                if any(0 <= x + dx < n and 0 <= y + dy < n and mx[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1))):
                    px[x, y] = edge
    upto, wrist = _along(pts, share)
    line([wrist, pts[-1]], shade(hand, k), width * 0.8)
    line(upto, shade(sleeve, k), width)
    if cuff:
        _, before = _along(pts, share - 0.10)
        line([before, wrist], cuff if cuff == w.GLOW else shade(cuff, k), width)
    c.circle(pts[-1][0], pts[-1][1], width * 0.46, shade(hand, k))


# ---------------------------------------------------------------- side view

def side_legs(c, legs, b):
    """Longer legs (the tunic ends higher) in boots."""
    o = w.current()
    if w.robed():
        return OLD["side_legs"](c, legs, b)
    top = 0.77
    a, d, boot = legs, shade(legs, 0.75), shade(legs, 0.55)
    if w.circuit():
        a, d, boot = w.SUIT, w.SUIT2, w.PLATE
    elif o == "knight":
        a, d, boot = shade(HAT, 0.85), shade(HAT, 0.65), shade(HAT, 0.5)
    elif o == "pirate":
        boot = w.MASK
    w._leg(c, 0.215, top, 0.29, 0.94, a)
    w._leg(c, 0.325, top, 0.405, 0.94, d)
    w._leg(c, 0.215, 0.87, 0.295, 0.94, boot)
    w._leg(c, 0.325, 0.87, 0.425, 0.94, shade(boot, 0.8))
    if w.circuit():
        w._leg(c, 0.375, top, 0.395, 0.88, w.GLOW)


def side_body(c, cloth, b):
    """Shoulders in, waist marked, hem at the thigh; the coats and robes keep their length."""
    o = w.current()
    if o not in ("adventurer", "hooded", "ranger", "bandit"):
        return OLD["side_body"](c, cloth, b)
    if o == "ranger":
        c.poly([(0.20, 0.56 + b), (0.10, 0.86), (0.24, 0.84), (0.30, 0.58 + b)], shade(cloth, 0.6))
    hem = 0.80 + b
    c.poly([(0.18, hem), (0.20, 0.70 + b), (0.20, 0.56 + b), (0.41, 0.56 + b), (0.42, 0.70 + b), (0.43, hem)], cloth)
    c.poly([(0.34, 0.56 + b), (0.41, 0.56 + b), (0.42, 0.70 + b), (0.43, hem), (0.34, hem)], shade(cloth, 0.75))
    c.line([(0.18, hem), (0.43, hem)], shade(cloth, 0.6), 0.02)
    c.rect(0.20, 0.70 + b, 0.43, 0.735 + b, LEATHER)
    c.rect(0.37, 0.70 + b, 0.41, 0.735 + b, w.GOLD)


def bend(sx, sy, hx, hy):
    """The elbow, bent back a little."""
    d = max(1e-6, math.dist((sx, sy), (hx, hy)))
    k = math.sqrt(max(0.0, 0.10 ** 2 - (d / 2) ** 2))
    return (sx + hx) / 2 - (hy - sy) / d * k * 0.6, (sy + hy) / 2 + (hx - sx) / d * k * 0.6


def rest_arm(c, b, swing=0.0):
    """Empty-handed: from the shoulder to the hip, the hand just under the belt. swing: the walk, radians forward."""
    sx, sy = REST[0], REST[1] + b
    up, fore = -0.10 + swing, 0.16 + swing * 1.35
    ex, ey = sx + math.sin(up) * UPPER, sy + math.cos(up) * UPPER
    arm(c, [(sx, sy), (ex, ey), (ex + math.sin(fore) * FORE, ey + math.cos(fore) * FORE)], 0.07)


def body_only(bob):
    return anim.player_pose(0, bob, "player", None, "steal", arm=False)


def look_pose(weapon, bob):
    b = bob / anim.F
    if weapon == "none":
        body = body_only(bob)
        return lambda c: (body(c), rest_arm(c, b))
    if weapon == "spear":
        body = body_only(bob)

        def spear(c):
            body(c)
            hx, hy = 0.485, 0.68 + b
            c.line([(hx, 0.95), (hx, 0.10 + b)], hexc(anim.WOOD), 0.035)
            c.poly([(hx, 0.0 + b), (hx + 0.04, 0.10 + b), (hx, 0.13 + b), (hx - 0.04, 0.10 + b)], hexc("#c9ced6"))
            arm(c, [(0.33, 0.60 + b), (0.38, 0.69 + b), (hx, hy)], 0.07)
        return spear
    return hooked(OLD["look_pose"](weapon, bob))


def hooked(draw):
    """Today's working poses, their bare-skin arm swapped for arm(): any skin-coloured limb that starts at the shoulder."""
    def out(c):
        line, circle, skip = c.line, c.circle, []

        def new(pts, col, width):
            at_shoulder = abs(pts[0][0] - SHOULDER[0]) < 0.025 and abs(pts[0][1] - SHOULDER[1]) < 0.025
            if at_shoulder and col == SKIN and width >= 0.05:
                (sx, sy), (hx, hy) = pts[0], pts[-1]
                d = math.dist(pts[0], pts[-1])
                if d > 0.24:  # the reach was too long
                    skip.append((hx, hy))
                    hx, hy = sx + (hx - sx) * 0.20 / d, sy + (hy - sy) * 0.20 / d
                arm(c, [(sx, sy), (hx, hy)], 0.065, line=line)
                skip.append(1)
            elif at_shoulder and skip and col == w.sleeve(CLOTH):
                pass  # the old sleeve
            else:
                line(pts, col, width)
        def dot(cx, cy, rad, col):
            if (cx, cy) not in skip:  # the hand of a reach that was shortened
                circle(cx, cy, rad, col)
        c.line, c.circle = new, dot
        try:
            draw(c)
        finally:
            c.line, c.circle = line, circle
    return out


def walk():
    out = []
    for stride, bob, swing in ((0.08, 1, -0.45), (0.0, 0, 0.0), (-0.08, 1, 0.55), (0.0, 0, 0.0)):
        w.STRIDE[0] = stride
        body = body_only(bob)
        out.append(anim.render48(lambda c: (body(c), rest_arm(c, bob / anim.F, swing))))
    w.STRIDE[0] = 0.0
    return out


# ---------------------------------------------------------------- front view (the 32 px portrait)

HANDS = {"sword": (0.78, 0.76), "axe": (0.80, 0.70), "spear": (0.80, 0.66), "staff": (0.80, 0.66), "blade": (0.80, 0.77),
         "bow": (0.88, 0.60), "none": (0.735, 0.735)}


def front_legs_body(c, cloth, legs):
    o = w.current()
    if o in ("adventurer", "hooded", "ranger", "bandit"):
        if o == "ranger":
            c.poly([(0.32, 0.48), (0.68, 0.48), (0.78, 0.86), (0.22, 0.86)], shade(cloth, 0.6))
        for x, k in ((0.375, 1.0), (0.53, 0.8)):
            c.rect(x, 0.72, x + 0.095, 0.90, shade(legs, k))
            c.rect(x, 0.85, x + 0.095, 0.93, shade(legs, 0.55))
        c.poly([(0.34, 0.76), (0.37, 0.64), (0.35, 0.48), (0.65, 0.48), (0.63, 0.64), (0.66, 0.76)], cloth)
        c.poly([(0.50, 0.48), (0.65, 0.48), (0.63, 0.64), (0.66, 0.76), (0.50, 0.76)], shade(cloth, 0.75))
        c.rect(0.36, 0.635, 0.64, 0.67, LEATHER)
        c.rect(0.47, 0.635, 0.53, 0.67, w.GOLD)
    else:
        OLD["front_legs_body"](c, cloth, legs)
    if w.WEAPON[0] != "sword":  # else it is behind the shield
        arm(c, [(0.335, 0.535), (0.275, 0.64), (0.265, 0.735)], 0.095)
    if w.WEAPON[0] == "none":
        arm(c, [(0.665, 0.535), (0.725, 0.64), (0.735, 0.735)], 0.095)
    return True


def front_weapon(c, sword):
    OLD["front_weapon"](c, sword)
    k = w.WEAPON[0]
    if k != "none":
        hx, hy = HANDS[k]
        arm(c, [(0.665, 0.535), (0.72, 0.65), (hx, hy)], 0.095)


NEW = {"side_legs": side_legs, "side_body": side_body, "front_legs_body": front_legs_body, "front_weapon": front_weapon}
OLD = {k: getattr(w, k) for k in NEW}
OLD["look_pose"] = anim.look_pose


def use(new):
    for k in NEW:
        setattr(w, k, NEW[k] if new else OLD[k])


def portrait(weapon):
    w.WEAPON[0] = weapon
    im = render(artgen.SUBJECTS["player"][1], STYLES["pixel"])
    w.WEAPON[0] = "sword"
    return im


def verb(name, i, new):
    d = anim.player_pose(anim.VERB_POSES[name][i], 0, "player", None, name)
    return anim.render48(hooked(d) if new else d)


# ---------------------------------------------------------------- sheets

BG, INK = hexc("#3a3f4a"), (235, 228, 210, 255)


def label(d, xy, text, size=16, anchor="lm"):
    d.text(xy, text, fill=INK, font=font(size, True), anchor=anchor)


def grid(rows, cols, cell, scale, out):
    """rows: (label, [images])."""
    left, top = 150, 34
    img = Image.new("RGBA", (left + len(cols) * cell[0], top + len(rows) * cell[1]), BG)
    d = ImageDraw.Draw(img)
    for i, t in enumerate(cols):
        label(d, (left + i * cell[0] + cell[0] // 2, 18), t, 14, "mm")
    for r, (t, ims) in enumerate(rows):
        y = top + r * cell[1]
        if r % 2:
            d.rectangle([0, y, img.width, y + cell[1] - 1], fill=hexc("#454b58"))
        label(d, (10, y + cell[1] // 2), t)
        for i, im in enumerate(ims):
            im = im.resize((im.width * scale(im), im.height * scale(im)), Image.NEAREST)
            tmp = Image.new("RGBA", cell)
            tmp.alpha_composite(im, ((cell[0] - im.width) // 2 if im.width <= cell[0] else 0, max(0, cell[1] - im.height - 4)))
            img.alpha_composite(tmp, (left + i * cell[0], y))
    img.save(os.path.join(HERE, out))


def crop(im):
    return im.crop((0, 8, 32, 48))  # the figure in a 48 px frame


def main():
    got = {}
    for new in (False, True):
        use(new)
        lp = look_pose if new else OLD["look_pose"]
        for o in w.IDS:
            w.CURRENT[0] = o
            got[new, o, "none"] = portrait("none")
            got[new, o, "sword"] = portrait("sword")
            got[new, o, "side"] = anim.render48(lp("none", 0))
            got[new, o, "walk"] = walk() if new else anim.walk_clips()["player_walk"]
        for o in ("adventurer", "knight"):
            w.CURRENT[0] = o
            for k in w.WEAPONS:
                got[new, o, "f_" + k] = portrait(k)
                got[new, o, "s_" + k] = anim.render48(lp(k, 0))
        w.CURRENT[0] = "adventurer"
        for v in VERBS:
            got[new, v] = verb(v[0], v[1], new)
    use(False)
    side = lambda f: crop(f)  # noqa: E731
    grid([("%s\n%s" % (t, n), [f(got[new, o, k]) for o in w.IDS])
          for t, k, f in (("Portrait", "none", lambda i: i), ("Preview", "side", side), ("Sword", "sword", lambda i: i))
          for n, new in (("now", False), ("new", True))], [o.capitalize() for o in w.IDS], (138, 168), lambda i: 4, "outfits.png")
    grid([("%s\n%s" % (t, n), [got[new, "adventurer", k + x] for x in w.WEAPONS])
          for t, k in (("Portrait", "f_"), ("Preview", "s_"))
          for n, new in (("now", False), ("new", True))], [x.capitalize() for x in w.WEAPONS], (200, 200), lambda i: 4, "weapons.png")
    grid([(n, [got[new, v] for v in VERBS]) for n, new in (("now", False), ("new", True))],
         [v[0].capitalize() for v in VERBS], (200, 200), lambda i: 4, "working.png")
    frames = []
    show = ("adventurer", "robe", "knight", "pirate", "ranger", "circuit")
    for i in range(4):
        im = Image.new("RGBA", (90 + 170 * len(show), 400), BG)
        d = ImageDraw.Draw(im)
        for r, new in enumerate((False, True)):
            label(d, (14, 100 + r * 200), "new" if new else "now", 20)
            for x, o in enumerate(show):
                f = got[new, o, "walk"][i]
                im.alpha_composite(crop(f).resize((160, 200), Image.NEAREST), (80 + x * 170, r * 200 - 6 if r else 0))
        frames.append(im.convert("RGB"))
    frames[0].save(os.path.join(HERE, "walk.gif"), save_all=True, append_images=frames[1:], duration=170, loop=0)


VERBS = [("chop", 0), ("chop", 3), ("mine", 4), ("smith", 5), ("harvest", 0), ("steal", 0), ("steal", 5), ("tend", 5)]
if __name__ == "__main__":
    main()
