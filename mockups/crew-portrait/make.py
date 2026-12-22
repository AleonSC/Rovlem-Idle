"""Before / after of a full crew's bar on a phone, from WorkScene.PlaceLanes' numbers (run from the repo's root)."""
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, "mockups/mining-strip")  # its closer.py puts farm-chores (make.py) on the path
import closer as c  # noqa: E402
import make as m  # noqa: E402

W = 448  # the bar on portrait's 480 px canvas


def tag(im, text):
    """Banner.IconTag at .scene-more: 8 px in from the top right."""
    d, f = ImageDraw.Draw(im), m.font(13)
    w = int(d.textlength(text, font=f)) + 14 + 6 + 26
    x, y = im.width - 9 - w, 9
    d.rectangle((x, y, x + w - 1, y + 21), fill=(36, 28, 21), outline=(212, 165, 72))
    ic = Image.open(ICON).convert("RGBA").resize((14, 14), Image.LANCZOS)
    im.paste(ic, (x + 13, y + 4), ic)
    d.text((x + 33, y + 3), text, font=f, fill=(243, 205, 117))
    return im


ICON = sys.argv[1]
rows = []
for rock, loot in (("coal", "coal"), ("ruby", "ruby")):
    t = 3 * c.SECS + .3
    rows.append((c.bar(W, "rock_" + rock, loot, 5, t), tag(c.bar(W, "rock_" + rock, loot, 2, t), "+3 WORKERS")))
bw, bh = rows[0][0].size
out = Image.new("RGB", (bw * 2 + 36, (bh + 12) * len(rows) + 34), (18, 16, 14))
d = ImageDraw.Draw(out)
for i, s in enumerate(("BEFORE", "AFTER")):
    d.text((12 + i * (bw + 12), 10), s, font=m.font(13), fill=(243, 205, 117))
for j, r in enumerate(rows):
    for i, a in enumerate(r):
        out.paste(a, (12 + i * (bw + 12), 32 + j * (bh + 12)))
out.resize((out.width * 2, out.height * 2), 0).save("mockups/crew-portrait/1-before-after.png")
