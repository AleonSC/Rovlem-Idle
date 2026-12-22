# Husbandry's living pen strip (approved and built: `PenScene.cs`, `Tools/ArtGen/art/pen_strip.py`)

Farming's plot strip (`mockups/farm-strip`) for the pens: the scene shows the pen whose tab is open, each slot a paddock
with its animal living in it. Before, it showed only the animal you tend, against a barn wall.

- Places: small = farmyard (henhouse, duck pond, hutches), medium = hill pasture, large = open range, breeding = nursery with a nest.
- Animals potter about, eat at their trough and sleep at night. The needs show: the trough empties, mud and flies when
  dirty, head down with a bubble for what they want, hearts when happy.
- Plate per slot: happiness over three bars (fed, fun, clean); green FEED / PLAY / GROOM when a need is under 35%
  (click to do it); gold MAXED; ANIMAL when empty; a lock and level when not open yet.
- Harvest: produce pops off every animal at once; in the breeding pen a baby turns up in the nest.
- Barn chores keep today's scene here; they could get bars of their own, as Farming's did.

`1-before-after.png`, `2-every-pen.png`, `3-harvest.png`, `4-phone.png`, `5-moving.gif`, `6-built.png` (the built
art laid out with PenScene's numbers: `built.py`). Animals and you are the game's own
sprites; "Today" is laid out from the code, not a game capture. Remake: `python3 mockups/pen-strip/make.py` (about 15 s).
