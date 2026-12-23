"""data.js from the game's own content: python3 data.py dump.jsonl  (one line per item, pet, monster and node, from Core)."""
import json
import os
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
A = [json.loads(l) for l in open(sys.argv[1])]
items = [a for a in A if a["t"] == "item"]
WORKS = {"logging_camp", "hay_rack", "rowboat", "foragers_basket", "bellows", "scribes_desk", "fletchers_bench", "skiff", "raft", "ship",
         "tool_chest", "mine_cart", "iron_stove", "wheelbarrow", "altar", "apothecary_table", "arcane_lectern", "carpenters_bench"}
STUFF = {"amethyst", "sapphire", "emerald", "ruby", "diamond", "feather", "bones", "gold_ring", "weeds", "burnt_food", "compost", "cooking_dish", "vial", "flat_pebble"}


def chapter(i):
    k, s, c, n = i["kind"], i["slot"], i["cat"], i["id"]
    if c in ("Resource", "Bar") or n in STUFF: return "Materials"
    if c == "Food" or k == "potion": return "Food"
    if k in ("outfit", "glove", "tool", "jewel") or "lockpick" in n or n == "crowbar": return "Skilling"
    if k == "arrow" or s in ("Weapon", "Shield") or n.startswith(("unstrung", "blank_staff")): return "Weapons"
    if c == "Equipment": return "Armour"
    if k == "furniture" or n in WORKS: return "Home"
    if k in ("totem", "incense") or n.startswith(("glyph", "relic", "wish_orb")): return "Magic"
    return "Curios"


# How far along the example profile is, per chapter: cheap things first, with some luck.
ALONG = dict(Materials=.62, Food=.5, Weapons=.4, Armour=.3, Skilling=.3, Magic=.3, Home=.35, Curios=.4, Pets=.2, Monsters=.6)
luck = lambda i: zlib.crc32(i.encode()) % 1000 / 1000
out = {k: [] for k in ALONG}
for i in items: out[chapter(i)].append([i["id"], i["name"], i["sell"]])
for a in A:
    if a["t"] == "pet": out["Pets"].append([a["id"], a["name"], 1])
    if a["t"] == "monster": out["Monsters"].append([a["id"], a["name"], a["hp"]])
for k, v in out.items():
    order = sorted(range(len(v)), key=lambda j: j / len(v) * (0 if k == "Pets" else .7) + luck(v[j][0]) * .5)
    got = set(order[:round(len(v) * ALONG[k])])
    out[k] = [[e[0], e[1], int(j in got or e[0] in ("sapphire",))] for j, e in enumerate(v)]
node = {a["name"]: a for a in A if a["t"] == "node"}


def card(want):
    i = next(i for i in items if i["id"] == want)
    return dict(id=i["id"], name=i["name"], desc=i["desc"], sell=i["sell"], ways=len(i["src"]),
                src=[[node[s]["id"], s, node[s]["lv"]] for s in i["src"] if s in node])


json.dump(dict(ch=out, pick=card("sapphire"), miss=card("ruby")),
          open(os.path.join(HERE, "data.js"), "w"), separators=(",", ":"))
p = os.path.join(HERE, "data.js")
s = open(p).read()
open(p, "w").write("const DATA=" + s + ";\n")
print({k: (sum(e[2] for e in v), len(v)) for k, v in out.items()}, sum(len(v) for v in out.values()), sum(e[2] for v in out.values() for e in v))
