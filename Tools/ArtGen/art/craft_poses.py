"""Work-scene poses for Crafting ("carve"), Fletching ("fletch"), Inscription ("inscribe") and Herblore ("brew")
(anim.py player_clips; mockups/craft-anims). The tool touches the work: the worker stands in front of the station
(WorkScene.WorkerInFront) and the body dips on each stroke. Same 7 frames as every worker verb: frames 0-4 run with
the action's progress, 5 lands on completion, 6 recovers. Idle: frame 0, nothing flying.
- carve: knife strokes along the piece on the bench, a curl of wood off each stroke, shavings piling up, a firm cut.
- fletch: shave a stave held upright, press a feather on (a glint), then sight along the arrow at the eye.
- inscribe: dip the quill in the ink pot (desk_frame's near end), write across the tablet (the stroke stays), flourish.
- brew: the paddle stirs inside the cauldron (a swirl on the brew), the other hand drops a herb in, a splash.
- cast (Arcana): the wand is raised over the rune circle with the other hand open, then swept down onto it; sparks
  gather at the tip and burst as the spell lands.
Positions are scene px of the 48x48 worker frame's lane (the frame sits at X0; the target at X0 + TREE_OFFSET).
The knife, the quill's nib and the paddle's band are the tool tier."""
import math

from PIL import ImageDraw

from artgen import hexc, shade
from art import wardrobe

VERBS = ["carve", "fletch", "inscribe", "brew", "cast"]
X0 = 8  # the worker frame's x in the lane (mockups/craft-anims): every position below is lane px
WOOD, CURL, CURL2 = hexc("#7a5130"), hexc("#f4e2b8"), hexc("#d9b77c")
QUILL, INK, HERB = hexc("#efe8da"), hexc("#1c2340"), hexc("#5fa84a")
GLINT, FOAM = hexc("#fff3b0"), (255, 255, 255, 200)

# carve: (hand, knife tip, bob, curl flying or None, shavings on the bench)
CARVE = [((36, 29), (41, 30), 0, None, 0),
         ((39, 30), (45, 31), 1, (45, 28), 0),
         ((36, 28), (41, 28), 0, (43, 31), 1),
         ((39, 30), (45, 31), 1, (46, 28), 1),
         ((36, 23), (40, 19), 0, (43, 31), 2),
         ((39, 31), (44, 33), 1, None, 2),
         ((36, 27), (41, 26), 0, None, 2)]
CARVE_HOLD = (35, 32)  # the far hand steadies the piece

# fletch: (hand, bob, what: a curl (x, y), "feather", "press" or "sight")
STAVE = ((35, 33), (40, 17))
FLETCH_HOLD = (36, 29)
FLETCH = [((40, 19), 0, None),
          ((39, 23), 1, (41, 22)),
          ((37, 28), 1, (40, 28)),
          ((40, 19), 0, (42, 31)),
          ((31, 31), 0, "feather"),
          ((39, 20), 1, "press"),
          ((36, 22), 0, "sight")]

# inscribe: (hand, nib, bob, how much of the stroke is written)
INKPOT = (36, 30)
INSCRIBE = [((33, 26), (37, 30), 0, 0),
            ((34, 21), (38, 24), 0, 0),
            ((39, 25), (42, 28), 1, 1),
            ((41, 24), (45, 27), 1, 2),
            ((40, 26), (44, 30), 1, 3),
            ((43, 19), (48, 16), 0, 3),
            ((35, 23), (38, 22), 0, 3)]
INSCRIBE_HOLD = (40, 33)  # the far hand holds the tablet
STROKE = [(42, 28), (45, 27), (44, 30)]

# brew: the paddle's tip in the brew (offset from POT, bob), or "herb" (lifted over the pot) / "splash" (dropped in)
POT = (47, 26)
STIR = [(-4, 0, 0), (0, 1, 1), (4, 0, 0), (0, -1, 1), "herb", "splash", (-3, 0, 0)]

