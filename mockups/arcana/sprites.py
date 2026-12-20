# Placeholder sprites for the Arcana mockup only (real art goes through Tools/ArtGen).
# Run from this folder: python3 sprites.py
import math, random
from PIL import Image, ImageDraw
O = (20, 14, 10, 255)
def new(w=32, h=32): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)
VIO = (150, 110, 230, 255); VIOL = (205, 180, 255, 255)

def spark(d, x, y, c=(255, 250, 220, 255)):
    d.point([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=c)

# Skill icon: a crystal orb on a stand, with sparks
im = new(); d = ImageDraw.Draw(im)
d.polygon([(9, 29), (23, 29), (20, 23), (12, 23)], fill=(120, 85, 50, 255), outline=O)
d.ellipse([7, 4, 25, 22], fill=VIO, outline=O)
d.ellipse([10, 7, 22, 19], fill=VIOL)
d.ellipse([12, 9, 17, 13], fill=(250, 245, 255, 255))
spark(d, 4, 5); spark(d, 28, 10); spark(d, 26, 2)
im.save('arcana.png')

# Spell icons
def cloud(d, x, y):
    for cx, cy, r in ((x, y, 5), (x + 6, y - 2, 6), (x + 12, y, 5)): d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(220, 230, 240, 255), outline=O)
    d.rectangle([x - 4, y, x + 16, y + 4], fill=(220, 230, 240, 255)); d.line([x - 5, y + 5, x + 17, y + 5], fill=O)

im = new(); d = ImageDraw.Draw(im)  # Hydrate Plots: rain cloud over a sprout
cloud(d, 9, 8)
for x, y in ((8, 16), (14, 19), (20, 16), (24, 20)): d.line([x, y, x - 1, y + 3], fill=(90, 160, 230, 255), width=2)
d.rectangle([4, 27, 28, 30], fill=(110, 75, 45, 255), outline=O)
d.line([16, 27, 16, 21], fill=(80, 150, 60, 255), width=2); d.polygon([(16, 22), (11, 19), (14, 24)], fill=(110, 180, 80, 255), outline=O); d.polygon([(16, 22), (21, 19), (18, 24)], fill=(110, 180, 80, 255), outline=O)
im.save('sp_hydrate.png')

im = new(); d = ImageDraw.Draw(im)  # Kindle the Forge: flame over an anvil
d.polygon([(16, 2), (24, 14), (21, 20), (11, 20), (8, 14)], fill=(230, 100, 40, 255), outline=O)
d.polygon([(16, 8), (20, 15), (18, 19), (14, 19), (12, 15)], fill=(250, 200, 80, 255))
d.polygon([(4, 21), (28, 21), (24, 25), (20, 25), (21, 29), (11, 29), (12, 25), (8, 25)], fill=(110, 110, 120, 255), outline=O)
im.save('sp_kindle.png')

im = new(); d = ImageDraw.Draw(im)  # Alchemy: transmutation circle with an alembic
d.ellipse([2, 2, 30, 30], outline=VIO, width=2); d.ellipse([6, 6, 26, 26], outline=sh(VIO, .7))
for k in range(3):
    a = k * 2 * math.pi / 3 - math.pi / 2; d.line([16, 16, 16 + 13 * math.cos(a), 16 + 13 * math.sin(a)], fill=sh(VIO, .7))
d.ellipse([10, 14, 22, 26], fill=(200, 225, 235, 255), outline=O); d.chord([11, 15, 21, 25], 0, 180, fill=(240, 190, 60, 255))
d.rectangle([14, 8, 18, 15], fill=(200, 225, 235, 255), outline=O); d.line([18, 9, 24, 6], fill=O, width=2)
im.save('sp_alchemy.png')

im = new(); d = ImageDraw.Draw(im)  # Fair Winds: sail and gusts
d.line([18, 3, 18, 27], fill=(110, 75, 45, 255), width=2)
d.polygon([(19, 4), (28, 22), (19, 22)], fill=(235, 225, 200, 255), outline=O)
d.polygon([(6, 25), (28, 25), (24, 30), (9, 30)], fill=(130, 90, 55, 255), outline=O)
for y in (8, 13, 18): d.arc([1, y - 3, 14, y + 3], 200, 340, fill=(170, 220, 240, 255), width=2)
im.save('sp_winds.png')

im = new(); d = ImageDraw.Draw(im)  # Scrying: an eye in an orb
d.ellipse([4, 4, 28, 28], fill=(60, 110, 150, 255), outline=O)
d.ellipse([8, 11, 24, 21], fill=(235, 240, 245, 255), outline=O); d.ellipse([13, 12, 19, 20], fill=(40, 120, 90, 255)); d.ellipse([15, 14, 17, 18], fill=O)
spark(d, 9, 7); spark(d, 24, 25)
im.save('sp_scry.png')

im = new(); d = ImageDraw.Draw(im)  # Quicken Roots: glowing roots and a seedling
d.rectangle([2, 18, 30, 30], fill=(100, 70, 45, 255), outline=O)
for p in ([(16, 18), (12, 23), (7, 26)], [(16, 18), (20, 24), (26, 27)], [(16, 18), (16, 28)]): d.line(p, fill=(150, 230, 140, 255), width=1)
d.line([16, 18, 16, 9], fill=(80, 150, 60, 255), width=2); d.polygon([(16, 10), (9, 5), (13, 12)], fill=(110, 180, 80, 255), outline=O); d.polygon([(16, 10), (23, 5), (19, 12)], fill=(110, 180, 80, 255), outline=O)
spark(d, 6, 8, (190, 255, 170, 255)); spark(d, 26, 12, (190, 255, 170, 255))
im.save('sp_roots.png')

