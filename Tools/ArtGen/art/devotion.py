"""Devotion: pyres, ash, the seven gods and their relics, the altar, censers, the skill icon and the pet."""

import math

from .core import hexc, shade
from .pets import _eye

# Pyre logs by tier (ContentDb.DevotionSkill): bark, cut-end colour. Same woods as the log items.
PYRE_WOODS = {"normal": ("#8a5a32", "#dcb47c"), "oak": ("#6e4a2a", "#c99a5c"), "willow": ("#7a7444", "#d6cc8a"),
              "maple": ("#7a4a2a", "#e0b070"), "yew": ("#5a3a28", "#c88a5a"), "ironwood": ("#4f5560", "#a8aeb8"),
              "elderwood": ("#4a3a5a", "#c8a8e0")}
# Flame colours: elderwood burns green (its description says so), the rest orange.
FLAME = ("#c2382a", "#ee6a2a", "#f6a33a", "#ffe27a")
GREEN_FLAME = ("#2a8a5a", "#4ac07a", "#9ae8a0", "#eaffd0")

# The gods (ContentDb.DevotionSkill), for their portraits.
GODS = ["solenne", "aurel", "meridane", "varkhul", "pellwick", "korrath", "morvaine"]
# Incense (ContentDb.IncenseRecipes): the head's colour, the dish's band colour. Ash is a cone, the rest are sticks.
INCENSE = {"incense_ash": ("#8a8682", "#6a6662"), "incense_sage": ("#8caa78", "#6e8c5a"), "incense_thyme": ("#6e9650", "#c8a03c"),
           "incense_lavender": ("#a082c8", "#8264aa"), "incense_moonleaf": ("#96bedc", "#5a78b4"), "incense_glowcap": ("#e68c3c", "#c85a28"),
           "incense_starbloom": ("#fae68c", "#dcb450")}
RELICS = ["relic_sun_disc", "relic_gilded_coin", "relic_drowned_crown", "relic_anvil_heart", "relic_loaded_die", "relic_red_standard", "relic_widow_veil"]


def _flame(c, cx, base, h, w, cols):
    for i, col in enumerate(cols):
        s = 1 - i * 0.22
        c.poly([(cx - w * s, base), (cx - w * s * 0.4, base - h * s * 0.7), (cx, base - h * s), (cx + w * s * 0.5, base - h * s * 0.6), (cx + w * s, base)], hexc(col))


def pyre(wood):
    """A square pyre of three log layers with flames rising from it."""
    bark, end = hexc(PYRE_WOODS[wood][0]), hexc(PYRE_WOODS[wood][1])
    cols = GREEN_FLAME if wood == "elderwood" else FLAME

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.96, (0, 0, 0, 70))  # ground shadow
        for y, x0, x1 in ((0.78, 0.12, 0.88), (0.68, 0.18, 0.82), (0.58, 0.26, 0.74)):
            c.rect(x0, y, x1, y + 0.09, shade(bark, 0.7))
            c.rect(x0, y, x1, y + 0.06, bark)
            c.circle(x0 + 0.03, y + 0.045, 0.04, end)  # cut ends
            c.circle(x1 - 0.03, y + 0.045, 0.04, end)
        _flame(c, 0.50, 0.60, 0.50, 0.24, cols)
    return draw


def ash():
    """A small grey heap of ash with a last ember in it."""
    grey = hexc("#8a8682")

    def draw(c):
        c.ellipse(0.14, 0.56, 0.86, 0.86, shade(grey, 0.7))
        c.poly([(0.18, 0.74), (0.36, 0.48), (0.52, 0.40), (0.68, 0.50), (0.84, 0.74)], grey)
        c.poly([(0.36, 0.52), (0.52, 0.42), (0.60, 0.48), (0.44, 0.58)], shade(grey, 1.3))
        for x, y in ((0.30, 0.66), (0.62, 0.62), (0.48, 0.72)):
            c.circle(x, y, 0.025, shade(grey, 0.55))
        c.circle(0.56, 0.56, 0.035, hexc("#ee6a2a"))
        c.circle(0.56, 0.56, 0.015, hexc("#ffe27a"))
    return draw


