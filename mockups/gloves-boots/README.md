# Gloves and boots for every armour set (approved 2026-12-25, built)

Tiers 1, 5 and 10 of each style, which settled the look for the other seven (DECISIONS.md, 2026-12-25, "Armour sets get gloves and boots").

- `1-plate.png`, `2-leather.png`, `3-robes.png`: you in the three pieces, then with gloves and boots; the set's five icons, new ones framed in gold.
- `pieces.py`: the worn pixels, in the letters of `Tools/ArtGen/art/worn`. `icons.py`: the icons. `figures.py`, `make.py`: the pictures, with the game's own renderer.

What changes on you:
- A set's legs had its boots drawn on and its body its gloves. Those looks moved to the new pieces: without them you have plain brown shoes and bare hands.
- Robe boots are low, since the hem covers the rest.
- Armour gloves have fingers. The level 99 skill gloves stay mitts, so the two are easy to tell apart.
- Plate's gloves are called gauntlets. Hunter's Crocskin Boots become Mirecroc Boots, as the Crocskin set has boots of its own.
