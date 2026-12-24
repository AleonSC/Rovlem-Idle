# Combat: the strip and the monsters as drawers (picked 2026-12-24: "1 full, 2 fitted"; built)

Asked 2026-12-24: "redesign the strip under the animation bar ... a button on the bottom left of the animation bar to toggle that strip. I want it
to start toggled in view so the player never misses it and toggling it off is their choice"; and "I want the "route from town" box to be how the
player chooses the combat area they're in, but when they click it, the nodes slide out from under it in their own box rather than appearing as a
header section. Clicking the area icon will extend the combat nodes and then clicking it again retracts them".

- The pack button at the scene's bottom left slides the strip (Rotation, Style, Food, Gear) in and out from under the scene. It starts out.
- An area's icon slides its monsters out from under the route; again puts them away; another area's icon swaps them. The small arrow on the picked
  icon says which. The area's bar is gone: its name, flavour and lock reason are the first lines of the monsters' box.
- The strip is one bar of four cells and no longer scrolls away with the list. Upright it is one row (it was two).

The choices were: the strip full width with its numbers (picked) or small with names only; the monsters' box fitted to its cards (picked: more of the
area's scene shows) or full width.

Built: `built-*.png`, drawn by `node built.js` from the elements the game builds and only its own styles (it also lists any text that gets cut off, at
every screen size). The code is `CombatPanel.Bar.cs` and `CombatPanel.Route.cs`. `page.js` reads the game's styles too, so the mockup's own pictures are from
the day it was picked.

Claude's choices, not asked: the route's own fold arrow goes; the monsters start out, so a new player sees them; a hidden strip comes back when the
game is reloaded, as the eye button's list does (DECISIONS.md, 2026-12-23).

- `1-open.png` and `2-shut.png`: Claude's picks. `3-other-choices.png`: the small strip, the full-width box. `4-training-yard.png`: three
  monsters. `5-phone.png`: both out, strip hidden, both hidden.

With both out the first monster starts 63 px higher than today. Levels and hit chances are samples; areas and monsters are read from the game's content.

Run: `node shot.js` (also lists any text that gets cut off, at every screen size), `node bake.js out.html` (the clickable page as one file),
`python3 kit.py` (the pack icon, now `icon_pack` in `Tools/ArtGen/art/icons.py`). Based on `../combat-headers`.
