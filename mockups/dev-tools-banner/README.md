# Dev tools, banner style (mockup)

The F1 dev window moved to the banner kit: a `Popup` with `Banner.Head` (framed gear, ◆ DEV TOOLS ◆ plank, F1 tag,
close box), a red DEV BUILD tag and a one-line reminder that dev actions never count.

- Always visible under the head: **Fast forward** (+1m … +1d) and **Infinite resources** as an OFF/ON `.seg`.
- Three `.tab`s instead of two plus a long button row:
  - `dev-1-items.png` **Items**: search, ADD/REMOVE seg, amount chips (1 … 1M), category chips (All, Logs, Bark,
    Ores …). Tiles are a `banner-well` with the bank count as a small gold tag on its corner and the name under it
    (fixes the count printing over the name). Items you have none of are faded.
  - `dev-2-skills.png` **Skills**: two columns of rows: skill well, name, career rank, a −/LV/+ stepper, Max, Reset.
    MAX ALL is the ribbon; Reset all is plain.
  - `dev-3-shortcuts.png` **Shortcuts**: the old button strip, grouped into dim cards (Economy, Progress, Tutorial)
    with a red-edged Danger card for the deaths, plus the debug readout.

Render: `node shot.js 2`.
