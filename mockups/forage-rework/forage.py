"""Mockup: Foraging animation rework (work scene). Run from the repo root: python3 mockups/forage-rework/forage.py

Before: the worker stands and pokes a sickle at the plant; the plant shakes a pixel.
After:  the forager kneels at the plant with a wicker basket on their back. Each action: the hand reaches in among the
        stems, hooks them with the sickle (tool tier colours it), cuts with a yank (the plant squashes and springs back,
        leaves and bits fly), then flips the pick over the shoulder into the basket, which fills up as the session goes.
Same 7-frame contract as every verb (ready, raise, raise, high, swing, impact, recover) and 2 idle frames, so
WorkScene.cs needs no change. Uses the game's own art code (Tools/ArtGen/anim.py) for the canvas and the plants.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import anim  # noqa: E402
from artgen import hexc, shade  # noqa: E402

ANIM = os.path.join(ROOT, "Assets", "Resources", "Art", "Anim")
LOOK = anim.LOOKS["player"]
HAT, CLOTH, SKIN = hexc(LOOK["hat"]), hexc(LOOK["cloth"]), hexc(LOOK["skin"])
LEGS, BELT, WOOD = hexc("#4a3423"), hexc("#5a3b1f"), hexc("#7a5130")
WICKER, WICKER_D, STRAP = hexc("#b08850"), hexc("#7a5a32"), hexc("#5a3b1f")
INK = (20, 14, 10, 255)
K = 0.09  # how much lower the kneeling body sits

# Hand (x, y) and sickle angle (deg, 0 = forward) per action frame: ready (over the shoulder, dropping the last pick in the
# basket), coming forward, reaching in, hooked among the stems, gripping, the cut (yank back), the toss over the shoulder.
HAND = [(0.24, 0.55, 190), (0.46, 0.64, 10), (0.56, 0.72, -10), (0.63, 0.78, -25), (0.60, 0.76, -40), (0.50, 0.64, 40), (0.33, 0.55, 160)]
CARRY = {5, 6}       # frames with the pick in the hand
DROP = {0}           # the pick falling into the basket
IDLE_HAND = (0.44, 0.80, -60)  # resting on the knee, sickle down


def body(c, b, fill):
    """Kneeling side view, facing right: back knee on the ground, front knee up; a wicker basket on the back."""
    k = K + b
    c.ellipse(0.06, 0.90, 0.56, 0.98, (0, 0, 0, 70))
    # back basket (behind everything): wicker weave, rim, what's been picked showing at the top
    c.poly([(0.05, 0.52 + k), (0.21, 0.50 + k), (0.20, 0.80 + k), (0.08, 0.81 + k)], WICKER)
    for y in (0.58, 0.66, 0.74):
        c.line([(0.06, y + k), (0.20, y - 0.01 + k)], WICKER_D, 0.015)
    c.line([(0.12, 0.52 + k), (0.13, 0.80 + k)], WICKER_D, 0.012)
    if fill:
        for i in range(fill):
            x = 0.07 + (i % 4) * 0.035
            c.circle(x, 0.50 + k - (i // 4) * 0.02, 0.022, hexc("#c2384a") if i % 2 == 0 else shade(hexc("#c2384a"), 1.25))
    c.line([(0.04, 0.52 + k), (0.22, 0.495 + k)], shade(WICKER, 1.2), 0.025)  # rim
    # back leg: knee on the ground, shin back along it
    c.line([(0.27, 0.84 + k), (0.26, 0.93)], shade(LEGS, 0.8), 0.075)
    c.line([(0.26, 0.93), (0.10, 0.935)], shade(LEGS, 0.8), 0.07)
    c.rect(0.06, 0.91, 0.12, 0.96, shade(LEGS, 0.6))  # boot
    # tunic, leaning a little forward
    c.poly([(0.18, 0.84 + k), (0.23, 0.57 + k), (0.43, 0.58 + k), (0.44, 0.84 + k)], CLOTH)
    c.poly([(0.33, 0.575 + k), (0.43, 0.58 + k), (0.44, 0.84 + k), (0.33, 0.84 + k)], shade(CLOTH, 0.75))
    c.rect(0.19, 0.72 + k, 0.44, 0.76 + k, BELT)
    c.line([(0.24, 0.58 + k), (0.17, 0.66 + k)], STRAP, 0.03)  # the basket's strap over the shoulder
    # front leg: thigh forward, knee up, shin down to the foot
    c.line([(0.37, 0.83 + k), (0.49, 0.80 + k)], LEGS, 0.08)
    c.line([(0.49, 0.80 + k), (0.49, 0.94)], LEGS, 0.075)
    c.rect(0.46, 0.92, 0.56, 0.96, shade(LEGS, 0.6))
    # head and the default helmet, tipped toward the plant
    hx, hy = 0.34, 0.47 + k
    c.circle(hx, hy, 0.10, SKIN)
    c.poly([(hx - 0.11, hy), (hx - 0.09, hy - 0.10), (hx, hy - 0.14), (hx + 0.09, hy - 0.10), (hx + 0.11, hy - 0.02)], HAT)
    c.poly([(hx, hy - 0.14), (hx + 0.09, hy - 0.10), (hx + 0.11, hy - 0.02), (hx + 0.03, hy - 0.02)], shade(HAT, 0.75))
    c.circle(hx + 0.05, hy + 0.02, 0.015, INK)


def arm(c, b, hand, steel, carry):
    k = K + b
    sx, sy = 0.38, 0.62 + k
    hx, hy, deg = hand
    hy += b
    c.line([(sx, sy), (hx, hy)], SKIN, 0.06)
    c.line([(sx, sy), (sx + (hx - sx) * 0.45, sy + (hy - sy) * 0.45)], CLOTH, 0.07)  # sleeve
    # sickle: short grip, a hooked blade curving forward-down (the tool tier)
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    px, py = sa, ca
    gx, gy = hx + ca * 0.07, hy - sa * 0.07
    c.line([(hx - ca * 0.02, hy + sa * 0.02), (gx, gy)], WOOD, 0.045)
    tx, ty = gx + ca * 0.13, gy - sa * 0.13
    pts = [(gx, gy), (gx + ca * 0.08 - px * 0.03, gy - sa * 0.08 - py * 0.03), (tx, ty), (tx + px * 0.07, ty + py * 0.07)]
    c.line(pts, shade(steel, 0.7), 0.04)
    c.line(pts, steel, 0.022)
    c.circle(hx, hy, 0.032, SKIN)
    if carry:  # a sprig of berries in the fist
        c.circle(hx - 0.01, hy - 0.045, 0.022, hexc("#c2384a"))
        c.circle(hx + 0.025, hy - 0.035, 0.02, shade(hexc("#c2384a"), 1.25))
        c.line([(hx, hy - 0.02), (hx + 0.01, hy - 0.06)], hexc("#4a7d34"), 0.012)


def falling(c, b):
    """The pick dropping into the basket (frame 0)."""
    k = K + b
    c.circle(0.13, 0.46 + k, 0.022, hexc("#c2384a"))
    c.circle(0.16, 0.48 + k, 0.02, shade(hexc("#c2384a"), 1.25))


def player_frame(i, steel, fill=3, bob=0, idle=False):
    b = bob / 48

    def draw(c):
        body(c, b, fill)
        if idle:
            arm(c, b, IDLE_HAND, steel, False)
        else:
            if i in DROP:
                falling(c, b)
            arm(c, b, HAND[i], steel, i in CARRY)
    return anim.render48(draw)


def plant_hit_new(node_id):
    """Squash on the cut, spring up past rest, settle; leaves and bits fly further than before."""
    leaf, bit = (hexc(c) for c in anim.PLANTS[node_id])
    layer = anim.node_layer(node_id)
    out = []
    for i, (sx, sy) in enumerate(((1.12, 0.84), (0.92, 1.12), (1.04, 0.96), (1.0, 1.0))):
        w, h = round(32 * sx), round(32 * sy)
        squashed = layer.resize((w, h), Image.NEAREST)
        f = anim.frame()
        f.alpha_composite(squashed, (anim.PIVOT[0] - round(anim.BASE32[0] * sx), anim.PIVOT[1] - round(anim.BASE32[1] * sy)))
        anim.burst(f, anim.PIVOT[0] - 2, anim.PIVOT[1] - 14, i + 1, [shade(leaf, 1.25), bit, shade(leaf, 0.9), shade(bit, 1.3)],
                   n=14, speed=3.2, grav=0.45, size=1, seed=11)
        out.append(f)
    return out


def frames_of(path, n=None):
    s = Image.open(path).convert("RGBA")
    n = n or s.width // 48
    return [s.crop((i * 48, 0, i * 48 + 48, 48)) for i in range(n)]


def frame_for(progress, since_impact):
    """WorkScene.Frame."""
    if since_impact < 0.10:
        return 5
    if since_impact < 0.22:
        return 6
    for limit, f in ((0.20, 0), (0.40, 1), (0.60, 2), (0.88, 3)):
        if progress < limit:
            return f
    return 4


def scene(player, plant_idle, plant_hit, seconds=7.0, action=3.5, fps=20, front=True):
    """The lane as WorkScene draws it (3x), over the real backdrop, for `seconds`."""
    bg = Image.open(os.path.join(ANIM, "bg_foraging.png")).convert("RGBA")
    W = 160
    out = []
    for n in range(int(seconds * fps)):
        t = n / fps
        done = int(t // action)
        since = t - done * action if done > 0 else 99
        progress = (t % action) / action
        f = Image.new("RGBA", (W, 48))
        for x in range(0, W, 128):
            f.alpha_composite(bg, (x, 0))
        lx = 40
        pf = player[frame_for(progress, since)](done) if callable(player[0]) else player[frame_for(progress, since)]
        hit_t = since if done > 0 else 99
        plant = plant_hit[min(3, int(hit_t * 14))] if hit_t < 4 / 14 else plant_idle[int(t * 4) % len(plant_idle)]
        # Before: the plant in front of the worker. After: the worker in front (WorkScene.WorkerInFront gets "forage"),
        # so the hand and sickle show on the plant.
        if front:
            f.alpha_composite(plant, (lx + anim.TREE_OFFSET, 0))
            f.alpha_composite(pf, (lx, 0))
        else:
            f.alpha_composite(pf, (lx, 0))
            f.alpha_composite(plant, (lx + anim.TREE_OFFSET, 0))
        out.append(f.resize((W * 3, 144), Image.NEAREST))
    return out


def label(img, text):
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 14)
    except OSError:
        font = ImageFont.load_default()
    d.rectangle([0, 0, 8 + len(text) * 9, 20], fill=(18, 16, 14, 220))
    d.text((6, 2), text, fill=(243, 205, 117, 255), font=font)
    return img


def save_gif(frames, path, fps=20):
    pal = [f.convert("RGB") for f in frames]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=int(1000 / fps), loop=0)
    print(path)


def main():
    steel = hexc(anim.AXE_METALS["iron"])
    old_player = frames_of(os.path.join(ANIM, "player_forage_iron.png"))
    old_idle = frames_of(os.path.join(ANIM, "berry_bush_idle.png"))
    old_hit = frames_of(os.path.join(ANIM, "berry_bush_hit.png"))
    new_hit = plant_hit_new("berry_bush")

    # the basket fills a little with every pick
    def new_frame(i):
        return lambda done: player_frame(i, steel, fill=min(8, 2 + done))
    new_player = [new_frame(i) for i in range(7)]

    before = scene(old_player, old_idle, old_hit, front=False)
    after = scene(new_player, old_idle, new_hit)
    both = []
    for a, b in zip(before, after):
        f = Image.new("RGBA", (a.width, a.height * 2 + 6), (18, 16, 14, 255))
        f.alpha_composite(label(a.copy(), "BEFORE"), (0, 0))
        f.alpha_composite(label(b.copy(), "AFTER"), (0, a.height + 6))
        both.append(f)
    save_gif(both, os.path.join(HERE, "forage-before-after.gif"))

    # frame sheets at 4x: the 7 action frames and the 2 idle frames, then the plant's new hit clip
    sheet = Image.new("RGBA", (48 * 9 * 4 + 8 * 4, 48 * 4 * 2 + 8), (18, 16, 14, 255))
    for i in range(7):
        sheet.alpha_composite(player_frame(i, steel).resize((192, 192), Image.NEAREST), (i * 192, 0))
    for j, bob in enumerate((0, 1)):
        sheet.alpha_composite(player_frame(0, steel, bob=bob, idle=True).resize((192, 192), Image.NEAREST), ((7 + j) * 192 + 32, 0))
    for i, f in enumerate(new_hit):
        sheet.alpha_composite(f.resize((192, 192), Image.NEAREST), (i * 192, 200))
    sheet.save(os.path.join(HERE, "forage-frames.png"))
    print(os.path.join(HERE, "forage-frames.png"))

    # the other plants with the new hit, same worker
    rows = []
    for node in ("flax_patch", "cotton_bush", "mushroom_ring", "sunfruit_bush"):
        idle = frames_of(os.path.join(ANIM, node + "_idle.png"))
        rows.append(scene(new_player, idle, plant_hit_new(node), seconds=3.6, action=1.8))
    grid = []
    for k in range(len(rows[0])):
        f = Image.new("RGBA", (rows[0][0].width * 2 + 6, rows[0][0].height * 2 + 6), (18, 16, 14, 255))
        for j, r in enumerate(rows):
            f.alpha_composite(r[k], ((j % 2) * (r[k].width + 6), (j // 2) * (r[k].height + 6)))
        grid.append(f)
    save_gif(grid, os.path.join(HERE, "forage-other-plants.gif"))

    # idle: kneeling, resting, the basket on the back
    idle_frames = [player_frame(0, steel, fill=5, bob=b, idle=True) for b in (0, 1)]
    bg = Image.open(os.path.join(ANIM, "bg_foraging.png")).convert("RGBA")
    idle_gif = []
    for n in range(40):
        f = Image.new("RGBA", (160, 48))
        f.alpha_composite(bg, (0, 0)); f.alpha_composite(bg, (128, 0))
        f.alpha_composite(idle_frames[(n // 10) % 2], (40, 0))
        f.alpha_composite(old_idle[(n // 5) % len(old_idle)], (40 + anim.TREE_OFFSET, 0))
        idle_gif.append(f.resize((480, 144), Image.NEAREST))
    save_gif(idle_gif, os.path.join(HERE, "forage-idle.gif"))


if __name__ == "__main__":
    main()
