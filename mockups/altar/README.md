# Altar mockups (Devotion: sacrifice)

Approved and implemented (`Widgets/AltarBar.cs`, `Core/Game.Altar.cs`). Husbandry's animals (items you buy in the Shop) can be **dedicated** to your patron
on an Altar in Devotion. The animal goes to the god's temple grounds (it isn't killed) and gives two things:
- **Favor**: a one-off burst for your patron (anything past the full bar is lost).
- **A Rite**: for a time, your patron's blessing works at Tier III whatever your favor (with the relic's boost if
  held). It runs offline too. Another dedication adds its time, up to 12h. The Rite only counts while that god is your patron.

Only animals in the bank can be dedicated; animals in pens stay put. The Altar opens at Devotion 20. A dedication
gives Devotion XP and has no relic roll.

| Animal | Husbandry Lv | Favor | Rite |
|---|---|---|---|
| Hen | 1 | 250 | 15m |
| Duck | 10 | 500 | 30m |
| Rabbit | 20 | 800 | 45m |
| Goat | 40 | 1,500 | 1h |
| Sheep | 46 | 2,000 | 1h 30m |
| Pig | 54 | 2,500 | 2h |
| Cow | 60 | 3,500 | 3h |
| Yak | 72 | 4,500 | 4h |
| Golden Ram | 85 | 7,500 | 8h |

- `altar-1-rite.png`: a Rite running (gold banner with its timer; the patron card reads Tier III with a RITE tag), and the Altar's animal cards.
- `altar-2-ready.png`: no Rite running yet.
- `altar-3-dedicate.png`: the Dedicate popup: favor before/after with the tier it reaches, the Rite time added (and what the 12h cap loses), and the red Dedicate button.

Also suggested but not drawn: Husbandry produce (eggs, milk, wool, truffles, hides, Golden Fleece) as extra pyre offerings.
Render: `node shot.js 2` (builds on `devotion.js` and `incense.js`).
