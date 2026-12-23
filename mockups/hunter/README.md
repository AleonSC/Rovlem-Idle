# Hunter: design, and the page mocked up (all of it is in the game)

The owner took the design below as the base for the page on 2026-12-23, then changed how its gear is made: a lot of certain
materials and maybe a rare drop, no trophies. Trails, alphas and trophies went with that. Bait stayed, as the right food for each beast
to catch it quicker. The owner approved the page and the design with "Build Hunter part 1" on 2026-12-23; all three parts of the build
order at the end are in the game.

- `1-page.png`: the Hunter page. You hide behind a bush with the rope while the beast comes to the trap. The bait slot is top right of
  the scene, like Thieving's tea and Farming's compost. Bait is ticked for the Great Bear only.
- `2-every-beast.png`: all 13 beasts with their loot open (level 99, so nothing is locked), with bait off as it starts.
- `3-places.png`: the five hunting grounds.
- `4-phone.png`: the page on a phone.

It is a skill page as it is today. New on a card: the bait line (a check box, what the beast likes, how many you hold, a green
time while it's quicker) and the gold rare-drop line in the loot.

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

## Bait

Each beast likes one bait. With it, catches take **20% less time**; without it, hunting goes on at normal speed.

- **Off until you tick it.** The check box on a beast's card turns its bait on or off, and the game remembers it for each beast. The
  slot in the scene is the same switch for the beast you're hunting, grey while off.
- One bait lasts 5 catches. Out of bait: the box stays ticked and picks up again when you have more.
- It works offline until it runs out. Your trappers don't use it.
- All of them are things the game already has. Apples and Moonmelons are in no recipe today.

| Beast | Bait | From | Catch | Bait an hour |
|---|---|---|---:|---:|
| Wood Pigeon | Weeds | Farming 1 | 5.5s → 4.4s | 164 |
| Wild Hare | Cabbage | Farming 15 | 14.5s → 11.6s | 62 |
| Red Fox | Egg | hens, Husbandry 1 | 17s → 13.6s | 53 |
| Wild Boar | Potato | Farming 1 | 15s → 12s | 60 |
| Mountain Ram | Wheat | Farming 25 | 16.5s → 13.2s | 55 |
| Mire Crocodile | Raw Duck | Cooking 10 (butchering) | 22s → 17.6s | 41 |
| River Beaver | Willow Logs | Woodcutting 30 | 19s → 15.2s | 47 |
| Musk Deer | Apple | Farming 60 | 20s → 16s | 45 |
| Dire Wolf | Raw Goat | Cooking 40 (butchering) | 24s → 19.2s | 37 |
| Great Bear | Raw Salmon | Fishing 40 | 25s → 20s | 36 |
| Snow Leopard | Raw Mutton | Cooking 46 (butchering), or Mountain Rams | 31s → 24.8s | 29 |
| Sabrecat | Raw Yak | Cooking 72 (butchering) | 26s → 20.8s | 35 |
| White Stag | Moonmelon | Farming 50 | 28s → 22.4s | 32 |

With bait Hunter gives about 25% more XP and loot an hour than the table above, and finds rare drops sooner. That puts it ahead of
Foraging while the bait lasts; getting the bait is the price.

## Rare drops

Six beasts can drop one, each used in one piece of gear. Rolled on every catch, like Thieving's stealth gear: faster tools find them
sooner, and hours are at base speed.

| Beast | Drop | Chance | About one every |
|---|---|---:|---:|
| Musk Deer | Crowned Antler | 1 in 540 | 3h |
| Dire Wolf | Dire Pelt | 1 in 450 | 3h |
| Great Bear | Great Claw | 1 in 432 | 3h |
| Snow Leopard | Ghost Pelt | 1 in 348 | 3h |
| Sabrecat | Sabre Tooth | 1 in 554 | 4h |
| White Stag | Moonlit Antler | 1 in 643 | 5h |

## New materials

| Material | Sells for | Used for |
|---|---:|---|
| Horn | 20 | Bows and staves |
| Fur | 14 | Cloth (2 fur make 3 cloth; 2 cotton make 1), capes, sets |
| Fang | 40 | Arrows without bars |
| Musk | 45 | Stands in for sage, thyme or lavender, one for one, in incense and potions (not teas) |

## Gear

**Horn bows and staves** fill the missing tiers (there is no bow or staff at 30, 50 or 70 today). Same stats as the metal
gear of that level, and some shots use no arrow or glyphs.

| Wear | Bow (accuracy/max hit) | Staff | Made from | Hunting | Free shots |
|---:|---|---|---|---:|---:|
| 30 | 34 / 10 | 20 / 17 | 60 Horn | 0.3h | 10% |
| 50 | 48 / 14 | 28 / 24 | 150 Horn, 3 Titanium Bars | 0.7h | 15% |
| 70 | 62 / 19 | 38 / 31 | 300 Horn, 3 Starforged Bars | 1.1h | 20% |

**Barbed arrows** (60, 75, 90): 1 Fang, 1 log, 2 feathers make 10. Max hit is 20% under the metal arrow of that level, but
hits bleed for 4% more damage, so they come out about even. No starsteel.

**Capes, boots and gloves** (none exist for combat today). No stats, one effect each, any style. Hunting is the hours to catch the
materials at base speed; a rare drop usually turns up on the way or a bit after.

| Wear | Piece | Made from | Hunting | Effect |
|---:|---|---|---:|---|
| 10 | Harefoot Boots | 120 Leather Hide | 0.5h | Next monster comes 1s sooner (about 4% more kills early, 2% late) |
| 20 | Foxtail Cape | 150 Tanned Hide, 60 Leather Hide | 1h | 3% chance of double loot |
| 20 | Boar-Tusk Gloves | 200 Thick Hide, 50 Tanned Hide | 1.1h | First hit on each monster does +50% (about 7% more kills early, 3% late) |
| 40 | Crocskin Boots | 200 Bog Hide, 15 Fang | 1.2h | 4% less damage taken |
| 40 | Ramhorn Gloves | 250 Horn, 100 Thick Hide, 10 Titanium Bars | 1.6h | +2% critical chance |
| 60 | Golden Fleece Mantle | 1,000 Fur, **1 Golden Fleece** (Husbandry) | 2.6h (1.4h on bears) | 8% chance of double loot |
| 70 | Frostpaw Boots | 200 Frost Pelt, 300 Fur, 10 Starforged Bars, **1 Ghost Pelt** | 2.1h | Monsters attack 6% slower |
| 80 | Sabreclaw Gloves | 800 Fang, 300 Fur, 10 Starforged Bars, **1 Sabre Tooth** | 2.2h | Hits bleed for 5% more damage |
| 90 | White Stag Cloak | 1,500 Horn, 400 Fur, 250 Musk, **1 Moonlit Antler** | 2.5h | Heals 2% of the damage you deal |

**Armour sets** (wear 60). Same stats as Starsteel, Wyvern Hide and Arcane; the bonus needs all three pieces. Only the body takes the
rare drop, so the other two never wait on luck. About 2.5 hours of materials a set.

| Set | Style | Head | Legs | Body | Bonus |
|---|---|---|---|---|---|
| Bearhide | Melee | 300 Fur, 15 Fang | 600 Fur, 30 Fang | 900 Fur, 45 Fang, **1 Great Claw** | 8% less damage taken |
| Wolfpelt | Archery | 75 Fang, 100 Fur | 150 Fang, 200 Fur | 225 Fang, 300 Fur, **1 Dire Pelt** | +3% critical chance |
| Staghorn | Sorcery | 100 Horn, 20 Musk, 50 Fur | 200 Horn, 40 Musk, 100 Fur | 300 Horn, 60 Musk, 150 Fur, **1 Crowned Antler** | 15% of casts use no glyphs |

## Shop, ranks and the rest

- **Tools**: Bronze to Starsteel Trap, the usual five upgrades at the usual bars and coins. Encyclopedia, crew (trappers),
  foreman and drills as every gathering skill.
- **Ranks**: Trapper, Tracker (40, with a Hunting Blind: Crafting 17, oak logs and thread), Huntmaster (60).
- **Level 99 gloves**: rare drops come 25% more often. **Outfit**: Trapper. **Level 99 look**: Beastmaster.
- **Pet**: Tuft the Lynx, "Tracks anything. Mostly dinner."
- Amethyst jewellery and Solenne's blessing cover Hunter too.

## What it eases

| Strained today | With Hunter |
|---|---|
| Hides: 29-63 an hour from monsters | 116-248 an hour for five of the ten |
| Starsteel: top arrows burn about 160-180 bars an hour of Archery | None with barbed arrows; Bearhide also saves the 9 bars of a Starsteel set |
| Herbs: 11-30 an hour from the whole field | 63 Musk an hour on top |
| Cloth: 500 an hour from the cotton bush | About 1,080 an hour from Great Bear fur |
| Titanium and Starforged Bars, Golden Fleece: hardly used | Each gets a new use |
| Apples and Moonmelons: no recipe takes them | Bait |

## Build order

1. The skill: beasts, bait, materials, shop, ranks, pet, horn weapons, barbed arrows. **Done** (2026-12-23).
2. The rare drops and the nine capes, boots and gloves. **Done** (2026-12-23).
3. The three sets. **Done** (2026-12-23).

New rules the game needs: bait, gear effects, a way to pick which arrow you fire (it always takes the best one now).
Leather keeps its 4s a hide, and barbed arrows take as long to fletch as metal ones.

## Changed since the audit

- Gear takes a lot of certain materials and, on the best pieces, one rare drop (owner). It took trophies before.
- Trails, alphas and trophies dropped with them (Claude's choice).
- Bait is now one specific food per beast for quicker catches, off until you tick its box (owner). It filled the trail before, with Burnt Food or Truffles.
- Blowpipe and Viper Gloves dropped: the horn bow fills level 30, and Sabreclaw Gloves carry the damage over time.
- The sets moved from 50 to 60, to match the level you catch those beasts.
- Fangs make their own arrows instead of replacing the bar in starsteel ones, which would have made cheap copies sell high.
- The first-hit bonus is +50%, not a sure critical: that came out at 25-45% more kills for a level 20-35 player.
