# Woodcutting tree scenes in living light (mockup)

Each tree's own forest (the scene that fades in while you chop it), with its theme and today's layout kept, drawn in
layers and lit per pixel, dithered (11 levels), as a 4 s loop:

- the far and near trees and the grass sway, more at their tops, with a gust rolling across;
- the theme's light shafts slant down and breathe, haze glowing in them, dappled light moving on the ground;
- Birch and Silverbark: every trunk is drawn under the crowns (the owner's call), not over them as today;
- the theme's own life: motes glinting in the shafts, drifting mist (willow, yews), blinking fireflies (royal oak,
  silverbark, old growth yew, elderwood), falling leaves (oak, maple).

The game already tints node scenes by the hour, so one loop per tree. Files: `0-today-vs-living.png` (today left, new
right; trees in the order of tree_scenes.TREE_IDS), `<tree>.gif`, `preview.html` (all 11 animated).
Run: `python3 mockups/tree-scenes-living/make.py`.

Built into the game (Tools/ArtGen/art/living_trees.py, played by SkillPanel.LivingSpots).
