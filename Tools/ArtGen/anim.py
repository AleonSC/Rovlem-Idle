#!/usr/bin/env python3
"""Animation strips for the skill work scenes, built from the same shapes as artgen.py.

Each clip is one horizontal PNG strip of square frames in Assets/Resources/Art/Anim/:
  <node>_idle  <node>_hit  (<node>_rest)       every node (tree, rock, fishing spot, plant, boat, anvil, fire, NPC)
  <node>_deplete <node>_empty <node>_respawn   trees and rocks (felled / mined out every 5th action)
  <node>_alert                                 thieving NPCs (you got caught)
  <who>_<verb>[_<metal>] (7)  <who>_<verb>_idle[_<metal>] (2)   workers: verb = chop/mine/fish/smith/cook/steal/carve/inscribe/forage/sail
  <who>_steal_stunned[_<metal>] (4)            a caught thief, dazed (art/stun.py)
                                               steer: a node's own verb (NODE_VERBS), frames SW x SW: the whole skiff
  <node>_ship<k>[_idle]  <node>_mate<k>[_idle]  Captain voyages (SHIPS): the ship with k hired sailors (SHIP_W frames)
  bg_<skill> (1)                               128x48, tiles horizontally
  bg_<node> (1)                                the same, for a node whose scene differs (NODE_BACKGROUNDS: Sailing's crew jobs, Skipper voyages, each rock's wall)
  bgglow_<node> (1)                            a pulsing backdrop's bright state, laid over bg_<node> at a varying opacity (the fallen star)
  bglight_<skill>_<nn> (1)                     a scene every half hour of the day (Inscription's and Cooking's windows: 00..47, BAR_LIGHT), WindowLight.cs
  player_look_none (2), player_walk (4)    the Home's hero standing and walking (empty-handed, facing right)
  player_fight_body/_<style>_arm, gear_<item>, <monster>_idle/attack/hit/death   combat clips (see build_combat)
  bg_area_<area> (1)                           128x48 combat backdrop per area (CombatScene.cs)
All frames are 48x48 except the steer (70x70) and ship (160x160) clips, whose scene is the bottom 48 rows. Frame count = strip width / strip height (backgrounds are a single frame of any width).

Usage: python3 Tools/ArtGen/anim.py [preview|scenes|areas|combat|gear]   (artgen.py build also runs this)
"""
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw

import artgen
from art import arcana, arcana_poses, arms, barn_poses, brew_poses, care_poses, chore_poses, cook_station, craft_bench, craft_poses, fish_poses, forage_bars, forage_plants, forage_pose, forge, forge_bench, jobs, library, look_weapons, mine_walls, outfit_art, pantry, pen_strip, rite_poses, scribe_altar, stiff_poses, stun, thief_poses, tree_scenes, wardrobe, wood_strip
from art.fight_gear import FIGHT_LOOKS, melee_elbow, melee_grip
from artgen import Canvas, hexc, shade, render, STYLES, OUTLINE

F = 48  # frame size
ANIM = os.path.join(artgen.ART, "Anim")

# Trees in the scene: (leaf colour, chip colour = cut wood)
TREES = {
    "tree_normal": ("#5f9a43", "#dcb47c"),
    "tree_birch": ("#8fc45a", "#ece6da"),
    "tree_oak": ("#4a7d34", "#c99a5c"),
    "tree_royal_oak": ("#3f7a2a", "#d8a860"),
    "tree_willow": ("#9aab4a", "#d6cc8a"),
    "tree_maple": ("#d0692e", "#e0b070"),
    "tree_yew": ("#2f5a3a", "#c88a5a"),
    "tree_old_growth_yew": ("#1f4a2e", "#b07a4a"),
    "tree_silverbark": ("#a8c8e0", "#c8d0dc"),
    "tree_ironwood": ("#5f7f8a", "#a8aeb8"),
    "tree_elderwood": ("#9a72c4", "#c8a8e0"),
}

# Where the tree's trunk base sits inside a 48x48 frame (left of centre so a fall to the right fits).
PIVOT = (18, 44)
# Tree frame x relative to the player frame so the axe at impact meets the trunk (WorkScene.cs uses the same).
TREE_OFFSET = 48 - 26
# The 32x32 tree sprite's trunk base is at about (16, 29).
BASE32 = (16, 29)


def tree_layer(tree_id):
    return render(artgen.SUBJECTS[tree_id][1], STYLES["pixel"])


def frame():
    return Image.new("RGBA", (F, F), (0, 0, 0, 0))


def place(layer, dx=0, dy=0):
    """Paste the 32x32 tree so its trunk base lands on PIVOT."""
    f = frame()
    f.alpha_composite(layer, (PIVOT[0] - BASE32[0] + dx, PIVOT[1] - BASE32[1] + dy))
    return f


def sway(layer, dx):
    """Shift the canopy (top 60%) sideways by dx pixels, trunk stays put."""
    split = int(32 * 0.6)
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    top = layer.crop((0, 0, 32, split))
    bottom = layer.crop((0, split, 32, 32))
    out.alpha_composite(bottom, (0, split))
    out.alpha_composite(top, (dx, 0))
    return out


def rotate_about(img, angle_deg, pivot):
    """Rotate clockwise around pivot (PIL rotates counter-clockwise)."""
    return img.rotate(-angle_deg, resample=Image.NEAREST, center=pivot)


def scale_from_base(layer, s):
    w = max(1, round(32 * s))
    small = layer.resize((w, w), Image.NEAREST)
    out = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    out.alpha_composite(small, (BASE32[0] - round(BASE32[0] * s), BASE32[1] - round(BASE32[1] * s)))
    return out


def dots(f, pts, color):
    d = ImageDraw.Draw(f)
    for x, y, size in pts:
        x, y = int(round(x)), int(round(y))
        d.rectangle([x, y, x + size - 1, y + size - 1], fill=color)
        if size > 1:
            d.point((x + size, y + size - 1), fill=OUTLINE)


def stump_layer(layer, chip):
    """Bottom of the trunk plus a cut ring on top."""
    cut = int(32 * 0.80)
    out = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    out.alpha_composite(layer.crop((0, cut, 32, 32)), (0, cut))
    d = ImageDraw.Draw(out)
    d.rectangle([13, cut - 2, 19, cut], fill=OUTLINE)
    d.rectangle([14, cut - 1, 18, cut - 1], fill=hexc(chip))
    d.point((16, cut - 1), fill=shade(hexc(chip), 0.7))
    return out


def tree_clips(tree_id):
    leaf, chip = TREES[tree_id]
    leaf_c, chip_c = hexc(leaf), hexc(chip)
    layer = tree_layer(tree_id)
    clips = {}

    clips["idle"] = [place(sway(layer, dx)) for dx in (0, 1, 0, -1)]

    # Hit from the left: shake, chips fly up-left, a few leaves drift down.
    hx, hy = PIVOT[0] - 3, PIVOT[1] - 6
    chop = []
    for i, shake in enumerate((-1, 1, 0, 0)):
        f = place(sway(layer, shake), dx=shake)
        t = i + 1
        dots(f, [(hx - 2 * t, hy - 3 * t + t * t * 0.6, 2), (hx - 3 * t, hy - 1 * t + t * t * 0.5, 2),
                 (hx - 1 * t, hy - 4 * t + t * t * 0.8, 1), (hx - 4 * t, hy - 2 * t + t * t * 0.7, 1)], shade(chip_c, 1.2))
        dots(f, [(PIVOT[0] + 6 - t, 10 + 4 * t, 2), (PIVOT[0] - 8 + t, 6 + 5 * t, 1)], shade(leaf_c, 1.15))
        chop.append(f)
    clips["hit"] = chop

    # Fall to the right, hinged at the cut; roots and shadow stay as the stump. Dust puff on landing.
    cut = int(32 * 0.80)
    upper = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    upper.alpha_composite(layer.crop((0, 0, 32, cut)), (0, 0))
    hinge = (PIVOT[0], PIVOT[1] - BASE32[1] + cut)
    fall = []
    angles = (4, 10, 20, 34, 52, 72, 88, 90)
    for i, a in enumerate(angles):
        f = rotate_about(place(upper), a, hinge)
        if a >= 88:
            dots(f, [(PIVOT[0] + 10, PIVOT[1] - 4, 3), (PIVOT[0] + 18, PIVOT[1] - 5, 2), (PIVOT[0] + 25, PIVOT[1] - 3, 3)],
                 (170, 160, 140, 220 if i == 6 else 140))
        fall.append(f)
    stump = place(stump_layer(layer, chip))
    for f in fall:  # the stump stays behind as the tree tips over
        under = stump.copy()
        under.alpha_composite(f)
        f.paste(under)
    clips["deplete"] = fall
    clips["empty"] = [stump]
    clips["respawn"] = [place(scale_from_base(layer, s)) for s in (0.3, 0.55, 0.8, 1.0)]
    return clips


def node_layer(node_id):
    return render(artgen.SUBJECTS[node_id][1], STYLES["pixel"])


def item_small(item_id, px):
    return render(artgen.SUBJECTS[item_id][1], STYLES["pixel"]).resize((px, px), Image.NEAREST)


def burst(f, cx, cy, t, colors, n=6, speed=3.0, grav=0.5, size=2, seed=0):
    """Particles flying out from (cx, cy) at step t (1..)."""
    rnd = random.Random(seed)
    pts = []
    for k in range(n):
        ang = math.radians(rnd.uniform(200, 340))  # upwards fan
        sp = speed * rnd.uniform(0.6, 1.2)
        x = cx + math.cos(ang) * sp * t
        y = cy + math.sin(ang) * sp * t + grav * t * t
        pts.append((x, y, size if k % 2 == 0 else 1))
    for i, c in enumerate(colors):
        dots(f, pts[i::len(colors)], c)


# Rocks: (ore colour for chips and glints)
ROCKS = {"rock_copper": "#d0844a", "rock_tin": "#c9ccd2", "rock_iron": "#a5624d", "rock_silver": "#d4dae2", "rock_coal": "#3a3634", "rock_gold": "#f0c848",
         "rock_duskite": "#8a68c0", "rock_starsteel": "#7fe3e0", "rock_aurorite": "#8ff0b0", "rock_skyshard": "#3f9fd8", "rock_rift_vein": "#c9c4ff", "rock_copper_seam": "#d0844a", "rock_starfall_seam": "#ffd27a", "rock_titanium": "#e4e0d8",
         "rock_clay": "#9a8a82", "rock_sand": "#e0c27a", "rock_deep_coal": "#2a2624", "rock_starsteel_vein": "#7fe3e0", "rock_fallen_star": "#ffd27a",
         **{"rock_" + g: col for g, col in artgen.GEMS.items()}}


def star_pulse(f, pulse):
    """A fallen star frame at glow `pulse` (0 dim .. 1 bright): dims its gold and lays a soft halo over the node."""
    px = f.load()
    dim = hexc("#7a5420")
    for y in range(f.height):
        for x in range(f.width):
            r, g, b, a = px[x, y]
            if a and r > 200 and g > 140 and b < 230:  # the metal (gold and its white-hot core)
                px[x, y] = mine_walls.mix(dim, (r, g, b, a), .3 + .7 * pulse)
    cx, cy = PIVOT[0], ROCK_FLOOR - ROCK_BASE32[1] + 17
    halo = Image.new("RGBA", f.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(halo)
    for k, r in enumerate((9, 6, 3)):
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=(255, 210, 120, int((24 + k * 22) * (0.2 + 0.8 * pulse))))
    return Image.alpha_composite(f, halo)


# Rocks sit on the floor line the worker stands on (their feet reach the frame's bottom rows): the 32x32 rock's base
# (row 31, its outline is row 30) lands on ROCK_FLOOR, over a soft contact shadow with a few pebbles, so it doesn't hover.
ROCK_FLOOR = 47
ROCK_BASE32 = (16, 31)


