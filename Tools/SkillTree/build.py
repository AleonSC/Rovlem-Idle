#!/usr/bin/env python3
"""Turns out/data.json (SkillTree.cs) into the page: out/index.html, out/data.js and out/sprites.png."""
import json
import shutil
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
ART = HERE.parent.parent / "Assets" / "Resources" / "Art"
CELL, COLS = 32, 32


def main():
    data = json.loads((OUT / "data.json").read_text())
    pictures = [(entry, ART / "Items" / f"{key}.png") for key, entry in data["items"].items()]
    for skill in data["skills"]:
        # "combat" (the monsters) has its own sidebar icon.
        pictures.append((skill, ART / "Skills" / f"{skill['id']}.png"))

    rows = (len(pictures) + COLS - 1) // COLS
    atlas = Image.new("RGBA", (COLS * CELL, rows * CELL))
    for n, (entry, path) in enumerate(pictures):
        if not path.exists():
            continue
        atlas.paste(Image.open(path).convert("RGBA"), (n % COLS * CELL, n // COLS * CELL))
        entry["x"] = n
    atlas.save(OUT / "sprites.png", optimize=True)

    def dump(value):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))

    def lines(records):
        return ",\n".join(dump(r) for r in records)

    items = ",\n".join(f"{dump(k)}:{dump(v)}" for k, v in data["items"].items())
    (OUT / "data.js").write_text(
        "window.DATA={\n"
        f'"atlas":{dump({"cols": COLS, "rows": rows})},\n'
        f'"skills":[\n{lines(data["skills"])}],\n'
        f'"items":{{\n{items}}},\n'
        f'"sources":[\n{lines(data["sources"])}],\n'
        f'"uses":[\n{lines(data["uses"])}]\n}};\n'
    )
    shutil.copy(HERE / "page.html", OUT / "index.html")
    print(f"PAGE {OUT / 'index.html'} ({len(pictures)} pictures)")


if __name__ == "__main__":
    main()
