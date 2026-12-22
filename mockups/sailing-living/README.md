# Sailing in living light, every scene (mockup)

Each scene Sailing's backdrop shows is lit per pixel by the sun or moon where it stands, at each look of the day
(night, dawn, day, dusk), as a 4 s loop. The scenes are the harbour you're moored at and the open sea of each voyage:
the harbour's far side (ferry), the fishing grounds, the sea lane, the coast, the islands, the river mouth, the far
isles and the edge of the map. The land is voyage.py's own drawing, so the scenes stay the same places.

What moves:
- The sky: clouds drift and the stars twinkle.
- The water: the sun or moon throws a glittering path down it, the swell's crests roll in rows, and the land and town
  reflect in it, wobbling.
- After dark: the town's windows and the lighthouse glow, and their lights shimmer on the water.
- Per scene: the far isles' mist drifts and the island palms bend. On the edge of the map, rain sheets down,
  whitecaps break and lightning flashes.

The vessel, its wake, the pier and its lamps, the lighthouse beam, the gulls and the dock chores stay
SailingBackdrop's own sprites over the loop; they're drawn in here for the preview. In game the loops would replace
the sky, harbour and sea layers. As today, the two looks the hour falls between would be blended, and each voyage
would slide its sea in.

- `0-today-vs-new.png`: today's harbour, then the new one (2x).
- `1-every-scene-day-dusk-night-dawn.png`: every scene at the four looks.
- `sailing-<scene>-<look>.gif`: the loops. `preview.html` has them all.

Run: `python3 mockups/sailing-living/make.py`