# cast: (wand hand, open hand, bob, sparks at the tip: 0 none, 1 a few, 2 the burst)
CAST = [((36, 30), (33, 31), 0, 0),
        ((37, 25), (33, 27), 0, 0),
        ((38, 20), (34, 23), 0, 1),
        ((39, 15), (35, 19), 0, 1),
        ((44, 21), (36, 22), 1, 1),
        ((46, 25), (37, 24), 1, 2),
        ((39, 26), (34, 28), 0, 0)]
WAND_TIP = (4, -4)
SPARK, SPARK2 = hexc("#d6c4ff"), hexc("#fff3c8")


def _n(p):
    return ((p[0] - X0) / 48.0, p[1] / 48.0)


def pose(verb, i, body, look, steel, bob=0, idle=False):
    """Frame i's drawing (for anim.render48). body: the worker without the arm, already at bob px (anim.player_pose
    arm=False). The far arm is drawn behind the body, the near arm and the tool over it."""
    skin, cloth = hexc(look["skin"]), wardrobe.sleeve(hexc(look["cloth"]))
    if idle:
        i = 0

    def arm(c, h, far=False):
        sx, sy = _n((X0 + 0.36 * 48, 0.60 * 48 + bob))
        hx, hy = _n(h)
        s, sl = (shade(skin, 0.8), shade(cloth, 0.8)) if far else (skin, cloth)
        c.line([(sx, sy), (hx, hy)], s, 0.06)
        c.line([(sx, sy), (sx + (hx - sx) * 0.45, sy + (hy - sy) * 0.45)], sl, 0.07)

    def hand(c, h, far=False):
        x, y = _n(h)
        c.circle(x, y, 0.03, shade(skin, 0.8) if far else skin)

    def seg(c, a, b, col, w):
        c.line([_n(a), _n(b)], col, w)

    def knife(c, h, t):
        dx, dy = t[0] - h[0], t[1] - h[1]
        n = math.hypot(dx, dy) or 1
        seg(c, (h[0] - dx / n * 2, h[1] - dy / n * 2), h, WOOD, 0.045)
        seg(c, h, t, steel, 0.035)
        seg(c, h, t, shade(steel, 1.4), 0.012)

    def quill(c, h, t):
        dx, dy = t[0] - h[0], t[1] - h[1]
        n = math.hypot(dx, dy) or 1
        back = (h[0] - dx / n * 3.5, h[1] - dy / n * 3.5)
        seg(c, back, h, QUILL, 0.04)
        seg(c, back, t, QUILL, 0.025)
        seg(c, (t[0] - dx / n * 1.5, t[1] - dy / n * 1.5), t, steel, 0.03)

    def paddle(c, tip):
        hx, hy = tip[0] - 6, tip[1] - 8
        seg(c, (hx - 1, hy - 1.3), tip, WOOD, 0.04)
        seg(c, (hx + 2, hy + 2.7), (hx + 3, hy + 4), steel, 0.06)
        return hx, hy

    def draw(c):
        if verb == "carve":
            h, t = CARVE[i][0], CARVE[i][1]
            arm(c, CARVE_HOLD, True)
            hand(c, CARVE_HOLD, True)
            body(c)
            arm(c, h)
            knife(c, h, t)
            hand(c, h)
        elif verb == "fletch":
            h, _, what = FLETCH[i]
            if what == "sight":  # both hands lift the arrow level at the eye
                arm(c, (29, 23), True)
                hand(c, (29, 23), True)
                body(c)
                arm(c, h)
                seg(c, (27, 23), (44, 21), WOOD, 0.03)
                seg(c, (43, 20), (46, 21), steel, 0.04)
                seg(c, (26, 22), (29, 24), QUILL, 0.05)
                hand(c, h)
                return
            arm(c, FLETCH_HOLD, True)
            body(c)
            seg(c, STAVE[0], STAVE[1], WOOD, 0.03)
            hand(c, FLETCH_HOLD, True)
            arm(c, h)
            if what == "feather":
                seg(c, h, (h[0] + 1, h[1] - 4), QUILL, 0.05)
            elif what == "press":
                seg(c, (39, 19), (40, 23), QUILL, 0.05)
            else:
                knife(c, h, (h[0] + 3, h[1] + 4))
            hand(c, h)
        elif verb == "inscribe":
            h, t = INSCRIBE[i][0], INSCRIBE[i][1]
            arm(c, INSCRIBE_HOLD, True)
            hand(c, INSCRIBE_HOLD, True)
            body(c)
            arm(c, h)
            quill(c, h, t)
            hand(c, h)
        elif verb == "cast":
            h, o = CAST[i][0], CAST[i][1]
            arm(c, o, True)
            hand(c, o, True)
            body(c)
            arm(c, h)
            tip = (h[0] + WAND_TIP[0], h[1] + WAND_TIP[1])
            seg(c, (h[0] - 1, h[1] + 1), tip, WOOD, 0.035)
            seg(c, (tip[0] - 1, tip[1] + 1), tip, steel, 0.045)
            hand(c, h)
        else:  # brew
            s = STIR[i]
            if isinstance(s, tuple):
                body(c)
                h = paddle(c, (POT[0] + s[0], POT[1] + s[1]))
                arm(c, h)
                hand(c, h)
                return
            herb = (45, 17) if s == "herb" else (47, 21)
            arm(c, herb, True)
            hand(c, herb, True)
            if s == "herb":
                seg(c, (herb[0], herb[1] + 1), (herb[0] + 2, herb[1] - 2), HERB, 0.05)
            body(c)
            h = paddle(c, (43, 25))  # resting on the rim
            arm(c, h)
            hand(c, h)
    return draw


