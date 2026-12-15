# Tutorial mockups

Approved by the owner (built: see DECISIONS.md). The tutorial is a starter quest ("First Day", 7 steps) with its own rules (Core/Tutorial)
and the quest dialogue look, plus one-time tips.
`tutorial-1-welcome.png`: a new profile meets Foreman Hale (quest dialogue, step diamonds, objective + reward,
Skip tutorial). The sidebar only lists what the player has met so far.
`tutorial-2-tracker.png`: working the step: a quest tracker card in the sidebar, a ◆ QUEST ◆ tag on the node it wants,
and Hale's reply as a toast.
`tutorial-3-tip.png`: a one-time tip the first time a system shows up (here proficiency), with a Wiki link; Mining
has just opened in the sidebar (NEW tag).
`tutorial-4-hand-in.png`: a step's goals met: the tracker turns gold ("Done! Talk to Hale") and the dialog is the
hand-in (your line, the goals done, the reward, the hand-in button).
The first three use the `npc_guard` sprite as a placeholder. Render: `node shot.js 2`.
