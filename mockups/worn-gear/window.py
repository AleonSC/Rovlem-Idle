"""The Gear window, today and with you standing in it (desktop and phone): python3 window.py <temp folder>, then shot.js."""
import os
import sys

import kit
from kit import Image, over
from make import ART, helm_icon, item, shield_icon, sword_icon
from sets import frames, ground, now, pal_plate
import icons

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def put(img, name):
    img.save(os.path.join(OUT, name + ".png"))


T = "steel"
new = {"head": helm_icon("plate", T), "body": icons.front(("plate", T, "body"), pal_plate(T)), "legs": icons.front(("plate", T, "legs"), pal_plate(T)),
       "shield": shield_icon(T), "weapon": sword_icon(T)}
old = {"head": item("steel_helmet"), "body": item("steel_platebody"), "legs": item("steel_platelegs"), "shield": item("steel_shield"), "weapon": item("steel_sword")}
for k in new:
    put(new[k], "new_" + k)
    put(old[k], "old_" + k)
put(frames("plate", T)[7], "you")
for name, f in (("bg", "forest_road_tall"), ("bgwide", "forest_road")):  # the area you fight in, its own still
    put(Image.open(os.path.join(ART, "CombatBackdrops", f + ".png")), name)
for s in ("cape", "amulet", "ammo", "pocket", "gloves", "boots", "ring"):
    put(Image.open(os.path.join(ART, "Ui", "slot_%s.png" % s)), "slot_" + s)
for s in ("melee", "ranged", "magic", "woodcutting", "mining", "fishing", "cooking", "thieving"):
    p = os.path.join(ART, "Skills", s + ".png")
    if os.path.exists(p):
        put(Image.open(p), "skill_" + s)

LAYOUT = [[None, "head", None], ["cape", "amulet", "ammo"], ["weapon", "body", "shield"], ["pocket", "legs", "pocket"], ["gloves", "boots", "ring"]]
H = [[0, 0], [1, 1], [1, 1], [0, 0], [0, 0]]
V = [[0, 1, 0], [0, 1, 0], [1, 1, 1], [1, 1, 1]]


def doll(pre):
    h = "<div class=doll>"
    for r, row in enumerate(LAYOUT):
        if r:
            h += "<div class=links>" + "".join("<i class='%s'></i>" % ("on" if v else "") for v in V[r - 1]) + "</div>"
        h += "<div class=row>"
        for c, s in enumerate(row):
            if c:
                h += "<b class='%s'></b>" % ("on" if H[r][c - 1] else "")
            if not s:
                h += "<div class=gap></div>"
                continue
            full = s in new
            h += "<div class='slot %s'><u></u><u></u><u></u><u></u><div class=well><img class='%s' src='%s.png'></div><span>%s</span></div>" % (
                "" if full else "empty", "" if full else "sil", (pre + "_" + s) if full else "slot_" + s, s.upper())
        h += "</div>"
    return h + "</div>"


def win(pre, cls, width):
    skills = "".join("<div class='chip %s'><img src='skill_%s.png'></div>" % ("sel" if s == "melee" else "", s)
                     for s in ("melee", "ranged", "magic", "woodcutting", "mining", "fishing", "cooking", "thieving") if os.path.exists(os.path.join(OUT, "skill_%s.png" % s)))
    stage = "<div class=stage><img class=bg src=%s.png><img class=you src=you.png></div>" % ("bgwide" if cls else "bg") if pre == "new" else ""
    stats = "".join("<div class=stat><strong>%s</strong><em>%s</em></div>" % s for s in (("31", "MAX HIT"), ("2.2s", "SPEED"), ("+48", "ACCURACY"), ("+96", "DEFENCE")))
    return ("<div class='win %s' style='width:%dpx'><div class=head><span>◆ GEAR ◆</span></div><div class=chips>%s</div><div class=seg><a class=sel>Loadout 1</a><a>Loadout 2</a><a>Loadout 3</a></div>"
            "<div class=main>%s%s</div><div class=stats>%s</div></div>") % (cls, width, skills, stage, doll(pre), stats)


