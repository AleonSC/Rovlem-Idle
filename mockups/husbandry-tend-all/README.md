# Husbandry: TEND ALL (mockup)

**Waiting for the owner's yes.** The rules behind it are built (`Game.StartRound`, `QueueEntry.PenRound`); this is only its look.

One gold ribbon in the YOUR PENS bar, as Farming has HARVEST ALL. One click tends every animal in every pen, the breeding
pen too: the unhappiest first, each until its needs are maxed, then on to the next.

- `1-in-page.png`: on the Husbandry page. "+ QUEUE" beside it adds the same round as a queue step.
- `2-states.png`: ready; on its way round (counts the animals left, Stop is in the top bar); nothing left to do.
- `3-phone.png`: held upright, on a row of its own.
- A red tag ("3 NEED CARE") counts the animals under 50% happy.
- When only feeding is left and the crop has run out, the button stays TEND ALL but dark, and its hover text names the crop.

The page is HTML laid out after the game's styles, not a game capture; its pen strip is `mockups/pen-strip`'s.
Run: `node shot.js`.
