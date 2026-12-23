# Divination: a new skill (mockup, awaiting the owner)

Asked 2026-12-23: a Divination skill that uses energies of various sorts, then "Mock up Divination". No game code yet.

**How it plays:** dowse **springs** for six energies, spend 25 of one on a **reading** to make an **omen**, and draw an omen: a find promised
within so many actions of its skill (offline too). One omen at a time, in a slot top right of the scene, as Devotion's censer.
Pets and wish orbs are never promised.

| Energy | Spring | Found in | Omen | Promise |
|---|---|---|---|---|
| Verdant | 1 | Grassland | Grove, 5 | A bird nest: 100 Woodcutting or Foraging actions |
| Tidal | 20 | River Valley | Tide, 24 | A treasure map: 100 Fishing or Sailing actions |
| Deep | 35 | Copper Hills | Deep, 39 | A gem: 100 Mining actions |
| Shade | 50 | Hollow Marsh | Shadows, 54 | A heavy purse: 100 Thieving actions |
| Feral | 65 | Troll Hills | Beast, 69 | A rare drop: 50 kills |
| Astral | 85 | Starfall Crater | Stars, 89 | Any of these, in any skill, in half the time |

Every spring but the Verdant one also needs its land charted (Cartography).

- `1-springs.png`, `2-readings.png`: the page at level 68, working the Deep Spring.
- `3-omen-window.png`: a click on the slot: the drawn omen, Auto-draw, and every omen with its promise.
- `4-omen-pays.png`: Mining as a promised gem turns up; the next omen is drawn.
- `5-energies.png`: each energy with its spring and card.
- `6-phone.png`: upright: springs, readings, the omen window.

Laid out from the game's own styles in the owner's colours, not a game capture. The art is placeholder; levels, times, xp and costs are
first guesses. The ranks button, pet, outfits, tools and gloves a skill needs (CONTENT_RULES "Skill") aren't drawn.
To settle when built: promised gems, nests and maps against the side-income rules.

Run from the repo's root: `python3 mockups/divination/sprites.py && python3 mockups/divination/scenes.py && node mockups/divination/shot.js`
(also lists any text cut off, at every screen size; uses `../trading-post-rework/kit.js`).