def rock_ground(f, s=1.0, grey=(138, 133, 128)):
    """Contact shadow and loose pebbles at the rock's foot, `s` its current scale (shrinks as it's mined out)."""
    if s <= 0.05:
        return
    sh = Image.new("RGBA", f.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    cx, half = PIVOT[0], 17 * s
    d.ellipse([cx - half, ROCK_FLOOR - 2, cx + half, ROCK_FLOOR + 1], fill=(12, 9, 7, 110))
    d.ellipse([cx - half + 3, ROCK_FLOOR - 1, cx + half - 3, ROCK_FLOOR + 1], fill=(12, 9, 7, 90))
    f.alpha_composite(sh)
    if s > 0.6:
        d = ImageDraw.Draw(f)
        for x, y, w in ((cx - 17, ROCK_FLOOR - 1, 2), (cx + 15, ROCK_FLOOR - 1, 3), (cx + 19, ROCK_FLOOR, 1)):
            d.rectangle([x - 1, y - 1, x + w, y + 1], fill=OUTLINE)
            d.rectangle([x, y, x + w - 1, y], fill=grey)


def place_rock(layer, s=1.0, dx=0, grey=(138, 133, 128)):
    """A rock frame: ground shadow first, then the rock (scaled from its base) standing on ROCK_FLOOR."""
    f = frame()
    rock_ground(f, s, grey)
    if s != 1.0:
        w = max(1, round(32 * s))
        layer = layer.resize((w, w), Image.NEAREST)
        ox, oy = round(ROCK_BASE32[0] * s), round(ROCK_BASE32[1] * s)
    else:
        ox, oy = ROCK_BASE32
    f.alpha_composite(layer, (PIVOT[0] - ox + dx, ROCK_FLOOR - oy))
    return f


# Where the pick's point lands on the rock's face at impact (player_draw "mine", frame 5), in the rock's frame.
ROCK_STRIKE = (PIVOT[0] + 1, ROCK_FLOOR - 27)


def rock_clips(rock_id):
    layer = node_layer(rock_id)
    ore = hexc(ROCKS[rock_id])
    grey = hexc("#8a8580")
    clips = {}
    idle = []
    for i in range(4):
        f = place_rock(layer, grey=grey)
        if i == 2:  # glint
            d = ImageDraw.Draw(f)
            gx, gy = PIVOT[0] + 3, ROCK_FLOOR - 12
            for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                d.point((gx + dx, gy + dy), fill=(255, 250, 220, 255 if dx == dy == 0 else 170))
        idle.append(f)
    if rock_id == "rock_fallen_star":  # the star breathes: its metal dims and brightens, with a halo (mine_walls' pulse)
        idle = [star_pulse(place_rock(layer, grey=grey), 0.5 - 0.5 * math.cos(i / 8 * 2 * math.pi)) for i in range(8)]
    clips["idle"] = idle
    hit = []
    sx, sy = ROCK_STRIKE
    for i, shake in enumerate((1, -1, 0, 0)):  # knocked away from the blow, then settles
        f = place_rock(layer, dx=shake, grey=grey)
        d = ImageDraw.Draw(f)
        if i < 2:  # a spark star where the point bites
            r = 3 - i
            for k in range(-r, r + 1):
                d.point((sx + k, sy), fill=(255, 240, 180, 255))
                d.point((sx, sy + k), fill=(255, 240, 180, 255))
            d.point((sx, sy), fill=(255, 255, 255, 255))
        burst(f, sx, sy, i + 1, [shade(ore, 1.1), grey], n=6, seed=3)
        hit.append(f)
    clips["hit"] = hit
    dep = []
    for i, sc in enumerate((1.0, 0.92, 0.75, 0.55, 0.35, 0.2)):
        f = place_rock(layer, sc, dx=(i % 2) * 2 - 1 if i < 3 else 0, grey=grey)
        dots(f, [(PIVOT[0] - 10 + i * 3, ROCK_FLOOR - 4 - i, 3), (PIVOT[0] + 4 + i * 2, ROCK_FLOOR - 6 - i, 2),
                 (PIVOT[0] - 4, ROCK_FLOOR - 8 - i * 2, 2)], (170, 160, 140, 220 - i * 25))
        dep.append(f)
    clips["deplete"] = dep
    rubble = frame()
    rock_ground(rubble, 0.55, grey)
    d = ImageDraw.Draw(rubble)
    for x, y, w in ((PIVOT[0] - 9, ROCK_FLOOR - 3, 5), (PIVOT[0] - 3, ROCK_FLOOR - 4, 6), (PIVOT[0] + 4, ROCK_FLOOR - 2, 4)):
        d.rectangle([x - 1, y - 1, x + w, y + 3], fill=OUTLINE)
        d.rectangle([x, y, x + w - 1, y + 2], fill=grey)
        d.point((x + 1, y), fill=shade(grey, 1.3))
    clips["empty"] = [rubble]
    clips["respawn"] = [place_rock(layer, sc, grey=grey) for sc in (0.3, 0.55, 0.8, 1.0)]
    return clips


# Fishing spots are drawn ON the water where the line lands (not the node's icon sprite): rings, a float and the catch's
# shadow under it, plus one detail per spot. spot -> (shadow colour, detail, detail colour). Details: cage (a shrimping
# cage under a buoy, hauled up on a catch), bubbles, glints, school, big, post, foam, lure.
SPOTS = {
    "spot_shrimp": ("#c98a6a", "cage", None),
    "spot_perch": ("#4a5a2a", "bubbles", "#d8f0ff"),
    "spot_trout": ("#3a4a3a", None, None),
    "spot_mackerel": ("#2a4a6a", "school", None),
    "spot_salmon": ("#6a7078", "bubbles", "#e8f4fa"),
    "spot_pike": ("#3a4a2a", "bubbles", "#d8f0c8"),
    "spot_mirror_deeps": ("#24384a", "big", None),
    "spot_sea_bass": ("#4a5866", "foam", "#eaf4fa"),
    "spot_catfish": ("#3a3026", "big", None),
    "spot_glimmerfin": ("#4fb0c8", "glints", "#fff6c0"),
    "spot_sturgeon": ("#2e3236", "big", None),
    "spot_moonray": ("#2a3050", "glints", "#c8d8ff"),
    "spot_ferry_landing": ("#2a3a4a", "post", None),
    "spot_sturgeon_falls": ("#3a3a40", "foam", "#f0faff"),
    "spot_anglerfish": ("#10141c", "lure", "#d8ff9a"),
    "spot_leviathan_pool": ("#1a1030", "lure", "#e0c0ff"),
}
# Where the line meets the water in the spot's frame: the fishing line ends here (art/stiff_poses.py FLOAT, in lane px),
# TREE_OFFSET left of the spot frame.
BOB = (47 - TREE_OFFSET, 32)
RIPPLE = (190, 225, 240)


def _ring(d, cx, cy, r, a, col=RIPPLE):
    if a > 0:
        d.ellipse([cx - r, cy - max(1, r // 3), cx + r, cy + max(1, r // 3)], outline=col + (int(a),))


def _float(d, x, y):
    d.rectangle([x - 1, y - 2, x + 1, y + 1], fill=OUTLINE)
    d.point((x, y - 1), fill=hexc("#e04a3a"))
    d.point((x, y), fill=hexc("#f4efe6"))


def _buoy(d, x, y):
    d.rectangle([x - 2, y - 2, x + 2, y + 1], fill=OUTLINE)
    d.rectangle([x - 1, y - 2, x + 1, y], fill=hexc("#e07a3a"))
    d.point((x, y - 2), fill=hexc("#f4efe6"))


def _cage(f, cx, top, wet, catch=None):
    """A wooden-framed shrimping cage with net sides and a funnel mouth; under water it's faded and tinted."""
    c = Image.new("RGBA", (15, 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    wood, mesh = hexc("#6b4a2e"), (200, 190, 160, 200)
    for x in range(2, 14, 3):
        d.line([(x, 1), (x, 6)], fill=mesh)
    d.line([(1, 4), (13, 4)], fill=mesh)
    if catch is not None:
        c.alpha_composite(catch, (3, 0))
    d.rectangle([0, 0, 14, 7], outline=wood)
    d.line([(1, 0), (13, 0)], fill=shade(wood, 1.3))
    d.ellipse([5, 2, 9, 6], outline=(40, 30, 25, 255))
    if wet:
        px = c.load()
        for y in range(c.height):
            for x in range(c.width):
                r, g, b, a = px[x, y]
                if a:
                    px[x, y] = ((r + 40) // 3, (g + 90) // 3, (b + 130) // 3, int(a * 0.6))
    f.alpha_composite(c, (cx - 7, top))


def spot_clips(spot_id, catch_item):
    """Fishing spot on the water: rings round a bobbing float, the catch's shadow circling under it and the spot's
    detail. A catch is a splash with the fish leaping out and diving back (a cage spot hauls its cage up instead).
    "rest": the spot while nobody fishes it (WorkScene): no float, rings or cage, only the catch's shadow and detail."""
    shadow, detail, dcol = SPOTS[spot_id]
    shadow = hexc(shadow)
    bx, by = BOB
    idle, rest = [], []
    for i in range(16):
        resting = i >= 8
        f = frame()
        d = ImageDraw.Draw(f)
        ph = i / 8 * 2 * math.pi
        if detail == "cage":
            if not resting:
                _cage(f, bx, by + 3, True)
                d.line([(bx, by + 1), (bx, by + 3)], fill=(184, 160, 112, 160))
        else:
            fishes = [(0, 0)] if detail != "school" else [(-4, 0), (0, 1), (4, 0)]
            r = 7 if detail == "big" else 3
            for k, (ox, oy) in enumerate(fishes):
                sx = bx + ox + int(round((5 if detail != "school" else 2) * math.sin(ph + k)))
                d.ellipse([sx - r, by + 1 + oy, sx + r, by + 3 + oy], fill=shadow[:3] + (120,))
                tail = r + 1 if math.cos(ph + k) > 0 else -r - 1
                d.point((sx + tail, by + 2 + oy), fill=shadow[:3] + (120,))
        if not resting:
            _ring(d, bx, by + 1, 2 + (i % 4) * 2, 210 - (i % 4) * 50)
            _ring(d, bx, by + 1, 2 + ((i + 2) % 4) * 2, 140 - ((i + 2) % 4) * 35)
        if detail == "bubbles" and i % 2 == 0:
            d.point((bx + 4 + i % 3, by - (i % 4)), fill=hexc(dcol, 200))
        elif detail == "glints":
            for k in range(3):
                a = int(120 + 120 * math.sin(ph + k * 2.4))
                if a > 0:
                    d.point((bx - 5 + k * 5, by - 1 - (k + i) % 3), fill=hexc(dcol, a))
        elif detail == "lure":
            a = int(150 + 100 * math.sin(ph))
            d.point((bx - 3, by + 4), fill=hexc(dcol, a))
            d.point((bx - 3, by + 3), fill=hexc(dcol, a // 3))
        elif detail == "post":  # mooring post with a rope into the water
            d.rectangle([bx + 9, by - 8, bx + 11, by + 2], fill=hexc("#4a3220"))
            d.point((bx + 10, by - 8), fill=hexc("#6b4a2e"))
            d.line([(bx + 9, by - 5), (bx + 5, by + 1)], fill=hexc("#b8a070"))
        elif detail == "foam":
            for k in range(5):
                d.point((bx - 8 + k * 4 + (i + k) % 2, by - 1 + (i + k) % 2), fill=hexc(dcol, 200))
        if resting:
            rest.append(f)
            continue
        bobbing = 1 if i % 2 else 0
        (_buoy if detail == "cage" else _float)(d, bx, by + bobbing)
        idle.append(f)

    hit = []
    splash = [RIPPLE + (200,), (255, 255, 255, 230)]
    if detail == "cage":  # hauled up dripping with the catch inside, then lowered back
        catch = item_small(catch_item, 8)
        for i, lift in enumerate((3, 9, 14, 15, 14, 9, 4)):
            f = frame()
            d = ImageDraw.Draw(f)
            _ring(d, bx, by + 1, 3 + i * 2, 230 - i * 30, (230, 245, 250))
            top = by + 3 - lift
            _cage(f, bx, top, False, catch)
            d.line([(bx, top), (bx, top - 4)], fill=hexc("#b8a070"))
            for k in range(3):  # drips
                yy = top + 8 + ((i * 3 + k * 4) % 7)
                if yy < by:
                    d.point((bx - 5 + k * 5, yy), fill=(200, 235, 250, 220))
            if i in (0, 6):
                burst(f, bx, by, 2, splash, n=8, speed=2.0, seed=5)
            hit.append(f)
        return {"idle": idle, "rest": rest, "hit": hit}
    fish = item_small(catch_item, 12)
    arc = ((0, 0), (2, -7), (5, -13), (8, -16), (11, -14), (13, -8), (14, -2))
    for i, (ax, ay) in enumerate(arc):
        f = frame()
        d = ImageDraw.Draw(f)
        _ring(d, bx, by + 1, 3 + i * 2, 230 - i * 30, (230, 245, 250))
        if i < 4:  # splash crown
            hgt = (3, 5, 3, 1)[i]
            for dx in (-3, -1, 1, 3):
                d.line([(bx + dx, by), (bx + dx + dx // 2, by - hgt + abs(dx) // 2)], fill=(235, 248, 255, 230))
        burst(f, bx, by, i + 1, splash, n=10, speed=2.4, seed=5)
        if i < 6:
            f.alpha_composite(fish.rotate(-20 - i * 30, resample=Image.NEAREST), (bx - 6 + ax, by - 8 + ay))
        else:  # dives back in
            _ring(d, bx + 14, by + 1, 3, 200, (230, 245, 250))
        hit.append(f)
    return {"idle": idle, "rest": rest, "hit": hit}


def bench_frame(item, lift=0):
    """Carving bench: a wooden table with the piece being made on it."""
    f = frame()
    d = ImageDraw.Draw(f)
    cx, base = PIVOT[0], PIVOT[1]
    wood, dark = hexc("#8a5a32"), hexc("#5a3b1f")
    d.rectangle([cx - 13, base - 13, cx + 12, base - 9], fill=OUTLINE)
    d.rectangle([cx - 12, base - 12, cx + 11, base - 10], fill=wood)
    d.line([(cx - 12, base - 12), (cx + 11, base - 12)], fill=shade(wood, 1.3))
    for lx in (cx - 10, cx + 8):  # legs
        d.rectangle([lx - 1, base - 9, lx + 1, base], fill=OUTLINE)
        d.line([(lx, base - 9), (lx, base - 1)], fill=dark)
    piece = item_small(item, 14)
    f.alpha_composite(piece, (cx - 7, base - 25 - lift))
    return f


def bench_clips(item):
    clips = {"idle": [bench_frame(item), bench_frame(item)]}
    hit = []
    for i in range(4):
        f = bench_frame(item, lift=1 if i == 0 else 0)
        burst(f, PIVOT[0] - 4, PIVOT[1] - 16, i + 1, [hexc("#e6c88a"), hexc("#c99a5c"), hexc("#f4e2b8")], n=8, speed=2.6, grav=0.7, size=1, seed=4)
        hit.append(f)
    clips["hit"] = hit
    return clips


def sawhorse_frame(item, lift=0, k=0):
    """Construction: a board across two sawhorses with the piece being built on it (its item sprite)."""
    f = frame()
    d = ImageDraw.Draw(f)
    cx, base = PIVOT[0], PIVOT[1]
    wood, dark, board = hexc("#9a6a3c"), hexc("#5a3b1f"), hexc("#dcb47c")
    for sx in (cx - 9, cx + 8):  # sawhorses: splayed legs under a short beam
        d.line([(sx - 4, base), (sx, base - 10)], fill=OUTLINE, width=3)
        d.line([(sx + 4, base), (sx, base - 10)], fill=OUTLINE, width=3)
        d.line([(sx - 4, base - 1), (sx, base - 10)], fill=dark)
        d.line([(sx + 4, base - 1), (sx, base - 10)], fill=wood)
    d.rectangle([cx - 15, base - 13, cx + 14, base - 9], fill=OUTLINE)  # the board
    d.rectangle([cx - 14, base - 12, cx + 13, base - 10], fill=board)
    d.line([(cx - 14, base - 12), (cx + 13, base - 12)], fill=shade(board, 1.2))
    d.point((cx - 9 + k % 2 * 18, base - 11), fill=shade(board, 0.7))
    piece = item_small(item, 16)
    f.alpha_composite(piece, (cx - 8, base - 28 - lift))
    return f


def sawhorse_clips(item):
    clips = {"idle": [sawhorse_frame(item, 0, 0), sawhorse_frame(item, 0, 1)]}
    hit = []
    for i in range(4):
        f = sawhorse_frame(item, lift=1 if i == 0 else 0)
        burst(f, PIVOT[0] - 3, PIVOT[1] - 14, i + 1, [hexc("#e6c88a"), hexc("#c99a5c"), hexc("#f4e2b8")], n=9, speed=2.4, grav=0.6, size=1, seed=21)
        hit.append(f)
    clips["hit"] = hit
    return clips


def desk_frame(item, glow=0.0):
    """Scribe's writing desk: a slanted top with the glyph tablet on it, glowing as it is finished."""
    f = frame()
    d = ImageDraw.Draw(f)
    cx, base = PIVOT[0], PIVOT[1]
    wood, dark = hexc("#5a3b2a"), hexc("#3a261a")
    d.polygon([(cx - 13, base - 10), (cx + 12, base - 15), (cx + 12, base - 11), (cx - 13, base - 6)], fill=OUTLINE)
    d.polygon([(cx - 12, base - 10), (cx + 11, base - 14), (cx + 11, base - 12), (cx - 12, base - 8)], fill=wood)
    for lx in (cx - 10, cx + 9):  # legs
        d.rectangle([lx - 1, base - 9, lx + 1, base], fill=OUTLINE)
        d.line([(lx, base - 9), (lx, base - 1)], fill=dark)
    d.rectangle([cx - 14, base - 15, cx - 10, base - 10], fill=OUTLINE)  # ink pot, at the near end for the quill (craft_poses)
    d.rectangle([cx - 13, base - 14, cx - 11, base - 11], fill=hexc("#2a3a6a"))
    piece = item_small(item, 14)
    if glow > 0:
        tint = Image.new("RGBA", piece.size, (150, 170, 255, int(120 * glow)))
        piece = Image.composite(Image.alpha_composite(piece, tint), piece, piece.split()[3])
    f.alpha_composite(piece, (cx - 9, base - 26))
    return f


def desk_clips(item, magic=True):
    """Inscription (magic): rest, the desk while nobody works it; idle, the working loop: rune rings turning, light
    rising, sparks spiralling up (art/library.py); hit, the finish: a flash and a ring of light spreading out. In the
    glyph's colour. Cartography's map table (not magic): the piece glows a little and a few sparks fly when done."""
    if not magic:
        hit = []
        for i in range(4):
            f = desk_frame(item, 1.0 - i * 0.25)
            burst(f, PIVOT[0] - 2, PIVOT[1] - 19, i + 1, [hexc("#b8c8ff"), hexc("#6f86d6"), (255, 255, 255, 255)], n=8, speed=2.2, grav=-0.2, size=1, seed=7)
            hit.append(f)
        return {"idle": [desk_frame(item), desk_frame(item, 0.3)], "hit": hit}
    col = artgen.GLYPHS.get(item[len("glyph_"):], library.ARCANE) if item.startswith("glyph_") else library.ARCANE
    return {
        "rest": [desk_frame(item), desk_frame(item, 0.3)],
        "idle": [library.magic_desk(desk_frame, burst, PIVOT, item, col, t) for t in range(8)],
        "hit": [library.magic_desk(desk_frame, burst, PIVOT, item, col, 8, k) for k in range(4)],
    }


def pyre_clips(node_id):
    """Devotion: the pyre's flames flicker; a burn flares it and sparks fly up."""
    layer = node_layer(node_id)
    green = node_id == "pyre_elderwood"
    sparks = [hexc("#9ae8a0"), hexc("#eaffd0")] if green else [hexc("#ffe27a"), hexc("#f6a33a")]
    idle = []
    for k in range(4):
        f = place(layer)
        d = ImageDraw.Draw(f)
        for j in range(2):  # embers drifting up out of the flames
            x = PIVOT[0] - 4 + ((k * 5 + j * 7) % 9)
            y = PIVOT[1] - 30 - ((k * 3 + j * 5) % 8)
            d.point((x, y), fill=sparks[j])
        idle.append(f)
    hit = []
    for i in range(4):
        f = place(layer, dy=-1 if i == 0 else 0)
        burst(f, PIVOT[0], PIVOT[1] - 26, i + 1, sparks, n=10, speed=2.0, grav=-0.15, size=1, seed=11)
        hit.append(f)
    return {"idle": idle, "hit": hit}


def incense_clips(item_id):
    """Devotion's incense recipes: the stick smoulders in its dish; rolling one puffs coloured smoke."""
    layer = node_layer(item_id)
    col = hexc(artgen.INCENSE[item_id][0])
    idle = []
    for k in range(4):
        f = place(layer)
        d = ImageDraw.Draw(f)
        for j in range(3):  # a wisp drifting up
            x = PIVOT[0] - 1 + ((k + j) % 3)
            y = PIVOT[1] - 34 - j * 4 - (k % 2)
            d.point((x, y), fill=(210, 206, 200, 200 - j * 50))
        idle.append(f)
    hit = []
    for i in range(4):
        f = place(layer)
        burst(f, PIVOT[0], PIVOT[1] - 26, i + 1, [shade(col, 1.3), col, (220, 216, 210, 220)], n=8, speed=1.6, grav=-0.12, size=1, seed=17)
        hit.append(f)
    return {"idle": idle, "hit": hit}


def cauldron_frame(liquid, k=0, rise=0.0):
    """Herblore: a black cauldron on a small fire, the brew (its potion's colour) bubbling in it."""
    f = frame()
    d = ImageDraw.Draw(f)
    cx, base = PIVOT[0], PIVOT[1]
    for i, col in enumerate(("#e2512b", "#f59a2f", "#ffe27a")):  # the fire under it
        h = 4 - i + (k + i) % 2
        d.polygon([(cx - 6 + i * 2, base), (cx + 5 - i * 2, base), (cx, base - h)], fill=hexc(col))
    pot, rim = hexc("#2c2a30"), hexc("#45424a")
    d.ellipse([cx - 11, base - 18, cx + 10, base - 2], fill=OUTLINE)
    d.ellipse([cx - 10, base - 17, cx + 9, base - 3], fill=pot)
    d.rectangle([cx - 12, base - 18, cx + 11, base - 16], fill=OUTLINE)
    d.rectangle([cx - 11, base - 18, cx + 10, base - 17], fill=rim)
    d.ellipse([cx - 9, base - 20, cx + 8, base - 16], fill=liquid)
    d.line([(cx - 6, base - 19), (cx + 3, base - 19)], fill=shade(liquid, 1.35))
    for j in range(2):  # bubbles rising off the brew
        x = cx - 5 + ((k * 4 + j * 7) % 11)
        y = base - 22 - ((k * 2 + j * 5) % 6) - int(rise * 6)
        d.ellipse([x - 1, y - 1, x + 1, y + 1], outline=shade(liquid, 1.4))
    return f


def cauldron_clips(potion_id):
    liquid = hexc(artgen.POTIONS[potion_id][0])
    clips = {"idle": [cauldron_frame(liquid, k) for k in range(4)]}
    hit = []
    for i in range(4):
        f = cauldron_frame(liquid, i, rise=i / 3)
        burst(f, PIVOT[0], PIVOT[1] - 20, i + 1, [shade(liquid, 1.3), liquid, (255, 255, 255, 220)], n=8, speed=2.0, grav=-0.1, size=1, seed=13)
        hit.append(f)
    clips["hit"] = hit
    return clips


def npc_clips(npc_id):
    layer = node_layer(npc_id)
    clips = {"idle": [place(layer), place(layer, dy=1)]}
    hit = []
    for i, dx in enumerate((1, 1, 0)):
        f = place(layer, dx=dx)
        if i < 2:  # the purse comes away: a gold glint at the hip
            d = ImageDraw.Draw(f)
            gx, gy = PIVOT[0] - 7 - i * 2, PIVOT[1] - 12 - i
            d.rectangle([gx - 1, gy - 1, gx + 2, gy + 2], fill=OUTLINE)
            d.rectangle([gx, gy, gx + 1, gy + 1], fill=hexc("#f3cd75"))
        hit.append(f)
    clips["hit"] = hit
    alert = []
    for i, dy in enumerate((-2, -1, 0, 0)):
        f = place(layer, dy=dy)
        d = ImageDraw.Draw(f)
        if i != 3:
            x, y = PIVOT[0] + 1, 3 + dy
            d.rectangle([x - 2, y - 1, x + 2, y + 9], fill=OUTLINE)
            d.rectangle([x - 1, y, x + 1, y + 5], fill=hexc("#e04a3a"))
            d.rectangle([x - 1, y + 7, x + 1, y + 8], fill=hexc("#e04a3a"))
        alert.append(f)
    clips["alert"] = alert
    return clips


# Foraging plants: (leaf colour, colour of what comes off when picked)
PLANTS = {"flax_patch": ("#7aa04a", "#7f9fe8"), "berry_bush": ("#4a7d34", "#c2384a"), "nesting_hedge": ("#3f6b3a", "#efe8da"),
          "mushroom_ring": ("#4f7a3a", "#9a5a32"), "flax_field": ("#7aa04a", "#7f9fe8"), "cotton_bush": ("#5f7a3a", "#f4f0e8"),
          "sunfruit_bush": ("#3f7a3a", "#f0a030"), "cliffside_nests": ("#8a6237", "#efe8da"),
          "glowcap_hollow": ("#2f4a3a", "#7fe3e0"), "silverbark_thicket": ("#a8c8e0", "#c8d0dc"),
          "starbloom_glade": ("#4f8a4a", "#e8e4ff"), "henhouse": ("#8a5a32", "#efe8da"),
          "marsh_herb_beds": ("#3f6a4a", "#a080d0")}


# What each gives (its first output in ContentDb), tossed into the basket in the work scene.
PLANT_GIVES = {"flax_patch": "flax", "berry_bush": "wild_berries", "nesting_hedge": "feather", "mushroom_ring": "mushroom", "flax_field": "flax",
               "cotton_bush": "cotton", "sunfruit_bush": "sunfruit", "cliffside_nests": "bird_nest", "glowcap_hollow": "glowcap",
               "silverbark_thicket": "bark_silver", "starbloom_glade": "starbloom", "henhouse": "feather", "marsh_herb_beds": "mint"}


def plant_clips(plant_id):
    """Foraging: the plant sways in the breeze; the cut squashes it, it springs up past rest and settles, and leaves and
    bits fly up (mockups/forage-rework)."""
    leaf, bit = (hexc(c) for c in PLANTS[plant_id])
    layer = node_layer(plant_id)
    clips = {"idle": [place(sway(layer, dx)) for dx in (0, 1, 0, -1)]}
    hit = []
    for i, (sx, sy) in enumerate(((1.12, 0.84), (0.92, 1.12), (1.04, 0.96), (1.0, 1.0))):
        f = frame()
        f.alpha_composite(layer.resize((round(32 * sx), round(32 * sy)), Image.NEAREST),
                          (PIVOT[0] - round(BASE32[0] * sx), PIVOT[1] - round(BASE32[1] * sy)))
        burst(f, PIVOT[0] - 2, PIVOT[1] - 14, i + 1, [shade(leaf, 1.25), bit, shade(leaf, 0.9), shade(bit, 1.3)], n=14, speed=3.2, grav=0.45, size=1, seed=11)
        hit.append(f)
    clips["hit"] = hit
    return clips


def survey_clips(node_id):
    """Cartography: the land patch with its pennant fluttering; a survey kicks up dust and a scrap of map paper."""
    ground, feat, _ = artgen.SURVEYS[node_id]
    layer = node_layer(node_id)
    clips = {"idle": [place(layer), place(layer, 0, 0)]}
    d = ImageDraw.Draw(clips["idle"][1])  # the pennant's tip flicks
    tip = (PIVOT[0] - BASE32[0] + 12, PIVOT[1] - BASE32[1] + 19)
    d.point([tip], fill=hexc("#c8402e"))
    hit = []
    for i in range(4):
        f = place(layer, 0, -1 if i == 0 else 0)
        burst(f, PIVOT[0] - 6, PIVOT[1] - 6, i + 1, [shade(hexc(ground), 1.3), hexc("#e6d4a6"), hexc(feat)], n=8, speed=2.2, grav=0.6, size=1, seed=21)
        hit.append(f)
    clips["hit"] = hit
    return clips


# Farming plots (ContentDb.Farming): the colour of the crop that flies up on a harvest.
FARM_CROPS = {"charcoal_patch": "#2a2420", "potato_patch": "#c49a5a", "onion_patch": "#c8743a", "cabbage_patch": "#8cc05a", "wheat_field": "#e0b24a",
              "pumpkin_patch": "#e07a26", "moonmelon_patch": "#6a8ad0", "emberpepper_patch": "#d83a26",
              "starwheat_field": "#f6e08a"}

FARM_CROPS.update({h + "_planter": artgen.HERBS[h][1] or artgen.HERBS[h][0] for h in artgen.HERBS})
FARM_CROPS.update({t: col for t, (_, _, col, _) in artgen.FRUIT_TREES.items()})


def chore_clips(node_id):
    """A farmhand's, stablehand's or deckhand's chores and Husbandry's animals (WorkScene.cs, PenField.cs): the job
    sways a little (idle); each go (an animal's harvest) kicks up its bits (hit)."""
    table = artgen.CHORES if node_id in artgen.CHORES else artgen.DOCK_CHORES if node_id in artgen.DOCK_CHORES else artgen.BARN_CHORES if node_id in artgen.BARN_CHORES else artgen.RARE_ANIMALS if node_id in artgen.RARE_ANIMALS else artgen.ANIMALS
    cols = [hexc(c) for c in table[node_id][1]]
    layer = node_layer(node_id)
    clips = {"idle": [place(sway(layer, dx)) for dx in (0, 1, 0, -1)]}
    hit = []
    for i, shake in enumerate((-1, 1, -1, 0)):
        f = place(sway(layer, shake))
        burst(f, PIVOT[0] - 4, PIVOT[1] - 10, i + 1, cols, n=8, speed=2.4, grav=0.5, size=1, seed=17)
        hit.append(f)
    clips["hit"] = hit
    return clips


def plot_clips(plot_id):
    """Farming (FarmScene.cs): grow (4 frames: bare soil, sprouts, leafy, ripe), idle (the ripe crop swaying), hit
    (the crop picked: bits fly off; a bed or planter is bare again, a tree stays) and untilled (1 frame: nothing
    planted). Vegetable beds, herb planters and fruit trees each have their own look."""
    tree = plot_id in artgen.FRUIT_TREES
    if tree:
        _, leaf, col, shape = artgen.FRUIT_TREES[plot_id]
        head = artgen.tree_head(leaf, col, shape)
        stages = [render(artgen.tree_crop(head, k), STYLES["pixel"]) for k in range(4)]
        untilled = artgen.orchard_untilled()
    elif plot_id.endswith("_planter"):
        head = artgen.herb_head(plot_id[:-len("_planter")])
        stages = [render(artgen.planter_crop(head, k), STYLES["pixel"]) for k in range(4)]
        untilled = artgen.planter_untilled()
    else:
        head = artgen.FARM_PLOTS[plot_id]
        stages = [render(artgen.plot_crop(head, k), STYLES["pixel"]) for k in range(4)]
        untilled = artgen.plot_untilled()
    crop = hexc(FARM_CROPS[plot_id])
    clips = {"grow": [place(l) for l in stages],
             "idle": [place(sway(stages[3], dx)) for dx in (0, 1, 0, -1)],
             "untilled": [place(render(untilled, STYLES["pixel"]))]}
    hit = []
    for i in range(4):
        f = place(stages[3] if i == 0 else stages[2 if tree else 0])
        burst(f, PIVOT[0] - 4, PIVOT[1] - 10, i + 1, [crop, shade(crop, 1.3), hexc("#5f9a43"), hexc("#5a3c26")],
              n=9, speed=2.4, grav=0.5, size=1, seed=13)
        hit.append(f)
    clips["hit"] = hit
    return clips


# Sailing voyages (ContentDb.Sailing): what comes aboard on each trip (a wage for deckhands, cargo after).
VOYAGES = {"crew_ferry": "coins", "crew_fishing_boat": "coins", "crew_merchant_ship": "coins",
           "sail_coastal_run": "raw_trout", "sail_island_hop": "feather", "sail_river_trade": "log_maple", "sail_chart_waters": "coins",
           "sail_trade_route": "raw_salmon", "sail_far_isles": "ore_duskite", "sail_edge_of_map": "ore_starsteel",
           "sail_firmament": "coins"}


# Apprentice crew jobs happen aboard someone else's ship: the scene is its deck (NODE_BACKGROUNDS) and the target
# is the mast you haul on. (sail colour, sail shape, what sits at the mast's foot)
CREW_RIGS = {"crew_ferry": ("#efe8da", "pennant", "bench"), "crew_fishing_boat": ("#d9c8a0", "lateen", "net"),
             "crew_merchant_ship": ("#efe8da", "square", "crates")}


def rig_frame(node_id, fill, coin=None):
    """One frame of a crew job's mast. fill: 0 slack .. 3 full of wind. coin: rise of the wage (None: no coin)."""
    cloth, shape, foot = CREW_RIGS[node_id]
    cloth, dark, wood = hexc(cloth), shade(hexc(cloth), 0.75), hexc("#6b4426")
    f = frame()
    d = ImageDraw.Draw(f)
    mx, base = PIVOT[0] + 4, PIVOT[1]
    # foot of the mast: what this ship carries
    if foot == "crates":
        for x0, y0 in ((mx + 4, base - 7), (mx + 12, base - 7), (mx + 8, base - 14)):
            d.rectangle([x0 - 1, y0 - 1, x0 + 7, y0 + 7], fill=OUTLINE)
            d.rectangle([x0, y0, x0 + 6, y0 + 6], fill=hexc("#a8784a"))
            d.line([(x0, y0), (x0 + 6, y0 + 6)], fill=hexc("#7a5130"))
    elif foot == "net":
        d.polygon([(mx + 3, base), (mx + 20, base), (mx + 16, base - 8), (mx + 6, base - 9)], fill=OUTLINE)
        d.polygon([(mx + 4, base - 1), (mx + 19, base - 1), (mx + 15, base - 7), (mx + 7, base - 8)], fill=hexc("#8a7a5a"))
        for k in range(4):
            d.line([(mx + 7 + k * 3, base - 7), (mx + 6 + k * 3, base - 1)], fill=hexc("#c9b88a"))
        d.line([(mx + 6, base - 4), (mx + 18, base - 4)], fill=hexc("#c9b88a"))
    else:  # ferry: a passengers' bench
        d.rectangle([mx + 4, base - 8, mx + 22, base - 5], fill=OUTLINE)
        d.rectangle([mx + 5, base - 7, mx + 21, base - 6], fill=hexc("#b8945a"))
        for x in (mx + 6, mx + 19):
            d.rectangle([x - 1, base - 5, x + 1, base], fill=OUTLINE)
    # mast and stays
    top = 3
    d.line([(mx - 12, base), (mx, top + 2)], fill=hexc("#3a2a1a"))
    d.line([(mx + 24, base - 2), (mx, top + 2)], fill=hexc("#3a2a1a"))
    d.rectangle([mx - 2, top, mx + 2, base], fill=OUTLINE)
    d.rectangle([mx - 1, top + 1, mx + 1, base], fill=wood)
    b = fill  # how far the cloth bellies out
    if shape == "square":  # two square sails on yards
        for y0, y1, half in ((top + 4, top + 18, 13), (top + 20, top + 33, 15)):
            d.rectangle([mx - half - 1, y0 - 2, mx + half + 1, y0], fill=OUTLINE)
            d.line([(mx - half, y0 - 1), (mx + half, y0 - 1)], fill=wood)
            pts = [(mx - half, y0), (mx + half, y0), (mx + half - 1 + b, y1), (mx - half + 1 + b, y1)]
            d.polygon(pts, fill=OUTLINE)
            d.polygon([(x + (1 if x < mx else -1), y + (1 if y == y0 else -1)) for x, y in pts], fill=cloth)
            d.line([(mx - half + 2 + b, (y0 + y1) // 2), (mx + half - 2 + b, (y0 + y1) // 2)], fill=dark)
    elif shape == "lateen":  # one slanted triangular sail
        pts = [(mx + 1, top + 4), (mx + 1, base - 12), (mx + 18 + b, base - 12)]
        d.polygon([(pts[0][0], pts[0][1] - 1), (pts[1][0], pts[1][1] + 1), (pts[2][0] + 2, pts[2][1] + 1)], fill=OUTLINE)
        d.polygon(pts, fill=cloth)
        d.line([(mx + 3, top + 14), (mx + 9 + b, base - 13)], fill=dark)
        d.line([(mx, base - 11), (mx + 20 + b, base - 11)], fill=wood)  # boom
    else:  # pennant: a small sail and the ferry's flag
        pts = [(mx + 1, top + 10), (mx + 1, base - 14), (mx + 13 + b, base - 14)]
        d.polygon([(pts[0][0], pts[0][1] - 1), (pts[1][0], pts[1][1] + 1), (pts[2][0] + 2, pts[2][1] + 1)], fill=OUTLINE)
        d.polygon(pts, fill=cloth)
        flag = [(mx + 2, top), (mx + 11 + b, top + 2 + (b % 2)), (mx + 2, top + 5)]
        d.polygon(flag, fill=hexc("#c2384a"))
    if coin is not None:
        f.alpha_composite(item_small("coins", 12), (mx - 14, base - 18 - coin))
    return f


def crew_clips(node_id):
    """Apprentice crew: the sails shiver; a finished trip fills them and pays the wage."""
    clips = {"idle": [rig_frame(node_id, b) for b in (0, 1, 1, 0)]}
    clips["hit"] = [rig_frame(node_id, b, coin=c) for b, c in ((1, 0), (2, 5), (3, 9), (2, 12))]
    return clips


def boat_clips(node_id):
    """Sailing: the boat rides the swell; a finished trip is a splash at the bow and the cargo swung aboard."""
    layer = node_layer(node_id)
    cargo = item_small(VOYAGES[node_id], 12)
    spray = [(190, 225, 240, 220), (255, 255, 255, 230)]
    clips = {"idle": [place(layer, dy=dy) for dy in (0, 0, 1, 1)]}
    hit = []
    for i, (dy, lift) in enumerate(((1, 0), (0, 5), (-1, 9), (0, 12))):
        f = place(layer, dy=dy)
        burst(f, PIVOT[0] - 12, PIVOT[1] - 6, i + 1, spray, n=8, speed=2.0, grav=0.45, size=1, seed=9)
        f.alpha_composite(cargo, (PIVOT[0] - 6, PIVOT[1] - 22 - lift))
        hit.append(f)
    clips["hit"] = hit
    return clips


# Skipper voyages: you're aboard your own skiff at the tiller. The worker clip ("<who>_steer", SW x SW frames) is the
# whole boat with its helmsman; the node's own clips are just the water at the bow (WorkScene.cs: NodeDef.SceneVerb).
# Smelting's crucible: the colour of the ore lumps in it (the furnace scene, verb "smelt": art/forge.py).
SMELT_ORE = {"smelt_copper": "#d0844a", "smelt_bronze": "#c9ccd2", "smelt_iron": "#a5624d", "smelt_silver": "#d4dae2", "smelt_steel": "#a5624d",
             "smelt_titanium": "#e4e0d8", "smelt_gold": "#f0c848", "smelt_duskite": "#8a68c0", "smelt_starsteel": "#7fe3e0",
             "smelt_starforged": "#7fe3e0", "smelt_aurorite": "#8ff0b0", "smelt_astralite": "#c9c4ff"}
NODE_VERBS = {"sail_coastal_run": "steer", "sail_chart_waters": "steer", "sail_island_hop": "steer", "sail_river_trade": "steer", **{n: "smelt" for n in SMELT_ORE},
              "mend_fences": "build", **{n: v for v, n in chore_poses.VERBS.items()}}  # Farming's chores (tilling: its own hoe)
SW = 48 - 26 + 48  # one lane: the worker frame plus the target TREE_OFFSET in (WorkScene.LaneUnits)
BOW = (42, 31)  # where the bow meets the water, in the node's frame (TREE_OFFSET right of the boat's frame)


# Captain voyages: your ship, with your hired sailors at their stations on it (WorkScene: SceneVerb "ship").
# One clip per crew count: <node>_ship<k> (k sailors, 0-4) and <node>_mate<k> (the First Mate in your place, 1-4),
# SHIP_W x SHIP_W frames with the scene in the bottom 48 rows. The node's own clips are the spray at the bow; WorkScene
# puts that frame at the right end of the ship's (so SHIP_BOW is SHIP_W - 48 left of the bow in ship coordinates).
SHIPS = {"sail_trade_route": ("#7a5130", "#efe8da"), "sail_far_isles": ("#6b4426", "#f4ead2"), "sail_edge_of_map": ("#3e3a44", "#c8c0b0"),
         "sail_firmament": ("#2e3a54", "#dfe8f2")}
SHIP_W = 160
SHIP_CREW = 4  # stations: helm, mainmast brace, cargo hatch, crow's nest
SHIP_BOW = (31, 31)
MATE = dict(cloth="#4a5a6a", hat="#e0b030", skin="#d9a878")  # the First Mate (the foreman's colours)


def bow_clips(node_id):
    """A steered voyage's target: a ripple at the bow; a finished trip throws spray as the gust drives her on."""
    foam = [(190, 225, 240, 220), (255, 255, 255, 230)]
    idle = []
    for k in range(4):
        f = frame()
        d = ImageDraw.Draw(f)
        x, y = SHIP_BOW if node_id in SHIPS else BOW
        d.line([(x - 6 + k % 2, y + 8), (x - 2 + k % 2, y + 8)], fill=foam[1])
        d.line([(x - 1, y + 9 - (k % 2)), (x + 3, y + 9 - (k % 2))], fill=foam[0])
        idle.append(f)
    hit = []
    for i in range(4):
        f = frame()
        x, y = SHIP_BOW if node_id in SHIPS else BOW
        burst(f, x, y + 4, i + 1, foam, n=12 if node_id in SHIPS else 10, speed=2.2, grav=0.45, size=1, seed=9)
        hit.append(f)
    return {"idle": idle, "hit": hit}


def target_clips(skill, node_id):
    """Every clip for one node of a skill's work scene."""
    if skill == "woodcutting":
        return dict(tree_clips(node_id), **wood_strip.clips(node_id))  # small (the fallback), and tall for the work scene and the title screen
    if skill == "mining":
        return rock_clips(node_id)
    if skill == "fishing":
        # small (the fallback), and the work scene's
        return dict(spot_clips(node_id, SPOT_CATCH[node_id]), **fish_poses.spot_clips(node_id, lambda px: item_small(SPOT_CATCH[node_id], px)))
    if skill == "smithing":
        if node_id in SMELT_ORE:  # the furnace and mould (art/forge.py)
            small = forge.smelt_clips(frame, item_small(RECIPE_OUTPUT[node_id], 14), SMELT_ORE[node_id], burst)
        else:
            small = forge.anvil_clips(item_small(RECIPE_OUTPUT[node_id], 14))
        return dict(small, **forge_bench.node_clips(node_id, item_small(RECIPE_OUTPUT[node_id], 32), item_small(forge_bench.raw(node_id), 32)))  # small (the fallback), and the work scene's
    if skill == "cooking":  # the cast-iron range (art/pantry.py: the fallback), and the work scene's
        return dict(pantry.range_clips(frame), **cook_station.node_clips(node_id, lambda item: item_small(item, 32)))
    if skill == "crafting":
        item = CRAFT_SHOW.get(node_id, node_id[len("craft_"):])
        return dict(bench_clips(item), **craft_bench.node_clips(node_id, item_small(item, 32)))  # small (the fallback), and the work scene's
    if skill == "fletching":
        return bench_clips(node_id[len("fletch_"):])
    if skill == "inscription":
        made = node_id[len("inscribe_"):]
        small = desk_clips(made if made.startswith("staff_") or made == "parchment" else "glyph_" + made)  # the fallback
        return dict(small, **scribe_altar.clips(made, item_small))  # and the work scene's
    if skill == "thieving":  # small (the fallback), and the work scene's
        small = npc_clips(node_id)
        return dict(small, **thief_poses.job_clips(node_id, small["idle"][0]))
    if skill == "foraging":
        # small (the profile), and the work scene's
        return dict(plant_clips(node_id), **forage_plants.clips(node_id, lambda item, px: item_small(item or PLANT_GIVES[node_id], px)))
    if skill == "farming":
        return chore_poses.target_clips(node_id) if node_id in artgen.CHORES else plot_clips(node_id)
    if skill == "husbandry":
        if node_id not in barn_poses.NODES:
            return chore_clips(node_id)
        return dict(chore_clips(node_id), burst=barn_poses.burst_clip(node_id, TREE_OFFSET))  # and "_job" (_skill_clips)
    if skill == "cartography":
        return desk_clips(node_id[len("draw_"):], magic=False) if node_id in MAP_TABLE else survey_clips(node_id)
    if skill == "devotion":
        small = incense_clips(node_id[len("make_"):]) if node_id.startswith("make_incense_") else pyre_clips(node_id)
        return dict(small, burst=rite_poses.burst_clip(node_id, TREE_OFFSET))  # and "_job", "_fire" (_skill_clips)
    if skill == "herblore":
        potion = node_id[len("brew_"):]  # small (the fallback), and the work scene's
        return dict(cauldron_clips(potion), **brew_poses.clips(potion, item_small))
    if skill == "arcana":  # the rune circle: a well's spell, or alchemy's in and out (art/arcana.py)
        two = arcana.ALCHEMY.get(node_id)
        small = arcana.circle_clips(frame, burst, PIVOT, item_small(two[1] if two else node_id, 14 if two else 16), arcana.SPELL_GLOW.get(node_id, arcana.RUNE), item_small(two[0], 14) if two else None)
        return dict(small, burst=arcana_poses.burst_clip(node_id, TREE_OFFSET))  # and "_job" (_skill_clips)
    if skill == "construction":
        return sawhorse_clips(node_id if node_id in artgen.REPAIRS else node_id[len("build_"):])
    if skill == "sailing":
        if node_id in artgen.DOCK_CHORES:  # on the quay: the job itself, like a farmhand's chore
            return chore_clips(node_id)
        if node_id in NODE_VERBS or node_id in SHIPS:
            return bow_clips(node_id)
        return crew_clips(node_id) if node_id in CREW_RIGS else boat_clips(node_id)
    raise KeyError(skill)


# Cartography's Map table (ContentDb.CartographyLinks): draw_<item> shows <item> on the desk.
MAP_TABLE = ["draw_treasure_map", "draw_scouting_report", "draw_sea_chart"]

# Smithed gear (ContentDb.SmithedGear) and workplaces (ContentDb.Workplaces): recipe smith_<item> makes <item>.
GEAR = ["%s_%s" % (m, p) for m in ("copper", "bronze", "iron", "steel", "titanium", "duskite", "starsteel", "starforged", "aurorite", "astralite") for p in ("sword", "helmet", "shield", "platelegs", "platebody")]
SMITH_WORKPLACES = ["tool_chest", "mine_cart", "iron_stove", "wheelbarrow", "crowbar"]
# Thieving's lockpicks (ContentDb.Lockpicks): smith_<item> makes <item>; the bronze tier keeps the id "lockpicks".
SMITH_PICKS = ["lockpick_copper", "lockpicks", "lockpick_iron", "lockpick_steel", "lockpick_duskite", "lockpick_starsteel"]
# Construction's nails (ContentDb.Nails), smithed from one bar: smith_<item> makes <item>.
SMITH_NAILS = ["nails_copper", "nails_bronze", "nails_iron", "nails_steel"]

# Crafting recipes (ContentDb.CraftingRecipes): craft_<item> shows <item>.
TOTEM_LOGS = ["normal", "oak", "willow", "maple", "yew", "ironwood", "elderwood"]
CRAFT_NODES = (["craft_bowstring", "craft_unstrung_crude_bow", "craft_crude_staff"] + ["craft_" + artgen.totem_id(w, bone) for w in TOTEM_LOGS for bone in (False, True)]
               + ["craft_%s_amulet" % m for m in ("bronze", "iron", "steel", "duskite", "starsteel", "aurorite")] + ["craft_gold_ring"] + ["craft_%s_ring" % g for g in artgen.GEMS]
               + ["craft_%s_%s_%s" % (m, g, k) for g in artgen.JEWEL_GEMS for m in artgen.JEWEL_METALS for k in ("band", "pendant")]
               + ["craft_%s%s" % (k, w) for w in TOTEM_LOGS + ["astral"] for k in ("unstrung_bow_", "blank_staff_")] + ["craft_bark_inscription"]
               + ["craft_thread"] + ["craft_%s_%s" % (t, p) for t in artgen.LEATHER for p in ("coif", "chaps", "body")]
               + ["craft_cloth"] + ["craft_%s_%s" % (t, p) for t in artgen.ROBES for p in ("hat", "robe_bottom", "robe_top")]
               + ["craft_logging_camp", "craft_rowboat", "craft_foragers_basket", "craft_bellows", "craft_scribes_desk", "craft_fletchers_bench",
                  "craft_skiff", "craft_ship", "craft_raft", "craft_altar", "craft_apothecary_table", "craft_arcane_lectern", "craft_hay_rack", "craft_carpenters_bench"]
               + ["craft_cooking_dish", "craft_molten_glass", "craft_vial"])
CRAFT_SHOW = {}

# Nodes per skill (must match ContentDb.cs; the CoreTests "content art" check catches a miss).
SCENE_NODES = {
    "woodcutting": list(TREES),
    "mining": list(ROCKS),
    "fishing": ["spot_shrimp", "spot_perch", "spot_trout", "spot_mackerel", "spot_salmon", "spot_pike", "spot_sea_bass",
                "spot_catfish", "spot_mirror_deeps", "spot_glimmerfin",
                "spot_sturgeon", "spot_moonray", "spot_ferry_landing", "spot_sturgeon_falls", "spot_anglerfish",
                "spot_leviathan_pool"],
    "smithing": ["smelt_copper", "smelt_bronze", "smelt_iron", "smelt_silver", "smelt_steel", "smelt_titanium", "smelt_gold", "smelt_duskite", "smelt_starsteel", "smelt_starforged", "smelt_aurorite", "smelt_astralite"] + ["smith_" + g for g in GEAR + SMITH_WORKPLACES + SMITH_PICKS + SMITH_NAILS],
    "cooking": ["cook_shrimp", "cook_perch", "cook_trout", "cook_mackerel", "cook_salmon", "cook_pike", "cook_sea_bass", "cook_catfish", "cook_glimmerfin",
                "cook_sturgeon", "cook_moonray", "cook_fish_stew", "cook_anglerfish", "cook_glazed_moonray", "cook_starfeast"] + ["brew_" + t for t in artgen.TEAS]
               + ["cook_baked_potato", "cook_vegetable_soup", "cook_pumpkin_pie", "cook_ember_stew", "cook_starbread",
                  "cook_omelette", "cook_custard", "cook_cheese", "cook_fish_pie", "cook_truffle_pie"]
               + ["butcher_" + a for a in artgen.ANIMALS] + ["cook_" + d for d in artgen.MEAT_DISHES],
    "crafting": CRAFT_NODES,
    "inscription": ["inscribe_parchment"] + ["inscribe_" + g for g in artgen.GLYPHS] + ["inscribe_staff_%s" % w for w in TOTEM_LOGS + ["astral"]],
    "fletching": ["fletch_crude_bow"] + ["fletch_bow_%s" % w for w in TOTEM_LOGS + ["astral"]] + ["fletch_arrow_%s" % t for t in artgen.ARROWS],
    "foraging": list(PLANTS),
    "farming": list(artgen.CHORES) + list(FARM_CROPS),
    "husbandry": list(artgen.BARN_CHORES) + list(artgen.ANIMALS) + list(artgen.RARE_ANIMALS),
    "sailing": list(artgen.DOCK_CHORES) + list(VOYAGES),
    "cartography": list(artgen.SURVEYS) + MAP_TABLE,
    "devotion": ["pyre_" + w for w in artgen.PYRE_WOODS] + ["make_" + i for i in artgen.INCENSE],
    "herblore": ["brew_" + p for p in artgen.POTIONS], "arcana": list(arcana.SPELLS) + list(arcana.ALCHEMY),
    "construction": list(artgen.REPAIRS) + ["build_" + i for i in artgen.BUILD_IDS if i not in SMITH_NAILS],
    "thieving": ["npc_farmer", "npc_fisherman", "npc_guard", "npc_merchant", "npc_noble", "npc_knight", "npc_archmage", "npc_treasurer",
                 "npc_courier", "npc_banker", "chest_farmhouse", "chest_tackle_box", "chest_guardhouse", "chest_strongbox",
                 "chest_noble_coffer", "chest_footlocker", "chest_royal_strongbox", "breakin_townhouse", "breakin_warehouse",
                 "breakin_jeweller", "breakin_barracks", "breakin_estate", "heist_bank_vault", "heist_wizard_tower", "heist_royal_treasury"],
}
SPOT_CATCH = {"spot_shrimp": "raw_shrimp", "spot_trout": "raw_trout", "spot_salmon": "raw_salmon",
              "spot_glimmerfin": "raw_glimmerfin", "spot_moonray": "raw_moonray", "spot_ferry_landing": "raw_glimmerfin",
              "spot_perch": "raw_perch", "spot_pike": "raw_pike", "spot_mirror_deeps": "raw_pike", "spot_sea_bass": "raw_sea_bass", "spot_catfish": "raw_catfish", "spot_mackerel": "raw_mackerel", "spot_sturgeon": "raw_sturgeon",
              "spot_sturgeon_falls": "raw_sturgeon", "spot_anglerfish": "raw_anglerfish", "spot_leviathan_pool": "raw_anglerfish"}
RECIPE_OUTPUT = {"smelt_copper": "bar_copper", "smelt_titanium": "bar_titanium", "smelt_starforged": "bar_starforged", "smelt_bronze": "bar_bronze", "smelt_iron": "bar_iron", "smelt_steel": "bar_steel", "smelt_silver": "bar_silver", "smelt_gold": "bar_gold",
                 "smelt_duskite": "bar_duskite", "smelt_starsteel": "bar_starsteel",
                 "smelt_aurorite": "bar_aurorite", "smelt_astralite": "bar_astralite"}
RECIPE_OUTPUT.update({"smith_" + g: g for g in GEAR + SMITH_WORKPLACES + SMITH_PICKS + SMITH_NAILS})


# ---------------------------------------------------------------- player

# Who works in the scene: the player plus hired workers (WorkScene.cs: "<who>_<clip>[_<material>]").
LOOKS = {
    "player": dict(cloth="#7a2f2a", hat="#a9b0ba", skin="#e0b48e"),
    "worker2": dict(cloth="#3f6b3a", hat="#8a6a3a", skin="#d9a878"),
    "worker3": dict(cloth="#34507a", hat="#5a5048", skin="#c48e64"),
    "worker4": dict(cloth="#9a5a2a", hat="#3f3a36", skin="#a8704a"),
    "worker5": dict(cloth="#6a3f7a", hat="#b8954a", skin="#ecc39c"),
}
# Axe head per shop tool tier; None = the starting axe (dull grey).
AXE_METALS = {None: "#8c8a86", "bronze": "#c58a45", "iron": "#9aa0a8", "steel": "#c9d6e4", "duskite": "#8a68c0", "starsteel": "#7fe3e0"}


def player_pose(axe_deg, bob=0, who="player", metal=None, tool="chop", arm=True, covered="", idle=False):
    """Worker facing right, holding the skill's tool. axe_deg: 0 = straight forward, 90 = straight up.
    idle: not working (a fishing rod is held up with its line reeled in).
    arm=False: the body alone (the fight scene draws the arm as its own layer, fighter_arm).
    covered: the parts worn gear hides ("h" head, "b" body, "l" legs): drawn plain (a plain tunic and legs, a bare
    head) so nothing of the outfit pokes out from under the gear."""
    look = LOOKS[who]
    hat, cloth, skin = hexc(look["hat"]), hexc(look["cloth"]), hexc(look["skin"])
    steel = hexc(AXE_METALS[metal])
    b = bob / F

    def draw(c):
        c.ellipse(0.10, 0.90, 0.52, 0.98, (0, 0, 0, 70))
        dressed = False
        if who == "player":  # the picked outfit (art/outfit_art.py), plain where gear covers it
            outfit = wardrobe.CURRENT[0]
            try:
                plain = "l" in covered or ("b" in covered and wardrobe.robed())  # a robe under armour shows trousers
                wardrobe.CURRENT[0] = wardrobe.IDS[0] if plain else outfit
                wardrobe.side_legs(c, hexc("#4a3423"), b, toes="l" not in covered)
            finally:
                wardrobe.CURRENT[0] = outfit
            dy = round(bob)
            if "b" in covered:
                wardrobe.plain_body(c, cloth, b)
            else:
                outfit_art.side_body(c, 0, dy)
            if "h" not in covered:  # down onto the plain body's lower shoulders
                outfit_art.side_head(c, 0, dy + (2 if "b" in covered else 0))
                dressed = True
        else:
            wardrobe.side_legs(c, hexc("#4a3423"), b)
            wardrobe.plain_body(c, cloth, b)
        if not dressed:  # else the outfit drew the head and its headgear
            c.circle(0.31, 0.46 + b, 0.10, skin)  # head
            if "h" in covered:
                pass  # bare under the worn helmet
            else:
                c.poly([(0.21, 0.42 + b), (0.24, 0.34 + b), (0.31, 0.31 + b), (0.38, 0.34 + b), (0.41, 0.42 + b)], hat)  # cap
                c.rect(0.20, 0.41 + b, 0.47, 0.44 + b, shade(hat, 0.75))  # brim
            c.circle(0.36, 0.48 + b, 0.015, (20, 14, 10, 255))
        if not arm:
            return
        # Arm + tool swing around the shoulder.
        sx, sy = 0.36, 0.60 + b
        a = math.radians(axe_deg)
        ca, sa = math.cos(a), math.sin(a)
        px, py = sa, ca  # perpendicular (towards the ground when the tool points forward)
        wood = hexc("#7a5130")
        if tool == "steal":  # empty hand reaching out
            reach = 0.18 + 0.05 * ca  # hanging it stays short, stretched out it reaches
            arms.arm(c, [(sx, sy), (sx + ca * reach, sy - sa * reach)], skin, spread=True)
            return
        if tool == "smith" and not idle:  # the off hand holds the hot piece on the anvil with tongs (art/forge.py)
            c.line([(0.44, 0.72 + b), (0.66, 0.69)], OUTLINE, 0.05)
            c.line([(0.44, 0.72 + b), (0.66, 0.69)], hexc("#5a5e66"), 0.022)
            arms.hand(c, 0.44, 0.72 + b, skin)
        hx, hy = sx + ca * 0.14, sy - sa * 0.14
        arms.arm(c, [(sx, sy), (hx, hy)], skin)
        length = {"chop": 0.50, "mine": 0.50, "smith": 0.36, "forage": 0.30, "harvest": 0.46, "survey": 0.34, "tend": 0.48, "build": 0.34}[tool]
        if idle:  # at rest the hand holds further up the handle (the rest is behind the arm), so the head clears the ground
            length -= VERB_GRIP.get(tool, 0)
        tx, ty = sx + ca * length, sy - sa * length
        if tool == "survey":  # a leather spyglass with rings in the tier's metal
            c.line([(hx - ca * 0.04, hy + sa * 0.04), (hx + ca * 0.10, hy - sa * 0.10)], hexc("#6b4426"), 0.08)
            c.line([(hx + ca * 0.10, hy - sa * 0.10), (tx, ty)], hexc("#8a5a32"), 0.06)
            for k, w in ((-0.03, 0.10), (0.10, 0.09), (0.19, 0.08)):  # eyepiece, the joint, the far end
                rx, ry = hx + ca * k, hy - sa * k
                c.line([(rx - ca * 0.015, ry + sa * 0.015), (rx + ca * 0.015, ry - sa * 0.015)], steel, w)
            c.circle(tx, ty, 0.02, hexc("#bfe6f2"))
            arms.hand(c, hx, hy, skin)
            return
        if tool == "build":  # a claw hammer (the tool tier): a short handle, the head across its end, the claw behind
            c.line([(hx - ca * 0.04, hy + sa * 0.04), (tx, ty)], wood, 0.04)
            c.poly([(tx - ca * 0.02 + px * 0.08, ty + sa * 0.02 + py * 0.08), (tx + ca * 0.05 + px * 0.08, ty - sa * 0.05 + py * 0.08),
                    (tx + ca * 0.04 - px * 0.02, ty - sa * 0.04 - py * 0.02), (tx - ca * 0.02 - px * 0.02, ty + sa * 0.02 - py * 0.02)], steel)
            c.poly([(tx - px * 0.02, ty - py * 0.02), (tx - px * 0.09 - ca * 0.04, ty - py * 0.09 + sa * 0.04),
                    (tx + ca * 0.02 - px * 0.02, ty - sa * 0.02 - py * 0.02)], shade(steel, 0.75))  # the claw
            c.line([(tx + px * 0.08, ty + py * 0.08), (tx + px * 0.08 + ca * 0.04, ty + py * 0.08 - sa * 0.04)], shade(steel, 1.4), 0.02)
            arms.hand(c, hx, hy, skin)
            return
        if tool == "forage":  # sickle: short grip, a hooked blade curving forward (the tool tier)
            gx, gy = hx + ca * 0.08, hy - sa * 0.08
            c.line([(hx - ca * 0.02, hy + sa * 0.02), (gx, gy)], wood, 0.045)
            mx, my = gx + ca * 0.12 - px * 0.04, gy - sa * 0.12 - py * 0.04
            c.line([(gx, gy), (mx, my), (tx - px * 0.02, ty - py * 0.02), (tx + px * 0.08, ty + py * 0.08)], shade(steel, 0.7), 0.04)
            c.line([(gx, gy), (mx, my), (tx - px * 0.02, ty - py * 0.02), (tx + px * 0.08, ty + py * 0.08)], steel, 0.022)
        elif tool == "harvest":  # hoe: a long handle with a flat blade bent down at its end (the tool tier)
            c.line([(hx - ca * 0.10, hy + sa * 0.10), (tx, ty)], wood, 0.035)
            c.line([(tx, ty), (tx + px * 0.12 + ca * 0.03, ty + py * 0.12 - sa * 0.03)], shade(steel, 0.7), 0.06)
            c.line([(tx, ty), (tx + px * 0.11 + ca * 0.03, ty + py * 0.11 - sa * 0.03)], steel, 0.035)
        elif tool == "tend":  # pitchfork: a long handle, three tines along it at its end (the tool tier)
            c.line([(hx - ca * 0.10, hy + sa * 0.10), (tx, ty)], wood, 0.035)
            c.line([(tx - px * 0.05, ty - py * 0.05), (tx + px * 0.05, ty + py * 0.05)], shade(steel, 0.7), 0.035)
            for k in (-0.04, 0.0, 0.04):
                bx, by = tx + px * k, ty + py * k
                c.line([(bx, by), (bx + ca * 0.12, by - sa * 0.12)], steel, 0.022)
        else:
            c.line([(hx - ca * 0.04, hy + sa * 0.04), (tx, ty)], wood, 0.045)
            if tool == "chop":
                # Axe head: a blade perpendicular to the handle at its tip, pointing "down" relative to the swing.
                bx, by = tx - ca * 0.10, ty + sa * 0.10
                c.poly([(tx, ty), (bx, by), (bx + px * 0.13, by + py * 0.13), (tx + px * 0.15, ty + py * 0.15)], steel)
                c.line([(tx + px * 0.02, ty + py * 0.02), (tx + px * 0.15, ty + py * 0.15)], shade(steel, 1.45), 0.02)
            elif tool == "mine":
                # Pickaxe: a curved head across the handle, long point forward-down, short spike back.
                c.poly([(tx - px * 0.05, ty - py * 0.05), (tx + px * 0.17 - ca * 0.05, ty + py * 0.17 + sa * 0.05),
                        (tx + px * 0.02, ty + py * 0.02)], steel)
                c.poly([(tx - px * 0.02, ty - py * 0.02), (tx - px * 0.11 - ca * 0.03, ty - py * 0.11 + sa * 0.03),
                        (tx + px * 0.01, ty + py * 0.03)], shade(steel, 0.8))
                c.line([(tx, ty), (tx + px * 0.14, ty + py * 0.14)], shade(steel, 1.4), 0.015)
            else:  # smith: a hammer block
                bx, by = tx - ca * 0.02, ty + sa * 0.02
                c.poly([(bx - px * 0.07, by - py * 0.07), (bx + px * 0.09, by + py * 0.09),
                        (bx + px * 0.09 + ca * 0.08, by + py * 0.09 - sa * 0.08), (bx - px * 0.07 + ca * 0.08, by - py * 0.07 - sa * 0.08)], steel)
                c.line([(bx + px * 0.09, by + py * 0.09), (bx + px * 0.09 + ca * 0.08, by + py * 0.09 - sa * 0.08)], shade(steel, 1.4), 0.02)
        arms.hand(c, hx, hy, skin)
    return draw


def render48(fn):
    style = artgen.Style("pixel48", F, 1, 1, False)
    return render(fn, style)


# Wind-up over the action, swing and impact on completion (UI maps progress -> frame, see WorkScene.cs).
# Every verb has 7 frames with the same meaning: ready, raise, raise, high, swing, impact, recover.
PLAYER_CHOP = (-15, 20, 70, 115, 45, -12, -20)  # drawn over the trunk: the blade rests and follows through on it, above the ground
VERB_POSES = {
    "chop": PLAYER_CHOP,
    "mine": (44, 70, 96, 118, 78, 38, 47),     # the point lands on the rock's crown (ROCK_STRIKE), never through it
    "smith": (30, 52, 76, 100, 58, 19, 27),   # drawn over the anvil: the face lands on the bar (anvil_clips spark), never below it
    "steal": (-70, -60, -48, -36, -20, -4, -45),  # creep the hand towards the pocket
    "forage": (-40, -30, -18, -6, -24, -58, -44),  # reach in among the stems, then a low cut
    "harvest": (-20, 10, 40, 70, 30, -25, -30),      # lift the hoe, then chop it into the bed
    "survey": (-10, 5, 18, 26, 30, 4, -6),            # raise the spyglass to the eye, hold, lower it on the sighting
    "tend": (-35, -25, -5, 20, 40, -10, -30),          # dig the fork into the straw, then pitch it up
    "build": (30, 52, 76, 100, 58, 14, 22),            # raise the hammer, then knock it down onto the piece
}
# At rest the tool hangs clear of the ground (check_rest): the arm's angle, and how much of the handle the grip takes up.
VERB_IDLE = {"chop": -28, "mine": -28, "smith": -40, "steal": -75, "forage": -55, "harvest": -31, "survey": -20, "tend": -36, "build": -40}
VERB_GRIP = {"chop": 0.12, "mine": 0.12, "smith": 0.04, "harvest": 0.10, "tend": 0.12, "build": 0.03}
REST_FLOOR = 44  # the lowest row a resting tool's metal may reach (its outline is one lower; the feet end at 47)
# Skill -> verb (WorkScene.cs has the same table).
SKILL_VERB = {"woodcutting": "chop", "mining": "mine", "fishing": "fish", "smithing": "smith", "cooking": "cook", "thieving": "steal", "crafting": "carve", "fletching": "fletch", "inscription": "inscribe", "foraging": "forage", "sailing": "sail", "farming": "harvest", "cartography": "survey", "devotion": "pray", "herblore": "brew", "husbandry": "tend", "construction": "build", "arcana": "cast"}


def steer_pose(who="player", metal=None, fill=1.0, tiller=0.0, pitch=0.0, bob=0, surge=0, lean=0, flag=0, wake=0):
    """Aboard your skiff (bow right), at the tiller in the stern: an SW x SW frame, the scene in its bottom 48 rows.
    fill: the sail, 0 luffing .. 1 full. tiller: -1..1 sweep (side on, the tiller foreshortens and the rudder swings).
    pitch: bow up in px. surge: px forward (the gust). The tier's compass hangs at the belt."""
    look = LOOKS[who]
    hat, cloth, skin = hexc(look["hat"]), hexc(look["cloth"]), hexc(look["skin"])
    steel = hexc(AXE_METALS[metal])
    wood, darkwood, hull, trim = hexc("#7a5130"), hexc("#5a3b1f"), hexc("#7a5130"), hexc("#c9a13a")
    sail, pennant, rope = hexc("#efe8da"), hexc("#3f8fa8"), hexc("#d9c79a")
    top = SW - F  # the scene starts this far down the frame

    def draw(c):
        def p(x, y):  # scene px -> canvas, with the boat pitched about its middle
            return ((x + surge) / SW, (y - pitch * (x - 36) / 30 + bob + top) / SW)

        def poly(pts, col):
            c.poly([p(*q) for q in pts], col)

        def line(pts, col, w=1):
            c.line([p(*q) for q in pts], col, w / SW)

        def circle(x, y, r, col):
            cx, cy = p(x, y)
            c.circle(cx, cy, r / SW, col)

        mast, boom = 46, 26
        clew = mast - (10 + 7 * fill)
        belly = 2 + 3 * fill
        # mainsail aft of the mast, jib forward, pennant streaming aft
        poly([(mast - 1, 3), (mast - 1, boom - 1), (clew, boom - 1), (clew - belly * 0.4, 14)], sail)
        poly([(mast - 1, 3), (mast - 1, boom - 1), (mast - 5, boom - 1)], shade(sail, 0.82))
        line([(mast - 2, 10), (clew + 1, boom - 3)], shade(sail, 0.85))
        poly([(mast + 1, 5), (64, 27), (mast + 3, 27), (mast + 6 + 3 * fill, 16)], shade(sail, 0.95))
        line([(mast + 1, 3), (64, 27)], hexc("#3a2a1a"))  # forestay
        line([(mast, 31), (mast, 1)], darkwood, 2)
        poly([(mast, 1), (mast - 7, 2 + flag % 2), (mast, 4)], pennant)
        line([(mast, boom), (clew - 1, boom)], wood, 2)
        # the helmsman, seated facing the bow; mainsheet from the boom end to the front hand, the other on the tiller
        tx, ty = 19 - 4 * abs(tiller), 28 + tiller * 2.5
        hand = (30, 24)
        line([(clew + 1, boom), hand], rope)
        x0 = 17 + lean
        if who == "player":  # the outfit as it stands, the hull over its legs
            ox, oy = (round(v * SW) for v in p(x0 + 6, 20))
            outfit_art.side_body(c, ox - 14, oy - 25)
            circle(x0 + 3, 29, 1.4, steel)  # compass
            outfit_art.side_head(c, ox - 14 + round(lean * 0.3), oy - 25)
        else:
            poly([(x0, 32), (x0 + 2, 20), (x0 + 10, 20), (x0 + 11, 32)], cloth)
            poly([(x0 + 6, 20), (x0 + 10, 20), (x0 + 11, 32), (x0 + 6, 32)], shade(cloth, 0.75))
            line([(x0 + 1, 28), (x0 + 11, 28)], hexc("#5a3b1f"), 2)  # belt
            circle(x0 + 3, 29, 1.4, steel)  # compass
            hx, hy = x0 + 6 + lean * 0.3, 15
            circle(hx, hy, 5, skin)  # a cap with a brim
            poly([(hx - 5, hy - 1), (hx - 4, hy - 4), (hx, hy - 6), (hx + 4, hy - 4), (hx + 5, hy - 1)], hat)
            line([(hx - 5, hy - 1), (hx + 7, hy - 1)], shade(hat, 0.75), 1.4)
            circle(hx + 3, hy + 1, 0.7, (20, 14, 10, 255))
        arms.hand(c, *p(*hand), skin)
        # hull, bow on the right
        poly([(7, 31), (67, 25), (60, 41), (12, 42)], shade(hull, 0.7))
        poly([(8, 32), (66, 26), (59, 40), (13, 41)], hull)
        line([(8, 32.5), (65, 27)], trim, 1.4)
        line([(15, 36), (58, 34)], shade(hull, 0.82))
        # rudder off the transom (its blade swings with the tiller) and the tiller over the gunwale
        sw = tiller * 2.5
        poly([(3, 30), (7, 31), (7, 45), (1 - sw, 44)], darkwood)
        line([(4, 31), (4 - sw * 0.6, 43)], shade(darkwood, 1.4))
        line([(4, 29), (tx, ty)], hexc("#c99a5c"), 2)
        arms.hand(c, *p(tx, ty), skin)

    img = artgen.render(draw, artgen.Style("steer", SW, 1, 1, False))
    if wake:  # white water trailing the stern
        d = ImageDraw.Draw(img)
        for k in range(min(wake, 3)):
            x = -2 - k * 5 + surge + (wake % 2) * 2
            if x >= 0:
                d.line([(x, top + 41 + k % 2), (x + 2, top + 41 + k % 2)], fill=(235, 245, 250, 210 - k * 50))
    return img


# Steering's 7 frames mean what every verb's do (ready, raise, raise, high, swing, impact, recover): read the wind,
# lean on the tiller, trim in, hold, bear away, the gust (surge, bow up), settle.
STEER_POSES = (dict(fill=0.3, tiller=0.0, pitch=0, lean=0), dict(fill=0.45, tiller=0.4, pitch=1, lean=1),
               dict(fill=0.6, tiller=0.8, pitch=1, lean=1), dict(fill=0.7, tiller=1.0, pitch=2, lean=2),
               dict(fill=0.85, tiller=0.5, pitch=1, lean=1), dict(fill=1.0, tiller=-0.3, pitch=3, lean=-1, surge=2, wake=3),
               dict(fill=0.8, tiller=0.0, pitch=1, lean=0, surge=1, wake=2))


def steer_clips(who="player", metal=None):
    return {
        "steer": [steer_pose(who, metal, flag=i, **dict(dict(wake=1), **s)) for i, s in enumerate(STEER_POSES)],
        "steer_idle": [steer_pose(who, metal, fill=0.3, tiller=0.15 * b, bob=b, flag=b, wake=1) for b in (0, 1)],
    }


def ship_pose(node_id, crew, i=0, idle=False, bob=0, mate=False):
    """Your ship on a Captain voyage, bow right: an SHIP_W x SHIP_W frame, the scene in its bottom 48 rows.
    crew: hired sailors on board (0-4), at the wheel, the mainmast brace, the cargo hatch and the crow's nest in that
    order. You (or the First Mate, mate=True) steer with no crew, else command from the quarterdeck rail.
    i: the verb frame (ready, raise, raise, high, swing, impact, recover): the wheel turns and the sails fill over the
    trip; on impact the ship surges, you point ahead, the crate is up and the lookout waves."""
    hullc, clothc = (hexc(c) for c in SHIPS[node_id])
    wood, darkwood, gold, rope, ink = hexc("#7a5130"), hexc("#4a2f18"), hexc("#c9a13a"), hexc("#d9c79a"), (20, 14, 10, 255)
    brass, flagc = hexc("#b08a3a"), hexc("#3f8fa8")
    fill = 0.3 if idle else (0.3, 0.45, 0.6, 0.7, 0.85, 1.0, 0.8)[i]
    pitch = 0 if idle else (0, 1, 1, 2, 1, 3, 1)[i]
    surge = 0 if idle else (0, 0, 0, 0, 0, 2, 1)[i]
    wheel = 5 * bob if idle else (0, 20, 40, 60, 75, 95, 95)[i]
    impact = i == 5 and not idle
    top = SHIP_W - F
    boss = MATE if mate else LOOKS["player"]

    def draw(c):
        def p(x, y):
            return ((x + surge) / SHIP_W, (y - pitch * (x - 80) / 70 + bob + top) / SHIP_W)

        def poly(pts, col):
            c.poly([p(*q) for q in pts], col)

        def line(pts, col, w=1):
            c.line([p(*q) for q in pts], col, w / SHIP_W)

        def circle(x, y, r, col):
            cx, cy = p(x, y)
            c.circle(cx, cy, r / SHIP_W, col)

        def person(look, x, fy, hands, captain=False, top_only=False):
            hat, cloth, skin = hexc(look["hat"]), hexc(look["cloth"]), hexc(look["skin"])
            if not top_only:
                poly([(x, fy), (x + 0.5, fy - 13), (x + 6, fy - 13), (x + 6.5, fy)], cloth)
                poly([(x + 3.5, fy - 13), (x + 6, fy - 13), (x + 6.5, fy), (x + 3.5, fy)], shade(cloth, 0.75))
                line([(x + 0.5, fy - 7), (x + 6, fy - 7)], hexc("#3a2a1a"))
                if captain:  # the captain's coat: gold buttons and an epaulette
                    line([(x + 4.5, fy - 12), (x + 4.5, fy - 2)], gold)
                    line([(x + 1, fy - 13), (x + 4, fy - 13)], gold, 1.2)
            hx, hy = x + 3.3, fy - 16.5
            circle(hx, hy, 3.3, skin)
            if captain:  # tricorne
                poly([(hx - 5, hy - 1.5), (hx - 3, hy - 4.5), (hx + 3, hy - 4.5), (hx + 5, hy - 1.5), (hx, hy - 2.5)], hexc("#2a2430"))
                line([(hx - 4.5, hy - 2), (hx + 4.5, hy - 2)], gold)
            else:  # knit cap
                poly([(hx - 3.4, hy - 0.8), (hx - 2.6, hy - 3), (hx, hy - 4.2), (hx + 2.6, hy - 3), (hx + 3.4, hy - 0.8)], hat)
            circle(hx + 2, hy + 0.5, 0.5, ink)
            for ax, ay in hands:
                circle(ax, ay, 1.5, skin)

        def square_sail(x, y0, y1, half):
            b = 1 + 2 * fill
            line([(x - half - 1, y0), (x + half + 1, y0)], wood, 1.4)
            poly([(x - half, y0 + 0.5), (x + half, y0 + 0.5), (x + half + b, (y0 + y1) / 2), (x + half, y1), (x - half, y1),
                  (x - half + b, (y0 + y1) / 2)], clothc)
            line([(x - half + b, (y0 + y1) / 2), (x + half + b, (y0 + y1) / 2)], shade(clothc, 0.84))

        # masts, sails and rigging
        for mx, mt in ((70, 0), (112, 3)):
            line([(mx, 30), (mx, mt)], darkwood, 2)
        square_sail(70, 2, 9, 12)
        square_sail(70, 11, 19, 16)
        square_sail(112, 15, 20, 10)
        square_sail(112, 21, 26, 13)
        poly([(114, 13), (152, 20), (127, 25)], shade(clothc, 0.95))  # jib to the bowsprit
        line([(70, 1), (8, 20)], hexc("#3a2a1a"))  # backstay
        line([(70, 1), (112, 6)], hexc("#3a2a1a"))
        line([(6, 21), (6, 6)], darkwood, 1.4)  # ensign staff
        poly([(6, 6), (-1 + i % 2, 7.5), (6, 10)], flagc)
        poly([(108, 10), (116, 10), (115, 14), (109, 14)], wood)  # crow's nest
        # the wheel's rim, where the helmsman's hands are
        wx, wy = 24, 16
        rim = [(wx + 4 * math.cos(math.radians(wheel + a)), wy + 4 * math.sin(math.radians(wheel + a))) for a in (200, 250)]
        person(LOOKS["worker2"] if crew else boss, 13, 25, rim, captain=(crew == 0 and not mate))
        if crew >= 1:  # you (or the mate) at the quarterdeck rail: spyglass up over the wind-up, point ahead on the gust
            up = 0 if idle else (0, 0.3, 0.6, 1, 1, 0, 0.3)[i]
            if impact:
                person(boss, 32, 25, [(37, 15), (45, 7)], captain=not mate)
            else:
                person(boss, 32, 25, [(37, 15), (39 + 2 * up, 11 - 3 * up)], captain=not mate)
                line([(38 + 2 * up, 11 - 2 * up), (43 + 2 * up, 9 - 4 * up)], brass, 1.6)
        if crew >= 2:  # hauling the main brace hand over hand
            a = 0 if idle else i % 2
            h1, h2 = (63, 14 + 3 * a), (64, 18 - 3 * a)
            line([(55, 11), h1, h2, (62, 30)], rope)
            person(LOOKS["worker3"], 55, 30, [h1, h2])
        if crew >= 3:  # swinging a crate up out of the hatch
            cy = 26 - 2 * (0 if idle else (0, 1, 2, 3, 4, 2, 0)[i])
            person(LOOKS["worker4"], 82, 30, [(89, cy - 1), (92, cy - 1)])
            poly([(88, cy - 2), (95, cy - 2), (95, cy + 4), (88, cy + 4)], hexc("#a8784a"))
            line([(88, cy - 2), (95, cy + 4)], wood)
        if crew >= 4:  # the lookout: spyglass out, waving at landfall
            if not idle and i in (5, 6):
                person(LOOKS["worker5"], 109, 19, [(110, 11), (109, 3 + (i % 2) * 2)], top_only=True)
            else:
                person(LOOKS["worker5"], 109, 19, [(113, 7), (115, 7)], top_only=True)
                line([(114, 7), (120, 6)], brass, 1.4)
            poly([(108, 10), (116, 10), (115, 14), (109, 14)], wood)  # the nest's rim in front
        # the wheel
        line([(wx, wy), (wx, 25)], darkwood, 1.6)
        circle(wx, wy, 4.6, darkwood)
        circle(wx, wy, 3.2, (0, 0, 0, 0))
        for a in range(0, 360, 60):
            r = math.radians(wheel + a)
            line([(wx, wy), (wx + 5.5 * math.cos(r), wy + 5.5 * math.sin(r))], hexc("#c99a5c"))
        # hull: the raised quarterdeck at the stern, gun ports, bowsprit
        line([(140, 25), (158, 17)], wood, 1.6)
        poly([(2, 19), (44, 21), (44, 26), (140, 25), (150, 20), (142, 41), (16, 42), (5, 34)], shade(hullc, 0.65))
        poly([(3, 20), (43, 22), (44, 27), (139, 26), (148, 21.5), (141, 40), (17, 41), (6, 34)], hullc)
        line([(3, 20.5), (43, 22.5)], gold, 1.2)
        line([(44, 27.5), (139, 26.5), (147, 22)], gold, 1.2)
        for x in range(30, 136, 14):
            poly([(x, 31), (x + 4, 31), (x + 4, 34), (x, 34)], shade(hullc, 0.4))
        line([(10, 37), (140, 35)], shade(hullc, 0.8))
        circle(5, 23, 1.6, hexc("#f3cd75"))  # stern lantern

    return artgen.render(draw, artgen.Style("ship", SHIP_W, 1, 1, False))


def ship_clips(node_id):
    """Every crew count's clips for one Captain voyage: <node>_ship<k>[_idle] and <node>_mate<k>[_idle]."""
    clips = {}
    for mate in (False, True):
        for k in range(1 if mate else 0, SHIP_CREW + 1):
            name = "%s_%s%d" % (node_id, "mate" if mate else "ship", k)
            clips[name] = [ship_pose(node_id, k, i, mate=mate) for i in range(7)]
            clips[name + "_idle"] = [ship_pose(node_id, k, idle=True, bob=b, mate=mate) for b in (0, 1)]
    return clips


# Husbandry's care kinds (Game.Pens.cs CareKind; WorkScene.SceneVerb picks one while tending a pen animal): art/care_poses.py.
CARE_VERBS = care_poses.VERBS
EXTRA_VERBS = {"husbandry": CARE_VERBS + list(barn_poses.VERBS), "fishing": list(fish_poses.VERBS), "thieving": list(thief_poses.VERBS), "crafting": craft_bench.VERBS, "smithing": forge_bench.VERBS, "cooking": cook_station.VERBS, "inscription": scribe_altar.VERBS, "herblore": [brew_poses.VERB], "arcana": [arcana_poses.VERB], "devotion": list(rite_poses.VERBS)}  # these but the care kinds: strip mode's


def care_pose(verb, i, bob=0, who="player", metal=None, idle=False):
    body = player_pose(0, bob, who, metal, "tend", arm=False)
    return care_poses.pose(verb, i, body, LOOKS[who], hexc(AXE_METALS[metal]), bob / F, idle)

def scene_verbs(skill, nodes):
    """Every worker verb a skill's scene can show: its own, its nodes' (NODE_VERBS) and extras (Husbandry's care kinds)."""
    return [SKILL_VERB[skill]] + sorted(set(NODE_VERBS[x] for x in nodes if x in NODE_VERBS)) + EXTRA_VERBS.get(skill, [])


def bare_body(who):
    """body(dy, kneel): the worker without arms, dy px lower."""
    cloth = hexc(LOOKS[who]["cloth"])

    def body(dy, kneel):
        drop = forage_pose.KNEEL if kneel else 0
        stand = player_pose(0, dy + drop, who, None, "harvest", arm=False)

        def draw(c):
            stand(c)
            if kneel:
                forage_pose.knee(c, who, cloth, dy / F)
        return render48(draw)
    return body


def hand_clips(who, verb):
    """A farm chore done by hand (art/chore_poses.py): no tool, so no tiers."""
    look = LOOKS[who]
    body = bare_body(who)
    return {verb: [chore_poses.worker(verb, i, body, hexc(look["skin"])) for i in range(chore_poses.FRAMES)],
            verb + "_idle": [chore_poses.worker(verb, 0, body, hexc(look["skin"]), bob, True) for bob in (0, 1)]}


def player_clips(who="player", metal=None, verb="chop"):
    if verb in chore_poses.VERBS:
        return hand_clips(who, verb) if metal is None else {}
    if verb in fish_poses.VERBS:  # strip mode's angler; the pot's rope has no metal
        if verb != fish_poses.VERBS[0] and metal is not None:
            return {}
        look = LOOKS[who]
        body = lambda dy: render48(player_pose(0, dy, who, None, "harvest", arm=False))
        pose = lambda f, bob=0, idle=False: fish_poses.worker(verb, f, body, hexc(look["skin"]), hexc(AXE_METALS[metal]), bob, idle)
        return {verb: [pose(f) for f in range(fish_poses.FRAMES)], verb + "_idle": [pose(0, bob, True) for bob in (0, 1)]}
    if verb in barn_poses.VERBS:  # strip mode's stablehand: only the pitchfork has tiers
        if metal is not None and verb != barn_poses.FORK:
            return {}
        look, body = LOOKS[who], bare_body(who)
        pose = lambda f, bob=0, idle=False: barn_poses.worker(verb, f, body, hexc(look["skin"]), hexc(AXE_METALS[metal]), bob, idle)
        return {verb: [pose(f) for f in range(barn_poses.HANDS)], verb + "_idle": [pose(0, bob, True) for bob in (0, 1)]}
    if verb == arcana_poses.VERB:  # strip mode's caster
        look, body = LOOKS[who], bare_body(who)
        pose = lambda f, bob=0, idle=False: arcana_poses.worker(f, lambda dy: body(dy, False), hexc(look["skin"]), hexc(AXE_METALS[metal]), bob, idle)
        return {verb: [pose(f) for f in range(barn_poses.HANDS)], verb + "_idle": [pose(0, bob, True) for bob in (0, 1)]}
    if verb == brew_poses.VERB:  # strip mode's brewer
        look, body = LOOKS[who], bare_body(who)
        pose = lambda f, bob=0, idle=False: brew_poses.worker(f, body, hexc(look["skin"]), hexc(AXE_METALS[metal]), bob, idle)
        return {verb: [pose(f) for f in range(brew_poses.HANDS)], verb + "_idle": [pose(0, bob, True) for bob in (0, 1)]}
    if verb in thief_poses.VERBS:  # strip mode's thief: the tools have no tiers
        if metal is not None:
            return {}
        look = LOOKS[who]
        body = render48(player_pose(0, 0, who, None, "harvest", arm=False))
        pose = lambda f, bob=0, idle=False: thief_poses.worker(verb, f, body, hexc(look["skin"]), bob, idle)
        return {verb: [pose(f) for f in range(thief_poses.FRAMES)], verb + "_idle": [pose(0, bob, True) for bob in (0, 1)]}
    if verb in craft_bench.VERBS:  # strip mode's crafter: the knife, hammer and awl have tiers
        if metal is not None and verb[len("craft_"):] not in craft_bench.TIERED:
            return {}
        body = lambda dy: player_pose(0, dy, who, None, "chop", arm=False)
        pose = lambda f, bob=0, idle=False: craft_bench.worker(verb, f, body, LOOKS[who], hexc(AXE_METALS[metal]), render48, bob, idle)
        return {verb: [pose(f) for f in range(craft_bench.STEPS)], verb + "_idle": [pose(0, bob, True) for bob in (0, 1)]}
    if verb in forge_bench.VERBS:  # strip mode's smith, a loop of the hands per part of the work
        body = lambda dy: player_pose(0, dy, who, None, "chop", arm=False)
        pose = lambda s, f, bob=0, idle=False: forge_bench.worker(verb, s, f, body, hexc(LOOKS[who]["skin"]), hexc(AXE_METALS[metal]), render48, bob, idle)
        return {verb: [pose(s, f) for s in range(forge_bench.PARTS) for f in range(forge_bench.STEPS)], verb + "_idle": [pose(0, 0, bob, True) for bob in (0, 1)]}
    if verb in cook_station.VERBS:  # strip mode's cook: the kettle has no tiers
        if metal is not None and verb[len("cook_"):] not in cook_station.TIERED:
            return {}
        body = lambda dy: player_pose(0, dy, who, None, "chop", arm=False)
        pose = lambda f, bob=0, idle=False: cook_station.worker(verb, f, body, LOOKS[who], hexc(AXE_METALS[metal]), render48, bob, idle)
        return {verb: [pose(f) for f in range(cook_station.STEPS)], verb + "_idle": [pose(0, bob, True) for bob in (0, 1)]}
    if verb in rite_poses.VERBS:  # strip mode's worshipper: the censer has tiers, an incense maker's hands don't
        if metal is not None and verb != rite_poses.VERBS[0]:
            return {}
        look, body = LOOKS[who], bare_body(who)
        pose = lambda f, bob=0, idle=False: rite_poses.worker(verb, f, body, hexc(look["skin"]), hexc(AXE_METALS[metal]), bob, idle)
        return {verb: [pose(f) for f in range(rite_poses.HANDS)], verb + "_idle": [pose(0, bob, True) for bob in (0, 1)]}
    if verb in scribe_altar.VERBS:  # strip mode's scribe: open hands, so no tiers
        if metal is not None:
            return {}
        body = lambda dy: player_pose(0, dy, who, None, "chop", arm=False)
        pose = lambda f, bob=0, idle=False: scribe_altar.worker(verb, f, body, LOOKS[who], render48, bob, idle)
        return {verb: [pose(f) for f in range(scribe_altar.STEPS)], verb + "_idle": [pose(0, bob, True) for bob in (0, 1)]}
    if verb == "steer":
        return steer_clips(who, metal)
    if verb == "forage":  # kneeling at the plant, a basket on the back (art/forage_pose.py)
        look, steel = LOOKS[who], hexc(AXE_METALS[metal])
        return {
            verb: [render48(forage_pose.pose(player_pose, i, 0, who, metal, steel=steel, look=look)) for i in range(7)],
            verb + "_idle": [render48(forage_pose.pose(player_pose, 0, bob, who, metal, idle=True, steel=steel, look=look)) for bob in (0, 1)],
        }
    if verb == "smelt":  # long tongs holding the crucible (art/forge.py)
        look, steel = LOOKS[who], hexc(AXE_METALS[metal])
        pose = lambda i, bob=0, idle=False: render48(forge.smelt_pose(player_pose, i, bob, who, metal, idle, hexc(look["skin"]), steel))
        return {verb: [pose(i) for i in range(7)], verb + "_idle": [pose(0, bob, True) for bob in (0, 1)]}
    if verb in craft_poses.VERBS:  # the tool on the work, curls and ink and swirl drawn over it
        look, steel = LOOKS[who], hexc(AXE_METALS[metal])

        def craft(i, b, idle=False):
            body = player_pose(0, b, who, metal, "chop", arm=False)
            f = render48(craft_poses.pose(verb, i, body, look, steel, b, idle))
            return f if idle else craft_poses.fx(f, verb, i)
        return {verb: [craft(i, craft_poses.bob(verb, i)) for i in range(7)], verb + "_idle": [craft(0, b, True) for b in (0, 1)]}
    if verb in stiff_poses.VERBS:  # the line, rope, pan and censer move with the body (art/stiff_poses.py)
        look, steel = LOOKS[who], hexc(AXE_METALS[metal])

        def stiff(i, b, idle=False):
            body = player_pose(0, b, who, metal, "chop", arm=False)
            return stiff_poses.fx(render48(stiff_poses.pose(verb, i, body, look, steel, b, idle)), verb, i, idle, steel)
        return {verb: [stiff(i, stiff_poses.bob(verb, i)) for i in range(7)], verb + "_idle": [stiff(0, b, True) for b in (0, 1)]}
    if verb in CARE_VERBS:
        return {
            verb: [render48(care_pose(verb, i, 0, who, metal)) for i in range(7)],
            verb + "_idle": [render48(care_pose(verb, 0, bob, who, metal, idle=True)) for bob in (0, 1)],
        }
    idle = VERB_IDLE[verb]
    clips = {
        verb: [render48(player_pose(a, 0, who, metal, verb)) for a in VERB_POSES[verb]],
        verb + "_idle": [render48(player_pose(idle, bob, who, metal, verb, idle=True)) for bob in (0, 1)],
    }
    if verb == "steal":  # caught: dazed, arm hanging, stars circling the head (art/stun.py)
        clips[verb + "_stunned"] = stun.frames(render48(player_pose(-85, 0, who, metal, verb)))
    return clips


# The foreman (WorkScene.cs, Game.Foreman.cs): stands behind the crew with a clipboard while you're away.
#   foreman_idle (2): bob   foreman_point (4): hand off the clipboard, point at the target, hold, back (each trip)
FOREMAN = dict(cloth="#4a5a6a", hat="#e0b030", skin="#d9a878")
FOREMAN_POINT = (None, -10, 20, None)


def foreman_pose(point_deg=None, bob=0):
    """Foreman facing right: hard hat, both hands on the clipboard, or the front one pointing at point_deg (0 = forward)."""
    hat, cloth, skin = hexc(FOREMAN["hat"]), hexc(FOREMAN["cloth"]), hexc(FOREMAN["skin"])
    board, paper = hexc("#8a6a3a"), hexc("#efe3cc")
    b = bob / F

    def draw(c):
        c.ellipse(0.10, 0.90, 0.52, 0.98, (0, 0, 0, 70))
        c.rect(0.22, 0.80, 0.29, 0.94, hexc("#3a3a42"))  # legs
        c.rect(0.33, 0.80, 0.40, 0.94, shade(hexc("#3a3a42"), 0.8))
        c.poly([(0.16, 0.82 + b), (0.20, 0.56 + b), (0.42, 0.56 + b), (0.44, 0.82 + b)], cloth)
        c.poly([(0.32, 0.56 + b), (0.42, 0.56 + b), (0.44, 0.82 + b), (0.32, 0.82 + b)], shade(cloth, 0.75))
        c.rect(0.18, 0.62 + b, 0.44, 0.65 + b, hexc("#e0b030"))  # hi-vis stripe
        c.rect(0.18, 0.70 + b, 0.44, 0.74 + b, hexc("#2c2f35"))  # belt
        c.circle(0.31, 0.46 + b, 0.10, skin)
        # hard hat: dome, ridge and a wide brim
        c.poly([(0.19, 0.43 + b), (0.21, 0.35 + b), (0.31, 0.29 + b), (0.41, 0.35 + b), (0.43, 0.43 + b)], hat)
        c.rect(0.30, 0.29 + b, 0.32, 0.43 + b, shade(hat, 1.2))
        c.rect(0.17, 0.41 + b, 0.48, 0.44 + b, shade(hat, 0.7))
        c.circle(0.36, 0.48 + b, 0.015, (20, 14, 10, 255))
        # clipboard held in front of the chest
        c.rect(0.34, 0.58 + b, 0.50, 0.76 + b, board)
        c.rect(0.36, 0.61 + b, 0.48, 0.74 + b, paper)
        c.rect(0.39, 0.57 + b, 0.45, 0.60 + b, hexc("#b8b8b8"))
        for y in (0.65, 0.69):
            c.line([(0.37, y + b), (0.47, y + b)], shade(paper, 0.6), 0.012)
        arms.arm(c, [(0.22, 0.76 + b), (0.33, 0.76 + b)], skin)
        if point_deg is None:
            arms.arm(c, [(0.64, 0.76 + b), (0.53, 0.76 + b)], skin)
        else:
            a = math.radians(point_deg)
            arms.arm(c, [(0.36, 0.60 + b), (0.36 + math.cos(a) * 0.27, 0.60 + b - math.sin(a) * 0.27)], skin, spread=True)
    return draw


def foreman_clips():
    return {
        "foreman_idle": [render48(foreman_pose(None, bob)) for bob in (0, 1)],
        "foreman_point": [render48(foreman_pose(a)) for a in FOREMAN_POINT],
    }


def worker_clip_name(who, clip, metal):
    return "%s_%s" % (who, clip) + ("_" + metal if metal else "")


# ---------------------------------------------------------------- combat (CombatScene.cs)

# Clips, all 48x48 frames (layers stacked by CombatScene.cs; frame layouts at fighter_layers):
#   player_fight_body (5)  player_fight_<style>_arm (12)  gear_<item> (5 or 12, art/fight_gear.py)
#   <monster>_idle (2)  <monster>_attack (7: ready, raise, raise, high, swing, impact, recover)  <monster>_hit (3)  <monster>_death (6)
FIGHT_STYLES = ("melee", "ranged", "magic")
# Blade colours: the tool metals plus Aurorite (a gear-only metal, no shop tool).
SWORD_COLOURS = {**AXE_METALS, "copper": "#d06a3c", "titanium": "#b8b2a6", "starforged": "#3f9fd8", "aurorite": "#8ff0b0", "astralite": "#5a5ab8"}
FIGHT_ARM = {  # arm angle per attack frame (0 = forward, 90 = up)
    "melee": (-20, 30, 80, 120, 40, -20, -32),
    "ranged": (4, 4, 4, 4, 4, 4, 2),
    "magic": (55, 65, 80, 100, 35, 10, 30),
}
BOW_PULL = (0.0, 0.3, 0.6, 0.85, 1.0, 0.0, 0.0)
FIGHT_IDLE = {"melee": -45, "ranged": -50, "magic": 70}


# The fight scene's layers (art/fight_gear.py; CombatScene.cs stacks them): two frame layouts.
#   body layout (5): idle bob 0 (also every attack frame), idle bob 1, hurt 0-2: player_fight_body[_<covered>], worn head/body/legs
#   (player_fight_body_<covered>: the outfit plain where gear hides it, COVERS: "h" head, "b" body, "l" legs, in that order)
#   arm layout (12): attack 0-6, idle 7-8, hurt 9-11: player_fight_<style>_arm, the worn weapon and shield
HURT = ((-2, 8), (-3, 12), (-1, 4))  # knocked back: shift, then tilt about the feet


def hurt_frames(f0):
    out = []
    for dx, ang in HURT:
        f = frame()
        f.alpha_composite(f0, (dx, 0))
        out.append(f.rotate(ang, resample=Image.NEAREST, center=(17 + dx, 45)))
    return out


def body_layout(draw_at):
    """draw_at(bob) -> draw fn: the 5 body-layout frames."""
    still = render48(draw_at(0))
    return [still, render48(draw_at(1))] + hurt_frames(still)


def pose_layout(draw_at):
    """draw_at(bob, frame) -> draw fn: the 12 arm-layout frames (frame 9 is drawn once, then knocked back)."""
    frames = [render48(draw_at(0, i)) for i in range(7)] + [render48(draw_at(bob, 7 + bob)) for bob in (0, 1)]
    return frames + hurt_frames(render48(draw_at(0, 9)))


def arm_layout(style, draw_at):
    """draw_at(arm_deg, bob, frame) -> draw fn: the 12 arm-layout frames."""
    return pose_layout(lambda bob, i: draw_at(FIGHT_ARM[style][i] if i < 7 else FIGHT_IDLE[style], bob, i))


def melee_arm(c, frame, b, skin):
    """The sword arm bent at the elbow (art/fight_gear.py MELEE_GRIP): upper arm in the sleeve, forearm, fist."""
    sx, sy, _, _, hx, hy = melee_grip(frame, b)
    ex, ey = melee_elbow(sx, sy, hx, hy)
    arms.arm(c, [(sx, sy), (ex, ey), (hx, hy)], skin)


def fighter_arm(style, arm_deg, bob=0, frame=0):
    """The weapon arm, drawn over the gear: upper arm, hand and sleeve; Ranged's drawing hand while the bow is pulled."""
    look = LOOKS["player"]
    skin = hexc(look["skin"])
    b = bob / F
    pull = BOW_PULL[frame] if style == "ranged" and frame < 7 else 0.0

    def draw(c):
        if style == "melee":
            melee_arm(c, frame, b, skin)
            return
        sx, sy = 0.36, 0.60 + b
        a = math.radians(arm_deg)
        ca, sa = math.cos(a), math.sin(a)
        hx, hy = sx + ca * 0.20, sy - sa * 0.20
        arms.arm(c, [(sx, sy), (hx, hy)], skin)
        if pull > 0:
            nx = hx + 0.03 - pull * 0.20
            arms.arm(c, [(sx - 0.02, sy), (nx, hy)], skin)
    return draw


COVERS = ("", "h", "b", "l", "hb", "hl", "bl", "hbl")


def fighter_layers():
    """name -> frames: the body (no arm) for each set of covered parts, and each style's weapon arm."""
    clips = {}
    for cov in COVERS:
        clips["player_fight_body" + ("_" + cov if cov else "")] = body_layout(
            lambda bob, cov=cov: player_pose(0, bob, "player", None, "steal", arm=False, covered=cov))
    for style in FIGHT_STYLES:
        clips["player_fight_%s_arm" % style] = arm_layout(style, lambda a, bob, i, s=style: fighter_arm(s, a, bob, i))
    return clips


def gear_layer(item_id):
    """Anim/gear_<id>: how a worn item looks in the fight (body layout, or arm layout for a weapon)."""
    look = FIGHT_LOOKS[item_id]
    if look[0] == "weapon":
        style, fn = look[1], look[2]
        return arm_layout(style, lambda a, bob, i: (lambda c: fn(c, a, bob / F, i)))
    fn = look[1]
    if look[0] == "shield":  # held out, it follows the swing
        return pose_layout(lambda bob, i: (lambda c: fn(c, bob / F, i)))
    return body_layout(lambda bob: (lambda c: fn(c, bob / F)))


# ---- monsters: frames made from the monster's own sprite (artgen.SUBJECTS), so every monster gets them.

MON_POS = (8, 14)  # the 32px sprite in the 48px frame: feet on the same line as the player's


def monster_ids():
    return [k for k, (folder, _) in artgen.SUBJECTS.items() if folder == "Monsters"]


def monster_sprite(mid):
    return render(artgen.SUBJECTS[mid][1], STYLES["pixel"])


def pose_frame(spr, dx=0, dy=0, angle=0.0, sx=1.0, sy=1.0, pivot=(24, 45)):
    """The sprite in a 48px frame: scaled about its feet, then turned about `pivot` (degrees, + = lean left)."""
    f = frame()
    w, h = spr.size
    if sx != 1.0 or sy != 1.0:
        nw, nh = max(1, round(w * sx)), max(1, round(h * sy))
        spr2 = spr.resize((nw, nh), Image.NEAREST)
        f.alpha_composite(spr2, (MON_POS[0] + (w - nw) // 2 + dx, MON_POS[1] + (h - nh) + dy))
    else:
        f.alpha_composite(spr, (MON_POS[0] + dx, MON_POS[1] + dy))
    if angle:
        f = f.rotate(angle, resample=Image.NEAREST, center=(pivot[0] + dx, pivot[1]))
    return f


def whiten(f, amount=1.0):
    px = f.load()
    for y in range(f.height):
        for x in range(f.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (int(r + (255 - r) * amount), int(g + (255 - g) * amount), int(b + (255 - b) * amount), a)
    return f


def dissolve(f, p, seed, darken=1.0):
    rnd = random.Random(seed)
    px = f.load()
    for y in range(f.height):
        for x in range(f.width):
            r, g, b, a = px[x, y]
            if a:
                if rnd.random() < p:
                    px[x, y] = (0, 0, 0, 0)
                else:
                    px[x, y] = (int(r * darken), int(g * darken), int(b * darken), a)
    return f


def puff(f, t, cx=24, cy=40, seed=3):
    """Grey smoke rising from where the monster fell."""
    d = ImageDraw.Draw(f)
    rnd = random.Random(seed)
    for k in range(7):
        x = cx + rnd.uniform(-12, 12)
        y = cy - t * rnd.uniform(2, 4)
        r = 2 + t * 0.8
        alpha = max(0, 200 - t * 40)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(170, 165, 160, int(alpha)))


def swipe(f, strength=1.0):
    """A claw/strike arc in front of the monster (it attacks to the left)."""
    d = ImageDraw.Draw(f)
    for k, off in enumerate((0, 3, 6)):
        d.arc([-4 + off, 14, 22 + off, 44], 120, 240, fill=(255, 240, 200, int(230 * strength) - k * 50), width=1)


def monster_clips(mid):
    spr = monster_sprite(mid)
    idle = [pose_frame(spr), pose_frame(spr, sy=0.96, sx=1.02)]
    attack = [
        pose_frame(spr),
        pose_frame(spr, angle=-5, dx=1),
        pose_frame(spr, angle=-9, dx=2, sx=1.04, sy=0.96),
        pose_frame(spr, angle=-13, dx=3, sx=1.07, sy=0.93),  # coiled
        pose_frame(spr, angle=10, dx=-3, sx=0.94, sy=1.05),  # lunge
        pose_frame(spr, angle=14, dx=-4, sx=0.94, sy=1.05),  # impact
        pose_frame(spr, angle=4, dx=-1),
    ]
    swipe(attack[5])
    swipe(attack[4], 0.5)
    hit = [
        whiten(pose_frame(spr, dx=2)),
        pose_frame(spr, angle=-8, dx=3, sx=1.08, sy=0.92),
        pose_frame(spr, angle=-3, dx=1),
    ]
    burst(hit[1], 14, 26, 2, [hexc("#fff2b8"), hexc("#ffffff")], n=6, speed=2.5, seed=sum(map(ord, mid)) % 97)
    pv = (16, 45)
    death = [
        whiten(pose_frame(spr, dx=2), 0.8),
        pose_frame(spr, angle=-18, dx=3, pivot=pv),
        dissolve(pose_frame(spr, angle=-42, dx=4, pivot=pv), 0.12, 1, 0.85),
        dissolve(pose_frame(spr, angle=-64, dx=4, pivot=pv), 0.35, 2, 0.7),
        dissolve(pose_frame(spr, angle=-75, dx=4, pivot=pv), 0.65, 3, 0.55),
        frame(),
    ]
    for i, t in ((3, 1), (4, 2), (5, 3)):
        puff(death[i], t, seed=4 + i)
    return {"idle": idle, "attack": attack, "hit": hit, "death": death}


def player_strips():
    """Every clip that shows the player (name -> frames): the work verbs per tool metal, the fights and the hurt."""
    seen = set()
    for skill, nodes in SCENE_NODES.items():
        for verb in scene_verbs(skill, nodes):
            for metal in AXE_METALS:
                for name, frames in player_clips("player", metal, verb).items():
                    full = worker_clip_name("player", name, metal)
                    if full not in seen:
                        seen.add(full)
                        yield full, frames
    for name, frames in fighter_layers().items():
        yield name, frames
    for name, frames in look_clips().items():
        yield name, frames


def resting_pose(bob, swing=0.0):
    """Empty-handed, both hands at the hips (swing: the walk, radians forward)."""
    body = player_pose(0, bob, "player", None, "steal", arm=False)

    def draw(c):
        body(c)
        arms.side_rest(c, hexc(LOOKS["player"]["skin"]), bob / F, swing)
    return draw


def look_clips():
    """player_look_none (2 frames, bob): standing empty-handed (the Home's hero). Also player_walk (walk_clips)."""
    clips = {"player_look_none": [render48(resting_pose(bob)) for bob in (0, 1)]}
    clips.update(walk_clips())
    return clips


# The walk, empty-handed (the Home's hero, HomePanel.Hero.cs): stride (wardrobe.STRIDE), bob, arm swing per frame. The
# arm swings against the front leg; the body dips as the feet spread.
WALK = ((0.08, 1, -0.45), (0.0, 0, 0.0), (-0.08, 1, 0.55), (0.0, 0, 0.0))


def walk_clips():
    """player_walk (4 frames, facing right; the game mirrors it to walk left)."""
    frames = []
    try:
        for stride, bob, swing in WALK:
            wardrobe.STRIDE[0] = stride
            frames.append(render48(resting_pose(bob, swing)))
    finally:
        wardrobe.STRIDE[0] = 0.0
    return {"player_walk": frames}


OUTFITS = os.path.join(artgen.ART, "Outfits")


def build_outfits():
    """Each outfit but the default redraws the player's clips into Art/Outfits/<id>/Anim; every outfit draws its portrait
    per look weapon into Art/Outfits/<id>/Characters/player[_<weapon>] (art/outfit_art.py, art/look_weapons.py)."""
    import shutil
    clash = outfit_art.check(dict(look_weapons.PAL, **dict(craft_bench.FIXED, **dict(cook_station.FIXED, **forge_bench.FIXED))))
    assert not clash, "fixed colours the customizer would recolour: %s" % clash
    if os.path.isdir(OUTFITS):
        shutil.rmtree(OUTFITS)
    return sum(jobs.run([(_outfit, oid) for oid in wardrobe.IDS]))


def _outfit(oid):
    n = 0
    try:
        wardrobe.CURRENT[0] = oid
        anim_dir, char_dir = os.path.join(OUTFITS, oid, "Anim"), os.path.join(OUTFITS, oid, "Characters")
        os.makedirs(char_dir)
        if oid != wardrobe.IDS[0]:  # the default outfit's clips are Art/Anim itself
            os.makedirs(anim_dir)
            for name, frames in player_strips():
                strip(frames).save(os.path.join(anim_dir, name + ".png"))
                n += 1
        for w in wardrobe.WEAPONS:  # the portrait per look weapon (the default outfit's sword is Characters/player)
            if oid == wardrobe.IDS[0] and w == wardrobe.WEAPONS[0]:
                continue
            wardrobe.WEAPON[0] = w
            name = "player" if w == wardrobe.WEAPONS[0] else "player_" + w
            render(artgen.SUBJECTS["player"][1], STYLES["pixel"]).save(os.path.join(char_dir, name + ".png"))
    finally:
        wardrobe.CURRENT[0] = wardrobe.IDS[0]
        wardrobe.WEAPON[0] = wardrobe.WEAPONS[0]
    return n


def build_combat():
    n = 0
    for name, frames in fighter_layers().items():
        strip(frames).save(os.path.join(ANIM, name + ".png"))
        n += 1
    for item_id in FIGHT_LOOKS:
        strip(gear_layer(item_id)).save(os.path.join(ANIM, "gear_" + item_id + ".png"))
        n += 1
    for mid in monster_ids():
        for name, frames in monster_clips(mid).items():
            strip(frames).save(os.path.join(ANIM, "%s_%s.png" % (mid, name)))
            n += 1
    return n


FIGHT_ORDER = ("legs", "body", "head", "shield")  # gear layers between the body and the weapon (CombatScene.cs)


def fight_kit(kit):
    """The 12 arm-layout frames of the player wearing these item ids (the layers composed as CombatScene.cs does)."""
    layers = fighter_layers()
    weapon = next((i for i in kit if FIGHT_LOOKS[i][0] == "weapon"), None)
    style = FIGHT_LOOKS[weapon][1] if weapon else "melee"
    shield = next((i for i in kit if FIGHT_LOOKS[i][0] == "shield"), None)
    worn = sorted((i for i in kit if i not in (weapon, shield)), key=lambda i: FIGHT_ORDER.index(FIGHT_LOOKS[i][0]))
    cov = "".join(k for k, part in (("h", "head"), ("b", "body"), ("l", "legs")) if any(FIGHT_LOOKS[i][0] == part for i in worn))
    body_frames = [layers["player_fight_body" + ("_" + cov if cov else "")]] + [gear_layer(i) for i in worn]
    arm_frames = [gear_layer(i) for i in (shield, weapon) if i] + [layers["player_fight_%s_arm" % style]]
    out = []
    for j in range(12):
        bi = 0 if j < 7 else j - 7  # attack frames show the still body; idle 7-8 and hurt 9-11 map to 0-1 and 2-4
        f = frame()
        for fr in body_frames:
            f.alpha_composite(fr[bi])
        for fr in arm_frames:
            f.alpha_composite(fr[j])
        out.append(f)
    return out


PREVIEW_KITS = [
    (),
    ("bronze_sword",),
    ("iron_sword", "iron_helmet", "iron_platebody", "iron_platelegs", "iron_shield"),
    ("astralite_sword", "astralite_helmet", "astralite_platebody", "astralite_platelegs", "starward_aegis"),
    ("drakefang", "bone_helmet", "frostplate", "aurorite_platelegs", "wyvern_shield"),
    ("troll_club", "golem_helm", "starsteel_platebody", "duskite_platelegs", "lamplighter_lantern"),
    ("wraith_blade", "steel_helmet", "steel_platebody", "steel_platelegs", "steel_shield"),
    ("crude_bow", "leather_coif", "leather_body", "leather_chaps"),
    ("bow_yew", "wyvernhide_coif", "wyvernhide_body", "wyvernhide_chaps"),
    ("bow_astral", "rifthide_coif", "rifthide_body", "rifthide_chaps"),
    ("crude_staff", "apprentice_hat", "apprentice_robe_top", "apprentice_robe_bottom"),
    ("staff_maple", "adept_hat", "adept_robe_top", "adept_robe_bottom"),
    ("staff_astral", "astral_hat", "astral_robe_top", "astral_robe_bottom"),
]


def combat_preview(out_name="combat_preview.png", scale=3):
    """The player in sample kits (attack, idle, hurt frames; one row each), then each monster's idle/attack/hit/death."""
    rows = [(",".join(k) or "bare", fight_kit(k)) for k in PREVIEW_KITS]
    for mid in monster_ids():
        c = monster_clips(mid)
        rows.append((mid, c["idle"][:1] + c["attack"] + c["hit"] + c["death"]))
    width = max(len(fr) for _, fr in rows) * F
    sheet = Image.new("RGBA", (width * scale, len(rows) * (F * scale + 4)), (40, 36, 44, 255))
    for i, (_, fr) in enumerate(rows):
        sheet.alpha_composite(strip(fr).resize((len(fr) * F * scale, F * scale), Image.NEAREST), (0, i * (F * scale + 4)))
    path = os.path.join(artgen.OUT, out_name)
    sheet.save(path)
    print(path)


def gear_preview(out_name="fight_gear_preview.png", scale=4, outfit=None):
    """Only the sample kits (the owner's contact sheet for the fight scene's gear), in an outfit (default: the first)."""
    if outfit:
        wardrobe.CURRENT[0] = outfit
    try:
        rows = [fight_kit(k) for k in PREVIEW_KITS]
    finally:
        wardrobe.CURRENT[0] = wardrobe.IDS[0]
    sheet = Image.new("RGBA", (12 * F * scale, len(rows) * F * scale), (40, 36, 44, 255))
    for i, fr in enumerate(rows):
        sheet.alpha_composite(strip(fr).resize((12 * F * scale, F * scale), Image.NEAREST), (0, i * F * scale))
    path = os.path.join(artgen.OUT, out_name)
    sheet.save(path)
    print(path)
    return path


# ---------------------------------------------------------------- background

def background_woodcutting(w=128, h=48):
    """Dusk forest clearing, seamless left-right."""
    img = Image.new("RGBA", (w, h), hexc("#232b38"))
    d = ImageDraw.Draw(img)
    bands = ["#232b38", "#28323f", "#2e3946", "#35404b"]
    for i, c in enumerate(bands):
        d.rectangle([0, i * 6, w, h], fill=hexc(c))
    tau = 2 * math.pi / w
    # Far hills.
    for x in range(w):
        y = int(26 + 3 * math.sin(x * tau * 2) + 2 * math.sin(x * tau * 5 + 1))
        d.line([(x, y), (x, h)], fill=hexc("#2a3a34"))
    # Pine silhouettes (repeat every 32 px so the strip tiles).
    rnd = random.Random(4)
    for base in range(0, w, 16):
        x0 = base + rnd.randint(0, 8)
        top = rnd.randint(14, 22)
        for k in range(3):
            for xx in (x0, x0 - w, x0 + w):
                d.polygon([(xx, top + k * 4), (xx - 4 - k * 2, top + 8 + k * 5), (xx + 4 + k * 2, top + 8 + k * 5)], fill=hexc("#1f2e29"))
    # Ground.
    d.rectangle([0, h - 8, w, h], fill=hexc("#3b5a2c"))
    d.rectangle([0, h - 8, w, h - 7], fill=hexc("#57803d"))
    d.rectangle([0, h - 3, w, h], fill=hexc("#33261b"))
    for x in range(0, w, 3):
        blade = 1 + (x * 7) % 3
        d.line([(x, h - 8), (x, h - 8 - blade)], fill=hexc("#57803d"))
    for x in range(5, w, 19):  # little flowers
        d.point((x, h - 6), fill=hexc("#e8d47a"))
    return img


def _sky(img, bands):
    d = ImageDraw.Draw(img)
    for i, c in enumerate(bands):
        d.rectangle([0, i * 6, img.width, img.height], fill=hexc(c))
    return d


def background_mining(w=128, h=48):
    """Lantern-lit rough rock tunnel (art/mine_walls.py; each rock also has its own wall, see NODE_BACKGROUNDS)."""
    return mine_walls.background_mining(w, h)


def background_fishing(w=128, h=48):
    """Evening lake under a moon: tree-lined far shore, open water that darkens toward you, and the front edge of the
    pier you stand on (posts and reeds). The spots are drawn on this water (spot_clips)."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#2b3550", "#3a4260", "#59506a", "#8a6670"])
    d.ellipse([92, 5, 98, 11], fill=hexc("#f2e6c4"))  # moon
    d.point((94, 7), fill=hexc("#d8caa4"))
    tau = 2 * math.pi / w

    def shore(x):
        return int(21 + 2 * math.sin(x * tau * 3) + 1.5 * math.sin(x * tau * 7 + 2))

    for x in range(w):  # far shore
        d.line([(x, shore(x)), (x, 26)], fill=hexc("#273240"))
    for x in range(3, w, 11):  # tree line
        y = shore(x)
        d.polygon([(x - 2, y + 1), (x, y - 4 - x % 3), (x + 2, y + 1)], fill=hexc("#222b38"))
    for y0, c in ((26, "#3a5c78"), (30, "#2f5470"), (35, "#294a66"), (40, "#23405a")):  # darker toward you
        d.rectangle([0, y0, w, h], fill=hexc(c))
    d.line([(0, 26), (w, 26)], fill=hexc("#6a8aa4"))  # shore glint
    for y, c in ((28, "#5a80a0"), (31, "#4a7090"), (34, "#43688a"), (38, "#3b6080")):
        for x in range((y * 7) % 11, w, 11):
            d.line([(x, y), (x + 2 + y % 3, y)], fill=hexc(c))
    for i, y in enumerate(range(27, 41, 2)):  # moon path
        x = 95 + (i % 2) * 2 - 2
        d.line([(x - 1 - i // 3, y), (x + 1 + i // 3, y)], fill=hexc("#e8dcb8", 150 - i * 12))
    d.rectangle([0, h - 5, w, h], fill=hexc("#6b4a2e"))  # pier front edge
    d.line([(0, h - 5), (w, h - 5)], fill=hexc("#8a6440"))
    for x in range(0, w, 8):
        d.line([(x, h - 4), (x, h)], fill=hexc("#4a3220"))
    for x in range(14, w, 32):  # posts
        d.rectangle([x, h - 9, x + 2, h - 5], fill=hexc("#4a3220"))
        d.point((x + 1, h - 9), fill=hexc("#6b4a2e"))
    for x in range(60, w, 64):  # reeds
        for k, hh in enumerate((6, 9, 7)):
            d.line([(x + k * 2, h - 5), (x + k * 2 + k - 1, h - 5 - hh)], fill=hexc("#3f5a3a"))
            d.rectangle([x + k * 2 + k - 1, h - 5 - hh, x + k * 2 + k - 1, h - 3 - hh], fill=hexc("#6a4a2a"))
    return img


def background_smithing(w=128, h=48):
    """The forge over the lava works: shelves and candles on the wall, a lava vent in the floor (art/forge.py)."""
    return forge.background(w, h)


def background_crafting(w=128, h=48):
    """Carver's workshop: plank wall, a rack of logs, hanging tools, shavings on the floor."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#2f2a22", "#332d24", "#373027", "#3a3329"])
    for x in range(0, w, 10):
        d.line([(x, 0), (x, h - 8)], fill=hexc("#2a251e"))
    for i, (lx, col) in enumerate(((10, "#8a5a32"), (16, "#6e4a2a"), (13, "#7a7444"))):  # log rack
        y = 22 + i * 5 - (i == 2) * 10
        d.rectangle([lx - 6, y, lx + 6, y + 3], fill=hexc(col))
        d.ellipse([lx + 4, y, lx + 7, y + 3], fill=hexc("#dcb47c"))
    for tx, ln in ((96, 8), (102, 11), (108, 7)):  # hanging knives and chisels
        d.line([(tx, 6), (tx, 6 + ln)], fill=hexc("#6a4a30"))
        d.line([(tx, 6 + ln), (tx, 10 + ln)], fill=hexc("#c9ced6"))
    d.rectangle([60, 10, 76, 24], fill=hexc("#24201a"))  # small window
    d.rectangle([62, 12, 74, 22], fill=hexc("#22304a"))
    d.rectangle([0, h - 8, w, h], fill=hexc("#4a3a2a"))
    d.line([(0, h - 8), (w, h - 8)], fill=hexc("#6a5238"))
    rnd = random.Random(12)
    for _ in range(18):  # shavings
        x, y = rnd.randrange(0, w), rnd.randrange(h - 7, h - 1)
        d.point((x, y), fill=hexc("#c99a5c"))
    return img


def background_fletching(w=128, h=48):
    """Bowyer's lean-to at dusk: a thatch eave, shafts drying on a rack, a straw target, a grassy yard."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#3a3a5a", "#4a4560", "#5a5066", "#6a5a66"])
    d.polygon([(0, 0), (w, 0), (w, 7), (0, 10)], fill=hexc("#8a7040"))  # thatch eave
    for x in range(0, w, 6):
        d.line([(x, 0), (x + 2, 9)], fill=hexc("#6a5430"))
    for px in (8, 120):  # posts
        d.rectangle([px - 1, 8, px + 1, h - 8], fill=hexc("#5a3b22"))
    d.line([(14, 16), (44, 16)], fill=hexc("#5a3b22"))  # drying rack of shafts
    for k in range(9):
        x = 16 + k * 3
        d.line([(x, 16), (x, 34)], fill=hexc("#c9a06a"))
        d.point((x, 17), fill=hexc("#e8e4da"))
    cx, cy = 98, 26  # straw target on a stand
    for r, col in ((9, "#d8c070"), (6, "#e8e4da"), (3, "#c2483f")):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hexc(col))
    d.line([(cx - 6, cy + 8), (cx - 9, h - 8)], fill=hexc("#5a3b22"))
    d.line([(cx + 6, cy + 8), (cx + 9, h - 8)], fill=hexc("#5a3b22"))
    d.line([(cx + 2, cy - 1), (cx + 9, cy - 6)], fill=hexc("#8a5a32"))  # an arrow in it
    d.rectangle([0, h - 8, w, h], fill=hexc("#3f5a2e"))
    d.line([(0, h - 8), (w, h - 8)], fill=hexc("#5a7a3e"))
    rnd = random.Random(14)
    for _ in range(20):  # grass tufts and dropped feathers
        x, y = rnd.randrange(0, w), rnd.randrange(h - 7, h - 1)
        d.point((x, y), fill=hexc("#7a9a4a") if rnd.random() < 0.8 else hexc("#e8e4da"))
    return img


def background_inscription(w=128, h=48):
    """The scriptorium with its window at noon (as drawn when day and night are off): art/library.py bar."""
    return library.bar(background_inscription_base(w, h), library.frame_hour(library.NOON))


def background_inscription_base(w=128, h=48):
    """Scriptorium: stone wall, bookshelves, candles and an arched window (library.bar paints its sky and light)."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#25243a", "#2a2940", "#2e2d45", "#323049"])
    for y in range(4, h - 8, 7):  # stone courses
        off = (y // 7) % 2 * 8
        for x in range(-off, w, 16):
            d.rectangle([x, y, x + 15, y + 6], outline=hexc("#24233a"))
    for sx in (6, 100):  # bookshelves
        d.rectangle([sx, 8, sx + 22, h - 8], fill=hexc("#3a2a20"))
        for row in range(3):
            y = 11 + row * 10
            d.line([(sx, y + 7), (sx + 22, y + 7)], fill=hexc("#5a3b2a"))
            for k, col in enumerate(("#8a2f3a", "#34507a", "#5f7a3a", "#c9a13a", "#6a3f7a")):
                bx = sx + 2 + k * 4
                d.rectangle([bx, y + 1 + (k + row) % 2, bx + 2, y + 6], fill=hexc(col))
    wx = 58  # arched window with stars
    d.rectangle([wx, 12, wx + 14, 28], fill=hexc("#1a1a2e"))
    d.ellipse([wx, 6, wx + 14, 18], fill=hexc("#1a1a2e"))
    for px, py in ((wx + 4, 12), (wx + 10, 17), (wx + 6, 23)):
        d.point((px, py), fill=hexc("#e8e8ff"))
    for cx in (44, 88):  # candles
        d.rectangle([cx - 1, 22, cx + 1, 28], fill=hexc("#efe8da"))
        d.point((cx, 20), fill=hexc("#ffd36a"))
        d.point((cx, 21), fill=hexc("#ff8a2a"))
    d.rectangle([0, h - 8, w, h], fill=hexc("#3a3532"))
    d.line([(0, h - 8), (w, h - 8)], fill=hexc("#57504a"))
    for x in range(0, w, 16):
        d.line([(x, h - 7), (x, h)], fill=hexc("#2c2826"))
    return img


def background_devotion(w=128, h=48):
    """A temple yard at dusk: a stone statue of a god between pillars, braziers and flagstones."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#2a1e2a", "#33232e", "#3d2830", "#472e30"])
    for px in (10, 30, 92, 112):  # pillars
        d.rectangle([px, 6, px + 6, h - 8], fill=hexc("#4a4044"))
        d.rectangle([px - 1, 4, px + 7, 6], fill=hexc("#5a5054"))
        d.line([(px + 1, 7), (px + 1, h - 9)], fill=hexc("#5a5054"))
    cx = 64  # the statue on its plinth
    d.rectangle([cx - 8, h - 14, cx + 8, h - 8], fill=hexc("#5a5054"))
    d.rectangle([cx - 4, 14, cx + 4, h - 14], fill=hexc("#4f4549"))
    d.ellipse([cx - 4, 6, cx + 4, 14], fill=hexc("#4f4549"))
    d.line([(cx - 4, 18), (cx - 10, 10)], fill=hexc("#4f4549"), width=2)  # arms raised
    d.line([(cx + 4, 18), (cx + 10, 10)], fill=hexc("#4f4549"), width=2)
    for bx in (46, 82):  # braziers
        d.rectangle([bx - 2, h - 16, bx + 2, h - 8], fill=hexc("#3a3236"))
        d.point((bx, h - 18), fill=hexc("#ffd36a"))
        d.point((bx - 1, h - 17), fill=hexc("#ee6a2a"))
        d.point((bx + 1, h - 17), fill=hexc("#ee6a2a"))
    d.rectangle([0, h - 8, w, h], fill=hexc("#3e3634"))
    d.line([(0, h - 8), (w, h - 8)], fill=hexc("#5a504c"))
    for x in range(0, w, 14):
        d.line([(x, h - 7), (x, h)], fill=hexc("#2e2826"))
    return img


def background_herblore(w=128, h=48):
    """An apothecary's cellar: stone walls, shelves of coloured jars, herbs hanging from a beam, a flagstone floor."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#221e26", "#28232c", "#2e2830", "#342c32"])
    d.rectangle([0, 3, w, 4], fill=hexc("#4a3a2a"))  # beam
    for x in range(6, w, 11):  # herb bundles
        d.line([(x, 4), (x, 7)], fill=hexc("#7a6a4a"))
        d.polygon([(x - 2, 7), (x + 2, 7), (x, 13)], fill=hexc(("#5a9a4a", "#8a6ab0", "#4e8a5a")[(x // 11) % 3]))
    cols = [hexc(c) for c in ("#c23a5a", "#4ec0e0", "#6ea43c", "#f0b03a", "#a07ad2", "#5ad2a0")]
    for sx in (6, 86):  # shelves of jars, left and right
        for sy in (20, 30):
            d.rectangle([sx, sy, sx + 36, sy + 1], fill=hexc("#5a3b1f"))
            for k in range(6):
                x = sx + 2 + k * 6
                d.rectangle([x, sy - 5, x + 3, sy - 1], fill=hexc("#8aa0a8"))
                d.rectangle([x, sy - 3, x + 3, sy - 1], fill=cols[(k + sy + sx) % len(cols)])
    d.rectangle([0, h - 8, w, h], fill=hexc("#3a3236"))
    d.line([(0, h - 8), (w, h - 8)], fill=hexc("#5a5054"))
    for x in range(0, w, 14):
        d.line([(x, h - 7), (x, h)], fill=hexc("#2a2428"))
    return img


def background_construction(w=128, h=48):
    """A carpenter's yard under an open shed: a timber frame going up behind, stacked planks, a saw and tools on the
    back wall, sawdust on packed earth."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#8ab4dc", "#9cc0e0", "#b0cce4", "#c4d8e8"])
    d.rectangle([0, 6, w, 39], fill=hexc("#6a5038"))  # the shed's back wall: boards
    for x in range(0, w, 6):
        d.line([(x, 6), (x, 39)], fill=hexc("#5a4230"))
    d.rectangle([0, 3, w, 6], fill=hexc("#4a3424"))  # roof beam and rafters
    for x in range(4, w, 24):
        d.line([(x, 0), (x + 6, 6)], fill=hexc("#3a281a"))
    for x in (14, 70):  # a frame going up: posts, a sill and a brace
        d.rectangle([x, 12, x + 1, 39], fill=hexc("#c99a5c"))
        d.rectangle([x + 22, 12, x + 23, 39], fill=hexc("#c99a5c"))
        d.rectangle([x, 12, x + 23, 13], fill=hexc("#dcb47c"))
        d.line([(x + 2, 37), (x + 21, 14)], fill=hexc("#b8884a"))
    for k, y in enumerate((36, 33, 30, 27)):  # a stack of planks
        d.rectangle([44 - k, y, 64 + k % 2, y + 2], fill=hexc(("#dcb47c", "#c99a5c", "#d6cc8a", "#e0b070")[k]))
        d.line([(44 - k, y + 2), (64 + k % 2, y + 2)], fill=hexc("#7a5a3a"))
    d.polygon([(100, 16), (116, 16), (114, 20), (102, 20)], fill=hexc("#c9d6e4"))  # a saw on the wall
    d.rectangle([116, 15, 119, 20], fill=hexc("#8a5a32"))
    d.line([(104, 24), (110, 30)], fill=hexc("#8a5a32"))  # a hammer and a square
    d.rectangle([109, 22, 112, 24], fill=hexc("#7a828c"))
    d.line([(118, 24), (118, 32)], fill=hexc("#c9d6e4"))
    d.line([(118, 32), (124, 32)], fill=hexc("#c9d6e4"))
    d.rectangle([0, h - 8, w, h], fill=hexc("#7a6448"))  # packed earth with sawdust
    d.line([(0, h - 8), (w, h - 8)], fill=hexc("#9a8460"))
    for x in range(3, w, 7):
        d.point((x, h - 6 + (x * 7) % 5), fill=hexc("#e6c88a"))
    return img


def background_cooking(w=128, h=48):
    """The pantry kitchen with its round window at noon (as drawn when day and night are off): art/pantry.py bar."""
    return pantry.bar(pantry.bar_base(w, h), library.frame_hour(library.NOON))


def background_thieving(w=128, h=48):
    """Town street at dusk: house fronts with lit windows and cobbles."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#2a2f48", "#353656", "#4a3f5e", "#5d4a62"])
    houses = ((0, 34, "#6b5546", "#4a2f2a"), (34, 30, "#5a6070", "#3a2f3a"), (64, 36, "#7a6a50", "#5a2f22"), (100, 28, "#5a5048", "#3a3442"))
    for x0, hw, wall, roof in houses:
        top = 10 + (x0 * 7) % 6
        d.rectangle([x0, top, x0 + hw - 2, h - 8], fill=hexc(wall))
        d.polygon([(x0 - 2, top), (x0 + hw // 2 - 1, top - 8), (x0 + hw, top)], fill=hexc(roof))
        for wx in range(x0 + 4, x0 + hw - 6, 10):
            lit = (wx * 13) % 3 != 0
            d.rectangle([wx, top + 5, wx + 4, top + 10], fill=hexc("#f2c25a" if lit else "#2a2a38"))
            d.line([(wx + 2, top + 5), (wx + 2, top + 10)], fill=hexc("#3a2a20"))
        d.rectangle([x0 + hw // 2 - 3, h - 16, x0 + hw // 2 + 2, h - 8], fill=hexc("#3a2a20"))  # door
    d.rectangle([0, h - 8, w, h], fill=hexc("#5a5550"))
    for row in range(3):
        for x in range(-(row % 2) * 3, w, 6):
            d.rectangle([x, h - 8 + row * 3, x + 4, h - 7 + row * 3], fill=hexc("#6e6862" if (x + row) % 4 else "#64605a"))
    return img


# ---------------------------------------------------------------- combat area backdrops (CombatScene.cs)

def _hills(d, w, h, base, amp, freqs, color, phase=0.0):
    tau = 2 * math.pi / w
    for x in range(w):
        y = base + sum(a * math.sin(x * tau * f + phase + i) for i, (a, f) in enumerate(zip(amp, freqs)))
        d.line([(x, int(y)), (x, h)], fill=hexc(color))


def _ground(d, w, h, top, edge, dirt, speck=None, every=5):
    d.rectangle([0, h - 8, w, h], fill=hexc(top))
    d.rectangle([0, h - 8, w, h - 7], fill=hexc(edge))
    d.rectangle([0, h - 3, w, h], fill=hexc(dirt))
    if speck:
        for x in range(2, w, every):
            d.point((x, h - 5 + (x * 7) % 3), fill=hexc(speck))


def _fence(d, w, h, y, color):
    for x in range(0, w, 8):
        d.rectangle([x, y, x + 1, h - 8], fill=hexc(color))
    d.line([(0, y + 2), (w, y + 2)], fill=hexc(color))
    d.line([(0, y + 5), (w, y + 5)], fill=hexc(color))


def area_training_yard(w=128, h=48):
    """Keep courtyard: stone wall with banners, packed dirt."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#2b3552", "#34405e", "#3f4a68", "#4a5270"])
    d.rectangle([0, 16, w, h - 8], fill=hexc("#4a4540"))
    for row in range(4):
        y = 17 + row * 6
        for x in range(-(row % 2) * 6, w, 12):
            d.rectangle([x, y, x + 10, y + 4], fill=hexc("#57514a" if (x + row) % 24 else "#504a44"))
    for x in range(0, w, 8):  # battlements
        d.rectangle([x, 12, x + 4, 16], fill=hexc("#57514a"))
    for bx in (24, 88):  # banners
        d.rectangle([bx, 18, bx + 7, 30], fill=hexc("#8a2a24"))
        d.polygon([(bx, 30), (bx + 3, 33), (bx + 7, 30)], fill=hexc("#8a2a24"))
        d.rectangle([bx + 2, 21, bx + 5, 24], fill=hexc("#d9ad55"))
    _ground(d, w, h, "#7a6248", "#8e7458", "#5a4634", "#6a5440")
    return img


def area_town_outskirts(w=128, h=48):
    """Farmland at sunset: fields, a barn, a fence."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#3a3858", "#5a4a68", "#8a6070", "#b07a6a"])
    _hills(d, w, h, 27, (2, 1.5), (2, 5), "#4a5a3a")
    for y in range(31, 40, 3):  # field rows
        d.line([(0, y), (w, y)], fill=hexc("#5a6a3a"))
    d.rectangle([70, 22, 88, 34], fill=hexc("#8a3a2a"))  # barn
    d.polygon([(68, 22), (79, 15), (90, 22)], fill=hexc("#5a2a22"))
    d.rectangle([77, 28, 81, 34], fill=hexc("#3a2018"))
    _fence(d, w, h, 33, "#6a5038")
    _ground(d, w, h, "#4f6e32", "#6a8e42", "#3a2a1c", "#e8d47a", 13)
    return img


def area_forest_road(w=128, h=48):
    """The trade road under tall pines."""
    img = background_woodcutting(w, h)
    d = ImageDraw.Draw(img)
    d.rectangle([0, h - 6, w, h - 3], fill=hexc("#6a5a44"))  # road
    for x in range(3, w, 11):
        d.point((x, h - 5), fill=hexc("#8a7a60"))
    return img


def area_old_barrow(w=128, h=48):
    """Grassy burial mounds and standing stones under a green moon."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#141a20", "#1a2228", "#1f2a2e", "#243032"])
    d.ellipse([96, 4, 106, 14], fill=hexc("#c8d8b0"))
    for cx in (20, 76):  # mounds
        d.ellipse([cx - 22, 24, cx + 22, 56], fill=hexc("#2a3a2c"))
        d.rectangle([cx - 4, 32, cx + 3, 40], fill=hexc("#141414"))  # entrance
    for sx in (46, 54, 110):  # standing stones
        d.rectangle([sx, 26, sx + 4, h - 8], fill=hexc("#5a5a58"))
        d.line([(sx, 26), (sx, h - 8)], fill=hexc("#6e6e6a"))
    _ground(d, w, h, "#2e3e2a", "#3e5236", "#1e1a14", "#5a5a58", 9)
    return img


def area_troll_hills(w=128, h=48):
    """Rolling hills strewn with boulders."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#3a4a5a", "#4a5a68", "#5a6a72", "#6a7678"])
    _hills(d, w, h, 22, (3, 2), (1, 3), "#4a5a44")
    _hills(d, w, h, 30, (2, 1), (2, 4), "#55683e", 1.0)
    for bx, bw in ((8, 12), (52, 16), (100, 10)):
        d.ellipse([bx, h - 8 - bw // 2 - 3, bx + bw, h - 6], fill=hexc("#6a6660"))
        d.ellipse([bx + 2, h - 8 - bw // 2 - 2, bx + bw // 2, h - 8 - bw // 4], fill=hexc("#7e7a72"))
    _ground(d, w, h, "#4e6a34", "#62823e", "#3a2a1c", "#7e7a72", 11)
    return img


def area_wyvern_crags(w=128, h=48):
    """Jagged cliffs, nests and a stormy sky."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#2a2a3a", "#3a3848", "#4a4656", "#5a5262"])
    for x0, peak, wd in ((-6, 8, 30), (24, 14, 26), (48, 4, 34), (82, 12, 28), (106, 6, 30)):
        d.polygon([(x0, h - 8), (x0 + wd // 2, peak), (x0 + wd, h - 8)], fill=hexc("#4a4048"))
        d.line([(x0 + wd // 2, peak), (x0 + wd // 2 + 3, peak + 10)], fill=hexc("#5e5258"))
    for nx in (36, 94):  # nests
        d.ellipse([nx, 22, nx + 8, 26], fill=hexc("#6a5030"))
    _ground(d, w, h, "#5a5050", "#6e6262", "#3a3030", "#8a7e7a", 7)
    return img


def area_deep_quarry(w=128, h=48):
    """An open quarry: cut stone terraces."""
    img = background_mining(w, h)
    d = ImageDraw.Draw(img)
    for y, c in ((8, "#5a5048"), (18, "#4e4640"), (28, "#463e38")):
        d.rectangle([0, y, w, y + 1], fill=hexc(c))
    return img


def area_hollow_marsh(w=128, h=48):
    """Misty marsh: reeds, dark water and will-o'-wisps."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#1a2224", "#202a2a", "#26302e", "#2c3632"])
    _hills(d, w, h, 26, (1.5, 1), (2, 6), "#25332c")
    d.rectangle([0, 34, w, h - 8], fill=hexc("#1c2a2a"))
    for x in range(0, w, 6):
        d.line([(x, 34 + x % 3), (x + 3, 34 + x % 3)], fill=hexc("#2e4040"))
    for x in range(1, w, 4):  # reeds
        top = 26 + (x * 5) % 7
        d.line([(x, top), (x, h - 8)], fill=hexc("#3a4a2a"))
    for wx, wy in ((30, 20), (78, 16), (112, 24)):
        d.point((wx, wy), fill=hexc("#c8f0d0"))
        d.point((wx + 1, wy), fill=hexc("#8ad0a0"))
    mist = Image.new("RGBA", (w, h))
    ImageDraw.Draw(mist).rectangle([0, 28, w, 36], fill=(200, 220, 210, 24))
    img.alpha_composite(mist)
    d = ImageDraw.Draw(img)
    _ground(d, w, h, "#2e3a28", "#3e4e30", "#1a1a14", "#4a5a38", 9)
    return img


def area_frostreach(w=128, h=48):
    """Snowfields under a pale sky."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#4a5a78", "#5a6c88", "#6e7e98", "#8290a8"])
    _hills(d, w, h, 20, (4, 2), (1, 3), "#9aa8c0")
    _hills(d, w, h, 30, (2, 1), (2, 5), "#c0cadc", 2.0)
    for x in range(3, w, 9):  # falling snow
        d.point((x, (x * 13) % 30), fill=hexc("#ffffff"))
    _ground(d, w, h, "#dde6f0", "#ffffff", "#9aa8c0", "#b0bccc", 6)
    return img


def area_drakes_spire(w=128, h=48):
    """Volcanic peak with lava glow and ash."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#1e1218", "#2e1618", "#44201a", "#5a2a1a"])
    d.polygon([(30, h - 8), (64, 2), (98, h - 8)], fill=hexc("#2a1e1e"))
    d.line([(64, 2), (60, 20), (66, 30), (62, 40)], fill=hexc("#e0602a"))
    _hills(d, w, h, 32, (2, 1), (3, 7), "#3a2420")
    for x in range(5, w, 11):  # embers
        d.point((x, 8 + (x * 7) % 24), fill=hexc("#f2a040"))
    _ground(d, w, h, "#3a2a26", "#e0602a", "#1e1414", "#5a3a2e", 7)
    return img


def area_astral_rift(w=128, h=48):
    """A night sky torn open above the Spire: stars, a glowing rift, floating rocks over shattered ground."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#0a0a1a", "#121232", "#1a1a44", "#24205a"])
    for x in range(2, w, 7):  # stars
        d.point((x, (x * 17) % 30), fill=hexc("#fff0c4" if x % 3 else "#c9c4ff"))
    d.polygon([(70, 2), (76, 10), (72, 18), (80, 26), (74, 30), (66, 20), (70, 12)], fill=hexc("#7a4ad8"))  # the rift
    d.line([(71, 4), (74, 11), (70, 18), (76, 26)], fill=hexc("#7ff0e0"))
    for x, y in ((20, 14), (104, 18), (44, 24)):  # floating rocks
        d.polygon([(x - 4, y), (x + 4, y), (x + 2, y + 3), (x - 2, y + 3)], fill=hexc("#3a3a5a"))
        d.point((x, y + 4), fill=hexc("#7ff0e0"))
    _hills(d, w, h, 34, (2, 1), (3, 6), "#2a2a48")
    _ground(d, w, h, "#2e2a48", "#7a4ad8", "#14121e", "#5a5ab8", 7)
    return img


AREA_BACKGROUNDS = {
    "training_yard": area_training_yard, "town_outskirts": area_town_outskirts, "forest_road": area_forest_road,
    "old_barrow": area_old_barrow, "troll_hills": area_troll_hills, "wyvern_crags": area_wyvern_crags,
    "deep_quarry": area_deep_quarry, "hollow_marsh": area_hollow_marsh, "frostreach": area_frostreach,
    "drakes_spire": area_drakes_spire, "astral_rift": area_astral_rift,
}


def background_foraging(w=128, h=48):
    """Meadow at the forest edge in late afternoon: warm sky, far trees, tall grass and wildflowers."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#3a3a52", "#4a4458", "#6a5260", "#8a6a62"])
    tau = 2 * math.pi / w
    for x in range(w):  # far tree line
        y = int(22 + 2 * math.sin(x * tau * 4) + 1.5 * math.sin(x * tau * 9 + 1))
        d.line([(x, y), (x, h)], fill=hexc("#2f3f34"))
    for x in range(w):  # nearer rolling meadow
        y = int(31 + 1.5 * math.sin(x * tau * 2 + 2))
        d.line([(x, y), (x, h)], fill=hexc("#4a6a3a"))
    d.rectangle([0, h - 8, w, h], fill=hexc("#557a3e"))
    d.rectangle([0, h - 8, w, h - 7], fill=hexc("#6f9a4a"))
    d.rectangle([0, h - 3, w, h], fill=hexc("#3a2e22"))
    for x in range(0, w, 2):  # tall grass
        blade = 2 + (x * 5) % 4
        d.line([(x, h - 8), (x + (x % 3) - 1, h - 8 - blade)], fill=hexc("#6f9a4a" if x % 4 else "#8ab25a"))
    rnd = random.Random(15)
    for _ in range(14):  # wildflowers
        x, y = rnd.randrange(0, w), rnd.randrange(h - 12, h - 5)
        d.point((x, y), fill=hexc(rnd.choice(["#f2d23c", "#e8e8f0", "#c97aa0", "#7f9fe8"])))
    return img


def background_farming(w=128, h=48):
    """Farmland on a clear morning: pale sky, far hills, a fence line and tilled earth the plots stand on."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#6a86a8", "#7e98b4", "#94aabe", "#aabcc6"])
    tau = 2 * math.pi / w
    for x in range(w):  # far hills
        y = int(23 + 2.5 * math.sin(x * tau * 2 + 0.5) + 1 * math.sin(x * tau * 7))
        d.line([(x, y), (x, h)], fill=hexc("#5f7a4a"))
    for x in range(w):  # nearer fields
        y = int(30 + 1 * math.sin(x * tau * 3 + 1))
        d.line([(x, y), (x, h)], fill=hexc("#7a9a4a" if (x // 16) % 2 else "#8aa858"))
    for x in range(0, w, 8):  # fence posts and rail
        d.rectangle([x + 2, 30, x + 3, 37], fill=hexc("#7a5a36"))
    d.line([(0, 32), (w, 32)], fill=hexc("#a07a48"))
    d.line([(0, 35), (w, 35)], fill=hexc("#8a6a3e"))
    d.rectangle([0, h - 9, w, h], fill=hexc("#6b4a2e"))  # tilled earth
    d.rectangle([0, h - 9, w, h - 8], fill=hexc("#5f8a3e"))
    for y in (h - 6, h - 3):
        d.line([(0, y), (w, y)], fill=hexc("#5a3c26"))
    return img


def background_husbandry(w=128, h=48):
    """Inside a barn: plank walls, a hay loft, stall posts and a straw floor the chores stand on."""
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, h], fill=hexc("#4a3020"))
    for x in range(0, w, 6):  # wall planks
        d.line([(x, 0), (x, h)], fill=hexc("#3a2418"))
    d.rectangle([0, 6, w, 9], fill=hexc("#5a3a26"))  # the loft's edge, hay spilling over
    for x in range(0, w, 3):
        d.line([(x, 2), (x + 1, 6)], fill=hexc("#c8a050" if (x // 3) % 2 else "#a8843a"))
    for x in range(0, w, 32):  # stall posts and rails
        d.rectangle([x + 4, 14, x + 6, h - 9], fill=hexc("#6a4430"))
    for y in (24, 31):
        d.line([(0, y), (w, y)], fill=hexc("#7a5238"))
        d.line([(0, y + 1), (w, y + 1)], fill=hexc("#3a2418"))
    for x in range(10, w, 32):  # small windows of daylight
        d.rectangle([x + 10, 13, x + 15, 18], fill=hexc("#a8c0d0"))
        d.line([(x + 12, 13), (x + 12, 18)], fill=hexc("#5a3a26"))
    d.rectangle([0, h - 9, w, h], fill=hexc("#b8944a"))  # the straw floor
    for x in range(0, w, 2):
        d.point([(x, h - 9 + (x * 7) % 9)], fill=hexc("#d8b860"))
        d.point([(x + 1, h - 9 + (x * 5) % 9)], fill=hexc("#8a6a34"))
    return img


def background_cartography(w=128, h=48):
    """Open country seen from a rise: far blue peaks, rolling green hills, a road and a signpost."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#6a8ab0", "#7e9cc0", "#98b2cc", "#b4c6d2"])
    tau = 2 * math.pi / w
    for x in range(w):  # far peaks, snow on the tops
        y = int(16 + 5 * abs(math.sin(x * tau * 3 + 0.4)) * -1 + 3 * math.sin(x * tau * 7))
        d.line([(x, y + 5), (x, h)], fill=hexc("#7a88a0"))
        d.point([(x, y + 5)], fill=hexc("#e8eef4"))
    for x in range(w):  # rolling hills
        y = int(27 + 3 * math.sin(x * tau * 2 + 1.3) + 1 * math.sin(x * tau * 5))
        d.line([(x, y), (x, h)], fill=hexc("#5f8a44"))
    for x in range(w):
        y = int(33 + 2 * math.sin(x * tau * 3 + 2.1))
        d.line([(x, y), (x, h)], fill=hexc("#6f9a4e"))
    d.rectangle([0, h - 9, w, h], fill=hexc("#7a9a50"))  # the near grass the survey sites stand on
    d.line([(0, h - 9), (w, h - 9)], fill=hexc("#8aac5c"))
    for x in range(0, w, 6):
        d.line([(x + 2, h - 6), (x + 2, h - 5)], fill=hexc("#5f8a44"))
    for x in (40, 104):  # signposts
        d.line([(x, h - 18), (x, h - 9)], fill=hexc("#6b4426"))
        d.rectangle([x - 4, h - 17, x + 4, h - 15], fill=hexc("#a8784a"))
    return img


def background_sailing(w=128, h=48):
    """A harbour: open sea to the horizon, far sails, and the quay your own boat leaves from (drawn at sunset; with day
    and night on, DayNight swaps the sky for the hour's)."""
    img = Image.new("RGBA", (w, h))
    d = _sky(img, ["#2a3a5a", "#4a4a6a", "#8a5a62", "#d08a5a"])
    d.rectangle([0, 22, w, h], fill=hexc("#2a5a80"))
    d.line([(0, 22), (w, 22)], fill=hexc("#4a80a8"))  # the horizon (the sky's light is DayNight's)
    for y, c in ((25, "#4a80a8"), (28, "#3f7298"), (32, "#376890"), (36, "#30608a")):
        for x in range((y * 5) % 11, w, 11):
            d.line([(x, y), (x + 3, y)], fill=hexc(c))
    for x in (18, 70, 104):  # far sails
        d.polygon([(x, 21), (x, 15), (x + 4, 21)], fill=hexc("#d8c8b8"))
        d.line([(x - 2, 21), (x + 5, 21)], fill=hexc("#3a2a22"))
    d.rectangle([0, h - 9, w, h], fill=hexc("#6a6058"))  # stone quay
    d.line([(0, h - 9), (w, h - 9)], fill=hexc("#8a8078"))
    for x in range(0, w, 10):
        d.line([(x, h - 8), (x, h - 5)], fill=hexc("#4a443e"))
        d.line([(x + 5, h - 4), (x + 5, h)], fill=hexc("#4a443e"))
    d.line([(0, h - 5), (w, h - 5)], fill=hexc("#4a443e"))
    for x in (10, 74):  # bollards and coiled rope
        d.rectangle([x, h - 13, x + 3, h - 9], fill=hexc("#2f2a28"))
        d.rectangle([x - 1, h - 14, x + 4, h - 13], fill=hexc("#3f3a36"))
        d.ellipse([x + 7, h - 12, x + 13, h - 9], outline=hexc("#c9b88a"))
    return img


def background_deck(sky, sea, rail, cap, plank, prop):
    """Aboard someone else's ship (Sailing's crew jobs): open sea over the rail, the deck underfoot.
    prop: what hangs on the rail every 64 px (ring, net, rope)."""
    def draw(w=128, h=48):
        img = Image.new("RGBA", (w, h))
        d = _sky(img, sky)
        d.rectangle([0, 20, w, 30], fill=hexc(sea[0]))
        d.line([(0, 20), (w, 20)], fill=hexc(sea[1]))  # horizon
        for y in (23, 26, 29):
            for x in range((y * 3) % 8, w, 8):
                d.line([(x, y), (x + 2, y)], fill=hexc(sea[2]))
        d.rectangle([0, 27, w, 29], fill=hexc(cap))  # rail cap
        d.line([(0, 30), (w, 30)], fill=OUTLINE)
        for x in range(0, w, 8):  # balusters
            d.rectangle([x + 1, 31, x + 3, 37], fill=hexc(rail))
            d.line([(x + 4, 31), (x + 4, 37)], fill=shade(hexc(rail), 0.6))
        d.rectangle([0, 37, w, 39], fill=shade(hexc(rail), 0.7))  # waterway
        d.rectangle([0, 39, w, h], fill=hexc(plank))  # deck planks
        for y in (42, 45):
            d.line([(0, y), (w, y)], fill=shade(hexc(plank), 0.75))
        for k, y in enumerate((39, 42, 45)):
            for x in range((k * 11) % 32, w, 32):
                d.line([(x, y + 1), (x, y + 2)], fill=shade(hexc(plank), 0.7))
        for x in (40, 104):
            if prop == "ring":  # life ring
                d.ellipse([x - 4, 28, x + 4, 36], fill=hexc("#e8e4dc"), outline=OUTLINE)
                d.ellipse([x - 2, 30, x + 2, 34], fill=hexc(rail))
                for px, py in ((x - 4, 32), (x + 3, 32), (x, 28), (x, 35)):
                    d.point((px, py), fill=hexc("#c2384a"))
            elif prop == "net":  # net hung over the rail to dry, a bucket below
                d.polygon([(x - 8, 28), (x + 8, 28), (x + 5, 37), (x - 5, 37)], fill=hexc("#7a6a4a"))
                for k in range(-6, 7, 3):
                    d.line([(x + k, 28), (x + k * 0.7, 37)], fill=hexc("#c9b88a"))
                d.rectangle([x + 10, 35, x + 15, 40], fill=hexc("#5a5e66"), outline=OUTLINE)
            else:  # rope coil and a barrel
                d.ellipse([x - 6, 36, x + 2, 40], outline=hexc("#c9b88a"))
                d.ellipse([x - 4, 37, x, 39], outline=hexc("#a8946a"))
                d.rectangle([x + 4, 31, x + 11, 40], fill=hexc("#8a5a32"), outline=OUTLINE)
                d.line([(x + 4, 34), (x + 11, 34)], fill=hexc("#5a5e66"))
                d.line([(x + 4, 37), (x + 11, 37)], fill=hexc("#5a5e66"))
        return img
    return draw


def background_voyage(kind):
    """Out on open water in your own skiff (Sailing's Skipper voyages), seamless left-right.
    kind: coastal (cliffs, a rock in the shallows), island (islets with palms), river (green banks, reeds)."""
    def draw(w=128, h=48):
        img = Image.new("RGBA", (w, h))
        sky = {"coastal": ["#3a5a8a", "#5a7aa8", "#8aa8c8", "#c8d8e0"], "island": ["#2a7ab0", "#4a9ac8", "#7ab8d8", "#bfe0e8"],
               "river": ["#4a6a9a", "#6a8ab8", "#9ab8d0", "#d0dcd8"]}[kind]
        d = _sky(img, sky)
        sea, light, deep = {"coastal": ("#2f6a92", "#4a88b0", "#245a80"), "island": ("#2a9aa8", "#5ac0c8", "#1f8090"),
                            "river": ("#3a6a62", "#5a8a7a", "#2f5a52")}[kind]
        d.rectangle([0, 22, w, h], fill=hexc(sea))
        if kind == "coastal":
            for x in (4, 50, 92):
                d.polygon([(x, 22), (x + 6, 12), (x + 14, 10), (x + 22, 14), (x + 28, 22)], fill=hexc("#6a6a72"))
                d.polygon([(x + 14, 10), (x + 22, 14), (x + 28, 22), (x + 16, 22)], fill=hexc("#55555e"))
                d.line([(x + 6, 12), (x + 14, 10)], fill=hexc("#5f9a43"))
        elif kind == "island":
            for x in (8, 72):
                d.ellipse([x, 18, x + 26, 25], fill=hexc("#d9c38a"))
                d.ellipse([x + 4, 15, x + 22, 22], fill=hexc("#4f8a3a"))
                d.line([(x + 18, 20), (x + 20, 9)], fill=hexc("#7a5130"))
                for dx in (-4, 4, 0):
                    d.line([(x + 20, 9), (x + 20 + dx, 12)], fill=hexc("#4f8a3a"))
        else:
            d.rectangle([0, 16, w, 22], fill=hexc("#4f7a3a"))
            for x in range(-8, w, 16):
                d.ellipse([x, 10, x + 14, 20], fill=hexc("#3f6a32"))
            d.rectangle([0, 21, w, 22], fill=hexc("#8a7a5a"))
        for y, c in ((25, light), (29, light), (33, deep), (38, light), (43, deep)):
            for x in range((y * 7) % 16, w, 16):
                d.line([(x, y), (x + (3 if y < 35 else 5), y)], fill=hexc(c))
        if kind == "coastal":  # a rock in the shallows
            d.ellipse([100, 40, 114, 48], fill=hexc("#5a5550"))
            d.ellipse([103, 40, 110, 44], fill=hexc("#8a8580"))
        elif kind == "river":  # reeds at the near bank
            for x in (6, 30, 54, 100, 120):
                d.line([(x, 48), (x + 1, 38)], fill=hexc("#7a9a4a"))
                d.rectangle([x, 36, x + 1, 39], fill=hexc("#7a5130"))
        return img
    return draw


def background_open_sea(kind):
    """Out on the open sea in your ship (Sailing's Captain voyages), seamless left-right.
    kind: trade (a busy sea lane), isles (misty island peaks at dusk), edge (a storm at the edge of the map),
    firmament (past The Crack: a starry glass sky that comes down to the water, WorldEdge)."""
    def draw(w=128, h=48):
        img = Image.new("RGBA", (w, h))
        if kind == "trade":
            d = _sky(img, ["#3a6aa8", "#5a8ac0", "#8ab0d0", "#d8e4e8"])
            sea = ("#2a6390", "#4a88b0", "#1f5078")
            d.rectangle([0, 22, w, h], fill=hexc(sea[0]))
            for x in (14, 66, 100):  # other ships' sails
                d.polygon([(x, 21), (x, 14), (x + 5, 21)], fill=hexc("#d8d0c8"))
                d.line([(x - 2, 21), (x + 6, 21)], fill=hexc("#3a2a22"))
        elif kind == "isles":
            d = _sky(img, ["#4a5a8a", "#7a7aa8", "#b89ab8", "#e8c8c0"])
            sea = ("#2f8a98", "#5ab0b8", "#22707e")
            d.rectangle([0, 22, w, h], fill=hexc(sea[0]))
            for x, sz in ((6, 30), (60, 44), (104, 20)):
                d.polygon([(x, 22), (x + sz // 3, 12), (x + sz // 2, 9), (x + sz * 2 // 3, 13), (x + sz, 22)], fill=hexc("#6a7a9a"))
                d.polygon([(x + sz // 2, 9), (x + sz * 2 // 3, 13), (x + sz, 22), (x + sz // 2, 22)], fill=hexc("#5a6a8a"))
        elif kind == "firmament":
            d = _sky(img, ["#070b1c", "#0c1630", "#16244a", "#243a6a"])
            sea = ("#16324c", "#2c5c7c", "#0f2438")
            d.rectangle([0, 22, w, h], fill=hexc(sea[0]))
            for i in range(26):  # stars, painted on (nicely, to be fair)
                x, y = (i * 37 + 11) % w, (i * 13 + 3) % 19
                d.point([(x, y)], fill=hexc("#fff6d8" if i % 3 else "#9db4e8"))
            for x in range(0, w, 24):  # glass glints on the dome
                d.line([(x, 18), (x + 5, 13)], fill=hexc("#3e5c96"))
            d.line([(0, 21), (w, 21)], fill=hexc("#9fe0ff"))  # where the sea meets the sky
        else:
            d = _sky(img, ["#1a1e2a", "#252a38", "#30364a", "#3c4258"])
            sea = ("#1f3a52", "#3a5a78", "#152a3e")
            d.rectangle([0, 22, w, h], fill=hexc(sea[0]))
            for x in (-20, 24, 68, 108):
                d.ellipse([x, 2, x + 50, 14], fill=hexc("#3e3e4c"))
            d.line([(96, 10), (92, 15), (96, 15), (91, 21)], fill=hexc("#f3e27a"))
        for y, c in ((25, sea[1]), (29, sea[1]), (33, sea[2]), (38, sea[1]), (43, sea[2])):
            for x in range((y * 7) % 16, w, 16):
                d.line([(x, y), (x + (3 if y < 35 else 5), y)], fill=hexc(c))
        return img
    return draw


# Nodes whose scene isn't the skill's (WorkScene loads bg_<node> first): the crew jobs are aboard their ship, the
# Skipper voyages out on open water.
NODE_BACKGROUNDS = {
    **{n: (lambda: forge.background()) for n in SMELT_ORE},  # the same forge (it has no hearth to leave out)
    "crew_ferry": background_deck(["#5a8ac8", "#6a9ad0", "#8ab4dc", "#a8c8e4"], ["#2f6f9a", "#d8ecf4", "#4a8ab4"],
                                  "#e8e4dc", "#c2384a", "#c8a878", "ring"),
    "crew_fishing_boat": background_deck(["#5a6470", "#6a7480", "#7e8892", "#949ca4"], ["#3a5a6a", "#b8c4cc", "#5a7a8a"],
                                         "#7a6a5a", "#5a4a3a", "#9a8a72", "net"),
    "crew_merchant_ship": background_deck(["#2a3a5a", "#4a4a6a", "#8a5a62", "#d08a5a"], ["#2a5a80", "#a8c8d8", "#4a80a8"],
                                          "#6b4426", "#3e2a1a", "#a07a4e", "rope"),
    "sail_coastal_run": background_voyage("coastal"),
    "sail_island_hop": background_voyage("island"),
    "sail_river_trade": background_voyage("river"),
    "sail_chart_waters": background_voyage("coastal"),
    "sail_trade_route": background_open_sea("trade"),
    "sail_far_isles": background_open_sea("isles"),
    "sail_edge_of_map": background_open_sea("edge"),
    "sail_firmament": background_open_sea("firmament"),
    # Each tree stands in its own forest (tree_scenes.py; day and night: DayLight.SpecFor).
    **{tree: (lambda t=tree: tree_scenes.bar(t)) for tree in tree_scenes.TREE_IDS},
    # Each Foraging plant in its own place (forage_bars.py; day and night: DayLight.Plants).
    **{plant: (lambda p=plant: forage_bars.bar(p)) for plant in forage_bars.BARS},
    # Each rock's wall shows its ore in the stone around you (mine_walls.py).
    **{rock: (lambda r=rock: mine_walls.rock_wall(r, mine_walls.PULSE_LOW)) for rock in mine_walls.ROCK_WALLS},
}


# Sailing's bars: the skill's harbour and each voyage's own (DayLight.Seas lists their sky bands for day and night).
SEA_BARS = ["sailing"] + [n for n in NODE_BACKGROUNDS if n.startswith(("crew_", "sail_"))]


def check_sea_daylight(path):
    """DayLight.cs lists each Sailing bar's sky bands (so DayNight can swap them): fail the build if they drift."""
    with open(path) as f:
        lines = f.read().splitlines()
    for bar in SEA_BARS:
        img = (BACKGROUNDS[bar] if bar in BACKGROUNDS else NODE_BACKGROUNDS[bar])()
        line = next((ln for ln in lines if '{ "%s", Sea(' % bar in ln), None)
        if line is None:
            raise SystemExit("DayLight.cs has no Sea spec for %s (anim.py SEA_BARS)" % bar)
        for y in (0,):  # the lower bands may be hidden (clouds, the far shore)
            row = [img.getpixel((x, y))[:3] for x in range(img.width)]
            c = "#%02x%02x%02x" % max(set(row), key=row.count)
            if c not in line:
                raise SystemExit("DayLight.cs: %s's sky band %s is not in its Sea spec" % (bar, c))


# Bars whose windows alone follow the time of day: skill -> (draw(base, hour), base()).
BAR_LIGHT = {"inscription": (library.bar, background_inscription_base), "cooking": (pantry.bar, pantry.bar_base)}

BACKGROUNDS = {
    "woodcutting": background_woodcutting, "mining": background_mining, "fishing": background_fishing,
    "smithing": background_smithing, "cooking": background_cooking, "thieving": background_thieving,
    "crafting": background_crafting, "fletching": background_fletching, "inscription": background_inscription, "foraging": background_foraging,
    "sailing": background_sailing, "farming": background_farming, "cartography": background_cartography,
    "devotion": background_devotion, "herblore": background_herblore, "husbandry": background_husbandry, "arcana": lambda w=128, h=48: arcana.bar(w, h, _sky),
    "construction": background_construction,
}


# ---------------------------------------------------------------- output

def strip(frames):
    n = frames[0].height  # square frames: 48, or SW for a whole-boat clip
    s = Image.new("RGBA", (n * len(frames), n), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        s.alpha_composite(f, (i * n, 0))
    return s


def _save(name, frames):
    strip(frames).save(os.path.join(ANIM, name + ".png"))
    return name


def _verb_clips(verb, who):
    """A worker at a verb, per tool metal. Returns the clips written."""
    return [_save(worker_clip_name(who, name, metal), frames) for metal in AXE_METALS
            for name, frames in player_clips(who, metal, verb).items()]


def _skill_clips(skill, nodes):
    """A skill's targets, ships and backgrounds. Returns the clips written."""
    names = [_save("%s_%s" % (node_id, name), frames) for node_id in nodes for name, frames in target_clips(skill, node_id).items()]
    names += [_save(name, frames) for node_id in nodes if node_id in SHIPS for name, frames in ship_clips(node_id).items()]
    for node_id in nodes:
        poses = next((m for m in (barn_poses, arcana_poses) if node_id in m.NODES), None)
        if poses is not None:  # a sheet, not a strip: five stages of a job
            poses.job(node_id).save(os.path.join(ANIM, node_id + "_job.png"))
    if skill == "devotion":  # sheets too (art/rite_poses.py): each node's, the gods' answers, the offerings
        sheets = rite_poses.shared_sheets(item_small, lambda god: render(artgen.SUBJECTS["god_" + god][1], STYLES["pixel"]))
        sheets.update(("%s_%s" % (node_id, name), im) for node_id in nodes for name, im in rite_poses.node_sheets(node_id, item_small).items())
        for name, im in sheets.items():
            im.save(os.path.join(ANIM, name + ".png"))
    if skill == "herblore":
        names.append(_save("brew_rack", [brew_poses.rack()]))
    if skill == "cooking":
        names.append(_save("cook_burnt", cook_station.burnt(item_small("burnt_food", 32))))
    BACKGROUNDS[skill]().save(os.path.join(ANIM, "bg_%s.png" % skill))
    if skill in BAR_LIGHT:  # its window every half hour (WindowLight.cs cross-fades them)
        base = BAR_LIGHT[skill][1]()
        for i in range(library.FRAMES):
            BAR_LIGHT[skill][0](base, library.frame_hour(i)).save(os.path.join(ANIM, "bglight_%s_%02d.png" % (skill, i)))
    return names


def check_rest(verbs):
    """No resting tool sinks into the ground: its metal is what differs between two tool tiers."""
    for verb in verbs:
        a, b = (player_clips("player", metal, verb).get(verb + "_idle", []) for metal in ("bronze", "starsteel"))
        for one, two in zip(a, b):
            box = ImageChops.difference(one.convert("RGB"), two.convert("RGB")).getbbox()
            assert box is None or one.height != F or box[3] - 1 <= REST_FLOOR, "%s: the resting tool is in the ground (row %d)" % (verb, box[3] - 1)


def build():
    os.makedirs(ANIM, exist_ok=True)
    for old in os.listdir(ANIM):  # clips are all generated: clear renamed ones
        if old.endswith(".png"):
            os.remove(os.path.join(ANIM, old))
    verbs = sorted(set(v for skill, nodes in SCENE_NODES.items() for v in scene_verbs(skill, nodes)))  # skills share some
    check_rest(verbs)
    made = jobs.run([(_skill_clips, skill, nodes) for skill, nodes in SCENE_NODES.items()]
                    + [(_verb_clips, verb, who) for verb in verbs for who in LOOKS])
    names = [name for job in made for name in job]
    twice = sorted(set(x for x in names if names.count(x) > 1)) if len(set(names)) < len(names) else []
    assert not twice, "clips drawn by two jobs (the last to finish would win): %s" % twice
    n = len(names)
    tree_scenes.check_daylight(os.path.join(artgen.ART, "..", "..", "Scripts", "Game", "UI", "Scenes", "DayLight.cs"))
    check_sea_daylight(os.path.join(artgen.ART, "..", "..", "Scripts", "Game", "UI", "Scenes", "DayLight.cs"))
    forage_bars.check_daylight(os.path.join(artgen.ART, "..", "..", "Scripts", "Game", "UI", "Scenes", "DayLight.cs"))
    for node_id, fn in NODE_BACKGROUNDS.items():
        fn().save(os.path.join(ANIM, "bg_%s.png" % node_id))
        glow = mine_walls.rock_wall_glow(node_id)  # a pulsing wall's bright state (WorkScene fades it in and out)
        if glow is not None:
            glow.save(os.path.join(ANIM, "bgglow_%s.png" % node_id))
    for name, frames in foreman_clips().items():
        strip(frames).save(os.path.join(ANIM, name + ".png"))
        n += 1
    n += build_combat()
    for name, frames in look_clips().items():
        strip(frames).save(os.path.join(ANIM, name + ".png"))
        n += 1
    n += build_outfits()
    for area, fn in AREA_BACKGROUNDS.items():
        fn().save(os.path.join(ANIM, "bg_area_%s.png" % area))
    pen_strip.build()  # Husbandry's animals at large in their paddocks (Art/PenStrip, from their idle clips)
    print("built %d animation strips + %d backgrounds + %d area backdrops" % (n, len(BACKGROUNDS), len(AREA_BACKGROUNDS)))


def workers_preview(tree_id="tree_normal", out_name="workers_preview.png"):
    """WorkScene with 1-5 workers, laid out as WorkScene.PlaceLanes does (equal gaps, or equal overlaps when they
    don't fit; main 3x in front, helpers 2x and 14px back). Rows: a 1000px landscape strip, then 456px portrait."""
    bg = background_woodcutting()
    tree = tree_clips(tree_id)["idle"][0]
    helpers = [w for w in LOOKS if w != "player"]
    rows = []
    for workers, metal, w in ((1, None, 1000), (2, "bronze", 1000), (3, "iron", 1000), (4, "steel", 1000),
                              (5, "starsteel", 1000), (5, "duskite", 456)):
        h = 144
        img = Image.new("RGBA", (w, h))
        for x in range(0, w, bg.width * 3):
            img.alpha_composite(bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST), (x, 0))
        stage_l, stage_w = (12, w - 24) if w > 500 else (4, w - 8)
        widths = [(48 - TREE_OFFSET + 48) * (3 if i == 0 else 2) for i in range(workers)]
        spare = stage_w - sum(widths)
        fits = spare >= 0 or workers == 1
        gap = spare / (workers + 1) if fits else spare / (workers - 1)
        x, lefts = (gap if fits else 0), []
        for lw in widths:
            lefts.append(stage_l + int(x))
            x += lw + gap
        for i in range(workers):  # in lane order: each helper is drawn over the previous lane's target
            who = "player" if i == 0 else helpers[(i - 1) % len(helpers)]
            sc = 3 if i == 0 else 2
            lift = 0 if i == 0 else 14
            x = lefts[i]
            pose = player_clips(who, metal)["chop"][3 if i % 2 == 0 else 5]
            fr = 48 * sc
            y = h - fr - lift
            img.alpha_composite(pose.resize((fr, fr), Image.NEAREST), (x, y))
            img.alpha_composite(tree.resize((fr, fr), Image.NEAREST), (x + (48 - TREE_OFFSET) * sc, y))
        rows.append(img)
    sheet = Image.new("RGBA", (max(r.width for r in rows), sum(r.height + 6 for r in rows)), (18, 16, 14, 255))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + 6
    path = os.path.join(artgen.OUT, out_name)
    sheet.save(path)
    print(path)


def preview(tree_id="tree_normal", action_s=3.0, fps=12, actions=6, scale=3):
    """GIF of the scene as WorkScene.cs plays it: wind-up, impact + chips, a fall every 5th log, regrow."""
    os.makedirs(artgen.OUT, exist_ok=True)
    clips = tree_clips(tree_id)
    player = player_clips()["chop"]
    bg = background_woodcutting()
    logs_icon = render(artgen.SUBJECTS["log_normal"][1], STYLES["pixel"]).resize((12, 12), Image.NEAREST)

    width = 112
    frames, dt = [], 1.0 / fps
    t, done = 0.0, 0
    tree_clip, tree_t, after = "idle", 0.0, None
    impact_t = -1.0
    popups = []
    total = action_s * actions
    while t < total:
        progress = (t % action_s) / action_s
        if int(t / action_s) > done:
            done += 1
            impact_t = t
            popups.append(t)
            if done % 5 == 0:
                tree_clip, tree_t = "deplete", 0.0
            elif tree_clip == "idle":
                tree_clip, tree_t = "hit", 0.0

        # Player frame from progress (same mapping as WorkScene.cs).
        since = t - impact_t
        if 0 <= since < 0.10:
            pf = 5
        elif 0 <= since < 0.22:
            pf = 6
        else:
            pf = 0 if progress < 0.2 else 1 if progress < 0.4 else 2 if progress < 0.6 else 3 if progress < 0.88 else 4

        # Tree clip playback (fps per clip as in WorkScene.cs).
        rates = {"idle": 3, "hit": 14, "deplete": 12, "empty": 1, "respawn": 8}
        seq = clips[tree_clip]
        idx = int(tree_t * rates[tree_clip])
        if tree_clip == "idle":
            idx %= len(seq)
        elif idx >= len(seq) or (tree_clip == "empty" and tree_t > 0.5):
            nxt = {"hit": "idle", "deplete": "empty", "empty": "respawn", "respawn": "idle"}[tree_clip]
            tree_clip, tree_t, idx = nxt, 0.0, 0
            seq = clips[tree_clip]
        tf = seq[min(idx, len(seq) - 1)]

        f = Image.new("RGBA", (width, 48))
        for x in range(0, width, bg.width):
            f.alpha_composite(bg, (x, 0))
        f.alpha_composite(player[pf], (14, 0))
        f.alpha_composite(tf, (14 + TREE_OFFSET, 0))
        for p0 in popups:
            age = t - p0
            if 0 <= age < 0.9:
                y = int(18 - age * 14)
                f.alpha_composite(logs_icon, (62, y))
                ImageDraw.Draw(f).text((75, y), "+1", fill=hexc("#f3cd75"))
        frames.append(f.resize((width * scale, 48 * scale), Image.NEAREST))
        t += dt
        tree_t += dt

    path = os.path.join(artgen.OUT, "chop_preview.gif")
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0, disposal=2)
    sheet = Image.new("RGBA", (F * 8 * 2, F * 6 * 2), hexc("#12100e"))
    rows = [clips["idle"], clips["hit"], clips["deplete"], clips["empty"] + clips["respawn"], player_clips()["chop"], player_clips()["chop_idle"]]
    for r, row in enumerate(rows):
        for i, fr in enumerate(row):
            sheet.alpha_composite(fr.resize((F * 2, F * 2), Image.NEAREST), (i * F * 2, r * F * 2))
    sheet.save(os.path.join(artgen.OUT, "chop_frames.png"))
    print(path)


def scenes_preview(out_name="scenes_preview.png", scale=3):
    """Each skill's scene at the moment of impact and mid-wind-up, as WorkScene.cs lays it out (one lane)."""
    rows = []
    for skill, nodes in SCENE_NODES.items():
        verb = SKILL_VERB[skill]
        bg = BACKGROUNDS[skill]()
        poses = player_clips("player", "iron", verb)[verb]
        targets = target_clips(skill, nodes[0])
        w = 128 * 2
        img = Image.new("RGBA", (w, 48))
        img.alpha_composite(bg, (0, 0))
        img.alpha_composite(bg, (128, 0))
        for k, (pf, tf) in enumerate(((3, targets["idle"][0]), (5, targets["hit"][1]))):
            x = 8 + k * 128
            img.alpha_composite(poses[pf], (x, 0))
            img.alpha_composite(tf, (x + TREE_OFFSET, 0))
        rows.append(img.resize((w * scale, 48 * scale), Image.NEAREST))
    sheet = Image.new("RGBA", (rows[0].width, sum(r.height + 6 for r in rows)), (18, 16, 14, 255))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + 6
    path = os.path.join(artgen.OUT, out_name)
    sheet.save(path)
    print(path)


def areas_preview(out_name="areas_preview.png", scale=3):
    """Each combat area's backdrop with you and its first monster, as CombatScene.cs lays it out."""
    first = {"training_yard": "straw_dummy", "town_outskirts": "chicken", "forest_road": "bandit", "old_barrow": "skeleton",
             "troll_hills": "troll", "wyvern_crags": "wyvern", "deep_quarry": "stone_golem", "hollow_marsh": "wraith",
             "frostreach": "frost_giant", "drakes_spire": "elder_drake",
             "astral_rift": "rift_stalker"}
    player = Image.open(os.path.join(artgen.ART, "Characters", "player.png")).convert("RGBA")
    rows = []
    for area, fn in AREA_BACKGROUNDS.items():
        bg = fn()
        img = Image.new("RGBA", (256, 48))
        img.alpha_composite(bg, (0, 0))
        img.alpha_composite(bg, (128, 0))
        img.alpha_composite(player, (36, 10))
        img.alpha_composite(Image.open(os.path.join(artgen.ART, "Monsters", first[area] + ".png")).convert("RGBA"), (188, 10))
        rows.append(img.resize((256 * scale, 48 * scale), Image.NEAREST))
    sheet = Image.new("RGBA", (rows[0].width, sum(r.height + 6 for r in rows)), (18, 16, 14, 255))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + 6
    path = os.path.join(artgen.OUT, out_name)
    sheet.save(path)
    print(path)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        preview()
    elif len(sys.argv) > 1 and sys.argv[1] == "combat":
        combat_preview()
    elif len(sys.argv) > 1 and sys.argv[1] == "gear":
        gear_preview(*(("fight_gear_%s.png" % sys.argv[2], 4, sys.argv[2]) if len(sys.argv) > 2 else ()))
    elif len(sys.argv) > 1 and sys.argv[1] == "areas":
        areas_preview()
    elif len(sys.argv) > 1 and sys.argv[1] == "scenes":
        scenes_preview()
    elif len(sys.argv) > 1 and sys.argv[1] == "workers":
        workers_preview()
    else:
        build()
