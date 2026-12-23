"""Mockup: every living light scene next to what shows there with the setting off, from the game's own art, by day.
Run: python3 mockups/living-light-on-off/make.py   (Pillow, numpy). Draws the loops and stills to out/media, then the page
(out/index.html from page.html, its pictures in out/packs) and the contact sheets beside this file. `make.py page` and
`make.py sheets` redo only that from what is drawn."""

import base64
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ART = os.path.join(ROOT, "Assets", "Resources", "Art")
OUT = os.path.join(HERE, "out")
MEDIA = os.path.join(OUT, "media")
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))

BG = (0x12, 0x10, 0x0E)  # palette.uss --bg: what every backdrop is faded over
FPS = 12
QUALITY = 38


# ------------------------------------------------------------------ the game's art

def art(path):
    return Image.open(os.path.join(ART, path + ".png")).convert("RGBA")


def has(path):
    return os.path.exists(os.path.join(ART, path))


def spec(sid):
    """Art/BackdropFx/<sid>.txt as rows of words (BackdropFx.cs)."""
    with open(os.path.join(ART, "BackdropFx", sid + ".txt")) as f:
        return [l.split() for l in f if l.strip() and not l.startswith("#")]


def grid(img, n, cols):
    w, h = img.width // cols, img.height // -(-n // cols)
    return [img.crop((i % cols * w, i // cols * h, i % cols * w + w, i // cols * h + h)) for i in range(n)]


def tint(img, rgb):
    r, g, b, a = img.split()
    return Image.merge("RGBA", [c.point(lambda v, k=k: int(v * k)) for c, k in zip((r, g, b), rgb)] + [a])


def put(img, sprite, x, y):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer.paste(sprite, (int(round(x)), int(round(y))))
    img.alpha_composite(layer)


def flat(img):
    b = Image.new("RGBA", img.size, BG + (255,))
    b.alpha_composite(img)
    return b.convert("RGB")


def loops(sid, n=None):
    """A spec's loops put together: n frames (default: the loop's own length), and their fps."""
    rows = spec(sid)
    size = next(((int(r[1]), int(r[2]) if len(r) > 2 else 150) for r in rows if r[0] == "scene"), (432, 150))
    ls = [(int(r[2]), int(r[3]), grid(art("BackdropFx/" + r[1]), int(r[5]), int(r[6])), float(r[4])) for r in rows if r[0] == "loop"]
    out = []
    for i in range(n or len(ls[0][2])):
        im = Image.new("RGBA", size, (0, 0, 0, 0))
        for x, y, fr, _ in ls:
            put(im, fr[i % len(fr)], x, y)
        out.append(im)
    return out, ls[0][3]


def day_glow(img, k):
    """SkillPanel.LightWater by day: light from above, fading out over the scene's upper 70% (DayNight.TopFade)."""
    h = img.height
    a = np.clip(1 - np.arange(h) / (h * .7), 0, 1) * .16 * k
    layer = np.zeros((h, img.width, 4), np.uint8)
    layer[..., :3] = (255, 246, 200)
    layer[..., 3] = (a * 255)[:, None]
    out = img.copy()
    out.alpha_composite(Image.fromarray(layer, "RGBA"))
    out.putalpha(img.getchannel("A"))
    return out


def cat_clip(folder, clip):
    """RoomCat: a clip's frames with their feet's place."""
    with open(os.path.join(ART, folder, "cat.txt")) as f:
        rows = [l.split() for l in f if not l.startswith("#")]
    w, h, ax, ay, n, cols = map(int, next(r for r in rows if r[0] == "sheet")[1:])
    first, count = next((int(r[2]), int(r[3])) for r in rows if r[:2] == ["clip", clip])
    return grid(art(folder + "/cat"), n, cols)[first:first + count], w, ax, ay


def with_cat(frames, folder, clip, at, light=(1, 1, 1), every=3):
    """The room's cat asleep in its bed, facing left (mirrored), over each frame."""
    cs, w, ax, ay = cat_clip(folder, clip)
    out = []
    for i, f in enumerate(frames):
        f = f.copy()
        c = tint(cs[i // every % len(cs)], light).transpose(Image.FLIP_LEFT_RIGHT)
        put(f, c, at[0] - (w - ax), at[1] - ay)
        out.append(f)
    return out


DAY_BARN = (0xE5 / 255, 0xD3 / 255, 0xBD / 255)  # the daytint line's day colour


# ------------------------------------------------------------------ with the setting off

def off_plain(path, glow=0.0):
    im = art(path)
    return [day_glow(im, glow) if glow else im], 1


def off_window(skill):
    """The noon window frame over the still (WindowLight)."""
    im = art("Backdrops/" + skill)
    im.alpha_composite(art("BackdropLight/%s_24" % skill))
    return im


def off_crafting():
    return with_cat([off_window("crafting")] * 48, "Workshop", "sleep", (338, 128)), FPS


def off_mining():
    base, tw = art("Backdrops/mining"), grid(art("BackdropFx/twinkle"), 14, 14)
    marks = [r for r in spec("mining") if r[0] == "twinkle"]
    out = []
    for i in range(96):  # each twinkles once in 8 s
        im = base.copy()
        for k, r in enumerate(marks):
            f = i - k * 96 // len(marks)
            if 0 <= f < 14:
                c = tuple(int(r[3][j:j + 2], 16) / 255 for j in (1, 3, 5))
                put(im, tint(tw[f], c), int(r[1]) - 2, int(r[2]) - 2)
        out.append(im)
    return out, FPS


def off_husbandry():
    base, (ls, fps) = off_window("husbandry"), loops("husbandry")
    cat = grid(art("BackdropFx/barn_cat"), 30, 30)
    out = []
    for i, l in enumerate(ls):
        im = base.copy()
        im.alpha_composite(tint(l, DAY_BARN))
        put(im, tint(cat[8 + i // 3 % 4], DAY_BARN), 372 - 16, 62 - 28)
        out.append(im)
    return out, fps


def lava_cut(img):
    """864 wide; the page slides it so the lift is under the first furnace (SkillPanel.AlignLavaShaft): centred here."""
    return img.crop((216, 0, 648, 150))


def off_smithing():
    base, (ls, fps) = art("Backdrops/smithing"), loops("smithing")
    e = next(r for r in spec("smithing") if r[0] == "embers")
    n, x0, x1, y0, y1 = map(int, e[1:6])
    rnd = np.random.RandomState(4)
    sparks = [(rnd.uniform(x0, x1), rnd.uniform(0, 1), rnd.uniform(30, 66), rnd.uniform(0, 6.3), e[6 + k % (len(e) - 6)]) for k in range(n)]
    out = []
    for i, l in enumerate(ls):
        im = base.copy()
        im.alpha_composite(l)
        for x, ph, rise, sway, c in sparks:
            u = (i / len(ls) + ph) % 1
            col = tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)) + (int(255 * math.sin(math.pi * u)),)
            put(im, Image.new("RGBA", (1, 1), col), x + 2 * math.sin(sway + u * 12.56), y0 - 3 - rise * u)
        out.append(lava_cut(im))
    return out, fps


def off_inscription():
    base = off_window("inscription")
    books = [(int(r[1]), grid(art("BackdropFx/flybook_" + r[2]), 4, 4)) for r in spec("inscription") if r[0] == "book"]
    out, n = [], 192  # 24 s at 8 fps: each book crosses once at its 20 px a second
    for i in range(n):
        im = base.copy()
        for k, (y, fr) in enumerate(books[:3]):
            t = (i / n + k / 3) % 1 * 24
            put(im, fr[i % 4], -24 + 20 * t, y + round(math.sin(t / 1.6 * 2 * math.pi) * 3) - 12)
        out.append(im)
    return out, 8


def off_farming():
    from art import farm_backdrop as fb
    lay, out = fb.layers(), []
    for i in range(48):  # 8 s at 6 fps
        now = dict(lay)
        now["sail_00"] = lay["sail_%02d" % (i % 12)]
        now["wheat_00"] = lay["wheat_%02d" % (i * 32 // 48)]
        now["scarecrow_00"] = lay["scarecrow_%02d" % (i * 12 // 48)]
        out.append(fb.still("day", True, now))
    return out, 6


def off_devotion(god):
    base = art("Backdrops/devotion" + ("" if god == "none" else "_" + god))
    if god == "none":
        return [base], 1
    lit, out = art("BackdropGlow/devotion_" + god), []
    for i in range(38):  # StatueGlowPeriod 3.2 s
        k = .5 - .5 * math.cos(i / 38 * 2 * math.pi)
        g = lit.copy()
        g.putalpha(g.getchannel("A").point(lambda v: int(v * k)))
        im = base.copy()
        im.alpha_composite(g)
        out.append(im)
    return out, FPS


def sail(scene, on):
    """Sailing as SailingBackdrop puts it together by day (voyage.picture, with everything moving)."""
    from art import sail_places, voyage as v
    from art.sail_vessels import CX, VH, VW, WL
    kind, moored = sail_places.P[scene]["boat"], scene == "moored"
    own = scene + "_" if scene in v.own_light() else ""
    sky, n = v.sky("day", scene == "edge", True), 32
    if on:
        seas = loops("sailing_living_%s_day" % scene)[0]
    else:
        still, cr, seas = art("Voyage/sea_%s_day" % scene), art("Voyage/crests"), []
        for i in range(n):  # the drawn swell scrolls; two copies cross-faded so the loop closes
            im = still.copy()
            for shift, k in ((i * 2, 1 - i / n), (i * 2 - 64, i / n)):
                c = ImageChops.offset(cr, -shift, 0)
                c.putalpha(c.getchannel("A").point(lambda a, k=k: int(a * k)))
                im.alpha_composite(c)
            seas.append(im)
    hull, mir = art("Voyage/vessel_%s_%sday" % (kind, own)), art("Voyage/mirror_%s_%sday" % (kind, own))
    wake = grid(art("Voyage/wake_" + kind), 24, 8)
    lamp = art("Voyage/lights_" + kind)
    lamp.putalpha(lamp.getchannel("A").point(lambda a: int(a * (.75 if own else 0))))
    row, x, y0 = (0,) + v.MOORED if moored else (3,) + v.SEA
    out = []
    for i in range(n):
        im = sky.copy()
        im.alpha_composite(seas[i])
        y = y0 + (0 if moored else round(2 * math.sin(i / n * 2 * math.pi)))
        f, m = i // 2 % 8, i // 2 % 16
        my = (0 if row < 2 else 2) + m // 8
        ref = mir.crop((m % 8 * VW, my * v.MIRROR_H, m % 8 * VW + VW, (my + 1) * v.MIRROR_H)).crop((0, 0, VW, 150 - y - 1))
        put(im, ref, x - CX, y + 1)
        if not moored:
            put(im, wake[i * 24 // n], x - v.WAKE_X, y - v.WAKE_Y)
        put(im, hull.crop((f * VW, row * VH, f * VW + VW, (row + 1) * VH)), x - CX, y - WL)
        put(im, lamp, x - CX, y - WL)
        if moored:
            im.alpha_composite(art("Voyage/pier_day"))
            put(im, art("Voyage/cat_%d" % (i // 16)), *sail_places.CAT)
        im.alpha_composite(art("Voyage/vignette"))
        out.append(im)
    return out, 8


def off_fight(area):
    """The still strip: a 128x48 tile at 3x, against the loop's 576x72 at 2x."""
    t = art("Anim/bg_area_" + area).resize((384, 144), Image.NEAREST)
    im = Image.new("RGBA", (1152, 144))
    for x in range(3):
        im.paste(t, (x * 384, 0))
    return [im], 1


def off_hall(tall):
    """The Reaper's Hall: a plain page, with a still of the counter over the card (ReaperHallPanel.PlaceWide, PlaceTall)."""
    pic = art("Ui/hall_counter" + ("_tall" if tall else ""))
    im = Image.new("RGBA", (160, 287) if tall else (650, 290), BG + (255,))
    x, top = (0, 149) if tall else (504, 31)  # upright it starts under his hood (TallHood), wide under the page's head
    ImageDraw.Draw(im).rectangle([max(0, x - 1), top - 1, min(im.width - 1, x + pic.width), pic.height], outline=(0xD9, 0xAD, 0x55, 255))
    im.paste(pic.crop((1 if tall else 0, top, pic.width - (1 if tall else 0), pic.height)), (x + (1 if tall else 0), top))
    return [im], 1


# ------------------------------------------------------------------ the list

JOBS = [("farmstead", "npc_farmer", "Farmstead"), ("docks", "npc_fisherman", "Docks"), ("guardhouse", "npc_guard", "Guardhouse"),
        ("market", "npc_merchant", "Market"), ("warehouses", "npc_courier", "Warehouses"), ("estate", "npc_noble", "Noble estate"),
        ("bank", "npc_banker", "Bank"), ("barracks", "npc_knight", "Barracks"), ("tower", "npc_archmage", "Wizard tower"),
        ("palace", "npc_treasurer", "Palace"), ("cove", "breakin_smugglers_stash", "Smugglers' cave"), ("lair", "heist_dragons_hoard", "Dragon's lair")]
TREES = ["normal:Normal Tree", "birch:Birch Tree", "oak:Oak Tree", "royal_oak:Royal Oak", "willow:Willow Tree", "silverbark:Silverbark Tree",
         "maple:Maple Tree", "yew:Yew Tree", "driftwood_cove:Driftwood Cove", "old_growth_yew:Old-Growth Yew", "ironwood:Ironwood Tree", "elderwood:Elderwood Tree"]
PLANTS = ["flax_patch:Flax Patch", "henhouse:Henhouse", "berry_bush:Berry Bush", "cotton_bush:Cotton Bush", "nesting_hedge:Nesting Hedge", "wild_hive:Wild Hive",
          "mushroom_ring:Mushroom Ring", "flax_field:Flax Field", "sunfruit_bush:Sunfruit Bush", "cliffside_nests:Cliffside Nests",
          "marsh_herb_beds:Marsh Herb Beds", "glowcap_hollow:Glowcap Hollow", "silverbark_thicket:Silverbark Thicket", "starbloom_glade:Starbloom Glade"]
SEAS = ["moored:Harbour", "ferry:Harbour Ferry", "fishing:Fishing Boat", "merchant:Merchant Ship", "coastal:Coastal Run", "chart:Chart the Waters",
        "island:Island Hop", "river:River Trade", "trade:Trade Route", "isles:Far Isles", "edge:Edge of the Map", "firmament:The Firmament"]
GODS = ["none:No patron", "solenne:Solenne", "aurel:Aurel", "meridane:Meridane", "varkhul:Varkhul", "pellwick:Pellwick", "korrath:Korrath", "morvaine:Morvaine"]
AREAS = ["training_yard:Training Yard", "town_outskirts:Lemrov Outskirts", "forest_road:Forest Road", "old_barrow:Old Barrow", "troll_hills:Troll Hills",
         "troll_cave:Troll Cave", "wyvern_crags:Wyvern Crags", "deep_quarry:Deep Quarry", "hollow_marsh:Hollow Marsh", "frostreach:Frostreach",
         "drakes_spire:Drake's Spire", "astral_rift:Astral Rift"]
STAGES = [1, 10, 20, 35, 50, 65, 80, 99]  # Home.BuildStages


def rows():
    """(section, name, wide, tall): wide and tall are (on job, its strength %, off job or None, its strength %)."""
    out = []

    def two(ids):
        return [s.split(":") for s in ids]

    def add(sec, name, on, off, tall_on=None, tall_off=None, s=(45, 20), ts=(45, 20)):
        out.append((sec, name, (on, s[0], off, s[1]), (tall_on, ts[0], tall_off, ts[1]) if tall_on else None))

    def tall(skill, variant=""):
        return ("loops", "%s_living%s_portrait" % (skill, variant)), ("off_plain", "BackdropsPortrait/" + skill)

    def quest(sec, skill, nid, name):
        add(sec, name + " (quest)", ("loops", "%s_living_quest_%s" % (skill, nid)), ("off_plain", "QuestBackdrops/quest_" + nid), s=(45, 45))
    add("Woodcutting", "No tree picked", ("loops", "woodcutting_living"), ("off_plain", "Backdrops/woodcutting", 1), *tall("woodcutting"))
    for i, n in two(TREES):
        add("Woodcutting", n, ("glow", "woodcutting_living_tree_" + i, .5), ("off_plain", "TreeBackdrops/tree_" + i, .5), s=(45, 45))
    add("Fishing", "Open water", ("glow", "fishing_living", 1), ("off_plain", "Underwater/empty", 1), *tall("fishing"))
    for i, n in two(["coast:Coast", "lake:Lake", "river:River", "spot_anglerfish:Abyssal Trench", "spot_leviathan_pool:Leviathan's Pool"]):
        add("Fishing", n, ("glow", "fishing_living_" + i, 1), ("off_plain", "Underwater/" + i, 1))
    add("Foraging", "No plant picked", ("loops", "foraging_living"), ("off_plain", "Backdrops/foraging", 1), *tall("foraging"))
    for i, n in two(PLANTS):
        add("Foraging", n, ("glow", "foraging_living_" + i, .5), ("off_plain", "ForageBackdrops/" + i, .5), s=(45, 45))
    quest("Foraging", "foraging", "follow_feathers", "Follow the Feathers")
    quest("Foraging", "foraging", "wade_reeds", "Wade the Hollow Reeds")
    add("Mining", "Mining", ("loops", "mining_living"), ("off_mining",), *tall("mining"))
    quest("Mining", "mining", "mine_starstone", "Dig up Fallen Starstone")
    add("Farming", "Farming", ("loops", "farming_living_day"), ("off_farming",), *tall("farming", "_day"), s=(45, 28))
    add("Husbandry", "Husbandry", ("on_husbandry",), ("off_husbandry",), *tall("husbandry", "_day"))
    add("Thieving", "No job picked", ("loops", "thieving_living"), ("off_plain", "Backdrops/thieving"), *tall("thieving"))
    for _, job, n in JOBS:
        add("Thieving", n, ("loops", "thieving_living_" + job), ("off_plain", "Backdrops/thieving"))
    quest("Thieving", "thieving", "stake_out", "Stake out the Coop")
    quest("Thieving", "thieving", "slip_past", "Slip past the Lightkeepers")
    for i, n in two(SEAS):
        add("Sailing", n, ("sail", i, True), ("sail", i, False), ("loops", "sailing_%s_living_day_portrait" % i), ("off_plain", "BackdropsPortrait/sailing"),
            s=(45, 45), ts=(20, 20))
    add("Smithing", "Smithing", ("on_smithing",), ("off_smithing",), *tall("smithing"))
    add("Fletching", "Fletching", ("loops", "fletching_living"), ("off_plain", "Backdrops/fletching"), *tall("fletching"))
    add("Cooking", "Cooking", ("loops", "cooking_living_day"), ("off_window1", "cooking"), *tall("cooking", "_day"))
    add("Crafting", "Crafting", ("on_crafting",), ("off_crafting",), *tall("crafting", "_day"))
    add("Herblore", "Not brewing", ("loops", "herblore_living"), ("off_plain", "Backdrops/herblore"), *tall("herblore"))
    add("Herblore", "Brewing", ("loops", "herblore_living_brew"), ("off_plain", "Backdrops/herblore"), *tall("herblore", "_brew"))
    for k, lv in enumerate(STAGES):
        add("Construction", "Level %d" % lv, ("loops", "construction_living_s%d" % k), ("off_plain", "Backdrops/construction"), *tall("construction", "_s%d" % k))
    add("Inscription", "Inscription", ("loops", "inscription_living_day"), ("off_inscription",), *tall("inscription", "_day"))
    add("Arcana", "Arcana", ("loops", "arcana_living"), ("off_plain", "Backdrops/arcana"), *tall("arcana"))
    for i, n in two(GODS):
        add("Devotion", n, ("loops", "devotion_living_" + i), ("off_devotion", i), *tall("devotion", "_" + i))
    for i, n in two(AREAS):
        add("Combat page", n, ("loops", "combat_living_" + i), ("off_plain", "CombatBackdrops/" + i), ("loops", "combat_living_%s_portrait" % i),
            ("off_plain", "CombatBackdrops/%s_tall" % i), s=(45, 45), ts=(45, 45))
    for i, n in two(AREAS):
        add("Fight scene", n, ("loops", "combat_bar_" + i), ("off_fight", i), s=(100, 100))
    for i, n, hour, s in (("questing", "Questing", "", 45), ("daily", "Daily tasks", "_day", 100), ("bank", "Bank", "_day", 100), ("shop", "Shop", "_day", 100),
                          ("reaperhall", "Reaper's Hall", "", 100), ("trading", "Trading Post", "_day", 60)):
        hall = i == "reaperhall"
        add("Pages", n, ("loops", "%s_living%s" % (i, hour)), ("off_hall", False) if hall else None, ("loops", "%s_living%s_portrait" % (i, hour)),
            ("off_hall", True) if hall else None, s=(s, 100), ts=(s, 100))
    return out


def glow(sid, k):
    fr, fps = loops(sid)
    return [day_glow(f, k) for f in fr], fps


def on_husbandry():
    fr, fps = loops("husbandry_living_day")
    return with_cat(fr, "Barn", "doze", (381, 62), DAY_BARN, 2), fps


def on_crafting():
    fr, fps = loops("crafting_living_day")
    return with_cat(fr, "Workshop", "sleep", (338, 128)), fps


def on_smithing():
    fr, fps = loops("smithing_living")
    return [lava_cut(f) for f in fr], fps


def off_window1(skill):
    return [off_window(skill)], 1


def key(job):
    return "-".join(str(p).replace("/", "_") for p in job).lower().replace("true", "on").replace("false", "off").replace(".", "")


def make(job):
    """Draws a job to out/media (a loop or a still) and its first frame to out/first (for the sheets)."""
    frames, fps = globals()[job[0]](*job[1:])
    frames = [flat(f) for f in frames]
    os.makedirs(MEDIA, exist_ok=True)
    os.makedirs(os.path.join(OUT, "first"), exist_ok=True)
    frames[len(frames) // 3].save(os.path.join(OUT, "first", key(job) + ".png"))
    path = os.path.join(MEDIA, key(job) + ".webp")
    if len(frames) == 1:
        frames[0].save(path, "WEBP", lossless=True, method=6)
    else:
        frames[0].save(path, "WEBP", save_all=True, append_images=frames[1:], duration=round(1000 / fps), loop=0, quality=QUALITY, method=5)


# ------------------------------------------------------------------ the sheets and the page

def shown(job, strength):
    """A job's frame as strong as the game shows it."""
    im = Image.open(os.path.join(OUT, "first", key(job) + ".png")).convert("RGB")
    return Image.blend(Image.new("RGB", im.size, BG), im, strength / 100)


def font(size):
    return ImageFont.load_default(size)


def sheet(path, items, cols, cell):
    """Pairs, living light on the left and off on the right, at the game's strength."""
    w, h, gap, cap, head = cell[0], cell[1], 6, 22, 40
    pw = 2 * w + gap
    n = -(-len(items) // cols)
    im = Image.new("RGB", (cols * (pw + 28) + 28, head + n * (h + cap + 14) + 10), (28, 24, 21))
    d = ImageDraw.Draw(im)
    for c in range(cols):
        x = 28 + c * (pw + 28)
        d.text((x, 12), "Living light", fill=(243, 205, 117), font=font(17))
        d.text((x + w + gap, 12), "Setting off", fill=(168, 151, 126), font=font(17))
    for i, (sec, name, (on, s, off, os_)) in enumerate(items):
        x, y = 28 + i // n * (pw + 28), head + i % n * (h + cap + 14)
        d.text((x, y), sec if sec == name else "%s: %s" % (sec, name), fill=(239, 227, 204), font=font(14))
        for k, (job, st) in enumerate(((on, s), (off, os_))):
            box = (x + k * (w + gap), y + cap)
            tile = Image.new("RGB", (w, h), BG)
            if job:
                a = shown(job, st)
                f = min(w / a.width, h / a.height)
                a = a.resize((round(a.width * f), round(a.height * f)), Image.LANCZOS)
                tile.paste(a, ((w - a.width) // 2, (h - a.height) // 2))
            else:
                ImageDraw.Draw(tile).text((w / 2, h / 2), "Plain page", fill=(168, 151, 126), font=font(14), anchor="mm")
            im.paste(tile, box)
    im.save(os.path.join(HERE, path))


def sheets(rs):
    groups = [("1-gathering.png", ("Woodcutting", "Fishing", "Foraging", "Mining", "Farming", "Husbandry")), ("2-thieving-sailing.png", ("Thieving", "Sailing")),
              ("3-crafts.png", ("Smithing", "Fletching", "Cooking", "Crafting", "Herblore", "Construction", "Inscription", "Arcana", "Devotion")),
              ("4-combat-page.png", ("Combat page",)), ("5-fight-scene.png", ("Fight scene",)), ("6-pages.png", ("Pages",))]
    for path, secs in groups:
        items = [(a, b, w) for a, b, w, _ in rs if a in secs]
        sheet(path, items, 2 if len(items) > 12 else 1, {"Pages": (432, 193), "Fight scene": (576, 72)}.get(secs[0], (432, 150)))
    sheet("7-phones.png", [(a, b, t) for a, b, _, t in rs if t], 6, (144, 262))


PACK = {"pc": 5, "phone": 8}  # rows whose pictures travel in one file


def page(rs):
    """out/index.html and its packs: a JSON list of {name, webp (base64)} for a few rows each."""
    os.makedirs(os.path.join(OUT, "packs"), exist_ok=True)
    data, size = [{"section": r[0], "name": r[1]} for r in rs], {}
    for col, mode in ((2, "pc"), (3, "phone")):
        mine = [(d, r[col]) for d, r in zip(data, rs) if r[col]]
        for k in range(0, len(mine), PACK[mode]):
            name, keys = "%s%d" % (mode, k // PACK[mode]), []
            for d, (on, a, off, b) in mine[k:k + PACK[mode]]:
                d[mode] = [key(on), a, off and key(off), b, name]
                keys += [q for q in (key(on), off and key(off)) if q and q not in keys]
                size[key(on)] = Image.open(os.path.join(MEDIA, key(on) + ".webp")).size
            recs = []
            for q in keys:
                with open(os.path.join(MEDIA, q + ".webp"), "rb") as f:
                    recs.append(json.dumps({"name": q, "webp": base64.b64encode(f.read()).decode()}))
            with open(os.path.join(OUT, "packs", name + ".json"), "w") as f:
                f.write("[" + ",\n".join(recs) + "]")
    with open(os.path.join(HERE, "page.html")) as f:
        html = f.read()
    js = "const ROWS=[\n%s\n];\nconst SIZE=%s;" % (",\n".join(json.dumps(d) for d in data), json.dumps(size))
    with open(os.path.join(OUT, "index.html"), "w") as f:
        f.write(html.replace("/*DATA*/", js))


def main():
    rs, only = rows(), sys.argv[1:]
    if not only:
        jobs = sorted({j for r in rs for v in r[2:] if v for j in (v[0], v[2]) if j}, key=str)
        with ProcessPoolExecutor() as ex:
            list(ex.map(make, jobs))
    if only != ["sheets"]:
        page(rs)
    if only != ["page"]:
        sheets(rs)
    print(len(rs), "pairs,", sum(1 for r in rs if r[3]), "on phones")


if __name__ == "__main__":
    main()
