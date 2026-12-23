# Combat: headers and area picker you can read (mockup, not built)

Asked 2026-12-23: "the headers are hard to see in combat and the area selection as well. also, can you make the "area/dungeon" buttons
centered and clean up the ui in minor ways?" The titles and area names sit straight on the area's scene, in the accent and dim text
colours, so how well they read depends on the scene and the player's own colours. Shown in the owner's: navy, sand text, grey accent.

- `0-today.png`: as it is.
- `1-option-a.png` (Claude's pick): the route and the area's name on solid bars, as the group headers on skill pages.
- `2-option-b.png`: titles on wooden planks and a dark plate under each area; more of the scene shows.
- `3-slayer-task.png`: A with a Slayer task: the tabs stay centred, the task sits at the right.
- `4-phone.png`: upright: today, A, B.

In both options:
- Areas / Dungeons centred.
- Locked areas say "14 / 20 kills", with a small bar under the one being opened.
- The area's flavour line sits right under its name.
- Gear's three chips stay on one line; ROTATION, STYLE, FOOD and GEAR are a little bigger and brighter.
- Monster cards: "+ Queue" moves beside FIGHT, so names stay on one line.

On a 4:3 screen a long Slayer task is shortened with "..." (today it fits); its count always shows.

The pictures are HTML laid out from the game's own styles, not a game capture. Your outfit, hit chances and the Slayer task are samples.
`both.uss`, `a.uss` and `b.uss` hold the changes. Run: `node shot.js` (also lists text that gets cut off and isn't today).
