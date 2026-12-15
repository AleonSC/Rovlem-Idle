# Incense mockups (Devotion)

Approved and implemented (`Widgets/CenserBar.cs`, `Core/Devotion/Incense.cs`). Incense is part of Devotion and only helps Devotion.
- `incense-1-panel.png`: a **censer** bar between the scene and the pyres. One stick burns at a time and loses one burn per
  pyre action (offline too). **Auto-light** takes the next stick of the same incense from the bank when it runs out (like the potion belt's Auto-drink).
- `incense-2-recipes.png`: an **Incense** group in Devotion. Herbs + Ash (left over from the pyres) make the sticks.
- `incense-3-censer.png`: the censer popup: the lit stick, Auto-light, Put out, and the pick.

| Incense | Lv | Inputs | Effect (25 burns a stick) |
|---|---|---|---|
| Ash Cone | 5 | 4 Ash | +10% favor |
| Sage | 25 | Sage + 2 Ash | 20% chance to spare the offering |
| Thyme | 40 | Thyme + 2 Ash | pyres burn 10% faster |
| Lavender | 50 | Lavender + 3 Ash | +25% favor |
| Moonleaf | 60 | Moonleaf + 3 Ash | relics found twice as often |
| Glowcap | 80 | Glowcap + 4 Ash | 10% of each burn's favor also goes to every other god |
| Starbloom | 95 | Starbloom + 5 Ash | +40% favor and 20% to spare the offering (30 burns) |

Sprites are placeholders (`sprites.py`); real ones go through `Tools/ArtGen`. Render: `node shot.js 2` (builds on `devotion.js`).
