"""python3 compose.py <folder of shot.js's pictures>: the labelled comparison sheets (needs Pillow)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
NAMES = {"now": "Now: bottom right, floating over the list", "a": "A: top right, beside the minimise arrow",
         "b": "B: in the header's icon row", "c": "C: corner of the animation bar"}

def pic(n): return Image.open(os.path.join(SRC, n + ".png")).convert("RGB")

def label(im, text):
    o = Image.new("RGB", (im.width, im.height + 56), "#12100e")
    o.paste(im, (0, 56))
    ImageDraw.Draw(o).text((16, 12), text, font=F, fill="#ff8fe6")
    return o

def join(l, down, gap=24):
    w = max(i.width for i in l) if down else sum(i.width + gap for i in l) - gap
    h = sum(i.height + gap for i in l) - gap if down else max(i.height for i in l)
    o, p = Image.new("RGB", (w, h), "#000"), 0
    for i in l:
        o.paste(i, (0, p) if down else (p, 0))
        p += (i.height if down else i.width) + gap
    return o

half = lambda im: im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
join([label(half(pic("now")), NAMES["now"])] + [label(half(pic(n).crop((0, 0, 2740, 680))), NAMES[n]) for n in "abc"], True).save(os.path.join(OUT, "1-pc.png"))
join([label(pic(n + "-phone").crop((0, 0, 960, 900)), NAMES[n].split(",")[0]) for n in "abc"], False).save(os.path.join(OUT, "2-phone.png"))
label(half(pic("a-on")), "A with the list hidden: the button is lit gold").save(os.path.join(OUT, "3-hidden.png"))
