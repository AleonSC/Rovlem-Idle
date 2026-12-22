# Sailing's backdrop redrawn in living light (mockup)

Built in game: `art/sail_light.py`, `sail_places.py`, `sail_vessels.py`, `living_sailing.py` and `voyage.py`. There dawn and dusk
light come from the game's own sunrise (right) and sunset (left). The old art behind picture 0 is gone, so `make.py 0` no longer runs.

Sailing's first living light (`mockups/sailing-living`, in game) only lit the old art, so most voyages were a bare horizon
over flat water. This redraws all of it: every place, all five vessels, the pier and the water.

- Twelve places: the harbour and one per voyage. Chart the Waters, Trade Route and The Firmament get their own (today they borrow another's).
- The water mirrors everything over it: land, sky, lamps, the sun or moon's path and your vessel.
- Light comes from the sun or moon's side; windows, lanterns and lighthouses glow after dark.
- Each place has its own life: a mill wheel, dolphins, a whale, a smoking volcano, floating lanterns, tentacles and lightning.
- Portrait gets each voyage's own place (today: one open sea for all).

Pictures: `0-today-vs-new.png`, `1-every-place.png`, `2-times-of-day.png`, `3-phone.png`, `moving-*.gif` (4 s loops).

In game the drifting clouds, the moving sun and moon, casting off and the slide between places would stay as they are
(SailingBackdrop draws them), so the clouds and the sun or moon here are stand-ins. The panel dims the scene behind the cards.

Run: `python3 mockups/sailing-backdrop/make.py [0-4]` (Pillow, numpy)
