"""look.py out.png scene[@frame]...: the frames 3x, for a check while drawing."""
import sys
from PIL import Image
import scenes
from plants import N, V, W, H, feather
ims = []
def one(a):
    k, _, f = a.partition("@")
    V.use(1, W, H, 0, 0)
    s = scenes.SCENES[k][1](k)
    im = feather(s.frame(int(f or 6) / N)); b = Image.new("RGB", im.size, (18, 16, 14)); b.paste(im, (0, 0), im)
    return b.resize((W * 3, H * 3), 0)
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(3) as p:
        ims = p.map(one, sys.argv[2:], 1)
    o = Image.new("RGB", (W * 3, (H * 3 + 6) * len(ims)))
    for i, im in enumerate(ims):
        o.paste(im, (0, i * (H * 3 + 6)))
    o.save(sys.argv[1])
