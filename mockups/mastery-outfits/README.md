# Level 99 outfits (mockup)

Asked 2026-12-22: "mockup a character cosmetic for 99 in each skill as an unlock", "an outfit". Not built.

- `1-all-outfits.png`: one outfit per skill (23), each with its trade's tool. All share gold trim as the 99 mark.
- `2-appearance.png`: Appearance → Character. Outfit gets an Everyday / Mastery switch; locked ones are dimmed with your level.
- `3-unlock.png`: the pop-up on reaching 99.
- `work.gif`: four of them in the game's own work clips.

Proposed rules: free, unlocked by reaching 99 (so anyone already at 99 has it), look only. Colours are fixed except skin.
The tool is an extra Weapon choice while the outfit is worn. Called "mastery outfits" because the shop's
"skilling outfits" (+5% XP gear) already exist.

Not done: side views for the other 19, the portrait layout, the tools' own picker icons (the skill icon stands in).

Rebuild: `python3 gen.py && python3 sides.py && python3 data.py && node shot.js`. Pixels are in `outfits.py` and `sides.py`.
