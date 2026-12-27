"""python3 gif.py <frames folder>: joins shot.js's frames into the gif, one shared palette."""
import glob, os, sys
from PIL import Image
fs = [Image.open(f).convert("RGB") for f in sorted(glob.glob(sys.argv[1] + "/*.png"))]
fs = [f.crop((0, 196, f.width, 440)) for f in fs[24:124]]  # the strip, from the last swings to the first in the mine
pick = fs[:: max(1, len(fs) // 12)]
sheet = Image.new("RGB", (fs[0].width, fs[0].height * len(pick)))
for i, f in enumerate(pick):
    sheet.paste(f, (0, i * f.height))
pal = sheet.quantize(255, dither=0)
fs = [f.quantize(palette=pal, dither=0) for f in fs]
fs[0].save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "8-moving.gif"), save_all=True, append_images=fs[1:], duration=83, loop=0, optimize=False)
