# Farming backdrop in the "living light" style (mockup)

The owner asked to keep the exact farm design and only make it the living light visual. So the farm here is today's
own layers (Art/Farm, `art/farm_backdrop.py`), composited as FarmBackdrop does; only the light is new:

- The sun is a clear source: a dithered glow and soft rays fanning out that breathe.
- Cloud shadows slide over the hills and fields; a gust of light rolls through the wheat with the wind.
- Pollen drifts in the sunbeams, two butterflies flutter over the field, chimney smoke curls away.
- Dusk: the low sun's long warm rays, the windows and gate lantern casting dithered pools of light, fireflies.
- Everything is dithered per channel, like the other living light backdrops.

In game this would be a light pass inside FarmBackdrop over its layers, so the day/night cycle, the cow, crow, owl and
the rest keep working as they do today.

`0-current-vs-detailed.png`: today's (top) and this (bottom), day and dusk. `preview.html`: both loops playing.
`farming-day.gif`, `farming-dusk.gif`: the loops at 2x. Remake: `python3 mockups/farming-detailed/make.py`.

Built in game (2026-12-21) as part of the "Living light backdrops" setting (`Tools/ArtGen/art/farm_light.py`, `FarmBackdrop.Living.cs`).
