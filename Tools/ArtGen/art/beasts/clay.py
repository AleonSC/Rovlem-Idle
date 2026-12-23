"""The enemies' drawing kit: solid parts (balls, limbs, plates) lit per pixel in a few flat tones, so a creature is posed by
its joints and stays clean pixel art at any angle.

Space: x to the right (an enemy faces left, towards you), y UP from the ground, both in pixels; the scene shows them at 2x.
A colour is a ramp of five tones, dark to light. Light falls from the top left."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, CX, GROUND = 264, 92, 180, 88  # the frame, and where (0, 0) sits in it
OUT = (24, 17, 14)
LIGHT = np.array([-0.56, 0.64, 0.53])  # y up
S = 3  # samples a side for each pixel's cover


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def ramp(*cols):
    """Five tones from five colours, or from one (light warmed, shade cooled)."""
    if len(cols) == 5:
        return [rgb(c) for c in cols]
    b = rgb(cols[0])
    return [mix(mix(b, (0, 0, 0), .62), (40, 24, 80), .22), mix(mix(b, (0, 0, 0), .36), (48, 32, 92), .18), b,
            mix(b, (255, 246, 214), .26), mix(b, (255, 248, 226), .56)]


def noise(seed, cell=3):
    """Blocky smooth noise in -1..1 over the frame."""
    r = np.random.RandomState(seed)
    g = r.rand(H // cell + 3, W // cell + 3)
    im = Image.fromarray((g * 255).astype("uint8")).resize(((W // cell + 3) * cell, (H // cell + 3) * cell), Image.BILINEAR)
    return np.asarray(im, float)[:H, :W] / 127.5 - 1


NOISE = {}


def lerp(a, b, t):
    return a + (b - a) * t


def polar(x, y, deg, d):
    """d from (x, y) towards deg (0 right, 90 up, 180 left)."""
    a = math.radians(deg)
    return x + math.cos(a) * d, y + math.sin(a) * d


GRID = np.meshgrid((np.arange(W * S) + .5) / S - CX, GROUND - (np.arange(H * S) + .5) / S)


class Clay:
    def __init__(self, seed=1, scale=1.0):
        self.rgb = np.zeros((H, W, 3), float)
        self.on = np.zeros((H, W), bool)
        self.level = np.zeros((H, W), int)
        self.ramps = [None]
        self.rid = np.zeros((H, W), int)
        self.glow = {}
        self.haze = []
        self.fx = []
        self.xf = None  # a whole-body move: (x, y) -> (x, y)
        self.turn = 0.0
        self.seed = seed
        self.dim = 0
        self.shadow = None
        self.scale = scale
        self.X, self.Y = GRID[0] / scale, GRID[1] / scale

    # ---- placing
    def at(self, p):
        return self.xf(p[0], p[1]) if self.xf else (p[0], p[1])

    def body(self, dx=0, dy=0, lean=0.0, sx=1.0, sy=1.0, pivot=(0, 0)):
        """Everything drawn next is squashed about the ground, turned `lean` degrees about pivot (+ = towards you) and moved."""
        a = math.radians(lean)
        ca, sa = math.cos(a), math.sin(a)

        def f(x, y):
            x, y = (x - pivot[0]) * sx, (y - pivot[1]) * sy
            return pivot[0] + x * ca - y * sa + dx, pivot[1] + x * sa + y * ca + dy
        self.xf, self.turn = f, lean

    # ---- parts
    def _cover(self, inside):
        h, w = inside.shape
        return inside.reshape(h // S, S, w // S, S).mean(axis=(1, 3)) >= .5

    def _mid(self, a):
        return a[S // 2::S, S // 2::S]

    def _window(self, x0, y0, x1, y1):
        """The pixels a part can cover, as slices of the frame and of its samples (only those are worked out)."""
        k = self.scale
        c0, c1 = max(0, int(x0 * k + CX) - 2), min(W, int(x1 * k + CX) + 3)
        r0, r1 = max(0, int(GROUND - y1 * k) - 2), min(H, int(GROUND - y0 * k) + 3)
        if c1 <= c0 or r1 <= r0:
            return None
        return (slice(r0, r1), slice(c0, c1)), (slice(r0 * S, r1 * S), slice(c0 * S, c1 * S))

    def _spread(self, box, m, n):
        """A window's mask and normals in the whole frame."""
        M, N = np.zeros((H, W), bool), np.zeros((H, W, 3))
        M[box], N[box] = m, n
        return M, N

    def ball(self, x, y, rx, ry=None, col=None, deg=0, **k):
        ry = ry or rx
        x, y = self.at((x, y))
        a = math.radians(deg + self.turn)
        ca, sa = math.cos(a), math.sin(a)
        big = max(rx, ry)
        win = self._window(x - big, y - big, x + big, y + big)
        if not win:
            return np.zeros((H, W), bool)
        X, Y = self.X[win[1]], self.Y[win[1]]
        u = ((X - x) * ca + (Y - y) * sa) / rx
        v = (-(X - x) * sa + (Y - y) * ca) / ry
        q = u * u + v * v
        m = self._cover(q <= 1)
        u, v = self._mid(u), self._mid(v)
        n = np.stack([u * ca - v * sa, u * sa + v * ca, np.sqrt(np.clip(1 - u * u - v * v, 0, 1))], -1)
        return self._lay(*self._spread(win[0], m, n), col, **k)

    def limb(self, pts, col, **k):
        """A tube through (x, y, radius) points."""
        pts = [self.at(p[:2]) + (p[2],) for p in pts]
        if len(pts) == 1:
            pts = pts * 2
        win = self._window(min(p[0] - p[2] for p in pts), min(p[1] - p[2] for p in pts), max(p[0] + p[2] for p in pts), max(p[1] + p[2] for p in pts))
        if not win:
            return np.zeros((H, W), bool)
        X, Y = self.X[win[1]], self.Y[win[1]]
        best = np.full(X.shape, 9.)
        nx, ny = np.zeros(X.shape), np.zeros(X.shape)
        for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-6), 0, 1)
            ex, ey = X - (x0 + dx * t), Y - (y0 + dy * t)
            r = np.maximum(r0 + (r1 - r0) * t, .35)
            q = np.sqrt(ex * ex + ey * ey) / r
            w = q < best
            best = np.where(w, q, best)
            nx, ny = np.where(w, ex / r, nx), np.where(w, ey / r, ny)
        m = self._cover(best <= 1)
        nx, ny = self._mid(nx), self._mid(ny)
        n = np.stack([nx, ny, np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))], -1)
        return self._lay(*self._spread(win[0], m, n), col, **k)

    def curve(self, pts, col, steps=8, **k):
        """A limb smoothed through its points."""
        out = []
        P = [pts[0]] + list(pts) + [pts[-1]]
        for i in range(1, len(P) - 2):
            for s in range(steps):
                t = s / steps
                out.append(tuple(.5 * (2 * P[i][q] + (P[i + 1][q] - P[i - 1][q]) * t + (2 * P[i - 1][q] - 5 * P[i][q] + 4 * P[i + 1][q] - P[i + 2][q]) * t * t
                                       + (3 * P[i][q] - P[i - 1][q] - 3 * P[i + 1][q] + P[i + 2][q]) * t ** 3) for q in range(3)))
        out.append(tuple(pts[-1]))
        return self.limb(out, col, **k)

    def _mask(self, pts):
        im = Image.new("L", (W * S, H * S), 0)
        ImageDraw.Draw(im).polygon([((x * self.scale + CX) * S, (GROUND - y * self.scale) * S) for x, y in map(self.at, pts)], fill=255)
        return im

    def plate(self, pts, col, bevel=2.0, face=(0, 0), **k):
        """A flat shape with rounded edges; face: which way its middle leans (x, y)."""
        im = self._mask(pts)
        m = self._cover(np.asarray(im) > 127)
        n = self._bevel(m, bevel, face)
        return self._lay(m, n, col, **k)

    def _bevel(self, m, bevel, face):
        bevel *= self.scale
        if bevel:
            b = np.asarray(Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(bevel)), float) / 255
            gy, gx = np.gradient(b)
            nx, ny = -gx * bevel * 2.6, gy * bevel * 2.6
        else:
            nx, ny = np.zeros((H, W)), np.zeros((H, W))
        nx, ny = nx + face[0], ny + face[1]
        l = np.sqrt(nx * nx + ny * ny + .5)
        return np.stack([nx / l, ny / l, np.sqrt(.5) / l], -1)

    def _lay(self, m, n, col, tex=0.0, cell=3, lift=0, clip=None, edge=1, seed=0, shine=0.0, tones=None):
        """tex: roughness; lift: tones up or down; clip: only over these pixels; edge: tones its contact shadow takes off."""
        if clip is not None:
            m = m & clip
        v = n[..., 0] * LIGHT[0] + n[..., 1] * LIGHT[1] + n[..., 2] * LIGHT[2]  # not a matrix product: that rounds differently per CPU
        if tex:
            key = (self.seed + seed, cell)
            if key not in NOISE:
                NOISE[key] = noise(*key)
            v = v + NOISE[key] * tex
        lv = np.digitize(v, tones or (-.28, .12, .56, .90 - shine))
        lv = np.clip(lv + lift - self.dim, 0, 4)
        if edge:
            near = np.zeros_like(m)
            near[1:] |= m[:-1]
            near[:, 1:] |= m[:, :-1]
            near[:, :-1] |= m[:, 1:]
            near &= self.on & ~m
            self._down(near, edge)
        self.ramps.append(col)
        r = len(self.ramps) - 1
        table = np.array(col, float)
        self.rgb[m] = table[lv[m]]
        self.level[m], self.rid[m] = lv[m], r
        self.on |= m
        for q in [q for q in self.glow if m[q]]:
            del self.glow[q]
        return m

    def _down(self, at, by):
        for y, x in zip(*np.nonzero(at)):
            r = self.rid[y, x]
            if r:
                self.level[y, x] = max(0, self.level[y, x] - by)
                self.rgb[y, x] = self.ramps[r][self.level[y, x]]
            else:
                self.rgb[y, x] *= .72

    # ---- details
    def dot(self, x, y, col, lit=False, over=True, raw=False):
        """One pixel; over: only on what is drawn."""
        if not raw:
            x, y = self.at((x, y))
        px, py = int(math.floor(x * self.scale + CX)), int(math.floor(GROUND - y * self.scale))
        if not (0 <= px < W and 0 <= py < H) or over and not self.on[py, px]:
            return
        c = rgb(col) if isinstance(col, str) else col
        self.rgb[py, px], self.rid[py, px] = c, 0
        self.on[py, px] = True
        self.glow.pop((py, px), None)
        if lit:
            self.glow[py, px] = c

    def dots(self, pts, col, **k):
        for x, y in pts:
            self.dot(x, y, col, **k)

    def line(self, pts, col, over=True, lit=False):
        pts = [self.at(p) for p in pts]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5))
            for i in range(n + 1):
                self.dot(lerp(x0, x1, i / n), lerp(y0, y1, i / n), col, lit, over, raw=True)

    def carve(self, pts, by=1):
        """A line one or more tones darker than what it crosses."""
        pts = [self.at(p) for p in pts]
        m = np.zeros((H, W), bool)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5))
            for i in range(n + 1):
                px, py = int(math.floor(lerp(x0, x1, i / n) * self.scale + CX)), int(math.floor(GROUND - lerp(y0, y1, i / n) * self.scale))
                if 0 <= px < W and 0 <= py < H:
                    m[py, px] = True
        self._down(m & self.on, by)

    def light(self, m, col, amount=.5):
        """Tints the pixels in the mask (a glow falling on the body)."""
        c = np.array(rgb(col), float)
        a = np.broadcast_to(np.asarray(amount, float), m.shape)[m][:, None]
        self.rgb[m] = 255 - (255 - self.rgb[m]) * (255 - c * a) / 255  # screened, so the body keeps its colour

    def shine(self, x, y, r, col, amount=.6):
        """A light at (x, y) falling on what is near it."""
        x, y = self.at((x, y))
        d = np.hypot(self._mid(self.X) - x, self._mid(self.Y) - y) / r
        k = np.clip(1 - d, 0, 1) * amount
        k = np.round(k * 5) / 5
        self.light(self.on & (k > 0), col, k)

    def spark(self, x, y, col, a=1.0, front=True):
        """A loose pixel in the air (no outline)."""
        self.fx.append((x * self.scale, y * self.scale, rgb(col) if isinstance(col, str) else col, a, front))

    def smoke(self, x, y, r, col, a=.5, front=False):
        self.haze.append((x * self.scale, y * self.scale, r * self.scale, rgb(col), a, front))

    # ---- done
    def finish(self, rim=None, rim_amount=.55, crop=None, outline=True, under=True, fx=True):
        """The frame as an image: the rim light down its right side, the outline, halos, loose sparks, the ground shadow.
        crop: (x, y up) of a 32x32 portrait's bottom left: outlined anew at its cut edges."""
        on, col = self.on.copy(), self.rgb.copy()
        if rim:
            lit = np.zeros_like(on)
            lit[:, :-1] |= on[:, :-1] & ~on[:, 1:]
            lit[1:, :-1] |= on[1:, :-1] & ~on[:-1, 1:] & ~on[1:, 1:]
            for q in self.glow:
                lit[q] = False
            col[lit] = col[lit] * (1 - rim_amount) + np.array(rgb(rim), float) * rim_amount
        w, h, ox, oy = W, H, 0, 0
        if crop:
            ox, oy = int(crop[0] + CX), int(GROUND - crop[1] - 30)
            w = h = 32
            on2, col2 = np.zeros((32, 32), bool), np.zeros((32, 32, 3))
            for y in range(30):
                for x in range(30):
                    if 0 <= oy + y < H and 0 <= ox + x < W and on[oy + y, ox + x]:
                        on2[y + 1, x + 1], col2[y + 1, x + 1] = True, col[oy + y, ox + x]
            on, col = on2, col2
            ox, oy = ox - 1, oy - 1
        a = np.zeros((h, w, 4), "uint8")
        a[on, :3], a[on, 3] = np.clip(col[on], 0, 255), 255
        if outline:
            grown = np.asarray(Image.fromarray((on * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3))) > 0
            edge = grown & ~on
            a[edge] = OUT + (255,)
        body = Image.fromarray(a, "RGBA")
        out = Image.new("RGBA", (w, h))
        px = out.load()
        if under and self.shadow and not crop:
            sx, sr = self.shadow[0] * self.scale, self.shadow[1] * self.scale
            for y in range(GROUND - 5, H):
                for x in range(w):
                    d = ((x - CX - sx) / sr) ** 2 + ((y - GROUND - .5) / 3.2) ** 2
                    if d < 1:
                        px[x, y] = (0, 0, 0, int(135 * (1 - d) ** .5))
        if fx:
            self._smoke(out, False, ox, oy)
            self._sparks(out, False, ox, oy)
        halo = {}
        for (gy, gx), c in self.glow.items():
            top = max(c)
            c = tuple(v * (v / top) ** 2.2 for v in c) if top else c  # a halo keeps the colour, not the white
            for i in range(-3, 4):
                for j in range(-3, 4):
                    q = (gx - ox + i, gy - oy + j)
                    if 0 <= q[0] < w and 0 <= q[1] < h and a[q[1], q[0], 3] == 0:
                        d = math.hypot(i, j)
                        al = 0 if d < .5 else 72 if d < 1.9 else 40 if d < 2.5 else 16 if d < 3.2 else 0
                        if halo.get(q, (0,))[0] < al:
                            halo[q] = (al, c)
        g = Image.new("RGBA", (w, h))
        gp = g.load()
        for q, (al, c) in halo.items():
            gp[q] = tuple(int(v) for v in c) + (al,)
        out.alpha_composite(g)
        out.alpha_composite(body)
        if fx:
            self._smoke(out, True, ox, oy)
            self._sparks(out, True, ox, oy)
        return out

    def _smoke(self, out, front, ox, oy):
        g = Image.new("RGBA", out.size)
        gp = g.load()
        for x, y, r, c, a, f in self.haze:
            if f != front:
                continue
            cx, cy = x + CX - ox, GROUND - y - oy
            for j in range(int(cy - r) - 1, int(cy + r) + 2):
                for i in range(int(cx - r) - 1, int(cx + r) + 2):
                    if 0 <= i < out.width and 0 <= j < out.height:
                        d = math.hypot(i + .5 - cx, j + .5 - cy) / r
                        if d < 1:
                            al = int(255 * a * (1 if d < .55 else .6 if d < .82 else .3))
                            if gp[i, j][3] < al:
                                gp[i, j] = c + (al,)
        out.alpha_composite(g)

    def _sparks(self, out, front, ox, oy):
        g = Image.new("RGBA", out.size)
        gp = g.load()
        for x, y, c, a, f in self.fx:
            i, j = int(math.floor(x + CX)) - ox, int(math.floor(GROUND - y)) - oy
            if f == front and 0 <= i < out.width and 0 <= j < out.height:
                gp[i, j] = tuple(c) + (int(255 * a),)
        out.alpha_composite(g)


