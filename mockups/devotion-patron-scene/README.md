# Devotion: the scene shows your patron god

Proposal, awaiting owner review.

Today every patron shares one backdrop (`bg_devotion`, a dusk temple yard with a faceless statue). Here each god gets
their own 128x48 tile (the same size as every skill backdrop, tiled across the strip). The god's figure stands on the
right, clear of the player and the pyre. With no patron, the old yard stays.

| God | Scene |
|---|---|
| Solenne, the Dawn Mother | sunrise over ripe wheat, a sun-disc standing stone, sheaves |
| Aurel, the Gilded Scale | a lamplit counting hall: marble columns, coin banners, a great gold balance, coin stacks |
| Meridane, the Drowned Queen | a moonlit sea, her crowned statue with a trident waist-deep in the waves, sunken pillars |
| Varkhul, the Anvil-Father | a cavern forge: a molten river, his anvil and hammer on a plinth, chains, glowing cracks |
| Pellwick, the Grinning Thief | a night fair: a grinning moon, lantern strings, his horned mask, dice and cards |
| Korrath, the Red Banner | a blood-red battlefield dusk: banners, spears, the armoured god with a raised sword |
| Morvaine, the Ash Widow | an ashen graveyard: dead trees, the veiled skull-faced widow with a cold-fire lantern |

- `patron-scenes.png`: all eight at phone width (one tile) at the game's 3x.
- `patron-scenes-wide.png`: the gods on a wide (desktop) strip, three tiles.
- `patron-cycle.gif`: each patron in turn with the prayer loop playing.
- `bg_devotion_<god>.png`: the tiles at 1x.

To build: the art goes into `Tools/ArtGen/anim.py` as `bg_devotion_<god>`, and `WorkScene` picks the patron's tile
for Devotion (it already swaps backdrops per node, `SetBackground`). Changing patron swaps it at once.

Render (from the repo root, needs Pillow): `python3 mockups/devotion-patron-scene/scenes.py`.
