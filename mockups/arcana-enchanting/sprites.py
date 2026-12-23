# Placeholder sprites for the enchanting mockup only (real art goes through Tools/ArtGen).
# Run from this folder: python3 sprites.py
from PIL import Image, ImageDraw
O = (20, 14, 10, 255); PAP = (240, 226, 188, 255); PSH = (205, 182, 134, 255)
VIO = (150, 110, 230, 255); VIOL = (205, 180, 255, 255); W = (250, 245, 255, 255)
def new(): im = Image.new('RGBA', (32, 32), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def spark(d, x, y, c=W): d.point([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=c)

# Enchanting scrolls I-III: an open scroll, its rune and wax in the rank's glyph colour (Smoke, Void, Soul)
for k, col, lite in ((1, (120, 125, 145, 255), (185, 190, 205, 255)), (2, (130, 80, 215, 255), VIOL), (3, (225, 80, 130, 255), (255, 175, 200, 255))):
    im, d = new()
    d.rectangle([7, 6, 24, 25], fill=PAP, outline=O); d.line([23, 7, 23, 24], fill=PSH)
    for y in (3, 24):  # rolled ends
        d.rectangle([4, y, 27, y + 4], fill=PSH, outline=O); d.line([6, y + 1, 25, y + 1], fill=PAP)
        d.rectangle([3, y + 1, 4, y + 3], fill=col); d.rectangle([27, y + 1, 28, y + 3], fill=col)
    d.polygon([(15, 9), (20, 14), (15, 19), (10, 14)], outline=col); d.rectangle([14, 13, 16, 15], fill=col); d.point((15, 14), fill=lite)
    for i in range(k): d.rectangle([15 - (k - 1) * 2 + i * 4 - 1, 21, 15 - (k - 1) * 2 + i * 4, 22], fill=col)
    im.save('scroll_%d.png' % k)

# Arcane Residue: a heap of glowing violet dust with shards in it
im, d = new()
d.polygon([(3, 27), (7, 21), (11, 18), (15, 13), (18, 15), (22, 19), (26, 22), (29, 27)], fill=(98, 66, 170, 255), outline=O)
d.polygon([(7, 25), (11, 20), (15, 15), (18, 18), (21, 25)], fill=VIO)
d.polygon([(11, 24), (15, 18), (17, 24)], fill=VIOL)
for x, y in ((8, 23), (13, 21), (20, 22), (24, 25), (17, 25), (10, 26)): d.point((x, y), fill=W)
d.polygon([(21, 20), (23, 12), (25, 20)], fill=VIOL, outline=O)
spark(d, 8, 11, VIOL); spark(d, 17, 6); spark(d, 26, 7, VIOL); d.point([(12, 8), (22, 4), (5, 16)], fill=W)
im.save('residue.png')

# Living Ink (the Inscription well): a bottle of violet ink with a drop rising out of it
im, d = new()
d.rectangle([7, 15, 24, 28], fill=(46, 58, 92, 255), outline=O); d.rectangle([9, 19, 22, 26], fill=VIO); d.line([9, 19, 22, 19], fill=VIOL)
d.rectangle([12, 11, 19, 15], fill=(70, 86, 130, 255), outline=O); d.line([9, 17, 9, 25], fill=(120, 140, 190, 255))
d.polygon([(15, 1), (18, 6), (15, 9), (12, 6)], fill=VIOL, outline=O); spark(d, 23, 6, VIOL); spark(d, 7, 8)
im.save('living_ink.png')
