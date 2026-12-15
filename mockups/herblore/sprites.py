# Placeholder sprites for the Herblore mockup only (real art goes through Tools/ArtGen).
# Run from this folder: python3 sprites.py
import random
from PIL import Image, ImageDraw
O = (20, 14, 10, 255)
GL = (200, 225, 235, 255)   # glass
GD = (120, 150, 165, 255)   # glass shade
CORK = (150, 105, 60, 255)

def new(w=32, h=32): return Image.new('RGBA', (w, h), (0, 0, 0, 0))

def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)

def flask(liq, name, fill=0.6, shape='round'):
    im = new(); d = ImageDraw.Draw(im)
    if shape == 'round':
        d.ellipse([7, 11, 25, 29], fill=GL, outline=O)
        top = 11 + int(18 * (1 - fill))
        mask = new(); md = ImageDraw.Draw(mask); md.ellipse([8, 12, 24, 28], fill=(255, 255, 255, 255))
        liqim = new(); ld = ImageDraw.Draw(liqim); ld.rectangle([0, top, 31, 31], fill=liq); ld.rectangle([0, top, 31, top], fill=shade(liq, 1.35))
        im.paste(liqim, (0, 0), Image.composite(liqim, new(), mask))
        d.rectangle([13, 5, 19, 12], fill=GL, outline=O)
        d.rectangle([12, 2, 20, 5], fill=CORK, outline=O)
        d.point([(11, 16), (11, 17), (12, 15)], fill=(255, 255, 255, 255))
    else:  # tall vial
        d.rectangle([11, 8, 21, 29], fill=GL, outline=O)
        top = 9 + int(20 * (1 - fill))
        if fill: d.rectangle([12, top, 20, 28], fill=liq); d.line([12, top, 20, top], fill=shade(liq, 1.35))
        d.rectangle([12, 3, 20, 7], fill=CORK, outline=O)
        d.line([13, 11, 13, 20], fill=(255, 255, 255, 255))
    im.save(name + '.png')

# Empty vial and vial of water
flask((0, 0, 0, 0), 'vial', 0, 'tall')
flask((90, 140, 210, 255), 'vial_water', 0.7, 'tall')
# Potions: combat (warm), skilling (cool)
P = {
 'pot_nettle': (110, 160, 60, 255), 'pot_berry': (190, 50, 80, 255), 'pot_bark': (150, 110, 60, 255),
 'pot_mint': (90, 210, 160, 255), 'pot_lavender': (160, 120, 210, 255), 'pot_glowcap': (230, 140, 40, 255),
 'pot_starbloom': (250, 230, 120, 255), 'pot_sage': (120, 170, 120, 255), 'pot_thyme': (80, 190, 220, 255),
 'pot_moonleaf': (170, 200, 250, 255), 'pot_ash': (110, 110, 120, 255),
}
for n, c in P.items(): flask(c, n)

# Skill icon: mortar and pestle with a leaf
im = new(); d = ImageDraw.Draw(im)
d.line([20, 3, 13, 17], fill=O, width=5); d.line([20, 3, 13, 17], fill=(190, 180, 165, 255), width=3)
d.pieslice([4, 6, 28, 30], 0, 180, fill=(150, 140, 128, 255), outline=O)
d.rectangle([4, 17, 28, 19], fill=(175, 165, 150, 255), outline=O)
d.rectangle([11, 27, 21, 29], fill=(120, 110, 100, 255), outline=O)
d.polygon([(6, 16), (3, 8), (11, 13)], fill=(100, 170, 70, 255), outline=O)
d.polygon([(25, 16), (29, 9), (21, 13)], fill=(80, 150, 60, 255), outline=O)
im.save('herblore.png')

# Potion-belt icon for the top bar
im = new(); d = ImageDraw.Draw(im)
d.rectangle([1, 18, 30, 24], fill=(120, 80, 45, 255), outline=O)
for x, c in ((3, P['pot_berry']), (12, P['pot_thyme']), (21, P['pot_glowcap'])):
    d.rectangle([x, 8, x + 7, 22], fill=GL, outline=O); d.rectangle([x + 1, 13, x + 6, 21], fill=c); d.rectangle([x + 1, 5, x + 6, 8], fill=CORK, outline=O)
