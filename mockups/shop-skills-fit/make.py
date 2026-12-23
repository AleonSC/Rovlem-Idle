"""The shop's living light scene as one still per look (frame 0 of the game's own loops): bg_<look>.png."""
import os
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
FX = os.path.join(here, "../../Assets/Resources/Art/BackdropFx")
for look in ("day", "dusk"):
    out = Image.new("RGBA", (540, 290), (11, 10, 13, 255))
    for i in range(3):
        part = Image.open(f"{FX}/living_shop_{look}_{i}.png").convert("RGBA").crop((0, 0, 180, 290))
        out.alpha_composite(part, (i * 180, 0))
    out.convert("RGB").save(f"{here}/bg_{look}.png")
