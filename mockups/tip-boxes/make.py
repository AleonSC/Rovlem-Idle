# python3 make.py: the one new sprite, you knocked out (your idle frame laid on its back under the dazed stars), into art/.
from PIL import Image
import os
here = os.path.dirname(os.path.abspath(__file__))
anim = os.path.join(here, '../../Assets/Resources/Art/Anim/')
you = Image.open(anim + 'player_creep_strip_idle.png').convert('RGBA').crop((0, 0, 48, 48))
px = you.load()
for y in range(48):
    for x in range(48):
        if px[x, y][3] < 255: px[x, y] = (0, 0, 0, 0)  # no standing shadow
lying = you.crop(you.getbbox()).rotate(90, expand=True)  # head left, face up
stun = Image.open(anim + 'player_steal_stunned.png').convert('RGBA').crop((0, 0, 48, 48))
top = you.getbbox()[1]
stars = stun.crop((0, 0, 48, max(1, top - 1)))
stars = stars.crop(stars.getbbox())
w, h = lying.size
out = Image.new('RGBA', (w + 6, h + stars.height + 3))
out.paste(stars, (0, 0), stars)
for x in range(3, w + 3):  # the shadow under you
    out.putpixel((x, out.height - 1), (0, 0, 0, 90))
out.paste(lying, (2, stars.height + 2), lying)
out.save(os.path.join(here, 'art/you_down.png'))
print(out.size)
