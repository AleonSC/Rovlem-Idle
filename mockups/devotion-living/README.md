# Devotion in living light (mockup)

The temple behind the pyres (`backdrop_devotion.py`), bare and dressed for each of the 7 gods, drawn unlit and lit per
pixel, as 4 s loops in wide (432x150) and tall (144x256). One loop per dressing; your patron picks it, as today.

The light:
- A shaft of the god's light falls from the round window onto the statue, and the statue's halo breathes.
- The braziers' fires flicker and light the pillars and flagstones.
- The window's sky glows.

What moves, in every temple: dust motes drift in the shaft, the flames dance and smoke curls up, and the hangings sway.

Per god:
- **Solenne:** golden chaff drifts down.
- **Aurel:** the coin stacks glint and gold dust floats.
- **Meridane:** caustics ripple over the stones, the shallows shimmer and bubbles rise.
- **Varkhul:** the cracks pulse with heat and embers rise from the braziers and floor.
- **Pellwick:** the lanterns glow and fireflies wander.
- **Korrath:** the war banners stream and sparks fly.
- **Morvaine:** the grave-candles flicker cold green and ash falls.
- **No patron:** cold braziers, grey light and settling dust.

In the game this would replace today's breathing statue glow, since the loop has its own.

- `0-today-vs-living.png`: today (left) and living light (right) for each dressing (2x).
- `1-tall.png`: portrait, each dressing.
- `devotion-<god>.gif` (and `-tall` for three of them): the loops. `preview.html` has them all.

Run: `python3 mockups/devotion-living/make.py`
