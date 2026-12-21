# Smithing in living light (mockup)

Today's lava works under the forge (`backdrop_lava.py`) redrawn and lit per pixel by the lava itself, as one 4 s loop
at 12 fps. The wide scene is the same 864x150 as today's, with the bucket shaft at the same spot, so it still slides
to sit under your furnace. Portrait (144x256) shows the lava works upright, in place of today's forge wall.

- `0-today-vs-new.png`: today's scene above the new one (2x).
- `1-closeup.png`: the middle, around the shaft (3x).
- `smithing-middle.gif` (the part that shows under the furnace, 2x), `smithing-whole.gif` (1x), `smithing-tall.gif` (2x);
  `preview.html` has them all.

What moves: the river flows, with crust plates drifting on it and bubbles swelling and popping. The falls pour and
splash, throwing steam. The lava's light ripples up the walls and pulses. Glowing veins in the rock throb. The wheel
turns, and the bucket chain climbs with full buckets glowing and dripping. Embers drift up, heat shimmer wavers over
the river and smoke curls under the roof.

Run: `python3 mockups/smithing-living/make.py`
