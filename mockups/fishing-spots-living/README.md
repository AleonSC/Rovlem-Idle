# Fishing spot scenes in living light (mockup)

The four waters that fade in while you fish (coast, lake, river, deep), with today's layouts, lit per pixel,
dithered (11 levels) and animated as 4 s loops. The fish still swim over them in the game (not drawn here).

- coast: bright sea, swaying sun shafts, caustics on the sand, kelp swaying, bubbles, a crab's sand puff, glinting shells.
- lake: murky green, light round the lily pads, stems and reeds swaying, thick slow motes, a sunken log.
- river: current streaks flowing past, weed streaming and fluttering, bubbles carried downstream, strong caustics.
- deep: a faint glow from far above, rock walls with pulsing glowing life, marine snow, a glowing jellyfish, tube worms.

Files: `0-current-vs-living.png` (today left, new right), `<water>.gif`, `preview.html` (all four animated).
Run: `python3 mockups/fishing-spots-living/make.py`.

Built into the game (Tools/ArtGen/art/living_spots.py, SkillPanel.LivingSpots.cs).
