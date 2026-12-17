# Farming: compost bin (+25% harvest)

Approved 2026-12-17 (option B) and built (`CompostBar`, `Composting.cs`); the per-plot toggle became one line saying
whether the planting uses compost (Auto-compost decides). Junk becomes compost in a bin on the Farming page: 5 Weeds or 3 Burnt Food = 1 compost
(instant, no XP). Planting with compost gives that harvest +25% crops (one compost per planting). "Auto-compost" uses
one on every new planting while you have any; each empty plot's seed picker also has a Compost / None toggle.
Composted plots show a green COMPOSTED tag on their art and the bigger harvest range.

- `compost-a-card.png`: **A, bin card.** The bin is the first card in the field's row (art, compost ready, Add
  buttons per junk, Compost all, Auto-compost).
- `compost-b-strip.png`: **B, bin strip.** A slim bar under the field head (like the foreman bar), so plots keep
  their full row.

Sprites `compost.png` and `compost_bin.png` are mockup drafts (drawn in `/tmp`, not in ArtGen yet). Render: `node shot.js 2`.
