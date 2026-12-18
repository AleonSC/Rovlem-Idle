# Woodcutting: a log stockpile behind the node list

Mockup only (nothing in the game changes yet). Remake the images with `python3 mockups/log-stockpile/make.py`.

The Woodcutting forest stays as it is; on its grass line stands one woodpile per log type (Logs, Oak, Willow, Maple,
Yew, Ironwood, Elderwood, left to right, each in its log's colours). A pile's size follows how many of that log are in
your bank, on a log scale so it keeps growing all game: 1 log at 1, 6 at 10, 11 at 100, 16 at 1k, a full 21-log pile
at 10k. No logs in the bank, no pile.

1. `1-pile-sizes.png`: every size side by side.
2. `2-mid-game-bank.png`: today's backdrop above a mid-game bank's stockpile.
3. `3-growing.gif`: chopping Oak. Every log banked is tossed onto the pile. When the count reaches the next step it
   stays as a new log; otherwise it lands on top, the top log glints and a puff of dust kicks up, so the pile reacts to
   every gain even late on.

Open questions: what happens past 10k (a second pile, a rope binding, a gold tag?), and whether the cards hide too much
of the piles in the real layout.
