# Construction's strip: one builder's yard

Status: approved and built (`Tools/ArtGen/art/build_strip.py`, `build_bench.py`; `8-built.png` is the game's own art, `built.py`). Nothing in the game reads this folder.

- **One yard for every recipe**, in the open air, following the time of day: a brick kiln, two sawyers on a log, the
  lumber rack, lamps, a carrier, the builders' tent and fire, Mortar the Badger digging.
- **Your own house goes up behind you**, at the same eight levels as the skill's living backdrop (1, 10, 20, 35, 50, 65,
  80, 99): ruin, footings, frame, walls, rafters, finished house, wing and well, tower with a flag.
- **Six kinds of work**, each in five steps: planks sawn off a log, bricks moulded, glass rolled out as it cools,
  furniture, doors, displays and the shack's repairs framed and boarded, hearths laid course by course, paintings and
  statues painted from the top down.
- **Made from the item's own sprite**, so a new recipe needs no art. Finished pieces stack up to five: boards, bricks, a
  rack of panes, or a hand cart loaded for the house (repairs leave no pile).
- Layout is the other strips': you at 3x, workers at 2x with a plate; on a phone a bigger crew is you, one worker and a tag.

`python3 mockups/construction-strip/make.py [1-7]` draws the pictures; `python3 mockups/construction-strip/page.py out.html`
makes the moving page. `yard.py` is the place, drawn on `Tools/ArtGen/art/thief_strip.py`'s kit.
