"""The achievements page's hall (AchievementsPanel.Wall.cs, mockups/achievements-layout option B), Art/Ui, all shown at 2x:

- banner_rod, and the banner on it: banner_cloth (72 px wide as shown, cut to the length it hangs), banner_roll (the part not
  unrolled yet, at its end) and banner_tail (a finished one's point). These are grey, tinted with the skill's colour in C#;
  what stays gold lies over them: banner_cloth_trim, banner_roll_caps, banner_tail_hem.
- banner_ghost: the outline of the part still to come, repeated downwards.
- trophy_shield and trophy_shield_done: the board a monster hangs on; gold-edged once its achievement is unlocked."""
import os

from PIL import Image

W, H = 36, 128  # the cloth; 128 rows cover the longest banner (five steps: 118)
GOLD, GOLD_L, GOLD_D = (217, 173, 85, 255), (243, 205, 117, 255), (138, 106, 44, 255)
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
SHADES, FOLDS = (.40, .50, .60, .70), (1.6, 1.2, 1.9, 2.5, 2.8, 2.3, 1.7, 1.3, 1.8, 2.2, 2.0, 1.6)


def grey(k):
    v = min(255, int(255 * k + .5))
    return v, v, v, 255


def cloth():
    """Hanging cloth: soft folds, dithered between four shades; darker under the rod and at its edges."""
    im = Image.new("RGBA", (W, H))
    for y in range(H):
        for x in range(W):
            f = x / 3 + y / 80
            a = FOLDS[int(f) % 12] * (1 - f % 1) + FOLDS[(int(f) + 1) % 12] * (f % 1)
            a = max(0, min(2.99, a - (.5 if y < 4 else 0)))
            im.putpixel((x, y), grey(SHADES[int(a) + (1 if a % 1 * 16 > BAYER[y % 4][x % 4] + .5 else 0)]))
        im.putpixel((0, y), grey(.28))
        im.putpixel((W - 1, y), grey(.24))
    return im


def cloth_trim():
    """A gold thread inside each edge."""
    im = Image.new("RGBA", (W, H))
    for y in range(H):
        for x in (2, W - 3):
            im.putpixel((x, y), GOLD_D if y % 4 == 3 else GOLD)
    return im


def roll():
    """What hasn't been unrolled yet, wound up."""
    im = Image.new("RGBA", (W + 4, 9))
    for y, k in enumerate((.34, .62, .8, .74, .6, .48, .36, .24)):
        for x in range(1, W + 3):
            im.putpixel((x, y), grey(k * (.93 if (x + y) % 5 == 0 else 1)))
    return im


def roll_caps():
    """Its gold ends, and its shadow (the last row)."""
    im = Image.new("RGBA", (W + 4, 9))
    for y in range(1, 7):
        for x in (0, W + 3):
            im.putpixel((x, y), GOLD_L if y < 3 else GOLD if y < 5 else GOLD_D)
    for x in range(2, W + 2):
        im.putpixel((x, 8), (0, 0, 0, 90))
    return im


def tail(hem):
    """A finished banner's end: a point; hem: its gold hem and fringe."""
    im, base = Image.new("RGBA", (W, 16)), cloth()
    for x in range(W):
        d = int(10 - abs(x - (W - 1) / 2) * 10 / (W / 2))
        if not hem:
            for y in range(d + 1):
                im.putpixel((x, y), base.getpixel((x, y + 60)))
            continue
        for i, g in enumerate((GOLD_L, GOLD, GOLD_D if x % 2 else GOLD)):
            im.putpixel((x, d + 1 + i), g)
        if x % 2:
            im.putpixel((x, d + 4), GOLD_D)
    return im


def rod():
    im = Image.new("RGBA", (W + 8, 6))
    for x in range(2, W + 6):
        for y, g in enumerate(((168, 112, 64), (128, 80, 44), (84, 50, 26), (44, 26, 14))):
            im.putpixel((x, y + 1), g + (255,))
    for x0 in (0, W + 5):
        for x in range(3):
            for y in range(6):
                if x == 1 or y not in (0, 5):
                    im.putpixel((x0 + x, y), GOLD_L if y < 2 else GOLD if y < 4 else GOLD_D)
    return im


def ghost():
    im = Image.new("RGBA", (W, 4), (8, 7, 8, 128))
    for x in (0, W - 1):
        for y in range(4):
            im.putpixel((x, y), (168, 151, 126, 90) if y < 2 else (0, 0, 0, 0))
    return im


def shield(done):
    w, h = 64, 68
    im = Image.new("RGBA", (w, h))
    half = [30 if y < 34 else 30 * max(0, 1 - ((y - 34) / 33) ** 2) ** .5 for y in range(h)]

    def inside(x, y, d):
        return 0 <= y < h and y >= 2 + d + (3 if abs(x - 31.5) > 22 else 0) and abs(x - 31.5) <= half[min(h - 1, y + d)] - d

    for y in range(h):
        for x in range(w):
            if not inside(x, y, 0):
                continue
            if not inside(x, y, 1):
                c = (30, 18, 10, 255)
            elif not inside(x, y, 4):
                c = (GOLD_L if y < 14 else GOLD if y < 44 else GOLD_D) if done else (104, 72, 44, 255) if y < 40 else (78, 52, 32, 255)
            else:  # upright boards
                k = (.78, .7, .84)[x // 9 % 3] * (.62 if x % 9 == 0 else 1) * (.9 if (x * 7 + y // 5 * 3) % 11 == 0 else 1)
                c = tuple(int(v * k * (1 if done else .72)) for v in (122, 78, 46)) + (255,)
            im.putpixel((x, y), c)
    return im


def achievement_hall(d):
    for name, im in (("banner_rod", rod()), ("banner_cloth", cloth()), ("banner_cloth_trim", cloth_trim()), ("banner_roll", roll()),
                     ("banner_roll_caps", roll_caps()), ("banner_tail", tail(False)), ("banner_tail_hem", tail(True)), ("banner_ghost", ghost()),
                     ("trophy_shield", shield(False)), ("trophy_shield_done", shield(True))):
        im.save(os.path.join(d, name + ".png"))
