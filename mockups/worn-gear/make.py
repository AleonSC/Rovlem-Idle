"""Builds this mockup's pictures: python3 mockups/worn-gear/make.py (needs the game's art code, Pillow, numpy)."""
import os
import sys

import extras as X
import icons
import kit
import leather
import plate
import robes
import weapons
from kit import F, HERE, Image, anim, hexc, layer, mix, over, palette, stamp
from sets import (GEAR_METALS, LEATHER, METALS, ROBES, STYLES, frames, gloves, ground, now, pal_leather, pal_plate, pal_robe, staff_own, wood)
from art.core import ImageDraw, font
from art.outfits import OUTFITS

BG, INK, GOLD, DIM = (58, 62, 74, 255), (18, 16, 14, 255), hexc("#f3cd75"), hexc("#a8977e")
ART = os.path.join(kit.ROOT, "Assets", "Resources", "Art")
NAMES = {"leather": "Leather", "studded": "Studded", "hardleather": "Hard Leather", "bogleather": "Bogleather", "trollhide": "Troll Hide", "scaleleather": "Scaleleather",
         "wyvernhide": "Wyvern Hide", "frostfur": "Frostfur", "drakehide": "Drakehide", "rifthide": "Rifthide"}
LEVELS = [1, 10, 20, 30, 40, 50, 60, 70, 80, 90]
PAL = {"plate": pal_plate, "leather": pal_leather, "robes": pal_robe}


def text(d, xy, s, size, col=GOLD, bold=True, mid=False):
    f = font(size, bold)
    if mid:
        xy = (xy[0] - d.textlength(s, font=f) / 2, xy[1])
    d.text(xy, s, font=f, fill=col)


def save(img, name):
    img.convert("RGB").save(os.path.join(HERE, name), optimize=True)
    print(name, img.size)


