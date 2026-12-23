# Combat: the eleven areas behind the page (mockup)

**Built** on 2026-12-23 at 45% (option B): `Tools/ArtGen/art/living_areas.py`, shown by `CombatBackdrop`. "Today" in the
pictures is from before it (`today/`).

What fades in behind Combat's route and monster cards, redrawn at the detail of Thieving's job places and
Woodcutting's trees. The same eleven areas, light and landmarks, the same size (432x150) and the same 4 s loop.

- `0-today-vs-new.png`: today (left), new (right). `3-all-moving.gif`: all eleven moving. `<area>.gif`, `preview.html`: one by one.
- `1-in-page.png`: Frostreach behind the cards at 45%. `2-dimming.png`: today, then **A** the new art at today's 20%, **B** at
  45%, as the other redrawn pages. The cards are solid either way.

| Area | New in it, and what moves |
|---|---|
| Training Yard | keep and towers, two recruits sparring, an archer, the captain walking the wall |
| Lemrov Outskirts | red barn, village and church, stone windmill turning, sheep, hay cart, hens |
| Forest Road | giant pines, a robbed wagon, a bandit peeking from a tree hideout, light shafts, deer |
| Old Barrow | rune-cut doorway with a skeleton in it, stone circle, grave candles, ravens, bats |
| Troll Hills | a troll stirring his pot, his cave, eyes under the bridge, sheep, the boulder's tree |
| Wyvern Crags | an egg hatching, two wyverns, waterfall, a fallen knight, bones, two soft swells of lightning |
| Deep Quarry | a stone golem waking, crane turning a block, gems, a mine cart |
| Hollow Marsh | a witch's hut on stilts, face in the tree, wisps mirrored in the water, boat, heron |
| Frostreach | longship frozen into the lake, lit lodge, a frost giant behind the peaks, a howling wolf |
| Drake's Spire | lava lake, black keep, a drake on an old skull, another standing on the volcano |
| Astral Rift | floating temple and arch, a ring of rune stones, broken stair, ringed planet |

- Not redrawn: the fight strip at the top of the page (576x72). The upright (phone) views were drawn with the build:
  `4-upright.png`.
- The page is HTML laid out after the game's styles, not a game capture; its numbers are samples.

Files: `make.py` (draws from `Tools/ArtGen/art/living_areas.py`), `today/` (the areas as the game showed them before). Run: `python3 make.py` (1 min), `node shot.js`, `python3 make.py grid`.
