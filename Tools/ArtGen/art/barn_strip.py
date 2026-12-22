"""Husbandry's barn chores in strip mode (WorkScene.cs; mockups/husbandry-chores): the place behind each, along the pens' valley
(art/pen_strip.py: the same 960x72 strip, sky and light), "farmstrip_<chore>_living_<look>". At 3x the top 17 rows are cut off
(close-scene), and the middle 416 or so show on a PC, 125 on a phone. What's worked is art/barn_poses.py."""
import math
import random

from PIL import ImageDraw

from . import farm_chores as fc
from . import farm_strip as fs
from . import pen_strip as ps

W, CX, TAU = fs.W, fs.W // 2, math.tau
shade = ps.shade
OAK, PALE = (112, 76, 50), (238, 226, 206)


def boards(d, x0, y0, x1, y1, c, step=4):
    d.rectangle((x0, y0, x1, y1), fill=c)
    for x in range(x0 + step - 1, x1, step):
        d.line((x, y0, x, y1), fill=shade(c, 0.84))


def slates(d, x0, x1, y0, y1, c, over=4):
    d.polygon([(x0 - over, y1), (x0 + 5, y0), (x1 - 5, y0), (x1 + over, y1)], fill=c)
    for y in range(y0 + 1, y1, 3):
        k = (y - y0) / (y1 - y0) * (over + 5)
        d.line((x0 + 5 - k, y, x1 - 5 + k, y), fill=shade(c, 1.2))
    d.line((x0 - over, y1, x1 + over, y1), fill=shade(c, 0.7))


def horse_head(d, x, y, c, mane, s=1):
    """A head looking out over a half door, its nose to the side s."""
    d.polygon([(x - 3 * s, y + 9), (x - 3 * s, y + 1), (x, y - 2), (x + 3 * s, y), (x + 8 * s, y + 4), (x + 7 * s, y + 7), (x + 3 * s, y + 5), (x + 3 * s, y + 9)], fill=c)
    d.line((x - 3 * s, y + 9, x - 3 * s, y, x, y - 3), fill=mane, width=2)
    d.point((x + s, y - 4), fill=c)
    d.point((x + 2 * s, y + 1), fill=(24, 16, 12))
    d.line((x + 7 * s, y + 5, x + 7 * s, y + 6), fill=shade(c, 0.6))


COATS = [((150, 92, 52), (58, 36, 28)), ((214, 200, 178), (246, 240, 226)), ((84, 58, 48), (36, 26, 26)), ((196, 142, 84), (244, 226, 184))]


def stables(im, d, t):
    """Two ranges of stalls, a clock tower's arch between."""
    fc.post_fence(d)
    n = 0
    for x0 in (CX - 172, CX + 34):
        x1 = x0 + 138
        d.rectangle((x0, 26, x1, 51), fill=(176, 104, 78))
        r = random.Random(x0)
        for _ in range(110):
            bx, by = r.randint(x0, x1 - 3), 27 + r.randrange(8) * 3
            d.line((bx, by, bx + 3, by), fill=shade((176, 104, 78), r.choice((0.86, 1.12))))
        slates(d, x0, x1, 14, 26, (98, 106, 122))
        for i in range(5):
            x = x0 + 5 + i * 27
            d.rectangle((x - 1, 28, x + 19, 51), fill=PALE)
            d.rectangle((x, 29, x + 18, 51), fill=(52, 34, 32))
            c = (62, 118, 104)
            boards(d, x, 41, x + 18, 51, c)
            d.line((x, 41, x + 18, 41), fill=shade(c, 1.35))
            d.line((x + 1, 50, x + 17, 42), fill=shade(c, 1.25))
            if i != 2:
                bob = int((t * 2 + n * 0.31) % 1 < 0.3)
                horse_head(d, x + 8, 32 + bob, *COATS[n % 4], s=1 if n % 2 else -1)
            n += 1
    x = CX - 32
    d.rectangle((x, 12, x + 64, 51), fill=(188, 116, 86))
    d.rectangle((x + 18, 0, x + 46, 14), fill=(200, 126, 92))
    d.polygon([(x + 14, 1), (x + 32, -12), (x + 50, 1)], fill=(98, 106, 122))
    slates(d, x, x + 64, 6, 14, (98, 106, 122))
    d.rectangle((x + 18, 5, x + 46, 21), fill=(200, 126, 92))
    d.pieslice((x + 12, 32, x + 52, 72), 180, 360, fill=PALE)
    d.pieslice((x + 14, 34, x + 50, 70), 180, 360, fill=(128, 172, 88))
    d.ellipse((x + 26, 19, x + 38, 31), fill=PALE, outline=(70, 50, 44))
    d.line((x + 32, 25, x + 32, 21), fill=(40, 30, 28))
    d.line((x + 32, 25, x + 35, 26), fill=(40, 30, 28))
    d.polygon([(x + 27, 51), (x + 31, 42), (x + 34, 42), (x + 40, 51)], fill=(196, 160, 110))
    d.line((x + 20, 42, x + 44, 42), fill=(98, 142, 74))
    for i, hx in enumerate((CX - 206, CX + 182)):  # the heap, steaming
        d.polygon([(hx - 4, 52), (hx + 5, 41), (hx + 14, 38), (hx + 22, 43), (hx + 30, 52)], fill=(104, 76, 46))
        for k in range(14):
            d.line((hx + k * 2, 50 - (k * 5 % 9), hx + k * 2 + 2, 49 - (k * 5 % 9)), fill=(206, 170, 92) if k % 2 else (78, 56, 36))
        for k in range(3):
            p = (t + k / 3) % 1
            d.point((hx + 12 + int(3 * math.sin(p * 6 + k * 2)), int(36 - p * 12)), fill=(226, 226, 220))


