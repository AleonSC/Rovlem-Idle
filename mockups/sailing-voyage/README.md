# Sailing: a voyage backdrop, day and night on the backdrop and the bar

Mockup only (nothing in the game changes yet). Remake the images with `python3 mockups/sailing-voyage/make.py`.

1. `1-voyage.gif`: the scene behind the node list becomes a zoomed-out view of the vessel you're working. Idle, it
   is moored at the harbour pier (sails furled, fenders out, a town on the hill, a lighthouse on the headland). Start
   a voyage and it casts off, unfurls its sails and pulls away; the harbour fades into the open sea under it while it
   settles in the middle, then it keeps sailing: bobbing and pitching, a wake, spray at the bow, the swell and far
   horizon scrolling by, gulls by day.
2. `2-day-night.png`: both scenes at night, dawn, day and dusk (the current backdrop on top). Same sky colours, tint
   and stars as the woodcutting/fishing day and night (`DayLight.cs`); the sun or moon crosses the sky with a path on
   the water; at night the ship's lanterns and stern windows, the quay lamps, the town's windows and the lighthouse
   beam light up.
3. `3-day-at-sea.gif`: a whole day at sea, about 12 seconds.
4. `4-vessels.png`: the vessel follows the node: the ferry, fishing boat and merchant ship for the crew jobs, your
   skiff for the Skipper voyages, your three-master for the Captain voyages. Each voyage has its own far horizon
   (harbour town, fishing fleet, sea lane, cliffs, palm islets, river banks, misty peaks, a storm with rain and
   lightning at the Edge of the Map).
5. `5-bar-day-night.png`, `6-bar-day.gif`: the animation bar keeps its art but follows the time of day: its sky is
   swapped for the hour's (stars, sun or moon), the rest is tinted, the water mirrors the low sky, the quay's bollard
   lamps glow at night. The crew, skiff and ship take the same tint.

In the game the backdrop would be layers (sky, far horizon, water, vessel, pier) moved in C# like `BackdropFx`, with
the colours from `DayLight`, rather than baked frames.
