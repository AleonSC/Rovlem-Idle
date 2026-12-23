"""Mockup: whole kits, now (the game's own layers) and new, as the 12 fight frames CombatScene plays."""
import kit
import leather
import plate
import robes
import weapons
from kit import F, SKIN, Image, anim, hexc, layer, mix, over, palette, stamp
from art.crafting import TOTEM_WOOD
from art.gear import GEAR_METALS
from art.inscription import GLYPHS
from art.ranged_magic import STAFF_GEMS
from art.style_armour import LEATHER, ROBES

METALS = ["copper", "bronze", "iron", "steel", "titanium", "duskite", "starsteel", "starforged", "aurorite", "astralite"]
BOWS = ["crude", "normal", "oak", "willow", "willow", "maple", "maple", "yew", "ironwood", "astral"]
STAVES = ["crude", "normal", "oak", "willow", "willow", "maple", "maple", "yew", "ironwood", "astral"]
BARE = anim.fighter_layers()


def flat(hexa, f=1.0):
    return (hexc(hexa), f)


def pal_plate(m):
    return palette(GEAR_METALS[m], plate.OWN[m])


def _trimmed(mod, t, base, trim, own=None):
    tr = hexc(trim)
    o = {"D": tr, "d": mix(tr, (20, 14, 30, 255), 0.35), "x": (0, 0, 0, 0), "h": getattr(mod, "HAIR", {}).get(t, "#5a4632")}
    o.update(mod.OWN[t])
    return palette(base, o)


def pal_leather(t):
    return _trimmed(leather, t, *LEATHER[t])


def pal_robe(t):
    return _trimmed(robes, t, ROBES[t][0], GLYPHS[ROBES[t][1]])


def gloves(style, t):
    """The worn body armour's gauntlets, gloves or cuffs."""
    if style == "plate":
        if t == "copper":
            return flat("#8a5a32"), flat("#8a5a32", 0.6)
        p = pal_plate(t)
        rim = {"steel": "G", "bronze": "G", "starsteel": "G", "starforged": "G", "aurorite": "G", "astralite": "A", "duskite": "4"}.get(t, "3")
        return (p["2"], 1.0), (p[rim], 1.0)
    if style == "leather":
        p = pal_leather(t)
        return (mix(p["2"], (255, 248, 226, 255), 0.14), 1.0), (p["D"], 1.0)
    p = pal_robe(t)
    return (hexc("#201830"), 1.0) if t == "void" else SKIN[0], (p["D"], 1.0)


def open_hem(img, pal):
    """A robe top's outline under its hem is cloth, not ink, so top and skirt read as one robe."""
    px = img.load()
    for x in range(F):
        for y in range(37, 42):
            if px[x, y] == (26, 18, 12, 255) and px[x, y - 1][3] == 255 and px[x, y - 1] != (26, 18, 12, 255):
                px[x, y] = pal["4"]
    return img


def body_layers(style, t):
    mod, pal = {"plate": (plate, pal_plate), "leather": (leather, pal_leather), "robes": (robes, pal_robe)}[style]
    p = pal(t)

    def at(dy):
        torso = layer(stamp(mod.BODY[t], p, dy=dy))
        return over(layer(stamp(mod.LEGS[t], p)), open_hem(torso, p) if style == "robes" else torso, layer(stamp(mod.HEAD[t], p, dy=dy)))
    return at


def ground():
    """The soft shadow the feet stand in (today's gets the outline too and turns into a black bar)."""
    img = Image.new("RGBA", (F, F))
    px = img.load()
    for x in range(F):
        for y in range(40, F):
            d = ((x - 15) / 10.5) ** 2 + ((y - 45.5) / 2.2) ** 2
            if d < 1:
                px[x, y] = (0, 0, 0, int(120 * (1 - d) ** 0.5))
    return img


def frames(style, tier, weapon=None, held=True):
    """The 12 fight frames of a full set of this tier with its weapon (and shield)."""
    at, gl = body_layers(style, tier), gloves(style, tier)
    if style == "plate":
        w = weapons.SWORD[weapon or tier]
        wp = palette(GEAR_METALS[weapon or tier], w[2])
        sh = weapons.SHIELD[tier]
        sp = palette(GEAR_METALS[tier], sh[1])

        def arm(i, dy):
            return over(kit.shield(sh, sp, i, dy), kit.melee(w, wp, gl, i, dy))
    elif style == "leather":
        w = weapons.BOW[weapon]
        wp = palette(wood(weapon), w[2])

        def arm(i, dy):
            return kit.bow(w, wp, gl, i, dy, weapons.STRING.get(weapon, "#e8e0c8"))
    else:
        w = weapons.STAFF[weapon]
        wp = palette(wood(weapon), staff_own(weapon, w[1]))

        def arm(i, dy):
            return kit.staff(w, wp, gl, i, dy)

    def pose(i, dy=0):
        return over(at(dy), arm(i, dy) if held else Image.new("RGBA", (F, F)))
    out = [over(ground(), pose(i)) for i in range(7)] + [over(ground(), pose(7, 0)), over(ground(), pose(8, 1))]
    return out + [over(ground(), f) for f in kit.hurt(pose(9))]


def wood(w):
    return {"crude": "#9a7a4a", "astral": "#3a4070"}.get(w) or TOTEM_WOOD[w]


def staff_own(w, own):
    gem = hexc({"crude": "#9aa0a6", "astral": "#fff0c4"}.get(w) or STAFF_GEMS[w])
    o = {"q": gem, "o": mix(gem, (255, 255, 255, 255), 0.55), "Q": mix(gem, (30, 16, 50, 255), 0.35)}
    if w == "elderwood":
        o["z"] = mix(gem, (255, 255, 255, 255), 0.4)
    o.update(own)
    return o


def now(style, tier, weapon=None):
    if style == "plate":
        k = (weapon or tier + "_sword", tier + "_helmet", tier + "_platebody", tier + "_platelegs", tier + "_shield")
    elif style == "leather":
        k = ("crude_bow" if weapon == "crude" else "bow_" + weapon, tier + "_coif", tier + "_body", tier + "_chaps")
    else:
        k = ("crude_staff" if weapon == "crude" else "staff_" + weapon, tier + "_hat", tier + "_robe_top", tier + "_robe_bottom")
    return anim.fight_kit(k)


STYLES = {"plate": [(m, None) for m in METALS], "leather": list(zip(LEATHER, BOWS)), "robes": list(zip(ROBES, STAVES))}
