# Title screen and loading screen, better looking (mockup)

Asked 2026-12-22: "mockup a visual rework of the existing main menu and loading screen that is mostly just a better
looking version of what already exists". Not approved yet; nothing in the game has changed.

- `1-menu.png`, `2-loading.png`, `3-phone.png`: today and new. `4-more.png`: other adventurers, hours, deleting.
- `index.html`: the moving version (open it in a browser): pick adventurers, change the hour, replay the loading screen.

**Title screen.** Same parts in the same places. The scene is pulled back (12.5x to 8.3x, exactly 10 px at 1080p) and everything
in it shares one pixel size, with a taller sky, sunlight, haze and dark grass in front. The card has the adventurer's own place behind the
portrait, a double gold edge and a metallic ribbon; the rows show their adventurer's place too.
**Loading screen.** Same wordmark, bar, embers and timing, now on the keep's gate by firelight instead of a flat brown pattern.
**New information.** The skill and what they were doing on the card, the skill's icon on the rows (the save index already has both).

To settle if built: the sky's extra rows, shadowed roofs indoors, light and grass need ArtGen art at the four hours (and mines and idle or
combat adventurers, not drawn here); the gate becomes a baked loop, wide and tall. The keep doors after Continue are unchanged.
Names and levels are made up. Sprites, places and the wordmark are the game's own.

Render: `python3 mockups/menu-rework/gen.py` from the repo's root (needs Pillow, numpy, fonttools, brotli), then `node shot.js` here.
