"""Shared joints and gear for the creatures."""
import math

from .clay import lerp, polar, ramp

STEEL = ramp("#2a2c3a", "#4d5264", "#7f8798", "#b4bcc8", "#eef2f4")
RUST = ramp("#2c1d1e", "#4f3631", "#7d5a48", "#a98467", "#d6bd98")
WOOD = ramp("#2a1812", "#4a2c1c", "#6f4628", "#966438", "#c08e54")
BONE = ramp("#4a3a3c", "#857061", "#bfa988", "#e4d5b2", "#fbf4dc")
GOLD = ramp("#4f2f16", "#8a5a20", "#c98f30", "#ecc256", "#fff0a8")
LEATHER = ramp("#24161a", "#422822", "#65402c", "#8d5f3c", "#b98a58")
CLOTH = ramp("#1f1a26", "#352c3a", "#504450", "#6f616a", "#988a8c")


def lerp2(a, b, t):
    return lerp(a[0], b[0], t), lerp(a[1], b[1], t)


def turn(at, deg, pts):
    """Points given along (u) and across (v) a direction, from `at`."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(at[0] + u * ca - v * sa, at[1] + u * sa + v * ca) for u, v in pts]


def reach(x, y, a1, l1, a2, l2):
    e = polar(x, y, a1, l1)
    return e, polar(e[0], e[1], a2, l2)


def arm(c, at, joint, l1, l2, r, col, hand=None, fist=None, **k):
    """Shoulder, elbow, wrist: r = their radii. joint: (upper, lower) angles. Returns where the hand is."""
    e, h = reach(at[0], at[1], joint[0], l1, joint[1], l2)
    c.limb([(at[0], at[1], r[0]), (e[0], e[1], r[1]), (h[0], h[1], r[2])], col, **k)
    if fist:
        c.ball(h[0], h[1], fist, col=hand or col, **k)
    return h


def leg(c, hip, foot, r, col, boot=None, knee=1.5, sole=4.5, high=2.0, **k):
    """Hip to foot, the knee bent forward (left); the foot points left."""
    kx, ky = (hip[0] + foot[0]) / 2 - knee, (hip[1] + foot[1]) / 2 + .5
    c.limb([(hip[0], hip[1], r[0]), (kx, ky, r[1]), (foot[0], foot[1] + high, r[2])], col, **k)
    c.limb([(foot[0] + r[2] * .4, foot[1] + high, high), (foot[0] - sole, foot[1] + high * .8, high * .8)], boot or col, **k)


def sword(c, h, deg, long, wide, col=STEEL, grip=LEATHER, guard=GOLD, curve=0.0, lift=1, **k):
    n = 6
    front = [(lerp(2, long, i / n), wide / 2 + curve * math.sin(i / n * math.pi)) for i in range(n)]
    back = [(lerp(2, long, i / n), -wide / 2 + curve * math.sin(i / n * math.pi)) for i in range(n)]
    c.limb([turn(h, deg, [(-3.5, 0)])[0] + (1.1,), turn(h, deg, [(2, 0)])[0] + (1.1,)], grip)
    c.plate(turn(h, deg, front + [(long + wide * .6, 0)] + back[::-1]), col, bevel=.8, lift=lift, **k)
    c.carve(turn(h, deg, [(4, -.4), (long - 2, curve * .3 - .4)]), 1)
    if guard:
        c.limb([p + (1.2,) for p in turn(h, deg, [(2, -wide * .8 - .6), (2, wide * .8 + .6)])], guard)


def swoosh(c, at, r, a0, a1, col="#fff3cf", width=3, spread=1.0):
    """The bright arc a blow leaves in the air."""
    n = int(abs(a1 - a0) / .7)
    for i in range(n):
        t = i / n
        a = math.radians(lerp(a0, a1, t))
        for w in range(max(1, int(width * t * 1.6 + .6))):
            x, y = c.at((at[0] + math.cos(a) * (r - w) * spread, at[1] + math.sin(a) * (r - w)))
            c.spark(x, y, col, (.25 + .75 * t) * (1 - .22 * w))


def dust(c, x, y=1, n=5, col="#b9a78c", size=3.0, wide=14, a=.5):
    for i in range(n):
        u = (i + .5) / n * 2 - 1
        c.smoke(x + u * wide, y + 1 + (1 - u * u) * size, size * (.6 + .5 * (i % 2)), col, a, front=True)


def wing(c, s, up, fore, fingers, attach, bone_col, skin, l1=14, l2=16, r=2.4, sag=.24, claw=True, far=False, tex=.18):
    """A bat's wing: shoulder, elbow, wrist, then (angle, length) fingers with the skin hung between them, back to attach."""
    e, w = reach(s[0], s[1], up, l1, fore, l2)
    tips = [polar(w[0], w[1], d, l) for d, l in fingers]
    edge = [s, e, w]
    ring = tips + [attach]
    for a, b in zip(ring, ring[1:]):
        edge.append(a)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        for t in (.3, .5, .7):
            k = sag * (1 - abs(t - .5) * 2.2)
            px, py = lerp(a[0], b[0], t), lerp(a[1], b[1], t)
            edge.append((lerp(px, w[0], k), lerp(py, w[1], k)))
    edge.append(attach)
    k = dict(lift=-1) if far else {}
    c.plate(edge, skin, bevel=2.6, face=(-.1, -.05), tex=tex, cell=3, **k)
    for i, t in enumerate(tips):
        m = (lerp(w[0], t[0], .5), lerp(w[1], t[1], .5) + .8)
        c.limb([w + (r * .62,), m + (r * .5,), t + (.5,)], bone_col, edge=1, **k)
    c.limb([s + (r * 1.35,), e + (r,), w + (r * .8,)], bone_col, **k)
    if claw:
        c.limb([w + (r * .6,), polar(w[0], w[1], fore + 28, 4.6) + (.5,)], BONE, **k)
    return w, tips


