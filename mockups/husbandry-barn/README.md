# Mockup: Husbandry backdrop as the inside of a barn

Replaces today's pasture-at-dusk scene behind the Husbandry node list. Not approved yet.
Commentable version: https://claude.ai/artifact/5FvAydCwsSbarTF6uQ1jyu

`python3 mockups/husbandry-barn/barn.py` (repo root) writes `scene.png` (the still) and `barn.webp` (4 s loop, 12 fps).

- **Pens, left to right:** cows at a hay rack (eat, tail swish, ear flick); pig pen with mud and trough (pig roots,
  piglet trots); sheep chewing and glancing up, one black; hens on a roost by nest boxes, two pecking loose.
- **Around:** hay lofts with bales, ladder and sacks; the big door open on a moonlit yard; tools on the wall; a barn cat.
- **Motion:** lanterns sway and flicker, moonlight shafts with dust motes, hay wisps falling, a swallow under the
  rafters, the cat's tail and blink.

If approved: the still goes into `Tools/ArtGen/art/backdrop_gathering.py` (`husbandry`), and the moving bits become
BackdropFx loops/strips (`art/backdrop_fx.py`, `Art/BackdropFx/husbandry.txt`) like Smithing's.
