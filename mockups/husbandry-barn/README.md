# Mockup: Husbandry backdrop as the inside of a barn

Replaces today's pasture-at-dusk scene behind the Husbandry node list. Not approved yet.
Commentable version: https://claude.ai/artifact/5FvAydCwsSbarTF6uQ1jyu

`python3 mockups/husbandry-barn/barn.py` (repo root) writes `scene.png` (noon still), `phases.png` (dawn, day, dusk, night) and `barn.webp` (a whole day in 24 s, 12 fps).

- **Pens, left to right:** cows at a hay rack (eat, tail swish, ear flick); pig pen with mud and trough (pig roots,
  piglet trots); sheep chewing and glancing up, one black; hens (necks, combs) on a roost by nest boxes, two pecking loose.
- **Around:** hay lofts with bales, a ladder, crocks and a jug; the big door open on the yard (dirt path, trees) with a shelf of jars over it; tools on the wall; a ginger barn cat and its bowl.
- **Motion:** lanterns sway and flicker, moonlight shafts with dust motes, hay wisps falling, a swallow under the
  rafters. The cat dozes on the right loft, crosses the door shelf to its bowl on the left loft (looks around, eats, looks
  around, licks a paw) and goes back to lie down.
- **Day and night:** the four looks and key hours of `DayLight.cs`: sky in the door and windows with sun/moon arcs and
  stars, shaft colour and strength, the barn's light, lanterns lit dusk to dawn.

If approved: the still goes into `Tools/ArtGen/art/backdrop_gathering.py` (`husbandry`), and the moving bits become
BackdropFx loops/strips (`art/backdrop_fx.py`, `Art/BackdropFx/husbandry.txt`) like Smithing's.
