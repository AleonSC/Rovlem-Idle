# Mix and match outfits (mockup, not built)

Asked 2026-12-23: "separate the current cosmetic character outfit into different parts ... so players can mix and match?", then "Mock up four parts".

- `1-mixes.png`: twelve mixes of the 34 outfits, cut into head, body, legs (with boots) and hands.
- `2-appearance.png`: Appearance → Character. Full set / Head / Body / Legs / Hands tabs; what you wear per part under the portrait.
- `work.gif`: six mixes in the game's own work clips.

Proposed rules:
- An outfit you own (bought, or level 99) gives all its parts. Prices and unlocks stay. Full set puts on all four.
- A robe covers the legs and keeps its own boots, so the 9 robes give no legs part (25 legs, 34 of everything else).
- A golden tool is offered while any part of its mastery outfit is worn.
- Colours stay one per kind (one Tunic colour for every cloth part, and so on).

Checked: all 34 full sets put back together equal the game's portrait pixel for pixel, and no mix runs out of the picture.

To build: the game ships each outfit pre-drawn in every clip, which can't cover the mixes, so it has to put the parts
together itself (`PlayerLook`). `parts.py` `CUTS` has where each portrait is cut; the side view needs no new art.

Rebuild: `python3 gen.py && node shot.js` (writes `data.js` and `art/`).