def bale(d, x, y, w=13, h=8, c=(226, 186, 92)):
    d.rectangle((x, y - h, x + w, y), fill=c)
    d.line((x, y - h, x + w, y - h), fill=shade(c, 1.14))
    d.line((x, y, x + w, y), fill=shade(c, 0.74))
    for k in (w // 3, w - w // 3):
        d.line((x + k, y - h, x + k, y), fill=shade(c, 0.66))
    for k in range(1, w, 3):
        d.point((x + k, y - h + 3 + k % 3), fill=shade(c, 0.82))


def rickyard(im, d, t):
    """Stubble with stooks, a hay barn packed to the roof, round ricks."""
    fc.rows(d, 34, 51, (222, 186, 98), (196, 156, 76), 12)
    for i in range(46):  # stooks
        x, y = 60 + i * 19 + i * i % 7, 38 + i % 3 * 4
        d.polygon([(x - 3, y), (x, y - 7), (x + 3, y)], fill=(236, 198, 104))
        d.line((x - 1, y - 4, x + 1, y - 4), fill=(170, 122, 56))
        d.line((x + 2, y, x, y - 7), fill=(198, 156, 74))
    x = CX - 146  # the hay barn, open at the front
    d.rectangle((x, 16, x + 104, 51), fill=(74, 50, 42))
    for r in range(4):
        for k in range(7):
            if (r, k) not in ((3, 6), (3, 5), (2, 6)):
                bale(d, x + 4 + k * 14 + r % 2 * 2, 50 - r * 8, 12, 7, [(226, 186, 92), (214, 172, 80), (236, 200, 108)][(r * 3 + k) % 3])
    for a in (0, 34, 69, 102):
        d.rectangle((x + a, 14, x + a + 2, 51), fill=OAK)
        d.line((x + a, 14, x + a, 51), fill=shade(OAK, 1.35))
    d.pieslice((x - 5, 2, x + 109, 30), 180, 360, fill=(170, 70, 56))
    for k in range(-3, 108, 6):
        d.line((x + k, 16 - int(13 * math.sqrt(max(0, 1 - ((k - 52) / 57) ** 2))), x + k, 16), fill=(142, 56, 48))
    d.line((x - 5, 16, x + 109, 16), fill=PALE)
    for q in (CX + 42, CX + 84, CX + 126, CX - 196):  # ricks, thatched
        d.rectangle((q, 33, q + 30, 51), fill=(214, 172, 84))
        d.polygon([(q - 3, 34), (q + 6, 22), (q + 15, 17), (q + 24, 22), (q + 33, 34)], fill=(236, 200, 110))
        for k in range(0, 30, 3):
            d.line((q + k, 35, q + k, 50 - k % 4), fill=(190, 146, 66))
            d.line((q + k, 33, q + 15 + (k - 15) * 0.3, 21), fill=(206, 164, 80))
        d.line((q + 15, 17, q + 15, 14), fill=(150, 108, 56))
    for i in range(6):  # swallows
        p = (t + i * 0.17) % 1
        bx, by = CX - 180 + i * 66 + int(14 * math.sin(p * TAU)), 20 + i % 3 * 3 + int(3 * math.cos(p * TAU))
        w = 1 if (t * 8 + i) % 1 < 0.5 else -1
        d.line((bx - 2, by - w, bx, by), fill=(44, 46, 66))
        d.line((bx, by, bx + 2, by - w), fill=(44, 46, 66))


def coops(im, d, t):
    """The hen run: painted houses on legs, sunflowers, hens and chicks everywhere."""
    d.rectangle((0, 40, W, 50), fill=(150, 176, 86))
    fc.post_fence(d, 45, (196, 176, 148))
    for q in range(0, W, 4):  # wire
        d.line((q, 38, q + 4, 48), fill=(174, 180, 160))
    for x in (CX - 190, CX - 176, CX + 2, CX + 14, CX + 64, CX + 76, CX + 172, CX + 186):
        h = 24 + x % 5
        d.line((x, 51, x, h), fill=(84, 128, 58))
        d.line((x, 42, x + 4, 39), fill=(110, 160, 70))
        d.ellipse((x - 4, h - 4, x + 4, h + 4), fill=(248, 200, 62))
        d.ellipse((x - 2, h - 2, x + 2, h + 2), fill=(112, 70, 40))
    for i, (x, c, roof) in enumerate(((CX - 146, (204, 82, 60), (112, 82, 62)), (CX - 72, (92, 146, 170), (128, 74, 62)), (CX + 84, (226, 178, 84), (86, 112, 92)))):
        for k in (6, 58):
            d.rectangle((x + k, 40, x + k + 2, 52), fill=OAK)
        boards(d, x, 20, x + 66, 41, c)
        d.rectangle((x, 40, x + 66, 41), fill=shade(c, 0.66))
        slates(d, x, x + 66, 7, 21, roof, 5)
        for k in (0, 1, 2):  # nest holes, a hen in each
            hx = x + 21 + k * 15
            d.rectangle((hx, 25, hx + 11, 36), fill=PALE)
            d.rectangle((hx + 1, 26, hx + 10, 35), fill=(60, 40, 36))
            hc = [(196, 118, 62), (240, 234, 220), (92, 64, 54)][(k + i) % 3]
            up = int((t * 2 + k * 0.4 + i * 0.3) % 1 < 0.35)
            d.ellipse((hx + 2, 31, hx + 9, 37), fill=hc)
            d.rectangle((hx + 3, 29 - up, hx + 5, 32), fill=hc)
            d.point((hx + 4, 28 - up), fill=(220, 60, 50))
            d.point((hx + 2, 30 - up), fill=(244, 190, 70))
            d.line((hx + 1, 35, hx + 10, 35), fill=(232, 196, 104))
        d.rectangle((x + 4, 26, x + 14, 40), fill=PALE)
        d.rectangle((x + 5, 27, x + 13, 40), fill=(52, 34, 32))
        d.polygon([(x + 5, 41), (x + 13, 41), (x + 3, 53), (x - 5, 53)], fill=(176, 128, 82))
        for k in range(4):
            d.line((x + 4 - k * 3, 43 + k * 3, x + 11 - k * 3, 43 + k * 3), fill=(118, 82, 54))
    x = CX + 50  # the cockerel on a post
    crow = (t % 1) < 0.35
    d.rectangle((x - 1, 37, x + 2, 51), fill=OAK)
    d.ellipse((x - 4, 29, x + 5, 36), fill=(150, 62, 40))
    d.polygon([(x + 3, 32), (x + 10, 24), (x + 10, 32)], fill=(40, 80, 74))
    d.rectangle((x - 5, 25 - crow, x - 2, 32), fill=(214, 130, 54))
    d.rectangle((x - 5, 23 - crow, x - 2, 24 - crow), fill=(222, 58, 48))
    for i in range(9):  # chicks and hens about
        x, y = CX - 200 + i * 48, 48 + i % 2 * 2
        dn = int((t * 3 + i * 0.37) % 1 < 0.45)
        d.rectangle((x, y - 3, x + 3, y), fill=(250, 220, 96))
        d.rectangle((x + 3, y - 5 + dn * 3, x + 4, y - 3 + dn * 3), fill=(250, 220, 96))
        d.point((x + 5, y - 4 + dn * 3), fill=(236, 140, 50))


def gallop(d, x, y, c, mane, k):
    """A horse running in the far field, 16 px long."""
    b = (0, 1, 1, 0)[k]
    y -= b
    d.ellipse((x, y - 8, x + 12, y - 3), fill=c)
    d.polygon([(x + 9, y - 7), (x + 13, y - 13), (x + 16, y - 12), (x + 13, y - 4)], fill=c)
    d.rectangle((x + 14, y - 13, x + 18, y - 11), fill=c)
    d.line((x + 9, y - 9, x + 13, y - 14), fill=mane)
    d.line((x, y - 7, x - 4, y - 7 + b * 2), fill=mane, width=2)
    for hx, a in ((1, 0), (3, 2), (9, 1), (11, 3)):
        s = (-3, -1, 3, 1)[(k + a) % 4]
        d.line((x + hx, y - 4, x + hx + s, y + b), fill=shade(c, 0.72))


def paddock(im, d, t):
    """White rails, horses running loose, a tack room and jumps."""
    d.rectangle((0, 37, W, 51), fill=(128, 176, 80))
    r = random.Random(4)
    for _ in range(500):
        d.point((r.randrange(W), r.randint(37, 50)), fill=r.choice([(148, 196, 94), (106, 152, 68)]))
    for i in range(8):  # each runs on to where the next one was, so the loop has no seam
        gallop(d, CX - 384 + i * 96 + int(t * 96), 43, *COATS[0], k=int(t * 12) % 4)
    for x in (CX - 96, CX + 152):  # jumps
        for k in (0, 26):
            d.rectangle((x + k, 34, x + k + 2, 48), fill=PALE)
        for k in range(3):
            for q in range(6):
                d.rectangle((x + 3 + q * 4, 36 + k * 4, x + 6 + q * 4, 37 + k * 4), fill=(206, 66, 56) if (q + k) % 2 else (244, 240, 230))
    x = CX + 52  # the tack room
    boards(d, x, 22, x + 72, 51, (142, 98, 66))
    slates(d, x, x + 72, 9, 23, (76, 110, 98), 6)
    d.rectangle((x + 8, 29, x + 22, 51), fill=PALE)
    d.rectangle((x + 9, 30, x + 21, 51), fill=(58, 38, 34))
    d.rectangle((x + 46, 28, x + 62, 38), fill=PALE)
    d.rectangle((x + 47, 29, x + 61, 37), fill=(80, 78, 88))
    d.line((x + 54, 29, x + 54, 37), fill=PALE)
    d.arc((x + 28, 28, x + 38, 39), 130, 50, fill=(206, 206, 212), width=2)
    d.rectangle((x + 27, 42, x + 41, 44), fill=OAK)  # a saddle on its rack
    d.pieslice((x + 28, 37, x + 40, 47), 180, 360, fill=(170, 84, 48))
    for y in (40, 45):  # the rails
        d.rectangle((0, y, x - 3, y + 1), fill=(244, 240, 228))
        d.rectangle((x + 76, y, W, y + 1), fill=(244, 240, 228))
    for q in range(6, W, 24):
        if not x - 4 < q < x + 76:
            d.rectangle((q, 37, q + 2, 51), fill=(250, 246, 236))
            d.line((q + 2, 38, q + 2, 51), fill=(196, 192, 180))


def small_sheep(d, x, y, shorn, dip):
    c = (244, 214, 200) if shorn else (240, 236, 224)
    for k in (2, 4, 8, 10):
        d.line((x + k, y - 3, x + k, y), fill=(62, 50, 50))
    d.ellipse((x, y - 9 + shorn * 2, x + 12, y - 2), fill=c)
    if not shorn:
        for k in range(0, 12, 3):
            d.point((x + k + 1, y - 6 + k % 2), fill=(206, 198, 184))
    d.rectangle((x - 3, y - 9 + dip, x, y - 6 + dip), fill=(66, 54, 56))
    d.point((x + 1, y - 9 + dip), fill=c)


def fold(im, d, t):
    """The shearing fold: woolly sheep wait on the left, the shorn go out on the right; fleeces on the line."""
    for x in range(W):
        y = int(27 - 7 * math.sin(x / 84.0 + 1.4) - 2 * math.sin(x / 23.0))
        for yy in range(y, 50):
            c = (130, 172, 88) if (x + yy * 2) // 36 % 2 else (118, 160, 80)
            d.point((x, yy), fill=shade(c, 1.15) if yy == y else shade(c, 1 - (yy - y) * 0.005))
    ps.stone_wall(d)
    x = CX - 30  # the shearing shed, open fronted
    d.rectangle((x, 20, x + 72, 51), fill=(84, 60, 50))
    for k in (0, 1, 2):
        d.rectangle((x + 8 + k * 22, 26, x + 22 + k * 22, 27), fill=(150, 108, 72))
        for q in range(3):  # rolled fleeces on the shelves
            d.ellipse((x + 8 + k * 22 + q * 5, 21, x + 13 + k * 22 + q * 5, 26), fill=(240, 234, 220))
            d.point((x + 10 + k * 22 + q * 5, 23), fill=(200, 190, 176))
    for k in (0, 23, 47, 70):
        d.rectangle((x + k, 18, x + k + 2, 51), fill=(156, 112, 74))
    slates(d, x, x + 72, 5, 19, (164, 128, 78), 6)
    for i in range(9):  # waiting, then shorn
        for a, shorn in ((CX - 206 + i * 18, 0), (CX + 58 + i * 19, 1)):
            small_sheep(d, a + i * 7 % 5, 47 + i % 2 * 3, shorn, 2 * int((t * 2 + i * 0.29 + shorn * 0.4) % 1 < 0.4))
    for x0 in (CX - 122, CX + 100):  # fleeces hung out, swinging
        for k in (0, 62):
            d.rectangle((x0 + k, 18, x0 + k + 1, 44), fill=OAK)
        d.line((x0, 20, x0 + 62, 20), fill=(222, 206, 176))
        for k in range(4):
            sw = round(math.sin(t * TAU + k * 0.9))
            d.polygon([(x0 + 4 + k * 15, 20), (x0 + 15 + k * 15, 20), (x0 + 15 + k * 15 + sw, 32), (x0 + 10 + k * 15 + sw, 34), (x0 + 4 + k * 15 + sw, 32)], fill=(244, 240, 228))
            d.line((x0 + 7 + k * 15 + sw, 25, x0 + 12 + k * 15 + sw, 26), fill=(212, 204, 190))


#   place, land (seed, phase), ground tint, lamps, windows (as pen_strip.PLACES)
PLACES = {
    "muck_out": (stables, (14, 340), (1.06, 0.98, 0.92), [(CX, 14, 30), (CX - 104, 30, 34), (CX + 103, 30, 34)], []),
    "carry_hay": (rickyard, (27, 900), (1.16, 1.04, 0.8), [(CX - 94, 20, 44), (CX - 146, 30, 24)], []),
    "collect_eggs": (coops, (21, 300), (1.04, 1.02, 0.9), [(CX - 113, 26, 32), (CX - 39, 26, 32), (CX + 117, 26, 32)], []),
    "brush_horses": (paddock, (51, 60), (1, 1.04, 0.96), [(CX + 106, 33, 36), (CX + 67, 34, 24)], [(CX + 99, 29, CX + 105, 37), (CX + 107, 29, CX + 113, 37)]),
    "shear_sheep": (fold, (33, 700), (0.98, 1.04, 0.96), [(CX + 6, 26, 44)], []),
}


def fx(ids):
    """Spec name -> its BackdropFx loops, as farm_strip.fx(), for these chores (backdrops.py draws one per job)."""
    out = {}
    for node in ids:
        spec = PLACES[node]
        land, grass = fs.land(*spec[1], 5000), ps.ground(spec[2])  # 5000: the farm's own buildings stay out of sight
        nears = []
        for i in range(fs.N):
            near = land.copy()
            spec[0](near, ImageDraw.Draw(near), i / fs.N)
            near.alpha_composite(grass)
            nears.append(near)
        out.update(ps.loops("farmstrip_" + node, spec, nears))
    return out
