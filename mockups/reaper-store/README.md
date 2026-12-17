# The Reaper's Hall (souls store)

Approved and built (2026-12-17). Opened by the quest Beyond the Tear (beat the Titan at the Threshold, meet the Reaper).
A sidebar entry under Activity, "Reaper's Hall", with your soul count.

**Souls:** after the quest, every kill gives one soul per armour tier of the monster (Goblin 1, Wraith 5, Rift
monsters 7). They show in Gains like loot.

- `store-1-hall.png`: the hall. Left: the Reaper, how souls come in, last hour's souls, and selling souls back
  (1 soul = 40 coins). Right, two columns:
  - **Boons** (used up): Mark for Death 500 (rare drops ×2 on one monster for 100 kills), Reaper's Hunger 300
    (+10% combat XP for 1 hour of fighting), Borrowed Time 250 (live through one killing blow, hold 3).
  - **Protection**: Soul Ward 800 (your next death he takes nothing, hold 1), buy back the piece he took with souls
    (here 420) instead of 25% of its value in coins.
  - **Relics** (one each, for good): Reaper's Scythe 20,000 (two-handed Melee, worn at 95), Gravecloth Hood 6,000
    (cosmetic), Hall portrait frame 3,000 (cosmetic), Lantern Shade 30,000 (pet, +3% combat XP). Each shows how far
    your souls are toward it.
- `store-2-mark.png`: Mark for Death's picker: monsters you have fought, each with its rarest drop and the chance
  before and after. One mark at a time; a new one replaces the old.

Prices assume about 280 souls an hour fighting in the Rift: a boon is 1-2 hours, the scythe about 70 hours, the pet
about 100. The sprites (`soul`, `mark`, `hunger`, `hourglass`, `ward`, `scythe`, `hood`, `pet_shade`,
`frame_grave`) are placeholders from `sprites.py`; the real ones go through `Tools/ArtGen`.
Render: `node shot.js 2`.
