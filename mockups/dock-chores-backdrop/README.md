# Sailing: a backdrop for the dock chores (built as is: art/dock_quay.py, SailingBackdrop)

While you work a dock chore the backdrop stays at the harbour (it never casts off), but the quay comes alive:
the merchant ship you're working on is moored at the pier, a gangplank runs up to its deck, kegs and crates are
stacked on the pier, and a deckhand in a red cap (you) does the chore:

1. `1-scrub.gif`: on deck, on your knees, brush to and fro beside a bucket of suds; a wet strip grows behind you.
2. `2-coil.gif`: on the pier by a bollard, hauling rope in hand over hand; the coil at your feet grows.
3. `3-kegs.gif`: by the keg stack, tipping a jug into an open keg; ale pours and foam rises.
4. `4-load.gif`: a tackle on the mainmast's yard hoists a crate off the pier and over the deck; you haul the line.
5. `5-tar.gif`: against the hull, brushing tar along the seams; the line creeps along, the pot steams.

`0-all-chores.png`: all five by day, plus dusk and night (the same day/night layers as the voyage backdrop: the
deckhand and props take the hour's tint, the pier lamps and windows light up). `6-closeup.png`: the busy part, 4x.

In the game: the moored vessel for chores becomes the merchant ship (not the ferry), and the gangplank, stacks and
deckhand are one more layer in `SailingBackdrop` (frames per chore from `art/voyage.py`), shown only while a dock
chore runs. Remake: `python3 mockups/dock-chores-backdrop/make.py`.
