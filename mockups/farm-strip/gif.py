"""Put shot.js's frames together: python3 gif.py <frames folder>"""
import glob, os, sys
from PIL import Image
fs = [Image.open(f).convert("RGB") for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.png")))]
key = Image.new("RGB", (fs[0].width, fs[0].height * 2))
key.paste(fs[0], (0, 0)); key.paste(fs[60], (0, fs[0].height))
pal = key.quantize(255)
out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fs]
out[0].save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "4-harvest-all.gif"), save_all=True, append_images=out[1:], duration=70, loop=0, optimize=False)
