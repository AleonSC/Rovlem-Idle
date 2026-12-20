"""Mockup sprites for the Construction unlock: the ruined shack room, its map art and some real game sprites.
The real ones would go through Tools/ArtGen (art/construction.py). Run: python3 sprites.py"""
import os, random, shutil, sys
D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(D, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'Tools', 'ArtGen'))
from PIL import Image, ImageDraw
from art.core import hexc, shade, render, STYLES
from art import construction as K

ART = os.path.join(ROOT, 'Assets', 'Resources', 'Art')
for sub, names in (('Items', ['plank', 'nails_bronze', 'wooden_stool', 'crate', 'plain_table', 'log_normal', 'bar_bronze']),
                   ('Skills', ['construction', 'cartography', 'home', 'smithing', 'cooking', 'crafting', 'fletching'])):
    for n in names:
        p = os.path.join(ART, sub, n + '.png')
        if os.path.exists(p): shutil.copy(p, os.path.join(D, n + '.png'))

RW, RH, WH = K.RW, K.RH, K.WALL_H


def shack(stage=0):
    """The Hall's planks, ruined: gaps onto the night, a hole in the roof, a broken floor, cobwebs, rubble.
    stage 1 = the floor mended (first repair done)."""
    rng = random.Random('shack')
    img = K.room_hall(random.Random('room_hall')).copy()
    d = ImageDraw.Draw(img)
    night, star = hexc('#1a2438'), hexc('#c8d4f0')
    # grime: darker, patchy
    for _ in range(500):
        x, y = rng.randrange(RW), rng.randrange(WH)
        d.point((x, y), fill=shade(img.getpixel((x, y)), 0.75))
    # missing / broken planks: the night shows through
    for x, top, bot in ((40, 6, 30), (48, 12, 26), (136, 4, 20), (192, 14, 34), (200, 8, 28), (232, 4, 16)):
        d.rectangle([x, top, x + 6, bot], fill=night)
        d.polygon([(x, bot), (x + 6, bot), (x + 3, bot + 3)], fill=night)  # a splintered end
        for _ in range(2):
            d.point((x + rng.randint(1, 5), rng.randint(top + 1, bot - 1)), fill=star)
    # a hole in the roof beam with moonlight falling in
    d.rectangle([96, 0, 118, 3], fill=night)
    shaft = Image.new('RGBA', (RW, RH))
    ImageDraw.Draw(shaft).polygon([(96, 0), (118, 0), (132, RH), (100, RH)], fill=(200, 215, 255, 38))
    img.alpha_composite(shaft)
    # a plank hanging loose, on a slant
    d.line([(152, 6), (166, 30)], fill=hexc('#4e3626'), width=4)
    d.line([(150, 6), (164, 30)], fill=hexc('#2a1c12'), width=1)
    # cobwebs in the corners
    web = (200, 200, 210, 90)
    for cx, sx in ((0, 1), (RW - 1, -1)):
        for i in range(0, 14, 3):
            d.line([(cx, 4 + i), (cx + sx * (14 - i), 4)], fill=web)
        d.line([(cx, 4), (cx + sx * 12, 16)], fill=web)
    if stage < 1:  # broken floorboards: dark gaps and lifted boards
        for x, w in ((60, 22), (176, 16), (220, 12)):
            d.rectangle([x, WH + 3, x + w, RH - 2], fill=hexc('#0e0a06'))
            d.line([(x - 2, WH + 2), (x + w // 2, WH - 1)], fill=hexc('#6a4a32'), width=2)
    # rubble and leaves on the floor
    for _ in range(40):
        x = rng.randrange(RW)
        d.point((x, RH - rng.randint(2, 7)), fill=rng.choice([hexc('#6a5a3a'), hexc('#7a6a4a'), hexc('#5a6a2a')]))
    return img


shack(0).save(os.path.join(D, 'shack_bg.png'))
shack(1).save(os.path.join(D, 'shack_bg1.png'))


def shack_icon(c):
    """The site's art for the map card: a sagging shack, boarded window, a hole in the roof, ivy."""
    wall, roof = hexc('#7a5a3a'), hexc('#5a4030')
    K.R(c, 6, 15, 25, 28, wall)
    for x in range(7, 25, 3):
        K.R(c, x, 15, x, 28, shade(wall, 0.75))
    K.POLY(c, [(3, 17), (15, 5), (29, 15), (26, 17), (15, 9), (6, 18)], roof)
    K.POLY(c, [(15, 5), (29, 15), (26, 17), (15, 9)], shade(roof, 0.75))
    K.POLY(c, [(6, 18), (15, 9), (26, 17)], shade(wall, 0.8))
    K.R(c, 17, 9, 20, 11, hexc('#1a2438'))  # the roof hole
    K.R(c, 9, 18, 14, 23, hexc('#1a140e'))  # window, boarded
    c.line([(9 / 32, 19 / 32), (14 / 32, 22 / 32)], hexc('#a8845a'), 1.2 / 32)
    c.line([(9 / 32, 22 / 32), (14 / 32, 19 / 32)], hexc('#a8845a'), 1.2 / 32)
    K.R(c, 17, 19, 22, 28, hexc('#1a140e'))  # door hanging open
    K.POLY(c, [(22, 19), (25, 20), (25, 29), (22, 28)], hexc('#6b4426'))
    for x, y in ((5, 22), (6, 25), (7, 20), (25, 24), (26, 27), (5, 27)):
        K.DISC(c, x, y, 1.6, hexc('#4a7a2a'))  # ivy
    K.R(c, 2, 29, 29, 30, hexc('#5a7a2a'))


render(shack_icon, STYLES['pixel']).save(os.path.join(D, 'poi_shack.png'))
print('ok')