def god(god_id):
    """A god's portrait sigil (the Devotion panel and their popup)."""
    out = hexc("#140e0a")

    def draw(c):
        if god_id == "solenne":  # the sun with a calm face
            gold, deep = hexc("#f6c84a"), hexc("#b87a2a")
            for k in range(8):
                a = math.radians(k * 45)
                c.line([(0.5, 0.5), (0.5 + 0.44 * math.cos(a), 0.5 + 0.44 * math.sin(a))], gold, 0.07)
            c.circle(0.5, 0.5, 0.27, deep)
            c.circle(0.5, 0.5, 0.24, hexc("#fad866"))
            c.circle(0.41, 0.46, 0.03, out)
            c.circle(0.59, 0.46, 0.03, out)
            c.line([(0.42, 0.60), (0.58, 0.60)], deep, 0.04)
        elif god_id == "aurel":  # golden scales, coins weighing down the low pan
            gold, deep, coin = hexc("#e8b84a"), hexc("#9a6a1e"), hexc("#fad866")
            c.line([(0.50, 0.14), (0.50, 0.86)], deep, 0.07)  # post
            c.rect(0.30, 0.84, 0.70, 0.92, deep)  # foot
            c.line([(0.12, 0.30), (0.88, 0.22)], gold, 0.06)  # tilted beam
            c.circle(0.50, 0.14, 0.06, gold)
            c.line([(0.14, 0.30), (0.08, 0.56)], deep, 0.025)
            c.line([(0.14, 0.30), (0.30, 0.56)], deep, 0.025)
            c.line([(0.86, 0.22), (0.70, 0.44)], deep, 0.025)
            c.line([(0.86, 0.22), (0.92, 0.44)], deep, 0.025)
            c.poly([(0.04, 0.56), (0.34, 0.56), (0.28, 0.64), (0.10, 0.64)], gold)  # low pan
            c.poly([(0.66, 0.44), (0.96, 0.44), (0.90, 0.52), (0.72, 0.52)], gold)  # high pan
            c.circle(0.19, 0.48, 0.08, deep)
            c.circle(0.19, 0.47, 0.065, coin)
            c.circle(0.19, 0.47, 0.025, deep)
        elif god_id == "meridane":  # a coral crown over the waves
            sea, crown = hexc("#3f8fc8"), hexc("#5ac0d0")
            c.poly([(0.22, 0.52), (0.22, 0.20), (0.34, 0.34), (0.50, 0.12), (0.66, 0.34), (0.78, 0.20), (0.78, 0.52)], crown)
            c.rect(0.22, 0.46, 0.78, 0.54, shade(crown, 0.7))
            c.circle(0.50, 0.40, 0.05, hexc("#f06a8a"))
            for y in (0.66, 0.80, 0.94):
                for x in (0.04, 0.30, 0.56, 0.82):
                    c.line([(x, y), (x + 0.07, y - 0.06), (x + 0.14, y), (x + 0.21, y - 0.06)], sea, 0.05)
        elif god_id == "varkhul":  # an anvil with a flame on it
            iron = hexc("#7a7e88")
            c.poly([(0.08, 0.42), (0.80, 0.42), (0.92, 0.50), (0.66, 0.56), (0.66, 0.70), (0.78, 0.86), (0.22, 0.86), (0.34, 0.70), (0.34, 0.56), (0.18, 0.52)], iron)
            c.poly([(0.08, 0.42), (0.80, 0.42), (0.86, 0.46), (0.14, 0.46)], shade(iron, 1.35))
            _flame(c, 0.50, 0.42, 0.34, 0.14, FLAME)
        elif god_id == "pellwick":  # a grinning green mask with gold horns
            mask, gold = hexc("#7ac06a"), hexc("#e8c04a")
            c.poly([(0.20, 0.30), (0.06, 0.06), (0.32, 0.18)], gold)
            c.poly([(0.80, 0.30), (0.94, 0.06), (0.68, 0.18)], gold)
            c.ellipse(0.14, 0.14, 0.86, 0.90, mask)
            c.ellipse(0.26, 0.36, 0.42, 0.48, out)
            c.ellipse(0.58, 0.36, 0.74, 0.48, out)
            c.poly([(0.28, 0.62), (0.72, 0.62), (0.50, 0.78)], out)
            c.poly([(0.34, 0.63), (0.66, 0.63), (0.50, 0.70)], hexc("#f4f0e0"))
        elif god_id == "korrath":  # a red war banner and a sword
            pole, red = hexc("#8a6a42"), hexc("#c23a32")
            c.line([(0.20, 0.06), (0.20, 0.94)], pole, 0.06)
            c.poly([(0.23, 0.10), (0.84, 0.10), (0.70, 0.30), (0.84, 0.50), (0.23, 0.50)], red)
            c.poly([(0.23, 0.42), (0.84, 0.42), (0.84, 0.50), (0.23, 0.50)], shade(red, 0.7))
            c.line([(0.36, 0.94), (0.88, 0.42)], hexc("#d0d6de"), 0.06)
            c.line([(0.42, 0.74), (0.58, 0.90)], hexc("#c9a13a"), 0.06)
        else:  # morvaine: a veiled skull
            veil, bone = hexc("#4a3a5a"), hexc("#e6e0d0")
            c.poly([(0.10, 0.96), (0.24, 0.20), (0.50, 0.04), (0.76, 0.20), (0.90, 0.96)], veil)
            c.circle(0.50, 0.46, 0.20, bone)
            c.rect(0.38, 0.58, 0.62, 0.74, bone)
            c.circle(0.42, 0.44, 0.06, out)
            c.circle(0.58, 0.44, 0.06, out)
            for x in (0.43, 0.50, 0.57):
                c.line([(x, 0.64), (x, 0.74)], out, 0.02)
    return draw


