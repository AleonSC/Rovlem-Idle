# Herblore in living light (mockup)

The apothecary cellar redrawn in full and lit per pixel, like the other living light backdrops. Wide (432x150) and
tall for portrait (144x256), 4 s loops at 12 fps.

- `0-today-idle-brew.png`: today's still scene, then the new one idle, then brewing (2x).
- `1-tall-idle-brew.png`: portrait, idle and brewing (2x).
- `herblore-idle.gif`, `herblore-brew.gif` and their `-tall` versions; `preview.html` has them all.

**Idle** (no recipe being brewed): the cauldron bubbles green over a crackling fire under a stone hearth arch, steam
curls up, herb bundles sway on the beam, potions on the shelves glow and pulse, the alembic bubbles and drips over its
blue flame, dust drifts in the moonbeam from a barred window, candles flicker and Bubbles the toad blinks.

**Brewing** (a recipe being brewed): the brew swirls in a spiral and shifts from green to violet to gold, a ring of
runes turns round the cauldron, sparkles spiral up in a helix, a herb falls in with a splash, the steam takes the
brew's colour and a column of its light rises and tints the whole room.

In game, the idle loop would play with no recipe active and cross-fade to the brewing loop while you brew (the same
fade a node's scene uses).

Run: `python3 mockups/herblore-living/make.py`
