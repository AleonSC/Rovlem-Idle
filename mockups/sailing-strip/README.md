# Sailing's animation bar in the strips' style (approved and built: `art/sail_strip.py`, `art/sail_poses.py`, `Boat.cs`, `WorkScene.cs`)

All 16 jobs, as close up as the other
strips (you at 3x, workers at 2x with a plate), following the time of day. Every job fills or finishes over five goes.

| Scene | Jobs | What moves |
|---|---|---|
| The quay | Dock chores | scrub grimy boards bright, coil rope into a stack, pour kegs, hoist crates, tar a hull plank by plank |
| Someone else's deck | Crew jobs | row the ferry among its passengers, haul nets into a crate, hoist a square sail |
| Your skiff | Skipper voyages | the sail fills over the run, a gust and spray at the end, the real cargo piles up; workers sail their own |
| Your ship | Captain voyages | you at the wheel, hired sailors hauling, stowing, swabbing and on lookout; cargo heaps on deck |

Places: harbour town, white cliffs, unmapped land with a whale, palm islets with dolphins, river mill, trade port with
galleons, temple isles with lanterns, a storm with tentacles, the star dome with its crack. The shore slides past on every voyage.

- `1-before-after.png`, `2-every-voyage.png`, `3-crews.png`, `4-phone.png`, `5-a-job.png`, `6-moving.gif`
- `python3 mockups/sailing-strip/make.py [1-6]` (Pillow, numpy)
- Phones get a shorter ship so the whole of it fits.
- `built-*.png`, `built-4-moving.gif`: the built art at WorkScene's and Boat.cs's numbers (`built.py`), not a game capture.
