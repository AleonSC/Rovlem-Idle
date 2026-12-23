# Combat: headers and area picker you can read (built)

Asked 2026-12-23: "the headers are hard to see in combat and the area selection as well. also, can you make the "area/dungeon" buttons
centered and clean up the ui in minor ways?" The titles and area names sat straight on the area's scene, in the accent and dim text
colours, so how well they read depended on the scene and the player's own colours. Shown in the owner's: navy, sand text, grey accent.
The owner said "Build option A" the same day.

`built-*.png` are the page as built, laid out from the game's own styles by `page.js` (not a game capture; the outfit, hit chances and
Slayer task are samples): a new game, a locked area, and upright (plain, with a Slayer task, the longest header).

The mockup:
- `0-today.png`: as it was.
- `1-option-a.png` (built): the route and the area's name on solid bars, as the group headers on skill pages.
- `2-option-b.png`: titles on wooden planks and a dark plate under each area; more of the scene shows.
- `3-slayer-task.png`: A with a Slayer task: the tabs stay centred, the task sits at the right.
- `4-phone.png`: upright: before, A, B.

On a 4:3 screen a long Slayer task is shortened with "..." (it fitted before); its count always shows.

Run: `node shot.js` (also lists any text that gets cut off, at every screen size; `OUT=dir` writes there and adds more states).
