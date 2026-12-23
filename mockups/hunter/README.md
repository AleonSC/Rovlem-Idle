# Hunter: design, and the page mocked up (waiting for the owner)

The owner took the design below as the base for the page on 2026-12-23. Nothing is in the game yet.

- `1-page.png`: the Hunter page. You hide behind a bush with the rope while the beast comes to the trap. Under it is the **trail**: 12
  paw prints of 10 minutes each up to the alpha, the bait slot on the left, the Trophies button on the right.
- `2-every-beast.png`: all 13 beasts with their loot open (level 99, so nothing is locked).
- `3-alpha.png`: an alpha is caught. The card stays until you close it.
- `4-trophies.png`: the Trophies button's window: pick the bait, see every trail, each trophy and what it makes.
- `5-places.png`: the five hunting grounds.
- `6-phone.png`: the page on a phone.

New on a beast's card: the trail bar, the trophies you hold, and an Alpha line in the loot. The rest is a skill page as it is today.

HTML laid out with the game's own styles, not a game capture. `hunter.css` is what the page adds to them. All Hunter art here is a
placeholder (`python3 make.py` draws `art/`), the picture behind the cards is borrowed from Combat and Foraging, and the save is made up.
`node shot.js` makes the pictures and lists any text that is cut off on wide, 4:3 and phone screens.

A gathering skill: pick a beast, set your traps, collect the catch. Slower than other gathering (a catch every 15-30s),
but each one gives something good. No fighting and no HP: Slayer stays the skill for killing monsters.

Numbers are at base speed, checked against the game's current rates. XP per hour follows Foraging's level for level, and
coins per hour sit inside the range of the other gathering skills.

## Beasts

| Lv | Beast | Place | Catch | Gives (per hour) | XP/h | Coins/h |
|---:|---|---|---:|---|---:|---:|
| 1 | Wood Pigeon | Meadow | 5.5s | 1,636 feathers | 10,000 | 1,600 |
| 6 | Wild Hare | Meadow | 14.5s | **248 Leather Hide**, 124 raw rabbit | 12,800 | 2,200 |
| 12 | Red Fox | Meadow | 17s | **212 Tanned Hide**, 79 raw chicken | 15,000 | 2,300 |
| 22 | Wild Boar | Woods | 15s | **240 Thick Hide**, 24 raw pork | 18,200 | 4,100 |
| 30 | Mountain Ram | Highlands | 16.5s | **218 Horn**, 33 raw mutton | 20,000 | 4,900 |
| 36 | Mire Crocodile | Marsh | 22s | **164 Bog Hide**, 16 Fang | 21,600 | 4,700 |
| 45 | River Beaver | Marsh | 19s | **379 Fur** | 24,500 | 5,300 |
| 55 | Musk Deer | Woods | 20s | 270 Horn, **63 Musk** | 27,200 | 8,200 |
| 60 | Dire Wolf | Highlands | 24s | **225 Fang**, 52 Fur | 28,000 | 9,700 |
| 66 | Great Bear | Woods | 25s | **720 Fur**, 36 Fang | 29,000 | 11,500 |
| 76 | Snow Leopard | Frostwild | 31s | **116 Frost Pelt**, 87 Fur | 30,500 | 12,800 |
| 88 | Sabrecat | Frostwild | 26s | **415 Fang**, 138 Fur | 33,200 | 18,600 |
| 99 | White Stag | Highlands | 28s | 771 Horn, 129 Musk, 129 Fur | 36,200 | 23,000 |

Hides come at 4x the rate of the monster that drops them. Monsters keep theirs. Troll, wyvern, drake and rift hides stay
combat-only.

## Trails and alphas

- Hunting a beast fills its trail. **Two hours** on the same beast brings its **alpha**: 20 catches' worth of loot and that
  beast's **trophy**, guaranteed.
- It fills by time, so faster tools don't speed it up (the same fairness rule as pets). Each beast keeps its own trail
  when you switch, and it fills offline too. Pigeons have none.
- **Bait** (optional, one lasts 10 minutes): Burnt Food fills the trail 20% faster, a Truffle 50% faster.

## New materials

| Material | Sells for | Used for |
|---|---:|---|
| Horn | 20 | Bows and staves |
| Fur | 14 | Cloth (2 fur make 3 cloth; 2 cotton make 1), capes, sets |
| Fang | 40 | Arrows without bars |
| Musk | 45 | Stands in for sage, thyme or lavender, one for one, in incense and potions (not teas) |

## Gear

