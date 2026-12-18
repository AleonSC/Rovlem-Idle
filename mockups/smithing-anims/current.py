import os, sys
from PIL import Image
A = os.path.join(os.path.dirname(__file__), "../../Assets/Resources/Art/Anim")
def strip(n):
    s = Image.open(os.path.join(A, n + ".png")).convert("RGBA"); h = s.height
    return [s.crop((i*h, 0, i*h+h, h)) for i in range(s.width // h)]
def scene(bg, tgt, wkr, off=22, x0=8, w=80):
    img = Image.new("RGBA", (w, 48))
    img.alpha_composite(bg.crop((24, 0, 24 + w, 48)))
    img.alpha_composite(tgt, (x0 + off, 0)); img.alpha_composite(wkr, (x0, 0))
    return img
if __name__ == "__main__":
    bg = Image.open(os.path.join(A, "bg_smithing.png")).convert("RGBA")
    for node in sys.argv[1:]:
        w, idle, hit = strip("player_smith"), strip(node + "_idle"), strip(node + "_hit")
        fr = [scene(bg, idle[i % 2], w[i]) for i in range(5)] + [scene(bg, hit[i], w[min(5 + i, 6)]) for i in range(4)]
        sheet = Image.new("RGBA", (len(fr) * 84, 48), (20, 16, 14, 255))
        for i, f in enumerate(fr): sheet.alpha_composite(f, (i * 84, 0))
        sheet.resize((sheet.width * 3, 144), Image.NEAREST).save("/tmp/claude-0/s/648788456482/scratchpad/cur_" + node + ".png")
