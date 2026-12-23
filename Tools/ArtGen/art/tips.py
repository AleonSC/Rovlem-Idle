"""The one-time tips' drawings (Core Tips.cs, TipPopup.cs; mockups/tip-boxes, look B): Art/Tips/<tip id>, W x H shown at 2x, each
the moment its tip is about, in brown ink straight on the note's parchment (banner.uss .parchment shows through).

The places and figures are the game's own sprites, already drawn when this runs (build() goes last): a place is a light wash, and
what matters stands on it in full ink with a rim of bare paper round it. One thing may be in red ink. A caption ("0 HP") is a label
the game adds (TipPopup.Mark): CAPTIONS keeps bare paper for it, and tutorial.uss (.tip-mark) puts it there, at twice these
numbers. A new tip needs a row in SCENES (CONTENT_RULES.md)."""
import os
import random

import numpy as np
from PIL import Image

from .core import ART, hexc

W, H = 212, 72
INK, RED = hexc("#3a2614"), hexc("#8c2f24")  # --book-ink, --book-red
WASH, TONES = .47, 9  # how dark a place may get, and in how many steps
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def art(path):
    return Image.open(os.path.join(ART, path + ".png")).convert("RGBA")


def frame(name, i, w, h=48):
    """Frame i of an animation strip."""
    return art("Anim/" + name).crop((i * w, 0, i * w + w, h))


def solid(im):
    """Without its soft shadow."""
    a = np.asarray(im).copy()
    a[a[..., 3] < 255] = 0
    return Image.fromarray(a, "RGBA")


def knocked_out():
    """You on your back, head to the right, under the dazed stars."""
    you = solid(frame("player_creep_strip_idle", 0, 48))
    box = you.getbbox()
    you = you.crop(box).rotate(90, expand=True)
    stars = frame("player_steal_stunned", 0, 48).crop((0, 0, 48, box[1] - 1))
    stars = stars.crop(stars.getbbox())
    im = Image.new("RGBA", (you.width, you.height + stars.height + 2))
    im.alpha_composite(stars)
    im.alpha_composite(you, (0, stars.height + 2))
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def empty_bar(w):
    im = Image.new("RGBA", (w, 4), (0, 0, 0, 255))
    im.paste((255, 255, 255, 255), (1, 1, w - 1, 3))
    return im


def light(im):
    a = np.asarray(im).astype(np.float64)
    return (a[..., 0] * 299 + a[..., 1] * 587 + a[..., 2] * 114) / 255000


def tones(dark):
    return np.floor(dark.clip(0, 1) * TONES + .5) / TONES


def wash(place, x0):
    """A place from its x0, its own darkest and lightest spread over the wash."""
    v = light(place.crop((x0, 0, x0 + W, H)))
    ends = np.sort(v, axis=None)
    lo, hi = ends[len(ends) // 50], ends[-len(ends) // 50]
    return tones((hi - v) / (hi - lo)) * WASH


def edge(seed):
    """Where there is ink: ragged at the sides like brush strokes, thinning out in dots at the top and bottom."""
    rng, keep = random.Random(seed), np.ones((H, W))
    for side in (0, 1):
        at = 7
        for y in range(H):
            if y % 2 == 0:
                at = min(13, max(2, at + rng.randint(-3, 3)))
            xs = np.arange(W) if side == 0 else np.arange(W)[::-1]
            keep[y] = np.minimum(keep[y], ((xs - at) / 9).clip(0, 1))
    ys = np.arange(H)[:, None]
    keep = keep * (ys / 9).clip(0, 1) * ((H - 1 - ys) / 6).clip(0, 1)
    return keep > np.tile(BAYER, (H // 4, W // 4))


# Tip id -> the place (a scene, and the x it is cut from) and what stands on it: (sprite, x, px up from the foot, red ink?).
SCENES = {
    "death": (lambda: art("BackdropFx/living_combat_bar_training_yard").crop((0, 0, 576, 72)), 26, lambda: [
        (solid(frame("straw_dummy_idle", 0, 40, 51)), 48, 8), (knocked_out(), 122, 9), (empty_bar(38), 126, 34)]),
    "click_speed": (lambda: art("FirstDay/forest"), 0, lambda: [
        (solid(frame("player_chop", 1, 48)), 36, 8), (solid(frame("tree_normal_hit", 1, 48)), 63, 7), (art("Cursors/cursor_glove"), 84, 3)]),
    "proficiency": (lambda: art("FirstDay/mine"), 74, lambda: [
        (solid(frame("player_mine", 5, 48)), 50, 7), (solid(frame("rock_copper_idle", 2, 48)), 85, 6), (art("Skills/proficiency"), 132, 28)]),
    "pets": (lambda: art("FirstDay/pen"), 70, lambda: [
        (solid(frame("player_creep_strip_idle", 0, 48)), 62, 8), (solid(art("Pets/pet_woodcutting")), 104, 8)]),
    "wish_orbs": (lambda: art("FirstDay/night"), 54, lambda: [
        (art("Items/wish_orb_%d" % n), 90 + 26 * (i - 3), 36 - 2 * (i - 3) ** 2, n == 1) for i, n in enumerate((2, 3, 5, 1, 4, 6, 7))]),
    "quests": (lambda: art("FirstDay/camp"), 44, lambda: [
        (solid(frame("player_creep_strip_idle", 0, 48)), 56, 8), (art("Quests/npc_odda"), 138, 5), (art("Skills/questing"), 138, 38)]),
}

CAPTIONS = {"death": (145, 27, 32), "click_speed": (90, 21, 36), "proficiency": (148, 53, 38), "pets": (121, 24, 44)}  # middle x, y, width


def bare(x, y, w):
    """0 on the paper kept for a caption, its rim in dots, else 1."""
    out = np.maximum(np.abs(np.arange(W) - x) - w / 2 + 3, 0) + np.maximum(np.abs(np.arange(H) - y)[:, None] - 3, 0)
    return out / 5 > np.tile(BAYER, (H // 4, W // 4))


def draw(tip):
    place, x0, things = SCENES[tip]
    dark, red = wash(place(), x0) * edge(tip), np.zeros((H, W), bool)
    if tip in CAPTIONS:
        dark = dark * bare(*CAPTIONS[tip])
    for sprite, x, up, *ink in things():
        layer = Image.new("RGBA", (W, H))
        layer.paste(sprite, (x, H - up - sprite.height), sprite)
        on = np.asarray(layer)[..., 3] > 127
        rim = np.zeros((H + 2, W + 2), bool)
        for dy, dx in ((0, 1), (1, 0), (1, 2), (2, 1)):
            rim[dy:dy + H, dx:dx + W] |= on
        dark[rim[1:-1, 1:-1]] = 0
        dark[on] = tones(1 - light(layer))[on]
        red[on] = bool(ink and ink[0])
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.where(red[..., None], RED[:3], INK[:3])
    out[..., 3] = np.floor(dark * 255 + .5)
    out[dark == 0] = 0
    return Image.fromarray(out, "RGBA")


def build():
    d = os.path.join(ART, "Tips")
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):  # all generated: clear renamed ones
        if old.endswith(".png"):
            os.remove(os.path.join(d, old))
    for tip in SCENES:
        draw(tip).save(os.path.join(d, tip + ".png"))
    print("built %d tip drawings" % len(SCENES))
