# Divination: a gathering skill for energy (mockup, not approved)

You draw energy out of wisps into a jar. The four energies feed Arcana's slot enchants (`../arcana-enchanting`).

- `1-page.png`: the page. `2-every-wisp.png`: all 12 wisps. `3-places.png`: a scene per energy. `4-phone.png`: portrait.

| Lv | Wisp | Energy | Draw | Gives | Energy/h | XP/h |
|---:|---|---|---:|---|---:|---:|
| 1 | Dew Wisp | Vital | 6s | 1 | 600 | 10,200 |
| 8 | Cinder Wisp | Ember | 6.5s | 1 | 554 | 13,300 |
| 16 | Gloom Wisp | Shade | 7s | 1 | 514 | 16,500 |
| 25 | Fern Wisp | Vital | 8s | 1-2 | 675 | 18,900 |
| 34 | Vent Wisp | Ember | 9s | 1-2 | 600 | 21,200 |
| 43 | Grave Wisp | Shade | 10s | 2 | 720 | 24,100 |
| 54 | Heartwood Wisp | Vital | 11s | 2-4 | 982 | 27,200 |
| 62 | Magma Wisp | Ember | 12s | 3-4 | 1,050 | 28,500 |
| 70 | Veil Wisp | Shade | 13s | 3-5 | 1,108 | 29,600 |
| 80 | Rift Wisp | Astral | 15s | 1-2 | 360 | 31,400 |
| 90 | Star Wisp | Astral | 16s | 2-3 | 562 | 33,500 |
| 99 | First Light | Astral | 18s | 3-5 | 800 | 36,200 |

XP an hour follows Hunter's level for level. All numbers are placeholders until balanced.

**The surge**: one energy at a time gives 50% more (not more XP), then the next takes its turn every few hours. Astral joins at level 80.
"Follow the surge" (a check box) moves you to your best wisp of the surging energy by itself, offline too. Off, you stay where you are.

**Side sources**: monsters drop some energy at the usual 50-75% of the skill's rate; kills with a staff drop 50% more.

**Still to design**: pet, outfit, gloves, rank items, tools, whether foremen draw energy.

Built from the Hunter mockup's `page.js` with the game's own styles; `divination.css` is what the page adds. Wisps, energies, jars and the
lantern are placeholders (`python3 make.py`); the places are borrowed from Foraging and Combat. `node shot.js` renders and lists any cut-off text.
