# Inscription's strip: one tower library

Status: approved and built (`Tools/ArtGen/art/scribe_strip.py`, `scribe_altar.py`, `WorkScene.cs`). Nothing in the game reads this folder.
`7-built.png` is the game's own art laid out with its numbers (`built.py`, run from the repo's root).

- **One room for every recipe**, following the time of day through its windows: a star gate behind the altar with a galaxy wheeling in it, a glowing rune circle in the floor with light standing off it, hovering crystals, lines of runes flowing through the air into the gate, a floating grimoire, an orrery, books that reshelve themselves, an owl (asleep by day).
- **No desk, no quill in hand** (the owner: "i want inscription to be more magical"): you conduct with open hands, the work hangs over a stone altar and the quill writes by itself, trailing light.
- **Only the work changes**, three kinds: glyph (the sign burns into bark), staff (runes climb it, the stone lights last), parchment (bark bleached into a sheet). All made from the item's own sprite, so a new recipe needs no art.
- **The recipe's colour lights the altar**: a magic circle turns behind the work, a smaller one on the floor. Glyphs used up by the recipe circle it.
- **Done:** a pillar of light and rings of runes, and it floats into the case beside the altar, which fills over five.
- Layout is the other strips': you at 3x, workers at 2x with a plate.

`python3 mockups/inscription-strip/make.py` draws the pictures; `python3 mockups/inscription-strip/page.py out.html` makes the moving page.
