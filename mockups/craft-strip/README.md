# Crafting's strip: one workshop

Status: approved and built 2026-12-22 (`Tools/ArtGen/art/craft_strip.py`, `craft_bench.py`, `WorkScene.cs`). Nothing in the game reads this folder; `built.py` lays out the game's own art (7-built.png).

- **One room for every recipe**, following the time of day: window with the windmill, lanterns, kiln fire, loom, spinning wheel, the cat.
- **Only the bench changes**, six kinds: wood (bows, staves, totems), jewellery, leather, cloth, clay, glass. A new recipe needs no art of its own.
- **The piece takes shape** in five steps of the action's progress, from a rough blank to the item's own sprite; the hands loop once a second, so a 10 minute totem still moves.
- **Done:** it hops into the crate beside the bench, which fills over five.
- Layout is the other strips': you at 3x, workers at 2x with a plate.
- Built since: every other recipe too (thread, bark, cloth and the placed Rank Items use the nearest bench kind; placed things start as planks).

`python3 mockups/craft-strip/make.py` draws the pictures; `python3 mockups/craft-strip/page.py out.html` makes the moving page.
