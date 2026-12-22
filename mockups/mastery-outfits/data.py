"""data.js for index.html: each outfit's id, name, skill and skill colour (read from the game's content)."""
import json
import os
import re

from outfits import O

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(HERE, "..", "..", "Assets", "Scripts", "Core", "Content")
IDS = {"Cartography.SkillId": "cartography", "Devotion.SkillId": "devotion", "Wells.SkillId": "arcana", "Home.SkillId": "construction"}
found = {}
for f in os.listdir(CONTENT):
    if f.endswith(".cs"):
        for a, name, col in re.findall(r'Skill\(c, ([\w."]+), "(\w+)", SkillKind\.\w+, "(#\w+)"', open(os.path.join(CONTENT, f), encoding="utf-8").read()):
            found[IDS.get(a) or a.strip('"').replace("SkillIds.", "").lower()] = (name, col)
assert set(found) == set(O), set(found) ^ set(O)
with open(os.path.join(HERE, "data.js"), "w") as out:
    out.write("const OUT=%s;\n" % json.dumps([dict(id=k, name=v[0], skill=found[k][0], col=found[k][1]) for k, v in O.items()], indent=1))
print(len(found), "skills")
