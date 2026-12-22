# Fletching's strip: one bowyer's workshop

Status: approved and built 2026-12-22 (`Tools/ArtGen/art/fletch_strip.py`, `fletch_bench.py`, `WorkScene.cs`). Nothing in the game reads this folder.

- **One room for every recipe**, following the time of day: open onto an archery range where arrows land in the butts, bows on pegs, feathers drying, a bow being tillered, the glue stove. A goose instead of Crafting's cat.
- **Bows:** the string is drawn up the stave, the bow bends, a pluck to test it. Finished bows stand in a rack.
- **Arrows:** the bark is shaved off, two feathers are pressed on, the head is fitted. Finished arrows drop into a barrel, feathers up.
- Colours come from the recipe's wood, head and feathers, so a new tier needs no art of its own. Rack and barrel fill over five.
- The hands follow the action's progress (it only takes a couple of seconds), not a clock as Crafting's do.
- Layout is the other strips': you at 3x, workers at 2x with a plate.

`python3 mockups/fletch-strip/make.py` draws the pictures; `python3 mockups/fletch-strip/page.py out.html` makes the moving page.

`built.png` (from `built.py`): the same bar put together from the sprites the game loads.
