# Quest steps: places of their own (mockup)

**Built** on 2026-12-23: `Tools/ArtGen/art/living_quests.py`, shown by `SkillPanel.NodeScene` and `SkillPanel.LivingSpots`; with Living
light off, a still of each.

While you work a quest step on a skill page, the page keeps the skill's usual room (wading the Hollow Reeds shows Foraging's
tent). These five steps happen somewhere, so each gets its own place behind the cards. Same size and style as the plants'
and jobs' places: 432x150, 4 s loops, 45%.

- `0-today-vs-new.png`: today (left), new (right). `1-in-page.png`: the reeds behind the cards. `2-every-page.png`: all five
  pages, today and new. `<node>.gif` / `preview.html`: the loops.

| Step | Quest | Place, and what moves |
|---|---|---|
| Wade the Hollow Reeds | The Lantern in the Reeds | green lanterns bobbing with nobody holding them, the drowned lighthouse, Tobin's cold lantern |
| Slip past the Lightkeepers | The Lantern in the Reeds | inside the lighthouse: lamp-headed Lightkeepers walk the stair over black water |
| Follow the Feathers | The Hen Thief | feathers up a lane to the old mill, eyes blinking in the burrow |
| Stake out the Coop | The Hen Thief | seen from the straw: Odda's coop by night, the shrimp trail, Grubb and his sack |
| Dig up Fallen Starstone | The Hollow Star | the Spire's slopes: shards leaning towards the rift, Seren's camp |

Left as they are: Read the Lantern's Glyphs, Ward the Lantern, Inscribe the Star Binding and Forge the Star Anchor (done at your
own bench, so the skill's room fits) and Chart the Rift's Edge (Cartography's page is its map).

The page is HTML laid out after the game's styles, not a game capture; its work bar and gains are stand-ins. Wide only: no
upright versions for phones.
Run: `python3 make.py` (20 s), `node shot.js`, `python3 make.py grid`.
