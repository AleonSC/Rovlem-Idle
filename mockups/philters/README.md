# Philters: magical potions made with Arcana (design and mockup, not in the game)

Two sources of potions, each with its own job. The owner asked for this mockup on 2026-12-23; nothing here is approved yet.

- **Herblore: potions.** Steady boosts, as today. No change.
- **Arcana: philters.** They bend a rule instead of adding a boost. Each is **a finished Herblore potion + glyphs**, so Arcana gives Herblore's
  potions a second use instead of replacing them.

Pictures: `1-page.png` (a third group on Arcana's page), `2-philters.png` (all six, Needs open), `3-belt.png` (the belt, and its picker in two
rows), `4-phone.png`.

| Lv | Philter | Kind | What it does | Lasts | Made from |
|---:|---|---|---|---:|---|
| 57 | Storm | Combat | Leftover damage from a kill strikes the next monster | 300 attacks | Lavender Focus + 4 Storm |
| 64 | Mist | Combat | 1 in 8 enemy attacks passes through you | 300 attacks | Barkskin Tonic + 4 Steam |
| 70 | Mirror | Skilling | Your reflection does every 12th action free: no time, no materials | 200 actions | Thyme Haste + 5 Smoke |
| 77 | Midas | Skilling | What you gather also pays 20% of its price in coins | 200 actions | Moonleaf Fortune + 5 Magma |
| 84 | Void | Combat | Monsters fall at 10% HP | 400 attacks | Glowcap Fury + 4 Void |
| 92 | Star | Skilling | Pets, wish orbs and rare drops (under 5%) are 25% likelier | 300 actions | Starfruit Swiftness + 4 Soul |

## Rules
- **Same two belt slots** (one combat, one skilling): a potion or a philter, never both. No third slot, so no extra power stacked on top.
- A philter loses its potion's boost and lasts as long as that potion.
- Levels 57 to 92 fill the gap after Silver to Gold (55), Arcana's last recipe today.
- Auto-drink, offline play and "hired workers use none" work as for potions.
- Look: cut glass on a gold foot with a jewelled stopper and a glowing sign; Herblore's are plain corked flasks.

## When each one wins
- **Storm** is for weak monsters, **Void** for tough ones. How much faster kills come (hits per kill only, from a simulation of 40,000 kills):

| Hits a kill takes | 2.5 | 5 | 12 | 22 | 40 |
|---|---:|---:|---:|---:|---:|
| Storm | +26% | +13% | +5% | +3% | +2% |
| Void | +8% | +10% | +10% | +11% | +11% |

  Glowcap Fury (80) is a flat +8% max hit. At your own level a kill takes about 12 to 22 hits.
- **Mist** saves an eighth of the damage you'd take, so food lasts longer. Defence potions stop at Barkskin Tonic (20) today.
- **Mirror** is about 9% more done, best where materials are dear. Starfruit Swiftness (88) is still faster (+12%).
- **Midas** pays up to about 6,000 coins an hour on the best trees (Old Growth Yew), before the philters' own cost. Not worth it on cheap goods.
- **Star** brings a pet from 30 hours to 24 on average. Nothing else in the game speeds pets up.

## Numbers
Time, XP and price follow Herblore's own curve for the level, so neither skill trains faster than the other.

| Philter | Time | XP | XP/h | Inputs worth | Sells for |
|---|---:|---:|---:|---:|---:|
| Storm | 21.9s | 317 | 52,100 | 238 | 299 |
| Mist | 23.4s | 357 | 54,900 | 149 | 187 |
| Mirror | 24.7s | 392 | 57,100 | 232 | 291 |
| Midas | 26.2s | 433 | 59,400 | 362 | 453 |
| Void | 27.7s | 474 | 61,600 | 532 | 666 |
| Star | 29.4s | 521 | 63,800 | 592 | 741 |

## Left out
- **"Survive a killing blow"**: the Reaper's Borrowed Time and the Undying talent already do it.
- **More potion makers**: teas, incense, totems and wells are already timed boosts.

## For the owner to decide
- Is it fine that a philter speeds up pets and wish orbs (Star)?
- Is it fine that a philter pays coins (Midas)?

To check when built: Star lifts rare drops too, so run the side-income rules (CONTENT_RULES "Side sources") with it on.

HTML laid out with the game's own styles, not a game capture; the save is made up. `philters.css` is what it adds. The art is a placeholder:
`python3 make.py` draws `art/`, `node shot.js` makes the pictures and lists any text cut off on wide, 4:3 and phone screens.
