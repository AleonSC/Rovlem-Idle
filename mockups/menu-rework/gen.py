"""assets.js for the title and loading screen mockup, from the game's own art (run from the repo's root).

Lands are baked to one sheet per hour (24 frames, 4 a row) of the strip's middle; skies get rows on top, as the new
scene is taller than the 72 px strips."""
import base64
import io
import json
import os
import sys

import numpy as np
from PIL import Image

A = "Assets/Resources/Art/"
OUT = os.path.dirname(os.path.abspath(__file__)) + "/assets.js"
LOOKS = ["night", "dawn", "day", "dusk"]
X0, W, H, EXT = 340, 280, 72, 72  # the strip's middle that the screens show; rows added on top
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], float) + 0.5) / 16 - 0.5
op = lambda p: Image.open(A + p + ".png").convert("RGBA")
out = {}


def add(name, im, fmt="WEBP"):
    b = io.BytesIO()
    im.save(b, fmt, **({"lossless": True, "quality": 90, "method": 6, "exact": False} if fmt == "WEBP" else {}))
    out[name] = "data:image/%s;base64,%s" % (fmt.lower(), base64.b64encode(b.getvalue()).decode())


def land(place, look):
    """24 frames (4 s) of a place's loops at one hour."""
    sheet = Image.new("RGBA", (W * 4, H * 6))
    loops = [ln.split() for ln in open(A + "BackdropFx/farmstrip_%s_living_%s.txt" % (place, look)) if ln.startswith("loop")]
    arts = [(op("BackdropFx/" + q[1]), int(q[2]), int(q[3]), float(q[4]), int(q[5]), int(q[6])) for q in loops]
    for f in range(24):
        im = Image.new("RGBA", (W, H))
        for g, x, y, fps, n, cols in arts:
            cw, ch, i = g.width // cols, g.height // ((n + cols - 1) // cols), int(f / 6 * fps) % n
            c = g.crop((i % cols * cw, i // cols * ch, i % cols * cw + cw, i // cols * ch + ch))
            full = Image.new("RGBA", (W, H))
            full.paste(c, (x - X0, y))
            im.alpha_composite(full)
        sheet.paste(im, (f % 4 * W, f // 4 * H))
    return sheet


def tall_sky(look):
    """The strip's sky with EXT more rows on top, deepening from its top colour, dithered the same way."""
    a = np.array(op("FarmStrip/sky_" + look).crop((X0, 0, X0 + W, H)).convert("RGB")).astype(float)
    mean = lambda y: a[y:y + 4].mean((0, 1))
    top, deep = mean(4) - (mean(8) - mean(4)) * 1.2, {"night": (5, 6, 20), "dawn": (62, 74, 138), "day": (38, 104, 176), "dusk": (34, 24, 78)}[look]
    k = (np.arange(EXT) / (EXT - 1))[:, None, None] ** 0.8
    d = np.tile(BAYER, (EXT // 4, W // 4))[..., None]
    up = np.array(deep) * (1 - k) + top * k + d * 14
    j = (np.arange(8) / 8)[:, None, None]  # the strip's darker first rows go: one gradient all the way up
    a[:8] = top * (1 - j) + mean(8) * j + d[:8] * 14
    up, a[:8] = np.round(up / 6.5) * 6.5, np.round(a[:8] / 6.5) * 6.5
    return Image.fromarray(np.vstack([up, a]).clip(0, 255).astype(np.uint8)).convert("RGBA")


for look in LOOKS:
    add("sky_" + look, tall_sky(look))
    for place in ("tree_royal_oak", "smithy", "spot_shrimp"):
        add("land_%s_%s" % (place, look), land(place, look))
for i in (0, 1):
    add("stars_%d" % i, op("FarmStrip/stars_%d" % i).crop((X0, 0, X0 + W, H)))
for c in ("clouds_light", "clouds_shade"):
    add(c, op("FarmStrip/" + c))
for i in range(7):
    add("glyph%d" % i, op("Ui/title_glyph_%d" % i))
for n, p in dict(plank="Ui/plank_wood", tail="Ui/ribbon_tail", trash="Ui/icon_trash", close="Ui/icon_close", embers="Backgrounds/bg_embers",
                 wall="Backgrounds/bg_keep_wall", woodcutting="Skills/woodcutting", smithing="Skills/smithing", fishing="Skills/fishing",
                 p_knight="Outfits/knight/Characters/player_axe", p_hooded="Outfits/hooded/Characters/player", p_ranger="Outfits/ranger/Characters/player_bow",
                 chop="Outfits/knight/Anim/player_chop_duskite", smith="Outfits/hooded/Anim/player_smith_strip_steel", cast="Outfits/ranger/Anim/player_cast_strip_bronze").items():
    add(n, op(p), "PNG")
for n in ["tree_royal_oak_" + k for k in ("tall", "shake0", "shake1", "shake2", "shake3", "shake4", "fell", "stump", "grow", "burst")] \
        + ["smith_duskite_sword_" + k for k in ("work", "creel", "find")] + ["spot_shrimp_" + k for k in ("work", "creel", "find")]:
    add(n, op("Anim/" + n))

# Inter stands in for the game's font, as in the other mockups (only the letters used).
from fontTools import subset  # noqa: E402

fonts = ""
for w, f in ((400, "Regular"), (700, "Bold")):
    path = "/usr/share/fonts/opentype/inter/Inter-%s.otf" % f
    opt = subset.Options(flavor="woff2", layout_features=["kern"])
    font = subset.load_font(path, opt)
    s = subset.Subsetter(opt)
    s.populate(text="".join(map(chr, range(32, 127))) + "·…◆")
    s.subset(font)
    b = io.BytesIO()
    font.flavor = "woff2"
    font.save(b)
    fonts += "@font-face{font-family:Inter;font-weight:%d;src:url(data:font/woff2;base64,%s)}" % (w, base64.b64encode(b.getvalue()).decode())
with open(OUT, "w") as fh:
    fh.write("const ART=%s;\nconst FONTS=%s;\n" % (json.dumps(out), json.dumps(fonts)))
print(OUT, os.path.getsize(OUT) // 1024, "KB")
print(sorted(((len(v) // 1024, k) for k, v in out.items()), reverse=True)[:14], file=sys.stderr)
