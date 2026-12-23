# Fishing: the waters behind the spot list (built: option B)

Built in game (2026-12-23) at 45%: `Tools/ArtGen/art/living_spots.py`.

Fishing's living light backdrops, redrawn at the detail of Woodcutting's trees and Thieving's places: same waters, same
sizes (432x150, upright 144x256), same 4 s loop. The spot's own fish still swim over them.

- `0-today-vs-new.png`: today (left), new (right). `4-all-moving.gif`, `<water>.gif`, `preview.html`: moving. `3-upright.png`: phones.
- `5-in-game-day-night.png`: the built loops at 45% with the hour's light, by day and at night (put together from the game's files).
- `1-in-page.png`: the coast behind the cards at 45%. `2-dimming.png`: **A** today's 20% dimming, **B** 45%, as the other
  redrawn skills. The cards' own frosted glass stays at 20% either way.

| Water | Spots | Kept | New in it, and what moves |
|---|---|---|---|
| Open water | none worked | sun shafts, rocks, seagrass, far shoal, bubbles | whale and calf, a rowing boat overhead with a baited line, a chest of gold, the shoal is a turning ball |
| Coast | Shrimp, Mackerel, Sea Bass, Moonray | kelp both sides, three rocks, starfish, shells, sand puffs | coral reef, wreck in the haze, turtle, clownfish, giant clam with a pearl, anchor, the crab itself |
| Lake | Perch, Pike, Glimmerfin, Mirror Lake, Ferry Landing | lily pads and stems, reeds, sunken log, murk | dabbling duck, frog, newt, lily buds, drowned trees, a boot with a tenant |
| River | Trout, Salmon, Catfish, Sturgeon, Sturgeon Falls | current, streaming weed, two boulders, pebbles | a fall plunging in, otter, crayfish, willow roots, autumn leaves |
| The deep | Abyssal Trench | rock walls, glowing life, tube worms, jellyfish, snow | smoking vents, a whale's bones, an anglerfish that shows when its lure lights |
| Leviathan's Pool | Leviathan's Pool | the same walls and glow | its own water (it shares the Trench's today): a drowned temple, runes, the Leviathan with sliding scales |

Pictures are at full strength unless they show the page. The page is HTML laid out after the game's styles, not a game
capture; its work bar is a stand-in. The stills (living light off) and the time of day's tint would stay as they are.
Run: `python3 make.py` (25 s), `node shot.js`, `python3 make.py grid`. `today/`: the waters as the game showed them before.
