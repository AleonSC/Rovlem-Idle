# Shop rework (mockup, not in the game)

The store is the page: goods stand on a wooden cabinet's shelves with price tags, and the thing you picked sits on the
counter in front of the shopkeeper, with its card and Buy button under it.

| Picture | Shows |
|---|---|
| `0-today-vs-rework` | Skills tab, before and after |
| `1-skills` `2-supplies` `3-cosmetics` `4-sell` | The four tabs, by day, dawn, dusk and day |
| `5-night` `6-phone` | Night, and an upright phone |
| `7-room.gif` `8-times` | The counter moving, and its four times of day |

**Changes**
- Room redrawn: teal boards, a window on the street, a lantern, a shopkeeper. The cat moved onto his counter.
- One layout for all four tabs: shelves left, picked thing right.
- Tags: price when you can buy, gold edge for a one-time buy you can take now, grey with a lock and level when you can't,
  green tick when it's yours.
- Supplies: everything on two shelves, no folded sections. Chips narrow it to one skill.
- Cosmetics: one kind at a time (chips), backgrounds hang as framed paintings, a big preview on the card.
- The cabinet's base holds the summary: speed and crew (Skills), unlocked worth and Sell all (Sell).

**Stays**: the tabs, search, no coin counter, what each tab sells, the sell controls, the amounts, following the time of day.

**To know**
- A drawn mockup, not a game capture. Names and prices are the game's; owned amounts, levels and bank contents are made up,
  and three background names are shortened.
- Longer lists (a full bank, cosmetic frames, the phone) scroll inside the cabinet.
- Not drawn: the plain page for when Living light is off or a bought background is worn. It would keep the cabinet and card
  without the room.

**Redo**: `python3 make.py`, `node shot.js` (`node shot.js check` looks for cut-off text in every skill), `python3 make.py room`,
`python3 make.py compare`.