# ---------------------------------------------------------------- the clips

class Pose(dict):
    __getattr__ = dict.__getitem__


def between(a, b, t):
    return {k: (tuple(lerp(p, q, t) for p, q in zip(a[k], b[k])) if isinstance(a[k], tuple) else lerp(a[k], b[k], t)) for k in a}


def ease(t):
    return t * t * (3 - 2 * t)


IDLE = 8  # frames in the idle loop


def poses(who):
    """The game's clips from a creature's key poses, as lists of poses (idle, attack 7, hit 3)."""
    rest = dict(who.rest)
    wind, strike, hurt = (dict(rest, **k) for k in (who.wind, who.strike, who.hurt))
    P = lambda j, **k: Pose(j, **dict(dict(t=0.0, b=0.0, wind=0.0, hit=0.0, frame=0, clip="idle"), **k))
    shots = {"idle": [P(rest, t=i / IDLE, b=math.sin(i / IDLE * math.tau), frame=i) for i in range(IDLE)]}
    seq = [(rest, 0, 0), (between(rest, wind, .45), .45, 0), (between(rest, wind, .85), .85, 0), (wind, 1, 0),
           (between(wind, strike, .6), .5, .4), (strike, 0, 1), (between(strike, rest, .55), 0, .3)]
    shots["attack"] = [P(j, t=i / 8, wind=w, hit=h, frame=i, clip="attack") for i, (j, w, h) in enumerate(seq)]
    shots["hit"] = [P(j, t=i / 8, frame=i, clip="hit") for i, j in enumerate((hurt, between(hurt, rest, .35), between(hurt, rest, .75)))]
    return shots


