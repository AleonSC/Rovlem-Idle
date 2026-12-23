"""python3 make.py: the scene's stills (art/store_*.png) and furniture (pieces.py). python3 make.py room: the moving room and the
sheet of the four times of day. python3 make.py compare: today beside the rework (after shot.js)."""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from store import HERE, LOOKS, N, Store

ROOT, ART = os.path.join(HERE, "..", ".."), os.path.join(HERE, "art")
FONT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "art"
    os.makedirs(ART, exist_ok=True)
    if what == "art":
        subprocess.check_call([sys.executable, os.path.join(HERE, "pieces.py")])
        for tall in (False, True):
            s = Store(tall)
            for k in LOOKS:
                s.frame(k, 6).save(os.path.join(ART, "store_" + k + ("_tall" if tall else "") + ".png"))
    if what == "room":  # the counter's end of the room, 48 frames, and the four times of day
        s, box = Store(), (358, 0, 540, 122)
        ims = [s.frame("dusk", i).crop(box) for i in range(N)]
        big = Image.new("RGB", (ims[0].width * 4, ims[0].height * 4))
        for i in range(16):
            big.paste(ims[i * 3], (i % 4 * ims[0].width, i // 4 * ims[0].height))
        pal = big.quantize(200, method=Image.Quantize.MEDIANCUT)
        full, fr = [np.asarray(im.quantize(palette=pal, dither=0)) for im in ims], []
        for i, a in enumerate(full):  # only what changed since the last frame; 255 lets it show through
            f = Image.fromarray(a if i == 0 else np.where(a == full[i - 1], 255, a).astype(np.uint8), "P")
            f.putpalette(pal.getpalette()[:600] + [0] * 168)
            fr.append(f.resize((f.width * 4, f.height * 4), 0))
        fr[0].save(os.path.join(HERE, "7-room.gif"), save_all=True, append_images=fr[1:], duration=90, loop=0, optimize=False, disposal=1, transparency=255)
        out = Image.new("RGB", (182 * 4 * 2 + 12, 122 * 4 * 2 + 12), "#12100e")
        d = ImageDraw.Draw(out)
        for i, k in enumerate(("dawn", "day", "dusk", "night")):
            x, y = i % 2 * (182 * 4 + 12), i // 2 * (122 * 4 + 12)
            out.paste(s.frame(k, 6).crop(box).resize((182 * 4, 122 * 4), 0), (x, y))
            d.rectangle([x, y + 452, x + 84, y + 487], fill="#1c1815")
            d.text((x + 42, y + 470), k.capitalize(), font=ImageFont.truetype(FONT, 18), fill="#f3cd75", anchor="mm")
        out.save(os.path.join(HERE, "8-times.png"))
    if what == "compare":
        f, out = ImageFont.truetype(FONT, 34), Image.new("RGB", (3240, 980), "#12100e")
        d = ImageDraw.Draw(out)
        for i, (t, p) in enumerate((("Today", os.path.join(HERE, "..", "shop-skills-fit", "built-1-cooking.png")), ("Rework", os.path.join(HERE, "1-skills.png")))):
            im = Image.open(p).convert("RGB")
            out.paste(im.resize((1600, 900), Image.LANCZOS), (i * 1640, 80))
            d.text((i * 1640 + 24, 40), t, font=f, fill="#f3cd75", anchor="lm")
        out.save(os.path.join(HERE, "0-today-vs-rework.png"))
