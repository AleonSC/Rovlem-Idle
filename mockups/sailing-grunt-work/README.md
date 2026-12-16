# Sailing grunt work ("Dock work"): mockup

A new **◆ DOCK WORK ◆** group on the Sailing page, under the three voyage groups (folded here). Chores like Farming's
and Husbandry's, but in every rank: the menial side of the job you hold.

- `grunt-1-panel.png`: the panel. 12 chores in three tiers: Deckhand (harbour work for a wage), Skipper (upkeep of
  your skiff), Captain (upkeep of your ship). Locked ones are dimmed with a lock tag.
- `grunt-2-ideas.png`: the list with numbers, and three options for what makes chores worth doing:
  A wage + odd finds, B ship supplies that voyages use for +cargo, C a seaworthiness bar that speeds voyages.
- XP is set at 88% of the best voyage's xp/s at the same level. Sprites are placeholders (not from artgen yet).

Render: `node shot.js 2`.

## Option C: Seaworthiness (`index-c.html`, `node shot-c.js 2`)
The owner asked for option C to be mocked up.
- Each boat you own (Skiff, Ship) has a hull: shown as a pill in that rank's group header (no extra box; the owner
  rejected a separate Seaworthiness section). Every voyage (yours or the First Mate's) wears
  it 0.25%; that rank's upkeep chores mend it 2-3% each (Skipper chores the skiff, Captain chores the ship; Deckhand
  chores stay wage-only). A new boat starts at 100%.
- Bands: 75-100% Shipshape +10% voyage speed, 50-75% Sound +5%, 25-50% Worn ±0%, 0-25% Leaking −10%. Wear never
  stops a voyage. About 1 chore per 10 voyages keeps it Shipshape.
- `sea-1-shipshape.png`: skiff at 82% in the Skipper header, voyage cards show one speed chip, chores show "+2% hull".
- `sea-2-leaking.png`: skiff at 18% (red pill), voyages slowed; hovering the pill lists the bands.