def clips(who):
    shots = poses(who)
    P = lambda j, **k: Pose(j, **dict(dict(t=0.0, b=0.0, wind=0.0, hit=0.0, frame=0, clip="idle"), **k))
    out = {k: [who.image(p) for p in v] for k, v in shots.items()}
    out["death"] = deaths(who, P, dict(who.rest, **who.hurt))
    return out


def white(img, amount):
    a = np.asarray(img).copy()
    a[..., :3] = a[..., :3] + (255 - a[..., :3]) * amount
    return Image.fromarray(a.astype("uint8"), "RGBA")


def deaths(who, P, hurt):
    """fall: tips over and burns away in motes; slump: sinks down where it stands, the same motes; crumble: comes apart in lumps; fade: torn upwards like smoke."""
    start = who.image(P(hurt, clip="hit"))
    out = [white(start, .75)]
    rnd = random.Random(7)
    if who.death in ("fall", "slump"):
        limp = dict(hurt, **who.limp)
        for i, (lean, low, p) in enumerate(((-14, .94, 0), (-40, .8, .05), (-70, .62, .22), (-84, .52, .5), (-86, .48, .82))):
            j = P(between(hurt, limp, min(1, (i + 1) / 3)), clip="death", frame=i)
            if who.death == "fall":
                f = who.image(j, dict(lean=lean, dx=2 + i, dy=who.wide * .34 * math.sin(math.radians(-lean)), pivot=(who.wide * .32, 0)))
            else:
                f = who.image(j, low=low)
            out.append(motes(f, p, i, up=True, rnd=random.Random(5)))
    else:
        a = np.asarray(who.image(P(hurt, clip="hit"), bare=True))
        n = 5 if who.death == "crumble" else 1
        cells = {}
        for y in range(H):
            for x in range(W):
                if a[y, x, 3]:
                    cells.setdefault(((x + (y // n % 2) * n // 2) // n, y // n), []).append((x, y))
        move = {k: (rnd.uniform(-1.6, 1.6), rnd.uniform(0, 1), rnd.uniform(.6, 1.3)) for k in cells}
        for i in range(1, 6):
            img = Image.new("RGBA", (W, H))
            px = img.load()
            for k, pts in cells.items():
                vx, r, g = move[k]
                if who.death == "crumble":
                    drop, dx = 1.5 * g * i * i, vx * i * 1.2
                    if r < (i - 3) * .42:
                        continue
                    low = max(p[1] for p in pts)
                    drop = min(drop, max(0, GROUND - 1 - low + r * 3))
                else:
                    drop, dx = -g * i * 2.4 * (.4 + r), math.sin(k[1] * .3 + i) * i * .7 + vx * i * .5
                    if r < i * .19:
                        continue
                for x, y in pts:
                    q = (int(x + dx), int(y + drop))
                    if 0 <= q[0] < W and 0 <= q[1] < H:
                        c = a[y, x]
                        d = 1 - .07 * i if who.death == "crumble" else 1
                        px[q] = (int(c[0] * d), int(c[1] * d), int(c[2] * d), int(c[3] * (1 if who.death == "crumble" else 1 - .13 * i)))
            out.append(img)
    out.append(Image.new("RGBA", (W, H)))
    return out


def motes(img, p, i, up, rnd):
    if not p:
        return img
    out = Image.new("RGBA", img.size)
    s, d = img.load(), out.load()
    for y in range(img.height):
        for x in range(img.width):
            if s[x, y][3]:
                r = rnd.random()
                if r > p:
                    d[x, y] = s[x, y]
                elif r > p * .82:
                    q = (x + rnd.randint(-3, 3), y - int(rnd.random() * i * 7))
                    if 0 <= q[0] < W and 0 <= q[1] < H:
                        d[q] = s[x, y][:3] + (170,)
    return out


class Creature:
    """draw(c, j): a creature in pose j. rest, wind, strike, hurt: its joints (what a key leaves out is as at rest)."""
    all = {}

    def __init__(self, id, draw, rest, wind, strike, hurt, face, rim=None, wide=30, death="fall", rim_amount=.5, scale=1.0, limp=()):
        self.limp = dict(limp)  # how a "slump" death leaves it
        self.scale = scale  # in the fight (the portrait is drawn at 1)
        self.id, self.draw, self.rest, self.wind, self.strike, self.hurt = id, draw, rest, wind, strike, hurt
        self.face, self.rim, self.wide, self.death, self.rim_amount = face, rim, wide, death, rim_amount
        Creature.all[id] = self

    def clay(self, j, body=None, scale=None, low=1):
        c = Clay(sum(map(ord, self.id)), scale or self.scale)
        if low < 1:
            c.xf = lambda x, y: (x, y * low)
            keep_low = c.body

            def lower(**k):
                keep_low(**k)
                own = c.xf
                c.xf = lambda x, y: (lambda p: (p[0], p[1] * low))(own(x, y))
            c.body = lower
        if body:
            c.body(**body)
            inner = c.xf
            keep = c.body

            def nested(**k):  # a pose's own lean inside the fall
                keep(**k)
                own, turn = c.xf, c.turn
                c.xf = lambda x, y: inner(*own(x, y))
                c.turn = turn + body.get("lean", 0)
            c.body = nested
        self.draw(c, j)
        return c

    def image(self, j, body=None, bare=False, low=1):
        return self.clay(j, body, low=low).finish(self.rim, self.rim_amount, under=not bare and not body, fx=not bare)

    def portrait(self):
        j = Pose(self.rest, t=0.0, b=0.0, wind=0.0, hit=0.0, frame=0, clip="idle")
        return self.clay(j, scale=1.0).finish(self.rim, self.rim_amount, crop=self.face, fx=False)
