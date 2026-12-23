"""The hall of banners' art (option B), 1 px = 2 UI px: a cloth, a roll and a finished tail per skill colour, and the rod."""
import json, os, re
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
skills = json.loads("[" + ",".join(re.findall(r'^(\["\w+","[^"]+","#\w+","\w+"\]),', open(here + "/data.js").read(), re.M)) + "]")
os.makedirs(here + "/art", exist_ok=True)
W, H = 36, 128
GOLD, GOLD_L, GOLD_D = (217, 173, 85), (243, 205, 117), (138, 106, 44)
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c) + (255,)


def cloth(c):
    """Hanging cloth: three soft folds, dithered between four shades, a gold thread inside each edge."""
    im = Image.new("RGBA", (W, H))
    steps = [.40, .50, .60, .70]
    folds = [1.6, 1.2, 1.9, 2.5, 2.8, 2.3, 1.7, 1.3, 1.8, 2.2, 2.0, 1.6]
    for y in range(H):
        for x in range(W):
            f = x / 3 + (y / 40) * .5
            a = folds[int(f) % 12] * (1 - f % 1) + folds[(int(f) + 1) % 12] * (f % 1)
            a = max(0, min(2.99, a - (0.5 if y < 4 else 0)))
            i = int(a) + (1 if (a % 1) * 16 > BAYER[y % 4][x % 4] + .5 else 0)
            im.putpixel((x, y), shade(c, steps[i]))
        for x, k in ((0, .28), (W - 1, .24)):
            im.putpixel((x, y), shade(c, k))
        for x in (2, W - 3):
            im.putpixel((x, y), (GOLD_D if y % 4 == 3 else GOLD) + (255,))
    return im


def roll(c):
    """What hasn't been unrolled yet: the cloth wound up at the banner's end."""
    im = Image.new("RGBA", (W + 4, 9))
    for y, k in enumerate((.34, .62, .8, .74, .6, .48, .36, .24)):
        for x in range(1, W + 3):
            im.putpixel((x, y), shade(c, k * (.93 if (x + y) % 5 == 0 else 1)))
    for y in range(1, 7):
        for x in (0, W + 3):
            im.putpixel((x, y), (GOLD_L if y < 3 else GOLD if y < 5 else GOLD_D) + (255,))
    for x in range(2, W + 2):
        im.putpixel((x, 8), (0, 0, 0, 90))
    return im


def tail(c):
    """A finished banner's end: a point with a gold hem and fringe."""
    im, base = Image.new("RGBA", (W, 16)), cloth(c)
    for x in range(W):
        d = int(10 - abs(x - (W - 1) / 2) * 10 / (W / 2))
        for y in range(d + 1):
            im.putpixel((x, y), base.getpixel((x, y + 60)))
        for i, g in enumerate((GOLD_L, GOLD, GOLD_D if x % 2 else GOLD)):
            im.putpixel((x, d + 1 + i), g + (255,))
        if x % 2:
            im.putpixel((x, d + 4), GOLD_D + (255,))
    return im


rod = Image.new("RGBA", (W + 8, 6))
for x in range(2, W + 6):
    for y, g in enumerate(((168, 112, 64), (128, 80, 44), (84, 50, 26), (44, 26, 14))):
        rod.putpixel((x, y + 1), g + (255,))
for x0 in (0, W + 5):
    for x in range(3):
        for y in range(6):
            if not (x != 1 and y in (0, 5)):
                rod.putpixel((x0 + x, y), (GOLD_L if y < 2 else GOLD if y < 4 else GOLD_D) + (255,))
rod.save(here + "/art/rod.png")
for sid, _, col, _ in skills + [["total", "", "#d9ad55", ""], ["kills", "", "#c2483f", ""]]:
    c = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5))
    for n, f in (("cloth", cloth), ("roll", roll), ("tail", tail)):
        f(c).save(f"{here}/art/{n}_{sid}.png")


def shield(done):
    """The board a monster's trophy hangs on; gold-edged once its 100 are done."""
    w, h = 64, 68
    im = Image.new("RGBA", (w, h))
    half = [30 if y < 34 else 30 * max(0, 1 - ((y - 34) / 33) ** 2) ** .5 for y in range(h)]
    inside = lambda x, y, d: 0 <= y < h and y >= 2 + d + (3 if abs(x - 31.5) > 22 else 0) and abs(x - 31.5) <= half[min(h - 1, y + d)] - d
    for y in range(h):
        for x in range(w):
            if not inside(x, y, 0):
                continue
            if not inside(x, y, 1):
                c = (30, 18, 10)
            elif not inside(x, y, 4):
                c = (GOLD_L if y < 14 else GOLD if y < 44 else GOLD_D) if done else ((104, 72, 44) if y < 40 else (78, 52, 32))
            else:
                g = (x // 9) % 3
                k = (.78, .7, .84)[g] * (.62 if x % 9 == 0 else 1) * (.9 if (x * 7 + y // 5 * 3) % 11 == 0 else 1)
                c = tuple(int(v * k * (1 if done else .72)) for v in (122, 78, 46))
            im.putpixel((x, y), c + (255,))
    return im


shield(0).save(here + "/art/shield.png")
shield(1).save(here + "/art/shield_g.png")
