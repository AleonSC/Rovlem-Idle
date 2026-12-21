# Stealth bar on Thieving job cards (mockup, option A approved and built)

Approved 2026-12-21 (see DECISIONS.md): option A, built in `SkillPanel.NodeCard.BuildTheft` (`.stealth-bar` in skills.uss).

Owner asked 2026-12-21 for a stealth indicator on the job cards. Each job has a fixed perception; stealth (Thieving
level + proficiency on that job + stealth gear worn) at or above it means 100% success (never caught), and stealth past
it adds a chance of double loot (`Stealth.cs`, `TheftDef.Chance`).

- `0-today.png`: the card as built: "% success / Stature" line, stealth only in its hover.
- `A-bar-replaces-odds.png`: A, a bar filling with stealth toward perception ("STEALTH 88 / 161", success % at the
  right, red/gold/green); at perception it turns gold, "UNSEEN" with the double-loot bonus. Stature moves to its own
  line. Hover shows the sum.
- `B-bar-over-odds.png`: B, the same bar (no %) joined on top of today's line in one box.

Numbers: Thieving 52, +6 stealth gear, the live formulas. Render: `node shot.js 2`.
