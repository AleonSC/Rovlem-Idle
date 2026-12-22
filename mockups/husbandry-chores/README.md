# Husbandry's barn chores as living strips (approved and built: `art/barn_strip.py`, `art/barn_poses.py`, `WorkScene.cs`)

The five barn chores in the style of the farm, forest, mine and thieving scenes. Before, they all shared one still barn wall
and one pitchfork swing (`Anim/bg_husbandry`), whatever the job.

- A place each, following the time of day: Mucking Out = stable yard with horses looking out; Carrying Hay = hay barn,
  ricks and stooks; Collecting Eggs = painted coops, sunflowers, a cockerel; Brushing Horses = white-railed paddock with
  horses running; Shearing Sheep = stone fold, woolly sheep waiting on the left, shorn ones leaving on the right.
- A motion each, and every go moves the job on; the 5th finishes it and a new one starts: the barrow fills, the cart is
  loaded, the basket fills with eggs, the horse goes from muddy to shining, the sheep loses its fleece strip by strip.
- You at 3x, hired workers at 2x with a plate (loot and progress), as the other strips. On a phone the crew overlaps.
- Look only: no times, xp or loot change. The pens' scene stays as it is.

`1-before-after.png`, `2-every-chore.png`, `3-full-crew.png`, `4-phone.png`, `5-a-job.png` (each job start to finish),
`6-moving.gif` (work at double speed). "Today" is laid out from the game's art, not a game capture. Remake from the repo's root:
`python3 mockups/husbandry-chores/make.py` (`places.py` draws the places).
Built with small changes: eggs always come from the top left nest, so the arm meets it. `7-built.png` is the built art at WorkScene's numbers (`built.py`).
