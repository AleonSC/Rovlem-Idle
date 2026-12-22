# Devotion's animation bar as living strips (approved and built: `art/shrine_strip.py`, `art/rite_poses.py`, `RiteFx.cs`, `WorkScene.cs`)

Devotion in the style of the farm, forest, mine, thieving and barn strips. Today every pyre shares one still temple wall
(`Anim/bg_devotion`), whoever your patron is.

- **A shrine per god**, following your patron and the time of day:

| Patron | Shrine | What moves |
|---|---|---|
| None | a forgotten shrine in the woods, a faceless statue | birds, a crow |
| Solenne | the sun gate in ripe wheat | the sun turning, wheat, chaff |
| Aurel | a gold-domed counting house | great scales tipping, glints |
| Meridane | a drowned temple, coral stacks | the sea, leaping fish |
| Varkhul | a volcano forge | lava, a falling hammer, embers |
| Pellwick | a night fair of chance | the wheel, lanterns, hopping dice, his coin |
| Korrath | the war gate, captured shields | banners, braziers |
| Morvaine | a mausoleum among graves | cold candles, mist, falling ash |

- **Burning:** lay a log (the pyre's own wood), swing the censer, throw the god's offering on. The fire flashes in their
  colour. It grows over five burns; on the fifth the god's sign rises from it, and it burns down to embers.
- **Incense:** grind the herb, roll the stick, stand it in a bowl of sand; five fill the bowl.
- You at 3x, hired workers at 2x with a plate (loot and progress), as the other strips. On a phone a big crew overlaps.
- Look only: no times, xp, favor or loot change.

`1-before-after.png`, `2-every-god.png`, `3-full-crew.png`, `4-phone.png`, `5-a-rite.png`, `6-moving.gif` (work at double
speed). "Today" is laid out from the game's art, not a game capture. `7-built.png` is the built art at
WorkScene's numbers (`built.py`); it shows the offering really being burned. Remake from the repo's root:
`python3 mockups/devotion-strip/make.py` (`places.py` draws the shrines).
