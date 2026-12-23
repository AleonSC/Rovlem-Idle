# Enemies, redrawn (mockup)

**Built** on 2026-12-23, all 19 ("Build all 19"): drawn by `Tools/ArtGen/art/beasts/`, shown by `Beast` and `CombatScene`. "Today" in the
pictures is from before it.

Asked 2026-12-23: "can you upgrade the combat enemies visuals and show me mockups?", then "if the player needs to "shrink" to make
room for bigger enemies, thats fine".

## What changes

1. **All 19 enemies redrawn** with light, shading and detail that fit their area: moss and mushrooms on the troll, a molten core in the golem.
2. **Real sizes.** Today a troll or a titan is no taller than you. The big ones now fill the scene, about twice your height; the chicken and the goblin stay small.
3. **Real moves.** Today one flat picture tilts. Now each has its own wind-up, blow, flinch and death: the drake breathes fire, the
   Hollow Star fires a beam, the golem and the titans fall to pieces, the wraith blows away.
4. **You are a third smaller in fights**, so your pixels are the same size as the backdrop's.
5. **New portraits** (32x32) for the monster cards, the area map and everywhere else an enemy's icon shows.

## Pictures

- `1-before-after.png`: all 19, today and new, at their size in a fight.
- `2-sizes.png`: all 19 beside you.
- `3-fights.gif`: six fights on a phone.
- `4-desktop.png`: four fights on desktop, today and new.
- `5-portraits.png`: the portraits; below each, today's icon and the new one at the monster card's size.
- `6-phone.png`: four fights on a phone.
- `page.html`: every fight, playable, today and new. Your HP and the pace are made up; names, enemy HP and areas are the game's.

## For the build

- On desktop big enemies stand further in, so the nameplate doesn't cover them. On a phone the longest tails and wings run off the right edge.
- The drake and the Hollow Star strike from a distance; the rest walk up to you as today.
- Clips become idle 8 frames, attack 7, hit 3, death 7, each cut to its own size (the boxes are in `Anim/monsters.txt`), in place of
  fixed 48 px frames, so `CombatScene`, `AnimSprite` and `Tools/ArtGen` need the change too.

The drawing code moved to `Tools/ArtGen/art/beasts/` with the build; `art/` keeps the mockup's own copies so the page still plays.
