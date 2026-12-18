# Smithing: animation rework (mockup)

Approved 2026-12-18 and built (`Tools/ArtGen/art/forge.py`, verb "smelt"). Before: smelting and gear both hammer a sprite on the anvil, with 1px sparks.

- **Smelting** (`smelt.png`, `smelt.gif`): its own station. A furnace instead of the anvil; the worker holds a
  crucible in the mouth on long tongs while the ore melts, then pours it into an ingot mould. The bar glows, cools to
  its own colour and gleams.
- **Gear** (`smith.png`, `smith.gif`, vs `current.gif`): a white-hot blank in the item's shape, held with tongs, dims
  while the hammer rises. The strike is a white flash with streak sparks; the piece cools to its real colours and
  gleams. A quench tub at the side steams.
- **Backdrop**: the furnace moves off the anvil to a hooded hearth at the side, with a tool rack. The smelting scene
  leaves the hearth out (the furnace is the node).

Render: `python3 mockups/smithing-anims/proposed.py` (uses Tools/ArtGen).
