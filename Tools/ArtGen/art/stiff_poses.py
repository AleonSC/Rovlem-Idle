"""Work-scene poses for Fishing ("fish"), Sailing's crew jobs ("sail"), Cooking ("cook") and Devotion ("pray"): the stiff
swings get real motion (anim.py player_clips; mockups/stiff-anims). Same 7-frame contract as every worker verb: 0-4 run with the action's
progress, 5 lands on completion, 6 recovers. Positions are lane px (the 48x48 worker frame sits at X0).
- fish: wait with the rod low and the line sagging, a nibble dips the tip, the bite bends the rod, a yank up, slack.
- sail: hand over hand up the halyard (the rope runs block - hands - the coil at the feet), a heave, tie off low.
- cook: the pan slides on the hob, sizzling, is lifted, tossed (the food flips up out of it) and caught.
- pray: the censer swings on its chain in widening arcs with a trail of smoke, a big swing at the pyre, a bow (the
  worker is drawn in front of the pyre, WorkScene.WorkerInFront).
Idle: frame 0 with nothing flying; the fishing rod is held up with its float reeled in under the tip (the spot's
"rest" clip has no float). The reel, the censer and the line's float are the tool tier where they have metal."""
import math

from PIL import ImageDraw

from artgen import hexc, shade
from art import wardrobe

VERBS = ["fish", "sail", "cook", "pray"]
X0 = 8
WOOD, LINE, ROPE = hexc("#7a5130"), (225, 225, 215, 220), hexc("#d9c79a")
IRON, FOOD, SMOKE = hexc("#3f434b"), hexc("#e8946a"), (205, 200, 195)
SHOULDER = (X0 + 0.36 * 48, 0.60 * 48)

# fish: (rod angle deg, bend px, line: "sag" / "taut" / "up", bob)
FLOAT = (55, 31)
FISH = [(40, 0, "sag", 0), (44, 0, "sag", 0), (42, 0, "sag", 0), (34, 1, "taut", 1), (28, 3, "taut", 1),
        (80, 4, "up", 0), (58, 0, "sag", 0)]
ROD = 22  # rod length px
CATCH = (53, 22)
IDLE_ROD = 6  # the idle rod: the recover frame's angle  # where the leaping catch hangs on the line (the spot's hit clip)

# sail: (near hand, far hand, bob, coil size)
BLOCK, COIL = (53, 8), (18, 44)
SAIL = [((34, 18), (31, 27), 0, 0), ((32, 27), (34, 17), 1, 1), ((34, 17), (32, 27), 1, 1), ((32, 27), (34, 17), 1, 2),
        ((34, 16), (33, 19), 0, 2), ((31, 30), (33, 31), 1, 3), ((30, 34), (28, 35), 1, 3)]

# cook: (pan centre x, lift px, food: dy above the pan (0 in it), sizzle)
COOK = [(44, 0, 0, 0), (46, 0, 0, 1), (42, 0, 0, 1), (46, 0, 0, 1), (44, 3, 0, 0), (45, 5, 11, 0), (44, 1, 0, 2)]
HOB = 25  # the pan's base on the range top

# pray: (hand, censer swing deg (0 hangs down, + forward), smoke trail, bob)
PRAY = [((33, 27), 10, 0, 0), ((34, 25), 45, 1, 0), ((33, 26), -20, 1, 0), ((35, 24), 65, 2, 0),
        ((33, 26), -30, 2, 0), ((38, 20), 100, 3, 1), ((32, 30), 5, 1, 1)]
CHAIN = 9


def _n(p):
    return ((p[0] - X0) / 48.0, p[1] / 48.0)


def _rod_tip(i):
    deg, bend, _, bob = FISH[i]
    a = math.radians(deg)
    sx, sy = SHOULDER[0], SHOULDER[1] + bob
    h = (sx + math.cos(a) * 7, sy - math.sin(a) * 7)
    t = (h[0] + math.cos(a) * ROD, h[1] - math.sin(a) * ROD)
    if bend:  # the tip pulled towards the fish
        goal = CATCH if FISH[i][2] == "up" else FLOAT
        dx, dy = goal[0] - t[0], goal[1] - t[1]
        n = math.hypot(dx, dy) or 1
        t = (t[0] + dx / n * bend * 1.5, t[1] + dy / n * bend * 1.5)
    return h, t, a


def _censer(i):
    h, sw, _, _ = PRAY[i]
    a = math.radians(sw)
    return (h[0] + math.sin(a) * CHAIN, h[1] + math.cos(a) * CHAIN)


