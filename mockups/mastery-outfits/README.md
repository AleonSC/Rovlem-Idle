# Level 99 outfits (approved, built 2026-12-22)

Asked 2026-12-22: "mockup a character cosmetic for 99 in each skill as an unlock", "an outfit". Built: README "Mastery outfits"; the game's pixels are in `Tools/ArtGen/art/mastery_art.py`.

- `1-all-outfits.png`: one outfit per skill (23), each with its trade's tool. All share gold trim as the 99 mark.
- `2-appearance.png`: Appearance → Character. Outfit gets an Everyday / Mastery switch; locked ones are dimmed with your level.
- `3-unlock.png`: the pop-up on reaching 99.
- `work.gif`: four of them in the game's own work clips.

Proposed rules: free, unlocked by reaching 99 (so anyone already at 99 has it), look only. Colours are fixed except skin.
The tool is an extra Weapon choice while the outfit is worn. Called "mastery outfits" because the shop's
"skilling outfits" (+5% XP gear) already exist.

Rebuild: `python3 gen.py && python3 sides.py && python3 data.py && node shot.js`. Pixels are in `outfits.py` and `sides.py`.