CSS = """
body{margin:0;background:#12100e;font-family:Inter,sans-serif;color:#efe3cc;display:inline-flex;gap:34px;padding:22px;align-items:flex-start}
h2{font-size:17px;margin:0 0 10px;color:#f3cd75;font-weight:700}
img{image-rendering:pixelated;display:block}
.win{background:#1c1815;border:1px solid #8a6a2c;outline:1px solid #2a231d;outline-offset:3px;padding:14px;box-sizing:border-box}
.head{text-align:center;margin-bottom:12px}.head span{display:inline-block;padding:7px 34px;background:linear-gradient(#5a3c22,#3f2916);border:1px solid #8a6a2c;color:#f3cd75;font-weight:700;letter-spacing:3px;font-size:15px}
.chips{display:flex;gap:6px;justify-content:center;margin-bottom:10px}.chip{width:40px;height:32px;border:1px solid #3e342b;background:#26201b;display:flex;align-items:center;justify-content:center}
.chip img{width:22px}.chip.sel{border-color:#d9ad55;background:#312922}
.seg{display:flex;justify-content:center;margin-bottom:12px}.seg a{padding:5px 14px;font-size:12px;letter-spacing:1px;color:#a8977e;border:1px solid transparent}.seg a.sel{background:#312922;border-color:#d9ad55;color:#f3cd75}
.main{display:flex;gap:12px;justify-content:center;background:#0d0b09;border:1px solid #8a6a2c;padding:14px;margin-bottom:12px}
.stage{position:relative;width:288px;align-self:stretch;overflow:hidden;border:1px solid #8a6a2c}
.stage .bg{position:absolute;left:0;bottom:0;width:288px}
.stage .you{position:absolute;width:288px;left:16px;bottom:14px}
.row{display:flex;justify-content:center}.gap,.slot{width:88px;height:88px;box-sizing:border-box}
.slot{position:relative;background:linear-gradient(#3a3129,#28211b);border:1px solid #8a6a2c;display:flex;align-items:center;justify-content:center;padding-bottom:16px}
.slot.empty{border-color:#3e342b}.slot span{position:absolute;left:0;right:0;bottom:5px;text-align:center;font-size:10px;font-weight:700;letter-spacing:1px;color:#a8977e}
.well{width:44px;height:44px;box-sizing:border-box;background:#0d0b09;border:1px solid #8a6a2c;display:flex;align-items:center;justify-content:center}
.well img{width:40px}.well img.sil{width:32px;opacity:.35}
.slot u{position:absolute;width:10px;height:10px;border:0 solid #d9ad55}.slot u:nth-child(1){left:0;top:0;border-width:2px 0 0 2px}.slot u:nth-child(2){right:0;top:0;border-width:2px 2px 0 0}
.slot u:nth-child(3){left:0;bottom:0;border-width:0 0 2px 2px}.slot u:nth-child(4){right:0;bottom:0;border-width:0 2px 2px 0}
.row b{width:14px;height:2px;align-self:center}.row b.on{background:#8a6a2c}.links{display:flex;gap:14px;justify-content:center;height:12px}.links i{width:88px;display:flex;justify-content:center}.links i.on:before{content:'';width:2px;background:#8a6a2c}
.stats{display:flex;gap:6px}.stat{flex:1;background:#26201b;border:1px solid #3e342b;padding:6px 2px;text-align:center}.stat strong{display:block;font-size:15px;color:#f3cd75}.stat em{font-style:normal;font-size:9px;letter-spacing:1.5px;font-weight:700;color:#a8977e}
.phone .main{flex-direction:column;align-items:center}.phone .stage{width:100%;height:196px;align-self:auto;box-sizing:border-box}.phone .stage .bg{width:864px;left:-250px}
.phone .stage .you{width:192px;left:86px;bottom:8px}.phone .gap,.phone .slot,.phone .links i{width:72px}.phone .gap,.phone .slot{height:72px}.phone .chips .chip:nth-child(n+7){display:none}
"""
open(os.path.join(OUT, "index.html"), "w").write(
    "<!doctype html><meta charset=utf-8><style>%s</style><div><h2>Today</h2>%s</div><div><h2>New</h2>%s</div><div><h2>New, phone</h2>%s</div>" % (
        CSS, win("old", "", 470), win("new", "", 690), win("new", "phone", 390)))
