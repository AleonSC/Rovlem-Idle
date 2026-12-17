# Farming: Sift Weeds

Approved 2026-12-17 and built (`Skills/Sifting.cs`, `ContentDb.SiftWeeds`). Chances follow a 1/(i+3) weight over the
open crops, so the built numbers differ a little from the ones drawn here. A new Farm chores card, **Sift Weeds** (Farming level 3, 3.0 s, +10 xp): each sift uses 5 Weeds
and has a 25% chance of one seed. Only seeds for crops you can plant now (your level and the plot tiers you've
reached), and higher crops are rarer (shown for Farming 44: Potato 6%, Onion 5%, Cabbage 4%, Wheat 3.5%, Pumpkin
2.5%, Mint 2.5%, Sage 1.5%). New crops join the list as you level. Tree saplings never come from weeds. It works with
the queue, offline and workers like any recipe.

- `sift-1-card.png`: the Farm chores group with the new card (weeds held ×143, "25% chance of a seed").
- `sift-2-loot.png`: its hover card: each seed's chance per sift for you, and the 75% of sifts that give nothing.

`sieve.png` is a placeholder drawn by `sprites.py`; the real one goes through `Tools/ArtGen`. Render: `node shot.js 2`.
