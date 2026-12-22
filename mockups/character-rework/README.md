# Player character rework (mockup)

Asked 2026-12-22: "rework the player character designs... the barehanded weapon selection makes the arms look really
long and detached". Approved and built the same day
(`Tools/ArtGen/art/arms.py`, `wardrobe.py`). The images were rendered before that; `proposed.py` needs the art code from then.

Cause: the sleeve is the tunic's own colour, so only a bare forearm showed, hanging to the ankles. The portrait had no arms.

- **Arms**: a sleeve, cuff and hand, edged dark where they cross the body; at rest the hand stops just under the belt.
- **Per outfit**: knight gauntlets, pirate gold cuffs, ranger bracers, bandit wraps, gravecloth bone hands, circuit gloves.
- **Portrait**: both arms, and the hand grips the picked weapon.
- **Body** (adventurer, hooded, ranger, bandit): shorter tunic with a waist and buckle, longer legs, boots.
- Every colour stays a shade of its part's default, so the customizer still recolours it.

`outfits.png`, `weapons.png`, `working.png`, `walk.gif`: now against new. Also done in the build: the poses that draw their own
arms (cook, fish, sail, pray, brew, carve, fletch, inscribe, cast, care, forage, smelt, steer) and the fight's arm layers.
