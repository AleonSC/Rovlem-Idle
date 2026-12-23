"""Ambient animations on a skill backdrop (BackdropFx.cs): strips in Art/BackdropFx/<clip>.png (square frames side by
side, like Art/Anim) and Art/BackdropFx/<skill id>.txt, which says where they play on that scene.

Spec lines (coordinates are backdrop pixels, 432x150 unless a scene line says otherwise):
  scene <width> [<height>]  the backdrop's size when it isn't 432x150 (Smithing's is wider, backdrop_lava.py; the
                            combat styles' portrait loops are tall, "<skill id>_portrait", backdrop_styles.py)
  twinkle <x> <y> <#tint>   an ore speck that sparkles now and then (the white "twinkle" strip, tinted)
  cart <bottom y>           an ore cart ("minecart" strip) that rolls along the rails now and then (after the loops
                            when there are any, so it rolls in front of them)
  lamp <x> <y>              a light that warms the cart as it passes
  book <y> <n>              a book ("flybook_<n>" strip) that flaps across the scene at height y now and then
  embers <n> <x0> <x1> <y from> <y to> <#tint>...  n sparks in the air at once, each rising from a random x in
                            x0..x1 at about "y from", drifting side to side and fading out by "y to" (Smithing's lava)
  loop <clip> <x> <y> <fps> <n> <cols>  n frames (any width and height) in rows of cols, played over and over with
                            their top-left at (x, y), drawn in the order listed: a moving part of the scene cut from
                            it frame by frame (Smithing's river, lava falls, wheel and bucket lift; all on one clock)
  walker <clip> <px> <seconds> <ax> <ay>  a sprite (square frames of px, its feet at ax, ay in each) that goes round a
                            path every <seconds>, set out by the step lines after it (Husbandry's barn cat)
  step <until> <x0> <y0> <x1> <y1> <arc> <first> <n> <fps>  up to <until> (0..1 of the round) it goes from (x0, y0) to
                            (x1, y1) playing frames first..first+n-1 at fps (0: just the first); arc > 0: a jump that
                            climbs arc px above the higher end; n 0: hidden
  light <#you> <#monster>   one per frame of a fight backdrop's loop: the light on each fighter (CombatLight.cs)
  fadetop <px>              where the page crops the scene's top, the loops fade in over this many scene px below the cut
  daytint <#night> <#dawn> <#day> <#dusk>  the loops and walkers take the time of day's light as this tint, blended at
                            DayLight's key hours (the scene itself changes by BackdropLight frames)
"""

import os
import random
from PIL import Image, ImageDraw, ImageEnhance

from .core import ART, hexc
from .backdrop_kit import W
from . import jobs
from . import library

FXDIR = os.path.join(ART, "BackdropFx")
MAX_TEX = 2048  # Unity's default import size limit: wider textures get scaled down
TWINKLES = 8  # sparkle sites per scene, at least MIN_GAP px apart
MIN_GAP = 28


def _enhance(img):
    """The same brightening as backdrop_kit.finish, so the moving parts match the scene."""
    return ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.5)).enhance(1.25)


def _tint(c):
    one = Image.new("RGBA", (1, 1), hexc(c))
    return "#%02x%02x%02x" % _enhance(one).getpixel((0, 0))[:3]


def twinkle_strip():
    """A white 4-point star, 5x5: a point that grows arms, holds, then shrinks and fades (14 frames)."""
    arms = [0, 0, 1, 1, 2, 2, 2, 2, 1, 1, 1, 0, 0, 0]
    alphas = [140, 200, 230, 255, 255, 255, 255, 240, 200, 170, 140, 110, 80, 50]
    frames = []
    for arm, a in zip(arms, alphas):
        f = Image.new("RGBA", (5, 5), (0, 0, 0, 0))
        d = ImageDraw.Draw(f)
        d.point((2, 2), fill=(255, 255, 255, a))
        for k in range(1, arm + 1):
            ka = int(a * (0.75 if k == 1 else 0.4))
            for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
                d.point((2 + dx, 2 + dy), fill=(255, 255, 255, ka))
        frames.append(f)
    return frames