# Reserve icons (small): water drop, ember, gust
im = new(); d = ImageDraw.Draw(im)
d.polygon([(16, 3), (25, 18), (7, 18)], fill=(90, 160, 230, 255)); d.ellipse([7, 11, 25, 29], fill=(90, 160, 230, 255), outline=O); d.line([16, 3, 7, 18], fill=O); d.line([16, 3, 25, 18], fill=O)
d.ellipse([11, 16, 15, 22], fill=(200, 230, 255, 255)); im.save('res_water.png')

# Sanctum backdrop strip: violet stone, rune circle on the floor, a water basin, floating motes
random.seed(7)
W, H = 1600, 150
bg = Image.new('RGBA', (W, H), (30, 26, 40, 255)); d = ImageDraw.Draw(bg)
for y in range(0, 112, 12):
    off = 0 if (y // 12) % 2 == 0 else 13
    for x in range(-off, W, 26):
        c = random.choice([(48, 42, 62), (44, 38, 58), (54, 48, 68), (40, 36, 52)])
        d.rectangle([x, y, x + 25, y + 11], fill=c + (255,), outline=(26, 22, 34, 255))
d.rectangle([0, 112, W, H], fill=(40, 36, 52, 255)); d.line([0, 112, W, 112], fill=(70, 62, 90, 255), width=2)
for x in range(0, W, 40): d.line([x, 112, x - 20, H], fill=(32, 28, 42, 255))
# arched windows with night sky
for wx in (120, 420, 1140, 1440):
    d.rectangle([wx, 22, wx + 44, 86], fill=(20, 30, 60, 255), outline=O); d.pieslice([wx, 0, wx + 44, 44], 180, 360, fill=(20, 30, 60, 255), outline=O)
    d.line([wx + 22, 10, wx + 22, 86], fill=(60, 50, 40, 255), width=2); d.line([wx, 50, wx + 44, 50], fill=(60, 50, 40, 255), width=2)
    for _ in range(5): d.point((wx + random.randint(3, 41), random.randint(12, 80)), fill=(230, 230, 255, 255))
# rune circle on the floor (centre) with a pillar of light
cx = W // 2
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
g.polygon([(cx - 60, 128), (cx - 34, 0), (cx + 34, 0), (cx + 60, 128)], fill=(170, 130, 255, 50)); bg = Image.alpha_composite(bg, glow); d = ImageDraw.Draw(bg)
d.ellipse([cx - 110, 114, cx + 110, 146], outline=VIOL, width=2); d.ellipse([cx - 86, 119, cx + 86, 141], outline=VIO)
for k in range(10):
    a = k * math.pi / 5; x = cx + 98 * math.cos(a); y = 130 + 14 * math.sin(a); d.rectangle([x - 2, y - 1, x + 2, y + 1], fill=VIOL)
# floating glyph stones round the pillar
for k, c in enumerate([(90, 160, 230), (230, 100, 40), (110, 180, 80), (200, 220, 240), (240, 190, 60)]):
    x = cx - 80 + k * 40; y = 40 + (k % 2) * 26
    d.polygon([(x, y - 8), (x + 7, y), (x, y + 8), (x - 7, y)], fill=c + (255,), outline=O); d.point((x, y), fill=(255, 255, 255, 255))
# lectern with open book (left) and stone water basin (right)
L = cx - 260
d.rectangle([L + 18, 84, L + 26, 114], fill=(90, 62, 38, 255), outline=O); d.polygon([(L, 72), (L + 44, 72), (L + 40, 86), (L + 4, 86)], fill=(120, 85, 50, 255), outline=O)
d.rectangle([L + 6, 66, L + 21, 74], fill=(235, 225, 200, 255), outline=O); d.rectangle([L + 23, 66, L + 38, 74], fill=(235, 225, 200, 255), outline=O)
R = cx + 220
d.rectangle([R + 22, 92, R + 34, 114], fill=(100, 96, 110, 255), outline=O); d.ellipse([R, 76, R + 56, 98], fill=(100, 96, 110, 255), outline=O); d.ellipse([R + 5, 79, R + 51, 91], fill=(90, 160, 230, 255))
for k in range(4): d.line([R + 14 + k * 9, 70 - k % 2 * 6, R + 14 + k * 9, 62 - k % 2 * 6], fill=(150, 200, 255, 255))
# shelves of crystals and books both sides
for sx in (240, 560, 960, 1260):
    for sy in (52, 84):
        d.rectangle([sx, sy, sx + 110, sy + 3], fill=(100, 72, 48, 255), outline=O)
        x = sx + 4
        while x < sx + 100:
            if random.random() < .5:
                w = random.choice([4, 5, 6]); h = random.choice([12, 15, 18]); c = random.choice([(120, 50, 50), (50, 80, 120), (70, 100, 60), (110, 90, 50), (90, 60, 120)])
                d.rectangle([x, sy - h, x + w, sy - 1], fill=c + (255,), outline=O)
            else:
                w = 7; h = random.choice([8, 11]); c = random.choice([VIOL[:3], (150, 220, 255), (255, 180, 120)])
                d.polygon([(x, sy - 1), (x + w // 2, sy - h), (x + w, sy - 1)], fill=c + (255,), outline=O)
            x += w + random.choice([1, 2, 4])
# motes
for _ in range(90):
    x, y = random.randint(0, W), random.randint(4, 108); d.point((x, y), fill=random.choice([VIOL, (180, 220, 255, 255), (255, 240, 200, 255)]))
bg.save('bg_arcana.png')