def relic(relic_id):
    """The relics, one per god."""
    def draw(c):
        if relic_id == "relic_gilded_coin":  # a gold coin stamped with scales
            gold, deep = hexc("#f0c040"), hexc("#a8741e")
            c.circle(0.5, 0.52, 0.36, deep)
            c.circle(0.5, 0.50, 0.33, gold)
            c.rect(0.47, 0.30, 0.53, 0.68, deep)
            c.rect(0.30, 0.34, 0.70, 0.39, deep)
            c.rect(0.38, 0.66, 0.62, 0.71, deep)
            c.poly([(0.26, 0.40), (0.38, 0.40), (0.32, 0.54)], deep)
            c.poly([(0.62, 0.40), (0.74, 0.40), (0.68, 0.54)], deep)
            c.circle(0.36, 0.34, 0.05, hexc("#fff2b0"))
        elif relic_id == "relic_sun_disc":
            gold, deep = hexc("#f0c040"), hexc("#a8741e")
            c.circle(0.5, 0.5, 0.36, deep)
            c.circle(0.5, 0.48, 0.33, gold)
            c.circle(0.5, 0.48, 0.18, deep)
            c.circle(0.5, 0.48, 0.15, shade(gold, 1.15))
            c.circle(0.38, 0.34, 0.05, hexc("#fff2b0"))
        elif relic_id == "relic_drowned_crown":
            coral, pearl = hexc("#e0607a"), hexc("#f4f0f8")
            c.poly([(0.14, 0.70), (0.14, 0.30), (0.30, 0.46), (0.50, 0.20), (0.70, 0.46), (0.86, 0.30), (0.86, 0.70)], coral)
            c.rect(0.14, 0.62, 0.86, 0.76, shade(coral, 0.7))
            for x in (0.30, 0.50, 0.70):
                c.circle(x, 0.69, 0.04, pearl)
            c.circle(0.50, 0.84, 0.03, hexc("#5ac0d0"))  # a drip
        elif relic_id == "relic_anvil_heart":
            iron, glow = hexc("#5a5e66"), hexc("#ee6a2a")
            c.circle(0.38, 0.42, 0.18, iron)
            c.circle(0.62, 0.42, 0.18, iron)
            c.poly([(0.20, 0.48), (0.80, 0.48), (0.50, 0.86)], iron)
            c.line([(0.36, 0.40), (0.48, 0.54), (0.44, 0.66)], glow, 0.05)
            c.line([(0.48, 0.54), (0.62, 0.46)], glow, 0.05)
            c.circle(0.30, 0.34, 0.04, shade(iron, 1.6))
        elif relic_id == "relic_loaded_die":
            face, side, pip = hexc("#efe6d0"), hexc("#c8bca0"), hexc("#2a7a3a")
            c.poly([(0.20, 0.36), (0.52, 0.22), (0.82, 0.34), (0.50, 0.48)], face)
            c.poly([(0.20, 0.36), (0.50, 0.48), (0.50, 0.86), (0.20, 0.72)], side)
            c.poly([(0.50, 0.48), (0.82, 0.34), (0.82, 0.70), (0.50, 0.86)], shade(side, 0.85))
            c.circle(0.51, 0.35, 0.04, pip)
            for x, y in ((0.30, 0.50), (0.40, 0.66)):
                c.circle(x, y, 0.035, pip)
            for x, y in ((0.60, 0.52), (0.72, 0.48), (0.60, 0.70), (0.72, 0.64)):
                c.circle(x, y, 0.03, pip)
        elif relic_id == "relic_red_standard":
            pole, red = hexc("#8a6a42"), hexc("#c23a32")
            c.line([(0.24, 0.08), (0.24, 0.92)], pole, 0.06)
            c.circle(0.24, 0.08, 0.04, hexc("#e0b040"))
            c.poly([(0.27, 0.12), (0.82, 0.16), (0.74, 0.34), (0.82, 0.56), (0.27, 0.52)], red)
            c.poly([(0.60, 0.40), (0.70, 0.48), (0.66, 0.54)], shade(red, 0.6))  # a tear
        else:  # widow's veil
            lace, dark = hexc("#3a2e44"), hexc("#6a5a7a")
            c.poly([(0.18, 0.86), (0.30, 0.22), (0.50, 0.12), (0.70, 0.22), (0.82, 0.86)], lace)
            c.poly([(0.30, 0.86), (0.38, 0.40), (0.50, 0.32), (0.62, 0.40), (0.70, 0.86)], dark)  # the fold
            c.line([(0.18, 0.86), (0.82, 0.86)], hexc("#9a8aaa"), 0.03)  # lace hem
            c.circle(0.50, 0.24, 0.06, hexc("#a83a4a"))  # a dried rose pinned at the crown
            c.circle(0.50, 0.24, 0.03, hexc("#d05a6a"))
    return draw


