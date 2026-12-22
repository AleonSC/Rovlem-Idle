# Cooking's strip: one kitchen

Status: approved and built 2026-12-22 (`Tools/ArtGen/art/cook_strip.py`, `cook_station.py`). Nothing in the game reads this folder.

- **One room for every recipe**, following the time of day: dresser, window with herb pots, copper pans, a roast turning over the hearth, hanging garlic and herbs, a mouse.
- **Only the station changes**, five kinds: range and pan (fish, steaks, roasts), cauldron (soups, stews, curry), brick oven (pies, bread, potatoes), tea table (teas, tonics), butcher's block.
- **The food cooks** with the action's progress: raw browns, broth takes its colour, dough turns golden, tea steeps, the joint falls into cuts. All made from the items' own art, so a new recipe needs no drawing.
- **Done:** the dish hops onto the serving table, which fills over five. **Burnt:** it goes up in black smoke and the table gets nothing.
- Layout is the other strips': you at 3x, workers at 2x with a plate.

`python3 mockups/cook-strip/make.py` draws the pictures; `built.py` lays out the game's own art (`8-built.png`).
