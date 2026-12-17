# Construction and Home (mockup)

Construction is a mostly cosmetic processing skill: it builds furniture, and you arrange it in your own house. A few
pieces (Displays) have effects.

- `home-1-view.png`: the top-bar **Home** button opens your house any time (the current action keeps running). The
  room is a side-on strip like the work scene, with room tabs, what your home gives, and a map of rooms joined by doors.
- `home-2-edit.png`: **Edit room**: a grid of wall and floor cells; drag furniture from the tray (filter chips), green
  fits, red is blocked. Placing is free; pieces go back to the tray. A door on a side wall opens a new room.
- `home-3-ribbons.png`: the **Ribbon Board** (Display, 3 pegs). Each monster drops its ribbon (about 1 in 500 kills,
  one each); hung on a board it gives +5% damage to that monster. A Grand Ribbon Board (Construction 60) has 6 pegs.
- `home-4-construction.png`: the Construction skill page: materials (Oak Plank, Iron Nails, Brick, Window Pane), then
  furniture recipes. What you build goes to the Home tray.

Open questions: ribbon strength (+5%) and drop rate (1 in 500); which other Displays to add (pet portraits, mounted
fish, gear busts); room unlocks (Cellar 30, Upstairs 50); Construction's workplace and rank names.

Sprites are placeholders from `sprites.py`; the real ones go through `Tools/ArtGen`. Render: `node shot.js 2`.
