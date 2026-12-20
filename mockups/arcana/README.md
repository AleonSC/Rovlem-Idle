# Arcana (non-combat magic) mockup

Approved 2026-12-20 and built (`ContentDb.Arcana.cs`, `Core/Skills/Wells.cs`). Arcana is the utility magic skill (Sorcery is the combat one). Spells cost glyphs
from Inscription and come in two groups:

- **Wells** (`arcana-1-wells.png`): each cast adds to a big store (cap) for another skill, which drinks from it while
  it works, offline too. Hydrate Plots (Lv 1): 1 Water glyph → +20 water, cap 6,000; each growing plot drinks 1 a
  minute; watered crops grow 20% faster and give +10%. Kindle the Forge (12, Smithing), Quicken Roots (22, herbs and
  trees), Fair Winds (30, Sailing), Scrying (45, Cartography).
- **Alchemy** (`arcana-2-alchemy.png`): pick a recipe for the Alchemy Circle; it idles like any node until a material
  runs out. Copper to Tin (20), Sand to Glass (22), Logs to Coal (25), Bones to Compost (28), Iron to Silver (40),
  Silver to Gold (55).
- `arcana-3-farm-water.png`: the water store shown on the Farming panel (sketch; the real farm scene stays).

Skill icon, spell icons and the backdrop are placeholders drawn by `sprites.py`; real ones go through `Tools/ArtGen`.
Render: `node shot.js 2` (HTML in `index.html` + `arcana.js`).
