# Combat style pages: abstract animated backdrops (built as is: Tools/ArtGen/art/backdrop_styles.py)

The style pages (Melee, Sorcery, Archery) and Hitpoints aren't places you train, so instead of a scene (today's
training yard, range and tower) each gets an abstract, looping backdrop built around the style's symbol.
Same size as other skill backdrops (432x150, edges feathered), pixel art on a 7-colour ramp with dithering. 4 s loop.

| File | What moves |
|---|---|
| `melee.gif` | Crimson heat haze rising. Two crossed swords swing in and **clash** at the middle: flash, two shockwave rings, a spark burst that falls with gravity, a glint running up the blades. Three slash arcs sweep across the loop. Embers drift up. |
| `sorcery.gif` | Violet starfield with twinkling stars and a slow nebula swirl. A **magic circle**: 12 runes turning one way with a wave of light running round them, a tick band and a hexagram turning the other way, a breathing core diamond, 6 slow god rays. Motes orbit on tilted ellipses; loose runes float up the sides. |
| `archery.gif` | Green wind: streamlines and dashes rolling left to right, leaves and feathers tumbling. A **target** breathes on the right with turning crosshair ticks. Three arrows a loop fly in on an arc with a trail, strike (flash + ripple rings), quiver and fade. |
| `hitpoints.gif` | Deep red. A big pixel **heart** beats lub-dub (swells, glows, pulse ring). An **ECG trace** sweeps along the bottom, drawing each beat and fading behind. Blood cells drift past in two layers. |

- `0-all-frames.png`: four frames of each.
- `<style>-closeup.png`: one frame each at 3x.
- `<style>-in-page.gif`: how it would sit behind the page (35% over the panel colour, mock tiles on top). Normal
  backdrops show at 20%; these are mostly dark, so they'd need ~35% to read.

In the game this would be `BackdropFx`-style frame loops (like the husbandry pens) or, more cheaply, a few layers
moved in C#: the rings/circle/target as rotating sprites, embers/stars/leaves/cells as particles.

Remake: `python3 mockups/style-backdrops/make.py` (Pillow + numpy).
