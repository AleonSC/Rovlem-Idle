# Builds sea_chart_bg.png: the world map in a wider sea, for the Expeditions chart. Run: python3 make_chart.py
import random, os
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
src = Image.open(os.path.join(here, '..', '..', 'Assets', 'Resources', 'Art', 'Ui', 'world_map.png')).convert('RGBA')
W, H, ox, oy = 240, 170, 20, 10
deep = (18, 38, 66); mid = (24, 50, 84); crest = (52, 86, 122)
im = Image.new('RGBA', (W, H), deep)
rnd = random.Random(7)
px = im.load()
for y in range(H):
    for x in range(W):
        if rnd.random() < 0.18: px[x, y] = mid
# little wave crests
for _ in range(140):
    x, y = rnd.randrange(W - 3), rnd.randrange(H)
    for i in range(3): px[x + i, y] = crest
# fade the map's own sea edge into the open sea
im.alpha_composite(src, (ox, oy))
px = im.load()
for y in range(H):
    for x in range(W):
        inside = ox <= x < ox + 200 and oy <= y < oy + 150
        if not inside: continue
        d = min(x - ox, ox + 199 - x, y - oy, oy + 149 - y)
        if d < 6:
            r, g, b, a = px[x, y]
            t = (6 - d) / 6 * 0.6
            px[x, y] = (int(r + (deep[0] - r) * t), int(g + (deep[1] - g) * t), int(b + (deep[2] - b) * t), 255)
im.save(os.path.join(here, 'sea_chart_bg.png'))
