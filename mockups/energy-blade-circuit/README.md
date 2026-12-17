# Energy blade + circuit armour (mockup, approved and built 2026-12-17)

Built: `art/wardrobe.py` (outfits `circuit`, `sentinel`, weapon `blade`, `bloom`). `gen.py` is the pre-build mockup script. Look-only cosmetics for the character card (Appearance → Character), drawn with the real ArtGen wardrobe code
(`gen.py` patches `art/wardrobe.py` in memory; nothing is wired into the game).

- **Energy blade**: a new look weapon (`Blade` in the weapon toggle) with a colour row: azure, crimson, emerald,
  violet, sun. Grey hilt, coloured beam with a white-hot core.
- **Circuit armour**: two new outfits, a dark suit with glowing seams. *Circuit suit* (sleek, visor slit, chest
  chevron) and *Grid sentinel* (shoulder plates, crested helm, a glowing ring on the back). Glow colour is a new
  swatch row (cyan, ember, magenta, lime) that stands in for Tunic + Helm while worn.
- **Glow**: every glowing pixel gets a 4 px bloom in its own colour (alpha 190/120/60/25), lights the dark outline,
  and spills faintly onto dark pixels beside it. `4-glow-pulse.gif` shows it breathing (in game: a pulse on the
  portrait, like the moving cosmetics).

Files: `1-energy-blade.png`, `2-circuit-armour.png`, `3-matched-sets.png`, `4-glow-pulse.gif`.
Rebuild: `python3 gen.py` (art + gif), then `node shot.js 2`.