def spikes(c, pts, col, long=4, wide=1.6, lean=20, **k):
    """A row of spines standing on a curve of (x, y) points."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        l = long * (.75 + .5 * (i % 2))
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        n = d + 90 - lean if b[0] > a[0] else d - 90 - lean
        c.plate([polar(m[0], m[1], d, wide), polar(m[0], m[1], n, l), polar(m[0], m[1], d + 180, wide)], col, bevel=.6, **k)


def talon(c, x, y, col, n=3, long=5, claw=BONE, **k):
    """A foot on the ground, toes forward (left)."""
    for i in range(n):
        d = 196 - i * 14 if i < n - 1 else 5
        t = polar(x, y + 1.6, d if i < n - 1 else -10, long * (1 if i < n - 1 else .6))
        c.limb([(x, y + 1.8, 1.9), (t[0], max(y + 1.2, t[1]), 1.3)], col, **k)
        c.limb([(t[0], max(y + 1.1, t[1]), .9), (t[0] - (1.8 if i < n - 1 else -1.4), y + .7, .5)], claw, edge=0)


def scales(c, spots, by=1):
    """Little carved u's."""
    for x, y in spots:
        c.carve([(x - 1, y + .5), (x, y - .4), (x + 1, y + .5)], by)


def block(c, a, b, w0, w1, col, over=1.0, **k):
    """A hewn stone from a to b, w0 and w1 wide at the ends."""
    d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    l = math.hypot(b[0] - a[0], b[1] - a[1])
    c.plate(turn(a, d, [(-over, w0 * .8), (l * .2, w0), (l * .8, w1), (l + over, w1 * .75), (l + over, -w1 * .8), (l * .75, -w1), (l * .15, -w0), (-over, -w0 * .7)]),
            col, **dict(dict(bevel=2.4, tex=.28, cell=3), **k))


def crystal(c, x, y, deg, long, wide, col, lit=False):
    pts = turn((x, y), deg, [(0, wide), (long * .7, wide * .8), (long, 0), (long * .7, -wide * .8), (0, -wide)])
    c.plate(pts, col, bevel=.8, tones=(-.5, -.1, .4, .85))
    m = turn((x, y), deg, [(1, wide * .3), (long * .85, wide * .1)])
    c.line(m, col[4], lit=lit)