def pose(verb, i, body, look, steel, bob=0, idle=False):
    skin, cloth = hexc(look["skin"]), wardrobe.sleeve(hexc(look["cloth"]))
    if idle:
        i = IDLE_ROD if verb == "fish" else 0

    def arm(c, h, far=False):
        sx, sy = _n((SHOULDER[0], SHOULDER[1] + bob))
        hx, hy = _n(h)
        s, sl = (shade(skin, 0.8), shade(cloth, 0.8)) if far else (skin, cloth)
        c.line([(sx, sy), (hx, hy)], s, 0.06)
        c.line([(sx, sy), (sx + (hx - sx) * 0.45, sy + (hy - sy) * 0.45)], sl, 0.07)

    def hand(c, h, far=False):
        x, y = _n(h)
        c.circle(x, y, 0.03, shade(skin, 0.8) if far else skin)

    def seg(c, pts, col, w):
        c.line([_n(p) for p in pts], col, w)

    def draw(c):
        if verb == "fish":
            h, t, a = _rod_tip(i)
            bend = FISH[i][1]
            mid = (h[0] + math.cos(a) * ROD * 0.55, h[1] - math.sin(a) * ROD * 0.55)  # the rod bows from here
            body(c)
            seg(c, [(h[0] - math.cos(a) * 4, h[1] + math.sin(a) * 4), h, mid, t], WOOD, 0.03)
            seg(c, [(h[0] + math.cos(a) * 3, h[1] - math.sin(a) * 3), (h[0] + math.cos(a) * 5, h[1] - math.sin(a) * 5)], steel, 0.04)
            arm(c, h)
            hand(c, h)
        elif verb == "sail":
            near, far, _, _ = SAIL[i]
            arm(c, far, True)
            body(c)
            cx, cy = _n((X0 + 0.24 * 48, 0.75 * 48 + bob))  # the tier's compass at the belt
            c.circle(cx, cy, 0.035, shade(steel, 0.7))
            c.circle(cx, cy, 0.022, steel)
            arm(c, near)
            hand(c, far, True)
            hand(c, near)
        elif verb == "cook":
            x, lift, _, _ = COOK[i]
            pan = (x, HOB - lift)
            h = (pan[0] - 9, pan[1] + 2)
            body(c)
            seg(c, [h, (pan[0] - 4, pan[1])], hexc("#2c2f35"), 0.035)
            arm(c, h)
            hand(c, h)
        else:  # pray
            h = PRAY[i][0]
            body(c)
            arm(c, h)
            hand(c, h)
    return draw


def bob(verb, i):
    """The body's dip (px) in frame i."""
    if verb == "fish":
        return FISH[i][3]
    if verb == "sail":
        return SAIL[i][2]
    if verb == "pray":
        return PRAY[i][3]
    return 1 if i in (1, 3, 5) else 0  # cook: a little push with each slide


def fx(img, verb, i, idle=False, steel=(140, 138, 134, 255)):
    """The line, the rope, the pan and the food, the censer and its smoke: drawn on the rendered worker frame."""
    d = ImageDraw.Draw(img)

    def P(p):
        return (p[0] - X0, p[1])

    if verb == "fish" and idle:  # reeled in: the float hangs just under the tip
        _, t, _ = _rod_tip(IDLE_ROD)
        d.line([P(t), P((t[0], t[1] + 4))], fill=LINE)
        d.ellipse([P((t[0] - 1, t[1] + 4)), P((t[0] + 1, t[1] + 6))], fill=hexc("#e04a3a"))
        return img
    if idle:
        i = 0
    if verb == "fish":
        _, t, _ = _rod_tip(i)
        kind = FISH[i][2]
        if kind == "up":  # the catch leaps on the line (the spot's hit clip)
            d.line([P(t), P(CATCH)], fill=LINE)
        else:
            sag = 5 if kind == "sag" else 0
            pts = []
            for k in range(9):
                u = k / 8.0
                x = t[0] + (FLOAT[0] - t[0]) * u
                y = t[1] + (FLOAT[1] - t[1]) * u + sag * 4 * u * (1 - u)
                pts.append(P((x, y)))
            d.line(pts, fill=LINE)
    elif verb == "sail":
        near, far, _, coil = SAIL[i]
        top, low = (near, far) if near[1] < far[1] else (far, near)
        d.line([P(BLOCK), P(top)], fill=ROPE)
        d.line([P(top), P(low)], fill=ROPE)
        d.line([P(low), P((low[0] - 3, low[1] + 8)), P((COIL[0] + 4, COIL[1] - 1))], fill=shade(ROPE, 0.8))
        for k in range(coil + 1):  # the hauled rope piling up in a coil
            d.ellipse([P((COIL[0] - 2 - k, COIL[1] - 2 - k * 0.5)), P((COIL[0] + 3 + k, COIL[1]))], outline=shade(ROPE, 0.85 + 0.1 * k))
    elif verb == "cook":
        x, lift, food, sizzle = COOK[i]
        y = HOB - lift
        d.ellipse([P((x - 5, y - 2)), P((x + 5, y + 1))], fill=(20, 14, 10, 255))
        d.ellipse([P((x - 4, y - 2)), P((x + 4, y))], fill=IRON)
        fy = y - 2 - food
        d.ellipse([P((x - 2, fy - 1)), P((x + 2, fy + 1))], fill=FOOD)
        if food:  # flipped: the browned side up, a few drops flung off
            d.line([P((x - 1, fy - 1)), P((x + 1, fy - 1))], fill=shade(FOOD, 0.7))
            d.point([P((x - 3, fy + 3)), P((x + 3, fy + 2))], fill=(255, 230, 160, 220))
        for k in range(sizzle):
            d.point([P((x - 3 + k * 4, y - 4 - k)), P((x - 1 + k * 3, y - 6))], fill=(240, 240, 235, 170))
    else:  # pray
        h, sw, trail, _ = PRAY[i]
        cx, cy = _censer(i)
        d.line([P(h), P((cx, cy - 1))], fill=shade(steel, 0.8))
        d.ellipse([P((cx - 2, cy - 1)), P((cx + 2, cy + 2))], fill=shade(steel, 0.7))
        d.rectangle([P((cx - 2, cy - 1)), P((cx + 2, cy))], fill=steel)
        d.point(P((cx, cy - 2)), fill=steel)
        for k in range(trail):  # smoke left behind along the arc, fading and rising
            a = math.radians(sw - (k + 1) * 25 * (1 if sw >= 0 else -1))
            sx, sy = h[0] + math.sin(a) * CHAIN, h[1] + math.cos(a) * CHAIN - 2 - k * 2
            r = 1 + (k > 0)
            d.ellipse([P((sx - r, sy - r)), P((sx + r, sy + r))], fill=SMOKE + (200 - k * 45,))
    return img
