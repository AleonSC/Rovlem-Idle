# Quest steps: the strip over the list (mockup)

The five quest steps with a place of their own (`mockups/quest-backdrops`) still show the last thing you worked on in the animated
strip at the top (the first time, the skill's first: the Flax Patch, the Farmer, a Copper Rock). Here each gets its own.

- `1-today-vs-new.png`, `2-with-workers.png`, `3-phone.png`, `4-what-happens.png`, `5-by-the-hour.png`, `6-moving.gif`

| Step | You | Every fifth go |
|---|---|---|
| Wade the Hollow Reeds | waist deep, cutting reeds off a green lantern nobody holds | it floats away and the reeds close |
| Slip past the Lightkeepers | behind a crate; freeze when its lamp comes round | the sack is full |
| Follow the Feathers | picking feathers off a burrow by the old mill | eyes open in it, then new feathers drift down |
| Stake out the Coop | in the straw, lifting coins off Grubb and his sack | the sack is full |
| Dig up Fallen Starstone | breaking a shard up with the pick | its light goes home to the rift and another falls |

Same look as the skills' strips: you at 3x, hired workers at 2x with a plate, the usual tools, baskets and sacks. Follow the Feathers
goes by the time of day; the other four are always at night, as on their pages. The +1s are stand-ins for the step's real finds.

`places.py` draws the places, `work.py` you and what you work, `make.py` lays them out with the game's numbers (not a game capture).
Run: `python3 mockups/quest-strip/make.py` (a few seconds). Built since: `built.py <folder>` draws the same from the game's art.