def altar():
    """The Priest rank's workplace: a stone altar with a small fire and a cloth runner."""
    stone, cloth = hexc("#8a8682"), hexc("#b8475e")

    def draw(c):
        c.rect(0.16, 0.50, 0.84, 0.88, shade(stone, 0.75))
        c.rect(0.10, 0.42, 0.90, 0.52, stone)
        c.rect(0.10, 0.42, 0.90, 0.45, shade(stone, 1.25))
        c.rect(0.44, 0.45, 0.56, 0.80, cloth)
        c.poly([(0.44, 0.80), (0.56, 0.80), (0.50, 0.86)], cloth)
        for x in (0.24, 0.76):
            c.rect(x - 0.04, 0.56, x + 0.04, 0.84, shade(stone, 0.6))
        _flame(c, 0.50, 0.42, 0.30, 0.12, FLAME)
    return draw


def tool_censer(metal):
    """Devotion's tool tiers: a censer on a chain, smoking."""
    m = hexc(metal)

    def draw(c):
        c.line([(0.30, 0.06), (0.46, 0.44)], shade(m, 0.8), 0.03)  # chain
        c.circle(0.30, 0.06, 0.04, m)
        c.ellipse(0.32, 0.42, 0.72, 0.80, shade(m, 0.7))
        c.ellipse(0.32, 0.40, 0.72, 0.74, m)
        c.poly([(0.40, 0.44), (0.52, 0.30), (0.64, 0.44)], shade(m, 1.2))  # lid
        for x in (0.44, 0.52, 0.60):
            c.rect(x - 0.015, 0.52, x + 0.015, 0.60, (30, 22, 18, 255))  # vents
        for k, (x, y, r) in enumerate(((0.70, 0.30, 0.06), (0.78, 0.18, 0.07), (0.70, 0.08, 0.05))):
            c.circle(x, y, r, (200, 196, 190, 200 - k * 40))
    return draw


def icon_censer():
    """The Censer window's icon (Devotion scene, top right): a brass censer on three feet, embers glowing through its
    pierced dome, a curl of smoke rising from the finial."""
    brass, ember = hexc("#c9953a"), hexc("#ee6a2a")
    smoke = (214, 208, 200, 210)

    def draw(c):
        c.ellipse(0.20, 0.90, 0.80, 0.98, (0, 0, 0, 60))
        for x in (0.30, 0.70):
            c.poly([(x - 0.05, 0.94), (x + 0.05, 0.94), (x + 0.02, 0.80), (x - 0.02, 0.80)], shade(brass, 0.6))  # feet
        c.ellipse(0.18, 0.60, 0.82, 0.92, shade(brass, 0.7))  # the bowl
        c.ellipse(0.18, 0.60, 0.82, 0.86, brass)
        c.ellipse(0.26, 0.64, 0.46, 0.76, shade(brass, 1.35))  # shine
        c.rect(0.16, 0.58, 0.84, 0.64, shade(brass, 0.55))  # dark rim band
        c.poly([(0.24, 0.58), (0.30, 0.42), (0.40, 0.32), (0.60, 0.32), (0.70, 0.42), (0.76, 0.58)], shade(brass, 0.95))  # pierced dome
        c.poly([(0.30, 0.56), (0.34, 0.42), (0.42, 0.36), (0.48, 0.36), (0.42, 0.56)], shade(brass, 1.25))
        c.rect(0.28, 0.48, 0.72, 0.54, ember)  # a pierced band, embers glowing through
        for x in (0.36, 0.45, 0.55, 0.64):
            c.rect(x - 0.015, 0.48, x + 0.015, 0.54, shade(brass, 0.6))
        c.rect(0.46, 0.24, 0.54, 0.33, shade(brass, 0.8))  # finial
        c.circle(0.50, 0.22, 0.05, shade(brass, 1.3))
        for k, (x, y, r) in enumerate(((0.56, 0.14, 0.06), (0.62, 0.08, 0.055), (0.54, 0.02, 0.05))):
            c.circle(x, y, r, (smoke[0], smoke[1], smoke[2], smoke[3] - k * 45))  # smoke curl
    return draw


