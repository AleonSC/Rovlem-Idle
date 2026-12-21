# Thieving in living light (mockup)

The alley behind the job list redrawn, plus a scene per job's place (Thieving has no job scenes today), all at night,
lit per pixel by moonlight and their own lamps, dithered (11 levels), as 4 s loops. The 28 jobs share 10 places:

| Place | Jobs | What moves |
|---|---|---|
| alley (skill backdrop) | - | laundry sways, sign creaks, lantern flickers, puddles ripple, a cat walks the wall |
| farmstead | Farmer, Farmhouse Chest | wheat and scarecrow sway, fireflies, a dog's tail thumps, porch lamp |
| docks | Fisherman, Tackle Box | boat bobs, lighthouse beam sweeps, moonlight and lamplight glint on the water |
| guardhouse | Guard, Guardhouse Chest | torches and brazier flicker, banners flap, a guard paces past the gate |
| market | Merchant, Townhouse, Merchant's Strongbox | lantern string sways, the fountain plays |
| warehouses | Courier, Warehouse | hoist hook swings, fog drifts, a rat darts between crates |
| estate | Noble, Noble's Coffer, Noble Estate | garden lamps, a peacock struts, windows come and go |
| bank | Banker, Bank Vault | a watchman with a lantern walks past, a gleam runs over the gold emblem |
| barracks | Knight, Barracks Armoury, Knight's Footlocker | banners, torches, sparks from the brazier, a dummy rocking |
| tower | Archmage, Archmage's Tower | orbs circle, runes pulse, sparks rise, the cauldron bubbles green |
| palace | Royal Treasurer, Royal Strongbox, Royal Treasury | banners, torches, two guards marching, gold glinting |

Everywhere: stars twinkle, thin clouds drift across the sky, lit windows go dark now and then.
Files: `0-alley-today-vs-living.png`, `0-all-scenes.png`, `<place>.gif`, `preview.html` (all animated).
Run: `python3 mockups/thieving-living/make.py`.

Built (2026-12-21): `Tools/ArtGen/art/living_thieving.py` (the alley also tall for portrait; the jeweller break-in joins the market).
