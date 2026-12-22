# Smithing's strip: one forge

Status: approved and built (`Tools/ArtGen/art/forge_strip.py`, `forge_bench.py`; `7-built.png` is the game's own art). Nothing in the game reads this folder.

- **One room for every recipe**, over the lava works, following the time of day: shelves of bars and candles (as today),
  windows on the smoking mountain, lava running along the wall and under the floor grates, the bucket lifts coming up
  from the lava works, a salamander basking.
- **No hearth, tool rack or weapon wall** behind you (DECISIONS.md 2026-12-18): the furnace or anvil is each smith's own.
- **Bars**: a furnace with a chain-pulled bellows; the ore melts in the crucible over the action, is poured, and the bar
  lands on a pallet that stacks up to five.
- **Gear**: the bar starts white hot, is beaten into the item's shape in five steps while it cools to its own colours,
  then hops into a crate. Made from the item's own sprite, so a new recipe needs no art.
- Layout is the other strips': you at 3x, workers at 2x with a plate.

`python3 mockups/smith-strip/make.py` draws the pictures; `python3 mockups/smith-strip/page.py out.html` makes the moving page.