def cart_frame(spokes):
    """A loaded iron ore cart, 26x26 with its wheels on the bottom row; spokes 0/1 turn the wheels."""
    f = Image.new("RGBA", (26, 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(f)
    x, top, bot = 1, 12, 23
    for ox, oy, c in ((3, 0, "#7a6a5a"), (7, -2, "#6e5e50"), (11, -3, "#7a6a5a"), (15, -2, "#6e5e50"), (19, 0, "#7a6a5a")):
        d.rectangle([x + ox, top + oy - 1, x + ox + 3, top + 1], fill=hexc(c))  # ore heap
    d.point((x + 8, top - 2), fill=hexc("#f0a46a"))
    d.point((x + 16, top - 2), fill=hexc("#dfe6ea"))
    d.polygon([(x, top + 1), (x + 23, top + 1), (x + 21, bot - 2), (x + 2, bot - 2)], fill=hexc("#4a4e56"))
    d.rectangle([x, top + 1, x + 23, top + 2], fill=hexc("#8a9098"))  # rim
    for ox in (6, 17):
        d.line([x + ox, top + 3, x + ox, bot - 3], fill=hexc("#3a3d44"))  # bands
    for cx in (x + 5, x + 18):
        d.ellipse([cx - 3, bot - 4, cx + 3, bot + 2], fill=hexc("#22242a"))
        if spokes:
            d.line([cx - 2, bot - 1, cx + 2, bot - 1], fill=hexc("#6a7078"))
        else:
            d.line([cx, bot - 3, cx, bot + 1], fill=hexc("#6a7078"))
        d.point((cx, bot - 1), fill=hexc("#8a9098"))
    return _enhance(f)


def _strip(frames):
    n = frames[0].height
    s = Image.new("RGBA", (n * len(frames), n), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        s.alpha_composite(f, (i * n, 0))
    return s


def _grid(frames, cols):
    """A loop's frames (any size) in rows of cols, left to right then down, so the texture stays within MAX_TEX."""
    w, h = frames[0].size
    rows = (len(frames) + cols - 1) // cols
    s = Image.new("RGBA", (w * cols, h * rows), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        s.paste(f, ((i % cols) * w, (i // cols) * h))
    return s


def _save_sheet(name, frames, cols):
    _grid(frames, cols).save(os.path.join(FXDIR, name + ".png"))  # already finished like the scene


def _sites(sid, glints):
    """Up to TWINKLES specks spread over the middle of the scene (the edges fade out)."""
    rng = random.Random(sid + "_fx")
    pool = [g for g in glints if 30 <= g[0] <= W - 30 and 8 <= g[1] <= 115]
    rng.shuffle(pool)
    out = []
    for g in pool:
        if all(abs(g[0] - o[0]) + abs(g[1] - o[1]) >= MIN_GAP for o in out):
            out.append(g)
        if len(out) == TWINKLES:
            break
    return sorted(out)


def build(fx):
    """fx: skill id -> what backdrop_gathering.FX (etc.) recorded while drawing. Writes the strips and specs."""
    os.makedirs(FXDIR, exist_ok=True)
    for old in os.listdir(FXDIR):  # all generated: clear renamed ones (backgrounds.py writes the cosmetic_ loops)
        if not old.startswith("cosmetic_"):
            os.remove(os.path.join(FXDIR, old))
    _strip(twinkle_strip()).save(os.path.join(FXDIR, "twinkle.png"))
    _strip([cart_frame(0), cart_frame(1)]).save(os.path.join(FXDIR, "minecart.png"))
    for n, frames in enumerate(library.book_strips()):
        _strip([_enhance(f) for f in frames]).save(os.path.join(FXDIR, "flybook_%d.png" % n))
    sheets = {}  # name -> (frames, cols): a loop two scenes share is written once
    for sid, f in sorted(fx.items()):
        lines = ["# Made by Tools/ArtGen/art/backdrop_fx.py: ambient animations on Backdrops/%s." % sid]
        lines += ["twinkle %d %d %s" % (x, y, _tint(c)) for x, y, c in _sites(sid, f.get("twinkles", []))]
        lines += ["twinkle %d %d %s" % s for s in f.get("twinkle_at", [])]  # exactly there (mine_strip.py)
        cart = (["cart %d" % f["cart_bottom"]] if "cart_bottom" in f else []) + ["lamp %d %d" % l for l in f.get("lamps", [])]
        if not f.get("loops"):
            lines += cart
        lines += ["book %d %d" % b for b in f.get("books", [])]
        if "scene_w" in f:
            lines.append("scene %d" % f["scene_w"] + (" %d" % f["scene_h"] if "scene_h" in f else ""))
        if "fade_top" in f:
            lines.append("fadetop %d" % f["fade_top"])
        for name, x, y, fps, frames, *k in f.get("loops", []):  # in drawing order
            cols = min(len(frames), MAX_TEX // frames[0].width)
            sheets[name] = (frames, cols)
            slides = k and k[0] is not None  # past a boat under way, at this much of her speed (sail_strip.py)
            lines.append("%s %s %d %d %d %d %d" % ("slide" if slides else "loop", name, x, y, fps, len(frames), cols) + (" %.2f" % k[0] if slides else ""))
        for kind, name, x, y, frames in f.get("tops", []):  # over the scene's top edge, for a taller view (menu_scene.py)
            sheets[name] = (frames, 1)
            lines.append("%s %s %d %d 1 1 1" % (kind, name, x, y))
        lines += ["light %s %s" % tuple(l) for l in f.get("lights", [])]
        if f.get("loops"):  # a cart on a whole-scene loop (Mining's living light) rolls in front of it
            lines += cart
        for name, frames, secs, (ax, ay), steps in f.get("walkers", []):
            _strip([_enhance(fr) for fr in frames]).save(os.path.join(FXDIR, name + ".png"))
            lines.append("walker %s %d %d %d %d" % (name, frames[0].width, secs, ax, ay))
            for until, a, b, fr, arc in steps:
                if fr is None:  # hidden until then
                    lines.append("step %.3f 0 0 0 0 0 0 0 0" % until)
                else:
                    lines.append("step %.3f %d %d %d %d %d %d %d %d" % ((until,) + a + b + (arc,) + fr))
        if "daytint" in f:
            lines.append("daytint " + " ".join(f["daytint"]))
        if "embers" in f:  # after the loops, so the sparks rise in front of them
            e = f["embers"]
            lines.append("embers %d %d %d %d %d %s" % (e["count"], e["x0"], e["x1"], e["y_from"], e["y_to"],
                                                       " ".join(_tint(c) for c in e["colours"])))
        with open(os.path.join(FXDIR, sid + ".txt"), "w") as out:
            out.write("\n".join(lines) + "\n")
    jobs.run([(_save_sheet, name) + sheet for name, sheet in sheets.items()])
