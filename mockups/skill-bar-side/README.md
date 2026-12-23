# Skill bar side (mockup)

Asked 2026-12-23: a landscape-only setting for which side the skill bar is on: left, right or bottom.

- `1-setting.png`: Settings → General → "Skill bar": Left (today, the default), Right, Bottom. The row hides while the screen is upright.
- `2-right.png`: today's bar on the other side. Rows read the same way; only the edge and the hide button swap sides.
- `3-bottom-a.png`: **A, every icon.** One line, everything one click away as today: level and XP under each skill, names on hover
  (hold on a phone). All 35 entries fit at 16:9; narrower screens scroll sideways. 86 px tall. Gains floats above it.
- `4-bottom-b.png`: **B, sections.** A tab per section, then its entries with names and bigger targets. Another section takes a
  second click. 98 px tall. Profile, Queue and Gains stay in the bar.
- `5-phone-a.png`: A on a phone held sideways.

The top bar never changes. Upright phones keep their tabs. Levels are made up; the hide button is drawn, not wired.

`index.html` is the working version (pick a side in Settings or under the page). Render: `node shot.js 2`; `python3 make.py out.html`
writes it as one file.
