"""The drawer fronts for the mockup, in the cabinet's own wood. python3 make.py"""
from PIL import Image, ImageDraw
import random
def drawer(name, lit):
    w, h = 44, 19; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); r = random.Random(4)
    base = ['#663322', '#773a22', '#703520', '#7c4026'] if lit else ['#4a2618', '#522b1a', '#4c2717', '#573019']
    for y in range(h):
        x = 0
        while x < w:
            n = r.randint(5, 14); d.line([(x, y), (x+n, y)], fill=r.choice(base)); x += n
    d.rectangle([0, 0, w-1, h-1], outline='#221108')
    d.line([(1, 1), (w-2, 1)], fill='#bb7733' if lit else '#8a5428'); d.line([(1, 1), (1, h-2)], fill='#995522' if lit else '#6e401f')
    d.line([(1, h-2), (w-2, h-2)], fill='#3a1c0f'); d.line([(w-2, 2), (w-2, h-2)], fill='#3a1c0f')
    im.save(name)
drawer('drawer.png', False); drawer('drawer_lit.png', True)
