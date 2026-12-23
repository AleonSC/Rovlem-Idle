# Slayer, and dungeons found with Cartography (built)

Asked 2026-12-23: "i want to add the "slayer" skill, but im not sure how to go about it", then "what if we added dungeons that can be
found in the cartography skill". The owner said "Build both" the same day: Slayer and the Troll Cave are in the game (the other two
dungeons aren't). `built-*.png` are the real pages, laid out from the game's own styles by `built.js` (`node shot.js
built`), with what the owner asked for later in them: "Slayer bounty points", and why the target is wanted. `1-` and `2-` are the
mockup.

- `1-slayer.png`, the Slayer page: a board of wanted posters (parchment, like the quests). The big one is your task. Three more hang
  beside it: pick your next one, or the first starts by itself, so nights offline keep going.
- `2-dungeon.png`, the Troll Cave: a Dungeons tab on the Combat page.

**Slayer**
- A task is about an hour, picked from areas you've opened and monsters you can beat. Kills on task give Slayer XP on top of combat XP.
- Finishing one pays points: 10 for a monster, 15 for a dungeon. They buy fresh posters (5), tearing a monster down for good (40, up to
  3), Slayer's Charm (150, pocket, +10% damage to what your poster wants) and an outfit (400). No XP or drop boosts: the Reaper sells those.
- Levels: dungeon tasks at 20, then a dungeon boss each at 35, 55 and 75.

**Dungeons**
- Three places already on the map: Troll Cave (Cartography 36), Lakeheart Cave (55), Whitepeak Summit (75). They fill armour tiers 4,
  6 and 8, which no monster suggests today. Exploring the place opens its dungeon; anyone who already has gets it straight away.
- A run is 10 fights, the boss, then a chest. Runs repeat, offline too. Knocked out: the run ends with no chest. Under the boss's
  Slayer level, a run ends after the 10 fights with a smaller chest.
- Without Cartography you still get every monster task; dungeon posters just don't come up.

**Numbers are first guesses.** Task sizes come from the game's own kill rates at each monster's level in smithed plate (Troll 92 an hour,
Skeleton 133, Wyvern 85). Slayer XP is 0.2 per HP, the same as Hitpoints, so about 7.4K an hour on Trolls. A cave run is about 9 minutes
at combat 42 to 46. New monsters, prices, chest contents and the save shown are made up.

HTML at the game's own canvas (1600 x 900), not a game capture. New sprites in it are placeholders.
Run: `python3 make.py` (art), then `node shot.js` (pictures, and lists anything cut off).
