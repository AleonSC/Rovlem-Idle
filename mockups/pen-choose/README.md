# Pen slot cards: equal height + one Choose box (Husbandry)

Approved and built (`Widgets/ChooseBox.cs`, `PenField`, `FarmField`, `CompostBar`). Render: `node shot.js 2`.

- `pen-1-equal-height.png`: every pen slot card has one fixed height whatever it holds (animal, empty, locked). The body
  under the art fills the rest and the bottom button (Tend / Unlock) sits on the card's floor.
- `pen-2-choose-popup.png`: an empty slot has a single **Choose an animal** box (the per-animal wells are gone). Clicking
  it opens a popup like the food / potion picker: a tile per animal of this pen in your bank with its count; an owned
  animal above your Husbandry level is greyed with a lock and its level tag. Rares show only once owned. Buy in shop
  moves into the popup. With nothing in the bank the box reads "None in your bank" in red.

Farming gets the same rules (asked for in the same request):

- `farm-1-equal-height.png`: every plot card one height; an empty plot has one **Choose a seed** box (with the
  Auto-compost note); a growing plot keeps its bar, yield and compost tag, Dig up on the floor.
- `farm-2-seed-popup.png`: the seed picker: seeds of this plot's kind in your bank with counts (Burnt Food for the
  Charcoal Patch), owned seeds above your level locked with their level, Buy in shop at the foot.
- `farm-3-compost-popup.png`: the compost strip's Weeds / Burnt Food rows become one **Add junk** box. Its popup shows
  each junk in your bank (count, and "5→1" ratio); pick one, then Add 1 or Add all. Compost all stays on the strip.
