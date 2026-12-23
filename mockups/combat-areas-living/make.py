"""Mockup: every combat area's fight scene in "living light" (kit.py the lighting, scenes.py the 11 places). Each is
576x72 at 2x (1152x144, the fight scene's height), wraps sideways so wider windows tile it, and loops in 4 s with no jump.
Run: python3 mockups/combat-areas-living/make.py   (Pillow + numpy)"""

import base64
import io
import json
import multiprocessing
import os
import sys

import numpy as np
from PIL import Image

from kit import FPS, H, N, ROOT, W
from scenes import AREAS

OUT = os.path.dirname(os.path.abspath(__file__))
ANIM = os.path.join(ROOT, "Assets", "Resources", "Art", "Anim")
PAD = 8
YOU = ("player_fight_body_hbl", "gear_iron_platelegs", "gear_iron_platebody", "gear_iron_helmet", "gear_iron_shield",
       "gear_iron_sword", "player_fight_melee_arm")


def anim(name):
    return Image.open(os.path.join(ANIM, name + ".png")).convert("RGBA")


def cell(img, k):
    return img.crop((k * 48, 0, k * 48 + 48, 48))


def you():
    """You in iron, 12 frames in the arm layout (CombatScene.ShowPlayer): attack 0-6, idle 7-8, hurt 9-11."""
    out = Image.new("RGBA", (12 * 48, 48))
    for k in range(12):
        for n in YOU:
            s = anim(n)
            out.alpha_composite(cell(s, k if s.width == 576 else max(0, k - 7)), (k * 48, 0))
    return out


def monster(m):
    """idle 0-1, attack 2-8, hit 9-11."""
    out = Image.new("RGBA", (12 * 48, 48))
    for n, x in (("idle", 0), ("attack", 2), ("hit", 9)):
        out.paste(anim(m + "_" + n), (x * 48, 0))
    return out


def uri(img, fmt="PNG", **kw):
    b = io.BytesIO()
    img.save(b, fmt, **kw)
    return "data:image/%s;base64,%s" % (fmt.lower(), base64.b64encode(b.getvalue()).decode())


def fight(bg, hero, foe, tint=None):
    """The scene at 1152x144 with both fighters at 3x where CombatScene stands them."""
    out = bg.resize((1152, 144), Image.NEAREST).convert("RGBA")
    for img, x, k in ((cell(hero, 7), int(1152 * 0.2) - 45, 0), (cell(foe, 0), int(1152 * 0.8) - 72, 1)):
        if tint:
            a = np.asarray(img).astype(np.float64)
            a[..., :3] *= np.array(tint[k]) / 255
            img = Image.fromarray(a.astype(np.uint8), "RGBA")
        out.alpha_composite(img.resize((144, 144), Image.NEAREST), (x, 0))
    return out.convert("RGB")


def render(k):
    """One area: its gif, its row of the comparison sheet, and its data for the page."""
    aid, title, mon, cls, light, moves = AREAS[k]
    s, hero, foe = cls(aid), you(), monster(mon)
    frames, tints = zip(*[s.frame(i / N) for i in range(N)])
    off = np.asarray(s.frame(1.0)[0]).astype(int) - np.asarray(frames[0]).astype(int)
    assert (off != 0).any(-1).mean() < 0.01, aid + " doesn't loop"         # t = 1 is t = 0, bar rounding on a few pixels
    still = Image.open(os.path.join(ANIM, "bg_area_%s.png" % aid)).convert("RGB")
    today = Image.new("RGB", (384, 48))
    for x in range(3):
        today.paste(still, (x * 128, 0))
    row = Image.new("RGB", (1152 * 2 + PAD, 144), (13, 11, 9))
    row.paste(fight(today, hero, foe), (0, 0))
    row.paste(fight(frames[16], hero, foe, tints[16]), (1152 + PAD, 0))
    fr = [f.resize((1152, 144), Image.NEAREST).quantize(128, dither=0) for f in frames]
    fr[0].save(os.path.join(OUT, "%02d-%s.gif" % (k + 1, aid)), save_all=True, append_images=fr[1:], duration=1000 // FPS, loop=0, disposal=1)
    strip = Image.new("RGB", (W, H * N))
    for i, f in enumerate(frames):
        strip.paste(f, (0, i * H))
    return row, dict(id=aid, name=title, light=light, moves=moves, foe=uri(foe), still=uri(still), tint=tints,
                     strip=uri(strip, "WEBP", lossless=True, quality=60, method=4))


def behind(k):
    """The scene behind the Combat page in this area, as the game's art draws it: (still, wide strip, tall strip)."""
    sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
    from art import living_areas as art
    out = []
    for tall in (False, True):
        frames = art.frames(AREAS[k][0], tall)
        w, h = frames[0].size
        strip = Image.new("RGBA", (w, h * N // 2))               # every other frame: the preview stays under 16 MB
        for i, f in enumerate(frames[::2]):
            strip.paste(f, (0, i * h))
        out += [frames[art.STILL], uri(strip, "WEBP", quality=40, method=3)]
    return out


def page_sheet(scenes):
    """page-backgrounds.png: every area's scene behind the page, wide and upright, at full strength."""
    w, h, t = 432, 150, 144
    sheet = Image.new("RGB", ((w + PAD) * 3 + PAD, (h + PAD) * 4 + 256 + PAD * 2), (13, 11, 9))
    for k, (wide, _, tall, _) in enumerate(scenes):
        sheet.paste(wide, (PAD + k % 3 * (w + PAD), PAD + k // 3 * (h + PAD)), wide)
        small = tall.resize((112, 199), Image.LANCZOS)
        sheet.paste(small, (PAD + k * 120, PAD + 4 * (h + PAD) + 20), small)
    sheet.save(os.path.join(OUT, "page-backgrounds.png"))


def main():
    with multiprocessing.Pool() as pool:
        rows, data = zip(*pool.map(render, range(len(AREAS)), 1))
        scenes = pool.map(behind, range(len(AREAS)), 1)
    page_sheet(scenes)
    for d, s in zip(data, scenes):
        d["wide"], d["tall"] = s[1], s[3]
    hero = you()
    sheet = Image.new("RGB", (1152 * 2 + PAD * 3, (144 + PAD) * len(AREAS) + PAD), (13, 11, 9))
    for k, row in enumerate(rows):
        sheet.paste(row, (PAD, PAD + k * (144 + PAD)))
    sheet.save(os.path.join(OUT, "0-today-vs-living.png"))
    with open(os.path.join(OUT, "page.html")) as f:
        page = f.read()
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write(page.replace("/*DATA*/", "const YOU=%s,AREAS=%s;" % (json.dumps(uri(hero)), json.dumps(data))))


if __name__ == "__main__":
    main()