def pairs(title, cells, name, cols=5, sc=5, crop=(0, 0, 37, 48)):
    """cells: (label, today's sprite, new sprite), each a pair side by side."""
    cw, ch = (crop[2] - crop[0]) * sc, (crop[3] - crop[1]) * sc
    pw, ph = cw * 2 + 14, ch + 62
    rows = -(-len(cells) // cols)
    W = Image.new("RGBA", (cols * pw + 14, 56 + rows * ph), INK)
    d = ImageDraw.Draw(W)
    text(d, (W.width / 2, 12), title, 26, mid=True)
    for i, (label, a, b) in enumerate(cells):
        x, y = 14 + (i % cols) * pw, 56 + (i // cols) * ph
        d.rectangle([x, y + 28, x + cw * 2 - 1, y + 28 + ch - 1], fill=BG)
        d.line([x + cw, y + 28, x + cw, y + 28 + ch - 1], fill=INK, width=2)
        for k, (img, cap) in enumerate(((a, "today"), (b, "new"))):
            if img is not None:
                s = img.crop(crop).resize((cw, ch), Image.NEAREST)
                W.alpha_composite(s, (x + k * cw, y + 28))
            text(d, (x + k * cw + 6, y + 32), cap, 13, hexc("#c9b99c") if k == 0 else GOLD, False)
        text(d, (x, y + 2), label, 18, hexc("#efe3cc"))
    save(W, name)


def style_sheet(style, title, name):
    cells = []
    for lv, (t, w) in zip(LEVELS, STYLES[style]):
        label = "%s  %d" % (NAMES.get(t, t.capitalize()), lv)
        cells.append((label, now(style, t, w)[7], frames(style, t, w)[7]))
    pairs(title, cells, name)


# ---- rare drops, stealth gear, skilling outfits

def P(e):
    return palette(e[0], e[2])


def extra(e, dy=0):
    return layer(stamp(e[1], P(e), dy=dy))


def part(style, t, which):
    mod = {"plate": plate, "leather": leather, "robes": robes}[style]
    return layer(stamp(getattr(mod, which)[t], PAL[style](t)))


def shield(k):
    e = X.SHIELD[k]
    return kit.shield((e[1],), palette(e[0], e[2]), 7)


def weapon(k, g, i=7):
    e = X.WEAPON[k]
    return kit.melee((e[1], e[2]), palette(e[0], e[3]), g, i)


def rare():
    ice = ((hexc("#a9d8f0"), 1.0), (hexc("#f4fcff"), 1.0))
    kits = [
        ("Bone Helmet, Troll Club", ("troll_club", "bone_helmet", "iron_platebody", "iron_platelegs", "wyvern_shield"),
         lambda: (part("plate", "iron", "LEGS"), part("plate", "iron", "BODY"), extra(X.HEAD["bone_helmet"]), shield("wyvern_shield"), weapon("troll_club", gloves("plate", "iron")))),
        ("Golem Helm, Scythe", ("reapers_scythe", "golem_helm", "titanium_platebody", "titanium_platelegs", "lamplighter_lantern"),
         lambda: (part("plate", "titanium", "LEGS"), part("plate", "titanium", "BODY"), extra(X.HEAD["golem_helm"]), shield("lamplighter_lantern"), weapon("reapers_scythe", gloves("plate", "titanium")))),
        ("Frostplate, Wraith Blade", ("wraith_blade", "starsteel_helmet", "frostplate", "starsteel_platelegs", "starward_aegis"),
         lambda: (part("plate", "starsteel", "LEGS"), extra(X.BODY["frostplate"]), part("plate", "starsteel", "HEAD"), shield("starward_aegis"), weapon("wraith_blade", ice))),
        ("Wyvern Shield, Drakefang", ("drakefang", "duskite_helmet", "duskite_platebody", "duskite_platelegs", "wyvern_shield"),
         lambda: (part("plate", "duskite", "LEGS"), part("plate", "duskite", "BODY"), part("plate", "duskite", "HEAD"), shield("wyvern_shield"), weapon("drakefang", gloves("plate", "duskite")))),
    ]
    cells = [(label, anim.fight_kit(k)[7], over(ground(), *new())) for label, k, new in kits]
    eel = ((hexc("#2f6a5e"), 1.0), (hexc("#1f4a42"), 1.0))
    cells.append(("Thieving's stealth gear", anim.fight_kit(())[7],
                  over(ground(), extra(X.CAPE["midnight_cloak"]), extra(X.LEGS["padded_breeches"]), extra(X.BOOTS["felt_slippers"]), extra(X.BODY["shadowweave_vest"]),
                       extra(X.HEAD["masquerade_mask"]), shield("shuttered_lantern"), weapon("cutpurse_knife", eel))))
    pairs("Rare drops and stealth gear", cells, "4-rare-and-stealth.png", crop=(0, 0, 40, 48))


def outfit(skill, i):
    col, trim, hat = OUTFITS[skill]
    tr = hexc(trim)
    p = palette(col, {"D": tr, "d": mix(tr, (20, 14, 30, 255), 0.4), "h": X.HAIRS[i % 6]})
    glove = ((hexc(col), 1.0), (hexc("#e0b040"), 1.0))
    return over(ground(), layer(stamp(X.TROUSERS, p)), layer(stamp(X.APRON if hat == "apron" else X.TUNIC, p)), layer(stamp(X.HATS[hat], p)),
                layer(kit.fist((22, 31), (0, 1), glove, spread=True)))


def outfits_sheet():
    sc, crop, cols = 5, (0, 4, 32, 48), 9
    cw, ch = (crop[2] - crop[0]) * sc, (crop[3] - crop[1]) * sc
    W = Image.new("RGBA", (cols * (cw + 10) + 10, 56 + 2 * (ch + 34)), INK)
    d = ImageDraw.Draw(W)
    text(d, (W.width / 2, 12), "Skilling outfits and gloves, seen on you (today: never drawn)", 26, mid=True)
    for i, s in enumerate(OUTFITS):
        x, y = 10 + (i % cols) * (cw + 10), 56 + (i // cols) * (ch + 34)
        d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=BG)
        W.alpha_composite(outfit(s, i).crop(crop).resize((cw, ch), Image.NEAREST), (x, y))
        text(d, (x + cw / 2, y + ch + 4), s.capitalize(), 16, hexc("#efe3cc"), mid=True)
    save(W, "5-skilling-outfits.png")


# ---- icons

def helm_icon(style, t):
    if style == "robes":
        hide = "sSEhKx" + ("Ww" if t in ("sage", "archmage") else "")
        y0, rows = robes.HEAD[t]
        if t == "scholar":  # the hat without the spectacles
            rows = "\n".join(rows.strip("\n").split("\n")[:9] + ["GgG", "gGg", "g.g"])
        return icons.piece((y0, rows), pal_robe(t), "", hide)
    if style == "leather":
        return icons.piece(leather.HEAD[t], pal_leather(t), "I")
    return icons.piece(plate.HEAD[t], pal_plate(t), "I", "sSEk" if t == "copper" else "sSE")


def shield_icon(m):
    return icons.held(weapons.SHIELD[m][0], palette(GEAR_METALS[m], weapons.SHIELD[m][1]))


def sword_icon(m):
    return icons.weapon(weapons.SWORD[m][0], palette(GEAR_METALS[m], weapons.SWORD[m][2]), min(2.0, 38 / len(weapons.SWORD[m][0])))


def staff_icon(w):
    return icons.weapon(weapons.STAFF[w][0] + weapons.pole(10), palette(wood(w), staff_own(w, weapons.STAFF[w][1])), 1.5)


def bow_icon(w):
    return icons.weapon(weapons.BOW[w][0], palette(wood(w), weapons.BOW[w][2]), 1.45, weapons.STRING.get(w, "#e8e0c8"))


def item(i):
    return Image.open(os.path.join(ART, "Items", i + ".png")).convert("RGBA")


def icon_rows():
    woods = list(weapons.BOW)
    wid = lambda kind, w: "crude_" + kind if w == "crude" else kind + "_" + w
    F3 = icons.FRONT
    bodies = [k for k in F3]
    ids = {("plate", "body"): "_platebody", ("plate", "legs"): "_platelegs", ("leather", "body"): "_body", ("leather", "legs"): "_chaps", ("robes", "body"): "_robe_top", ("robes", "legs"): "_robe_bottom"}
    return [
        ("Helmets", [item(m + "_helmet") for m in METALS], [helm_icon("plate", m) for m in METALS]),
        ("Shields", [item(m + "_shield") for m in METALS], [shield_icon(m) for m in METALS]),
        ("Swords", [item(m + "_sword") for m in METALS], [sword_icon(m) for m in METALS]),
        ("Coifs", [item(t + "_coif") for t in LEATHER], [helm_icon("leather", t) for t in LEATHER]),
        ("Hats", [item(t + "_hat") for t in ROBES], [helm_icon("robes", t) for t in ROBES]),
        ("Bows", [item(wid("bow", w)) for w in woods], [bow_icon(w) for w in woods]),
        ("Staves", [item(wid("staff", w)) for w in woods], [staff_icon(w) for w in woods]),
        ("Bodies, legs", [item(k[1] + ids[k[0], k[2]]) for k in bodies], [icons.front(k, PAL[k[0]](k[1])) for k in bodies]),
    ]


def icons_sheet():
    sc, step, left = 2, 74, 150
    rows = icon_rows()
    W = Image.new("RGBA", (left + step * 10 + 14, 56 + len(rows) * 172), INK)
    d = ImageDraw.Draw(W)
    text(d, (W.width / 2, 12), "Item icons, from the same shapes", 26, mid=True)
    for j, (label, a, b) in enumerate(rows):
        y = 56 + j * 172
        text(d, (12, y + 58), label, 18, hexc("#efe3cc"))
        for k, (line, cap) in enumerate(((a, "today"), (b, "new"))):
            yy = y + k * 80
            d.rectangle([left, yy, left + step * 10 - 1, yy + 77], fill=BG)
            text(d, (left - 50, yy + 4), cap, 13, DIM if k == 0 else GOLD, False)
            for i, im in enumerate(line):
                W.alpha_composite(im.resize((32 * sc, 32 * sc), Image.NEAREST), (left + i * step + 5, yy + 7))
    save(W, "6-icons.png")


# ---- the fight, today against new

CYCLE = [0] * 3 + [1] * 3 + [2] * 3 + [3] * 4 + [4] * 2 + [5] * 2 + [6] * 3 + [0] * 4
BOUTS = [("plate", "steel", None, "forest_road", "bandit"), ("leather", "drakehide", "yew", "wyvern_crags", "wyvern"), ("robes", "astral", "astral", "astral_rift", "rift_stalker")]


def fight_gif():
    vw, sc = 216, 2
    cw, ch = vw * sc, 144
    out = []
    data = []
    for style, t, w, area, mon in BOUTS:
        sheet = Image.open(os.path.join(ART, "BackdropFx", "living_combat_bar_%s.png" % area)).convert("RGB")
        data.append((style, now(style, t, w), frames(style, t, w), sheet, anim.monster_clips(mon)))
    seq = CYCLE + CYCLE[:-4] + [9, 10, 11, 0]
    for f in range(48):
        W = Image.new("RGBA", (cw * 2 + 6, 30 + 3 * (ch + 6)), INK)
        d = ImageDraw.Draw(W)
        text(d, (cw / 2, 4), "TODAY", 18, DIM, mid=True)
        text(d, (cw * 1.5 + 6, 4), "NEW", 18, mid=True)
        i, c = seq[f], f % 24
        for j, (style, old, new, sheet, mon) in enumerate(data):
            cols = sheet.width // 576
            x0, y0 = (f % cols) * 576 + 150, (f // cols) * 72
            bg = sheet.crop((x0, y0, x0 + vw, y0 + 72)).resize((cw, ch), Image.NEAREST).convert("RGBA")
            lunge = {13: 40, 14: 110, 15: 150, 16: 150, 17: 90, 18: 40, 19: 10}.get(c, 0) if style == "plate" else 0
            for k, fr in enumerate((old, new)):
                v = bg.copy()
                hit = c in (15, 16, 17)
                m = mon["hit"][min(c - 15, 2)] if hit else mon["idle"][(f // 6) % 2]
                v.alpha_composite(m.resize((144, 144), Image.NEAREST), (cw - 150, 0))
                v.alpha_composite(fr[i].resize((144, 144), Image.NEAREST), (10 + lunge, 0))
                if style != "plate" and c in (13, 14):
                    x, y = (190 if c == 13 else 250), 84
                    vd = ImageDraw.Draw(v)
                    if style == "leather":
                        vd.rectangle([x, y, x + 30, y + 2], fill=hexc("#c9a36b"))
                        vd.polygon([(x + 30, y - 4), (x + 40, y + 1), (x + 30, y + 6)], fill=hexc("#d0d4da"))
                    else:
                        for r, a in ((15, 70), (10, 140), (6, 255)):
                            o = Image.new("RGBA", v.size)
                            ImageDraw.Draw(o).ellipse([x - r, y - r, x + r, y + r], fill=hexc("#fff0c4", a))
                            v.alpha_composite(o)
                W.paste(v.crop((0, 0, cw, ch)), (k * (cw + 6), 30 + j * (ch + 6)))
        out.append(W.convert("RGB"))
    pal = Image.new("RGB", (out[0].width, out[0].height * 3))
    for n, q in enumerate((0, 15, 40)):
        pal.paste(out[q], (0, n * out[0].height))
    pal = pal.quantize(200, method=Image.MEDIANCUT)
    fr = [o.quantize(palette=pal, dither=Image.Dither.NONE) for o in out]
    p = os.path.join(HERE, "7-fight.gif")
    fr[0].save(p, save_all=True, append_images=fr[1:], duration=83, loop=0, optimize=True)
    print("7-fight.gif", out[0].size, os.path.getsize(p) // 1024, "KB")


if __name__ == "__main__":
    todo = sys.argv[1:]
    for name, fn in (("plate", lambda: style_sheet("plate", "Plate: ten metals, ten sets", "1-plate.png")),
                     ("leather", lambda: style_sheet("leather", "Leather: each hide shows its beast", "2-leather.png")),
                     ("robes", lambda: style_sheet("robes", "Robes: every school its own hat", "3-robes.png")),
                     ("rare", rare), ("outfits", outfits_sheet), ("icons", icons_sheet), ("fight", fight_gif)):
        if not todo or name in todo:
            fn()
