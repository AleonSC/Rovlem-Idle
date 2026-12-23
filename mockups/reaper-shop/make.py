"""python3 make.py: the room's stills and the cabinet's pieces (art/*.png). python3 make.py gif: the counter moving (5-counter.gif)."""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

from crypt import HERE, N, Crypt

ART = os.path.join(HERE, "art")
if len(sys.argv) < 2:
    subprocess.check_call([sys.executable, os.path.join(HERE, "pieces.py")])
    for tall in (False, True):
        Crypt(tall).frame(6).save(os.path.join(ART, "crypt" + ("_tall" if tall else "") + ".png"))
else:
    s = Crypt()
    ims = [s.frame(i).crop((496, 22, 650, 132)) for i in range(0, N, 2)]
    big = Image.new("RGB", (ims[0].width * 6, ims[0].height * 4))
    for i, im in enumerate(ims):
        big.paste(im, (i % 6 * im.width, i // 6 * im.height))
    pal = big.quantize(200, method=Image.Quantize.MEDIANCUT)
    full, fr = [np.asarray(im.quantize(palette=pal, dither=0)) for im in ims], []
    for i, a in enumerate(full):  # only what changed since the last frame; 255 lets it show through
        f = Image.fromarray(a if i == 0 else np.where(a == full[i - 1], 255, a).astype(np.uint8), "P")
        f.putpalette(pal.getpalette()[:600] + [0] * 168)
        fr.append(f.resize((f.width * 5, f.height * 5), 0))
    fr[0].save(os.path.join(HERE, "5-counter.gif"), save_all=True, append_images=fr[1:], duration=170, loop=0, optimize=False, disposal=1, transparency=255)
