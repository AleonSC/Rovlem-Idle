"""python3 kit.py: draws kit.png, the pack icon of the button that shows and hides the strip (32x32; ArtGen gets it if it's built)."""
from PIL import Image, ImageDraw
import os
O, D, M, L, H = (38, 22, 16), (92, 54, 32), (134, 82, 46), (168, 110, 62), (198, 142, 86)
G, GD, R, RD, RL = (226, 178, 74), (150, 104, 36), (150, 58, 48), (104, 36, 34), (190, 88, 66)
im = Image.new("RGBA", (32, 32)); d = ImageDraw.Draw(im)
# Bedroll on top, strapped down.
d.rounded_rectangle((5, 3, 26, 10), 3, R, O); d.line((8, 5, 23, 5), RL); d.line((8, 9, 23, 9), RD)
for x in (10, 20): d.rectangle((x, 3, x + 1, 10), D)
# Side pockets, then the body.
d.rounded_rectangle((2, 17, 8, 27), 2, D, O); d.rounded_rectangle((23, 17, 29, 27), 2, D, O)
d.rounded_rectangle((5, 9, 26, 29), 3, M, O); d.line((7, 27, 24, 27), D); d.line((7, 28, 24, 28), D)
# Flap, lit from the top left.
d.rounded_rectangle((6, 10, 25, 19), 3, L); d.line((8, 10, 22, 10), H); d.line((7, 11, 7, 16), H); d.line((7, 20, 24, 20), O); d.line((8, 19, 23, 19), D)
# Strap and buckle.
d.rectangle((14, 14, 17, 25), D); d.rectangle((13, 18, 18, 23), GD); d.rectangle((13, 18, 17, 22), G); d.rectangle((15, 20, 16, 21), D)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit.png"))
