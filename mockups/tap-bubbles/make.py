"""Mockup: tap the Fishing water (behind the node cards) and bubbles rise from the tap and pop at the surface.
Run: python3 mockups/tap-bubbles/make.py  (scene at 432x150 px, shown x3)."""
import math, random, os
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
OUT = os.path.dirname(__file__)
W, H, Z = 432, 150, 3
SURFACE = 10           # scene px: bubbles pop here (UnderwaterFish.TopY)
FPS_MS = 80            # as the living loop
random.seed(4)

bg = Image.open(os.path.join(ROOT, 'mockups/fishing-spots-living/coast.gif'))
frames_bg = []
for i in range(bg.n_frames):
    bg.seek(i); frames_bg.append(bg.convert('RGBA').resize((W, H), Image.NEAREST))

def item(n, px, dark=False):
    im = Image.open(os.path.join(ROOT, 'Assets/Resources/Art/Items', n + '.png')).convert('RGBA').resize((px, px), Image.NEAREST)
    if dark:
        r, g, b, a = im.split(); im = Image.merge('RGBA', (r.point(lambda v: int(v*.62)), g.point(lambda v: int(v*.68)), b.point(lambda v: int(v*.75)), a))
    return im
fish = [dict(im=item('raw_shrimp', 16, True), x=300, y=40, vx=-6), dict(im=item('raw_mackerel', 16, True), x=60, y=70, vx=5),
        dict(im=item('raw_mackerel', 32), x=330, y=80, vx=-9), dict(im=item('raw_shrimp', 32), x=40, y=95, vx=8)]

# Two node cards over the water (the taps land in the gaps around them).
CARDS = [(150, 24, 222, 126), (240, 24, 312, 126)]

# Bubble sprites, radius 1..3: rim, faint fill, one highlight pixel.
RIM, FILL, HI = (205, 240, 255, 210), (190, 235, 255, 45), (255, 255, 255, 255)
def bubble(r):
    s = 2*r + 1; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); p = im.load()
    for y in range(s):
        for x in range(s):
            d = math.hypot(x - r, y - r)
            if d <= r + .35: p[x, y] = RIM if d > r - .75 else FILL
    if r == 1: p[1, 1] = FILL; p[0, 0] = (0, 0, 0, 0); p[2, 0] = (0, 0, 0, 0); p[0, 2] = (0, 0, 0, 0); p[2, 2] = (0, 0, 0, 0)
    else: p[r - r//2, r - r//2] = HI
    return im
BUB = {r: bubble(r) for r in (1, 2, 3, 4)}
def pop(k):  # 2 frames: four specks flying out
    im = Image.new('RGBA', (9, 9), (0, 0, 0, 0)); p = im.load(); d = 2 + 2*k
    for dx, dy in ((-d, 0), (d, 0), (0, -d), (0, d)):
        if 0 <= 4+dx < 9 and 0 <= 4+dy < 9: p[4+dx, 4+dy] = (225, 248, 255, 200 - 90*k)
    return im

# Taps: (frame, x, y). One lone tap, then a quick double tap, then one near the bed.
TAPS = [(4, 90, 105), (40, 380, 70), (46, 372, 92), (70, 230, 138)]
N = 96
bubbles = []
for f0, tx, ty in TAPS:
    n = random.randint(4, 6)
    for i in range(n):
        r = 4 if i == 0 else random.choice((2, 2, 3, 3, 4))
        bubbles.append(dict(t0=f0 + (0 if i == 0 else random.randint(0, 5)), x=tx + random.uniform(-3, 3), y=ty + random.uniform(-2, 2),
                            r=r, v=10 + 5*r + random.uniform(-3, 3), wob=random.uniform(.6, 1.6), ph=random.uniform(0, 6.3)))

def frame(f):
    im = frames_bg[f % len(frames_bg)].copy(); t = f * FPS_MS / 1000
    for fi in fish:
        x = fi['x'] + fi['vx']*t; img = fi['im'] if fi['vx'] < 0 else fi['im'].transpose(Image.FLIP_LEFT_RIGHT)
        im.alpha_composite(img, (int(x), int(fi['y'] + math.sin(t*1.7 + fi['x'])*1.5)))
    for b in bubbles:
        age = (f - b['t0']) * FPS_MS / 1000
        if age < 0: continue
        y = b['y'] - b['v']*age - 4*age*age          # rise, speeding up a little
        x = b['x'] + math.sin(age*5*b['wob'] + b['ph']) * (0.6 + .4*b['r'])
        if y - b['r'] > SURFACE:
            s = BUB[b['r']] if age > .08 else BUB[max(1, b['r'] - 1)]   # grows out of the tap
            im.alpha_composite(s, (int(round(x)) - s.width//2, int(round(y)) - s.height//2))
        else:
            k = int((SURFACE - (y - b['r'])) / (b['v'] * FPS_MS / 1000))  # frames since it reached the surface
            if k < 2: im.alpha_composite(pop(k), (int(round(x)) - 4, SURFACE - 4))
    # Node cards (plain stand-ins: frosted dark panel, gold edge).
    d = ImageDraw.Draw(im, 'RGBA')
    for x0, y0, x1, y1 in CARDS:
        d.rectangle((x0, y0, x1, y1), fill=(22, 26, 30, 215), outline=(201, 162, 74, 255))
        d.rectangle((x0+1, y0+1, x1-1, y1-1), outline=(120, 92, 40, 255))
    big = im.resize((W*Z, H*Z), Image.NEAREST)
    d = ImageDraw.Draw(big, 'RGBA')
    for i, (x0, y0, x1, y1) in enumerate(CARDS):
        big.alpha_composite(item(['raw_shrimp', 'raw_mackerel'][i], 96), ((x0+x1)*Z//2 - 48, y0*Z + 40))
        d.text(((x0+x1)*Z//2, y1*Z - 40), ['Shrimp Spot', 'Mackerel Spot'][i], fill=(240, 220, 170, 255), anchor='mm', font_size=20)
    for f0, tx, ty in TAPS:   # the finger (mockup only)
        if 0 <= f - f0 < 4:
            rr = 14 + 6*(f - f0); a = 220 - 50*(f - f0)
            d.ellipse((tx*Z-rr, ty*Z-rr, tx*Z+rr, ty*Z+rr), outline=(255, 255, 255, a), width=3)
    return big

frs = [frame(f).convert('RGB') for f in range(N)]
frs[0].save(os.path.join(OUT, 'tap-bubbles.gif'), save_all=True, append_images=frs[1:], duration=FPS_MS, loop=0)
# Still strip: the first tap's bubbles at 4 moments, cropped round it.
CW = 110*Z
strip = Image.new('RGB', (4*CW + 30, H*Z), (15, 15, 17))
for i, f in enumerate((5, 11, 20, 30)):
    strip.paste(frs[f].crop((35*Z, 0, 35*Z + CW, H*Z)), (i*(CW + 10), 0))
strip.save(os.path.join(OUT, 'stages.png'))
frs[22].save(os.path.join(OUT, 'frame.png'))
print('ok')
