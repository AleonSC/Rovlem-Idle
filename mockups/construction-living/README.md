# Construction in living light, built as you level (mockup)

Behind the list, the shack where you learned Construction starts in ruins and is rebuilt stage by stage as your
Construction level grows, until it stands as a manor at 99. Each stage is lit per pixel by a low golden-hour sun and
plays as one 4 s loop, in wide (432x150) and tall (144x256). Only the stage you're at would load.

| From level | What stands |
|---|---|
| 1 | Ruins: charred posts, fallen beams, weeds |
| 10 | Cleared: the foundation laid, stakes and string, the builders' camp (tent, fire, lumber, a cart of stone) |
| 20 | The timber frame raised, scaffolding and a hoist |
| 35 | The walls going in |
| 50 | The walls done, the roof timbers on |
| 65 | A finished cottage: tiled roof, door, shuttered windows, chimney smoke, flowers, a path |
| 80 | A new wing, a fence and a well |
| 99 | A manor: a tower with a flag, lanterns along the path, every window lit |

What moves: clouds drift and their shadows slide over the land, grass sways in waves and birds cross. On the site, a
builder hammers on the scaffold, kicking up dust with each blow, another carries planks past, the hoist swings its beam
and the camp fire smokes. Once the house is built, the chimney smokes, the flag waves, butterflies visit the flowers
and the windows and lanterns glow. The house throws a long evening shadow.

- `0-today-then-stages.png`: today's workshop, then every stage (2x).
- `1-tall-stages.png`: portrait, every stage (2x).
- `construction-growing.gif`: the stages one after another.
- `construction-lv01/20/65/99.gif` and `construction-lv99-tall.gif`: the loops. `preview.html` has them all.

Run: `python3 mockups/construction-living/make.py`
