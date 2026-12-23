# Worn gear, redrawn (mockup)

Asked 2026-12-23: "do an audit for all the worn equipment and how they look on the player and in general and mockup some
improvements". Not built; no game file is changed.

## Audit

1. **One shape per slot.** All ten plate, leather and robe tiers (and every sword, shield, bow and staff made from logs or bars) share one
   silhouette, worn and as an icon; only the colour changes.
2. **Lookalike colours.** With one shape, some tiers are hard to tell apart: Duskite and Astralite, Iron and Titanium, Studded and
   Drakehide, Apprentice and Mystic.
3. **Behind the character.** The player was redrawn pixel by pixel on 2026-12-22; the gear is still the older flat blocks and covers it.
4. **Pose.** A mage's fist hides their face at rest. Hands stay bare in full plate. The feet's shadow gets the outline and turns into a black bar.
5. **Gear that never shows:** the 18 skilling outfits, the 18 skill gloves and Thieving's stealth gear (cape, boots, mask...).
6. **You never see yourself.** Worn gear is drawn only in the fight; the Gear window shows icons alone.
7. **Icons:** the ten helmets' plumes are cut off by the top edge.

## Pictures

- `1-plate.png`, `2-leather.png`, `3-robes.png`: all 30 sets today and new, with the level they are worn at. Metal, hide and cloth colours are kept.
- `4-rare-and-stealth.png`: rare drops and Thieving's stealth gear.
- `5-skilling-outfits.png`: the 18 skilling outfits with their level 99 gloves.
- `6-icons.png`: icons from the same shapes. Bodies and legs need a front view: one set per style is drawn, 27 to go.
- `7-fight.gif`: three fights, today against new.
- `8-gear-window.png`: you in the Gear window, in front of the area you fight in (desktop, phone). Its stats are made up.

Not drawn: training gear, the tier 0 weapons, jewellery.

## Build notes

Same layers, 48 px frame and frame counts as `art/fight_gear.py`. New: a hand in the body armour's glove, cape and boots layers, and new
rest poses (`kit.STAFF_AT`, `kit.melee_hand`). Skilling outfits in the work scenes need a rule for when a bought or level 99 Appearance outfit is on.

Rebuild: `python3 make.py`, then `python3 window.py <temp folder> && node shot.js <temp folder>`. Pixels: `plate.py`, `leather.py`, `robes.py`,
`weapons.py`, `extras.py`, and the front-view icons in `icons.py`.
