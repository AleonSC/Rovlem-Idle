# Thieving: the ten job places (mockup)

**Built** on 2026-12-23 at 45% (option B): `Tools/ArtGen/art/living_thieving.py`, shown by `SkillPanel.LivingSpots`. "Today" in
the pictures is from before it (`today/`).

What fades in behind Thieving's job list while you work a job, redrawn at the detail of the new alley and Woodcutting's
trees. The same ten scenes, the same size (432x150, wide only) and the same 4 s loop.

- `0-today-vs-new.png`: today (left), new (right). `3-all-moving.gif`: all ten moving. `<place>.gif`, `preview.html`: one by one.
- `1-in-page.png`: the guardhouse behind the cards at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45%, as the
  alley, so the background no longer goes dark when a job starts. The cards' own frosted glass stays at 20% either way.

| Place | Jobs | New in it, and what moves |
|---|---|---|
| Farmstead | Farmer, Farmhouse Chest | thatched house, windmill turning, wheat rolling, scarecrow and crow, sleeping dog, hens |
| Docks | Fisherman, Tackle Box | lighthouse sweeping, boat rocking, town across the bay, a fisherman and his line, a gull |
| Guardhouse | Guard, Guardhouse Chest | two towers, guard pacing, another at the brazier, one asleep in the lit window |
| Market | Merchant, Townhouse, Strongbox, Jeweller's Shop | stalls with wares, fountain, swaying lanterns, merchant with a coin, cat |
| Warehouses | Courier, Warehouse | named warehouses, a crate swinging on the hoist, fog, watchman with a lantern, rat |
| Estate | Noble, Noble's Coffer, Country Estate | couples waltzing in the window, peacock opening his tail, coach, topiary |
| Bank | Banker, Bank Vault | the gold coin turns and glints, bronze doors, lions, watchman |
| Barracks | Knight, Barracks, Footlocker | recruit hitting a straw man, soldiers round the fire, tent, weapon rack |
| Tower | Archmage, Wizard's Tower | runes waking, orbs circling, the archmage pacing, a book turning its pages, cauldron |
| Palace | Treasurer, Royal Strongbox, Royal Treasury | gold domes glinting, banners, great door open, two guards marching |

The page is HTML laid out after the game's styles, not a game capture; its work bar is a stand-in.
Run: `python3 make.py` (1 min), `node shot.js`, `python3 make.py grid`. `today/`: the places as the game showed them before.
