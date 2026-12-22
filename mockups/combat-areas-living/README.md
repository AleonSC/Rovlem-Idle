# Combat areas in living light (mockup)

The fight scene's backdrop for all 11 areas redrawn: one clear light per place, lit per pixel and dithered, as 4 s loops
that close without a jump.

Built: `Tools/ArtGen/art/living_combat.py` and `living_combat_scenes.py`, with a second view of each place behind the
Combat page (`page-backgrounds.png`).

| Area | Light | What moves |
|---|---|---|
| Training Yard | Torch and brazier light at dusk | Banners ripple, flames and sparks, clouds behind the battlements |
| Lemrov Outskirts | A low sunset sun | The windmill turns, wheat rolls, hens peck, chimney smoke |
| Forest Road | Green-gold shafts through the pines | Shafts breathe through mist, a signpost lantern swings, leaves fall past an ambushed cart |
| Old Barrow | Grave light from the mounds, a green moon | Doorways breathe light, runes wake stone by stone, bats, ground mist |
| Troll Hills | Bright day, cloud shadows | Shadows sweep the hills, grass bends in the wind, one boulder opens its eyes |
| Wyvern Crags | Storm light, a soft lightning swell | Rain and puddles, a wyvern circles the nest |
| Deep Quarry | Swinging lanterns, glowing gems | A block turns on the crane, dust, a face in the rock opens its eyes |
| Hollow Marsh | The drifting wisps | Wisps light the mist and mirror in the water, reeds sway, eyes blink |
| Frostreach | The aurora | Its curtains colour the snow below, snowfall, drifting powder, glinting ice |
| Drake's Spire | Lava | Lava crawls down the peak and through the ground, ash plume, embers, a drake on its ledge |
| Astral Rift | The rift itself | It pulses and pours light down, islands bob, stars fall in, arcs jump |

- Size: 576x72 at 2x (1152x144, the fight scene's height today), finer than today's 128x48 at 3x. It wraps sideways, so
  wider windows tile it; narrow ones show the middle.
- The fighters are tinted by the light where they stand, frame by frame (a table of 48 colours per side per area).
- Lightning (Wyvern Crags) is two soft swells per loop, not a strobe.
- The light is fixed per area: these scenes don't follow the day and night cycle.

Files: `page-backgrounds.png`, `0-today-vs-living.png`, `<nn>-<area>.gif` (scene only), `preview.html` (a fight in any area, today vs living;
built from `page.html`). Code: `kit.py` (lighting), `scenes.py` (the places), `make.py`.
Run: `python3 mockups/combat-areas-living/make.py`.
