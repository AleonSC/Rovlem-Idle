# Tutorial guide mockups

Approved and built (`Widgets/TutorialGuide.cs`, `GameScreen.Tutorial.cs`; see DECISIONS.md). The tracker shows the
goals as a checklist; the mockup's "Open Mining" row is left out (the pointer says it).

The tutorial points at the one thing to click next: a soft gold glow around it (breathes slowly) (sidebar entry, node card, tracker)
and a gold "◆ DO THIS" pointer with an arrow. The tracker lists the step's sub-goals (done green, current gold),
and the glow moves as each one is done. Nothing is blocked or dimmed: the player can still click anywhere.
- `guide-1-sidebar.png`: step 2 accepted while still chopping: Mining (NEW) glows in the sidebar.
- `guide-2-node.png`: on Mining: the Copper Rock card glows, "START HERE".
- `guide-3-next-goal.png`: 5 copper done: the glow jumps to Tin Rock.
- `guide-4-hand-in.png`: all goals met: the glow moves to the tracker, "TALK TO HALE".
Builds on `../tutorial` (tutorial.js). Render: `node shot.js 2`.