def icon_pyre():
    """Devotion's skill icon: a flame burning on a stone altar."""
    stone = hexc("#8a8682")

    def draw(c):
        c.rect(0.22, 0.70, 0.78, 0.94, shade(stone, 0.75))
        c.rect(0.14, 0.62, 0.86, 0.72, stone)
        c.rect(0.14, 0.62, 0.86, 0.65, shade(stone, 1.3))
        _flame(c, 0.50, 0.62, 0.58, 0.26, FLAME)
    return draw


def pet_ember():
    """Cinder the Ember Sprite: a little flame with eyes and stubby arms."""
    def draw(c):
        c.ellipse(0.24, 0.84, 0.76, 0.96, (0, 0, 0, 60))
        _flame(c, 0.50, 0.90, 0.80, 0.30, FLAME)
        c.circle(0.50, 0.68, 0.17, hexc("#ffcf5a"))
        _eye(c, 0.44, 0.64)
        _eye(c, 0.57, 0.64)
        c.line([(0.32, 0.70), (0.22, 0.62)], hexc("#ee6a2a"), 0.05)
        c.line([(0.68, 0.70), (0.78, 0.62)], hexc("#ee6a2a"), 0.05)
        for x, y in ((0.20, 0.30), (0.82, 0.22), (0.70, 0.08)):
            c.rect(x - 0.02, y - 0.02, x + 0.02, y + 0.02, hexc("#ffe27a"))  # sparks
    return draw


def incense(item_id):
    """Incense: a clay dish holding a smouldering ash cone or three coloured sticks, smoke curling up."""
    head, band = (hexc(v) for v in INCENSE[item_id])
    clay = hexc("#9a6040")
    smoke = (210, 206, 200, 190)

    def draw(c):
        c.ellipse(0.20, 0.88, 0.80, 0.98, (0, 0, 0, 60))
        c.poly([(0.24, 0.74), (0.76, 0.74), (0.68, 0.94), (0.32, 0.94)], clay)  # the dish
        c.rect(0.24, 0.72, 0.76, 0.76, shade(clay, 1.3))
        c.rect(0.30, 0.82, 0.70, 0.86, band)
        if item_id == "incense_ash":
            c.poly([(0.34, 0.74), (0.50, 0.40), (0.66, 0.74)], head)  # a pressed cone
            c.poly([(0.42, 0.62), (0.50, 0.44), (0.54, 0.56)], shade(head, 1.3))
            c.circle(0.50, 0.42, 0.03, hexc("#ee6a2a"))
            tips = [(0.50, 0.40)]
        else:
            tips = []
            for x, top in ((0.38, 0.40), (0.50, 0.30), (0.62, 0.42)):
                c.line([(x, top + 0.14), (x, 0.74)], hexc("#6e4a2a"), 0.025)  # reed
                c.rect(x - 0.035, top, x + 0.035, top + 0.18, head)  # the coated stick
                c.rect(x - 0.035, top, x - 0.01, top + 0.18, shade(head, 1.25))
                c.circle(x, top, 0.025, hexc("#f6a33a"))  # lit tip
                tips.append((x, top))
        for k, (x, y) in enumerate(tips):  # smoke
            for j in range(3):
                c.circle(x + (0.04 if (j + k) % 2 else -0.04), y - 0.08 - j * 0.09, 0.03, (smoke[0], smoke[1], smoke[2], smoke[3] - j * 50))
    return draw