**Horn bows and staves** fill the missing tiers (there is no bow or staff at 30, 50 or 70 today). Same stats as the metal
gear of that level, and some shots use no arrow or glyphs. Made like the wooden ones, from 6 Horn.

| Wear | Bow (accuracy/max hit) | Staff | Extra bars | Free shots |
|---:|---|---|---|---:|
| 30 | 34 / 10 | 20 / 17 | none | 10% |
| 50 | 48 / 14 | 28 / 24 | 3 Titanium | 15% |
| 70 | 62 / 19 | 38 / 31 | 3 Starforged | 20% |

**Barbed arrows** (60, 75, 90): 1 Fang, 1 log, 2 feathers make 10. Max hit is 20% under the metal arrow of that level, but
hits bleed for 4% more damage, so they come out about even. No starsteel.

**Capes, boots and gloves** (none exist for combat today). No stats, one effect each, any style. Each takes that beast's
trophy plus some of its hide, horn, fur or fang.

| Wear | Piece | Trophy from | Effect |
|---:|---|---|---|
| 10 | Harefoot Boots | Hare | Next monster comes 1s sooner (about 4% more kills early, 2% late) |
| 20 | Foxtail Cape | Fox | 3% chance of double loot |
| 20 | Boar-Tusk Gloves | Boar | First hit on each monster does +50% (about 7% more kills early, 3% late) |
| 40 | Crocskin Boots | Crocodile | 4% less damage taken |
| 40 | Ramhorn Gloves (+2 Titanium Bars) | Ram | +2% critical chance |
| 60 | Golden Fleece Mantle (+1 Golden Fleece) | Beaver | 8% chance of double loot |
| 70 | Frostpaw Boots (+2 Starforged Bars) | Snow Leopard | Monsters attack 6% slower |
| 80 | Sabreclaw Gloves (+2 Starforged Bars) | Sabrecat | Hits bleed for 5% more damage |
| 90 | White Stag Cloak | White Stag | Heals 2% of the damage you deal |

**Armour sets** (wear 60). Same stats as Starsteel, Wyvern Hide and Arcane. Each piece takes one trophy and some fur; the
bonus needs all three.

| Set | Style | Trophy from | Bonus |
|---|---|---|---|
| Bearhide | Melee | Great Bear | 8% less damage taken |
| Wolfpelt | Archery | Dire Wolf | +3% critical chance |
| Staghorn | Sorcery | Musk Deer | 15% of casts use no glyphs |

## Shop, ranks and the rest

- **Tools**: Bronze to Starsteel Trap, the usual five upgrades at the usual bars and coins. Encyclopedia, crew (trappers),
  foreman and drills as every gathering skill.
- **Ranks**: Trapper, Tracker (40, with a Hunting Blind: Crafting 17, oak logs and thread), Huntmaster (60).
- **Level 99 gloves**: trails fill 25% faster. **Outfit**: Trapper. **Level 99 look**: Beastmaster.
- **Pet**: Tuft the Lynx, "Tracks anything. Mostly dinner."
- Amethyst jewellery and Solenne's blessing cover Hunter too.

## What it eases

| Strained today | With Hunter |
|---|---|
| Hides: 29-63 an hour from monsters | 116-248 an hour for five of the ten |
| Starsteel: top arrows burn about 160-180 bars an hour of Archery | None with barbed arrows; Bearhide also saves the 9 bars of a Starsteel set |
| Herbs: 11-30 an hour from the whole field | 63 Musk an hour on top |
| Cloth: 500 an hour from the cotton bush | About 1,080 an hour from Great Bear fur |
| Titanium and Starforged Bars, Golden Fleece, Truffles, Burnt Food: hardly used | Each gets a new use |

## Build order

1. The skill: beasts, materials, shop, ranks, pet, horn weapons, barbed arrows.
2. Trails, alphas, bait, and the nine capes, boots and gloves.
3. The three sets.

New rules the game needs: gear effects, trails, bait, a way to pick which arrow you fire (it always takes the best one now).
Leather keeps its 4s a hide, and barbed arrows take as long to fletch as metal ones.

## Changed since the audit

- Blowpipe and Viper Gloves dropped: the horn bow fills level 30, and Sabreclaw Gloves carry the damage over time.
- The sets moved from 50 to 60, to match the level you catch those beasts.
- Fangs make their own arrows instead of replacing the bar in starsteel ones, which would have made cheap copies sell high.
- The first-hit bonus is +50%, not a sure critical: that came out at 25-45% more kills for a level 20-35 player.
