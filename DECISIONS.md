# Decisions

Choices the owner made, and why. Newest first. Claude adds an entry whenever the owner decides something
(picks between options, approves or rejects a mockup, sets a rule or a direction).

Entry format:

```
## YYYY-MM-DD: Short title
- Decision: what was chosen.
- Why: the owner's reasoning (their words where possible; "not given" if they gave none).
- Rejected: the other options, if there were any.
```

## 2026-12-15: Tutorial steps wait for a hand-in to Hale
- Decision: a tutorial step whose goals are met doesn't move on by itself; the player talks to Foreman Hale (tracker or dialog) and hands it in, then the next step's dialog opens.
- Why: "make steps wait until you talk to Hale, like the mockup" (the mockup's tracker said "Then talk to Hale").
- Rejected: steps finishing by themselves with the next dialog popping up.

## 2026-12-15: Tutorial is a starter quest; unreached systems are hidden
- Decision: build the approved tutorial mockup (`mockups/tutorial`): "First Day", 7 steps given by Foreman Hale (logs, ores, bars, shrimp, dummies, a sale, a farewell about offline progress), a tracker card in the sidebar, a ◆ QUEST ◆ tag on the card it wants, and one-time tips with a wiki link. It must be skippable. Sidebar entries the player hasn't reached are hidden, not shown locked.
- Why: not given (approved the mockup; "hide unreached systems"; "make it skippable as well").
- Rejected: showing unreached systems as locked entries; giving the tutorial to an existing quest NPC (not chosen; a new camp foreman was used).

## 2026-12-15: Shop group headers fold, closed by default
- Decision: the shop's group headers (Skill upgrades, Crew, Gear, Supplies) fold with a click and start collapsed; the open state is remembered per group.
- Why: not given.
- Rejected: none.

## 2026-12-15: Keep a decisions log
- Decision: record every owner decision in `DECISIONS.md` with its reasoning.
- Why: so the reasoning behind the game's direction is kept, not lost in chat history.

## 2026-12-15: Keep a changelog
- Decision: keep `CHANGELOG.md`, updated with every change.
- Why: one place to see what changed, without reading git history.
