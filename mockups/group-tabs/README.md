# Skill pages: the group headers as one row of tiles (mockup)

**A is built** (2026-12-27): `SkillPanel.Groups.cs`, `.group-tab` in `skills.uss`.

The folding headers on a skill page (Copper, Bronze, Iron...) become small buttons side by side. A click opens that group's
cards below and shuts the one that was open.

- `0-today.png`: today, 12 headers on Smithing, scrolling past the bottom.
- `1-option-a.png`, `2-option-a-another-open.png`: **A**, tiles with picture, name and how many are unlocked. The open one is gold
  with a ◆; a small anvil marks the group you're working in; a group with nothing unlocked is dark and says its level.
- `3-option-b.png`: **B**, pictures only (the name on hover), with today's header kept for the open group.
- `4-other-skills.png`: A on skills with 3, 6 and 12 groups. Charted Land gets the map icon, as it shared Core Ores' picture.
- `5-phone.png`: A held upright, six to a row.
- `6-built.png`, `7-built-phone.png`: the same page drawn with the styles now in the game (`tabs.css` left out).

The page is HTML laid out with the game's own styles, not a game capture. Names, levels, times and xp are the game's
(`data.js`); proficiency is made up. Run: `node shot.js`.
