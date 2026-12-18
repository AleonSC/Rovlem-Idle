# Devotion: the temple follows your patron god

Approved and built (`Tools/ArtGen/art/backdrop_devotion.py`, `SkillPanel.RefreshPatronBackdrop`). This is the skill backdrop behind the node list (`Art/Backdrops/devotion`), not the
work-scene strip.

One temple, the same layout for everyone: a round window high in the back wall, four pillars, hangings between them,
a statue on a plinth over an altar, two braziers, flagstones.
- **No patron:** plain grey stone, cold braziers, a blank statue (no face, nothing in its hands), grey sky in the window.
- **A patron:** the same temple re-dressed. The walls, the light and the brazier flames take the god's colours, the
  window shows their sky, the statue becomes them, and their things fill the hangings and the floor.

| God | Walls / light | Window | Statue | Hangings and floor |
|---|---|---|---|---|
| Solenne | warm sandstone, gold | sunrise | sun crown, a sheaf in her arms | sun banners; wheat sheaves, fruit baskets |
| Aurel | amber, gold | gold glow | gilded, a great balance overhead | coin banners; coin stacks, marble floor |
| Meridane | sea-green, cyan flames | moon over the sea | crowned, trident | fishing nets with shells; shallow water, kelp, shells |
| Varkhul | basalt, forge orange | molten glow | bearded, hammer raised, his anvil | chains; ingots, glowing cracks, sparks |
| Pellwick | purple, green flames | grinning moon | horned grinning mask, flipping a coin | lantern strings; dice, cards, coins |
| Korrath | blood red | red sun over spears | armoured, sword raised, shield | war banners; shields, spear racks |
| Morvaine | ash grey, cold green flames | pale moon, bare branches | veiled, skull face, cold-fire lantern | tattered veils; grave-candles, bones, ash |

- `patron-backdrops.png`: all eight at full strength (2x).
- `patron-backdrops-in-panel.png`: as the game shows it, at 20% behind the pyre cards.
- `patron-cycle.gif`: picking each patron in turn.
- `statue-glow.gif`: the statue's glow pulse (built art, full strength).
- `devotion_<god>.png`: the 432x150 art.

To build: each god's dressing goes into `Tools/ArtGen/art/backdrop_workshops.py` as `Art/Backdrops/devotion_<god>`
(plus blur), and `SkillPanel` swaps the backdrop and its blur when the patron changes.

Render (from the repo root, needs Pillow): `python3 mockups/devotion-patron-backdrop/backdrops.py`.
