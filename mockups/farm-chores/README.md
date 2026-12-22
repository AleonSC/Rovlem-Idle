# Farming: a bar for each chore

Approved 2026-12-22 and built (`WorkScene.cs` strip mode, `art/farm_chores.py`, `art/chore_poses.py`). The plot strip's living farm (`mockups/farm-strip`) for the seven chores. Each gets its own place and
its own motion; today all seven stand on one backdrop and swing the hoe.

| Chore | Place | Motion |
|---|---|---|
| Pulling Weeds | overgrown field, potting shed, barrows | kneel, tug, rip the weed out by its roots |
| Sift Weeds | barn yard, bales, hens | shake the sieve, toss, a seed drops out |
| Tilling Soil | ploughed field, crows | hoe turns the furrow |
| Gathering Water | ponds, willow, duck | haul the bucket up hand over hand |
| Planting Seeds | sown rows, scarecrows | cast seed from the bag, sprouts follow |
| Mending Fences | pasture with gaps, cows, sheep | hammer lifts the loose rail level |
| Picking Vegetables | cabbage rows, glasshouse, bean poles | pick one, toss it in the crate |

Plates under each worker are their own swing (gold = you). The sun and clouds would move with the game's day, as on the
plot strip; they stand still here. Render: `python3 make.py`.

- `1-before-after.png`, `2-all-seven.png`, `3-full-crew.png` (you and 4 workers), `4-phone.png`, `5-all-moving.gif`
- `6-built.png`: the built art at the game's own layout numbers (`python3 mockups/farm-chores/built.py` from the root).
- `7-closer.png`: chores and plots as close as Mining, as the owner asked after `6-built.png` (`python3 mockups/farm-chores/closer.py`).
