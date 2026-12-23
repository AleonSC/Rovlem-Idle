"""Puts shot.js's pictures together: 1-3 each look (a quest ready to start), 4 a quest in progress, 5 upright phones."""
import glob
import os

from PIL import Image, ImageDraw, ImageFont

os.chdir(os.path.dirname(os.path.abspath(__file__)))
FONT = ImageFont.truetype("LiberationSans-Bold.ttf", 34)
NAMES = {"a": "A  Pinned notices", "b": "B  Scrolls", "c": "C  Guild ledger"}


def label(sheet, x, y, text):
    ImageDraw.Draw(sheet).text((x, y), text, font=FONT, fill="#e8d5aa")


for i, (k, n) in enumerate((("a", "notices"), ("b", "scrolls"), ("c", "ledger"))):
    Image.open("tmp-%s-ready.png" % k).convert("RGB").save("%d-%s.png" % (i + 1, n), optimize=True)
crops = [Image.open("tmp-%s-doing.png" % k).convert("RGB").crop((478, 424, 2880, 1620)) for k in "abc"]
w, h = crops[0].size
out = Image.new("RGB", (w, (h + 60) * 3), "#05080b")
for i, (c, k) in enumerate(zip(crops, "abc")):
    label(out, 24, i * (h + 60) + 11, NAMES[k])
    out.paste(c, (0, i * (h + 60) + 60))
out.resize((w * 3 // 4, out.height * 3 // 4), Image.LANCZOS).save("4-in-progress.png", optimize=True)
out = Image.new("RGB", (3 * 800 + 40, 2 * 1422 + 80), "#05080b")
for i, k in enumerate("abc"):
    label(out, i * 820 + 16, 11, NAMES[k])
    for j, v in enumerate(("list", "locked")):
        out.paste(Image.open("tmp-%s-%s.png" % (k, v)).convert("RGB"), (i * 820, 60 + j * 1442))
out.save("5-upright.png", optimize=True)
for f in glob.glob("tmp-*.png"):
    os.remove(f)
