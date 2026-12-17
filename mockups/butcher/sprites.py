# Placeholder sprites for the Butchery mockup only (real art goes through Tools/ArtGen).
# Run from this folder: python3 sprites.py
from PIL import Image, ImageDraw
O = (20, 14, 10, 255)
BONE = (235, 225, 200, 255)
def new(): return Image.new('RGBA', (32, 32), (0, 0, 0, 0))
def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)

def raw(name, c, fat=(240, 225, 215, 255), big=False):
    im = new(); d = ImageDraw.Draw(im)
    box = [4, 8, 28, 26] if big else [6, 10, 26, 25]
    d.ellipse(box, fill=c, outline=O)
    d.ellipse([box[0]+3, box[1]+3, box[2]-6, box[3]-6], fill=sh(c, 1.15))
    d.arc([box[0]+4, box[1]+4, box[2]-3, box[3]-2], 200, 330, fill=fat, width=2)
    d.rectangle([box[2]-2, 14, 30, 17], fill=BONE, outline=O)
    d.ellipse([27, 11, 31, 15], fill=BONE, outline=O); d.ellipse([27, 16, 31, 20], fill=BONE, outline=O)
    im.save(name + '.png')

def leg(name, c):  # poultry drumstick
    im = new(); d = ImageDraw.Draw(im)
    d.ellipse([4, 5, 21, 22], fill=c, outline=O); d.ellipse([7, 8, 15, 15], fill=sh(c, 1.2))
    d.line([18, 19, 26, 27], fill=O, width=5); d.line([18, 19, 26, 27], fill=BONE, width=3)
    d.ellipse([24, 23, 29, 28], fill=BONE, outline=O); d.ellipse([26, 25, 31, 30], fill=BONE, outline=O)
    im.save(name + '.png')

def plate(name, c, garnish=(90, 160, 70, 255), gold=False):
    im = new(); d = ImageDraw.Draw(im)
    d.ellipse([2, 14, 30, 30], fill=(215, 215, 220, 255), outline=O); d.ellipse([5, 17, 27, 27], fill=(240, 240, 245, 255))
    d.ellipse([7, 8, 25, 25], fill=c, outline=O); d.ellipse([10, 10, 18, 16], fill=sh(c, 1.3))
    d.rectangle([20, 16, 23, 19], fill=garnish); d.point([(12, 20), (16, 22)], fill=garnish)
    if gold: d.point([(9, 9), (22, 11), (15, 7), (24, 20)], fill=(255, 240, 140, 255))
    im.save(name + '.png')

def cleaver(name):
    im = new(); d = ImageDraw.Draw(im)
    d.polygon([(4, 6), (22, 6), (24, 20), (4, 20)], fill=(190, 195, 205, 255), outline=O)
    d.line([5, 18, 23, 18], fill=(240, 245, 250, 255)); d.ellipse([7, 8, 10, 11], fill=O)
    d.rectangle([22, 10, 30, 14], fill=(120, 75, 40, 255), outline=O)
    im.save(name + '.png')

POULTRY = (235, 175, 150, 255); DUCK = (200, 110, 95, 255); GAME = (190, 95, 90, 255)
RED = (190, 60, 60, 255); PINK = (230, 140, 140, 255); DARK = (150, 45, 50, 255); GOLD = (230, 190, 80, 255)
leg('raw_chicken', POULTRY); leg('raw_duck', DUCK); leg('raw_rabbit', GAME)
raw('raw_goat', RED); raw('raw_mutton', (205, 85, 80, 255)); raw('raw_pork', PINK)
raw('raw_beef', DARK, big=True); raw('raw_yak', (125, 40, 45, 255), big=True); raw('raw_golden_mutton', GOLD, fat=(255, 245, 190, 255))
plate('roast_chicken', (200, 130, 60, 255)); plate('roast_duck', (170, 85, 45, 255)); plate('rabbit_stew', (150, 95, 55, 255))
plate('goat_curry', (200, 120, 40, 255)); plate('mutton_chop', (150, 80, 50, 255)); plate('pork_roast', (190, 110, 70, 255))
plate('beef_steak', (120, 60, 40, 255)); plate('yak_stew', (110, 70, 45, 255)); plate('golden_roast', (220, 170, 60, 255), gold=True)
cleaver('cleaver')
