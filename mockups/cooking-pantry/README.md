# Cooking: a fancy pantry, and cooking on a range

Mockup only (nothing in the game changes yet). Remake the images with `python3 mockups/cooking-pantry/make.py`.

1. `1-backdrop.png`, `1-backdrop-cycle.gif`: the scene behind the node list becomes a fancy pantry: walnut dressers floor
   to ceiling (preserves with cloth lids, oils, wine, cheese wheels, bread, crocks), spice drawers, hanging hams and
   copper pans, a marble counter with a cake under a glass dome, a chequered floor. One small round window high in the
   middle shows the sky of the hour (sun or moon crossing it) and casts a single ray of light that swings with it:
   leaning right at dawn, straight down at noon, left at dusk, a faint blue moonbeam at night.
2. `2-bar-day-night.png`: the animation bar reworked: cream tiles over a walnut wainscot, a shelf of preserves, copper
   pans on a rail, the same round window and its ray. The cook works a cast-iron range (glowing firebox, oven door,
   a stew pot steaming on the back plate, stovepipe) instead of a campfire.
3. `3-range-cook.gif`: the cook at the range: the firebox flickers, each action flares the front plate and puffs steam.

In the game this would follow Inscription's window light (`WindowLight.cs`): only the window, its ray and a slight
dimming at night change with the time of day.
