# Action queue rework (mockup)

Approved 2026-12-17 (see DECISIONS.md), built in `QueuePanel.cs` / `QueuePanel.Editor.cs` and `Game.QueueGoals.cs`. Shows the queue panel in the banner kit with goal-based steps.

- **Goal + time cap**: every step has a goal and a time cap (the 24 h limit still counts caps). The step ends at
  whichever comes first. Goals: Time only, Level (skills), Count, Until found.
- **Count** picks what to count: actions (smelts, kills...), an item *gained*, or an item *used up* (processed).
  Quick amounts and "All mats" (as many as your materials allow).
- **Until found** picks any output or drop of the node/monster (chance shown) or "Any gear"; how many, and
  "Any" / "Only if new to me". The note gives the odds of finding it within the cap; the quick button raises the
  cap to a 90% chance.
- **Timeline**: one segment per step with its art, solid up to the expected finish, striped for the rest of the cap,
  with hour ticks; "expected done in".
- **Running card**: goal box (progress + time left) and time cap box side by side.
- **Rows**: one line each (goal chip, cap chip, estimate); Edit opens the editor inline.

`queue-1-overview.png`, `queue-2-count.png`, `queue-3-until-found.png`, `queue-4-thieving-gear.png` (Until found on a
Thieving job: stops at its stealth gear piece; one of a kind, so no "how many"). Render: `node shot.js 2`.