def bob(verb, i):
    """The body's dip (px) in frame i: down on each stroke."""
    table = {"carve": [r[2] for r in CARVE], "fletch": [r[1] for r in FLETCH], "inscribe": [r[2] for r in INSCRIBE],
             "brew": [s[2] if isinstance(s, tuple) else (1 if s == "splash" else 0) for s in STIR], "cast": [r[2] for r in CAST]}
    return table[verb][i]


def fx(img, verb, i):
    """What flies off the work in frame i, drawn onto the rendered 48x48 worker frame: curls of wood, the shavings,
    the glint, the ink pot (desk_frame), the ink stroke, the swirl and the splash."""
    d = ImageDraw.Draw(img)

    def pt(pts, col):
        d.point([(x - X0, y) for x, y in pts], fill=col)

    def curl(x, y):
        pt([(x, y), (x + 1, y - 1)], CURL)
        pt([(x + 2, y)], CURL2)

    if verb == "carve":
        _, _, _, c, pile = CARVE[i]
        for k in range(pile):
            pt([(37 + k * 3, 31), (38 + k * 3, 31)], CURL2)
        if c:
            curl(*c)
    elif verb == "fletch":
        what = FLETCH[i][2]
        if isinstance(what, tuple):
            curl(*what)
        if what == "press":
            pt([(42, 18), (43, 17), (44, 18), (43, 19)], GLINT)
    elif verb == "inscribe":
        n = INSCRIBE[i][3]
        if n >= 2:
            d.line([(x - X0, y) for x, y in STROKE[:n]], fill=INK)
        elif n == 1:
            pt(STROKE[:1], INK)
        if i == 1:
            pt([(38, 27)], INK)  # a drop falls back into the pot
        if i == 5:
            pt([(49, 15), (50, 14), (47, 14)], (255, 255, 255, 255))
    elif verb == "cast":
        h, _, _, sp = CAST[i]
        tx, ty = h[0] + WAND_TIP[0] + 1, h[1] + WAND_TIP[1] - 1
        if sp == 1:
            pt([(tx, ty), (tx + 1, ty - 1)], SPARK)
        elif sp == 2:
            pt([(tx + dx, ty + dy) for dx, dy in ((-2, -2), (2, -2), (0, -3), (3, 0), (-3, 0), (0, 2))], SPARK)
            pt([(tx, ty)], SPARK2)
    elif verb == "brew":
        s = STIR[i]
        if isinstance(s, tuple):  # a swirl round the paddle
            a = (i * 90) % 360
            d.arc([POT[0] - 6 - X0, POT[1] - 2, POT[0] + 6 - X0, POT[1] + 2], a, a + 120, fill=FOAM)
        if s == "splash":
            pt([(POT[0] + dx, POT[1] + dy) for dx, dy in ((-3, -3), (0, -5), (3, -3), (-1, -2))], FOAM)
            pt([(47, 23)], HERB)
    return img
