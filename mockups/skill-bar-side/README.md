# Skill bar side (mockup)

**Built with bottom B** (owner's pick, 2026-12-23): `GameScreen.Bar.cs`, `Core/Util/SkillBarFit.cs`. On one line, Gains shows two rows.

Asked 2026-12-23: a landscape-only setting for which side the skill bar is on: left, right or bottom.

- `1-setting.png`: Settings → General → "Skill bar": Left (today, the default), Right, Bottom. The row hides while the screen is upright.
- `2-right.png`: today's bar on the other side. Rows read the same way; only the edge and the hide button swap sides.
- `3-bottom-a.png`: **A, every icon.** One line, everything one click away as today: level and XP under each skill, names on hover
  (hold on a phone). 86 px tall. Gains floats above it.
- `4-bottom-b.png`: **B, sections.** A tab per section, then its entries with names and bigger targets. Another section takes a
  second click. 98 px tall. Profile, Queue and Gains stay in the bar.
- `5-phone-a.png`: A on a phone held sideways.
- `6-growth.png`: both bars today, with 5 and with 20 more skills, and on a 4:3 tablet. `7-bottom-a-20-more.png`, `8-bottom-b-20-more.png`: whole screens.

**Room for new skills** (asked: "i want the bottom ones to accomodate for new skills in the future"). One rule for both looks, worked out from
the content list, so adding a skill needs no layout work: one line while everything fits, a second line once it doesn't (118 px tall), sideways
scrolling only past that. In A the levels move onto the icons and each section wraps in itself; in B the cards become the side bar's rows, and the
fullest section decides, so the bar keeps its height when you switch tabs. New skills fit before anything scrolls (dealt over the sections,
`node shot.js fits`):

| Screen | A | B |
|---|---|---|
| 16:9 desktop | 25 | 20 |
| Phone (19.5:9) | 26 | 31 |
| 16:10 | 19 | 13 |
| 4:3 tablet | 8 | 2 |

The top bar never changes. Upright phones keep their tabs. Levels are made up; the hide button is drawn, not wired.

`index.html` is the working version (pick a side in Settings or under the page). Render: `node shot.js 2`; `python3 make.py out.html`
writes it as one file.
