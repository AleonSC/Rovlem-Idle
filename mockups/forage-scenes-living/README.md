# Foraging's plant scenes in living light (mockup)

All 13 plant scenes (`art/forage_scenes.py`, the place that fades in behind the plant list while you forage it), kept
exactly as today (same seed, so everything stands where it does), redrawn every frame with their pieces moving, lit per
pixel and dithered (11 levels), as 4 s loops, like Woodcutting's trees.

Everywhere a piece appears: grass and flax sway in a wave of wind, bushes stir, butterflies flutter, birds flap and
glide, fireflies blink and wander, mist swells and drifts, clouds bob, stars twinkle, glows (sun, glowcaps, starblooms,
sunfruit) breathe. By day the sun's warm light breathes and a gust of light runs over the ground.

| Scene | Its own touches |
|---|---|
| flax patch, flax field | flax rippling in waves, butterflies |
| berry, cotton bushes | hedges stirring along the lane, butterflies |
| sunfruit bushes | as above, pollen drifting in the warm haze |
| nesting hedge | birds flapping over the field, feathers drifting down |
| henhouse | hens pecking about the yard, feathers, the coop's lit window |
| mushroom ring | the shaft of light breathing with motes drifting down it, mist, fireflies |
| cliffside nests | seabirds wheeling, the sea glinting |
| glowcap hollow | glowcaps pulsing and lighting the roots, spores rising |
| marsh herb beds | mist drifting, glints on the pools, fireflies |
| silverbark thicket | pale shafts through the fog, silver leaves falling, mist |
| starbloom glade | blooms pulsing, stars twinkling, fireflies, a shooting star |

Files: `0-today-vs-living.png` (today left, living right, one row per scene), `NN-<plant>.gif`, `preview.html`
(all animated; keep it next to the GIFs). Run: `python3 mockups/forage-scenes-living/make.py`.

Built into the game, then replaced on 2026-12-23 by the detailed scenes (mockups/forage-scenes-detailed). `make.py` draws on
the old `art/forage_scenes.py`, removed with them: remake it from a commit before that.
