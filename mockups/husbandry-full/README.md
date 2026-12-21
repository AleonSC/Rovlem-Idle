# Husbandry fully redrawn in "living light" (mockup)

The first Husbandry living light (`mockups/husbandry-detailed`; Farming's is in game) only laid light on top of today's art, so
only the light looked like the style. Here every pixel is relit: the scene is drawn unlit from today's own art (same
layout, items, animals and colours), lit per pixel by its real light sources for the hour, then ordered-dithered, like
Woodcutting, Foraging, Fishing and Mining. Shown at three looks: day, dusk and night.

`0-today-vs-full-redraw.png`: today's (left) and this (right) for each look. `preview.html`: all three loops playing.
Details in `make.py`'s docstring. Remake: `python3 mockups/husbandry-full/make.py`.
