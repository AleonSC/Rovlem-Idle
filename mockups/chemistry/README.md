# Chemistry: design and mockup (nothing here is in the game)

A processing skill that makes things you use **on the monster**: weapon oils and bombs. Herblore stays the skill for potions you drink,
Arcana the one that turns items into others.

- `1-page.png`: the Chemistry page. You tip a flask at the bench, two crew work the benches behind you.
- `2-every-recipe.png`: all 19 recipes (nothing locked).
- `3-fight.png`: the Combat page with the new Belt button, the oil and bomb beside your plate, and a Fire Pot landing.
- `4-belt.png`: today's Potion belt window with two more rows, Oil and Bomb.
- `5-phone.png`: the page on a phone.

## How it works
- **Oil**: coats your weapon, arrows or staff for 300 attacks (10 to 20 minutes, like a combat potion). One at a time.
- **Bomb**: you throw one by yourself every 40 seconds of fighting, on top of your attacks. It can't miss. About 85 an hour. One kind at a time.
- Both refill from the bank on Auto and work offline, as potions do.

## Bombs (five a batch)
| Lv | Bomb | What it does | Needs | Makes | Time | XP/h | Sells |
|---:|---|---|---|---:|---:|---:|---:|
| 12 | Smoke Pot | The monster misses its next attack | 5 Clay Pot, 3 Burnt Food, 1 Potash | 5 | 12.3s | 23.1k | 4 |
| 32 | Fire Pot | Burns for 40% of your max hit | 5 Clay Pot, 3 Coal, 3 Basic Bark | 5 | 16.6s | 39k | 8 |
| 44 | Shrapnel Bomb | Hits for 50% of your max hit | 5 Clay Pot, 3 Black Powder, 10 Iron Nails | 5 | 19.1s | 46k | 19 |
| 58 | Frost Bomb | 30% of your max hit, and 40% slower attacks for 10s | 5 Clay Pot, 4 Saltpetre, 2 Mint | 5 | 22.1s | 52.5k | 14 |
| 70 | Thunder Flask | 60% of your max hit and a stun | 5 Empty Vial, 3 Black Powder, 2 Quicksilver | 5 | 24.7s | 57k | 22 |
| 94 | Starfall Bomb | Hits for 80% of your max hit | 5 Clay Pot, 5 Black Powder, 3 Skyshard Ore | 5 | 29.8s | 64.3k | 30 |

## Weapon oils
| Lv | Oil | What it does | Needs | Makes | Time | XP/h | Sells |
|---:|---|---|---|---:|---:|---:|---:|
| 5 | Stinging Oil | Hits poison for 3% more damage | 1 Empty Vial, 3 Weeds, 1 Potash | 1 | 10.9s | 15.5k | 16 |
| 18 | Etching Oil | Monsters hit 4% softer | 1 Empty Vial, 1 Blue Vitriol, 2 Sand | 1 | 13.6s | 28.6k | 20 |
| 26 | Bane Oil | +4% accuracy and max hit on monsters not weak to your style | 1 Empty Vial, 1 Blue Vitriol, 2 Silver Ore | 1 | 15.3s | 34.8k | 30 |
| 40 | Venom Oil | Hits poison for 5% more damage | 1 Empty Vial, 1 Fang, 2 Potash | 1 | 18.3s | 43.9k | 67 |
| 54 | Strong Bane Oil | +7% accuracy and max hit on monsters not weak to your style | 1 Empty Vial, 1 Quicksilver, 1 Amethyst | 1 | 21.3s | 50.7k | 44 |
| 62 | Corroding Oil | Monsters hit 7% softer | 1 Empty Vial, 1 Quicksilver, 2 Blue Vitriol | 1 | 23s | 54.2k | 52 |
| 76 | Deathcap Oil | Hits poison for 8% more damage | 1 Empty Vial, 1 Fang, 2 Mushroom, 1 Quicksilver | 1 | 25.9s | 59.1k | 125 |
| 90 | True Bane Oil | +10% accuracy and max hit on monsters not weak to your style | 1 Empty Vial, 2 Quicksilver, 1 Diamond | 1 | 28.9s | 63.3k | 101 |

Bane oils do nothing on a monster already weak to your style, and even the best stays under what a real weakness gives (15%).

## Reagents (what the rest is made of)
| Lv | Reagent | Needs | Makes | Time | XP/h | Sells |
|---:|---|---|---:|---:|---:|---:|
| 1 | Potash | 2 Ash | 1 | 6s | 9k | 4 |
| 8 | Blue Vitriol | 2 Copper Ore | 1 | 7s | 15.4k | 6 |
| 28 | Saltpetre | 1 Compost, 1 Potash | 2 | 8.5s | 28.8k | 5 |
| 36 | Black Powder | 1 Saltpetre, 2 Coal | 3 | 9.5s | 33.3k | 5 |
| 46 | Quicksilver | 2 Silver Ore, 1 Blue Vitriol | 1 | 10.5s | 37.7k | 24 |

New for Crafting: the Clay Pot (1 Clay, Pottery & Glass, sells for about 2).

## Balance
Worked out with the game's own fight formulas, for all three styles, from bandits to titans, as kills an hour:

| | More kills |
|---|---:|
| Poison oils | 3%, 5%, 8% |
| Bane oils, on monsters not weak to you | 4-6%, 8-10%, 11-14% |
| Fire, Shrapnel, Frost, Thunder, Starfall | 4-9%, 4-13%, 3-8%, 5-15%, 7-20% |
| Best oil and best bomb together | 15-25% (up to 27% for low-level Sorcery) |

- A bomb every fight was tried first and dropped: it gave low levels 21% more kills because their fights are short.
- XP per hour is Herblore's, level for level; reagents give 80% of it. Coins are 0.9k to 3.8k an hour (Herblore 2k to 12k).
- It uses materials with few uses today: sand, copper and silver ore, coal, clay, burnt food, compost, ash, nails, gems, Skyshard Ore,
  and Hunter's fangs.

## The rest of the skill
Tools are Retorts, Bronze to Starsteel, with the standard shop upgrades. Ranks: Apprentice, Chemist (builds the Copper Still), Master.
Gloves at 99 give a 25% chance that a batch makes one more. An outfit, and a pet: Fizz the Salamander.

## The mockup
HTML laid out with the game's own styles, not a game capture; `chemistry.css` is what the page adds. All Chemistry art is a placeholder
(`python3 make.py` draws `art/`; `lab.py` has the laboratory), the Combat page comes from `../slayer/built.js`, and the save is made up.
`node shot.js` makes the pictures and lists text that is cut off on wide, 4:3 and phone screens. Five buttons are a squeeze in Combat's
bar: under 1300 px it drops the small value chips, at 4:3 the arrows too.