d.rectangle([1, 18, 30, 20], fill=(140, 95, 55, 255), outline=O)
im.save('potions.png')

# Apothecary backdrop strip, 432x150 like the others
random.seed(4)
W, H = 1600, 150
bg = Image.new('RGBA', (W, H), (34, 30, 36, 255)); d = ImageDraw.Draw(bg)
for y in range(0, 118, 10):
    off = 0 if (y // 10) % 2 == 0 else 11
    for x in range(-off, W, 22):
        c = random.choice([(58, 52, 58), (52, 47, 54), (64, 58, 62), (48, 44, 50)])
        d.rectangle([x, y, x + 21, y + 9], fill=c + (255,), outline=(30, 26, 32, 255))
d.rectangle([0, 118, W, H], fill=(70, 52, 38, 255))
for x in range(0, W, 18): d.line([x, 118, x, H], fill=(52, 38, 28, 255))
d.line([0, 118, W, 118], fill=(95, 72, 50, 255), width=2)
# hanging herb bundles
for x in range(14, W, 34):
    d.line([x, 0, x, 8], fill=(120, 100, 70, 255))
    g = random.choice([(90, 150, 70), (110, 170, 80), (150, 120, 190), (80, 130, 90)])
    d.polygon([(x - 5, 8), (x + 5, 8), (x + 1, 24), (x - 1, 24)], fill=g + (255,), outline=O)
    d.rectangle([x - 2, 7, x + 2, 10], fill=(170, 130, 70, 255))
# shelves with jars, both sides
for sx in (20, 160, 300, 440, 580, 900, 1040, 1180, 1320, 1460):
    for sy in (40, 72):
        d.rectangle([sx, sy, sx + 112, sy + 3], fill=(110, 80, 50, 255), outline=O)
        x = sx + 4
        while x < sx + 104:
            w = random.choice([7, 9, 11]); h = random.choice([10, 13, 16])
            c = random.choice(list(P.values()))
            d.rectangle([x, sy - h, x + w, sy - 1], fill=GL, outline=O)
            d.rectangle([x + 1, sy - h + 4, x + w - 1, sy - 2], fill=c)
            d.rectangle([x + 2, sy - h - 2, x + w - 2, sy - h], fill=CORK)
            x += w + random.choice([2, 4, 6])
# cauldron on a fire, centre
cx = W // 2
for i, c in enumerate([(150, 40, 30), (220, 90, 40), (245, 170, 60), (255, 235, 150)]):
    s = 1 - i * .22; d.polygon([(cx - 26 * s, 128), (cx, 92 - 0 * s + i * 6), (cx + 26 * s, 128)], fill=c + (255,))
d.ellipse([cx - 34, 76, cx + 34, 122], fill=(40, 40, 44, 255), outline=O)
d.ellipse([cx - 30, 74, cx + 30, 86], fill=(90, 200, 120, 255), outline=O)
d.rectangle([cx - 36, 73, cx + 36, 77], fill=(60, 60, 66, 255), outline=O)
for bx, by, r in ((cx - 12, 64, 4), (cx + 6, 56, 3), (cx - 2, 44, 5), (cx + 14, 36, 3), (cx - 8, 28, 2)):
    d.ellipse([bx - r, by - r, bx + r, by + r], outline=(150, 230, 170, 255))
# table with mortar on the right
T=cx+120
d.rectangle([T, 100, T+90, 104], fill=(120, 85, 50, 255), outline=O)
d.rectangle([T+6, 104, T+10, 118], fill=(90, 62, 38, 255)); d.rectangle([T+80, 104, T+84, 118], fill=(90, 62, 38, 255))
d.pieslice([T+20, 86, T+44, 104], 180, 360, fill=(150, 140, 128, 255), outline=O)
d.line([T+38, 78, T+30, 94], fill=(190, 180, 165, 255), width=3)
bg.save('bg_herblore.png')
