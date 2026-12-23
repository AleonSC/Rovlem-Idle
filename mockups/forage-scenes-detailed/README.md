# Foraging: the 13 plant scenes in detail (mockup)

The place behind Foraging's list while you gather a plant, redrawn to the detail of Woodcutting's trees. Each is the same
place as today (same time of day, same main things in the same spots). 432x150, 4 s loops, the same size as today's, so they
would replace the stills (`ForageBackdrops`) and the living light loops.

- `0-today-vs-new.png`: today's (left), new (right). `3-every-place.png`: the new ones alone. `<plant>.gif` /
  `preview.html`: the loops.
- `1-in-page.png`: the Berry Bush behind the cards at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45% as
  Woodcutting's trees have, with the cards' own frosted glass kept at 20% so their text reads the same.
- Added to today's scenes: a cottage (Flax Patch), a village spire (Berry Bush), a barn and cart (Cotton Bush), a windmill
  (Flax Field), a cock on the coop (Henhouse), a hare (Mushroom Ring), a lighthouse, sailing boat and puffins (Cliffside
  Nests), willows (Marsh Herb Beds), a stag (Silverbark Thicket). Marsh Herb Beds is also warmer: evening gold, not grey.
- Silverbark keeps every trunk under the leaves (the owner's rule).

The page is HTML laid out after the game's styles, not a game capture. Phones keep the upright tent they have now.
**Built** (option B) on 2026-12-23: the scenes and their kit moved to `Tools/ArtGen/art/living_forage.py` (`_fields`, `_deep`,
`_kit`). Remaking (`python3 make.py`, `node shot.js`, `python3 make.py grid`) now shows them as "today" too.
